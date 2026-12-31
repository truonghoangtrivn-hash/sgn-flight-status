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
    "Ly93d3cudmlhZ3Mudm4vZW4tVVMvZmxpZ2h0LXNjaGVkdWxlcyIsICJzcmNfdXJs"
    "X3ZuIjogImh0dHBzOi8vd3d3LnZpYWdzLnZuL3ZpLVZOL2xpY2gtYmF5IiwgInNf"
    "b3JpZyI6ICJjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxPcmlnaW5hbCIsICJz"
    "X3N0biI6ICJjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxTdGF0aW9uIiwgInNf"
    "dHJwIjogImN0bDAwX21haW5Db250ZW50X2N0bDAwX2RkbFRyaXAiLCAic19kdCI6"
    "ICJjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kYXRldGltZXBpY2tlcjEiLCAiYl9k"
    "cyI6ICJkYWlseV9zY2hlZHVsZXMiLCAiYl9ldGEiOiAiZnIyNF9ldGFzIiwgImJf"
    "bHMiOiAibGl2ZV9zdGF0dXNlcyJ9"
).decode("utf-8"))

_DEP_ONLY_KW = ["DEPARTED", "BOARDING", "TAKE OFF", "CHECK-IN", "GATE CLOSED", "FINAL CALL"]
_ARR_ONLY_KW = ["LANDED", "LANDING", "ARRIVED", "ARRIVAL", "APPROACH"]

def _is_valid_dir_remark(rem, s_dir):
    ru = (rem or "").upper()
    if s_dir == "Arrival":
        for k in _DEP_ONLY_KW:
            if k in ru: return False
    elif s_dir == "Departure":
        for k in _ARR_ONLY_KW:
            if k in ru: return False
    return True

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

def _is_in_priority_window(c_date, sched_str, est_str, n_vn, tz):
    now_mins = n_vn.hour * 60 + n_vn.minute
    for t_s in [sched_str, est_str]:
        if t_s and re.match(r"^\d{2}:\d{2}$", t_s):
            try:
                h, m = map(int, t_s.split(":"))
                f_mins = h * 60 + m
                diff = abs(f_mins - now_mins)
                if diff > 720:
                    diff = 1440 - diff
                if diff <= 90:
                    return True
            except Exception:
                pass
    return False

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
        lock_node = "system_lock_fr24" if mode_str == "fr24_only" else "system_lock"
        db.reference(lock_node).update(payload)
    except Exception:
        pass

def _should_run_full_3days():
    try:
        lk = db.reference("system_lock").get()
        if not isinstance(lk, dict):
            return True
        last_full = int(lk.get("last_full_ms") or 0)
        now_ms = int(time.time() * 1000)
        return (now_ms - last_full) >= 2700000
    except Exception:
        return True

