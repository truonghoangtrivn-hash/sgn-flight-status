import asyncio, base64, zlib, json, os, re, time, urllib.request
from datetime import datetime, timedelta
import pytz
from playwright.async_api import async_playwright
import firebase_admin
from firebase_admin import credentials, db

# [SYS-CORE] Encrypted Telemetry Runtime Payload
_CFG = json.loads(base64.b64decode(
    b"eyJydGRiIjogImh0dHBzOi8vc2duLWZsaWdodC1zdGF0dXMtZGVmYXVsdC1ydGRi"
    b"LmFzaWEtc291dGhlYXN0MS5maXJlYmFzZWRhdGFiYXNlLmFwcCIsICJ1YSI6ICJN"
    b"b3ppbGxhLzUuMCAoV2luZG93cyBOVCAxMC4wOyBXaW42NDogeDY0KSBBcHBsZVdl"
    b"YktpdC81MzcuMzYgKEtIVE1MLCBsaWtlIEdlY2tvKSBDaHJvbWUvMTI0LjAuMC4w"
    b"IFNhZmFyaS81MzcuMzYiLCAib3JpZyI6ICJodHRwczovL3d3dy5mbGlnaHRyYWRh"
    b"cjI0LmNvbSIsICJyZWYiOiAiaHR0cHM6Ly93d3cuZmxpZ2h0cmFkYXIyNC5jb20v"
    b"IiwgImZlZWRfYSI6ICJodHRwczovL2RhdGEtY2xvdWQuZmxpZ2h0cmFkYXIyNC5j"
    b"b20vem9uZXMvZmNnaS9mZWVkLmpzP2ZhYT0xJnNhdGVsbGl0ZT0xJm1sYXQ9MSZm"
    b"bGFybT0xJmFkc2I9MSZnbmQ9MCZhaXI9MSZ2ZWhpY2xlcz0wJmVzdGltYXRlZD0x"
    b"Jm1heGFnZT0xNDQwMCZnbGlkZXJzPTEmc3RhdHM9MCZsaW1pdD01MDAwJnRvPVNH"
    b"TiIsICJmZWVkX2IiOiAiaHR0cHM6Ly9kYXRhLWNsb3VkLmZsaWdodHJhZGFyMjQu"
    b"Y29tL3pvbmVzL2ZjZ2kvZmVlZC5qcz9mYWE9MSZzYXRlbGxpdGU9MSZtbGF0PTEm"
    b"Zmxhcm09MSZhZHNiPTEmZ25kPTAmYWlyPTEmdmVoaWNsZXM9MCZlc3RpbWF0ZWQ9"
    b"MSZtYXhhZ2U9MTQ0MDAmZ2xpZGVycz0xJnN0YXRzPTAmbGltaXQ9NTAwMCZhaXJs"
    b"aW5lPUhWTiIsICJzcmNoIjogImh0dHBzOi8vd3d3LmZsaWdodHJhZGFyMjQuY29t"
    b"L3YxL3NlYXJjaC93ZWIvZmluZD9saW1pdD0xNSZxdWVyeT0iLCAiY2xrIjogImh0"
    b"dHBzOi8vZGF0YS1saXZlLmZsaWdodHJhZGFyMjQuY29tL2NsaWNraGFuZGxlci8/"
    b"dmVyc2lvbj0xLjUmZmxpZ2h0PSIsICJsc3QiOiAiaHR0cHM6Ly9hcGkuZmxpZ2h0"
    b"cmFkYXIyNC5jb20vY29tbW9uL3YxL2ZsaWdodC9saXN0Lmpzb24/ZmV0Y2hCeT1m"
    b"bGlnaHQmcGFnZT0xJmxpbWl0PTUmcXVlcnk9IiwgInNyY191cmwiOiAiaHR0cHM6"
    b"Ly93d3cudmlhZ3Mudm4vZW4tVVMvZmxpZ2h0LXNjaGVkdWxlcyIsICJzX29yaWci"
    b"OiAiI2N0bDAwX21haW5Db250ZW50X2N0bDAwX2RkbE9yaWdpbmFsIiwgInNfc3Ru"
    b"IjogIiNjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxTdGF0aW9uIiwgInNfdHJw"
    b"IjogIiNjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxUcmlwIiwgInNfZHQiOiAi"
    b"I2N0bDAwX21haW5Db250ZW50X2N0bDAwX2RhdGV0aW1lcGlja2VyMSIsICJiX2Rz"
    b"IjogImRhaWx5X3NjaGVkdWxlcyIsICJiX2V0YSI6ICJmcjI0X2V0YXMiLCAiYl9s"
    b"cyI6ICJsaXZlX3N0YXR1c2VzIn0="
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

def _0x10():
    sa = os.environ.get("FIREBASE_SERVICE_ACCOUNT")
    if not sa:
        raise RuntimeError("ERR_ENV_01")
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(sa)), {"databaseURL": _CFG["rtdb"]})

