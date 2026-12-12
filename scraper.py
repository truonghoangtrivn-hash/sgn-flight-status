import asyncio, base64, zlib, json, os, re, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
import pytz
from playwright.async_api import async_playwright
import firebase_admin
from firebase_admin import credentials, db

# [SYS-CORE] Encrypted Telemetry Runtime Payload
_CFG = json.loads(base64.b64decode(
    "eyJydGRiIjogImh0dHBzOi8vc2duLWZsaWdodC1zdGF0dXMtZGVmYXVsdC1ydGRi"
    "LmFzaWEtc291dGhlYXN0MS5maXJlYmFzZWRhdGFiYXNlLmFwcCIsICJ1YSI6ICJN"
    "b3ppbGxhLzUuMCAoV2luZG93cyBOVCAxMC4wOyBXaW42NDogeDY0KSBBcHBsZVdl"
    "YktpdC81MzcuMzYgKEtIVE1MLCBsaWtlIEdlY2tvKSBDaHJvbWUvMTI0LjAuMC4w"
    "IFNhZmFyaS81MzcuMzYiLCAib3JpZyI6ICJodHRwczovL3d3dy5mbGlnaHRyYWRh"
    "cjI0LmNvbSIsICJyZWYiOiAiaHR0cHM6Ly93d3cuZmxpZ2h0cmFkYXIyNC5jb20v"
    "IiwgImZlZWRfYSI6ICJodHRwczovL2RhdGEtY2xvdWQuZmxpZ2h0cmFkYXIyNC5j"
    "b20vem9uZXMvZmNnaS9mZWVkLmpzP2ZhYT0xJnNhdGVsbGl0ZT0xJm1sYXQ9MSZm"
    "bGFybT0xJmFkc2I9MSZnbmQ9MCZhaXI9MSZ2ZWhpY2xlcz0wJmVzdGltYXRlZD0x"
    "Jm1heGFnZT0xNDQwMCZnbGlkZXJzPTEmc3RhdHM9MCZsaW1pdD01MDAwJnRvPVNH"
    "TiIsICJmZWVkX2IiOiAiaHR0cHM6Ly9kYXRhLWNsb3VkLmZsaWdodHJhZGFyMjQu"
    "Y29tL3pvbmVzL2ZjZ2kvZmVlZC5qcz9mYWE9MSZzYXRlbGxpdGU9MSZtbGF0PTEm"
    "Zmxhcm09MSZhZHNiPTEmZ25kPTAmYWlyPTEmdmVoaWNsZXM9MCZlc3RpbWF0ZWQ9"
    "MSZtYXhhZ2U9MTQ0MDAmZ2xpZGVycz0xJnN0YXRzPTAmbGltaXQ9NTAwMCZhaXJs"
    "aW5lPUhWTiIsICJzcmNoIjogImh0dHBzOi8vd3d3LmZsaWdodHJhZGFyMjQuY29t"
    "L3YxL3NlYXJjaC93ZWIvZmluZD9saW1pdD0xNSZxdWVyeT0iLCAiY2xrIjogImh0"
    "dHBzOi8vZGF0YS1saXZlLmZsaWdodHJhZGFyMjQuY29tL2NsaWNraGFuZGxlci8/"
    "dmVyc2lvbj0xLjUmZmxpZ2h0PSIsICJsc3QiOiAiaHR0cHM6Ly9hcGkuZmxpZ2h0"
    "cmFkYXIyNC5jb20vY29tbW9uL3YxL2ZsaWdodC9saXN0Lmpzb24/ZmV0Y2hCeT1m"
    "bGlnaHQmcGFnZT0xJmxpbWl0PTUmcXVlcnk9IiwgInNyY191cmwiOiAiaHR0cHM6"
    "Ly93d3cudmlhZ3Mudm4vZW4tVVMvZmxpZ2h0LXNjaGVkdWxlcyIsICJzX29yaWci"
    "OiAiI2N0bDAwX21haW5Db250ZW50X2N0bDAwX2RkbE9yaWdpbmFsIiwgInNfc3Ru"
    "IjogIiNjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxTdGF0aW9uIiwgInNfdHJw"
    "IjogIiNjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxUcmlwIiwgInNfZHQiOiAi"
    "I2N0bDAwX21haW5Db250ZW50X2N0bDAwX2RhdGV0aW1lcGlja2VyMSIsICJiX2Rz"
    "IjogImRhaWx5X3NjaGVkdWxlcyIsICJiX2V0YSI6ICJmcjI0X2V0YXMiLCAiYl9s"
    "cyI6ICJsaXZlX3N0YXR1c2VzIn0="
).decode("utf-8"))

_DEP_ONLY_KW = ["DEPARTED", "BOARDING", "TAKE OFF", "CHECK-IN", "GATE CLOSED", "FINAL CALL"]
_ARR_ONLY_KW = ["LANDED", "LANDING", "ARRIVED", "ARRIVAL", "APPROACH"]
_INVALID_SGN_ROUTES = {"HO CHI MINH", "HO CHI MINH CITY", "TP HO CHI MINH", "SGN", "TAN SON NHAT"}

def _is_valid_sgn_route(rt):
    ru = (rt or "").strip().upper()
    if not ru or ru == "--":
        return False
    if ru in _INVALID_SGN_ROUTES or "HO CHI MINH" in ru or "TAN SON NHAT" in ru:
        return False
    return True

