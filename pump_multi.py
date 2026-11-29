"""MULTI test: many chart types (candles, Heikin Ashi, Renko, Line Break, Kagi), indicators (SMA cross, RSI, MACD, Bollinger, Supertrend, Donchian) and order-flow (taker-buy share,
trade-count spike, open-interest jump), all on 15-minute candles, each combined with a volume spike gate and a 'not late' gate. Entry = close of the signal candle.
STOP LOSS = the lowest low of the last L 15-min candles (a real swing low, so it stays SMALL; if it is more than 8% away there is NO signal). After entry the stop is trailed under the
lowest low of the last M candles (the market keeps going up in a good pump, so a swing-low trail is not hit). Max hold 3 days. Costs: fee 0.1% + slippage 0.1% each side + funding 0.03%/8h.
Protocol: settings are ranked on group A ONLY, the best are tested unchanged on group B and on the user's coins; C and D are never touched. Past data only at every signal."""
import statistics as st, time
import pump_swing as SW, pump_wf as W

MAXRISK, HOLD, FUND = 0.08, 288, 0.0003
K, BPD = 3, 96  # 5-min bars per candle (3 = 15-min, 1 = 5-min), candles per day


def set_tf(k):
    global K, BPD, HOLD
    K, BPD, HOLD = k, 288 // k, 864 // k

NMIN_A, NMIN_FAM = 20, 15
COMBOS = [(4, 8), (4, 16), (8, 8), (8, 16)]  # (L candles for the first stop, M candles for the trailing stop)
VOLS, LATES = (3, 5, 10), (20, 50)
FAMILY = {}


def agg15(c5):
    out, cur, n = [], None, 0
    for x in c5:
        b = x["t"] // (300000 * K)
        if cur is None or cur["_b"] != b:
            if cur and n == K:
                out.append(cur)
            cur, n = {"_b": b, "t": b * 300000 * K, "o": x["o"], "h": x["h"], "l": x["l"], "c": x["c"], "v": x["v"], "q": x["q"], "tb": x.get("tb"), "n": x.get("n"), "oi": x.get("oi"), "fr": x.get("fr")}, 0
        else:
            cur["h"], cur["l"], cur["c"] = max(cur["h"], x["h"]), min(cur["l"], x["l"]), x["c"]
            cur["v"] += x["v"]
            cur["q"] += x["q"]
            if x.get("tb") is not None:
                cur["tb"] = (cur["tb"] or 0) + x["tb"]
            if x.get("n") is not None:
                cur["n"] = (cur["n"] or 0) + x["n"]
            if x.get("oi") is not None:
                cur["oi"] = x["oi"]
            if x.get("fr") is not None:
                cur["fr"] = x["fr"]
        n += 1
    if cur and n == K:
        out.append(cur)
    return out


def sma(v, p):
    out, s = [None] * len(v), 0.0
    for i, x in enumerate(v):
        s += x
        if i >= p:
            s -= v[i - p]
        if i >= p - 1:
            out[i] = s / p
    return out


def ema(v, p, start=0):
    out, k, e = [None] * len(v), 2 / (p + 1), None
    for i in range(start, len(v)):
        e = v[i] if e is None else e + k * (v[i] - e)
        out[i] = e
    return out


def renko(cl, pct):
    n, top, bot, d, streak, out = len(cl), cl[0], cl[0], 0, 0, []
    for x in cl:
        while x >= top * (1 + pct):
            bot, top = top, top * (1 + pct)
            streak = streak + 1 if d == 1 else 1
            d = 1
        while x <= bot * (1 - pct):
            top, bot = bot, bot * (1 - pct)
            streak = streak - 1 if d == -1 else -1
            d = -1
        out.append(streak)
    return out


def linebreak(cl):
    lines, cnt, out = [], 0, []
    for x in cl:
        if not lines:
            lines.append((x, x))
            out.append(0)
            continue
        o, c_ = lines[-1]
        up = c_ >= o
        if up and x > c_:
            lines.append((c_, x)); cnt = cnt + 1 if cnt > 0 else 1
        elif (not up) and x < c_:
            lines.append((c_, x)); cnt = cnt - 1 if cnt < 0 else -1
        else:
            lo3 = min(min(a, b) for a, b in lines[-3:])
            hi3 = max(max(a, b) for a, b in lines[-3:])
            if up and x < lo3:
                lines.append((o, x)); cnt = -1
            elif (not up) and x > hi3:
                lines.append((o, x)); cnt = 1
        out.append(cnt)
    return out


def kagi(cl, rev):
    d, end, prior_peak, yang, out = 1, cl[0], None, [], []
    for x in cl:
        if d == 1:
            if x > end:
                end = x
            elif x <= end * (1 - rev):
                prior_peak, d, end = end, -1, x
        else:
            if x < end:
                end = x
            elif x >= end * (1 + rev):
                d, end = 1, x
        out.append(d == 1 and prior_peak is not None and end > prior_peak)
    return out


