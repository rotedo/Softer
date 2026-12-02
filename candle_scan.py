"""Candle-pattern scanner + free time intervals for the Pattern screener. Nothing is written to disk (coarse candles live in a small in-memory cache for 15 minutes).
 ok_tf(m)                      any interval of 5..10080 minutes that is a multiple of 5 (5m ... 7 days)
 series(pair, cs5, tf)         candles of that interval: built from the 5m memory for tf <= 120, else from CoinDCX 1h / 4h / 1D candles (resolution codes verified on real data: 60, 240, 1D)
 scan_patterns(rows, tfs, pats, minvol_m)   coins whose newest CLOSED candle shows one of the chosen patterns"""
import json, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import candle_patterns as P

PUB = "https://public.coindcx.com"
BASES = [(1440, "1D", 400 * 86400), (240, "240", 150 * 86400), (60, "60", 36 * 86400)]   # (minutes, CoinDCX resolution code, history fetched)
_CACHE, _L = {}, threading.Lock()


def GET(url):  # replaceable in tests
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 candle-scan"})
    return json.load(urllib.request.urlopen(req, timeout=20))


def ok_tf(m):
    try:
        m = int(m)
    except (TypeError, ValueError):
        return False
    return 5 <= m <= 10080 and m % 5 == 0


def agg_n(rows, step_s):
    """rows [t,o,h,l,c,q] -> buckets of step_s seconds, only COMPLETE buckets (first and last partial ones are dropped)"""
    out, cur, per = [], None, None
    for r in rows:
        b = r[0] // step_s
        if cur is None or cur[0] != b:
            if cur:
                out.append(cur)
            cur = [b, [r[0], r[1], r[2], r[3], r[4], r[5]], 1]
        else:
            x = cur[1]
            x[2], x[3], x[4], x[5] = max(x[2], r[2]), min(x[3], r[3]), r[4], x[5] + r[5]
            cur[2] += 1
    if cur:
        out.append(cur)
    if not out:
        return []
    full = max(o[2] for o in out)  # candles per full bucket = the most seen
    return [o[1] for o in out if o[2] == full][:]


def _base_for(tf):
    for m, code, secs in BASES:
        if tf % m == 0:
            return m, code, secs
    return None


def fetch_base(pair, m, code, secs):
    key = (pair, m)
    with _L:
        hit = _CACHE.get(key)
        if hit and time.time() - hit[0] < 900:
            return hit[1]
    t1, out, a, step = int(time.time()), {}, int(time.time()) - secs, m * 60
    while a < t1:
        b = min(t1, a + 800 * step)
        d = GET("%s/market_data/candlesticks?pair=%s&from=%d&to=%d&resolution=%s&pcode=f" % (PUB, pair, a, b, code))
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"]); t = t // 1000 if t > 1e11 else t
            c = float(k["close"]); out[t] = [t, float(k["open"]), float(k["high"]), float(k["low"]), c, float(k["volume"]) * c]
        a = b
    now = time.time()
    rows = [out[t] for t in sorted(out) if t + step <= now]  # only CLOSED candles (a blind [:-1] dropped a closed day when the API had no forming candle)
    with _L:
        _CACHE[key] = (time.time(), rows)
        if len(_CACHE) > 4000:
            for k in sorted(_CACHE, key=lambda k: _CACHE[k][0])[:1000]:
                _CACHE.pop(k, None)
    return rows


def series(pair, cs5, tf):
    tf = int(tf)
    if tf <= 120:
        import shape_scan
        if tf == 5:  # the newest 5m candle may still be forming: only closed candles are used
            return cs5[:-1] if cs5 and cs5[-1][0] + 300 > time.time() else list(cs5)
        return shape_scan.agg(cs5, tf // 5)
    base = _base_for(tf)
    if not base:
        return []
    m, code, secs = base
    rows = fetch_base(pair, m, code, secs)
    return rows if tf == m else agg_n(rows, tf * 60)


def prefetch(pairs, tf):
    """loads the coarse candles of many coins in parallel (8 at a time) so the scan itself is fast"""
    if int(tf) <= 120 or not _base_for(int(tf)):
        return
    m, code, secs = _base_for(int(tf))
    def one(p):
        try:
            fetch_base(p, m, code, secs)
        except Exception:
            pass
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, pairs))


def meta():
    return [{"name": k, "dir": v[0], "kind": v[1], "bars": v[2], "desc": v[3]} for k, v in P.PATTERNS.items()]


