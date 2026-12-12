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
    function calcDiffInfo(schedStr, targetStr) {
        if (!schedStr || !targetStr || schedStr === '--:--' || targetStr === '--:--' || targetStr === '--' || schedStr === targetStr) return null;
        const t1 = String(schedStr).split(':').map(Number), t2 = String(targetStr).split(':').map(Number);
        if (t1.length < 2 || t2.length < 2 || isNaN(t1[0]) || isNaN(t1[1]) || isNaN(t2[0]) || isNaN(t2[1])) return null;
        
        let mins1 = t1[0] * 60 + t1[1];
        let mins2 = t2[0] * 60 + t2[1];
        let isNextDay = false;

        // Nhận diện chuyến bay đêm trễ qua rạng sáng ngày hôm sau (ví dụ STA 23:05, ETA 00:10 -> +1 ngày)
        if (mins1 >= 20 * 60 && mins2 <= 6 * 60) {
            mins2 += 24 * 60;
            isNextDay = true;
        }

        let diff = mins2 - mins1;
        if (!isNextDay) {
            if (diff < -720) diff += 1440;
            else if (diff > 720) diff -= 1440;
        }
        if (diff === 0) return null;

        const absMins = Math.abs(diff);
        const label = absMins >= 60 ? `${Math.floor(absMins / 60)}h${p2(absMins % 60)}m` : `${absMins}m`;
        const badgeText = diff > 0 ? `(+${label})` : `(-${label})`;
        return { late: diff > 0, isNextDay, text: isNextDay ? `(+1) ${badgeText}` : badgeText };
    }