def triggers(c):
    """-> {name: [bool per candle]}. Every value at candle i uses candles up to i only."""
    n = len(c)
    cl, hi, lo, op = ([x[k] for x in c] for k in ("c", "h", "l", "o"))
    T, F = {}, FAMILY
    def put(name, fam, arr):
        T[name] = arr
        F[name] = fam
    for p in (9, 20):
        s = sma(cl, p)
        put(f"sma{p}_cross", "sma_cross", [i > p and cl[i] > s[i] and cl[i - 1] <= s[i - 1] for i in range(n)])
    rsi, ag, al = [None] * n, 0.0, 0.0
    for i in range(1, n):
        d = cl[i] - cl[i - 1]
        g, l_ = max(d, 0), max(-d, 0)
        if i <= 14:
            ag, al = ag + g / 14, al + l_ / 14
        else:
            ag, al = (ag * 13 + g) / 14, (al * 13 + l_) / 14
        if i >= 14:
            rsi[i] = 100 - 100 / (1 + ag / al) if al > 0 else 100
    for t in (60, 70):
        put(f"rsi_cross{t}", "rsi", [i > 15 and rsi[i] >= t > rsi[i - 1] for i in range(n)])
    e12, e26 = ema(cl, 12), ema(cl, 26)
    macd = [e12[i] - e26[i] if i >= 26 else 0.0 for i in range(n)]
    sig = ema(macd, 9, 26)
    put("macd_hist_up", "macd", [i > 36 and macd[i] - sig[i] > 0 >= macd[i - 1] - sig[i - 1] for i in range(n)])
    s20 = sma(cl, 20)
    bb = [False] * n
    for i in range(21, n):
        m = s20[i]
        sd = (sum((x - m) ** 2 for x in cl[i - 19:i + 1]) / 20) ** 0.5
        m0 = s20[i - 1]
        sd0 = (sum((x - m0) ** 2 for x in cl[i - 20:i]) / 20) ** 0.5
        bb[i] = cl[i] > m + 2 * sd and sd > sd0 and cl[i - 1] <= m0 + 2 * sd0
    put("bollinger_break", "bollinger", bb)
    atr, fu, fl, tr_, st_ = [None] * n, [0.0] * n, [0.0] * n, -1, [False] * n
    a = 0.0
    for i in range(1, n):
        trg = max(hi[i] - lo[i], abs(hi[i] - cl[i - 1]), abs(lo[i] - cl[i - 1]))
        a = a + trg / 10 if i <= 10 else (a * 9 + trg) / 10
        if i < 10:
            continue
        mid = (hi[i] + lo[i]) / 2
        bu, bl = mid + 3 * a, mid - 3 * a
        fu[i] = bu if (bu < fu[i - 1] or cl[i - 1] > fu[i - 1] or fu[i - 1] == 0) else fu[i - 1]
        fl[i] = bl if (bl > fl[i - 1] or cl[i - 1] < fl[i - 1] or fl[i - 1] == 0) else fl[i - 1]
        new = tr_
        if tr_ == -1 and cl[i] > fu[i]:
            new = 1
        elif tr_ == 1 and cl[i] < fl[i]:
            new = -1
        st_[i] = new == 1 and tr_ == -1
        tr_ = new
    put("supertrend_flip", "supertrend", st_)
    for k in (16, 48):
        put(f"donchian{k}", "donchian", [i > k and cl[i] > max(hi[i - k:i]) for i in range(n)])
    hac, hao, strong = [], [], [False] * n
    for i in range(n):
        ac = (op[i] + hi[i] + lo[i] + cl[i]) / 4
        ao = (op[i] + cl[0] * 0 + cl[i]) / 2 if i == 0 else (hao[-1] + hac[-1]) / 2
        hac.append(ac); hao.append(ao)
        strong[i] = ac > ao and lo[i] >= ao * (1 - 1e-9)
    put("heikin3", "heikin_ashi", [i > 3 and strong[i] and strong[i - 1] and strong[i - 2] and not strong[i - 3] for i in range(n)])
    for pct in (0.01, 0.02):
        s = renko(cl, pct)
        for k in (2, 3):
            put(f"renko{int(pct * 100)}pct_{k}up", "renko", [i > 0 and s[i] >= k > s[i - 1] for i in range(n)])
    lb = linebreak(cl)
    put("linebreak_reversal_up", "line_break", [i > 0 and lb[i] == 1 and lb[i - 1] <= -1 for i in range(n)])
    put("linebreak_3up", "line_break", [i > 0 and lb[i] >= 3 > lb[i - 1] for i in range(n)])
    for r in (0.02, 0.04):
        y = kagi(cl, r)
        put(f"kagi{int(r * 100)}pct_yang", "kagi", [i > 0 and y[i] and not y[i - 1] for i in range(n)])
    has_tb = all(x["tb"] is not None and x["v"] > 0 for x in c[-50:])
    has_n = all(x["n"] for x in c[-50:])
    has_oi = all(x["oi"] for x in c[-50:])
    tbr = [None] * n
    if has_tb:
        for i in range(3, n):
            v = sum(x["v"] for x in c[i - 3:i + 1])
            tbr[i] = sum(x["tb"] for x in c[i - 3:i + 1]) / v if v > 0 else None
    for t in (0.6, 0.7):
        put(f"flow_takerbuy{int(t * 100)}", "order_flow", [has_tb and i > 4 and tbr[i] is not None and tbr[i - 1] is not None and tbr[i] >= t > tbr[i - 1] for i in range(n)])
    nn = [x["n"] or 0 for x in c]
    sn = sma(nn, BPD)
    put("flow_trades_spike4x", "order_flow", [has_n and i > BPD + 1 and sn[i - 1] and nn[i] >= 4 * sn[i - 1] and nn[i - 1] < 4 * sn[i - 1] for i in range(n)])
    oi_ch = lambda i: (c[i]["oi"] / c[i - 4]["oi"]) if (c[i]["oi"] and c[i - 4]["oi"] and c[i - 4]["oi"] > 0) else 0.0
    put("flow_oi_jump3pct", "order_flow", [has_oi and i > 5 and oi_ch(i) >= 1.03 > oi_ch(i - 1) for i in range(n)])
    return T


def rollmin(lo, p):
    out = [None] * len(lo)
    for i in range(p - 1, len(lo)):
        out[i] = min(lo[i - p + 1:i + 1])
    return out


def trade(c, i, L, M, rm):
    n = len(c)
    entry = c[i]["c"] * 1.001
    sl = rm[L][i] * 0.999
    d = (entry - sl) / entry
    if d > MAXRISK:
        return None
    if d < 0.005:
        sl, d = entry * 0.995, 0.005
    stop, out, k, peak = sl, None, i, entry
    for k in range(i + 1, min(i + 1 + HOLD, n)):
        x = c[k]
        if x["l"] <= stop:
            out = min(stop, x["o"])
            break
        peak = max(peak, x["h"])
        stop = max(stop, rm[M][k] * 0.999)
    if out is None:
        out = c[k]["c"]
    ret = (out * 0.999 / entry - 1 - 0.002 - FUND * (k - i) / 32) * 100
    return (ret, ret / (d * 100), c[k]["t"], d, (peak / entry - 1) * 100)


def build(sym, c):
    try:
        return _build(sym, c)
    except Exception as e:  # one odd coin must not stop the whole run
        print("skipped", sym, type(e).__name__, e)
        return []


def _build(sym, c):
    n, ev = len(c), []
    if n < 400:
        return ev
    T = triggers(c)
    names = list(T)
    lo = [x["l"] for x in c]
    rm = {p: rollmin(lo, p) for p in (4, 8, 16)}
    pq = [0.0]
    for x in c:
        pq.append(pq[-1] + x["q"])
    for i in range(100, n - 2):
        x = c[i]
        if x["c"] <= x["o"]:
            continue
        avg = (pq[i] - pq[i - BPD]) / BPD
        if avg <= 0 or x["q"] / avg < 3 or avg < 5000:
            continue
        tg = [k for k in names if T[k][i]]
        if not tg:
            continue
        late = (x["c"] / min(lo[i - BPD:i + 1]) - 1) * 100
        if late > 50:
            continue
        ev.append({"sym": sym, "i": i, "t": x["t"], "volx": x["q"] / avg, "late": late, "trig": tg, "res": {cb: trade(c, i, cb[0], cb[1], rm) for cb in COMBOS}})
    return ev


def pick(events, s):
    tn, vol, late, cb = s
    out, last = [], {}
    for e in events:
        if tn not in e["trig"] or e["volx"] < vol or e["late"] > late or e["res"][cb] is None or e["i"] - last.get(e["sym"], -10 ** 9) <= BPD:
            continue
        last[e["sym"]] = e["i"]
        out.append(e)
    return out