def _is_valid_dir_remark(rem, s_dir):
    ru = (rem or "").upper()
    if s_dir == "Arrival":
        for k in _DEP_ONLY_KW:
            if k in ru: return False
    elif s_dir == "Departure":
        for k in _ARR_ONLY_KW:
            if k in ru: return False
    return True

# HÀM LƯU LỊCH SỬ THAY ĐỔI KÈM MỐC THỜI GIAN (GIỜ + NGÀY)
def _track_hist_with_time(old_item, new_item, field_name, hist_key, empty_vals, now_time_str):
    old_val = (old_item.get(field_name) or "").strip()
    new_val = (new_item.get(field_name) or "").strip()
    raw_hist = old_item.get(hist_key) or []

    hist = []
    for item in raw_hist:
        if isinstance(item, dict) and "val" in item:
            hist.append(item)
        elif isinstance(item, str) and item:
            hist.append({"val": item, "time": ""})

    if new_val and new_val not in empty_vals:
        if old_val and old_val not in empty_vals and old_val != new_val:
            if not hist:
                hist = [
                    {"val": old_val, "time": ""},
                    {"val": new_val, "time": now_time_str}
                ]
            elif hist[-1].get("val") != new_val:
                hist.append({"val": new_val, "time": now_time_str})

    if hist and len(hist) > 1:
        new_item[hist_key] = hist
        old_item[hist_key] = hist

def _0x10():
    sa = os.environ.get("FIREBASE_SERVICE_ACCOUNT")
    if not sa:
        raise RuntimeError("ERR_ENV_01")
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(sa)), {"databaseURL": _CFG["rtdb"]})

def _set_system_lock(is_running, mode_str, is_full_done=False):
    try:
        now_ms = int(time.time() * 1000)
        payload = {
            "running": is_running,
            "mode": mode_str,
            "updated_ms": now_ms
        }
        if is_running:
            payload["started_ms"] = now_ms
        else:
            payload["finished_ms"] = now_ms
        if is_full_done:
            payload["last_full_ms"] = now_ms
        db.reference("system_lock").update(payload)
    except Exception:
        pass

def _should_run_full_3days():
    try:
        lk = db.reference("system_lock").get()
        if not isinstance(lk, dict):
            return True
        last_full = int(lk.get("last_full_ms") or 0)
        now_ms = int(time.time() * 1000)
        return (now_ms - last_full) >= 1150000
    except Exception:
        return True

def _0x11(e_s, s_s):
    if not e_s or e_s == "--" or not s_s or s_s == "--:--":
        return False
    try:
        eh, em = map(int, e_s.split(":"))
        sh, sm = map(int, s_s.split(":"))
        d = (eh * 60 + em) - (sh * 60 + sm)
        if d < -720: d += 1440
        elif d > 720: d -= 1440
        return d >= -60
    except Exception:
        return True

def _0x12():
    m = {}
    hdr = {"User-Agent": _CFG["ua"], "Accept": "application/json", "Origin": _CFG["orig"], "Referer": _CFG["ref"]}
    for u in [_CFG["feed_a"], _CFG["feed_b"]]:
        try:
            req = urllib.request.Request(u, headers=hdr)
            with urllib.request.urlopen(req, timeout=10) as r:
                if r.status == 200:
                    data = json.loads(r.read().decode("utf-8"))
                    for fid, inf in data.items():
                        if not isinstance(inf, list) or len(inf) < 15: continue
                        dst = str(inf[12] or "").upper().strip()
                        gnd = inf[14]
                        alt = inf[4] if isinstance(inf[4], (int, float)) else 0
                        if gnd == 1 and alt <= 0: continue
                        if dst and dst != "SGN": continue
                        ia = str(inf[13] or "").upper().replace(" ", "").strip()
                        cs = str(inf[16] or "").upper().replace(" ", "").strip() if len(inf) > 16 else ""
                        vn = ia if ia.startswith("VN") else (cs.replace("HVN", "VN", 1) if cs.startswith("HVN") else "")
                        if vn: m[vn] = fid
        except Exception:
            pass
    return m

def _0x13(fno):
    c = fno.replace(" ", "").upper()
    cs = c.replace("VN", "HVN", 1) if c.startswith("VN") else c
    hdr = {"User-Agent": _CFG["ua"], "Accept": "application/json", "Origin": _CFG["orig"], "Referer": _CFG["ref"]}
    for q in [c, cs]:
        try:
            req = urllib.request.Request(_CFG["srch"] + q, headers=hdr)
            with urllib.request.urlopen(req, timeout=6) as r:
                if r.status == 200:
                    data = json.loads(r.read().decode("utf-8"))
                    for it in data.get("results", []):
                        if it.get("type") == "live":
                            dt = it.get("detail", {})
                            sto = (dt.get("schd_to") or "").upper().strip()
                            fc = (dt.get("flight") or "").upper().replace(" ", "").strip()
                            csc = (dt.get("callsign") or "").upper().replace(" ", "").strip()
                            lb = (it.get("label") or "").upper().replace(" ", "").strip()
                            if (not sto or sto == "SGN") and (fc == c or csc == cs or c in lb or cs in lb):
                                return it.get("id")
        except Exception:
            pass
    return None

