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