def stat(pk, cb):
    r = [e["res"][cb][1] for e in pk]
    if not r:
        return None
    w, l = [x for x in r if x > 0], [-x for x in r if x <= 0]
    ls = m = 0
    for x in r:
        ls = ls + 1 if x <= 0 else 0
        m = max(m, ls)
    return {"n": len(r), "win": 100 * len(w) / len(r), "R": st.mean(r), "ret": st.mean(e["res"][cb][0] for e in pk), "PF": sum(w) / sum(l) if l else 99.0,
            "RR": st.mean(w) / st.mean(l) if w and l else 0.0, "streak": m, "score": st.mean(r) - 0.5 * st.pstdev(r) / len(r) ** 0.5}


def fs(s):
    return "n=0" if not s else f"n={s['n']:3} win={s['win']:3.0f}% avgR={s['R']:+5.2f} avg%={s['ret']:+6.2f} PF={s['PF']:4.2f} RR={s['RR']:3.1f} streak={s['streak']}"


def ist(ms):
    return time.strftime("%d-%b %H:%M", time.gmtime((ms + 19800000) / 1000))


def run(his, uni, folds, notes):
    L = ["MULTI test (15-minute candles). Times below are IST. his coins: " + ", ".join(f"{k}:{len(v)}" for k, v in his.items()),
         f"A: {sum(1 for s in uni if folds[s] == 'A')} coins (search), B: {sum(1 for s in uni if folds[s] == 'B')} coins (unseen test). C, D untouched."] + notes
    evH = {s: build(s, c) for s, c in his.items()}
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
    allH = [e for v in evH.values() for e in v]
    names = sorted({t for e in evG["A"] + evG["B"] + allH for t in e["trig"]})
    sets = [(tn, v, la, cb) for tn in names for v in VOLS for la in LATES for cb in COMBOS]
    L += ["", f"{len(sets)} settings tried (trigger x volume gate x late gate x stop/trail). Because so many are tried on A, the best ones on A are partly luck: only B tells the truth.",
          "R = profit in units of the initial stop distance (+2R = won twice what was risked). RR = average win R / average loss R."]
    resA = {s: stat(pick(evG["A"], s), s[3]) for s in sets}
    good = [s for s in sets if resA[s] and resA[s]["n"] >= NMIN_A]
    ranked = sorted(good, key=lambda s: -resA[s]["score"])
    chosen, per = [], {}
    for s in ranked:
        if per.get(s[0], 0) < 2:
            chosen.append(s)
            per[s[0]] = per.get(s[0], 0) + 1
        if len(chosen) == 10:
            break
    L += ["", f"STEP 1: {len(good)} settings had >=20 signals on A. Best 10 on A (max 2 per trigger), then the SAME settings on B and on your coins:",
          "label = trigger | volume gate x | late gate % | stop-candles L / trail-candles M"]
    rows = []
    for s in chosen:
        sB, sH = stat(pick(evG["B"], s), s[3]), stat(pick(allH, s), s[3])
        rows.append((min(resA[s]["score"], sB["score"] if sB else -9), s, sB, sH))
        L += [f"  {s[0]} | vol>={s[1]}x | late<={s[2]}% | L{s[3][0]}/M{s[3][1]}", f"      A: {fs(resA[s])}", f"      B: {fs(sB)}", f"      YOUR COINS: {fs(sH)}"]
    L += ["", "STEP 2: which CHART TYPE / INDICATOR family is best? (all its settings; median of avgR; only settings with >=15 signals in that group)"]
    fam = {}
    for s in sets:
        a, b = resA[s], stat(pick(evG["B"], s), s[3])
        f = FAMILY[s[0]]
        if a and a["n"] >= NMIN_FAM:
            fam.setdefault(f, {"A": [], "B": [], "nB": 0})["A"].append(a["R"])
        if b and b["n"] >= NMIN_FAM:
            fam.setdefault(f, {"A": [], "B": [], "nB": 0})["B"].append(b["R"])
    L.append("family          | settings with enough signals A / B | median avgR on A | median avgR on B | best on B")
    for f, d in sorted(fam.items(), key=lambda kv: -(st.median(kv[1]["B"]) if kv[1]["B"] else -9)):
        L.append(f"{f:15} | {len(d['A']):>8} / {len(d['B']):<8} | {st.median(d['A']) if d['A'] else 0:+14.2f} | {st.median(d['B']) if d['B'] else 0:+14.2f} | {max(d['B']) if d['B'] else 0:+6.2f}")
    if not rows:
        return "\n".join(L + ["Nothing had enough signals."])
    rows.sort(key=lambda r: -r[0])
    best = rows[0][1]
    cb = best[3]
    L += ["", f"STEP 3: the most consistent setting (best of the worse of A and B): {best[0]} vol>={best[1]}x late<={best[2]}% L{cb[0]}/M{cb[1]}"]
    mv = {s: SW.moves(c, 50, 672) for s, c in his.items()}
    pk = {s: pick(evH[s], best) for s in his}
    tot = got = 0
    for s, ms in mv.items():
        for m in ms:
            tot += 1
            got += any(m["start"] - 8 <= e["i"] <= m["peak"] for e in pk[s])
    L.append(f"  your coins: big moves (+50% within 7 days) found {tot}, with a signal before/during the move: {got}")
    cands = []
    for grp, evs, cs in (("yours", [e for s in his for e in pk[s]], his), ("B", pick(evG["B"], best), uni), ("A", pick(evG["A"], best), uni)):
        for e in evs:
            c = cs[e["sym"]]
            r = e["res"][cb]
            fut = (max(x["h"] for x in c[e["i"] + 1:e["i"] + 2 * BPD + 1]) / c[e["i"]]["c"] - 1) * 100
            cands.append((e["t"], grp, e["sym"], c[e["i"]]["c"], r, fut))
    cands.sort(reverse=True)
    pumped = [x for x in cands if x[5] >= 30]
    L += ["", f"STEP 4: ALL signals of this setting: {len(cands)}; followed by +30% within 48h: {len(pumped)}; by +15%: {sum(1 for x in cands if x[5] >= 15)}; by less than +5%: {sum(1 for x in cands if x[5] < 5)}.",
          "The 20 most recent signals that were followed by a real pump (check each on your chart at that IST time). group yours = your coins, A/B = other coins. SL = first stop price; 'top' = highest price within 48h after the signal.",
          "coin      group  signal time IST   entry price      SL price (dist)      top within 48h  trade result (exit time IST)"]
    for t, grp, sym, px, r, fut in pumped[:20]:
        L.append(f"{sym[:-4] if sym.endswith('USDT') else sym:9} {grp:6} {ist(t)}    {px:<14.6g} {px * (1 - r[3]):<12.6g}(-{r[3] * 100:.1f}%)  +{fut:5.0f}%          {r[0]:+6.1f}% = {r[1]:+.1f}R ({ist(r[2])})")
    L += ["", "and the 12 most recent signals that did NOT pump (false), so you see what else the alert would have sent:"]
    for t, grp, sym, px, r, fut in [x for x in cands if x[5] < 15][:12]:
        L.append(f"{sym[:-4] if sym.endswith('USDT') else sym:9} {grp:6} {ist(t)}    {px:<14.6g} top only +{fut:.0f}%   trade {r[0]:+.1f}% = {r[1]:+.1f}R")
    both = pick(evG["B"], best)
    by = {}
    for e in both:
        by.setdefault(e["t"], []).append(e)
    free, tr = 0, []
    for t in sorted(by):
        if t < free:
            continue
        e = max(by[t], key=lambda x: x["volx"])
        r = e["res"][cb]
        tr.append((r[0], r[3], t))
        free = r[2]
    L += ["", f"STEP 5: Rs400 on group B, this setting ({len(tr)} trades in 60 days, one at a time). position = min(lev x capital, risk x capital / stop distance); the stop distance is per trade (small), so leverage matters here."] + W.cap_table(tr)
    return "\n".join(L)


