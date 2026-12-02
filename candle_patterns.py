"""Candlestick patterns + indicator signals on any candle list [t, o, h, l, c, q] (oldest first), any timeframe.
Every signal at bar i uses ONLY bars <= i (no peeking at the future), so the same code is safe for live scanning and for back-testing.
  PATTERNS  = {name: {"dir": bull|bear|neutral, "kind": candle|indicator, "bars": n, "desc": plain-words explanation}}  (the app shows this list; tap = description)
  scan_all(c) -> {name: [bar index, ...]}        (all signals on the whole list)
  last_hits(c) -> [name, ...]                    (signals on the newest closed bar)"""
PATTERNS = {
    "doji": ("neutral", "candle", 1, "Open and close almost equal (tiny body): buyers and sellers are balanced. Matters after a long move."),
    "hammer": ("bull", "candle", 1, "Small body at the top, long lower wick, after a fall: sellers pushed down, buyers brought it back."),
    "bull_pin": ("bull", "candle", 1, "Lower wick more than 2x the body and closing in the top third: a rejected low."),
    "shooting_star": ("bear", "candle", 1, "Small body at the bottom, long upper wick, after a rise: buyers pushed up, sellers took it back."),
    "bull_engulf": ("bull", "candle", 2, "Green candle whose body fully covers the previous red body: buyers take over."),
    "bear_engulf": ("bear", "candle", 2, "Red candle whose body fully covers the previous green body: sellers take over."),
    "bull_harami": ("bull", "candle", 2, "Small green candle inside the body of the previous big red one: the fall is slowing."),
    "bear_harami": ("bear", "candle", 2, "Small red candle inside the body of the previous big green one: the rise is slowing."),
    "piercing": ("bull", "candle", 2, "Red candle, then green opening lower and closing above the middle of the red body."),
    "dark_cloud": ("bear", "candle", 2, "Green candle, then red opening higher and closing below the middle of the green body."),
    "tweezer_bottom": ("bull", "candle", 2, "Two candles with the same low after a fall: the low was defended twice."),
    "tweezer_top": ("bear", "candle", 2, "Two candles with the same high after a rise: the high was rejected twice."),
    "morning_star": ("bull", "candle", 3, "Big red, small indecision candle, big green closing into the first body: a bottom turn."),
    "evening_star": ("bear", "candle", 3, "Big green, small indecision candle, big red closing into the first body: a top turn."),
    "three_white": ("bull", "candle", 3, "Three green candles in a row, each closing higher with real bodies: steady buying."),
    "three_black": ("bear", "candle", 3, "Three red candles in a row, each closing lower with real bodies: steady selling."),
    "marubozu_bull": ("bull", "candle", 1, "Big green candle with almost no wicks: buyers controlled the whole candle."),
    "marubozu_bear": ("bear", "candle", 1, "Big red candle with almost no wicks: sellers controlled the whole candle."),
    "inside_bar": ("neutral", "candle", 2, "Candle fully inside the previous candle's range: squeeze before a move."),
    "outside_bar": ("neutral", "candle", 2, "Candle that breaks both the high and the low of the previous one: volatility expansion."),
    "vol_spike": ("neutral", "indicator", 21, "Volume at least 3x the average of the last 20 candles with a green candle: money arrives."),
    "breakout20": ("bull", "indicator", 21, "Close above the highest high of the last 20 candles: range breakout."),
    "breakdown20": ("bear", "indicator", 21, "Close below the lowest low of the last 20 candles."),
    "squeeze_break": ("bull", "indicator", 40, "Bollinger bands were at their narrowest in 20 candles, now the close breaks above the upper band."),
    "rsi_up30": ("bull", "indicator", 15, "RSI(14) crosses back above 30 (oversold bounce)."),
    "rsi_dn70": ("bear", "indicator", 15, "RSI(14) crosses back below 70 (overbought rollover)."),
    "rsi_over70": ("neutral", "indicator", 15, "RSI(14) crosses above 70: strong momentum (in pumps often the start, not the end)."),
    "ema_cross_up": ("bull", "indicator", 22, "EMA9 crosses above EMA21."),
    "ema_cross_dn": ("bear", "indicator", 22, "EMA9 crosses below EMA21."),
    "macd_up": ("bull", "indicator", 36, "MACD line crosses above its signal line."),
    "macd_dn": ("bear", "indicator", 36, "MACD line crosses below its signal line."),
    "higher_lows3": ("bull", "indicator", 7, "Three rising swing lows in a row: a staircase up."),
}


