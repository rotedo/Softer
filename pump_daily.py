"""DAILY test (user, 29-Nov): he only TAKES SIGNALS (trades by hand). Goal = 1-2 alerts a day that catch BIG moves; being up to ~10% late is fine.
GOOD alert = best price within 24h after the alert is >= +20% above the alert price (also shown +10%, +30%). Features use only data known at alert time.
Rules/weights are learned on group A and applied UNCHANGED to B. C/D untouched. 5-min CoinDCX candles."""
import statistics as st, random
from collections import deque
import pump_multi as MU

TH = 20.0
TRG = ("renko2pct_2up", "renko1pct_2up", "kagi4pct_yang")


def run_daily(his, uni, folds, notes):
    if not uni:
        return "No universe coins loaded in A/B."
    BPD, K = MU.BPD, MU.K
    allc = {**his, **uni}
    days = max(len(c) for c in uni.values()) / BPD
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in MU.build(s, c)] for f in "AB"}

    def base(evs):
        out, last = [], {}
        for e in sorted(evs, key=lambda z: z["t"]):
            if not any(t in e["trig"] for t in TRG) or e["volx"] < 3 or e["late"] > 50 or e["i"] - last.get(e["sym"], -10 ** 9) <= BPD:
                continue
            c = allc[e["sym"]]; i = e["i"]
            if i + BPD >= len(c) or i < 7 * BPD:
                continue
            last[e["sym"]] = e["i"]
            en, seg = c[i]["c"], c[i + 1:i + BPD + 1]
            hi = max(x["h"] for x in seg); lo = min(x["l"] for x in seg); l24 = min(x["l"] for x in c[i - BPD:i + 1])
            e["up"], e["dn"], e["cl"] = (hi / en - 1) * 100, (lo / en - 1) * 100, (c[i + BPD]["c"] / en - 1) * 100
            e["capt"] = max(0.0, min(1.0, (hi - en) / (hi - l24))) if hi > l24 else 0.0
            out.append(e)
        return out
    P = {f: base(evG[f]) for f in "AB"}
    allp = sorted(P["A"] + P["B"], key=lambda z: z["t"])
    if len(P["A"]) < 60 or len(P["B"]) < 30:
        return f"Too few base alerts (A {len(P['A'])}, B {len(P['B'])})."
    xs = {e["t"]: [] for e in allp}
    for c in uni.values():
        for i in range(BPD, len(c)):
            t = c[i]["t"]
            if t in xs:
                xs[t].append((c[i]["c"] / c[i]["o"] - 1, c[i]["c"] / c[i - BPD]["c"] - 1))
    for k, e in enumerate(allp):
        c = allc[e["sym"]]; i = e["i"]; x = c[i]
        rng = (x["h"] - x["l"]) or 1e-12
        h24 = max(y["h"] for y in c[i - BPD:i])
        prior = c[i - 7 * BPD:i - BPD]
        qd = sum(y["q"] for y in prior) / (len(prior) / BPD)
        q24 = sum(y["q"] for y in c[i - BPD:i + 1])
        hr1 = c[i - 12:i + 1]
        avgr = st.mean(y["h"] / y["l"] - 1 for y in c[i - BPD:i]) or 1e-12
        m5, m24 = x["c"] / x["o"] - 1, x["c"] / c[i - BPD]["c"] - 1
        e["F"] = {"volume spike (x avg)": e["volx"], "already up from 24h low %": e["late"], "alert candle body %": m5 * 100, "upper wick share": (x["h"] - x["c"]) / rng,
                  "close vs 24h high %": (x["c"] / h24 - 1) * 100, "1h move %": (x["c"] / c[i - 12]["c"] - 1) * 100, "6h move %": (x["c"] / c[i - 72]["c"] - 1) * 100,
                  "24h change %": m24 * 100, "avg daily volume (liquidity)": qd, "24h volume / 6-day avg": q24 / qd if qd else None,
                  "1h range %": (max(y["h"] for y in hr1) / min(y["l"] for y in hr1) - 1) * 100, "candle range vs 24h avg": (x["h"] / x["l"] - 1) / avgr,
                  "green candles of last 12": sum(1 for y in hr1[1:] if y["c"] > y["o"]),
                  "5-min rank among coins (1=top)": 1 + sum(1 for a, _ in xs[e["t"]] if a > m5), "24h rank among coins (1=top)": 1 + sum(1 for _, b in xs[e["t"]] if b > m24),
                  "alerts same coin last 7d": sum(1 for z in allp[:k] if z["sym"] == e["sym"] and e["t"] - z["t"] <= 7 * 86400000),
                  "alerts all coins last 1h": sum(1 for z in allp[max(0, k - 60):k] if e["t"] - z["t"] <= 3600000)}
    gp = lambda s, th=TH: 100 * sum(e["up"] >= th for e in s) / len(s) if s else 0.0
    bA, bB = gp(P["A"]), gp(P["B"])
    L = ["DAILY test: GOOD alert = price reaches >= +%d%% within 24h after the alert (you may be up to ~10%% late). 5-min charts, only SIGNALS (no trades simulated)." % TH, "; ".join(notes[-1:]),
         f"{days:.0f} days, 242 coins (A+B = half the market, so 'per day' below is x2). Base alerts: A {len(P['A'])}, B {len(P['B'])} (~{(len(P['A']) + len(P['B'])) / days * 2:.0f}/day). GOOD: A {bA:.0f}%, B {bB:.0f}%.",
         "", "1) WHY ALERTS FAIL. Median feature value of GOOD vs BAD alerts (so you can see what real ones look like). lift = good% when the rule is true minus base; rule picked on A, checked on B.",
         "feature                          | median GOOD  BAD (A) | median GOOD  BAD (B) | rule(A)       A: n  good%  lift | B: n  good%  lift | holds"]
    rules, cons = {}, []
    for nm in allp[0]["F"]:
        vals = sorted(e["F"][nm] for e in P["A"] if e["F"][nm] is not None)
        if len(vals) < 60:
            continue
        best = None
        for q in (vals[len(vals) // 3], vals[len(vals) // 2], vals[2 * len(vals) // 3]):
            for d in ("<=", ">="):
                sel = [e for e in P["A"] if e["F"][nm] is not None and (e["F"][nm] <= q if d == "<=" else e["F"][nm] >= q)]
                if len(sel) >= 30 and (best is None or gp(sel) - bA > best[0]):
                    best = (gp(sel) - bA, d, q)
        if best:
            rules[nm] = best
    ok = lambda e, nm: e["F"][nm] is not None and (e["F"][nm] <= rules[nm][2] if rules[nm][1] == "<=" else e["F"][nm] >= rules[nm][2])
    md = lambda s, nm: st.median([e["F"][nm] for e in s if e["F"][nm] is not None]) if any(e["F"][nm] is not None for e in s) else float("nan")
    for nm in sorted(rules, key=lambda n: -rules[n][0]):
        sa, sb = [e for e in P["A"] if ok(e, nm)], [e for e in P["B"] if ok(e, nm)]
        lb = gp(sb) - bB if sb else -99
        h = lb > 0 and len(sb) >= 20
        if h:
            cons.append(nm)
        g = lambda f, v: [e for e in P[f] if (e["up"] >= TH) == v]
        L.append(f"{nm:32} | {md(g('A', True), nm):10.3g} {md(g('A', False), nm):8.3g} | {md(g('B', True), nm):10.3g} {md(g('B', False), nm):8.3g} | {rules[nm][1]}{rules[nm][2]:<9.4g} {len(sa):4} {gp(sa):5.0f}% {rules[nm][0]:+4.0f} | {len(sb):4} {gp(sb):5.0f}% {lb:+4.0f} | {'YES' if h else 'no'}")
    top = cons[:4]
    if not top:
        return "\n".join(L + ["", "NO feature holds in both A and B."])
    L += ["", "Used for the filter (hold in both, best first): " + " ; ".join(f"{n} {rules[n][1]}{rules[n][2]:.4g}" for n in top)]
    mu = {n: st.mean(e["F"][n] for e in P["A"] if e["F"][n] is not None) for n in top}
    sd = {n: st.pstdev([e["F"][n] for e in P["A"] if e["F"][n] is not None]) or 1.0 for n in top}
    score = lambda e: sum((1 if rules[n][1] == ">=" else -1) * ((e["F"][n] if e["F"][n] is not None else mu[n]) - mu[n]) / sd[n] for n in top)
    for e in allp:
        e["S"] = score(e)

    ep = {}  # big-move episodes (+30% within 24h)
    for sym, c in uni.items():
        n = len(c); fm = [0.0] * n; dq = deque()
        for j in range(n - 1, -1, -1):
            while dq and dq[-1][1] <= c[j]["h"]:
                dq.pop()
            dq.append((j, c[j]["h"]))
            while dq[0][0] > j + BPD:
                dq.popleft()
            fm[j] = dq[0][1]
        i, o = 100, []
        while i < n - BPD - 1:
            if fm[i + 1] / c[i]["c"] >= 1.30:
                seg = c[i + 1:i + BPD + 1]
                pk = i + 1 + max(range(len(seg)), key=lambda q: seg[q]["h"])
                o.append((i, pk, c[pk]["h"])); i = pk + 1
            else:
                i += 6
        ep[sym] = o

    def recall(sel, f):
        tot = hit = 0
        for sym, o in ep.items():
            if folds[sym] != f:
                continue
            for (s0, pk, hi) in o:
                tot += 1
                if any(e["sym"] == sym and s0 - 12 <= e["i"] <= pk and hi / allc[sym][e["i"]]["c"] - 1 >= 0.15 for e in sel):
                    hit += 1
        return hit, tot

    def line(nm, f, s):
        if not s:
            return f"{nm:30} {f} |   0"
        byd = {}
        for e in s:
            byd[(e["t"] + 19800000) // 86400000] = byd.get((e["t"] + 19800000) // 86400000, 0) + 1
        h, t = recall(s, f)
        dd = days
        return (f"{nm:30} {f} | {len(s):4} {len(s) / dd * 2:5.1f} {max(byd.values()):3} {100 * len(byd) / dd:4.0f}% | {gp(s):4.0f}% {gp(s, 10):4.0f}% {gp(s, 30):4.0f}% | {st.mean(e['up'] for e in s):+6.1f} {st.median([e['up'] for e in s]):+6.1f} {max(e['up'] for e in s):+6.0f} | "
                f"{100 * st.mean(e['capt'] for e in s):4.0f}% | {st.mean(e['dn'] for e in s):+6.1f} {min(e['dn'] for e in s):+6.0f} {100 * sum(e['dn'] <= -10 for e in s) / len(s):4.0f}% | {h}/{t}")
    HDR = ["setup                          g |    n /day max/day days-with-alert | GOOD(+20) +10  +30 | avg up  med up  MAX up | captured | avg opp  MAX opp  fell>=10% | big(+30%) caught"]
    L += ["", "2) HOW TO CUT THE ALERTS (funnel). up = best price in 24h after alert; captured = (peak - alert price) / (peak - 24h low) = share of the whole move still left at the alert; opp = worst price in 24h."] + HDR
    for f in "AB":
        L.append(line("base (no filter)", f, P[f]))
        for m in range(1, len(top) + 1):
            L.append(line(f"+ {m} filter(s): {top[m - 1][:18]}", f, [e for e in P[f] if all(ok(e, n) for n in top[:m])]))
    L += ["", "3) 1-2 ALERTS A DAY: score of the filters; cut-off set on A so A gives the target per day, SAME cut-off on unseen B."] + HDR
    sets = {}
    for tgt in (1, 2):
        sa = sorted((e["S"] for e in P["A"]), reverse=True)
        cut = sa[max(0, min(len(sa) - 1, round(tgt / 2 * days) - 1))]
        for f in "AB":
            sets[(tgt, f)] = [e for e in P[f] if e["S"] >= cut]
            L.append(line(f"~{tgt}/day (score >= {cut:.2f})", f, sets[(tgt, f)]))

    def kind(e):
        return "dumped (fell >=10%, never +10%)" if e["dn"] <= -10 and e["up"] < 10 else "small pump (+10..+20%)" if e["up"] < TH and e["up"] >= 10 else "sideways (<+10%, <-10%)" if e["up"] < 10 else "GOOD"
    L += ["", "4) WHY THE WRONG ONES WERE WRONG (share of alerts)", "type                              | base A  base B | ~2/day A  ~2/day B"]
    for k in ("GOOD", "small pump (+10..+20%)", "sideways (<+10%, <-10%)", "dumped (fell >=10%, never +10%)"):
        r = [100 * sum(kind(e) == k for e in s) / max(1, len(s)) for s in (P["A"], P["B"], sets[(2, "A")], sets[(2, "B")])]
        L.append(f"{k:33} | {r[0]:5.0f}%  {r[1]:5.0f}% | {r[2]:6.0f}%  {r[3]:6.0f}%")
    cutb = max(c[-1]["t"] for c in allc.values()) - 21 * 86400000
    pool = [e for f in "AB" for e in sets[(2, f)] if e["t"] >= cutb]
    random.Random(2911).shuffle(pool)
    pool = sorted(pool[:10], key=lambda z: z["t"])
    L += ["", f"5) BLIND 10 (random from the ~2/day setup, last 21 days of A+B; time = IST when the 5-min candle CLOSED = when the alert reaches you). Answers are for Claude only until the user has looked at the charts."]
    for e in pool:
        x = allc[e["sym"]][e["i"]]; F = e["F"]
        L.append(f"  {e['sym']:11} {MU.ist(e['t'] + 300000 * K)} IST  price {x['c']:.6g} | vol {e['volx']:.1f}x, 1h {F['1h move %']:+.1f}%, 24h {F['24h change %']:+.1f}%, 24h-rank {F['24h rank among coins (1=top)']}")
    L.append("ANSWERS (best up / worst down / close after 24h, % vs alert price):")
    for e in pool:
        L.append(f"  {e['sym']:11} up {e['up']:+.0f}%  down {e['dn']:+.0f}%  close24h {e['cl']:+.0f}%")
    L += ["", "NOTE: rules were learned on A, B is the unseen check (B only used to drop features whose direction flipped). C+D untouched = final test. Small samples at ~1-2/day: read as a direction, not a proof."]
    return "\n".join(L)