def run_useful(his, uni, folds, notes):
    """NEW METRIC (user): an alert is USEFUL if the price rises >= +10% within the next 24h (also shown: +20%, +30%). Long alerts only. Settings searched on A, checked on B; C, D untouched."""
    import random
    evH = {s: build(s, c) for s, c in his.items()}
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
    allc = {**his, **uni}
    days = max(len(c) for c in uni.values()) / BPD
    names = sorted({t for e in evG["A"] + evG["B"] for t in e["trig"]})
    cb = COMBOS[0]

    def fut(e):
        seg = allc[e["sym"]][e["i"] + 1:e["i"] + BPD + 1]
        return None if len(seg) < BPD else (max(x["h"] for x in seg) / allc[e["sym"]][e["i"]]["c"] - 1) * 100

    def ust(pk):
        v = [f for f in (fut(e) for e in pk) if f is not None]
        return None if not v else {"n": len(v), "u10": 100 * sum(f >= 10 for f in v) / len(v), "u20": 100 * sum(f >= 20 for f in v) / len(v), "u30": 100 * sum(f >= 30 for f in v) / len(v)}
    f2 = lambda s: "   -" if not s else f"{s['n']:4} {s['u10']:3.0f}% {s['u20']:3.0f}% {s['u30']:3.0f}%"
    sets = [(tn, v, la, cb) for tn in names for v in VOLS for la in LATES]
    L = ["USEFUL-ALERT test (15-min charts). Useful = price rises >=10% within 24h after the alert (long only). A = search, B = unseen check, C/D untouched.", f"{days:.0f} days, {sum(1 for s in uni if folds[s] == 'A')} + {sum(1 for s in uni if folds[s] == 'B')} coins in A + B. Alerts/day is for ALL ~500 coins (A+B scaled x2)."] + notes
    rA = {s: ust(pick(evG["A"], s)) for s in sets}
    good = [s for s in sets if rA[s] and rA[s]["n"] >= 20]
    rows = []
    for s in good:
        b = ust(pick(evG["B"], s))
        if b and b["n"] >= 20:
            rows.append((min(rA[s]["u10"], b["u10"]), s, rA[s], b))
    rows.sort(key=lambda r: -r[0])
    L += ["", "TOP 12 settings by the WORSE of A and B (so both groups must agree). columns: alerts, % useful(+10%/24h), % +20%, % +30%. est/day = alerts per day over all coins.",
          "trigger | volume gate x | late gate %                    |  A: n  +10%  +20%  +30% |  B: n  +10%  +20%  +30% | est alerts/day"]
    for _, s, a, b in rows[:12]:
        L.append(f"{s[0][:24]:24} vol>={s[1]:<3} late<={s[2]:<3} | {f2(a)} | {f2(b)} | {(a['n'] + b['n']) / days * 2:5.1f}")
    allA = ust([e for e in evG["A"] if e["volx"] >= 3])
    allB = ust([e for e in evG["B"] if e["volx"] >= 3])
    L.append(f"for comparison, ANY green 15-min candle with volume >=3x and a trigger: A {f2(allA)} | B {f2(allB)}")
    if not rows:
        return "\n".join(L + ["Nothing had >=20 alerts in both A and B."])
    best = rows[0][1]
    cut = max(c[-1]["t"] for c in allc.values()) - 14 * 86400000
    pool = [e for e in pick(evG["A"], best) + pick(evG["B"], best) if e["t"] >= cut and fut(e) is not None]
    random.Random(2911).shuffle(pool)
    L += ["", f"CHOSEN: {best[0]} vol>={best[1]}x late<={best[2]}%. It gave {len(pool)} alerts in the last 14 days in A+B (with 24h of future known).",
          "BLIND LIST (5 random alerts, times = IST when the 15-min candle closed). Answers below are for Claude only, do not show before the user reports:"]
    pool = pool[:5]
    for e in sorted(pool, key=lambda z: z["t"]):
        c = allc[e["sym"]][e["i"]]
        L.append(f"  {e['sym'][:-4] if e['sym'].endswith('USDT') else e['sym']:9} {ist(e['t'] + 300000 * K)} IST  price {c['c']:.6g}")
    L.append("ANSWERS (best price within 24h after the alert):")
    for e in sorted(pool, key=lambda z: z["t"]):
        L.append(f"  {e['sym']:9} +{fut(e):.0f}% in 24h")
    cut30 = max(c[-1]["t"] for c in allc.values()) - 30 * 86400000
    succ = [e for e in pick(evG["A"], best) + pick(evG["B"], best) if e["t"] >= cut30 and (fut(e) or 0) >= 30 and e not in pool]
    random.Random(2911).shuffle(succ)
    L += ["", f"SUCCESSFUL PUMPS (labelled): {len(succ)} alerts in the last 30 days were followed by +30% within 24h; 5 random ones. 'already' = how much price had risen from the low of the previous 24h when the alert came; 'left' = best price within 24h after the alert; 'caught' = left / (already + left).",
          "coin      alert IST            alert price    already   left(24h)   caught"]
    for e in sorted(succ[:5], key=lambda z: z["t"]):
        c = allc[e["sym"]]
        lo = min(x["l"] for x in c[max(0, e["i"] - BPD):e["i"] + 1])
        al = (c[e["i"]]["c"] / lo - 1) * 100
        lf = fut(e)
        L.append(f"{e['sym'][:-4] if e['sym'].endswith('USDT') else e['sym']:9} {ist(e['t'] + 300000 * K)} IST  {c[e['i']]['c']:<12.6g} +{al:5.0f}%   +{lf:5.0f}%   {100 * lf / (al + lf):4.0f}%")
    return "\n".join(L)


