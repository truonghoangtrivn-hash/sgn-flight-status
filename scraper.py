import asyncio, base64 as _b, json, os, re, time, urllib.request
from datetime import datetime, timedelta
import pytz
from playwright.async_api import async_playwright
import firebase_admin
from firebase_admin import credentials, db

# [SGN-CORE] Sealed Runtime Configuration
_C = json.loads(_b.b64decode(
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

def _f0():
    s = os.environ.get("FIREBASE_SERVICE_ACCOUNT")
    if not s: raise RuntimeError("E01")
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(s)), {"databaseURL": _C["rtdb"]})

def _f1(es, ss):
    if not es or es == "--" or not ss or ss == "--:--": return False
    try:
        eh, em = map(int, es.split(":")); sh, sm = map(int, ss.split(":"))
        d = (eh * 60 + em) - (sh * 60 + sm)
        if d < -720: d += 1440
        elif d > 720: d -= 1440
        return d >= -45
    except Exception: return True

def _f2():
    m = {}; h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    for u in [_C["feed_a"], _C["feed_b"]]:
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=8) as r:
                if r.status == 200:
                    for k, v in json.loads(r.read().decode("utf-8")).items():
                        if not isinstance(v, list) or len(v) < 15: continue
                        if v[14] == 1 or (v[4] if isinstance(v[4], (int, float)) else 0) <= 0 or str(v[12] or "").upper().strip() != "SGN": continue
                        ia, cs = str(v[13] or "").upper().replace(" ", "").strip(), str(v[16] or "").upper().replace(" ", "").strip()
                        vn = ia if ia.startswith("VN") else (cs.replace("HVN", "VN", 1) if cs.startswith("HVN") else "")
                        if vn: m[vn] = k
        except Exception: pass
    return m

def _f3(fn):
    c = fn.replace(" ", "").upper(); cs = c.replace("VN", "HVN", 1) if c.startswith("VN") else c
    h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    for q in [c, cs]:
        try:
            with urllib.request.urlopen(urllib.request.Request(_C["srch"] + q, headers=h), timeout=5) as r:
                if r.status == 200:
                    for it in json.loads(r.read().decode("utf-8")).get("results", []):
                        if it.get("type") == "live":
                            dt = it.get("detail", {})
                            if (dt.get("schd_to") or "").upper().strip() == "SGN" and ((dt.get("flight") or "").upper().replace(" ", "").strip() == c or (dt.get("callsign") or "").upper().replace(" ", "").strip() == cs or c in (it.get("label") or "").upper().replace(" ", "")):
                                return it.get("id")
        except Exception: pass
    return None

