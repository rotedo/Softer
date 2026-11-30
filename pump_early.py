"""EARLY-START test (lab only, real data on the GitHub Action). Why did FIGHT / EVAA-type moves (dead-flat base, tiny 5m candles, then 300-400%) give NO alert, and which detector would have caught them EARLY?
Part 1: per-candle table for the coin cases (what the OLD live pipeline said, and what each new detector says).
Part 2: four detectors compared on all coins A and B (alerts/day, how many reach +50% / +100% in 3 days, how many of the +100% moves they catch and how late)."""
import statistics as st
import pump_multi as MU
import pump_big as PB
import pump_strategies as S

VN = {"V0": "loose now (candle vol>=8x, 1h>=6%)", "V1": "hour volume>=6x usual hour, 1h>=3%", "V2": "breaks a quiet 48h base (+1%), hour vol>=3x", "V3": "slow creep: +3% in 3h from a quiet base, 3h vol>=3x"}


def feats(c, BPD):
    n = len(c)
    q = [x["q"] for x in c]
    cs = [0.0]
    for v in q:
        cs.append(cs[-1] + v)
    hi, lo = [x["h"] for x in c], [x["l"] for x in c]
    l24 = PB._roll(lo, BPD, "min")
    rmax, rmin = PB._roll(hi, 2 * BPD, "max"), PB._roll(lo, 2 * BPD, "min")
    med, m = [0.0] * n, 0.0
    for i in range(n):
        if i % 12 == 0 and i >= 12 * 48:
            hs = [cs[i - 12 * j] - cs[i - 12 * (j + 1)] for j in range(0, min(168, i // 12))]
            m = st.median(hs) if hs else 0.0
        med[i] = m
    return {"q": q, "cs": cs, "hi": hi, "lo": lo, "l24": l24, "rmax": rmax, "rmin": rmin, "med": med}


def flags(c, F, i, BPD):
    """-> dict variant -> bool, plus numbers. Uses only candles up to i."""
    x = c[i]
    out = {k: False for k in VN}
    if i < 12 * 50 or F["med"][i] <= 0:
        return out, {}
    green = x["c"] > x["o"]
    v1h = F["cs"][i + 1] - F["cs"][i - 11]
    v3h = F["cs"][i + 1] - F["cs"][i - 35]
    r1, r3 = v1h / F["med"][i], v3h / (3 * F["med"][i])
    m1 = (x["c"] / c[i - 12]["c"] - 1) * 100
    m3 = (x["c"] / c[i - 36]["c"] - 1) * 100
    late = (x["c"] / F["l24"][i] - 1) * 100 if F["l24"][i] > 0 else 0
    j = i - 12
    quiet = (F["rmax"][j] / F["rmin"][j] - 1) * 100 if F["rmin"][j] > 0 else 999
    avg7 = (F["cs"][i] - F["cs"][i - 7 * BPD]) / (7 * BPD) if i >= 7 * BPD else 0
    v5 = x["q"] / avg7 if avg7 > 0 else 0
    out["V0"] = green and v5 >= 8 and m1 >= 6 and late <= 30
    out["V1"] = r1 >= 6 and m1 >= 3 and late <= 30
    out["V2"] = quiet <= 15 and x["c"] > F["rmax"][j] * 1.01 and r1 >= 3
    out["V3"] = green and quiet <= 15 and m3 >= 3 and r3 >= 3 and late <= 30
    return out, {"r1": r1, "m1": m1, "late": late, "quiet": quiet, "v5": v5}


def outcome(c, F, i, BPD):
    en, end = c[i]["c"], min(len(c) - 1, i + 3 * BPD)
    up3 = (max(F["hi"][i + 1:end + 1]) / en - 1) * 100 if i + 1 <= end else 0
    tsl = t20 = None
    for k in range(i + 1, end + 1):
        if tsl is None and F["lo"][k] <= en * 0.95:
            tsl = k
        if t20 is None and F["hi"][k] >= en * 1.20:
            t20 = k
        if tsl is not None and t20 is not None:
            break
    return up3, t20 is not None and (tsl is None or t20 < tsl)


def alerts_for(c, F, BPD):
    res = {k: [] for k in VN}
    last = {k: -10 ** 9 for k in VN}
    for i in range(12 * 50, len(c) - 1):
        f, _ = flags(c, F, i, BPD)
        for k, ok in f.items():
            if ok and i - last[k] >= 3 * BPD:
                last[k] = i
                u, w = outcome(c, F, i, BPD)
                res[k].append({"i": i, "px": c[i]["c"], "t": c[i]["t"], "up3": u, "w20": w})
    return res


def old_pipeline(c, i):
    """what the live scanner's decision code says at candle i (candles only: no OI / funding exist for coins that are not on Binance/Bybit)"""
    w = []
    for x in c[max(0, i - 59):i + 1]:
        y = dict(x)
        for k in ("oi", "fr", "tb", "n"):
            y.setdefault(k, None)
        w.append(y)
    try:
        views, notes, why = S.decide(w)
    except Exception as e:
        return f"error {type(e).__name__}"
    ok = [k for k, (b, _) in notes.items() if b] if notes else []
    return ("REJECT: " + why) if why else (("ALERT" if "combined" in views else "no alert") + f" sensors on: {','.join(ok) or 'none'} ({len(ok)}/{len(notes)}, need >=3)")


def case_table(sym, c, F, BPD, ep):
    base = sym[:-4] if sym.endswith("USDT") else sym
    if not ep:
        return [f"{base}: no +100%/3d move found in the loaded data"]
    s0, pk, hi_ = max(ep, key=lambda e: e[2] / c[e[0]]["c"])
    L = [f"{base}: biggest move starts {MU.ist(c[s0]['t'])} IST at {c[s0]['c']:.6g}, peak +{(hi_ / c[s0]['c'] - 1) * 100:.0f}% ({(pk - s0) * 5 // 60}h after start)",
         "IST time        price        %up  hour-vol-x  1h%   from24hLow  quiet48h | V0 V1 V2 V3 | old live scanner says"]
    first = {}
    rows = list(range(max(12 * 50, s0 - 12), min(len(c) - 1, s0 + 60), 3))
    for i in rows:
        f, nm = flags(c, F, i, BPD)
        if not nm:
            continue
        for k, v in f.items():
            if v and k not in first:
                first[k] = i
        L.append(f"{MU.ist(c[i]['t']):13} {c[i]['c']:<11.6g} {(c[i]['c'] / c[s0]['c'] - 1) * 100:+6.0f}% {nm['r1']:9.1f}x {nm['m1']:+6.1f}% {nm['late']:9.0f}% {nm['quiet']:8.0f}% | " + " ".join(" Y " if f[k] else " . " for k in VN) + f" | {old_pipeline(c, i)}")
    L.append("first alert per detector: " + "; ".join(f"{k} " + (f"{MU.ist(c[i]['t'] + 300000)} at {c[i]['c']:.6g} (already +{(c[i]['c'] / c[s0]['c'] - 1) * 100:.0f}% from move start)" if i is not None else "never") for k, i in ((k, first.get(k)) for k in VN)))
    return L


def run_early(his, uni, folds, notes):
    BPD = MU.BPD
    days = max(len(c) for c in uni.values()) / BPD if uni else 60
    allc = {**his, **uni}
    F = {s: feats(c, BPD) for s, c in allc.items() if len(c) > 12 * 60}
    AL = {s: alerts_for(allc[s], F[s], BPD) for s in F}
    ep = {s: PB.episodes(allc[s], BPD, 2.0) for s in F}
    L = ["EARLY-START test. V0 = what BIG-MOVE WATCH uses now. " + " | ".join(f"{k}: {v}" for k, v in VN.items()),
         "alert = a detector fires; one per coin per 3 days. 'per day' = whole market (x2 of the 242 loaded coins). Numbers are on 5-min real CoinDCX/Binance data, 60 days. Signals only, no trades.", ""]
    L.append("PART 1: THE CASES (your coins). Candle every 15 min around the start of the biggest move.")
    for s in his:
        if s in F and (s.startswith(("FIGHT", "EVAA", "LYN", "ARIA")) or s[:-4] in ("FIGHT", "EVAA", "LYN", "ARIA")):
            L += case_table(s, allc[s], F[s], BPD, ep[s]) + [""]
    L.append("PART 2: ALL COINS, detectors compared (unseen B is the honest column).")
    L.append("det | fold | alerts  /day | reach+50%  +100% | +20%before-5%SL | +100% moves caught  of  total | caught already-up% (avg)")
    pc = lambda a, f: 100 * sum(f(e) for e in a) / len(a) if a else 0.0
    for k in VN:
        for g in "AB":
            al = [e for s in uni if folds.get(s) == g and s in AL for e in AL[s][k]]
            tot = hit = 0
            late = []
            for s in uni:
                if folds.get(s) != g or s not in ep:
                    continue
                c = allc[s]
                for (s0, pk, hi_) in ep[s]:
                    tot += 1
                    js = [e for e in AL[s][k] if s0 - 12 <= e["i"] <= pk and hi_ / e["px"] - 1 >= 0.3]
                    if js:
                        hit += 1
                        late.append((js[0]["px"] / c[s0]["c"] - 1) * 100)
            L.append(f"{k}  |  {g}  | {len(al):5} {len(al) / days * 2:5.1f} | {pc(al, lambda e: e['up3'] >= 50):6.0f}% {pc(al, lambda e: e['up3'] >= 100):5.0f}% | {pc(al, lambda e: e['w20']):10.0f}% | {hit:6}/{tot:<6} | {st.mean(late) if late else 0:8.0f}%")
    L += ["", "PART 3: your own pump coins (hindsight): first alert of each detector vs the start of each +100% move"]
    for s in his:
        if s not in F:
            continue
        c = allc[s]
        nm = s[:-4] if s.endswith("USDT") else s
        for (s0, pk, hi_) in ep[s]:
            cells = []
            for k in VN:
                js = [e for e in AL[s][k] if s0 - 12 <= e["i"] <= pk and hi_ / e["px"] - 1 >= 0.3]
                cells.append(f"{k} " + (f"+{(js[0]['px'] / c[s0]['c'] - 1) * 100:.0f}%" if js else "MISS"))
            L.append(f"{nm:10} start {MU.ist(c[s0]['t'])} peak +{(hi_ / c[s0]['c'] - 1) * 100:4.0f}% | " + "  ".join(cells) + "   (+N% = how much it had already risen when the alert came)")
    return "\n".join(L)