def _ema(a, p):
    k, out, e = 2 / (p + 1), [], None
    for x in a:
        e = x if e is None else e + k * (x - e)
        out.append(e)
    return out


def _rsi(cl, p=14):
    out = [None] * len(cl)
    if len(cl) <= p:
        return out
    g = sum(max(cl[i] - cl[i - 1], 0) for i in range(1, p + 1)) / p
    l = sum(max(cl[i - 1] - cl[i], 0) for i in range(1, p + 1)) / p
    out[p] = 100 - 100 / (1 + g / l) if l else 100.0
    for i in range(p + 1, len(cl)):
        d = cl[i] - cl[i - 1]
        g, l = (g * (p - 1) + max(d, 0)) / p, (l * (p - 1) + max(-d, 0)) / p
        out[i] = 100 - 100 / (1 + g / l) if l else 100.0
    return out


def scan_all(c):
    n = len(c)
    hits = {k: [] for k in PATTERNS}
    if n < 2:
        return hits
    o, h, l, cl, q = ([r[j] for r in c] for j in (1, 2, 3, 4, 5))
    body = [abs(cl[i] - o[i]) for i in range(n)]
    rng = [max(h[i] - l[i], 1e-12) for i in range(n)]
    avgb = [sum(body[max(0, i - 10):i]) / max(1, min(10, i)) for i in range(n)]  # average body of the previous 10 (not including i)
    up = lambda i: cl[i] > o[i]
    dn = lambda i: cl[i] < o[i]
    big = lambda i: avgb[i] > 0 and body[i] >= 1.2 * avgb[i]
    fall = lambda i: i >= 4 and cl[i - 1] < cl[i - 4] * 0.995  # prior 3 candles went down
    rise = lambda i: i >= 4 and cl[i - 1] > cl[i - 4] * 1.005
    A = lambda k, i: hits[k].append(i)
    for i in range(1, n):
        lw, uw = min(o[i], cl[i]) - l[i], h[i] - max(o[i], cl[i])
        if body[i] <= 0.1 * rng[i] and rng[i] > 0:
            A("doji", i)
        if body[i] > 0 and lw >= 2 * body[i] and uw <= max(0.5 * body[i], 0.15 * rng[i]) and fall(i):
            A("hammer", i)
        if body[i] > 0 and lw >= 2 * body[i] and cl[i] >= l[i] + 0.66 * rng[i]:
            A("bull_pin", i)
        if body[i] > 0 and uw >= 2 * body[i] and lw <= max(0.5 * body[i], 0.15 * rng[i]) and rise(i):
            A("shooting_star", i)
        if body[i] >= 0.85 * rng[i] and big(i):
            A("marubozu_bull" if up(i) else "marubozu_bear", i)
        if dn(i - 1) and up(i) and o[i] <= cl[i - 1] and cl[i] >= o[i - 1] and body[i] > body[i - 1]:
            A("bull_engulf", i)
        if up(i - 1) and dn(i) and o[i] >= cl[i - 1] and cl[i] <= o[i - 1] and body[i] > body[i - 1]:
            A("bear_engulf", i)
        if dn(i - 1) and up(i) and big(i - 1) and o[i] < cl[i - 1] and cl[i] > (o[i - 1] + cl[i - 1]) / 2 and cl[i] < o[i - 1]:
            A("piercing", i)
        if up(i - 1) and dn(i) and big(i - 1) and o[i] > cl[i - 1] and cl[i] < (o[i - 1] + cl[i - 1]) / 2 and cl[i] > o[i - 1]:
            A("dark_cloud", i)
        if dn(i - 1) and up(i) and big(i - 1) and max(o[i], cl[i]) < max(o[i - 1], cl[i - 1]) and min(o[i], cl[i]) > min(o[i - 1], cl[i - 1]) and body[i] < 0.6 * body[i - 1]:
            A("bull_harami", i)
        if up(i - 1) and dn(i) and big(i - 1) and max(o[i], cl[i]) < max(o[i - 1], cl[i - 1]) and min(o[i], cl[i]) > min(o[i - 1], cl[i - 1]) and body[i] < 0.6 * body[i - 1]:
            A("bear_harami", i)
        tol = 0.0005 * cl[i]
        if abs(l[i] - l[i - 1]) <= tol and fall(i) and dn(i - 1) and up(i):
            A("tweezer_bottom", i)
        if abs(h[i] - h[i - 1]) <= tol and rise(i) and up(i - 1) and dn(i):
            A("tweezer_top", i)
        if h[i] < h[i - 1] and l[i] > l[i - 1]:
            A("inside_bar", i)
        if h[i] > h[i - 1] and l[i] < l[i - 1]:
            A("outside_bar", i)
        if i >= 2:
            a, b = i - 2, i - 1
            small = body[b] <= 0.5 * max(body[a], 1e-12)
            if dn(a) and big(a) and small and up(i) and cl[i] > (o[a] + cl[a]) / 2:
                A("morning_star", i)
            if up(a) and big(a) and small and dn(i) and cl[i] < (o[a] + cl[a]) / 2:
                A("evening_star", i)
            if up(a) and up(b) and up(i) and cl[a] < cl[b] < cl[i] and min(body[a], body[b], body[i]) >= 0.5 * max(avgb[i], 1e-12) and o[b] > o[a] and o[i] > o[b]:
                A("three_white", i)
            if dn(a) and dn(b) and dn(i) and cl[a] > cl[b] > cl[i] and min(body[a], body[b], body[i]) >= 0.5 * max(avgb[i], 1e-12) and o[b] < o[a] and o[i] < o[b]:
                A("three_black", i)
    # indicators
    rs = _rsi(cl)
    e9, e21, e12, e26 = _ema(cl, 9), _ema(cl, 21), _ema(cl, 12), _ema(cl, 26)
    macd = [a - b for a, b in zip(e12, e26)]
    sig = _ema(macd, 9)
    for i in range(1, n):
        if rs[i] is not None and rs[i - 1] is not None:
            if rs[i - 1] < 30 <= rs[i]:
                A("rsi_up30", i)
            if rs[i - 1] > 70 >= rs[i]:
                A("rsi_dn70", i)
            if rs[i - 1] <= 70 < rs[i]:
                A("rsi_over70", i)
        if i >= 21:
            if e9[i - 1] <= e21[i - 1] and e9[i] > e21[i]:
                A("ema_cross_up", i)
            if e9[i - 1] >= e21[i - 1] and e9[i] < e21[i]:
                A("ema_cross_dn", i)
        if i >= 35:
            if macd[i - 1] <= sig[i - 1] and macd[i] > sig[i]:
                A("macd_up", i)
            if macd[i - 1] >= sig[i - 1] and macd[i] < sig[i]:
                A("macd_dn", i)
        if i >= 20:
            av = sum(q[i - 20:i]) / 20
            if av > 0 and q[i] >= 3 * av and up(i):
                A("vol_spike", i)
            if cl[i] > max(h[i - 20:i]):
                A("breakout20", i)
            if cl[i] < min(l[i - 20:i]):
                A("breakdown20", i)
        if i >= 40:
            def bw(j):
                w = cl[j - 19:j + 1]
                m = sum(w) / 20
                sd = (sum((x - m) ** 2 for x in w) / 20) ** 0.5
                return 4 * sd / m if m else 0, m + 2 * sd
            wd, upper = bw(i)
            prev = [bw(j)[0] for j in range(i - 20, i)]
            if prev and min(prev) > 0 and min(prev) <= wd * 1.15 and wd <= 1.3 * min(prev) and cl[i] > bw(i - 1)[1] and cl[i - 1] <= bw(i - 1)[1]:
                A("squeeze_break", i)
        if i >= 8:
            lows = [j for j in range(i - 6, i - 1) if l[j] < l[j - 1] and l[j] < l[j + 1]]
            if len(lows) >= 3 and l[lows[-3]] < l[lows[-2]] < l[lows[-1]]:
                A("higher_lows3", i)
    return hits


def last_hits(c):
    """patterns on the newest bar of the list (pass only CLOSED candles)"""
    if len(c) < 3:
        return []
    i = len(c) - 1
    return [k for k, v in scan_all(c).items() if v and v[-1] == i]
