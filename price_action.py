"""Price action scanner: support, resistance, trend lines, breakout, order block, fair value gap, on a chosen timeframe, for meme coins or all coins.
Only CLOSED candles. Nothing stored. The "short side" version of every pattern is the same code run on mirrored (negated) candles.
These are chart levels, NOT tested trade signals."""
import time

MEME = set(("DOGE 1000SHIB 1000PEPE 1000BONK 1000FLOKI WIF BOME MEME POPCAT BRETT TURBO NEIRO MOODENG PNUT GOAT ACT MEW PENGU FARTCOIN SPX TRUMP 1MBABYDOGE GIGGLE JELLYJELLY "
            "PIPPIN GRIFFAIN ZEREBRO MUBARAK BROCCOLI714 TST BAN DOGS NOT HMSTR PEOPLE 1000CAT 1000CHEEMS DEGEN MYRO CHILLGUY USELESS 4 MARSCOIN SWARMS").split())
TYPES = {"support": ("Support", False), "resistance": ("Resistance", True), "trend_up": ("Trend line (upar, support)", False), "trend_down": ("Trend line (neeche, resistance)", True),
         "breakout": ("Resistance breakout", False), "breakdown": ("Support breakdown", True), "ob_bull": ("Bullish order block", False), "ob_bear": ("Bearish order block", True),
         "fvg_bull": ("Bullish FVG (gap)", False), "fvg_bear": ("Bearish FVG (gap)", True)}
BARS, WING = 150, 3


def mirror(c):
    return [[r[0], -r[1], -r[3], -r[2], -r[4], r[5]] for r in c]


def atr(c, n=14):
    p = c[-n:]
    return sum(r[2] - r[3] for r in p) / len(p)


def pivot_lows(c):
    return [i for i in range(WING, len(c) - WING) if c[i][3] == min(r[3] for r in c[i - WING:i + WING + 1])]


def levels(c, a):
    """clusters of swing lows AND swing highs -> [(price, touches, first index)]"""
    pts = sorted([(c[i][3], i) for i in pivot_lows(c)] + [(-mirror([c[i]])[0][3], i) for i in range(WING, len(c) - WING) if c[i][2] == max(r[2] for r in c[i - WING:i + WING + 1])])
    groups = []
    for p, i in pts:
        if groups and p - groups[-1][0][0] <= 0.6 * a:
            groups[-1].append((p, i))
        else:
            groups.append([(p, i)])
    return [(sum(p for p, _ in g) / len(g), len(g), min(i for _, i in g)) for g in groups if len(g) >= 2]


def find_support(c, a, near):
    px = c[-1][4]
    best = None
    for lv, n, first in levels(c, a):
        d = (px - lv) / abs(px)
        if -0.25 * a / abs(px) <= d <= near and (best is None or (n, -d) > (best["touches"], -best["dist"])):
            best = {"touches": n, "dist": d, "line": [first, lv, len(c) - 1, lv]}
    return best


def find_breakout(c, a, near):
    """newest closed candle closed ABOVE a level that the candle before had not closed above"""
    px, prev = c[-1][4], c[-2][4]
    hit = [(n, lv, first) for lv, n, first in levels(c[:-1], a) if prev <= lv < px]
    if not hit:
        return None
    n, lv, first = max(hit)
    return {"touches": n, "dist": (px - lv) / abs(px), "line": [first, lv, len(c) - 1, lv]}


def find_trend(c, a, near):
    """rising line under the swing lows, never closed through, price now close to it"""
    px, last = c[-1][4], len(c) - 1
    piv = pivot_lows(c)[-14:]
    best = None
    for x, i in enumerate(piv):
        for j in piv[x + 1:]:
            if j - i < 8 or c[j][3] <= c[i][3]:
                continue
            m = (c[j][3] - c[i][3]) / (j - i)
            at = lambda k: c[i][3] + m * (k - i)
            if any(c[k][4] < at(k) - 0.3 * a for k in range(i, len(c))):
                continue
            d = (px - at(last)) / abs(px)
            if d > near:
                continue
            n = sum(1 for k in piv if k >= i and abs(c[k][3] - at(k)) <= 0.35 * a)
            if best is None or (n, last - i) > (best["touches"], last - best["line"][0]):
                best = {"touches": n, "dist": d, "line": [i, c[i][3], last, at(last)]}
    return best


