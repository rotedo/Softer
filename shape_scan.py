"""Draw & Scan: the user draws the shape of price / volume / RSI he wants; this finds coins whose LAST candles look like it (live) and where the same shape
happened earlier in the stored candles (past) and what followed. Candles are the in-memory CoinDCX 5m candles of market_live (nothing stored on disk).
Shapes are compared as curves (price and volume: scaled 0..1 inside the window, RSI: fixed 0..100), so coin price level does not matter."""
import math

TFS = {5: 1, 15: 3, 30: 6, 60: 12}
MAXN = 48


def agg(cs, k):
    """5m rows [t,o,h,l,c,q] -> k-candle rows (only complete buckets, the forming one is dropped)"""
    if k == 1:
        return cs
    out, cur = [], None
    for r in cs:
        b = r[0] // (300 * k)
        if cur is None or cur[0] != b:
            if cur and cur[1] == k:
                out.append(cur[2])
            cur = [b, 0, [r[0], r[1], r[2], r[3], r[4], 0.0]]
        x = cur[2]
        x[2], x[3], x[4] = max(x[2], r[2]), min(x[3], r[3]), r[4]
        x[5] += r[5]
        cur[1] += 1
    if cur and cur[1] == k and k > 1:
        pass  # forming bucket: not appended
    return out


def rsi_series(closes, p=14):
    n = len(closes)
    out = [None] * n
    if n <= p:
        return out
    g = sum(max(closes[i] - closes[i - 1], 0) for i in range(1, p + 1)) / p
    l = sum(max(closes[i - 1] - closes[i], 0) for i in range(1, p + 1)) / p
    out[p] = 100 - 100 / (1 + g / l) if l > 0 else 100.0
    for i in range(p + 1, n):
        d = closes[i] - closes[i - 1]
        g = (g * (p - 1) + max(d, 0)) / p
        l = (l * (p - 1) + max(-d, 0)) / p
        out[i] = 100 - 100 / (1 + g / l) if l > 0 else 100.0
    return out


def layers_of(rows):
    cl = [r[4] for r in rows]
    return {"price": cl, "vol": [r[5] for r in rows], "rsi": rsi_series(cl)}


def norm(v, kind):
    if kind == "rsi":
        return [x / 100.0 for x in v]
    lo, hi = min(v), max(v)
    return [(x - lo) / (hi - lo) for x in v] if hi > lo else [0.5] * len(v)


def resample(v, n):
    if len(v) == n:
        return list(v)
    out = []
    for i in range(n):
        x = i * (len(v) - 1) / (n - 1)
        a = int(x)
        b = min(a + 1, len(v) - 1)
        out.append(v[a] + (v[b] - v[a]) * (x - a))
    return out


def sim(q, w):
    """0..100: how much curve w looks like curve q (both 0..1, same length)"""
    n = len(q)
    rmse = math.sqrt(sum((a - b) ** 2 for a, b in zip(q, w)) / n)
    mq, mw = sum(q) / n, sum(w) / n
    sq = math.sqrt(sum((a - mq) ** 2 for a in q))
    sw = math.sqrt(sum((b - mw) ** 2 for b in w))
    corr = sum((a - mq) * (b - mw) for a, b in zip(q, w)) / (sq * sw) if sq > 1e-9 and sw > 1e-9 else 0.0
    return 100 * max(0.0, 0.6 * (1 - 2 * rmse) + 0.4 * max(0.0, corr))


def prep_query(layers, n):
    """layers {name: [0..1 values bottom->top]} -> {name: normalised curve of n points}"""
    q = {}
    for k, v in (layers or {}).items():
        if k in ("price", "vol", "rsi") and isinstance(v, list) and len(v) >= 3:
            q[k] = norm(resample([float(x) for x in v], n), k)
    return q


def score_window(q, L, a, b):
    """mean similarity over the drawn layers for candles a..b-1 (None if a layer has gaps)"""
    s = 0.0
    for k, curve in q.items():
        w = L[k][a:b]
        if None in w:
            return None
        s += sim(curve, norm(w, k))
    return s / len(q)