def run_fail(his, uni, folds, notes):
    """Why do alerts fail, and can a 5-minute monitor warn us early? Uses the best 'useful' setting. Settings/tags read on A, confirmed on B."""
    if not uni:
        return "No universe coins loaded in A/B."
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
    allc = {**his, **uni}
    days = max(len(c) for c in uni.values()) / BPD
    names = sorted({t for e in evG["A"] + evG["B"] for t in e["trig"]})
    cb = COMBOS[0]

    def fut(e):
        seg = allc[e["sym"]][e["i"] + 1:e["i"] + BPD + 1]
        return None if len(seg) < BPD else (max(x["h"] for x in seg) / allc[e["sym"]][e["i"]]["c"] - 1) * 100

    def rate(pk):
        v = [fut(e) for e in pk if fut(e) is not None]
        return (len(v), 100 * sum(f >= 10 for f in v) / len(v)) if v else (0, 0)
    best, bw = None, -1
    for tn in names:
        for v in VOLS:
            for la in LATES:
                s = (tn, v, la, cb)
                a, b = rate(pick(evG["A"], s)), rate(pick(evG["B"], s))
                if a[0] >= 20 and b[0] >= 20 and min(a[1], b[1]) > bw:
                    best, bw = s, min(a[1], b[1])
    L = ["FAILURE test (5-min). Alerts = best setting of the 'useful' report. Useful = +10% within 24h.", f"{days:.0f} days. " + "; ".join(notes[-1:])]
    if not best:
        return "\n".join(L + ["No setting with >=20 alerts in A and B."])
    ev = {f: [e for e in pick(evG[f], best) if fut(e) is not None] for f in "AB"}
    L.append(f"setting: {best[0]} vol>={best[1]} late<={best[2]}.  alerts A {len(ev['A'])}, B {len(ev['B'])}; useful A {rate(ev['A'])[1]:.0f}%, B {rate(ev['B'])[1]:.0f}%")

    def feat(e):
        c = allc[e["sym"]]
        i, x = e["i"], c[e["i"]]
        rng = (x["h"] - x["l"]) or 1e-12
        h24 = max(y["h"] for y in c[i - BPD:i])
        hr = (e["t"] // 3600000 * 3600000 + 19800000) // 3600000 % 24
        return {"late>20%": e["late"] > 20, "late<5%": e["late"] < 5, "big body>5%": x["c"] / x["o"] - 1 > .05,
                "upper wick>35%": (x["h"] - x["c"]) / rng > .35, "below 24h high by >5%": x["c"] < h24 * .95,
                "1h move already>10%": x["c"] / c[i - 12 // K]["c"] - 1 > .10,
                "vol>=30x": e["volx"] >= 30, "night 00-06 IST": hr < 6}

    L += ["", "REASON TAGS: % of alerts that FAILED (<+10% in 24h) when the tag is present, vs without. Base fail rate shown. 'lift' = with-tag fail rate minus base.",
          "tag                      |  A: n   fail%  lift | B: n   fail%  lift"]
    tags = list(feat(ev["A"][0]))
    for t in tags:
        row = []
        for f in "AB":
            w = [fut(e) < 10 for e in ev[f] if feat(e)[t]]
            base = 100 * sum(fut(e) < 10 for e in ev[f]) / len(ev[f])
            row.append(f"{len(w):4} {100 * sum(w) / len(w):5.0f}% {100 * sum(w) / len(w) - base:+4.0f}" if w else "   -")
        L.append(f"{t:24} | {row[0]:19} | {row[1]}")
    L.append("base fail rate: A %.0f%%, B %.0f%%" % tuple(100 - rate(ev[f])[1] for f in "AB"))

    N1 = 6 * (1 if K == 1 else 1)
    def early(e):
        c = allc[e["sym"]]; i = e["i"]; en = c[i]["c"]
        return any(y["c"] < en * 0.985 for y in c[i + 1:i + 1 + N1])
    L += ["", f"EARLY WARNING: a 5-min candle closes >1.5% below the alert price within the first {N1} candles ({N1 * 5 * K} min).",
          "group | with warning: n  useful%  | without: n  useful%"]
    for f in "AB":
        w = [e for e in ev[f] if early(e)]; o = [e for e in ev[f] if not early(e)]
        L.append(f"{f}     | {len(w):5} {rate(w)[1]:5.0f}%   | {len(o):5} {rate(o)[1]:5.0f}%")

    def sim(e, rule):
        c = allc[e["sym"]]; i = e["i"]; en = c[i]["c"]
        lo0 = c[i]["l"]; peak = en; hold = 0
        sl = {"A": en * .96, "B": max(en * .96, min(lo0, en * .985)), "C": en * .97, "D": en * .97, "E": en * .97}[rule]
        tr = {"A": .04, "B": .04, "C": .04, "D": .04, "E": .05}[rule]
        for j in range(i + 1, min(i + 1 + BPD, len(c))):
            y = c[j]; k = j - i
            if y["l"] <= sl:
                return min(sl, y["o"]) / en - 1, k
            peak = max(peak, y["h"])
            sl = max(sl, peak * (1 - tr)) if peak > en * 1.03 or rule in "AB" else sl
            if rule == "E" and peak >= en * 1.03:
                sl = max(sl, en)
            if rule in "CD" and k == 12 and peak < en * 1.03:
                return y["c"] / en - 1, k
            if rule == "D" and k <= N1 and y["c"] < en * .985:
                return y["c"] / en - 1, k
        return c[min(i + BPD, len(c) - 1)]["c"] / en - 1, BPD

    names_r = {"A": "SL 4% + trail 4% (your style)", "B": "SL at alert-candle low (1.5-4%) + trail 4%", "C": "SL 3% + exit if no +3% in 1h + trail 4% after +3%",
               "D": "C + exit at once on early warning", "E": "SL 3%, breakeven at +3%, trail 5%"}
    L += ["", "EXIT RULES (long, entry = alert candle close, up to 24h, cost 0.4% round trip). avg% = per trade before leverage. Rs/trade = Rs400 margin x5 leverage (Rs2000 position), no compounding.",
          "rule                                            grp |  n  win%  avg%  avgWin avgLoss  Rs/trade | lost+out<=1h%"]
    for r in "ABCDE":
        for f in "AB":
            res = [sim(e, r) for e in ev[f]]
            p = [x[0] * 100 - 0.4 for x in res]
            w = [x for x in p if x > 0]; l = [x for x in p if x <= 0]
            L.append(f"{names_r[r][:47]:47} {f}  | {len(p):4} {100 * len(w) / len(p):4.0f} {sum(p) / len(p):+5.2f} {(sum(w) / len(w) if w else 0):+6.1f} {(sum(l) / len(l) if l else 0):+6.1f} {sum(p) / len(p) * 20:+7.1f}  | {100 * sum(1 for x in res if x[1] <= 12 and x[0] < 0) / len(p):4.0f}")
    return "\n".join(L)


def run_renko(his, uni, folds, notes):
    """User's simple plan: enter at the alert candle close, NO stop-loss, NO take-profit. Exit when 2 Renko bricks form against the trade (5-min closes), optionally also on a 'reversal alert' (high funding / open interest falling / sellers dominating). Fixed Rs1000 margin per alert, leverage 1/3/5/10x."""
    if not uni:
        return "No universe coins loaded in A/B."
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
    allc = {**his, **uni}
    days = max(len(c) for c in uni.values()) / BPD
    names = sorted({t for e in evG["A"] + evG["B"] for t in e["trig"]})
    cb = COMBOS[0]

    def fut(e):
        seg = allc[e["sym"]][e["i"] + 1:e["i"] + BPD + 1]
        return None if len(seg) < BPD else (max(x["h"] for x in seg) / allc[e["sym"]][e["i"]]["c"] - 1) * 100

    def rate(pk):
        v = [fut(e) for e in pk if fut(e) is not None]
        return (len(v), 100 * sum(f >= 10 for f in v) / len(v)) if v else (0, 0)
    best, bw = None, -1
    for tn in names:
        for v in VOLS:
            for la in LATES:
                s = (tn, v, la, cb)
                a, b = rate(pick(evG["A"], s)), rate(pick(evG["B"], s))
                if a[0] >= 20 and b[0] >= 20 and min(a[1], b[1]) > bw:
                    best, bw = s, min(a[1], b[1])
    L = ["RENKO-EXIT test (5-min). No stop-loss, no take-profit. Entry = close of the alert candle. Exit = 2 Renko bricks against us (closes of 5-min candles), max hold 3 days.", "; ".join(notes[-1:])]
    if not best:
        return "\n".join(L + ["No alert setting with >=20 alerts in A and B."])
    ev = {f: pick(evG[f], best) for f in "AB"}
    L.append(f"alerts = {best[0]} vol>={best[1]} late<={best[2]}: A {len(ev['A'])}, B {len(ev['B'])} alerts in {days:.0f} days (~{(len(ev['A']) + len(ev['B'])) / days * 2:.1f}/day over all coins)")
    rk = {}

    def rstreak(sym, pct):
        if (sym, pct) not in rk:
            rk[(sym, pct)] = renko([x["c"] for x in allc[sym]], pct)
        return rk[(sym, pct)]
    FR, OIDROP, SELL = 0.0005, 0.05, 0.35
    nfr = [0, 0]

    def trade_(e, pct, use):
        c = allc[e["sym"]]; i = e["i"]; en = c[i]["c"]; st_ = rstreak(e["sym"], pct)
        oipk = c[i].get("oi") or 0; low = en; sellrun = 0; why = "renko"
        end = min(i + 3 * BPD, len(c) - 1)
        for j in range(i + 1, end + 1):
            y = c[j]; low = min(low, y["l"]); ex = None
            if st_[j] <= -2:
                ex, why = y["c"], "renko"
            elif "F" in use and y.get("fr") is not None and y["fr"] >= FR:
                ex, why = y["c"], "funding"
            elif "O" in use and y.get("oi"):
                oipk = max(oipk, y["oi"])
                if oipk and y["oi"] <= oipk * (1 - OIDROP):
                    ex, why = y["c"], "OI"
            if ex is None and "S" in use:
                sellrun = sellrun + 1 if (y["c"] < y["o"] and y.get("tb") is not None and y["v"] and y["tb"] / y["v"] < SELL) else 0
                if sellrun >= 3:
                    ex, why = y["c"], "sellers"
            if ex is not None:
                return ex / en - 1, low / en - 1, j - i, why, j
        y = c[end]
        return y["c"] / en - 1, low / en - 1, end - i, "time", end

    def money(r, lo, lev, hold):
        if lo <= -(1 / lev) * 0.95:
            return -100.0, 1
        f = FUND * lev * 100 * hold * K * 5 / 480
        return r * lev * 100 - 0.4 * lev - f, 0
    variants = [("Renko 2% brick only", .02, ""), ("Renko 1% brick only", .01, ""), ("2% + high-funding alert", .02, "F"), ("2% + OI-falling alert", .02, "O"), ("2% + sellers-dominate alert", .02, "S"), ("2% + all 3 alerts", .02, "FOS")]
    L += ["", "Result per alert, margin Rs1000 each (all alerts traded, no concurrency limit). pnl% = % of margin. LIQ = hit liquidation (-100%) because there is no stop.",
          "plan                         grp lev |   n  win%  avg pnl%  avgWin%  avgLoss%  LIQ  | Rs total  avg hold | worst%"]
    store = {}
    for nm, pct, use in variants:
        for f in "AB":
            tr = [trade_(e, pct, use) for e in ev[f]]
            store[(nm, f)] = tr
            for lev in (1, 3, 5, 10):
                if lev not in (3, 5) and nm not in ("Renko 2% brick only",):
                    continue
                m = [money(t[0], t[1], lev, t[2]) for t in tr]
                p = [x[0] for x in m]; w = [x for x in p if x > 0]; l = [x for x in p if x <= 0]
                L.append(f"{nm:28} {f}   {lev:2}x | {len(p):4} {100 * len(w) / len(p):4.0f} {sum(p) / len(p):+8.1f} {(sum(w) / len(w) if w else 0):+8.1f} {(sum(l) / len(l) if l else 0):+8.1f} {sum(x[1] for x in m):4} | {sum(p) * 10:+8.0f} {sum(t[2] for t in tr) / len(tr) * 5 * K / 60:5.1f}h | {min(p):+6.0f}")
    L += ["", "WHY EXITS HAPPENED (2% + all 3 alerts, counts):"]
    for f in "AB":
        cnt = {}
        for t in store[("2% + all 3 alerts", f)]:
            cnt[t[3]] = cnt.get(t[3], 0) + 1
        L.append(f"  {f}: {cnt}")
    fr_cov = sum(1 for f in "AB" for e in ev[f] if allc[e["sym"]][e["i"]].get("fr") is not None)
    L.append(f"funding data known at alert time for {fr_cov} of {len(ev['A']) + len(ev['B'])} alerts (Binance publishes the month's funding only after the month ends, so late-Nov trades have no funding alert).")
    # one trade at a time, Rs1000 start, compounding, 5x
    L += ["", "ONE TRADE AT A TIME (capital Rs1000, whole capital as margin, compounding; alerts during an open trade skipped; plan = Renko 2% only). Both groups pooled by time."]
    for lev in (1, 3, 5):
        al = sorted([(e["t"], t) for f in "AB" for e, t in zip(ev[f], store[("Renko 2% brick only", f)])], key=lambda z: z[0])
        cap, busy, n, w, liq, peak, dd = 1000.0, -1, 0, 0, 0, 1000.0, 0.0
        for t0, t in al:
            if t0 <= busy:
                continue
            pnl, lq = money(t[0], t[1], lev, t[2])
            cap *= max(0.0, 1 + pnl / 100)
            busy = t0 + t[2] * 300000 * K
            n += 1; w += pnl > 0; liq += lq
            peak = max(peak, cap); dd = max(dd, 1 - cap / peak)
        L.append(f"  {lev}x: {n} trades, win {100 * w / max(n, 1):.0f}%, liquidations {liq}, Rs1000 -> Rs{cap:,.0f}, worst drawdown {dd * 100:.0f}%")
    return "\n".join(L)


def run_filter(his, uni, folds, notes):
    """User question: WHY are most alerts fake, can they be filtered, and what would Rs1000 margin at 1x/5x/10x (no SL, no TP) have done? Features use ONLY data known at the alert time.
    Rules are learned on group A, checked unchanged on group B. C/D untouched. Also reports: biggest up-move, biggest opposite move, big-move recall, alerts/day."""
    from collections import deque
    if not uni:
        return "No universe coins loaded in A/B."
    allc = {**his, **uni}
    days = max(len(c) for c in uni.values()) / BPD
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
    TRG = ("renko2pct_2up", "renko1pct_2up", "kagi4pct_yang")

    def base(evs):
        out, last = [], {}
        for e in sorted(evs, key=lambda z: z["t"]):
            if not any(t in e["trig"] for t in TRG) or e["volx"] < 3 or e["late"] > 50 or e["i"] - last.get(e["sym"], -10 ** 9) <= BPD:
                continue
            c = allc[e["sym"]]
            if e["i"] + BPD >= len(c) or e["i"] < 7 * BPD:
                continue
            last[e["sym"]] = e["i"]
            en, seg = c[e["i"]]["c"], c[e["i"] + 1:e["i"] + BPD + 1]
            e["up"], e["dn"], e["cl"] = (max(x["h"] for x in seg) / en - 1) * 100, (min(x["l"] for x in seg) / en - 1) * 100, (c[e["i"] + BPD]["c"] / en - 1) * 100
            out.append(e)
        return out
    P = {f: base(evG[f]) for f in "AB"}
    allp = sorted(P["A"] + P["B"], key=lambda z: z["t"])
    if len(P["A"]) < 40 or len(P["B"]) < 20:
        return f"Too few base alerts (A {len(P['A'])}, B {len(P['B'])})."
    # features known at alert time
    ts = [e["t"] for e in allp]
    for k, e in enumerate(allp):
        c = allc[e["sym"]]; i = e["i"]; x = c[i]
        rng = (x["h"] - x["l"]) or 1e-12
        h24 = max(y["h"] for y in c[i - BPD:i])
        prior = c[i - 7 * BPD:i - BPD]
        qd = sum(y["q"] for y in prior) / (len(prior) / BPD)
        q24 = sum(y["q"] for y in c[i - BPD:i + 1])
        hr1 = c[i - 12:i + 1]
        e["F"] = {"volx (volume spike)": e["volx"], "late% (already up from 24h low)": e["late"], "body% of alert candle": (x["c"] / x["o"] - 1) * 100,
                  "upper wick share": (x["h"] - x["c"]) / rng, "close vs 24h high %": (x["c"] / h24 - 1) * 100, "1h move %": (x["c"] / c[i - 12]["c"] - 1) * 100,
                  "6h move %": (x["c"] / c[i - 72]["c"] - 1) * 100, "avg daily volume (liquidity)": qd, "24h volume / 6-day avg": q24 / qd if qd else None,
                  "1h range% (volatility)": (max(y["h"] for y in hr1) / min(y["l"] for y in hr1) - 1) * 100,
                  "alerts same coin last 7d": sum(1 for z in allp[:k] if z["sym"] == e["sym"] and e["t"] - z["t"] <= 7 * 86400000),
                  "alerts all coins last 1h": sum(1 for z in allp[max(0, k - 60):k] if e["t"] - z["t"] <= 3600000)}
    u10 = lambda s: 100 * sum(e["up"] >= 10 for e in s) / len(s) if s else 0.0
    bA, bB = u10(P["A"]), u10(P["B"])
    L = ["FILTER test (5-min charts, no SL/TP). Base alerts = Renko/Kagi trigger + volume>=3x + late<=50% (1 per coin per day). Useful = +10% within 24h after alert.",
         "; ".join(notes[-1:]), f"{days:.0f} days. Base: A {len(P['A'])} alerts ({bA:.0f}% useful), B {len(P['B'])} alerts ({bB:.0f}% useful); ~{(len(P['A']) + len(P['B'])) / days * 2:.0f} alerts/day over all coins.",
         "", "WHY FAKE? Which alert features separate real from fake. Rule is picked on A (best of 4 cut-offs, >=25 alerts), then checked on B with the SAME cut-off. lift = useful% with rule minus base.",
         "feature                          rule from A   |  A: n  useful%  lift |  B: n  useful%  lift | holds in both?"]
    rules = {}
    for nm in allp[0]["F"]:
        vals = sorted(e["F"][nm] for e in P["A"] if e["F"][nm] is not None)
        if len(vals) < 40:
            continue
        best = None
        for q in (vals[len(vals) // 3], vals[2 * len(vals) // 3]):
            for d in ("<=", ">="):
                sel = [e for e in P["A"] if e["F"][nm] is not None and (e["F"][nm] <= q if d == "<=" else e["F"][nm] >= q)]
                if len(sel) >= 25 and (best is None or u10(sel) - bA > best[0]):
                    best = (u10(sel) - bA, d, q)
        if best:
            rules[nm] = best

    def ok(e, nm):
        v = e["F"][nm]
        return v is not None and (v <= rules[nm][2] if rules[nm][1] == "<=" else v >= rules[nm][2])
    cons = []
    for nm in sorted(rules, key=lambda n: -rules[n][0]):
        sa, sb = [e for e in P["A"] if ok(e, nm)], [e for e in P["B"] if ok(e, nm)]
        lb = u10(sb) - bB if sb else -99
        h = lb > 0 and len(sb) >= 15
        if h:
            cons.append(nm)
        L.append(f"{nm:32} {rules[nm][1]}{rules[nm][2]:<10.4g} | {len(sa):4} {u10(sa):6.0f}% {rules[nm][0]:+5.0f} | {len(sb):4} {u10(sb):6.0f}% {lb:+5.0f} | {'YES' if h else 'no'}")
    top = cons[:3]
    if not top:
        return "\n".join(L + ["", "NO feature holds in both A and B => no honest filter found from these features."])
    L += ["", "Chosen filters (features that hold in both, best A lift first; B only used to drop features whose direction flipped): " + " ; ".join(f"{n} {rules[n][1]}{rules[n][2]:.4g}" for n in top)]
    A = P["A"]
    mu, sd = {}, {}
    for nm in top:
        v = [e["F"][nm] for e in A if e["F"][nm] is not None]
        mu[nm] = st.mean(v); sd[nm] = st.pstdev(v) or 1.0

    def score(e):
        return sum((1 if rules[n][1] == ">=" else -1) * ((e["F"][n] if e["F"][n] is not None else mu[n]) - mu[n]) / sd[n] for n in top)

    def andf(s, m):
        return [e for e in s if all(ok(e, n) for n in top[:m])]

    def cap(s, k):
        byd = {}
        for e in s:
            byd.setdefault((e["t"] + 19800000) // 86400000, []).append(e)
        return [e for d in byd.values() for e in sorted(d, key=score, reverse=True)[:k]]
    V = [("no filter", lambda s: s), (f"filter {len(top[:1])} feature", lambda s: andf(s, 1))]
    if len(top) >= 2:
        V.append(("filter 2 features", lambda s: andf(s, 2)))
    if len(top) >= 3:
        V.append(("filter 3 features", lambda s: andf(s, 3)))
    V += [("best-1 per day (score)", lambda s: cap(s, 1)), ("best-2 per day (score)", lambda s: cap(s, 2)), (f"filter {len(top)} + best-1/day", lambda s: cap(andf(s, len(top)), 1))]
    # big-move episodes (+30% within 24h) per coin, for recall
    ep = {}
    for sym, c in uni.items():
        n = len(c); fm = [0.0] * n; dq = deque()
        for j in range(n - 1, -1, -1):
            while dq and dq[-1][1] <= c[j]["h"]:
                dq.pop()
            dq.append((j, c[j]["h"]))
            while dq[0][0] > j + BPD:
                dq.popleft()
            fm[j] = dq[0][1] if len(dq) else 0
        i, o = 100, []
        while i < n - BPD:
            if fm[i + 1 if i + 1 < n else i] / c[i]["c"] >= 1.30:
                seg = c[i + 1:i + BPD + 1]
                pk = i + 1 + max(range(len(seg)), key=lambda q: seg[q]["h"])
                o.append((i, pk, c[pk]["h"]))
                i = pk + 1
            else:
                i += 6
        ep[sym] = o

    def recall(sel, f):
        tot = hit = 0; left = []
        for sym, o in ep.items():
            if folds[sym] != f:
                continue
            c = allc[sym]
            for (s0, pk, hi) in o:
                tot += 1
                js = [e["i"] for e in sel if e["sym"] == sym and s0 - 12 <= e["i"] <= pk and hi / c[e["i"]]["c"] - 1 >= 0.15]
                if js:
                    hit += 1; left.append((hi / c[min(js)]["c"] - 1) * 100)
        return hit, tot, (st.mean(left) if left else 0)

    def money(r, lo, lev, hold):
        if lo <= -(1 / lev) * 0.95:
            return -100.0, 1
        return r * lev * 100 - 0.4 * lev - FUND * lev * 100 * hold * K * 5 / 480, 0
    rk = {}

    def renko_exit(e):
        c = allc[e["sym"]]; i = e["i"]; en = c[i]["c"]
        if e["sym"] not in rk:
            rk[e["sym"]] = renko([x["c"] for x in c], .02)
        s_ = rk[e["sym"]]; low = en; end = min(i + 3 * BPD, len(c) - 1)
        for j in range(i + 1, end + 1):
            low = min(low, c[j]["l"])
            if s_[j] <= -2:
                return c[j]["c"] / en - 1, low / en - 1, j - i
        return c[end]["c"] / en - 1, low / en - 1, end - i
    med = lambda v: sorted(v)[len(v) // 2]
    L += ["", "QUALITY per variant (group A = where rules were learned, B = unseen). up = best price within 24h after alert vs alert price; opp = worst price within 24h (the opposite move). est/day over ALL coins (x2); best-N/day is per group so ~2x that on the whole market.",
          "variant                     grp |   n  est/day | +10%  +20%  +30% | avg up  med up  MAX up | avg opp  MAX opp  opp>=10% | big moves caught (+30%/24h) avg left"]
    store = {}
    for nm, fn in V:
        for f in "AB":
            s = fn(P[f]); store[(nm, f)] = s
            if not s:
                L.append(f"{nm:27} {f}   |   0"); continue
            h, t, lf = recall(s, f)
            L.append(f"{nm:27} {f}   | {len(s):3} {len(s) / days * 2:6.1f}  | {u10(s):3.0f}% {100 * sum(e['up'] >= 20 for e in s) / len(s):4.0f}% {100 * sum(e['up'] >= 30 for e in s) / len(s):4.0f}% | {st.mean(e['up'] for e in s):+6.1f} {med([e['up'] for e in s]):+7.1f} {max(e['up'] for e in s):+7.0f} | {st.mean(e['dn'] for e in s):+6.1f} {min(e['dn'] for e in s):+8.0f} {100 * sum(e['dn'] <= -10 for e in s) / len(s):6.0f}%  | {h}/{t}  {lf:+.0f}%")
    L += ["", "MONEY, margin Rs1000 per alert, ALL alerts traded, NO stop-loss, NO take-profit. Rs total = sum over all alerts. LIQ = liquidated (move against >= ~95%/lev) = -100% of margin. Cost 0.4% of position + funding included.",
          "EXIT-A: hold 24h then close.   EXIT-B: your plan, exit when 2 Renko(2%) bricks go against (5-min closes), max 3 days.",
          "variant                     grp |  n | EXIT-A  1x: Rs  win% | 5x: Rs  LIQ | 10x: Rs  LIQ || EXIT-B  1x: Rs | 5x: Rs  LIQ | 10x: Rs  LIQ"]
    for nm, _ in V:
        for f in "AB":
            s = store.get((nm, f))
            if not s:
                continue
            ra = [(e["cl"] / 100, e["dn"] / 100, BPD) for e in s]; rb = [renko_exit(e) for e in s]
            cells = []
            for tr in (ra, rb):
                for lev in (1, 5, 10):
                    m = [money(t[0], t[1], lev, t[2]) for t in tr]
                    cells.append((sum(x[0] for x in m) * 10, sum(x[1] for x in m), 100 * sum(x[0] > 0 for x in m) / len(m)))
            a, b = cells[:3], cells[3:]
            L.append(f"{nm:27} {f}   | {len(s):3} | {a[0][0]:+8.0f} {a[0][2]:4.0f}% | {a[1][0]:+8.0f} {a[1][1]:3} | {a[2][0]:+8.0f} {a[2][1]:3} || {b[0][0]:+8.0f} | {b[1][0]:+8.0f} {b[1][1]:3} | {b[2][0]:+8.0f} {b[2][1]:3}")
    L += ["", "NOTE: 'est/day' counts only the ~242 coins of groups A+B (x2 = whole market). Group C/D untouched. Rules were picked on A and only the direction-check used B, so B is a mild (not perfect) test; the real final check is C+D."]
    return "\n".join(L)
