"""BIG-MOVE test (user, 29-Nov): he wants the rare 100-200% one-sided pumps (3 days or less), caught at the START, 1-3 alerts a day at most; also reversal SHORTS after a pump.
Idea seen on his charts: a quiet coin (flat base) wakes up with a huge volume candle. Detector = volume of the 5-min candle vs the coin's own 7-day average, 1h move, quiet base
(48h range), 'whale proxy' = average trade size (quote volume / trades) vs normal. Only data known at alert time. Rules compared A (search) vs B (unseen); C/D untouched."""
import statistics as st
from collections import deque
import pump_multi as MU


def _roll(v, w, fn):
    out, dq = [0.0] * len(v), deque()
    for i, x in enumerate(v):
        while dq and (dq[-1][1] <= x if fn == "max" else dq[-1][1] >= x):
            dq.pop()
        dq.append((i, x))
        while dq[0][0] <= i - w:
            dq.popleft()
        out[i] = dq[0][1]
    return out


def coin_events(sym, c, BPD):
    n, ev = len(c), []
    if n < 9 * BPD:
        return ev
    W = 7 * BPD
    pq = [0.0]
    for x in c:
        pq.append(pq[-1] + x["q"])
    ts = [(x["q"] / x["n"]) if x.get("n") else None for x in c]
    pts, pc = [0.0], [0]
    for v in ts:
        pts.append(pts[-1] + (v or 0)); pc.append(pc[-1] + (1 if v else 0))
    hi, lo = [x["h"] for x in c], [x["l"] for x in c]
    rmax, rmin, l24 = _roll(hi, 2 * BPD, "max"), _roll(lo, 2 * BPD, "min"), _roll(lo, BPD, "min")
    for i in range(W, n - 1):
        x = c[i]
        if x["c"] <= x["o"]:
            continue
        avg = (pq[i] - pq[i - W]) / W
        if avg <= 0 or x["q"] / avg < 8:
            continue
        m1 = (x["c"] / c[i - 12]["c"] - 1) * 100
        late = (x["c"] / l24[i] - 1) * 100
        if m1 < 3 or late > 30:
            continue
        j = i - 12
        tsr = None
        if ts[i] and pc[i] - pc[i - W] > W * 0.5:
            m = (pts[i] - pts[i - W]) / (pc[i] - pc[i - W])
            tsr = ts[i] / m if m > 0 else None
        en, end = x["c"], min(n - 1, i + 3 * BPD)
        up3 = max(hi[i + 1:end + 1]) / en - 1 if i + 1 <= end else 0
        tsl = t20 = t50 = None
        dn24 = 0.0
        for k in range(i + 1, end + 1):
            if tsl is None and lo[k] <= en * 0.95:
                tsl = k
            if t20 is None and hi[k] >= en * 1.20:
                t20 = k
            if t50 is None and hi[k] >= en * 1.50:
                t50 = k
            if k <= i + BPD:
                dn24 = min(dn24, lo[k] / en - 1)
            if tsl is not None and t50 is not None:
                break
        ev.append({"sym": sym, "i": i, "t": x["t"], "v5": x["q"] / avg, "m1": m1, "late": late, "quiet": (rmax[j] / rmin[j] - 1) * 100, "tsr": tsr, "up3": up3 * 100,
                   "w20": t20 is not None and (tsl is None or t20 < tsl), "w50": t50 is not None and (tsl is None or t50 < tsl), "dn24": dn24 * 100, "px": en})
    return ev


def episodes(c, BPD, ratio):
    n = len(c)
    hi = [x["h"] for x in c]
    fm, dq = [0.0] * n, deque()
    for j in range(n - 1, -1, -1):
        while dq and dq[-1][1] <= hi[j]:
            dq.pop()
        dq.append((j, hi[j]))
        while dq[0][0] > j + 3 * BPD:
            dq.popleft()
        fm[j] = dq[0][1]
    out, i = [], 100
    while i < n - 3 * BPD - 1:
        if fm[i + 1] / c[i]["c"] >= ratio:
            seg = c[i + 1:i + 3 * BPD + 1]
            pk = i + 1 + max(range(len(seg)), key=lambda q: seg[q]["h"])
            out.append((i, pk, c[pk]["h"])); i = pk + 1
        else:
            i += 6
    return out


