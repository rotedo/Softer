"""Full price-action / smart-money / liquidity confluence test on REAL CoinDCX candles, 90 days (GitHub Actions: lab38.yml).
Concepts (24): structure HH/HL, BOS, MSS/CHoCH, CISD | zones FVG, IFVG, order block / demand, breaker block, S/R bounce, S/R flip, trendline, OTE (62-79%) |
liquidity: sweep of a swing low, equal lows (EQL), previous-day-low sweep | premium/discount | candles: engulfing, pin bar, absorption, range breakout |
EMA trend, RSI divergence, kill zone (London/NY), volume spike. A signal needs a LOCATION + a rejection candle; the rest raise its score.
Chosen only on group A days 1-60, judged on A days 61-90 and group B. Rs 1000, Rs 200 risk per trade (leverage so the stop = liquidation of that margin), max 5 open.
-> lab_results/smc_test.md, lab_results/replay_trades.json (first 10 honest-test trades, with the exact zones drawn)"""
import os, json
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L, lab32 as M32, lab33 as G, lab34 as P
import lab37 as Q

L.T0 = L.NOW - 90 * L.DAY
L.FEE, L.SLIP = 0.0008, 0.001
P.LEV = 1.0
B1, B2 = L.T0 + 30 * L.DAY, L.T0 + 60 * L.DAY
RRS, K = P.RRS, 3
TAGS = ["fvg", "ifvg", "ob", "breaker", "sr", "flip", "trendline", "ote", "sweep", "eql", "pdl", "discount", "trend", "bos", "mss", "cisd",
        "engulf", "pin", "absorb", "range_break", "ema_trend", "rsi_div", "killzone", "vol"]
BIT = {t: 1 << i for i, t in enumerate(TAGS)}
LOCM = sum(BIT[t] for t in ("fvg", "ifvg", "ob", "breaker", "sr", "flip", "trendline", "ote"))
WHY = {  # (long wording, short wording)
    "fvg": ("Price returned into a bullish fair value gap (an imbalance left by a strong up move) and rejected it.", "Price returned into a bearish fair value gap (an imbalance left by a strong down move) and rejected it."),
    "ifvg": ("A bearish FVG was closed through to the upside (inverse FVG), and price retested it as support.", "A bullish FVG was closed through to the downside (inverse FVG), and price retested it as resistance."),
    "ob": ("Price retested the bullish order block (the last down candle before the move that broke structure) and held.", "Price retested the bearish order block (the last up candle before the move that broke structure) and held."),
    "breaker": ("A bearish order block was broken to the upside and became a breaker block; price retested it as support.", "A bullish order block was broken to the downside and became a breaker block; price retested it as resistance."),
    "sr": ("Price bounced from a support level formed by an earlier swing low.", "Price rejected a resistance level formed by an earlier swing high."),
    "flip": ("A former resistance was broken (closed above by more than 0.8 ATR) and is now retested as support (flip).", "A former support was broken (closed below by more than 0.8 ATR) and is now retested as resistance (flip)."),
    "trendline": ("Two rising swing lows define a trendline; price touched it and reversed up.", "Two falling swing highs define a trendline; price touched it and reversed down."),
    "ote": ("Price pulled back into the optimal trade entry zone (62-79% retracement of the last up leg).", "Price pulled back into the optimal trade entry zone (62-79% retracement of the last down leg)."),
    "sweep": ("Sell-side liquidity was swept: price wicked below a swing low and closed back above it (stop hunt).", "Buy-side liquidity was swept: price wicked above a swing high and closed back below it (stop hunt)."),
    "eql": ("The swept low was an equal-lows pool (two lows at the same price), where many stops sit.", "The swept high was an equal-highs pool (two highs at the same price), where many stops sit."),
    "pdl": ("The previous day's low was swept and reclaimed.", "The previous day's high was swept and rejected."),
    "discount": ("Entry is in the discount half (below 50%) of the recent range.", "Entry is in the premium half (above 50%) of the recent range."),
    "trend": ("Market structure is bullish: higher high and higher low.", "Market structure is bearish: lower high and lower low."),
    "bos": ("A recent break of structure (close above the last swing high) confirms the trend.", "A recent break of structure (close below the last swing low) confirms the trend."),
    "mss": ("A recent market structure shift / change of character: the last lower high was broken to the upside.", "A recent market structure shift / change of character: the last higher low was broken to the downside."),
    "cisd": ("Change in state of delivery: price closed above the open of the last down-candle sequence.", "Change in state of delivery: price closed below the open of the last up-candle sequence."),
    "engulf": ("The signal candle is a bullish engulfing candle.", "The signal candle is a bearish engulfing candle."),
    "pin": ("The signal candle is a pin bar with a long lower wick.", "The signal candle is a pin bar with a long upper wick."),
    "absorb": ("High volume with a small range: selling was absorbed.", "High volume with a small range: buying was absorbed."),
    "range_break": ("Price broke out of a tight 20-bar range.", "Price broke down out of a tight 20-bar range."),
    "ema_trend": ("Price is above the 50 EMA and the 50 EMA is above the 200 EMA.", "Price is below the 50 EMA and the 50 EMA is below the 200 EMA."),
    "rsi_div": ("Bullish RSI divergence: a lower low in price with a higher low in RSI.", "Bearish RSI divergence: a higher high in price with a lower high in RSI."),
    "killzone": ("The signal came inside a London or New York kill zone.", "The signal came inside a London or New York kill zone."),
    "vol": ("Order flow: volume on the signal candle was at least 1.5x the 20-bar average.", "Order flow: volume on the signal candle was at least 1.5x the 20-bar average."),
}


