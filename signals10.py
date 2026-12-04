"""Candle-only triggers for LONG and SHORT (short = the same triggers on the upside-down chart). Pure Python: used by lab30.py (study) and setups10.py (live server).
Every value at a candle uses that candle and older ones only. Entry = close of the last 5m candle of the signal candle."""
import bisect
import pump_multi as MU

STEP = 300000
TFS = {"5m": 1, "15m": 3, "1h": 12, "4h": 48}
SLS10 = (0.02, 0.03, 0.04)
TP10 = 0.10
TRAIL10 = (False, True)          # True: after +5% the stop follows 3% behind the best price
VAR10 = [(s, t) for s in SLS10 for t in TRAIL10]
VOLG, LIQG, RNGG = (0, 3, 5), (1e6, 5e6), (0.0, 0.08, 0.15)


def var_name(x):
    s, t = VAR10[x]
    return "SL %d%%, target 10%%, %s" % (round(s * 100), "+5% ke baad 3% trail" if t else "trail nahi")


def invert(c5):
    """upside-down chart: a fall becomes a rise, so every long trigger becomes its short twin"""
    return [{"t": r["t"], "o": 1 / r["o"], "h": 1 / r["l"], "l": 1 / r["h"], "c": 1 / r["c"], "v": r["v"], "q": r["q"],
             "tb": None, "n": None, "oi": None, "fr": None} for r in c5]


def plain(c5):
    return [{"t": r["t"], "o": r["o"], "h": r["h"], "l": r["l"], "c": r["c"], "v": r["v"], "q": r["q"],
             "tb": None, "n": None, "oi": None, "fr": None} for r in c5]


def scan(c5, since):
    """-> {j (index in c5): {(tf, trigger): volume x}} for signal candles that closed after `since` (ms)"""
    import lab30_triggers as X
    t5 = [r["t"] for r in c5]
    sig = {}
    old = (MU.K, MU.BPD)
    try:
        for tf, k in TFS.items():
            MU.K, MU.BPD = k, 288 // k
            c = c5 if k == 1 else MU.agg15(c5)
            per_day = 288 // k
            if len(c) <= 60:
                continue
            T = MU.triggers(c)
            T.update(X.extra_triggers(c, per_day))
            cq = [0.0]
            for x in c:
                cq.append(cq[-1] + x["q"])
            for i in range(30, len(c)):
                end = c[i]["t"] + k * STEP
                if end <= since:
                    continue
                j = bisect.bisect_left(t5, end) - 1
                if j < 288 or t5[j] < c[i]["t"]:
                    continue
                w = min(per_day, i)
                base = (cq[i] - cq[i - w]) / w
                vx = c[i]["q"] / base if base > 0 else 0.0
                names = [nm for nm, a in T.items() if a[i] and not nm.startswith(("flow_", "oi_", "funding_"))]
                if vx >= 5 and c[i]["c"] > c[i]["o"]:
                    names.append("volume_spike_only")
                for m in (3, 5, 7):
                    if len(names) >= m:
                        names.append("confluence_%dplus" % m)
                for nm in names:
                    sig.setdefault(j, {})[(tf, nm)] = vx
    finally:
        MU.K, MU.BPD = old
    return sig


def context(c5, j):
    """-> (24h traded value, 24h range) at candle j, from the REAL (not inverted) candles"""
    day = c5[max(0, j - 287):j + 1]
    return sum(r["q"] for r in day), max(r["h"] for r in day) / min(r["l"] for r in day) - 1


def levels(px, side, sl):
    d = 1 if side == "LONG" else -1
    return px * (1 - d * sl), px * (1 + d * TP10)