def short_events(sym, c, BPD):
    """reversal SHORT after a pump: coin >= +50% above its 24h low, red candle body >=2% with volume >=5x, closes below the last 6 lows, 5-30% under the 24h high"""
    n, ev, last = len(c), [], -10 ** 9
    if n < 9 * BPD:
        return ev
    W = 7 * BPD
    pq = [0.0]
    for x in c:
        pq.append(pq[-1] + x["q"])
    hi, lo = [x["h"] for x in c], [x["l"] for x in c]
    l24, h24 = _roll(lo, BPD, "min"), _roll(hi, BPD, "max")
    for i in range(W, n - 1):
        x = c[i]
        if x["c"] >= x["o"] or (x["o"] - x["c"]) / x["o"] < 0.02 or i - last < 72:
            continue
        avg = (pq[i] - pq[i - W]) / W
        if avg <= 0 or x["q"] / avg < 5 or x["c"] / l24[i] - 1 < 0.5:
            continue
        dd = 1 - x["c"] / h24[i]
        if not (0.05 <= dd <= 0.30) or x["c"] >= min(lo[i - 6:i]):
            continue
        last = i
        en = x["c"]; tsl = t10 = t15 = None; up24 = dn24 = 0.0
        for k in range(i + 1, min(n - 1, i + BPD) + 1):
            if tsl is None and hi[k] >= en * 1.05:
                tsl = k
            if t10 is None and lo[k] <= en * 0.90:
                t10 = k
            if t15 is None and lo[k] <= en * 0.85:
                t15 = k
            up24 = max(up24, hi[k] / en - 1); dn24 = min(dn24, lo[k] / en - 1)
        ev.append({"sym": sym, "i": i, "t": x["t"], "w10": t10 is not None and (tsl is None or t10 < tsl), "w15": t15 is not None and (tsl is None or t15 < tsl),
                   "sl": tsl is not None and (t10 is None or tsl <= t10), "dn": dn24 * 100, "up": up24 * 100})
    return ev


