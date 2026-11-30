"""Live market board data. Nothing is saved to disk: CoinDCX futures 5m candles are kept in memory only.
 * Source: CoinDCX public candles (same as the pump scanner). No Binance needed, so it also works where Binance is blocked.
 * First fill = ~24h of 5m candles per coin, afterwards only the newest few candles are fetched.
 * Runs only while somebody looks at the app (stops 10 minutes after the last request).
 * 'flow' = candle-direction volume (green candle volume minus red candle volume, in USD). It is a proxy for money in / out, not exact taker data."""
import json, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

DCX, DCX_PUB = "https://api.coindcx.com", "https://public.coindcx.com"
STEP, KEEP = 300, 720          # seconds per candle, candles kept per coin (720 = 2.5 days, enough for the Draw & Scan history check)
REFRESH_S, IDLE_S, WORKERS = 75, 600, 8
TF = {"c5": 1, "c15": 3, "c30": 6, "c60": 12, "c240": 48, "c1440": 288}  # candles back
ST = {"rows": [], "t": 0, "err": "", "coins": 0, "total": 0, "cycles": 0, "last_view": 0, "running": False, "cycle_s": None}
C = {}   # pair -> list of candles [t, o, h, l, c, q] oldest first
U = {"t": 0, "pairs": []}
_lock = threading.Lock()


def GET(url):
    """plain JSON GET (replaceable in tests)"""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 market-board"})
    return json.load(urllib.request.urlopen(req, timeout=20))


def base(pair):  # B-PEPE_USDT -> PEPE
    return pair.split("-", 1)[1].rsplit("_", 1)[0]


def pairs():
    if time.time() - U["t"] < 3600 and U["pairs"]:
        return U["pairs"]
    ins = GET(f"{DCX}/exchange/v1/derivatives/futures/data/active_instruments?margin_currency_short_name[]=USDT")
    ps = [p if isinstance(p, str) else (p.get("pair") or p.get("symbol")) for p in ins]
    U["pairs"] = sorted({p for p in ps if p and p.startswith("B-") and p.endswith("_USDT")})
    U["t"] = time.time()
    return U["pairs"]


def fetch(pair, n):
    t1 = int(time.time())
    d = GET(f"{DCX_PUB}/market_data/candlesticks?pair={pair}&from={t1 - (n + 2) * STEP}&to={t1}&resolution=5&pcode=f")
    out = []
    for k in d["data"] if isinstance(d, dict) else d:
        t = int(k["time"])
        t = t // 1000 if t > 1e11 else t
        c = float(k["close"])
        out.append([t, float(k["open"]), float(k["high"]), float(k["low"]), c, float(k["volume"]) * c])
    out.sort(key=lambda r: r[0])
    return out


def merge(pair, new):
    old = C.get(pair, [])
    by = {r[0]: r for r in old}
    for r in new:
        by[r[0]] = r
    C[pair] = [by[t] for t in sorted(by)][-KEEP:]


def update(pair):
    old = C.get(pair)
    if old:
        gap = int((time.time() - old[-1][0]) // STEP) + 3
        n = KEEP if gap > 40 else max(6, gap)
    else:
        n = KEEP
    merge(pair, fetch(pair, n))


def row(pair, cs):
    """one board row from the candle list (None when the coin has too little data)"""
    if len(cs) < 14:
        return None
    px = cs[-1][4]
    if px <= 0:
        return None
    r = {"sym": base(pair), "px": px}
    for k, n in TF.items():
        j = len(cs) - 1 - n
        r[k] = round((px / cs[j][4] - 1) * 100, 2) if j >= 0 and cs[j][4] > 0 else None
    if len(cs) <= 288:
        r["c1440"] = r["c1440"] if r["c1440"] is not None else round((px / cs[0][1] - 1) * 100, 2)
    q24 = sum(x[5] for x in cs[-288:])
    q1 = sum(x[5] for x in cs[-12:])
    prev = cs[:-12][-276:]
    avg1 = (sum(x[5] for x in prev) / (len(prev) / 12)) if len(prev) >= 36 else 0
    r["q24"], r["q1"], r["vx"] = round(q24), round(q1), round(q1 / avg1, 2) if avg1 > 0 else None
    sg = lambda x: x[5] if x[4] >= x[1] else -x[5]
    r["f1"], r["f4"], r["f24"] = (round(sum(sg(x) for x in cs[-n:])) for n in (12, 48, 288))
    lo = min(x[3] for x in cs[-288:])
    r["up_lo"] = round((px / lo - 1) * 100, 1) if lo > 0 else None
    return r


def rebuild():
    rows = [r for p, cs in list(C.items()) if (r := row(p, cs))]
    with _lock:
        ST["rows"], ST["t"], ST["coins"] = rows, time.time(), len(rows)


def cycle():
    t0 = time.time()
    ps = pairs()
    ST["total"] = len(ps)
    fails = []

    done = [0]

    def one(p):
        try:
            update(p)
        except Exception as e:
            fails.append(f"{base(p)}: {type(e).__name__}"[:40])
        done[0] += 1
        if done[0] % 80 == 0:
            rebuild()  # first fill: show coins as they arrive
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(one, ps))
    rebuild()
    ST["cycles"] += 1
    ST["cycle_s"] = round(time.time() - t0, 1)
    ST["err"] = (f"{len(fails)} coins failed, e.g. " + ", ".join(fails[:3])) if fails else ""
    if len(fails) > len(ps) * 0.5:
        time.sleep(60)  # probably rate limited: back off


def _run():
    try:
        while time.time() - ST["last_view"] < IDLE_S:
            try:
                cycle()
            except Exception as e:
                ST["err"] = f"{type(e).__name__}: {e}"[:160]
                time.sleep(30)
            time.sleep(REFRESH_S)
    finally:
        ST["running"] = False


def touch():
    """called by every /api/market request: wakes the background refresher"""
    ST["last_view"] = time.time()
    if not ST["running"]:
        ST["running"] = True
        threading.Thread(target=_run, daemon=True, name="market-live").start()


def view():
    touch()
    with _lock:
        rows, t = ST["rows"], ST["t"]
    return {"rows": rows, "age_s": round(time.time() - t) if t else None, "warming": not rows, "coins": ST["coins"], "total": ST["total"],
            "filled": len(C), "err": ST["err"], "cycles": ST["cycles"], "cycle_s": ST["cycle_s"]}
