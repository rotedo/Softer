"""extra candle triggers, pure Python (shared by lab30.py and the live server)"""
import pump_multi as MU


def extra_triggers(c, per_day):
    n = len(c)
    cl = [x["c"] for x in c]
    q = [x["q"] for x in c]
    T = {}
    e9, e21 = MU.ema(cl, 9), MU.ema(cl, 21)
    T["ema9_21_cross"] = [i > 22 and e9[i] > e21[i] and e9[i - 1] <= e21[i - 1] for i in range(n)]
    for p in (3, 6, 10):
        T[f"candle_jump{p}pct"] = [x["c"] / x["o"] - 1 >= p / 100 for x in c]
    pv, vv, vw = [0.0], [0.0], [None] * n
    for x in c:
        pv.append(pv[-1] + (x["h"] + x["l"] + x["c"]) / 3 * x["v"])
        vv.append(vv[-1] + x["v"])
    for i in range(per_day, n):
        d = vv[i + 1] - vv[i + 1 - per_day]
        vw[i] = (pv[i + 1] - pv[i + 1 - per_day]) / d if d > 0 else None
    T["vwap24h_cross"] = [i > per_day and vw[i] and vw[i - 1] and cl[i] > vw[i] and cl[i - 1] <= vw[i - 1] for i in range(n)]
    obv = [0.0]
    for i in range(1, n):
        obv.append(obv[-1] + (c[i]["v"] if cl[i] > cl[i - 1] else -c[i]["v"] if cl[i] < cl[i - 1] else 0))
    T["obv_48_high"] = [i > 49 and obv[i] > max(obv[i - 48:i]) >= obv[i - 1] for i in range(n)]
    sq = [False] * n
    for i in range(max(per_day + 1, 24), n):
        hi = max(x["h"] for x in c[i - 24:i])
        lo = min(x["l"] for x in c[i - 24:i])
        sq[i] = hi / lo - 1 < 0.06 and cl[i] > hi
    T["quiet_base_break"] = sq
    T["green3_vol_up"] = [i > 3 and all(c[j]["c"] > c[j]["o"] and q[j] > q[j - 1] for j in (i - 2, i - 1, i)) for i in range(n)]
    h4 = max(1, per_day // 6)
    T["oi_build_flat_price"] = [i > h4 + 1 and bool(c[i]["oi"] and c[i - h4]["oi"]) and c[i]["oi"] / c[i - h4]["oi"] >= 1.05 and abs(cl[i] / cl[i - h4] - 1) < 0.03 for i in range(n)]
    T["funding_negative"] = [i > 1 and c[i]["fr"] is not None and c[i]["fr"] <= -0.0002 and c[i]["c"] > c[i]["o"] for i in range(n)]
    return T