def find_ob(c, a, near):
    """last red candle before a strong move up (2 x ATR within 3 candles), zone not closed through since; price in or just above it"""
    px = c[-1][4]
    for i in range(len(c) - 5, max(len(c) - 100, 0), -1):
        o, h, l, cl = c[i][1:5]
        if cl >= o or max(r[4] for r in c[i + 1:i + 4]) - h < 2 * a or any(r[4] < l for r in c[i + 1:]):
            continue
        d = (px - h) / abs(px)
        if l <= px and d <= near:
            return {"touches": 1, "dist": max(d, 0.0), "zone": [i, l, h]}
    return None


def find_fvg(c, a, near):
    px = c[-1][4]
    for i in range(len(c) - 2, max(len(c) - 100, 2), -1):
        lo, hi = c[i - 2][2], c[i][3]
        if hi - lo < 0.4 * a or any(r[3] <= lo for r in c[i + 1:]):
            continue
        d = (px - hi) / abs(px)
        if lo <= px and d <= near:
            return {"touches": 1, "dist": max(d, 0.0), "zone": [i - 2, lo, hi]}
    return None


FIND = {"support": find_support, "resistance": find_support, "trend_up": find_trend, "trend_down": find_trend,
        "breakout": find_breakout, "breakdown": find_breakout, "ob_bull": find_ob, "ob_bear": find_ob, "fvg_bull": find_fvg, "fvg_bear": find_fvg}


def detect(candles, kind, near=0.02):
    """candles [t,o,h,l,c,q] closed -> {touches, dist (fraction), line [i1,p1,i2,p2] or zone [i,low,high], candles shown} or None"""
    c = candles[-BARS:]
    if len(c) < 40:
        return None
    flip = TYPES[kind][1]
    w = mirror(c) if flip else c
    a = atr(w)
    if a <= 0:
        return None
    r = FIND[kind](w, a, near)
    if not r:
        return None
    start = max(0, len(c) - 80)
    if "line" in r:
        i, p, j, q = r["line"]
        if i < start:  # clip to the shown candles
            p = p + (q - p) * (start - i) / max(1, j - i)
            i = start
        r["line"] = [i - start, abs(p), j - start, abs(q)]
        r["level"] = abs(q)
    else:
        i, lo, hi = r["zone"]
        lo, hi = sorted((abs(lo), abs(hi)))
        r["zone"] = [max(0, i - start), lo, hi]
        r["level"] = hi if not flip else lo
    r["ohlc"] = [x[1:5] for x in c[start:]]
    r["dist"] = round(r["dist"] * 100, 2)
    return r


def candles(pair, cs5, tf):
    import candle_scan as S
    if tf < 60:
        return S.series(pair, cs5, tf)
    m, code, secs = S._base_for(tf)
    rows = S.fetch_base(pair, m, code, secs)
    if tf != m:
        rows = S.agg_n(rows, tf * 60)
    return [r for r in rows if r[0] + tf * 60 <= time.time()]


def scan(rows, kind, tf=15, meme=True, near=2.0, minvol=0.5):
    import market_live as M, candle_scan as S
    if kind not in TYPES or not S.ok_tf(tf):
        raise ValueError("bad choice")
    tf, near = int(tf), max(0.2, min(10.0, float(near))) / 100
    info = {r["sym"]: r for r in rows}
    pairs = [p for p in list(M.C) if info.get(M.base(p)) and info[M.base(p)]["q24"] >= max(100_000, float(minvol) * 1e6) and (not meme or M.base(p) in MEME)]
    if tf > 120:
        S.prefetch(pairs, tf)
    out, failed = [], 0
    for p in pairs:
        try:
            r = detect(candles(p, M.C[p], tf), kind, near)
        except Exception:
            failed += 1
            continue
        if r:
            i = info[M.base(p)]
            out.append(dict(r, sym=i["sym"], px=i["px"], q24=i["q24"], c60=i.get("c60"), tf=tf))
    out.sort(key=lambda z: (-z["touches"], z["dist"]))
    return {"rows": out[:30], "total": len(out), "scanned": len(pairs), "failed": failed}