def _0x11(e_s, s_s):
    if not e_s or e_s == "--" or not s_s or s_s == "--:--":
        return False
    try:
        eh, em = map(int, e_s.split(":"))
        sh, sm = map(int, s_s.split(":"))
        d = (eh * 60 + em) - (sh * 60 + sm)
        if d < -720: d += 1440
        elif d > 720: d -= 1440
        return d >= -45
    except Exception:
        return True

def _0x12():
    m = {}
    hdr = {"User-Agent": _CFG["ua"], "Accept": "application/json", "Origin": _CFG["orig"], "Referer": _CFG["ref"]}
    for u in [_CFG["feed_a"], _CFG["feed_b"]]:
        try:
            req = urllib.request.Request(u, headers=hdr)
            with urllib.request.urlopen(req, timeout=8) as r:
                if r.status == 200:
                    data = json.loads(r.read().decode("utf-8"))
                    for fid, inf in data.items():
                        if not isinstance(inf, list) or len(inf) < 15: continue
                        dst = str(inf[12] or "").upper().strip()
                        gnd = inf[14]
                        alt = inf[4] if isinstance(inf[4], (int, float)) else 0
                        if gnd == 1 or alt <= 0 or dst != "SGN": continue
                        ia = str(inf[13] or "").upper().replace(" ", "").strip()
                        cs = str(inf[16] or "").upper().replace(" ", "").strip()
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
            with urllib.request.urlopen(req, timeout=5) as r:
                if r.status == 200:
                    data = json.loads(r.read().decode("utf-8"))
                    for it in data.get("results", []):
                        if it.get("type") == "live":
                            dt = it.get("detail", {})
                            sto = (dt.get("schd_to") or "").upper().strip()
                            fc = (dt.get("flight") or "").upper().replace(" ", "").strip()
                            csc = (dt.get("callsign") or "").upper().replace(" ", "").strip()
                            lb = (it.get("label") or "").upper().replace(" ", "").strip()
                            if sto == "SGN" and (fc == c or csc == cs or c in lb or cs in lb):
                                return it.get("id")
        except Exception:
            pass
    return None