def scan(rows, query, tf=15, n=24, mode="live", fwd=12, top=25, stride=2):
    """rows = market_live board rows (for turnover etc), query = prepared layers. Needs market_live.C for candles."""
    import market_live as M
    if isinstance(query, dict) and "opts" in query:  # Pattern screener (chart type + indicators + several timeframes)
        return scan_lab(rows, query, tf)
    k = TFS.get(int(tf), 3)
    n = max(6, min(MAXN, int(n)))
    q = prep_query(query, n)
    if not q:
        raise ValueError("draw something first")
    info = {r["sym"]: r for r in rows}
    out, past = [], []
    for pair, cs in list(M.C.items()):
        sym = M.base(pair)
        r = info.get(sym)
        if not r or r["q24"] < 100_000:
            continue
        ag = agg(cs, k)
        if len(ag) < n + 15:
            continue
        L = layers_of(ag)
        if mode == "live":
            sc = score_window(q, L, len(ag) - n, len(ag))
            if sc is not None:
                out.append({"sym": sym, "score": round(sc), "c60": r.get("c60"), "q24": r["q24"], "vx": r.get("vx"), "px": r["px"], "up_lo": r.get("up_lo")})
        else:
            best = []
            for e in range(n, len(ag) - fwd + 1, stride):
                sc = score_window(q, L, e - n, e)
                if sc is not None and sc >= 70:
                    best.append((sc, e))
            best.sort(reverse=True)
            used = []
            for sc, e in best:
                if all(abs(e - u) >= n for u in used):
                    used.append(e)
                    nxt = ag[e:e + fwd]
                    en = ag[e - 1][4]
                    past.append({"sym": sym, "score": round(sc), "t": ag[e - 1][0] * 1000, "up": round((max(x[2] for x in nxt) / en - 1) * 100, 1), "dn": round((min(x[3] for x in nxt) / en - 1) * 100, 1), "q24": r["q24"]})
                if len(used) >= 2:
                    break
    if mode == "live":
        out.sort(key=lambda z: -z["score"])
        return {"mode": "live", "n": n, "tf": tf, "rows": out[:top]}
    past.sort(key=lambda z: -z["score"])
    sel = past[:60]
    ups = sorted(x["up"] for x in sel)
    summ = {"count": len(sel), "median_up": ups[len(ups) // 2] if ups else None, "share_up5": round(100 * sum(1 for u in ups if u >= 5) / len(ups)) if ups else None,
            "share_dn5": round(100 * sum(1 for x in sel if x["dn"] <= -5) / len(sel)) if sel else None, "fwd_minutes": fwd * k * 5}
    return {"mode": "past", "n": n, "tf": tf, "rows": past[:top], "summary": summ}


# ======================= Pattern screener: chart types, indicators, several timeframes =======================
# Query (sent by the app inside "layers"): {"pat": [0..1 x N, bottom->top], "EMA9": [...], "opts": {...}}
# opts: type candles|line|area|ha|renko|kagi|lb, atr, mode (atr|pct), pct, lines, krev, minvol (M$), minscore, ind [{"t":"EMA","p":9}]
# Everything stays in memory (market_live candles); nothing is written to disk.
import json
import urllib.request

NPT = 48
LAB_TYPES = ("candles", "line", "area", "ha", "renko", "kagi", "lb")


def _atr(c, n):
    k = max(1, min(n, len(c) - 1))
    return sum(abs(c[i] - c[i - 1]) for i in range(len(c) - k, len(c))) / k * 1.6


def transform(ag, typ, o):
    """aggregated candles -> one list of values in the chosen chart type (too few points -> plain closes)"""
    c = [r[4] for r in ag]
    if typ == "ha":
        out, po = [], (ag[0][1] + ag[0][4]) / 2
        pc = None
        for r in ag:
            hc = (r[1] + r[2] + r[3] + r[4]) / 4
            ho = po if pc is None else (po + pc) / 2
            out.append(hc)
            po, pc = ho, hc
        return out
    if typ == "renko":
        b = _atr(c, int(o.get("atr", 14))) if o.get("mode", "atr") == "atr" else c[0] * float(o.get("pct", 1)) / 100
        if b <= 0:
            return c
        out, L = [c[0]], c[0]
        for v in c:
            while v - L >= b:
                L += b
                out.append(L)
            while L - v >= b:
                L -= b
                out.append(L)
        return out if len(out) > 12 else c
    if typ == "lb":
        n = max(2, int(o.get("lines", 3)))
        ln = [[c[0], c[0]]]
        for v in c:
            t = ln[-1]
            m = ln[-n:]
            if t[1] >= t[0]:
                if v > t[1] or v < min(min(x) for x in m):
                    ln.append([t[1], v])
            else:
                if v < t[1] or v > max(max(x) for x in m):
                    ln.append([t[1], v])
        out = [x[1] for x in ln]
        return out if len(out) > 12 else c
    if typ == "kagi":
        rv = _atr(c, int(o.get("atr", 14))) * float(o.get("krev", 1))
        out, d, L = [c[0]], 0, c[0]
        for v in c:
            if d >= 0 and v > L:
                L, d = v, 1
                out[-1] = L
            elif d <= 0 and v < L:
                L, d = v, -1
                out[-1] = L
            elif d == 1 and L - v >= rv:
                d, L = -1, v
                out.append(L)
            elif d == -1 and v - L >= rv:
                d, L = 1, v
                out.append(L)
            elif d == 0 and abs(v - L) >= rv:
                d, L = (1 if v > L else -1), v
                out.append(L)
        return out if len(out) > 12 else c
    return c


def renko_dirs(c, o):
    """closes -> direction of every Renko brick: +1 bullish, -1 bearish"""
    b = _atr(c, int(o.get("atr", 14))) if o.get("mode", "atr") == "atr" else c[0] * float(o.get("pct", 1)) / 100
    out, L = [], c[0]
    if b <= 0:
        return out
    for v in c:
        while v - L >= b:
            L += b
            out.append(1)
        while L - v >= b:
            L -= b
            out.append(-1)
    return out


def score_bricks(dirs, want):
    """% of the user's bricks that equal the coin's newest bricks, same order"""
    m = len(want)
    if len(dirs) < m:
        return 0.0
    return 100.0 * sum(1 for a, b in zip(dirs[-m:], want) if a == b) / m


def ema(a, p):
    k, e, out = 2.0 / (p + 1), a[0], []
    for v in a:
        e = v * k + e * (1 - k)
        out.append(e)
    return out


def sma(a, p):
    return [sum(a[max(0, i - p + 1):i + 1]) / len(a[max(0, i - p + 1):i + 1]) for i in range(len(a))]


def ind_of(t, p, a):
    return ema(a, p) if t == "EMA" else sma(a, p)


def _ms(a):
    m = sum(a) / len(a)
    s = math.sqrt(sum((x - m) ** 2 for x in a) / len(a))
    return m, (s if s > 1e-12 else 1.0)


def score_lab(ser, pat, inds):
    """best match 0..100 over several window lengths. Price and indicator curves are normalised TOGETHER
    (by the price curve), so 'EMA below price, sloping down' is part of the pattern. -> (score, window length)"""
    pv = resample([float(x) for x in pat], NPT)
    pm, ps = _ms(pv)
    pn = [(v - pm) / ps for v in pv]
    qi = [(t, p, [(v - pm) / ps for v in resample([float(x) for x in vals], NPT)]) for t, p, vals in inds]
    best = (0.0, 0)
    for w in (.45, .6, .75, .9, 1.0):
        L = int(len(ser) * w)
        if L < 12:
            continue
        win = ser[-L:]
        wm, wsd = _ms(win)
        e, n = 0.0, 0
        for a, b in zip(resample(win, NPT), pn):
            e += ((a - wm) / wsd - b) ** 2
            n += 1
        for t, p, q in qi:
            iv = resample(ind_of(t, p, ser)[-L:], NPT)
            for a, b in zip(iv, q):
                e += ((a - wm) / wsd - b) ** 2
                n += 1
        s = max(0.0, 1 - math.sqrt(e / n) / 1.1) * 100
        if s > best[0]:
            best = (s, L)
    return best


def _depth_http(pair):
    """resting orders of the top 50 levels, USD: {"bid":..,"ask":..} or None (CoinDCX public futures order book)"""
    import market_live as M
    try:
        req = urllib.request.Request("%s/market_data/v3/orderbook/%s-futures/50" % (M.DCX_PUB, pair), headers={"User-Agent": "Mozilla/5.0 market-board"})
        d = json.load(urllib.request.urlopen(req, timeout=4))
        f = lambda side: round(sum(float(p) * float(q) for p, q in (d.get(side) or {}).items()))
        b, a = f("bids"), f("asks")
        return {"bid": b, "ask": a} if b + a > 0 else None
    except Exception:
        return None


DEPTH = _depth_http  # replaceable in tests


def _mini(ag, ser, typ, inds, L):
    win = ser[-L:]
    m = {"type": typ, "line": [round(x, 8) for x in resample(win, 40)],
         "inds": {"%s%d" % (t, p): [round(x, 8) for x in resample(ind_of(t, p, ser)[-L:], 40)] for t, p, _ in inds}}
    if typ == "candles":
        part = ag[-L:]
        g = max(1, -(-len(part) // 40))
        m["ohlc"] = [[x[0][1], max(y[2] for y in x), min(y[3] for y in x), x[-1][4]] for x in (part[i:i + g] for i in range(0, len(part), g))]
    return m


def scan_lab(rows, query, tf):
    import market_live as M
    from concurrent.futures import ThreadPoolExecutor
    o = dict(query.get("opts") or {})
    typ = o.get("type", "candles")
    if typ not in LAB_TYPES:
        typ = "candles"
    pat = query.get("pat")
    want = []
    if typ == "renko" and isinstance(o.get("bricks"), list):
        want = [1 if x > 0 else -1 for x in o["bricks"][:40] if x in (1, -1)]
        if len(want) < 3:
            raise ValueError("kam se kam 3 brick lagao")
    if not want and not (isinstance(pat, list) and len(pat) >= 8):
        raise ValueError("draw the pattern first")
    inds = []
    for d in (o.get("ind") or [])[:6]:
        t, p = d.get("t"), int(d.get("p", 0))
        vals = query.get("%s%d" % (t, p))
        if t in ("EMA", "SMA") and 2 <= p <= 200 and isinstance(vals, list) and len(vals) >= 8:
            inds.append((t, p, vals))
    import candle_scan
    tfs = [int(t) for t in (tf if isinstance(tf, list) else [tf]) if candle_scan.ok_tf(t)][:4] or [15]
    minvol = float(o.get("minvol", 0)) * 1e6
    minscore = float(o.get("minscore", 0))
    info = {r["sym"]: r for r in rows}
    out = []
    for t in tfs:  # intervals above 2h come from CoinDCX 1h/4h/1D candles: load them for all candidate coins at once
        candle_scan.prefetch([p for p in M.C if info.get(M.base(p)) and info[M.base(p)]["q24"] >= max(100_000, minvol)], t)
    for pair, cs in list(M.C.items()):
        r = info.get(M.base(pair))
        if not r or r["q24"] < max(100_000, minvol):
            continue
        best = None
        for t in tfs:
            try:
                ag = candle_scan.series(pair, cs, t)
            except Exception:
                continue
            if len(ag) < 30:
                continue
            if want:
                dirs = renko_dirs([x[4] for x in ag], o)
                sc, L = score_bricks(dirs, want), len(want) + 1
                ser = [0]
                for d in dirs:
                    ser.append(ser[-1] + d)
                if len(dirs) < len(want):
                    continue
            else:
                ser = transform(ag, typ, o)
                if len(ser) < 12:
                    continue
                sc, L = score_lab(ser, pat, inds)
            if L and (best is None or sc > best[0]):
                best = (sc, L, int(t), ag, ser)
        if best and best[0] >= minscore:
            sc, L, t, ag, ser = best
            out.append({"sym": r["sym"], "pair": pair, "score": round(sc), "tf": t, "q24": r["q24"], "px": r["px"], "c60": r.get("c60"), "vx": r.get("vx"), "up_lo": r.get("up_lo"), "mini": _mini(ag, ser, typ, inds, L)})
    out.sort(key=lambda z: (-z["score"], -z["q24"]))
    out = out[:25]
    with ThreadPoolExecutor(8) as ex:
        for x, d in zip(out, ex.map(lambda z: DEPTH(z["pair"]), out)):
            x["depth"] = d
    return {"mode": "lab", "tfs": tfs, "type": typ, "scanned": len(M.C), "rows": out}