def ema(x, n):
    a, out, v = 2 / (n + 1), np.empty(len(x)), x[0]
    for i, p in enumerate(x): v = v + a * (p - v); out[i] = v
    return out


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); up, dn = np.maximum(d, 0), np.maximum(-d, 0)
    ru, rd, out = up[:n].mean(), dn[:n].mean(), np.full(len(c), 50.0)
    for i in range(n, len(c)):
        ru = (ru * (n - 1) + up[i]) / n; rd = (rd * (n - 1) + dn[i]) / n
        out[i] = 100 - 100 / (1 + ru / max(rd, 1e-12))
    return out


def longs(o, h, l, c, q, idx, tm):
    """bullish setups on closed bars only. -> [(bar i, stop, tags, marks)] ; marks = (kind, tag, i0, i1, lo, hi) in these (possibly mirrored) prices"""
    n, out, ph, pl, fv, obs, bobs = len(c), [], [], [], [], [], []
    e50, e200, rs = ema(c, 50), ema(c, 200), rsi(c)
    day = (tm // 86400000).astype(int)
    dlo = {}
    for i in range(n): dlo[day[i]] = min(dlo.get(day[i], 1e18), l[i])
    last = {"mss": None, "bos": None, "cisd": None, "sweep": None, "pdl": None}      # (bar, level, level bar)
    for i in range(210, n):
        j = i - K
        if h[j] == h[j - K:i + 1].max(): ph.append((j, h[j]))
        if l[j] == l[j - K:i + 1].min(): pl.append((j, l[j]))
        atr = float(np.mean(h[i - 14:i] - l[i - 14:i]))
        if atr <= 0 or idx[i] < 288 * 3 or len(ph) < 3 or len(pl) < 3: continue
        if l[i] > h[i - 2] and l[i] - h[i - 2] > 0.3 * atr: fv.append(dict(k="bull", lo=h[i - 2], hi=l[i], t=i))
        if h[i] < l[i - 2] and l[i - 2] - h[i] > 0.3 * atr: fv.append(dict(k="bear", lo=h[i], hi=l[i - 2], t=i, inv=-1))
        fv = [z for z in fv if i - z["t"] <= 100 and not (z["k"] == "bull" and c[i] < z["lo"])][-40:]
        for z in fv:
            if z["k"] == "bear" and z["inv"] < 0 and z["t"] < i - 1 and c[i] > z["hi"]: z["inv"] = i
        if c[i] > ph[-1][1] >= c[i - 1] and i - ph[-1][0] < 100:                    # up-break of the last swing high
            dn = ph[-2][1] > ph[-1][1] and pl[-2][1] > pl[-1][1]
            last["mss" if dn else "bos"] = (i, ph[-1][1], ph[-1][0])
            p = pl[-1][0]
            for m in range(min(p + 1, i - 1), max(0, p - 6), -1):
                if c[m] < o[m]: obs.append(dict(lo=l[m], hi=h[m], t=i, m=m)); break
        if c[i] < pl[-1][1] <= c[i - 1] and i - pl[-1][0] < 100:                    # down-break: bearish OB that may become a breaker
            p = ph[-1][0]
            for m in range(min(p + 1, i - 1), max(0, p - 6), -1):
                if c[m] > o[m]: bobs.append(dict(lo=l[m], hi=h[m], t=i, inv=-1, m=m)); break
        obs = [z for z in obs if i - z["t"] <= 100 and c[i] >= z["lo"]][-10:]
        bobs = [z for z in bobs if i - z["t"] <= 150][-10:]
        for z in bobs:
            if z["inv"] < 0 and c[i] > z["hi"]: z["inv"] = i
        r = 0
        while c[i - 1 - r] < o[i - 1 - r] and r < 12: r += 1
        if r >= 2 and c[i] > o[i - r]: last["cisd"] = (i, o[i - r], i - r)
        for k, p in pl[-5:]:
            if i - k < 120 and l[i] < p and c[i] > p and k < i - 1:
                if last["sweep"] is None or last["sweep"][0] < i or p < last["sweep"][1]: last["sweep"] = (i, p, k)
        pd = dlo.get(day[i] - 1)
        if pd is not None and l[i] < pd and c[i] > pd: last["pdl"] = (i, pd, i - 1)
        if not (c[i] > o[i] and c[i] > (h[i] + l[i]) / 2): continue
        tags, marks, zl = set(), [], []
        near = lambda lo, hi: l[i] <= hi and l[i] >= lo - 0.3 * atr and c[i] > lo
        for z in fv:
            if z["k"] == "bull" and z["t"] < i and near(z["lo"], z["hi"]): tags.add("fvg"); zl.append(z["lo"]); marks.append(("zone", "fvg", z["t"] - 2, i + 12, z["lo"], z["hi"]))
            if z["k"] == "bear" and z["inv"] >= 0 and i > z["inv"] and i - z["inv"] <= 80 and near(z["lo"], z["hi"]): tags.add("ifvg"); zl.append(z["lo"]); marks.append(("zone", "ifvg", z["t"] - 2, i + 12, z["lo"], z["hi"]))
        for z in obs:
            if near(z["lo"], z["hi"]): tags.add("ob"); zl.append(z["lo"]); marks.append(("zone", "ob", z["m"], i + 12, z["lo"], z["hi"]))
        for z in bobs:
            if z["inv"] >= 0 and i > z["inv"] and near(z["lo"], z["hi"]): tags.add("breaker"); zl.append(z["lo"]); marks.append(("zone", "breaker", z["m"], i + 12, z["lo"], z["hi"]))
        td = lambda p: l[i] - p <= 0.4 * atr and c[i] > p and l[i] - p > -0.8 * atr
        for k, p in pl[-12:]:
            if i - k < 120 and td(p): tags.add("sr"); marks.append(("zone", "sr", k, i + 12, p - 0.3 * atr, p + 0.3 * atr)); break
        for k, p in ph[-12:]:
            if i - k < 120 and td(p) and (c[k:i - 1] > p + 0.8 * atr).any(): tags.add("flip"); marks.append(("zone", "flip", k, i + 12, p - 0.3 * atr, p + 0.3 * atr)); break
        (k1, p1), (k2, p2) = pl[-2], pl[-1]
        if p2 > p1 and i - k2 < 80:
            lv = p2 + (p2 - p1) / (k2 - k1) * (i - k2)
            if td(lv): tags.add("trendline"); marks.append(("tl", "trendline", k1, i + 12, p1, p2 + (p2 - p1) / (k2 - k1) * (i + 12 - k2)))
        if ph[-1][0] > pl[-1][0]:
            rg = ph[-1][1] - pl[-1][1]
            if rg > 0 and ph[-1][1] - 0.79 * rg <= l[i] <= ph[-1][1] - 0.62 * rg: tags.add("ote"); marks.append(("zone", "ote", pl[-1][0], i + 12, ph[-1][1] - 0.79 * rg, ph[-1][1] - 0.62 * rg))
        if not tags & set(t for t in TAGS if BIT[t] & LOCM): continue
        s = last["sweep"]
        if s and i - s[0] <= 20:
            tags.add("sweep"); marks.append(("line", "sweep", s[2], s[0] + 3, s[1], s[1]))
            if any(abs(p - s[1]) <= 0.2 * atr and k != s[2] for k, p in pl[-12:]): tags.add("eql")
        s = last["pdl"]
        if s and i - s[0] <= 20: tags.add("pdl"); marks.append(("line", "pdl", max(0, s[0] - 40), s[0] + 3, s[1], s[1]))
        top, bot = h[i - 60:i + 1].max(), l[i - 60:i + 1].min()
        if c[i] < (top + bot) / 2: tags.add("discount"); marks.append(("line", "discount", i - 60, i + 12, (top + bot) / 2, (top + bot) / 2))
        if ph[-1][1] > ph[-2][1] and pl[-1][1] > pl[-2][1]: tags.add("trend")
        for key in ("bos", "mss"):
            s = last[key]
            if s and i - s[0] <= 40: tags.add(key); marks.append(("line", key, s[2], s[0] + 3, s[1], s[1]))
        s = last["cisd"]
        if s and i - s[0] <= 30: tags.add("cisd"); marks.append(("line", "cisd", s[2], s[0] + 3, s[1], s[1]))
        if c[i - 1] < o[i - 1] and c[i] > o[i - 1] and o[i] <= c[i - 1]: tags.add("engulf")
        if min(o[i], c[i]) - l[i] >= 2 * abs(c[i] - o[i]): tags.add("pin")
        vx = q[i] / max(1e-9, float(np.mean(q[i - 20:i])))
        if vx >= 2 and h[i] - l[i] < 0.8 * atr: tags.add("absorb")
        if vx >= 1.5: tags.add("vol")
        if c[i] > h[i - 20:i].max() and h[i - 20:i].max() - l[i - 20:i].min() < 3 * atr: tags.add("range_break")
        if c[i] > e50[i] > e200[i]: tags.add("ema_trend")
        if pl[-1][1] < pl[-2][1] and rs[pl[-1][0]] > rs[pl[-2][0]] and i - pl[-1][0] < 40: tags.add("rsi_div")
        hr = (tm[i] // 3600000) % 24
        if 7 <= hr < 10 or 12 <= hr < 16: tags.add("killzone")
        out.append((i, min([l[i]] + zl) - 0.3 * atr, frozenset(tags), marks))
    return out


def work(a):
    s, rows = a
    H, Lo, O, C = (np.array([r[k] for r in rows]) for k in "hloc")
    T = [r["t"] for r in rows]
    out = {}
    for tf in ("15m", "1h"):
        b = P.bars(rows, L.TFS[tf])
        if len(b) < 400: continue
        o, h, l, c, q, idx = (np.array(x) for x in zip(*b)); idx = idx.astype(int)
        tm = np.array([T[i] for i in idx], dtype=np.int64)
        for side, d, arr in (("LONG", 1, (o, h, l, c)), ("SHORT", -1, (-o, -l, -h, -c))):
            for bi, stop, tags, marks in longs(*arr, q, idx, tm):
                i = int(idx[bi]); stop *= d
                if T[i] < L.T0 or i + 2 >= len(rows): continue
                risk = d * (C[i] * (1 + d * L.SLIP) - stop) / C[i]
                if not 0.015 <= risk <= 0.12: continue
                res = [P.trade(H, Lo, O, C, i, side, stop, rr) for rr in RRS]
                if all(len(H) - i - 1 >= L.HOLD or r[2] != 0 for r in res):
                    mk = []
                    for kind, tag, i0, i1, lo, hi in marks:
                        a0, a1 = (lo, hi) if d == 1 else (-hi, -lo)
                        mk.append((kind, tag, int(tm[min(i0, len(tm) - 1)]), int(tm[bi]) + (i1 - bi) * L.TFS[tf] * L.STEP, a0, a1) if d == 1 or kind != "tl" else (kind, tag, int(tm[i0]), int(tm[bi]) + (i1 - bi) * L.TFS[tf] * L.STEP, -lo, -hi))
                    out.setdefault(tf, []).append((T[i] + L.STEP, s, risk, sum(BIT[t] for t in tags), res, side, stop, mk, i))
    return s, out


def prep(entries, syms):
    ent = sorted(entries, key=lambda e: e[0])
    sid = {s: k for k, s in enumerate(syms)}
    A = dict(ent=ent, t=np.array([e[0] for e in ent], dtype=np.int64), s=np.array([sid[e[1]] for e in ent]), risk=np.array([e[2] for e in ent]),
             mask=np.array([e[3] for e in ent], dtype=np.int64), r=np.array([[x[0] for x in e[4]] for e in ent]), k=np.array([[x[1] for x in e[4]] for e in ent]))
    A["n"] = np.array([bin(int(m)).count("1") for m in A["mask"]])
    A["sess"] = [np.array([G.in_sess(int(t), k) for t in A["t"]]) for k in range(len(G.SESS))] if len(ent) else []
    return A


def select(D, p, extra=0):
    tf, mt, req, ms, sess, x = p
    A = D.get(tf)
    if not A or not len(A["t"]): return []
    rq = sum(BIT[t] for t in req) | extra
    ok = (A["risk"] <= ms) & (A["n"] >= mt) & ((A["mask"] & rq) == rq) & A["sess"][sess]
    free, out = {}, []
    for i in np.nonzero(ok)[0]:
        t, s = int(A["t"][i]), int(A["s"][i])
        if t >= free.get(s, 0):
            free[s] = t + int(A["k"][i, x]) * L.STEP
            out.append((t, s, float(A["r"][i, x] / A["risk"][i]), int(A["k"][i, x]), float(A["risk"][i]), int(i)))
    return out


REQ = [()] + [(t,) for t in TAGS if t not in ("fvg", "ifvg", "ob", "breaker", "sr", "flip", "trendline", "ote")] + [("sweep", "mss"), ("sweep", "vol"), ("mss", "vol"), ("trend", "discount"), ("sweep", "discount"), ("cisd", "vol")]
stats, HEAD = Q.stats, Q.HEAD


def line(name, tr):
    return Q.line(name, [e[:5] for e in tr])


def choose(A):
    found, tried, seen = [], 0, set()
    for tf in sorted(A):
        for mt in (1, 2, 3, 4, 5):
            for req in REQ:
                for ms in (0.05, 0.08, 0.12):
                    for sess in range(len(G.SESS)):
                        for x in range(len(RRS)):
                            p = (tf, mt, req, ms, sess, x); tried += 1
                            s = [e for e in select(A, p) if e[0] < B2 - 3 * L.DAY]
                            a, b = [e for e in s if e[0] < B1], [e for e in s if e[0] >= B1]
                            if min(len(a), len(b)) < 20: continue
                            (_, wa, ea), (_, wb, eb) = stats(a), stats(b)
                            if min(ea, eb) <= 0.05 or min(wa, wb) < 0.40: continue
                            sg = hash(tuple(e[:2] for e in s))
                            if sg in seen: continue
                            seen.add(sg); found.append((min(ea, eb) * len(s) ** 0.5, p))
    found.sort(key=lambda r: -r[0])
    return [p for _, p in found[:5]], len(found), tried


def explain(tags, side, tf, entry, stop, rr):
    lg = side == "LONG"
    loc = [t for t in TAGS if t in tags and BIT[t] & LOCM]
    why = [f"<b>Setup on the {tf} chart:</b> " + " ".join(WHY[t][0 if lg else 1] for t in loc)]
    conf = [t for t in TAGS if t in tags and not BIT[t] & LOCM]
    if conf: why.append("<b>Confirmation:</b> " + " ".join(WHY[t][0 if lg else 1] for t in conf))
    why.append(f"<b>Confluence score:</b> {len(tags)} concepts ({', '.join(t for t in TAGS if t in tags)}).")
    return why


def export(raw, B, top):
    sel = []
    for p in top:
        tf, x = p[0], p[5]
        for e in select(B, p):
            sel.append((e[0], p, e))
    sel.sort(key=lambda z: z[0])
    out, used = [], set()
    for t, p, e in sel:
        if t < B2 or len(out) == 10: continue
        ent = B[p[0]]["ent"][e[5]]
        s = ent[1]
        if s in used: continue
        used.add(s)
        tf, rr = p[0], RRS[p[5]]
        side, stop, risk, mk = ent[5], ent[6], ent[2], ent[7]
        rows = raw[s]
        i5 = ent[8]; sig = ent[0]
        d = 1 if side == "LONG" else -1
        entry = rows[i5]["c"] * (1 + d * L.SLIP)
        tags = [tg for tg in TAGS if ent[3] & BIT[tg]]
        m5 = [[r["t"], r["o"], r["h"], r["l"], r["c"]] for r in rows if sig - 3 * L.DAY <= r["t"] <= sig + 3.3 * L.DAY]
        out.append(dict(id=100 + len(out) + 1, sym=s, tf=tf, setup="smc", side=side, when=L.ist(sig), entry=entry, stop=stop, tp=entry * (1 + d * risk * rr), rr=rr, ret=float(e[2] * risk * 5),
                        r=float(e[2]), rs=float(200 * e[2]), hit=int(ent[4][p[5]][2]), held=int(e[3]), sig=sig, tags=tags, why=explain(set(tags), side, tf, entry, stop, rr),
                        marks=[list(m) for m in mk], m5=m5))
    return out


def run(raw):
    ga, gb, _ = G.groups({s: r for s, r in raw.items() if s not in L.MAJ})
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(work, [(s, raw[s]) for s in ga + gb]))
    def merged(syms):
        m = {}
        for s in syms:
            for tf, v in res.get(s, {}).items(): m.setdefault(tf, []).extend(v)
        return {tf: prep(v, syms) for tf, v in m.items()}
    A, B = merged(ga), merged(gb)
    top, nf, tried = choose(A)
    Pm = ["# FULL PRICE ACTION / SMART MONEY / LIQUIDITY CONFLUENCE TEST (real CoinDCX, 90 days)", "",
          f"{L.ist(L.T0)} to {L.ist(L.NOW)} IST | Rs 1000 account, Rs 200 risk per trade (20% margin, leverage = 1/stop distance), max 5 open | fee 0.08% + slippage 0.10% per side | funding",
          f"24 concepts: {', '.join(TAGS)}. Combinations tried {tried:,}, passed {nf}. Chosen on group A days 1-60 only (win >= 40% and positive expectancy in both 30-day halves).",
          "With this many combinations some will look good by luck, so only the B (new coins) and A days 61-90 (new time) rows count.", "",
          "Order flow: volume spike, absorption. Open interest and funding are not in CoinDCX candles, so they are not in the rules.", ""]
    combo = [[], [], []]
    for n, p in enumerate(top, 1):
        tf, mt, req, ms, sess, x = p
        a, b = select(A, p), select(B, p)
        parts = ([e for e in a if e[0] < B2 - 3 * L.DAY], [e for e in a if e[0] >= B2], b)
        for c, v in zip(combo, parts): c.extend(v)
        Pm += [f"## S{n}: {tf} | at least {mt} concepts | must include {', '.join(req) or 'nothing extra'} | max SL {ms*100:.0f}% | {G.SESS[sess][0]} | target {RRS[x]}R", ""] + HEAD
        Pm += [line("A days 1-60 (chosen here)", parts[0]), line("A days 61-90 (new time)", parts[1]), line("B 90 days (new coins)", b), line("B last 30 days", [e for e in b if e[0] >= B2])] + [""]
    if top:
        for c in combo: c.sort(key=lambda e: e[0])
        Pm += ["## All chosen setups together", ""] + HEAD + [line("A days 1-60", combo[0]), line("A days 61-90", combo[1]), line("B 90 days", combo[2]), line("B last 30 days (the honest month)", [e for e in combo[2] if e[0] >= B2])] + [""]
    else:
        Pm += ["No setup passed the group A filter.", ""]
    Pm += ["## Each concept alone (group B, 90 days, target 1.5R, both sides, 15m + 1h)", ""] + HEAD
    for tg in (None,) + tuple(TAGS):
        tr = []
        for tf in B: tr += select(B, (tf, 1, (), 0.12, 0, 1), BIT[tg] if tg else 0)
        tr.sort(key=lambda e: e[0]); Pm.append(line(tg or "any signal", tr))
    Pm += ["", "## By number of concepts present (group B, 90 days, target 1.5R)", ""] + HEAD
    for mt in (1, 2, 3, 4, 5, 6):
        tr = []
        for tf in B: tr += select(B, (tf, mt, (), 0.12, 0, 1))
        tr.sort(key=lambda e: e[0]); Pm.append(line(f"{mt}+ concepts", tr))
    return "\n".join(Pm) + "\n", (export(raw, B, top) if top else [])


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    if len(raw) < int(os.environ.get("L38_MIN", 150)): raise RuntimeError(f"only {len(raw)} coins")
    txt, trades = run(raw)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/smc_test.md", "w", encoding="utf-8").write(txt)
    json.dump({"made": L.ist(L.NOW), "v": 3, "trades": trades}, open("lab_results/replay_smc.json", "w"), separators=(",", ":"))
    print(txt); print(len(trades), "replay trades")


if __name__ == "__main__":
    main()