def mini(ag, n=40):
    part = ag[-n:]
    return {"type": "candles", "line": [round(x[4], 8) for x in part], "inds": {}, "ohlc": [[round(x[1], 8), round(x[2], 8), round(x[3], 8), round(x[4], 8)] for x in part]}


def scan_patterns(rows, tfs, pats, minvol_m=0.0):
    import market_live as M
    tfs = [int(t) for t in (tfs or [15]) if ok_tf(t)][:4] or [15]
    pats = [p for p in (pats or []) if p in P.PATTERNS] or list(P.PATTERNS)
    info = {r["sym"]: r for r in rows}
    floor = max(100_000, float(minvol_m) * 1e6)
    pairs = [p for p in list(M.C) if info.get(M.base(p)) and info[M.base(p)]["q24"] >= floor]
    for t in tfs:
        prefetch(pairs, t)
    out = []
    for pair in pairs:
        r = info[M.base(pair)]
        for t in tfs:
            try:
                ag = series(pair, M.C[pair], t)
            except Exception:
                continue
            if len(ag) < 25:
                continue
            got = [k for k in P.last_hits(ag) if k in pats]
            if got:
                out.append({"sym": r["sym"], "pair": pair, "tf": t, "pats": got, "px": r["px"], "c60": r.get("c60"), "q24": r["q24"], "vx": r.get("vx"), "mini": mini(ag)})
    out.sort(key=lambda z: (-len(z["pats"]), -z["q24"]))
    return {"mode": "candles", "tfs": tfs, "scanned": len(pairs), "rows": out[:60], "total": len(out)}


def range_scan(rows, days=5, avg_min=30.0, min_hit=None, today_min=10.0, minvol_m=1.0, top=10):
    """Daily Range scanner: coins whose daily candles (low -> high) moved a lot on most of the last `days` CLOSED days.
    day range % = (high - low) / low * 100.   A day "hits" when its range >= avg_min.
    Keeps a coin when avg range >= avg_min AND hits >= min_hit AND the last-24h range (5m memory) >= today_min (drops coins that went quiet).
    Ranked by average range, biggest first. Nothing is stored."""
    import market_live as M
    days = max(1, min(int(days), 30))
    avg_min = max(0.0, float(avg_min))
    min_hit = max(1, min(int(min_hit if min_hit is not None else max(1, round(days * 0.8))), days))
    today_min = max(0.0, float(today_min))
    info = {r["sym"]: r for r in rows}
    floor = max(100_000, float(minvol_m) * 1e6)
    pairs = [p for p in list(M.C) if info.get(M.base(p)) and info[M.base(p)]["q24"] >= floor]
    prefetch(pairs, 1440)
    out = []
    for pair in pairs:
        try:
            d = fetch_base(pair, 1440, "1D", 400 * 86400)
        except Exception:
            continue
        d = [x for x in d if x[3] > 0]
        if not d:
            continue
        # CALENDAR slots, not list positions: a day without a candle (no trades) stays an empty slot and does NOT pull an older candle forward
        off = d[-1][0] % 86400
        s0 = int((time.time() - off) // 86400) * 86400 + off      # start of the day that is still running
        starts = [s0 - k * 86400 for k in range(days, 0, -1)]      # the last `days` CLOSED days, oldest first
        if d[0][0] > starts[0]:
            continue  # new coin: not enough history
        byt = {x[0]: x for x in d}
        rg = [round((byt[t][2] - byt[t][3]) / byt[t][3] * 100, 1) if t in byt else None for t in starts]
        dates = starts
        avg, hits = sum(v or 0 for v in rg) / len(rg), sum(1 for v in rg if v is not None and v >= avg_min)
        if avg < avg_min or hits < min_hit:
            continue
        cs = M.C[pair][-288:]
        if not cs:
            continue
        lo, hi = min(x[3] for x in cs), max(x[2] for x in cs)
        today = round((hi - lo) / lo * 100, 1) if lo > 0 else 0.0
        if today < today_min:
            continue
        r = info[M.base(pair)]
        chg = round((cs[-1][4] - cs[0][1]) / cs[0][1] * 100, 1) if cs[0][1] > 0 else None
        out.append({"sym": r["sym"], "pair": pair, "px": r["px"], "avg": round(avg, 1), "days": rg, "dates": dates, "hits": hits, "today": today,
                    "chg24": chg, "q24": r["q24"], "vx": r.get("vx")})
    out.sort(key=lambda z: -z["avg"])
    return {"mode": "range", "scanned": len(pairs), "total": len(out), "days": days, "avg_min": avg_min, "min_hit": min_hit,
            "today_min": today_min, "rows": out[:max(1, min(int(top), 50))]}