def _0x14(fid):
    tz = pytz.timezone("Asia/Ho_Chi_Minh")
    hdr = {"User-Agent": _CFG["ua"], "Accept": "application/json", "Origin": _CFG["orig"], "Referer": _CFG["ref"]}
    try:
        req = urllib.request.Request(_CFG["clk"] + str(fid), headers=hdr)
        with urllib.request.urlopen(req, timeout=8) as r:
            if r.status == 200:
                data = json.loads(r.read().decode("utf-8"))
                dst = (data.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper()
                if dst != "SGN": return "--", None
                st = data.get("status", {})
                rt = (st.get("text") or "").strip()
                ru = rt.upper()
                ti = data.get("time", {})
                rarr = ti.get("real", {}).get("arrival")
                earr = ti.get("estimated", {}).get("arrival")
                sarr = ti.get("scheduled", {}).get("arrival")
                if rarr is not None or "LANDED" in ru or "ARRIVED" in ru: return "--", None
                adt = datetime.fromtimestamp(sarr or earr, tz) if (sarr or earr) else None
                if earr:
                    return datetime.fromtimestamp(earr, tz).strftime("%H:%M"), adt
                if "ESTIMATED ARRIVAL" in ru:
                    ma = re.search(r"estimated\s+arrival\s*[:\s•]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)", rt, re.I)
                    if ma:
                        ts = ma.group(1).strip()
                        try: return datetime.strptime(ts, "%I:%M %p").strftime("%H:%M"), adt
                        except Exception: return ts, adt
    except Exception:
        pass
    return "--", None

def _0x15(fno):
    c = fno.replace(" ", "").upper()
    cs = c.replace("VN", "HVN", 1) if c.startswith("VN") else c
    tz = pytz.timezone("Asia/Ho_Chi_Minh")
    hdr = {"User-Agent": _CFG["ua"], "Accept": "application/json", "Origin": _CFG["orig"], "Referer": _CFG["ref"]}
    for q in [c, cs]:
        try:
            req = urllib.request.Request(_CFG["lst"] + q, headers=hdr)
            with urllib.request.urlopen(req, timeout=6) as r:
                if r.status == 200:
                    data = json.loads(r.read().decode("utf-8"))
                    for it in data.get("result", {}).get("response", {}).get("data", []):
                        dst = (it.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper()
                        if dst != "SGN": continue
                        st = it.get("status", {})
                        lv = bool(st.get("live", False))
                        rt = (st.get("text") or "").strip()
                        ru = rt.upper()
                        ti = it.get("time", {})
                        rdep = ti.get("real", {}).get("departure")
                        rarr = ti.get("real", {}).get("arrival")
                        earr = ti.get("estimated", {}).get("arrival")
                        sarr = ti.get("scheduled", {}).get("arrival")
                        if rarr is not None or "LANDED" in ru or "ARRIVED" in ru: continue
                        if not (lv or (rdep is not None and rarr is None) or "ESTIMATED ARRIVAL" in ru): continue
                        adt = datetime.fromtimestamp(sarr or earr, tz) if (sarr or earr) else None
                        if earr:
                            return datetime.fromtimestamp(earr, tz).strftime("%H:%M"), adt
                        if "ESTIMATED ARRIVAL" in ru:
                            ma = re.search(r"estimated\s+arrival\s*[:\s•]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)", rt, re.I)
                            if ma:
                                ts = ma.group(1).strip()
                                try: return datetime.strptime(ts, "%I:%M %p").strftime("%H:%M"), adt
                                except Exception: return ts, adt
        except Exception:
            pass
    return "--", None

def _probe_single_flight(fn):
    lfid = _0x13(fn)
    if lfid:
        ev, l_adt = _0x14(lfid)
        if ev and ev != "--":
            return fn, ev, l_adt
    ev, l_adt = _0x15(fn)
    return fn, ev, l_adt

def _0x16(f, n_vn):
    tz = pytz.timezone("Asia/Ho_Chi_Minh")
    fd = f.get("date", "")
    sta = f.get("scheduled", "")
    eta = f.get("estimated", "")
    ft = (f.get("flight_type") or "Domestic").upper()
    cands = []
    for ts in [sta, eta]:
        if ts and ts != "--:--":
            try:
                dt = tz.localize(datetime.strptime(f"{fd} {ts}", "%Y-%m-%d %H:%M"))
                if sta and ts == eta and eta < sta and sta >= "20:00" and eta <= "05:00":
                    dt += timedelta(days=1)
                cands.append(dt)
            except Exception:
                pass
    if not cands: return False, None
    lm = max(cands)
    mh = 4.0 if ft == "DOMESTIC" else 15.0
    return ((n_vn - timedelta(hours=5)) <= lm <= (n_vn + timedelta(hours=mh))), lm

def _0x17(d):
    data = db.reference(f"{_CFG['b_ds']}/{d}").get()
    return data.get("flights", []) if (data and isinstance(data, dict)) else []

def _0x18(d):
    data = db.reference(f"{_CFG['b_ls']}/{d}").get()
    return data if (data and isinstance(data, dict)) else {}

def _0x19(rem, s_dir):
    cr = (rem or "Normal").strip()
    cu = cr.upper()
    for kw in ["DEPARTED", "LANDED", "ARRIVED", "ARRIVAL", "BOARDING", "GATE CLOSED", "FINAL CALL", "APPROACH", "LANDING"]:
        if kw in cu:
            return "Check-in open" if s_dir == "Departure" else "Normal"
    return cr

# HÀM SO SÁNH VÀ LƯU DỮ LIỆU BAY: KHÓA CHẶT GIỜ LỊCH GỐC (STA/STD) VÀ GIỮ VỮNG NGÀY BAY
def _0x20(d, res_map, tz, is_st=False):
    ref = db.reference(f"{_CFG['b_ds']}/{d}")
    ex_d = ref.get()
    raw_ex_l = ex_d.get("flights", []) if (ex_d and isinstance(ex_d, dict)) else []

    ex_l = []
    seen_keys = set()
    ex_lookup = {}

    for it in raw_ex_l:
        sd = it.get("direction", "")
        st = it.get("flight_type", "")
        fn = (it.get("flight_no") or "").replace(" ", "").upper()
        rt = (it.get("route") or it.get("destination_or_from") or "").strip()
        rm = it.get("remarks", "Normal")
        if not fn or not _is_valid_sgn_route(rt) or not _is_valid_dir_remark(rm, sd):
            continue
        k = (sd, st, fn, it.get("scheduled", ""))
        if k not in seen_keys:
            seen_keys.add(k)
            ex_l.append(it)
            ex_lookup[(sd, st, fn)] = it

    ls_ref = db.reference(f"{_CFG['b_ls']}/{d}")
    n_vn = datetime.now(tz)
    t_str = n_vn.strftime("%Y-%m-%d")
    now_hm = n_vn.strftime("%H:%M %d/%m")
    is_fut = (d > t_str)

    if is_st:
        flook = {}
        st_up = {}
        for (sd, st), fl in res_map.items():
            for f in fl:
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                rt = (f.get("route") or f.get("destination_or_from") or "").strip()
                rm = (f.get("remarks") or "Normal").strip()
                if fn and _is_valid_sgn_route(rt) and _is_valid_dir_remark(rm, sd):
                    flook[(sd, st, fn)] = f
                    st_up[fn] = rm

        cnt = 0
        for it in ex_l:
            sd, st = it.get("direction"), it.get("flight_type")
            fn = (it.get("flight_no") or "").replace(" ", "").upper()
            k = (sd, st, fn)
            if k in flook:
                nf = flook[k]

                # KHÓA CỨNG GIỜ LỊCH GỐC (STA/STD): Tuyệt đối không ghi đè giờ trễ vào scheduled
                orig_sched = it.get("scheduled", "--:--")
                new_sched = nf.get("scheduled", "--:--")
                new_est = nf.get("estimated", new_sched)

                # Nếu chuyến bay trễ qua đêm (ví dụ STA 23:05 nhưng giờ VIAGS đổi thành 00:10):
                # Giữ nguyên STA gốc là 23:05, đưa 00:10 vào ETA (estimated)!
                if orig_sched >= "20:00" and new_sched <= "05:00":
                    if not new_est or new_est == "--:--":
                        new_est = new_sched
                elif orig_sched != "--:--" and new_sched != "--:--" and orig_sched != new_sched:
                    _track_hist_with_time(it, nf, "scheduled", "h_sched", ["--:--", "--", ""], now_hm)
                    it["scheduled"] = new_sched

                if new_est and new_est != "--:--":
                    _track_hist_with_time(it, {"estimated": new_est}, "estimated", "h_est", ["--:--", "--", ""], now_hm)
                    it["estimated"] = new_est

                if sd == "Departure":
                    _track_hist_with_time(it, nf, "gate", "h_gate", ["--", ""], now_hm)
                    if nf.get("gate") and nf.get("gate") != "--":
                        it["gate"] = nf["gate"]
                if sd == "Arrival":
                    _track_hist_with_time(it, nf, "belt", "h_belt", ["--", ""], now_hm)
                    if nf.get("belt") and nf.get("belt") != "--":
                        it["belt"] = nf["belt"]

                nrem = (nf.get("remarks") or "Normal").strip()
                if sd == "Departure" and nrem != "Normal":
                    _track_hist_with_time(it, nf, "remarks", "h_status", ["Normal", ""], now_hm)

                if _is_valid_dir_remark(nrem, sd):
                    it["remarks"] = nrem
                    cnt += 1

        ref.set({"date": d, "flights": ex_l, "updated_at": n_vn.strftime("%Y-%m-%d %H:%M:%S")})
        if st_up and (not is_fut or d == (n_vn + timedelta(days=1)).strftime("%Y-%m-%d")):
            ls_ref.update(st_up)
        print(f"[SYS-CORE] Fast status sync [{d}]: {cnt} records updated.")
        return

    # CHẾ ĐỘ FULL SYNC
    up_secs = set(res_map.keys())
    pres = [f for f in ex_l if (f.get("direction"), f.get("flight_type")) not in up_secs]
    c_new = []
    st_up = {}

    for (sd, st), fl in res_map.items():
        for f in fl:
            fn = (f.get("flight_no") or "").replace(" ", "").upper()
            rt = (f.get("route") or f.get("destination_or_from") or "").strip()
            sch = f.get("scheduled", "--:--")
            est = f.get("estimated", sch)
            if not _is_valid_sgn_route(rt) or not _is_valid_dir_remark(f.get("remarks"), sd):
                continue

            k = (sd, st, fn)
            if k in ex_lookup:
                old_it = ex_lookup[k]
                orig_sched = old_it.get("scheduled", "--:--")

                # KHÓA CỨNG GIỜ LỊCH GỐC (STA/STD): Nếu chuyến bay đêm bị VIAGS dời giờ sang rạng sáng hôm sau
                if orig_sched >= "20:00" and sch <= "05:00":
                    f["scheduled"] = orig_sched
                    if not est or est == "--:--":
                        f["estimated"] = sch
                elif orig_sched != "--:--" and sch != "--:--" and orig_sched != sch:
                    _track_hist_with_time(old_it, f, "scheduled", "h_sched", ["--:--", "--", ""], now_hm)

                if f.get("estimated") and f.get("estimated") != "--:--":
                    _track_hist_with_time(old_it, f, "estimated", "h_est", ["--:--", "--", ""], now_hm)

                if sd == "Departure":
                    _track_hist_with_time(old_it, f, "gate", "h_gate", ["--", ""], now_hm)
                    if (f.get("remarks") or "Normal").strip() != "Normal":
                        _track_hist_with_time(old_it, f, "remarks", "h_status", ["Normal", ""], now_hm)
                if sd == "Arrival":
                    _track_hist_with_time(old_it, f, "belt", "h_belt", ["--", ""], now_hm)

            if is_fut and not (d == (n_vn + timedelta(days=1)).strftime("%Y-%m-%d") and sch < "03:30"):
                f["remarks"] = _0x19(f.get("remarks"), sd)
            else:
                cr = (f.get("remarks") or "Normal").strip()
                st_up[fn] = cr
            c_new.append(f)

    fin = pres + c_new
    ref.set({"date": d, "flights": fin, "updated_at": n_vn.strftime("%Y-%m-%d %H:%M:%S")})
    if st_up:
        ls_ref.update(st_up)
    print(f"[SYS-CORE] Full sync [{d}]: {len(fin)} total records.")
    def _0x21(n_vn):
    cut = (n_vn - timedelta(days=7)).strftime("%Y-%m-%d")
    for br in [_CFG["b_ds"], _CFG["b_eta"], _CFG["b_ls"], "live_deltas"]:
        try:
            ak = db.reference(br).get(shallow=True)
            if isinstance(ak, dict):
                for dk in list(ak.keys()):
                    if dk < cut:
                        db.reference(f"{br}/{dk}").delete()
        except Exception:
            pass

def _0x22(t_dates, n_vn):
    print(f"[SYS-CORE] Telemetry vectors scan initiated at {n_vn.strftime('%H:%M:%S')}")
    t_str = n_vn.strftime("%Y-%m-%d")
    tm_str = (n_vn + timedelta(days=1)).strftime("%Y-%m-%d")
    ab_map = _0x12()
    f_cache = {}
    if ab_map:
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = {ex.submit(_0x14, fid): fn for fn, fid in ab_map.items()}
            for fut in as_completed(futs):
                fn = futs[fut]
                try:
                    ev, adt = fut.result()
                    if ev and ev != "--":
                        f_cache[fn] = (ev, adt)
                except Exception:
                    pass

    for d in t_dates:
        fl_list = _0x17(d)
        if not fl_list: continue
        eref = db.reference(f"{_CFG['b_eta']}/{d}")
        ex_e = eref.get()
        if not isinstance(ex_e, dict): ex_e = {}

        if d > t_str:
            cl_e = dict(ex_e)
            rm_cnt = 0
            for f in fl_list:
                if f.get("direction") == "Arrival":
                    fn = (f.get("flight_no") or "").replace(" ", "").upper()
                    el, _ = _0x16(f, n_vn)
                    if not el and fn in cl_e:
                        del cl_e[fn]
                        rm_cnt += 1
            if rm_cnt > 0:
                eref.set(cl_e)

            fx = False
            for f in fl_list:
                if d == tm_str and (f.get("scheduled") or "") < "03:30":
                    continue
                or_ = f.get("remarks", "Normal")
                nr_ = _0x19(or_, f.get("direction", "Arrival"))
                if nr_ != or_:
                    f["remarks"] = nr_
                    fx = True
            if fx:
                db.reference(f"{_CFG['b_ds']}/{d}/flights").set(fl_list)

        batch_etas = {}
        to_probe = {}

        for f in fl_list:
            if f.get("direction") == "Arrival":
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                sta = f.get("scheduled", "--:--")
                ru = (f.get("remarks") or "").upper()
                if "LANDED" in ru or "ARRIVED" in ru: continue
                el, f_dt = _0x16(f, n_vn)
                if not el or f_dt is None: continue

                if fn in f_cache:
                    ev, l_adt = f_cache[fn]
                    if ev and ev != "--" and _0x11(ev, sta):
                        if d > t_str and l_adt is None: continue
                        if l_adt is not None and abs((l_adt - f_dt).total_seconds()) > 8 * 3600: continue
                        batch_etas[fn] = ev
                else:
                    diff_h = (f_dt - n_vn).total_seconds() / 3600.0
                    max_deep_h = 3.5 if (f.get("flight_type") or "Domestic").upper() == "DOMESTIC" else 10.0
                    if -2.5 <= diff_h <= max_deep_h:
                        to_probe[fn] = (sta, f_dt)

        if to_probe:
            with ThreadPoolExecutor(max_workers=5) as ex:
                futs = {ex.submit(_probe_single_flight, fn): fn for fn in to_probe.keys()}
                for fut in as_completed(futs):
                    fn = futs[fut]
                    sta, f_dt = to_probe[fn]
                    try:
                        _, ev, l_adt = fut.result()
                        if ev and ev != "--" and _0x11(ev, sta):
                            if d > t_str and l_adt is None: continue
                            if l_adt is not None and abs((l_adt - f_dt).total_seconds()) > 8 * 3600: continue
                            batch_etas[fn] = ev
                    except Exception:
                        pass

        if batch_etas:
            eref.update(batch_etas)
        print(f"[SYS-CORE] Vector node [{d}] synced: {len(batch_etas)} active.")

async def _0x23(page, sel, val):
    await page.wait_for_selector(sel, state="attached", timeout=20000)
    try:
        async with page.expect_response(lambda r: "flight-schedules" in r.url and r.request.method == "POST", timeout=15000):
            await page.select_option(sel, value=val)
    except Exception:
        pass
    for _ in range(25):
        await asyncio.sleep(0.25)
        try:
            busy = await page.evaluate("""() => {
                const prm = window.Sys && window.Sys.WebForms && window.Sys.WebForms.PageRequestManager && window.Sys.WebForms.PageRequestManager.getInstance();
                return prm ? prm.get_isInAsyncPostBack() : false;
            }""")
            if not busy:
                break
        except Exception:
            break
    await asyncio.sleep(0.35)

async def _0x24(browser, c_date, sec, t_str, n_vn, tz, is_st, cur_ls):
    s_o, s_s, s_t, s_d = _CFG["s_orig"], _CFG["s_stn"], _CFG["s_trp"], _CFG["s_dt"]
    tm_str = (n_vn + timedelta(days=1)).strftime("%Y-%m-%d")

    stop_hhmm = "23:59"
    if is_st:
        if c_date == tm_str:
            stop_hhmm = "03:30"
        elif c_date == t_str:
            stop_dt = n_vn + timedelta(hours=2)
            if stop_dt.strftime("%Y-%m-%d") == t_str:
                stop_hhmm = stop_dt.strftime("%H:%M")

    for attempt in range(3):
        ctx = await browser.new_context(user_agent=_CFG["ua"], viewport={"width": 1440, "height": 900})
        page = await ctx.new_page()
        try:
            await page.goto(_CFG["src_url"], wait_until="domcontentloaded", timeout=40000)
            await page.wait_for_selector(s_o, state="attached", timeout=25000)
            await asyncio.sleep(0.5)

            await page.evaluate(f"""(td) => {{
                const inp = document.querySelector('{s_d}, [name$="datetimepicker1"]');
                if (inp && inp.value !== td) {{
                    inp.value = td;
                    inp.dispatchEvent(new Event('change', {{ bubbles: true }}));
                }}
            }}""", c_date)
            await asyncio.sleep(0.3)

            await _0x23(page, s_o, "SGN")
            if sec["s"] != "DOM":
                await _0x23(page, s_s, sec["s"])
            if sec["t"] != "D":
                await _0x23(page, s_t, sec["t"])
            elif c_date != t_str and sec["s"] == "DOM":
                await _0x23(page, s_t, "A")
                await _0x23(page, s_t, "D")

            for _ in range(3):
                st_chk = await page.evaluate(f"""() => {{
                    const prm = window.Sys && window.Sys.WebForms && window.Sys.WebForms.PageRequestManager && window.Sys.WebForms.PageRequestManager.getInstance();
                    const busy = prm ? prm.get_isInAsyncPostBack() : false;
                    const o = document.querySelector('{s_o}');
                    const s = document.querySelector('{s_s}');
                    const t = document.querySelector('{s_t}');
                    const d = document.querySelector('{s_d}, [name$="datetimepicker1"]');
                    const ths = Array.from(document.querySelectorAll('.c-table1 table thead tr th')).map(th => th.innerText.trim().toLowerCase()).join(' ');
                    return {{
                        busy,
                        orig: o ? o.value : '',
                        stn: s ? s.value : '',
                        trp: t ? t.value : '',
                        dt: d ? d.value.trim() : '',
                        hdr: ths
                    }};
                }}""")
                if st_chk.get("busy"):
                    await asyncio.sleep(0.8)
                    continue
                if st_chk.get("dt") and st_chk.get("dt") != c_date:
                    await page.evaluate(f"""(td) => {{
                        const inp = document.querySelector('{s_d}, [name$="datetimepicker1"]');
                        if (inp) {{ inp.value = td; inp.dispatchEvent(new Event('change', {{ bubbles: true }})); }}
                    }}""", c_date)
                    await asyncio.sleep(0.4)
                if st_chk.get("orig") != "SGN":
                    await _0x23(page, s_o, "SGN")
                    continue
                if st_chk.get("stn") != sec["s"]:
                    await _0x23(page, s_s, sec["s"])
                    continue
                hdr = st_chk.get("hdr") or ""
                wrong_dir = (sec["dt"] == "Arrival" and "destination" in hdr and "from" not in hdr) or \
                            (sec["dt"] == "Departure" and "from" in hdr and "destination" not in hdr)
                if st_chk.get("trp") != sec["t"] or wrong_dir:
                    await _0x23(page, s_t, sec["t"])
                    continue
                break

            lc = 0
            while True:
                if is_st and stop_hhmm != "23:59":
                    last_t = await page.evaluate("""() => {
                        const table = document.querySelector('.c-table1 table');
                        if (!table) return '';
                        const rows = table.querySelectorAll('tbody tr');
                        if (!rows || rows.length === 0) return '';
                        const td = rows[rows.length - 1].querySelector('td');
                        return td ? td.innerText.trim() : '';
                    }""")
                    if re.match(r"^\d{2}:\d{2}$", last_t):
                        if c_date == tm_str and last_t >= "03:30":
                            break
                        elif c_date == t_str and lc >= 1 and last_t >= stop_hhmm and last_t >= "04:00":
                            break

                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(0.25)

                btn = page.locator(".c-btn1:not(.hidden):visible, span.c-btn1:not(.hidden):visible")
                if await btn.count() > 0 and await btn.first.is_visible():
                    lc += 1
                    try:
                        prc = await page.locator(".c-table1 table tbody tr").count()
                        await btn.first.scroll_into_view_if_needed()
                        await btn.first.click(timeout=2500)
                        for _ in range(12):
                            await asyncio.sleep(0.18)
                            if await page.locator(".c-table1 table tbody tr").count() > prc:
                                break
                    except Exception:
                        break
                    if lc >= 20:
                        break
                else:
                    break

            tdata = await page.evaluate(f"""() => {{
                const o = document.querySelector('{s_o}');
                const s = document.querySelector('{s_s}');
                const t = document.querySelector('{s_t}');
                const table = document.querySelector('.c-table1 table');
                if (!table) return {{ headers: [], rows: [], orig: '', stn: '', trp: '' }};
                const ths = Array.from(table.querySelectorAll('thead tr th'));
                const headers = ths.map(th => th.innerText.trim().toLowerCase());
                const trs = Array.from(table.querySelectorAll('tbody tr'));
                const rows = trs.map(tr => Array.from(tr.querySelectorAll('td')).map(td => td.innerText.trim()));
                return {{
                    headers,
                    rows,
                    orig: o ? o.value : '',
                    stn: s ? s.value : '',
                    trp: t ? t.value : ''
                }};
            }}""")

            if tdata.get("orig") != "SGN" or tdata.get("stn") != sec["s"] or tdata.get("trp") != sec["t"]:
                raise ValueError(f"VIAGS_FILTER_MISMATCH({tdata.get('orig')}/{tdata.get('stn')}/{tdata.get('trp')})")

            hdrs = tdata.get("headers", [])
            hdr_joined = " ".join(hdrs)
            if (sec["dt"] == "Arrival" and "destination" in hdr_joined and "from" not in hdr_joined) or \
               (sec["dt"] == "Departure" and "from" in hdr_joined and "destination" not in hdr_joined):
                raise ValueError("VIAGS_HEADER_MISMATCH")

            rows = tdata.get("rows", [])
            s_fl = []
            instant_live_push = {}
            instant_deltas_push = {}

            for tds in rows:
                if not tds or len(tds) < 5: continue
                cmap = { (hdrs[i] if i < len(hdrs) else f"c_{i}"): v for i, v in enumerate(tds) }
                rtxt = " ".join(cmap.values()).upper()
                fno = cmap.get("flights", "").replace(" ", "").upper()
                aln = cmap.get("airlines", "")
                iv = fno.startswith("VN") or "VIETNAM AIRLINES" in aln.upper() or "VIETNAM AIRLINES" in rtxt
                if not iv:
                    mvn = re.search(r'\b(VN\s*\d{2,4})\b', rtxt)
                    if mvn:
                        iv = True
                        fno = mvn.group(1).replace(" ", "")
                if iv and fno:
                    rt = (cmap.get("destination", "") if sec["dt"] == "Departure" else cmap.get("from", "")).strip()
                    if not rt:
                        continue
                    if not _is_valid_sgn_route(rt):
                        raise ValueError(f"WRONG_AIRPORT_DETECTED({rt})")

                    gt = (cmap.get("gate", "--") if sec["dt"] == "Departure" else "--") or "--"
                    bt = (cmap.get("baggage belts", cmap.get("belt", "--")) if sec["dt"] == "Arrival" else "--") or "--"
                    rm = cmap.get("remarks", "Normal").strip() or "Normal"
                    if not _is_valid_dir_remark(rm, sec["dt"]):
                        continue

                    sc = cmap.get("scheduled", "--:--")
                    est_t = cmap.get("estimated", sc)

                    instant_live_push[fno] = rm

                    delta_payload = { "rem": rm, "est": est_t }
                    if sec["dt"] == "Departure" and gt != "--":
                        delta_payload["gate"] = gt
                    elif sec["dt"] == "Arrival" and bt != "--":
                        delta_payload["belt"] = bt
                    instant_deltas_push[fno] = delta_payload

                    s_fl.append({
                        "date": c_date,
                        "scheduled": sc,
                        "estimated": est_t,
                        "destination_or_from": rt,
                        "route": rt,
                        "airline": "Vietnam Airlines",
                        "flight_no": fno,
                        "gate": gt,
                        "belt": bt,
                        "remarks": rm,
                        "flight_type": sec["ft"],
                        "direction": sec["dt"],
                        "airport": "SGN"
                    })

            if instant_live_push:
                try:
                    db.reference(f"{_CFG['b_ls']}/{c_date}").update(instant_live_push)
                except Exception:
                    pass
            if instant_deltas_push:
                try:
                    db.reference(f"live_deltas/{c_date}").update(instant_deltas_push)
                except Exception:
                    pass

            print(f"[SYS-CORE] Node [{c_date} | {sec['ft']}-{sec['dt']}]: {len(s_fl)} flights (loads: {lc}).")
            await ctx.close()
            return (sec["dt"], sec["ft"]), s_fl
        except Exception as e:
            print(f"[SYS-CORE] Warn [{sec['ft']}-{sec['dt']}] attempt {attempt+1}: {type(e).__name__} ({e})")
            try: await ctx.close()
            except Exception: pass
            await asyncio.sleep(1.2)
    return (sec["dt"], sec["ft"]), []

async def _main():
    job_start_t = time.time()
    _0x10()
    tz = pytz.timezone("Asia/Ho_Chi_Minh")
    n_vn = datetime.now(tz)
    y_str = (n_vn - timedelta(days=1)).strftime("%Y-%m-%d")
    t_str = n_vn.strftime("%Y-%m-%d")
    tm_str = (n_vn + timedelta(days=1)).strftime("%Y-%m-%d")
    da_str = (n_vn + timedelta(days=2)).strftime("%Y-%m-%d")

    is_overnight_shift = (n_vn.hour < 4)
    is_evening_shift = (n_vn.hour >= 16)
    t_dates = [y_str, t_str, tm_str, da_str] if is_overnight_shift else [t_str, tm_str, da_str]
    raw_mode = os.environ.get("SCRAPE_MODE", "auto_offline")

    if raw_mode in ("auto_offline", "status_only"):
        mode = "scheduled_auto" if _should_run_full_3days() else "status_only"
    else:
        mode = raw_mode

    _set_system_lock(True, mode)

    try:
        try:
            db.reference(f"{_CFG['b_ls']}/{da_str}").delete()
            db.reference(f"{_CFG['b_eta']}/{da_str}").delete()
            db.reference(f"live_deltas/{da_str}").delete()
        except Exception:
            pass

        if mode == "fr24_only":
            _0x22(t_dates, n_vn)
            _set_system_lock(False, mode)
            return

        is_st = (mode == "status_only")
        if is_st:
            if is_overnight_shift:
                s_dates = [y_str, t_str]
            elif is_evening_shift:
                s_dates = [t_str, tm_str]
            else:
                s_dates = [t_str]
        elif mode == "today_only":
            active_dates = [y_str, t_str] if is_overnight_shift else [t_str]
            _0x22(active_dates + [tm_str], n_vn)
            s_dates = active_dates + [tm_str, da_str] if not _0x17(da_str) else active_dates
        else:
            s_dates = ([y_str] if is_overnight_shift else []) + [t_str, tm_str, da_str]

        secs = [
            {"s": "DOM", "t": "D", "ft": "Domestic", "dt": "Departure"},
            {"s": "DOM", "t": "A", "ft": "Domestic", "dt": "Arrival"},
            {"s": "INT", "t": "D", "ft": "International", "dt": "Departure"},
            {"s": "INT", "t": "A", "ft": "International", "dt": "Arrival"}
        ]

        async with async_playwright() as p:
            br = await p.chromium.launch(headless=True)
            for cd in s_dates:
                cls = _0x18(cd) if cd <= t_str else {}
                res = await asyncio.gather(*[_0x24(br, cd, sc, t_str, n_vn, tz, is_st, cls) for sc in secs])
                rmap = {k: fl for k, fl in res if fl}
                if rmap:
                    _0x20(cd, rmap, tz, is_st=is_st)

            _0x22(list(dict.fromkeys(s_dates + [tm_str])), datetime.now(tz))

            elapsed_pass1 = time.time() - job_start_t
            if is_st and elapsed_pass1 < 38.0:
                print(f"[SYS-CORE] Pass 1 finished in {round(elapsed_pass1, 1)}s. Waiting 18s for Pass 2...")
                await asyncio.sleep(18.0)
                n_vn_p2 = datetime.now(tz)
                cls_p2 = _0x18(t_str)
                res_p2 = await asyncio.gather(*[_0x24(br, t_str, sc, t_str, n_vn_p2, tz, True, cls_p2) for sc in secs])
                rmap_p2 = {k: fl for k, fl in res_p2 if fl}
                if rmap_p2:
                    _0x20(t_str, rmap_p2, tz, is_st=True)

            await br.close()

        if mode == "scheduled_auto":
            _0x21(n_vn)
            _set_system_lock(False, mode, is_full_done=True)
        else:
            _set_system_lock(False, mode, is_full_done=False)

        total_elapsed = round(time.time() - job_start_t, 1)
        print(f"[SYS-CORE] Execution cycle [{mode}] completed in {total_elapsed}s.")
    except Exception:
        _set_system_lock(False, mode)
        raise

if __name__ == "__main__":
    asyncio.run(_main())