def _f4(fid):
    tz = pytz.timezone("Asia/Ho_Chi_Minh"); h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    try:
        with urllib.request.urlopen(urllib.request.Request(_C["clk"] + str(fid), headers=h), timeout=6) as r:
            if r.status == 200:
                d = json.loads(r.read().decode("utf-8"))
                if (d.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper() != "SGN": return "--", None
                st = d.get("status", {}); rt = (st.get("text") or "").strip(); ru = rt.upper(); ti = d.get("time", {})
                if ti.get("real", {}).get("arrival") is not None or "LANDED" in ru or "ARRIVED" in ru: return "--", None
                if not bool(st.get("live", False)) and ti.get("real", {}).get("departure") is None: return "--", None
                ea, sa = ti.get("estimated", {}).get("arrival"), ti.get("scheduled", {}).get("arrival")
                adt = datetime.fromtimestamp(sa or ea, tz) if (sa or ea) else None
                if ea: return datetime.fromtimestamp(ea, tz).strftime("%H:%M"), adt
                if "ESTIMATED ARRIVAL" in ru and adt is not None:
                    ma = re.search(r"estimated\s+arrival\s*[:\s•]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)", rt, re.I)
                    if ma:
                        ts = ma.group(1).strip()
                        try: return datetime.strptime(ts, "%I:%M %p").strftime("%H:%M"), adt
                        except Exception: return ts, adt
    except Exception: pass
    return "--", None

def _f5(fn):
    c = fn.replace(" ", "").upper(); cs = c.replace("VN", "HVN", 1) if c.startswith("VN") else c
    tz = pytz.timezone("Asia/Ho_Chi_Minh"); h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    for q in [c, cs]:
        try:
            with urllib.request.urlopen(urllib.request.Request(_C["lst"] + q, headers=h), timeout=5) as r:
                if r.status == 200:
                    for it in json.loads(r.read().decode("utf-8")).get("result", {}).get("response", {}).get("data", []):
                        if (it.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper() != "SGN": continue
                        st = it.get("status", {}); rt = (st.get("text") or "").strip(); ru = rt.upper(); ti = it.get("time", {})
                        if ti.get("real", {}).get("arrival") is not None or "LANDED" in ru or "ARRIVED" in ru: continue
                        if not (bool(st.get("live", False)) or (ti.get("real", {}).get("departure") is not None and ti.get("real", {}).get("arrival") is None)): continue
                        ea, sa = ti.get("estimated", {}).get("arrival"), ti.get("scheduled", {}).get("arrival")
                        adt = datetime.fromtimestamp(sa or ea, tz) if (sa or ea) else None
                        if adt is None: continue
                        if ea: return datetime.fromtimestamp(ea, tz).strftime("%H:%M"), adt
                        if "ESTIMATED ARRIVAL" in ru:
                            ma = re.search(r"estimated\s+arrival\s*[:\s•]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)", rt, re.I)
                            if ma:
                                ts = ma.group(1).strip()
                                try: return datetime.strptime(ts, "%I:%M %p").strftime("%H:%M"), adt
                                except Exception: return ts, adt
        except Exception: pass
    return "--", None

def _f6(f, nv):
    tz = pytz.timezone("Asia/Ho_Chi_Minh"); fd, sta, eta = f.get("date", ""), f.get("scheduled", ""), f.get("estimated", "")
    cd = []
    for ts in [sta, eta]:
        if ts and ts != "--:--":
            try:
                dt = tz.localize(datetime.strptime(f"{fd} {ts}", "%Y-%m-%d %H:%M"))
                if sta and ts == eta and eta < sta and sta >= "20:00" and eta <= "05:00": dt += timedelta(days=1)
                cd.append(dt)
            except Exception: pass
    if not cd: return False, None
    lm = max(cd); mh = 3.5 if (f.get("flight_type") or "Domestic").upper() == "DOMESTIC" else 14.0
    return ((nv - timedelta(hours=4)) <= lm <= (nv + timedelta(hours=mh))), lm

def _f7(d):
    v = db.reference(f"{_C['b_ds']}/{d}").get()
    return v.get("flights", []) if (v and isinstance(v, dict)) else []

def _f8(d):
    v = db.reference(f"{_C['b_ls']}/{d}").get()
    return v if (v and isinstance(v, dict)) else {}

def _f9(rm, sd):
    cr = (rm or "Normal").strip(); cu = cr.upper()
    for k in ["DEPARTED", "LANDED", "ARRIVED", "ARRIVAL", "BOARDING", "GATE CLOSED", "FINAL CALL", "APPROACH", "LANDING"]:
        if k in cu: return "Check-in open" if sd == "Departure" else "Normal"
    return cr

def _f10(d, rmap, tz, ist=False):
    ref = db.reference(f"{_C['b_ds']}/{d}"); ed = ref.get()
    el = ed.get("flights", []) if (ed and isinstance(ed, dict)) else []
    lref = db.reference(f"{_C['b_ls']}/{d}"); lmap = lref.get()
    if not isinstance(lmap, dict): lmap = {}
    nv = datetime.now(tz); ts = nv.strftime("%Y-%m-%d"); ifut = (d > ts)
    if ist:
        flk, sup = {}, {}
        for (sd, st), fl in rmap.items():
            for f in fl:
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                if fn:
                    flk[(sd, st, fn)] = f; rm = f.get("remarks", "Normal")
                    if rm != "Normal" or fn not in lmap: sup[fn] = rm
        ek = set()
        for it in el:
            sd, st, fn = it.get("direction"), it.get("flight_type"), (it.get("flight_no") or "").replace(" ", "").upper()
            k = (sd, st, fn); ek.add(k)
            if k in flk:
                nf = flk[k]
                if nf.get("estimated") and nf.get("estimated") != "--:--": it["estimated"] = nf["estimated"]
                if sd == "Departure" and nf.get("gate") and nf.get("gate") != "--": it["gate"] = nf["gate"]
                if sd == "Arrival" and nf.get("belt") and nf.get("belt") != "--": it["belt"] = nf["belt"]
                or_, nr_ = (it.get("remarks") or "").strip().upper(), (nf.get("remarks") or "Normal").strip()
                if sd == "Departure" and "DEPARTED" in or_ and "DEPARTED" not in nr_.upper(): continue
                if sd == "Arrival" and "LANDED" in or_ and "LANDED" not in nr_.upper(): continue
                it["remarks"] = nr_
        for k, nf in flk.items():
            if k not in ek: el.append(nf)
        ref.set({"date": d, "flights": el, "updated_at": nv.strftime("%Y-%m-%d %H:%M:%S")})
        if sup and d == ts: lref.update(sup)
        return
    us = set(rmap.keys()); pr = [f for f in el if (f.get("direction"), f.get("flight_type")) not in us]
    cn, sup = [], {}
    for (sd, st), fl in rmap.items():
        for f in fl:
            fn, sc = (f.get("flight_no") or "").replace(" ", "").upper(), f.get("scheduled", "--:--")
            if ifut: f["remarks"] = _f9(f.get("remarks"), sd)
            else:
                cr = (f.get("remarks") or "Normal").strip(); ps = lmap.get(fn)
                if ps:
                    try:
                        if tz.localize(datetime.strptime(f"{d} {sc}", "%Y-%m-%d %H:%M")) <= nv:
                            if sd == "Departure" and "DEPARTED" in ps.upper(): f["remarks"] = ps
                            elif sd == "Arrival" and "LANDED" in ps.upper(): f["remarks"] = ps
                    except Exception: pass
                fr = f.get("remarks", cr)
                if fr != "Normal" or fn in lmap: sup[fn] = fr
            cn.append(f)
    ref.set({"date": d, "flights": pr + cn, "updated_at": nv.strftime("%Y-%m-%d %H:%M:%S")})
    if not ifut and sup: lref.update(sup)

def _f11(nv):
    ct = (nv - timedelta(days=7)).strftime("%Y-%m-%d")
    for b in [_C["b_ds"], _C["b_eta"], _C["b_ls"]]:
        try:
            ak = db.reference(b).get(shallow=True)
            if isinstance(ak, dict):
                for dk in list(ak.keys()):
                    if dk < ct: db.reference(f"{b}/{dk}").delete()
        except Exception: pass

def _f12(tds, nv):
    ts = nv.strftime("%Y-%m-%d"); fc = {}
    for fn, fid in _f2().items():
        ev, adt = _f4(fid)
        if ev and ev != "--": fc[fn] = (ev, adt)
        time.sleep(0.1)
    for d in tds:
        fl = _f7(d)
        if not fl: continue
        er = db.reference(f"{_C['b_eta']}/{d}"); ee = er.get()
        if not isinstance(ee, dict): ee = {}
        ce = dict(ee); rc = 0
        for f in fl:
            if f.get("direction") == "Arrival":
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                el, _ = _f6(f, nv)
                if not el and fn in ce: del ce[fn]; rc += 1
        if rc > 0: er.set(ce)
        if d > ts:
            fx = False
            for f in fl:
                o, n = f.get("remarks", "Normal"), _f9(f.get("remarks", "Normal"), f.get("direction", "Arrival"))
                if n != o: f["remarks"] = n; fx = True
            if fx: db.reference(f"{_C['b_ds']}/{d}/flights").set(fl)
        for f in fl:
            if f.get("direction") == "Arrival":
                fn, sta, ru = (f.get("flight_no") or "").replace(" ", "").upper(), f.get("scheduled", "--:--"), (f.get("remarks") or "").upper()
                if "LANDED" in ru or "ARRIVED" in ru: continue
                el, fdt = _f6(f, nv)
                if not el or fdt is None: continue
                ev, ldt = fc.get(fn, ("--", None))
                if ev == "--":
                    lf = _f3(fn)
                    if lf: ev, ldt = _f4(lf)
                    time.sleep(0.1)
                if ev == "--": ev, ldt = _f5(fn); time.sleep(0.1)
                if ev and ev != "--" and _f1(ev, sta):
                    if d > ts and ldt is None: continue
                    if ldt is not None and abs((ldt - fdt).total_seconds()) > 6 * 3600: continue
                    er.update({fn: ev})

async def _f13(p, s, v):
    await p.wait_for_selector(s, state="attached", timeout=20000)
    try:
        async with p.expect_response(lambda r: "flight-schedules" in r.url and r.request.method == "POST", timeout=15000):
            await p.select_option(s, value=v)
        await asyncio.sleep(1.5)
    except Exception: await asyncio.sleep(1.8)

async def _f14(br, cd, sc, ts, nv, tz, ist, cls):
    so, ss, st, sd = _C["s_orig"], _C["s_stn"], _C["s_trp"], _C["s_dt"]
    for _ in range(2):
        cx = await br.new_context(user_agent=_C["ua"], viewport={"width": 1440, "height": 900})
        p = await cx.new_page()
        await p.route("**/*", lambda rt: rt.abort() if rt.request.resource_type in ["image", "media", "font"] else rt.continue_())
        try:
            await p.goto(_C["src_url"], wait_until="domcontentloaded", timeout=35000)
            await p.wait_for_selector(so, state="attached", timeout=20000); await asyncio.sleep(0.8)
            await p.evaluate(f"(td)=>{{const i=document.querySelector('{sd},[name$=\"datetimepicker1\"]');if(i&&i.value!==td)i.value=td;}}", cd)
            await asyncio.sleep(0.2); await _f13(p, so, "SGN")
            if sc["s"] != "DOM": await _f13(p, ss, sc["s"])
            if sc["t"] != "D": await _f13(p, st, sc["t"])
            for _ in range(3):
                hc = [(await th.inner_text()).strip().lower() for th in await p.locator(".c-table1 table thead tr th, table thead tr th").all()]
                if sc["dt"] == "Arrival" and ("destination" in hc) and ("from" not in hc): await _f13(p, st, "A")
                elif sc["dt"] == "Departure" and ("from" in hc) and ("destination" not in hc): await _f13(p, st, "D")
                else: break
            lc = 0
            while True:
                await p.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await asyncio.sleep(0.3)
                b = p.locator(".c-btn1:not(.hidden):visible, span.c-btn1:not(.hidden):visible")
                if await b.count() > 0 and await b.first.is_visible():
                    lc += 1
                    try:
                        pr = await p.locator(".c-table1 table tbody tr, table tbody tr").count()
                        await b.first.scroll_into_view_if_needed(); await b.first.click(timeout=2500)
                        for _ in range(12):
                            await asyncio.sleep(0.25)
                            if await p.locator(".c-table1 table tbody tr, table tbody tr").count() > pr: break
                    except Exception: break
                    if lc >= 25: break
                else: break
            td = await p.evaluate("()=>{const h=Array.from(document.querySelectorAll('.c-table1 table thead tr th,table thead tr th')).map(x=>x.innerText.trim().toLowerCase());const r=Array.from(document.querySelectorAll('.c-table1 table tbody tr,table tbody tr')).map(x=>Array.from(x.querySelectorAll('td')).map(y=>y.innerText.trim()));return{h,r};}")
            hd, rw, sf = td.get("h", []), td.get("r", []), []
            for tds in rw:
                if not tds or len(tds) < 5: continue
                cm = {(hd[i] if i < len(hd) else f"c_{i}"): v for i, v in enumerate(tds)}
                rx = " ".join(cm.values()).upper(); fn = cm.get("flights", "").replace(" ", "").upper()
                iv = fn.startswith("VN") or "VIETNAM AIRLINES" in cm.get("airlines", "").upper() or "VIETNAM AIRLINES" in rx
                if not iv:
                    mv = re.search(r'\b(VN\s*\d{2,4})\b', rx)
                    if mv: iv = True; fn = mv.group(1).replace(" ", "")
                if iv and fn:
                    rt = cm.get("destination", "") if sc["dt"] == "Departure" else cm.get("from", "")
                    gt = (cm.get("gate", "--") if sc["dt"] == "Departure" else "--") or "--"
                    bt = (cm.get("baggage belts", cm.get("belt", "--")) if sc["dt"] == "Arrival" else "--") or "--"
                    rm = cm.get("remarks", "Normal").strip() or "Normal"; sh = cm.get("scheduled", "--:--")
                    if cd == ts:
                        es = cls.get(fn)
                        if es:
                            try:
                                if tz.localize(datetime.strptime(f"{cd} {sh}", "%Y-%m-%d %H:%M")) <= nv:
                                    if sc["dt"] == "Departure" and "DEPARTED" in es.upper(): rm = es
                                    elif sc["dt"] == "Arrival" and "LANDED" in es.upper(): rm = es
                            except Exception: pass
                    else: rm = _f9(rm, sc["dt"])
                    sf.append({"date": cd, "scheduled": sh, "estimated": cm.get("estimated", sh), "destination_or_from": rt, "route": rt, "airline": "Vietnam Airlines", "flight_no": fn, "gate": gt, "belt": bt, "remarks": rm, "flight_type": sc["ft"], "direction": sc["dt"], "airport": "SGN"})
            await cx.close(); return (sc["dt"], sc["ft"]), sf
        except Exception:
            try: await cx.close()
            except Exception: pass
            await asyncio.sleep(1.0)
    return (sc["dt"], sc["ft"]), []

async def _run():
    _f0(); tz = pytz.timezone("Asia/Ho_Chi_Minh"); nv = datetime.now(tz)
    ts, tm, da = nv.strftime("%Y-%m-%d"), (nv + timedelta(days=1)).strftime("%Y-%m-%d"), (nv + timedelta(days=2)).strftime("%Y-%m-%d")
    tds = [ts, tm, da]; md = os.environ.get("SCRAPE_MODE", "scheduled_auto")
    try:
        db.reference(f"{_C['b_ls']}/{tm}").delete(); db.reference(f"{_C['b_ls']}/{da}").delete(); db.reference(f"{_C['b_eta']}/{da}").delete()
    except Exception: pass
    if md == "fr24_only": _f12(tds, nv); return
    ist = (md == "status_only")
    sds = [ts] if ist else ([ts, tm, da] if (md != "today_only" or not _f7(da)) else [ts])
    if not ist and md == "scheduled_auto": _f12(tds, nv); _f11(nv)
    scs = [{"s": "DOM", "t": "D", "ft": "Domestic", "dt": "Departure"}, {"s": "DOM", "t": "A", "ft": "Domestic", "dt": "Arrival"}, {"s": "INT", "t": "D", "ft": "International", "dt": "Departure"}, {"s": "INT", "t": "A", "ft": "International", "dt": "Arrival"}]
    async with async_playwright() as p:
        br = await p.chromium.launch(headless=True)
        for cd in sds:
            cls = _f8(cd) if cd == ts else {}
            rs = await asyncio.gather(*[_f14(br, cd, sc, ts, nv, tz, ist, cls) for sc in scs])
            rm = {k: fl for k, fl in rs if fl}
            if rm: _f10(cd, rm, tz, ist=ist)
        await br.close()

if __name__ == "__main__":
    asyncio.run(_run())