def run_big(his, uni, folds, notes):
    if not uni:
        return "No universe coins loaded in A/B."
    BPD = MU.BPD
    days = max(len(c) for c in uni.values()) / BPD
    EV = {f: [e for s, c in uni.items() if folds[s] == f for e in coin_events(s, c, BPD)] for f in "AB"}
    EVH = [e for s, c in his.items() for e in coin_events(s, c, BPD)]
    allc = {**his, **uni}
    ep = {s: episodes(c, BPD, 2.0) for s, c in allc.items()}
    ep50 = {s: episodes(c, BPD, 1.5) for s, c in uni.items()}
    nA = sum(len(ep[s]) for s in uni if folds[s] == "A"); nB = sum(len(ep[s]) for s in uni if folds[s] == "B")
    L = ["BIG-MOVE test (5-min charts, %d days, 242 coins = half the market so 'per day' is x2). Big move = price reaches >= +100%% within 3 days. Only SIGNALS, no auto trades." % days, "; ".join(notes[-1:]),
         f"Catalog: +100%/3d episodes: A {nA}, B {nB} (~{(nA + nB) / days * 2:.2f} per day on the whole market); +50%/3d: A {sum(len(ep50[s]) for s in uni if folds[s] == 'A')}, B {sum(len(ep50[s]) for s in uni if folds[s] == 'B')}.",
         "Detector = green 5-min candle, volume >= X times the coin's own 7-day average, 1h move >= M%, already up <=30% from the 24h low, quiet base (48h range <= Q%), optional whale proxy (average trade size >= 2x normal). 1 alert per coin per 3 days.",
         "SL5-first test: +20% reached BEFORE a -5% stop (your style, 10x)."]

    def sel(evs, X, M, Q, WH):
        out, last = [], {}
        for e in sorted(evs, key=lambda z: (z["sym"], z["i"])):
            if e["v5"] < X or e["m1"] < M or e["quiet"] > Q or (WH and not (e["tsr"] and e["tsr"] >= 2.0)) or e["i"] - last.get(e["sym"], -10 ** 9) < 3 * BPD:
                continue
            last[e["sym"]] = e["i"]; out.append(e)
        return out
    pc = lambda s, f: 100 * sum(f(e) for e in s) / len(s) if s else 0.0

    def recall(sel_, f, eps, rem):
        tot = hit = 0; late = []
        for sym, o in eps.items():
            if folds.get(sym) != f:
                continue
            c = allc[sym]
            for (s0, pk, hi_) in o:
                tot += 1
                js = [e["i"] for e in sel_ if e["sym"] == sym and s0 - 12 <= e["i"] <= pk and hi_ / c[e["i"]]["c"] - 1 >= rem]
                if js:
                    hit += 1; late.append((c[min(js)]["c"] / c[s0]["c"] - 1) * 100)
        return hit, tot, st.mean(late) if late else 0.0
    rows = []
    for X in (8, 15, 30):
        for M in (3, 6):
            for Q in (20, 40, 9999):
                for WH in (0, 1):
                    a, b = sel(EV["A"], X, M, Q, WH), sel(EV["B"], X, M, Q, WH)
                    if len(a) < 5 or len(b) < 5:
                        continue
                    ps = lambda s: pc(s, lambda e: e["up3"] >= 50)
                    rows.append((min(ps(a), ps(b)), (X, M, Q, WH), a, b))
    rows.sort(key=lambda r: -r[0])
    L += ["", "1) SETTINGS ranked by the WORSE of A and B for 'reached +50% within 3 days' (precision). n alerts, /day (whole market), then % of alerts reaching +30 / +50 / +100% in 3 days, % +20% before -5% stop, caught +100% episodes (alert while >=+50% still left), average already-up when caught.",
          "vol>=X 1h>=M quiet<=Q whale | g |   n  /day | +30%  +50% +100% | +20%b4SL | caught(+100%) left-late"]
    for _, s, a, b in rows[:12]:
        for g, x in (("A", a), ("B", b)):
            h, t, lt = recall(x, g, {k: v for k, v in ep.items() if k in uni}, 0.5)
            L.append(f"{s[0]:>5}x {s[1]:>4}% {s[2] if s[2] < 9999 else 'any':>5}% {'yes' if s[3] else ' no':>5} | {g} | {len(x):4} {len(x) / days * 2:5.1f} | {pc(x, lambda e: e['up3'] >= 30):4.0f}% {pc(x, lambda e: e['up3'] >= 50):4.0f}% {pc(x, lambda e: e['up3'] >= 100):4.0f}% | {pc(x, lambda e: e['w20']):5.0f}%  | {h}/{t}  {lt:+4.0f}%")
    if not rows:
        return "\n".join(L + ["No setting with >=5 alerts in both A and B."])
    best = rows[0][1]
    L += ["", "2) YOUR OWN PUMP COINS (hindsight, real 5-min CoinDCX data): does the detector alert at the START of each +100%/3d move? Two settings: LOOSE (vol>=8x, 1h>=6%, any base, no whale filter) and LOOSER (vol>=8x, 1h>=3%)."]
    for stg in ((8, 6, 9999, 0), (8, 3, 9999, 0)):
        sh = sel(EVH, *stg)
        L += [f"setting vol>={stg[0]}x 1h>={stg[1]}%: alerts on your {len(his)} coins in 45 days: {len(sh)}", "coin       move start IST   peak vs start | alert IST      alert price  already up  left to peak"]
        hit = tot = 0
        for sym in his:
            for (s0, pk, hi_) in ep[sym]:
                c = allc[sym]; tot += 1
                js = [e for e in sh if e["sym"] == sym and s0 - 12 <= e["i"] <= pk and hi_ / e["px"] - 1 >= 0.3]
                nm = sym[:-4] if sym.endswith("USDT") else sym
                if js:
                    e = js[0]; hit += 1
                    L.append(f"{nm:10} {MU.ist(c[s0]['t'])}   +{(hi_ / c[s0]['c'] - 1) * 100:5.0f}%      | {MU.ist(e['t'] + 300000)}  {e['px']:<11.5g} +{(e['px'] / c[s0]['c'] - 1) * 100:4.0f}%       +{(hi_ / e['px'] - 1) * 100:4.0f}%")
                else:
                    L.append(f"{nm:10} {MU.ist(c[s0]['t'])}   +{(hi_ / c[s0]['c'] - 1) * 100:5.0f}%      | MISSED")
        L.append(f"-> caught {hit} of {tot} (alert while >=+30% was still left)")
    la = sel(EV["A"] + EV["B"], 8, 6, 9999, 0)
    cut = max(c[-1]["t"] for c in allc.values()) - 21 * 86400000
    L += ["", f"3) ALL alerts of the LOOSE setting (vol>=8x, 1h>=6%) in the last 21 days on the 242 coins (A+B), IST = when alert reaches you: {sum(1 for e in la if e['t'] >= cut)} alerts. up3 = best price within 3 days, dn24 = worst within 24h."]
    for e in sorted([e for e in la if e["t"] >= cut], key=lambda z: z["t"])[:40]:
        L.append(f"  {e['sym']:11} {MU.ist(e['t'] + 300000)}  {e['px']:<10.5g} vol {e['v5']:.0f}x 1h {e['m1']:+.0f}% quiet {e['quiet']:.0f}%  -> up3 {e['up3']:+.0f}%  dn24 {e['dn24']:+.0f}%")
    # shorts
    SA = {f: [e for s, c in uni.items() if folds[s] == f for e in short_events(s, c, BPD)] for f in "AB"}
    L += ["", "4) REVERSAL SHORT alert (after a pump >= +50% from 24h low: red candle body>=2%, volume>=5x, new 6-candle low, 5-30% under 24h high). win = price falls 10% / 15% BEFORE a +5% stop (10x style).",
          "g |  n  /day | fall>=10% before SL | fall>=15% before SL | stopped(+5%) first | avg best fall 24h | avg adverse rise 24h"]
    for g in "AB":
        s = SA[g]
        if s:
            L.append(f"{g} | {len(s):3} {len(s) / days * 2:5.1f} | {pc(s, lambda e: e['w10']):12.0f}%       | {pc(s, lambda e: e['w15']):12.0f}%       | {pc(s, lambda e: e['sl']):10.0f}%     | {st.mean(e['dn'] for e in s):+9.1f}%      | {st.mean(e['up'] for e in s):+8.1f}%")
    L += ["", "NOTE: only ~%d big moves per group => very small samples; the A->B agreement is a direction, not proof. C+D untouched. Settings ranked on A and B together (mild leak)." % max(nA, nB)]
    return "\n".join(L)