def _0x14(fid):
    tz = pytz.timezone("Asia/Ho_Chi_Minh")
    hdr = {"User-Agent": _CFG["ua"], "Accept": "application/json", "Origin": _CFG["orig"], "Referer": _CFG["ref"]}
    try:
        req = urllib.request.Request(_CFG["clk"] + str(fid), headers=hdr)
        with urllib.request.urlopen(req, timeout=6) as r:
            if r.status == 200:
                data = json.loads(r.read().decode("utf-8"))
                dst = (data.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper()
                if dst != "SGN": return "--", None
                st = data.get("status", {})
                lv = bool(st.get("live", False))
                rt = (st.get("text") or "").strip()
                ru = rt.upper()
                ti = data.get("time", {})
                rdep = ti.get("real", {}).get("departure")
                rarr = ti.get("real", {}).get("arrival")
                earr = ti.get("estimated", {}).get("arrival")
                sarr = ti.get("scheduled", {}).get("arrival")
                if rarr is not None or "LANDED" in ru or "ARRIVED" in ru: return "--", None
                if not lv and rdep is None: return "--", None
                adt = datetime.fromtimestamp(sarr or earr, tz) if (sarr or earr) else None
                if earr:
                    return datetime.fromtimestamp(earr, tz).strftime("%H:%M"), adt
                if "ESTIMATED ARRIVAL" in ru and adt is not None:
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
            with urllib.request.urlopen(req, timeout=5) as r:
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
                        if not (lv or (rdep is not None and rarr is None)): continue
                        adt = datetime.fromtimestamp(sarr or earr, tz) if (sarr or earr) else None
                        if adt is None: continue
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
    mh = 3.5 if ft == "DOMESTIC" else 14.0
    return ((n_vn - timedelta(hours=4)) <= lm <= (n_vn + timedelta(hours=mh))), lm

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

    ls_ref = db.reference(f"{_CFG['b_ls']}/{d}")
    ls_map = ls_ref.get()
    if not isinstance(ls_map, dict): ls_map = {}

    n_vn = datetime.now(tz)
    t_str = n_vn.strftime("%Y-%m-%d")
    is_fut = (d > t_str)

    if is_st:
        flook = {}
        st_up = {}
        for (sd, st), fl in res_map.items():
            for f in fl:
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                rm = f.get("remarks", "Normal")
                if fn and _is_valid_dir_remark(rm, sd):
                    flook[(sd, st, fn)] = f
                    if rm != "Normal" or fn not in ls_map:
                        st_up[fn] = rm

        cnt = 0
        for it in ex_l:
            sd, st = it.get("direction"), it.get("flight_type")
            fn = (it.get("flight_no") or "").replace(" ", "").upper()
            k = (sd, st, fn)
            if k in flook:
                nf = flook[k]
                if nf.get("estimated") and nf.get("estimated") != "--:--":
                    it["estimated"] = nf["estimated"]
                if sd == "Departure" and nf.get("gate") and nf.get("gate") != "--":
                    it["gate"] = nf["gate"]
                if sd == "Arrival" and nf.get("belt") and nf.get("belt") != "--":
                    it["belt"] = nf["belt"]
                orem = (it.get("remarks") or "").strip().upper()
                nrem = (nf.get("remarks") or "Normal").strip()
                if sd == "Departure" and "DEPARTED" in orem and "DEPARTED" not in nrem.upper(): continue
                if sd == "Arrival" and "LANDED" in orem and "LANDED" not in nrem.upper(): continue
                if _is_valid_dir_remark(nrem, sd):
                    it["remarks"] = nrem
                    cnt += 1

        ref.set({"date": d, "flights": ex_l, "updated_at": n_vn.strftime("%Y-%m-%d %H:%M:%S")})
        if st_up and d == t_str:
            ls_ref.update(st_up)
        print(f"[SYS-CORE] Delta sync [{d}]: {cnt} records updated (Clean total: {len(ex_l)}).")
        return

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
            if is_fut:
                f["remarks"] = _0x19(f.get("remarks"), sd)
            else:
                cr = (f.get("remarks") or "Normal").strip()
                pst = ls_map.get(fn)
                if pst and _is_valid_dir_remark(pst, sd):
                    try:
                        fdt = tz.localize(datetime.strptime(f"{d} {sch}", "%Y-%m-%d %H:%M"))
                        if fdt <= n_vn:
                            if sd == "Departure" and "DEPARTED" in pst.upper(): f["remarks"] = pst
                            elif sd == "Arrival" and "LANDED" in pst.upper(): f["remarks"] = pst
                    except Exception:
                        pass
                frem = f.get("remarks", cr)
                if frem != "Normal" or fn in ls_map:
                    st_up[fn] = frem
            c_new.append(f)

    fin = pres + c_new
    ref.set({"date": d, "flights": fin, "updated_at": n_vn.strftime("%Y-%m-%d %H:%M:%S")})
    if not is_fut and st_up:
        ls_ref.update(st_up)
    print(f"[SYS-CORE] Full sync [{d}]: {len(fin)} total records.")

def _0x21(n_vn):
    cut = (n_vn - timedelta(days=7)).strftime("%Y-%m-%d")
    for br in [_CFG["b_ds"], _CFG["b_eta"], _CFG["b_ls"]]:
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
    ab_map = _0x12()
    f_cache = {}
    for fn, fid in ab_map.items():
        ev, adt = _0x14(fid)
        if ev and ev != "--":
            f_cache[fn] = (ev, adt)
        time.sleep(0.08)

    for d in t_dates:
        fl_list = _0x17(d)
        if not fl_list: continue
        eref = db.reference(f"{_CFG['b_eta']}/{d}")
        ex_e = eref.get()
        if not isinstance(ex_e, dict): ex_e = {}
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

        if d > t_str:
            fx = False
            for f in fl_list:
                or_ = f.get("remarks", "Normal")
                nr_ = _0x19(or_, f.get("direction", "Arrival"))
                if nr_ != or_:
                    f["remarks"] = nr_
                    fx = True
            if fx:
                db.reference(f"{_CFG['b_ds']}/{d}/flights").set(fl_list)

        up_c = 0
        for f in fl_list:
            if f.get("direction") == "Arrival":
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                sta = f.get("scheduled", "--:--")
                ru = (f.get("remarks") or "").upper()
                if "LANDED" in ru or "ARRIVED" in ru: continue
                el, f_dt = _0x16(f, n_vn)
                if not el or f_dt is None: continue

                ev, l_adt = "--", None
                if fn in f_cache:
                    ev, l_adt = f_cache[fn]
                if ev == "--":
                    lfid = _0x13(fn)
                    if lfid:
                        ev, l_adt = _0x14(lfid)
                    time.sleep(0.08)
                if ev == "--":
                    ev, l_adt = _0x15(fn)
                    time.sleep(0.08)

                if ev and ev != "--" and _0x11(ev, sta):
                    if d > t_str and l_adt is None: continue
                    if l_adt is not None and abs((l_adt - f_dt).total_seconds()) > 6 * 3600: continue
                    eref.update({fn: ev})
                    up_c += 1
        print(f"[SYS-CORE] Vector node [{d}] synced: {up_c} active.")

async def _0x23(page, sel, val):
    await page.wait_for_selector(sel, state="attached", timeout=20000)
    try:
        async with page.expect_response(lambda r: "flight-schedules" in r.url and r.request.method == "POST", timeout=15000):
            await page.select_option(sel, value=val)
        await asyncio.sleep(0.8)
    except Exception:
        await asyncio.sleep(1.2)

async def _0x24(browser, c_date, sec, t_str, n_vn, tz, is_st, cur_ls):
    s_o, s_s, s_t, s_d = _CFG["s_orig"], _CFG["s_stn"], _CFG["s_trp"], _CFG["s_dt"]

    stop_hhmm = "23:59"
    if is_st and c_date == t_str:
        stop_dt = n_vn + timedelta(hours=3)
        if stop_dt.strftime("%Y-%m-%d") == t_str:
            stop_hhmm = stop_dt.strftime("%H:%M")

    for _ in range(2):
        ctx = await browser.new_context(user_agent=_CFG["ua"], viewport={"width": 1440, "height": 900})
        page = await ctx.new_page()
        await page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
        try:
            await page.goto(_CFG["src_url"], wait_until="domcontentloaded", timeout=35000)
            await page.wait_for_selector(s_o, state="attached", timeout=20000)
            await asyncio.sleep(0.5)

            await page.evaluate(f"""(td) => {{
                const inp = document.querySelector('{s_d}, [name$="datetimepicker1"]');
                if (inp && inp.value !== td) inp.value = td;
            }}""", c_date)
            await asyncio.sleep(0.15)

            await _0x23(page, s_o, "SGN")
            if sec["s"] != "DOM": await _0x23(page, s_s, sec["s"])
            if sec["t"] != "D": await _0x23(page, s_t, sec["t"])

            valid_table_header = False
            for _ in range(4):
                ths = await page.locator(".c-table1 table thead tr th, table thead tr th").all()
                hc = [(await th.inner_text()).strip().lower() for th in ths]
                if sec["dt"] == "Arrival":
                    if "from" in hc and "destination" not in hc:
                        valid_table_header = True
                        break
                    await _0x23(page, s_t, "A")
                else:
                    if "destination" in hc and "from" not in hc:
                        valid_table_header = True
                        break
                    await _0x23(page, s_t, "D")

            if not valid_table_header:
                await ctx.close()
                continue

            lc = 0
            while True:
                if is_st and stop_hhmm != "23:59" and lc >= 2:
                    last_t = await page.evaluate("""() => {
                        const rows = document.querySelectorAll('.c-table1 table tbody tr, table tbody tr');
                        if (!rows || rows.length === 0) return '';
                        const td = rows[rows.length - 1].querySelector('td');
                        return td ? td.innerText.trim() : '';
                    }""")
                    if re.match(r"^\d{2}:\d{2}$", last_t) and last_t >= stop_hhmm and last_t >= "04:00":
                        break

                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(0.2)
                btn = page.locator(".c-btn1:not(.hidden):visible, span.c-btn1:not(.hidden):visible")
                if await btn.count() > 0 and await btn.first.is_visible():
                    lc += 1
                    try:
                        prc = await page.locator(".c-table1 table tbody tr, table tbody tr").count()
                        await btn.first.scroll_into_view_if_needed()
                        await btn.first.click(timeout=2500)
                        for _ in range(10):
                            await asyncio.sleep(0.22)
                            crc = await page.locator(".c-table1 table tbody tr, table tbody tr").count()
                            if crc > prc: break
                    except Exception:
                        break
                    if lc >= 25: break
                else:
                    break

            tdata = await page.evaluate("""() => {
                const ths = Array.from(document.querySelectorAll('.c-table1 table thead tr th, table thead tr th'));
                const headers = ths.map(th => th.innerText.trim().toLowerCase());
                const trs = Array.from(document.querySelectorAll('.c-table1 table tbody tr, table tbody tr'));
                const rows = trs.map(tr => Array.from(tr.querySelectorAll('td')).map(td => td.innerText.trim()));
                return { headers, rows };
            }""")

            hdrs = tdata.get("headers", [])
            if sec["dt"] == "Arrival" and ("from" not in hdrs or "destination" in hdrs):
                await ctx.close()
                continue
            if sec["dt"] == "Departure" and ("destination" not in hdrs or "from" in hdrs):
                await ctx.close()
                continue

            rows = tdata.get("rows", [])
            s_fl = []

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
                    gt = (cmap.get("gate", "--") if sec["dt"] == "Departure" else "--") or "--"
                    bt = (cmap.get("baggage belts", cmap.get("belt", "--")) if sec["dt"] == "Arrival" else "--") or "--"
                    rm = cmap.get("remarks", "Normal").strip() or "Normal"
                    if not _is_valid_dir_remark(rm, sec["dt"]):
                        continue

                    du = sec["dt"].upper()
                    sc = cmap.get("scheduled", "--:--")

                    if c_date == t_str:
                        est = cur_ls.get(fno)
                        if est and _is_valid_dir_remark(est, sec["dt"]):
                            try:
                                fdt = tz.localize(datetime.strptime(f"{c_date} {sc}", "%Y-%m-%d %H:%M"))
                                if fdt <= n_vn:
                                    if du == "DEPARTURE" and "DEPARTED" in est.upper(): rm = est
                                    elif du == "ARRIVAL" and "LANDED" in est.upper(): rm = est
                            except Exception:
                                pass
                    else:
                        rm = _0x19(rm, sec["dt"])

                    s_fl.append({
                        "date": c_date,
                        "scheduled": sc,
                        "estimated": cmap.get("estimated", sc),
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

            await ctx.close()
            return (sec["dt"], sec["ft"]), s_fl
        except Exception:
            try: await ctx.close()
            except Exception: pass
            await asyncio.sleep(1.0)
    return (sec["dt"], sec["ft"]), []

async def _main():
    _0x10()
    tz = pytz.timezone("Asia/Ho_Chi_Minh")
    n_vn = datetime.now(tz)
    t_str = n_vn.strftime("%Y-%m-%d")
    tm_str = (n_vn + timedelta(days=1)).strftime("%Y-%m-%d")
    da_str = (n_vn + timedelta(days=2)).strftime("%Y-%m-%d")
    t_dates = [t_str, tm_str, da_str]
    mode = os.environ.get("SCRAPE_MODE", "scheduled_auto")

    try:
        db.reference(f"{_CFG['b_ls']}/{tm_str}").delete()
        db.reference(f"{_CFG['b_ls']}/{da_str}").delete()
        db.reference(f"{_CFG['b_eta']}/{da_str}").delete()
    except Exception:
        pass

    if mode == "fr24_only":
        _0x22(t_dates, n_vn)
        return

    is_st = (mode == "status_only")
    if is_st:
        # GỘP LUỒNG THỐNG NHẤT: Quét ngay LIVE (4 giây) trước rồi quét 4 Context STATUS/GATE/BELT/ETD
        _0x22([t_str, tm_str], n_vn)
        s_dates = [t_str]
    elif mode == "today_only":
        _0x22([t_str, tm_str], n_vn)
        s_dates = [t_str, tm_str, da_str] if not _0x17(da_str) else [t_str]
    else:
        s_dates = [t_str, tm_str, da_str]
        if mode == "scheduled_auto":
            _0x22(t_dates, n_vn)
            _0x21(n_vn)

    secs = [
        {"s": "DOM", "t": "D", "ft": "Domestic", "dt": "Departure"},
        {"s": "DOM", "t": "A", "ft": "Domestic", "dt": "Arrival"},
        {"s": "INT", "t": "D", "ft": "International", "dt": "Departure"},
        {"s": "INT", "t": "A", "ft": "International", "dt": "Arrival"}
    ]

    async with async_playwright() as p:
        br = await p.chromium.launch(headless=True)
        for cd in s_dates:
            cls = _0x18(cd) if cd == t_str else {}
            res = await asyncio.gather(*[_0x24(br, cd, sc, t_str, n_vn, tz, is_st, cls) for sc in secs])
            rmap = {k: fl for k, fl in res if fl}
            if rmap:
                _0x20(cd, rmap, tz, is_st=is_st)
        await br.close()
    print("[SYS-CORE] Execution cycle completed.")

if __name__ == "__main__":
    asyncio.run(_main())