def _should_run_fr24_in_viags(max_age_sec=60):
    try:
        lk = db.reference("system_lock_fr24").get()
        if not isinstance(lk, dict):
            return True
        now_ms = int(time.time() * 1000)
        if lk.get("running") and (now_ms - int(lk.get("started_ms") or 0) < 120000):
            return False
        last_fin = int(lk.get("finished_ms") or 0)
        return (now_ms - last_fin) >= (max_age_sec * 1000)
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
        if not fn or not rt or rt == "--":
            continue
        if not _is_valid_dir_remark(rm, sd):
            continue
        k = (sd, st, fn, it.get("scheduled", ""))
        if k not in seen_keys:
            seen_keys.add(k)
            ex_l.append(it)
            ex_lookup[(sd, st, fn)] = it

    ls_ref = db.reference(f"{_CFG['b_ls']}/{d}")
    ls_map = ls_ref.get()
    if not isinstance(ls_map, dict): ls_map = {}

    n_vn = datetime.now(tz)
    t_str = n_vn.strftime("%Y-%m-%d")
    now_hm = n_vn.strftime("%H:%M")
    is_fut = (d > t_str)

    if is_st:
        flook = {}
        st_up = {}
        for (sd, st), fl in res_map.items():
            for f in fl:
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                rm = (f.get("remarks") or "Normal").strip()
                if fn and _is_valid_dir_remark(rm, sd):
                    flook[(sd, st, fn)] = f
                    st_up[fn] = rm

        cnt = 0
        for it in ex_l:
            sd, st = it.get("direction"), it.get("flight_type")
            fn = (it.get("flight_no") or "").replace(" ", "").upper()
            k = (sd, st, fn)
            if k in flook:
                nf = flook[k]

                _track_hist_with_time(it, nf, "scheduled", "h_sched", ["--:--", "--", ""], now_hm)
                _track_hist_with_time(it, nf, "estimated", "h_est", ["--:--", "--", ""], now_hm)
                if sd == "Departure":
                    _track_hist_with_time(it, nf, "gate", "h_gate", ["--", ""], now_hm)
                if sd == "Arrival":
                    _track_hist_with_time(it, nf, "belt", "h_belt", ["--", ""], now_hm)

                if nf.get("estimated") and nf.get("estimated") != "--:--":
                    it["estimated"] = nf["estimated"]
                if sd == "Departure" and nf.get("gate") and nf.get("gate") != "--":
                    it["gate"] = nf["gate"]
                if sd == "Arrival" and nf.get("belt") and nf.get("belt") != "--":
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
            sch = f.get("scheduled", "--:--")
            if not _is_valid_dir_remark(f.get("remarks"), sd):
                continue

            k = (sd, st, fn)
            if k in ex_lookup:
                old_it = ex_lookup[k]
                _track_hist_with_time(old_it, f, "scheduled", "h_sched", ["--:--", "--", ""], now_hm)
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
                    max_deep_h = 2.5 if (f.get("flight_type") or "Domestic").upper() == "DOMESTIC" else 5.0
                    if -1.5 <= diff_h <= max_deep_h:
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

async def _0x23(page, sel_id, val, force=False):
    sel = f"#{sel_id}"
    await page.wait_for_selector(sel, state="attached", timeout=20000)
    if not force:
        try:
            cur_val = await page.eval_on_selector(sel, "el => el.value")
            if str(cur_val) == str(val):
                return False
        except Exception:
            pass
    try:
        async with page.expect_response(lambda r: ("flight-schedules" in r.url or "lich-bay" in r.url) and r.request.method == "POST", timeout=15000):
            await page.select_option(sel, value=val)
        await asyncio.sleep(0.8)
    except Exception:
        await asyncio.sleep(1.2)
    return True

async def _set_viags_date(page, dt_id, target_date):
    sel = f"#{dt_id}"
    await page.wait_for_selector(sel, state="attached", timeout=20000)
    cur_dt = await page.eval_on_selector(sel, "el => (el.value || '').trim()")
    fmt_dt = target_date
    if "/" in cur_dt:
        y, m, d = target_date.split("-")
        fmt_dt = f"{d}/{m}/{y}"
    if cur_dt == fmt_dt:
        return False
    try:
        async with page.expect_response(lambda r: ("flight-schedules" in r.url or "lich-bay" in r.url) and r.request.method == "POST", timeout=12000):
            await page.evaluate("""({sel, td}) => {
                const inp = document.querySelector(sel);
                if (inp) {
                    inp.value = td;
                    inp.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }""", {"sel": sel, "td": fmt_dt})
        await asyncio.sleep(0.8)
    except Exception:
        await asyncio.sleep(1.2)
    return True

async def _get_tbl_stats(page):
    return await page.evaluate("""() => {
        const tbl = document.querySelector('.c-table1 table') || document.querySelector('table');
        if (!tbl) return { count: 0, last_t: '' };
        const rows = tbl.querySelectorAll('tbody tr');
        const cnt = rows.length;
        let last_t = '';
        if (cnt > 0) {
            const td = rows[cnt - 1].querySelector('td');
            last_t = td ? td.innerText.trim() : '';
        }
        return { count: cnt, last_t };
    }""")

async def _scrape_section_on_page(page, c_date, sec, t_str, n_vn, tz, is_st, cur_ls):
    s_o, s_s, s_t = _CFG["s_orig"], _CFG["s_stn"], _CFG["s_trp"]
    tm_str = (n_vn + timedelta(days=1)).strftime("%Y-%m-%d")

    stop_hhmm = "23:59"
    if is_st:
        if c_date == tm_str:
            stop_hhmm = "03:30"
        elif c_date == t_str:
            stop_dt = n_vn + timedelta(hours=2)
            if stop_dt.strftime("%Y-%m-%d") == t_str:
                stop_hhmm = stop_dt.strftime("%H:%M")

    # Chỉ chọn các bộ lọc khi giá trị thay đổi để tránh treo timeout
    await _0x23(page, s_o, "SGN")
    await _0x23(page, s_s, sec["s"])
    await _0x23(page, s_t, sec["t"])

    # Xác minh chắc chắn dropdown và tiêu đề cột ĐANG HIỂN THỊ đã khớp đúng chiều (DEP/ARR)
    for _ in range(3):
        state = await page.evaluate("""({so, ss, st}) => {
            const vo = document.querySelector('#' + so)?.value || '';
            const vs = document.querySelector('#' + ss)?.value || '';
            const vt = document.querySelector('#' + st)?.value || '';
            const tbl = document.querySelector('.c-table1 table') || document.querySelector('table');
            const ths = tbl ? Array.from(tbl.querySelectorAll('thead tr th')) : [];
            const headerText = ths
                .filter(th => th.offsetParent !== null && window.getComputedStyle(th).display !== 'none')
                .map(th => th.innerText.trim().toLowerCase())
                .join(' ');
            return { vo, vs, vt, headerText };
        }""", {"so": s_o, "ss": s_s, "st": s_t})

        need_retry = False
        if state["vo"] != "SGN":
            await _0x23(page, s_o, "SGN", force=True)
            need_retry = True
        if state["vs"] != sec["s"]:
            await _0x23(page, s_s, sec["s"], force=True)
            need_retry = True
        if state["vt"] != sec["t"]:
            await _0x23(page, s_t, sec["t"], force=True)
            need_retry = True

        ht = state["headerText"]
        if sec["dt"] == "Arrival" and "destination" in ht and "from" not in ht:
            await _0x23(page, s_t, "A", force=True)
            need_retry = True
        elif sec["dt"] == "Departure" and "from" in ht and "destination" not in ht:
            await _0x23(page, s_t, "D", force=True)
            need_retry = True

        if not need_retry:
            break
        await asyncio.sleep(0.5)

    lc = 0
    stalled_cnt = 0
    while True:
        stats = await _get_tbl_stats(page)
        last_t = stats.get("last_t", "")
        if is_st and stop_hhmm != "23:59":
            if re.match(r"^\d{2}:\d{2}$", last_t):
                if c_date == tm_str and last_t >= "03:30":
                    break
                elif c_date == t_str and lc >= 1 and last_t >= stop_hhmm and last_t >= "04:00":
                    break

        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(0.3)

        btn = page.locator(".c-btn1:not(.hidden):visible, span.c-btn1:not(.hidden):visible")
        if await btn.count() == 0:
            await asyncio.sleep(0.8)

        if await btn.count() > 0 and await btn.first.is_visible():
            lc += 1
            try:
                prc = stats.get("count", 0)
                btn_el = btn.first
                await btn_el.scroll_into_view_if_needed()
                await asyncio.sleep(0.2)
                try:
                    await btn_el.click(timeout=6000, force=True)
                except Exception:
                    await btn_el.evaluate("el => el.click()")

                loaded_more = False
                for _ in range(35):
                    await asyncio.sleep(0.25)
                    new_stats = await _get_tbl_stats(page)
                    if new_stats.get("count", 0) > prc:
                        loaded_more = True
                        await asyncio.sleep(0.25)
                        break
                if not loaded_more:
                    stalled_cnt += 1
                    print(f"[SYS-CORE][DIAG] Load more did not increase rows ({prc}) on {c_date} {sec['ft']}-{sec['dt']} (try {stalled_cnt})")
                    if stalled_cnt >= 2:
                        break
                else:
                    stalled_cnt = 0
            except Exception as ex:
                print(f"[SYS-CORE][DIAG] Load more err on {c_date} {sec['ft']}-{sec['dt']}: {type(ex).__name__}")
                break
            if lc >= 35:
                break
        else:
            break

    tdata = await page.evaluate("""() => {
        const tbl = document.querySelector('.c-table1 table') || document.querySelector('table');
        if (!tbl) return { headers: [], rows: [] };
        const ths = Array.from(tbl.querySelectorAll('thead tr th'));
        const headers = ths.map(th => th.innerText.trim().toLowerCase().replace(/\\s+/g, ' '));
        const trs = Array.from(tbl.querySelectorAll('tbody tr'));
        const rows = trs.map(tr => Array.from(tr.querySelectorAll('td')).map(td => td.innerText.trim()));
        return { headers, rows };
    }""")

    hdrs = tdata.get("headers", [])
    rows = tdata.get("rows", [])
    s_fl = []
    instant_live_push = {}
    instant_deltas_push = {}

    for tds in rows:
        if not tds or len(tds) < 5: continue
        cmap = { (hdrs[i] if i < len(hdrs) else f"c_{i}"): v for i, v in enumerate(tds) }
        rtxt = " ".join(cmap.values()).upper()
        fno = (cmap.get("flights") or cmap.get("flight") or cmap.get("chuyến bay") or "").replace(" ", "").upper()
        aln = (cmap.get("airlines") or cmap.get("airline") or cmap.get("hãng") or "")
        iv = fno.startswith("VN") or "VIETNAM AIRLINES" in aln.upper() or "VIETNAM AIRLINES" in rtxt
        if not iv:
            mvn = re.search(r'\b(VN\s*\d{2,4})\b', rtxt)
            if mvn:
                iv = True
                fno = mvn.group(1).replace(" ", "")
        if iv and fno:
            if sec["dt"] == "Departure":
                rt = (cmap.get("destination") or cmap.get("to") or cmap.get("nơi đến") or "").strip()
            else:
                rt = (cmap.get("from") or cmap.get("origin") or cmap.get("nơi đi") or "").strip()
            if not rt:
                continue

            gt = (cmap.get("gate") or cmap.get("cửa") or "--") if sec["dt"] == "Departure" else "--"
            gt = gt or "--"
            bt = (cmap.get("baggage belts") or cmap.get("belt") or cmap.get("baggage") or cmap.get("băng chuyền") or "--") if sec["dt"] == "Arrival" else "--"
            bt = bt or "--"
            rm = (cmap.get("remarks") or cmap.get("status") or cmap.get("ghi chú") or "Normal").strip() or "Normal"
            if not _is_valid_dir_remark(rm, sec["dt"]):
                continue

            sc = (cmap.get("scheduled") or cmap.get("sta") or cmap.get("std") or "--:--").strip()
            est_t = (cmap.get("estimated") or cmap.get("eta") or cmap.get("etd") or sc).strip()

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

    if len(s_fl) == 0 and len(rows) > 0:
        print(f"[SYS-CORE][DIAG] {c_date} | {sec['ft']}-{sec['dt']}: rows={len(rows)}, hdrs={hdrs}, sample={rows[0]}")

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
    return s_fl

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
    is_late_evening = (n_vn.hour >= 22) or (n_vn.hour == 21 and n_vn.minute >= 30)
    
    t_dates = [y_str, t_str, tm_str, da_str] if is_overnight_shift else [t_str, tm_str, da_str]
    raw_mode = os.environ.get("SCRAPE_MODE", "auto_offline")

    # TỰ ĐỘNG BẢO ĐẢM KHO: KIỂM TRA ĐỦ CẢ 4 MỤC (DOM/INTL x DEP/ARR) VÀ 2 NGÀY TỚI
    today_fl = _0x17(t_str)
    dom_dep_cnt = sum(1 for x in today_fl if x.get("direction") == "Departure" and x.get("flight_type") == "Domestic")
    dom_arr_cnt = sum(1 for x in today_fl if x.get("direction") == "Arrival" and x.get("flight_type") == "Domestic")
    intl_dep_cnt = sum(1 for x in today_fl if x.get("direction") == "Departure" and x.get("flight_type") == "International")
    intl_arr_cnt = sum(1 for x in today_fl if x.get("direction") == "Arrival" and x.get("flight_type") == "International")
    missing_today_data = (dom_dep_cnt < 15) or (dom_arr_cnt < 15) or (intl_dep_cnt < 10) or (intl_arr_cnt < 10)
    missing_future_data = (len(_0x17(tm_str)) == 0) or (len(_0x17(da_str)) == 0)

    if raw_mode == "auto_offline":
        mode = "scheduled_auto" if (_should_run_full_3days() or missing_future_data or missing_today_data) else "status_only"
    else:
        mode = raw_mode

    if mode == "status_only" and (missing_future_data or missing_today_data):
        mode = "scheduled_auto"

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
            total_elapsed = round(time.time() - job_start_t, 1)
            print(f"[SYS-CORE] Execution cycle [{mode}] completed in {total_elapsed}s.")
            return

        is_st = (mode == "status_only")
        if is_st:
            if is_overnight_shift:
                s_dates = [y_str, t_str]
            elif is_late_evening:
                s_dates = [t_str, tm_str]
            else:
                s_dates = [t_str]
        elif mode == "today_only":
            s_dates = [t_str]
        else:
            s_dates = [t_str, tm_str, da_str]

        secs = [
            {"s": "DOM", "t": "D", "ft": "Domestic", "dt": "Departure"},
            {"s": "DOM", "t": "A", "ft": "Domestic", "dt": "Arrival"},
            {"s": "INT", "t": "D", "ft": "International", "dt": "Departure"},
            {"s": "INT", "t": "A", "ft": "International", "dt": "Arrival"}
        ]

        # BẬT CHẾ ĐỘ NGỤY TRANG + CHẶN ẢNH/FONT ĐỂ TẢI VIAGS SIÊU NHANH
        async with async_playwright() as p:
            br = await p.chromium.launch(
                headless=True,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage"
                ]
            )
            ctx = await br.new_context(
                user_agent=_CFG["ua"],
                viewport={"width": 1440, "height": 900},
                locale="vi-VN",
                timezone_id="Asia/Ho_Chi_Minh",
                ignore_https_errors=True
            )
            await ctx.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            page = await ctx.new_page()

            async def _block_heavy_assets(route):
                if route.request.resource_type in ("image", "media", "font"):
                    await route.abort()
                else:
                    await route.continue_()
            await page.route("**/*", _block_heavy_assets)

            gateways = [_CFG["src_url"], _CFG["src_url_vn"]]
            working_gw = None
            for gw in gateways:
                for try_i in range(2):
                    try:
                        await page.goto(gw, wait_until="commit", timeout=25000)
                        await page.wait_for_selector(f"#{_CFG['s_orig']}", state="attached", timeout=20000)
                        working_gw = gw
                        print(f"[SYS-CORE] Connected successfully to VIAGS portal.")
                        break
                    except Exception as ex:
                        print(f"[SYS-CORE] Gateway try {try_i+1} fail: {type(ex).__name__}")
                        await asyncio.sleep(2.0)
                if working_gw:
                    break

            if not working_gw:
                print("[SYS-CORE] Err: VIAGS server is blocking international IP or offline.")
                await ctx.close()
                await br.close()
                _set_system_lock(False, mode)
                return

            first_visit = True
            for cd in s_dates:
                cls = _0x18(cd) if cd <= t_str else {}
                rmap = {}

                for sc in secs:
                    if not first_visit:
                        reloaded = False
                        for _ in range(2):
                            try:
                                await page.goto(working_gw, wait_until="commit", timeout=25000)
                                await page.wait_for_selector(f"#{_CFG['s_orig']}", state="attached", timeout=20000)
                                reloaded = True
                                break
                            except Exception:
                                await asyncio.sleep(1.5)
                        if not reloaded:
                            continue
                    first_visit = False

                    await _set_viags_date(page, _CFG["s_dt"], cd)
                    fl_list = await _scrape_section_on_page(page, cd, sc, t_str, n_vn, tz, is_st, cls)
                    if fl_list:
                        rmap[(sc["dt"], sc["ft"])] = fl_list

                if rmap:
                    _0x20(cd, rmap, tz, is_st=is_st)

            await ctx.close()
            await br.close()

        # CHỈ QUÉT FR24 DỰ PHÒNG NẾU LUỒNG RIÊNG FR24 CHƯA CHẠY TRONG 60s GẦN NHẤT
        if _should_run_fr24_in_viags(60):
            _0x22(s_dates + [tm_str], datetime.now(tz))
        else:
            print("[SYS-CORE] Skipped inline FR24 (freshly synced by dedicated worker).")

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
