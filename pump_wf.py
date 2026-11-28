"""WALK-FORWARD BY COIN GROUPS (no overfitting). Coins are split (fixed pseudo-random order) into 4 groups A,B,C,D (25% each).
 stage "discover": search rules ONLY on group A (rule family = pre-pump pattern: volume spike, trades spike, price starting up, not late, open interest, breakout),
                   pick the best by a SMOOTHED score (neighbour settings must also work = plateau), then test them UNCHANGED on group B. C and D are never touched.
 stage "final":    one frozen rule (job["rule"]) is run on C+D (the untouched 50%) and capital Rs400 is simulated. Run it once.
Everything a rule uses is the past at the alert candle. Results are % of the traded amount after 0.4% costs (fee+slippage)."""
import hashlib, statistics as st, time
import pump_config as cfg, pump_engine as E, pump_strategies as S, pump_diag as D

GRID = {"V": [5, 10, 20], "T": [0, 3, 5], "R": [0, 3, 6], "RUN": [8, 15, 30], "OI": ["any", "fall", "rise"], "BRK": [0, 1], "EXIT": ["stop3 trail3@3", "stop5 trail5@5", "stop5 none"]}
KEYS = list(GRID)
HELP = {"V": "volume of this 5-min candle >= V x average of previous 4h", "T": "number of trades >= T x average (0 = off)", "R": "price rise in last 1h >= R %",
        "RUN": "not late: price at most RUN % above the 3h low", "OI": "open interest in 1h: any / fall (<=0) / rise (>=2%)", "BRK": "close above the highest high of last 2h (1 = required)",
        "EXIT": "how the trade is closed (stop %, trailing)"}


def fold_map(coins):
    order = sorted(coins, key=lambda s: hashlib.md5(s.encode()).hexdigest())
    return {s: "ABCD"[min(3, k * 4 // max(1, len(order)))] for k, s in enumerate(order)}


def build(sym, c):
    """candidate candles (green, volume >= 5x, not thin, not far from the low) with every feature + the result of each exit rule if bought at the alert close"""
    n, out = len(c), []
    if n < 400:
        return out
    pq, pn = [0.0], [0.0]
    for x in c:
        pq.append(pq[-1] + x["q"])
        pn.append(pn[-1] + (x.get("n") or 0))
    for i in range(60, n - 2):
        x = c[i]
        if x["c"] <= x["o"]:
            continue
        avg = (pq[i] - pq[i - 48]) / 48
        if avg <= 0 or x["q"] / avg < 5 or (pq[i + 1] - pq[i - 2]) / 3 < 3000:
            continue
        rng = x["h"] - x["l"]
        if rng > 0 and (x["h"] - x["c"]) / rng > 0.6:
            continue
        run = (x["c"] / min(y["l"] for y in c[i - 35:i + 1]) - 1) * 100
        if run > 30:
            continue
        avgn = (pn[i] - pn[i - 48]) / 48
        oi = (x["oi"] / c[i - 12]["oi"] - 1) * 100 if x.get("oi") and c[i - 12].get("oi") else None
        e = {"sym": sym, "i": i, "t": x["t"], "volx": x["q"] / avg, "trx": (x.get("n") or 0) / avgn if avgn > 0 else 0, "ret12": (x["c"] / c[i - 12]["c"] - 1) * 100,
             "run": run, "oi": oi, "brk": x["c"] > max(y["h"] for y in c[i - 24:i]), "str": S.strength(c[i - 51:i + 1]), "res": {}}
        for name in {k for k in GRID["EXIT"]}:
            r, best, k = D.exit_trade(c, i, x["c"] * 1.001, D.EXITS[name])
            e["res"][name] = (r * 100, c[k]["t"], best * 100)
        out.append(e)
    return out


def pick(events, p):
    out, last = [], {}
    for e in events:
        if e["volx"] < p["V"] or e["trx"] < p["T"] or e["ret12"] < p["R"] or e["run"] > p["RUN"]:
            continue
        if p["OI"] == "fall" and not (e["oi"] is not None and e["oi"] <= 0):
            continue
        if p["OI"] == "rise" and not (e["oi"] is not None and e["oi"] >= 2):
            continue
        if p["BRK"] and not e["brk"]:
            continue
        if e["i"] - last.get(e["sym"], -10 ** 9) <= 288:
            continue
        last[e["sym"]] = e["i"]
        out.append(e)
    return out


def rets(picks, ex):
    return [e["res"][ex][0] for e in picks]


def score(picks, ex, nmin):
    r = rets(picks, ex)
    if len(r) < nmin:
        return None
    return st.mean(r) - 0.5 * st.pstdev(r) / len(r) ** 0.5


def fmt(r):
    if not r:
        return "n=0"
    w = [x for x in r if x > 0]
    l = [-x for x in r if x <= 0]
    rr = (st.mean(w) / st.mean(l)) if w and l else 0
    ls = m = 0
    for x in r:
        ls = ls + 1 if x <= 0 else 0
        m = max(m, ls)
    return (f"n={len(r):3} win={100 * len(w) / len(r):3.0f}% avg={st.mean(r):+6.2f}% PF={sum(w) / sum(l) if l else 99:4.2f} "
            f"reward/risk={rr:4.1f} (win needed {100 / (1 + rr) if rr else 100:3.0f}%) worst-lose-streak={m}")


def caught(coins, picks, syms):
    """of the real pumps (+30%, one per coin-day) in these coins: how many had an alert before/during, and how many early (already <=10% up)"""
    by = {}
    for e in picks:
        by.setdefault(e["sym"], []).append(e["i"])
    tot = got = early = big = bigcaught = 0
    for s in syms:
        c = coins[s]
        for p in (p for p in E.label_pumps(c) if p["start"] >= E.WARMUP):
            tot += 1
            a = next((i for i in by.get(s, []) if p["start"] - 6 <= i <= p["peak"]), None)
            if p["gain"] >= 100:
                big += 1
                bigcaught += a is not None
            if a is not None:
                got += 1
                early += (c[a]["c"] / c[p["start"]]["l"] - 1) * 100 <= 10
    return f"pumps(+{cfg.PUMP['pct']}%) in these coins {tot}, caught {got} (early<=10% up: {early}); big +100% pumps {big}, caught {bigcaught}"


def seq(picks, ex, cap0=400.0):
    """chronological, ONE trade at a time over all coins of the group; if several coins fire in the same candle only the strongest is taken. -> list of (ret%, stop)"""
    stop = D.EXITS[ex][0]
    by_t = {}
    for e in picks:
        by_t.setdefault(e["t"], []).append(e)
    free, out = 0, []
    for t in sorted(by_t):
        if t < free:
            continue
        e = max(by_t[t], key=lambda x: x["str"])
        out.append((e["res"][ex][0], stop, t))
        free = e["res"][ex][1]
    return out


def cap_table(tr, cap0=400.0):
    L = ["      risk/trade  lev | trades win% | end Rs  return%  max-drawdown%  worst-lose-streak"]
    for risk in (0.05, 0.10, 0.25, 1.0):
        for lev in (1, 2, 3, 5, 10):
            cap, peak, mdd, ls, m, w = cap0, cap0, 0.0, 0, 0, 0
            for r, stop, _ in tr:
                p = min(lev * cap, risk * cap / stop) * r / 100
                cap += p
                w += p > 0
                ls = ls + 1 if p <= 0 else 0
                m = max(m, ls)
                peak = max(peak, cap)
                mdd = max(mdd, (peak - cap) / peak)
                if cap <= 1:
                    cap = 0
                    break
            L.append(f"      {int(risk * 100):>6}%  {lev:>5}x | {len(tr):>5} {100 * w // max(1, len(tr)):>4} | {cap:>6.0f} {100 * (cap / cap0 - 1):>7.0f} {100 * mdd:>10.0f}      {m}")
    return L


def report(name, p, ev, coins, folds, which, mid_t):
    L = [f"  {name}: " + " ".join(f"{k}={p[k]}" for k in KEYS)]
    for f in which:
        syms = [s for s in coins if folds[s] in f]
        pk = pick([e for e in ev if folds[e["sym"]] in f], p)
        r = rets(pk, p["EXIT"])
        L.append(f"    group {f}: {fmt(r)}")
        if len(f) > 0 and pk:
            a = [e["res"][p["EXIT"]][0] for e in pk if e["t"] < mid_t]
            b = [e["res"][p["EXIT"]][0] for e in pk if e["t"] >= mid_t]
            L.append(f"        first half of period: {fmt(a)}")
            L.append(f"        second half         : {fmt(b)}")
        L.append(f"        {caught(coins, pk, syms)}")
    return L


def run(coins, job):
    stage = job.get("stage", "discover")
    folds = job.get("fold_of") or fold_map(coins)
    need = "AB" if stage == "discover" else "ABCD"
    ev = [e for s, c in coins.items() if folds.get(s) in need for e in build(s, c)]
    ev.sort(key=lambda e: e["t"])
    t_lo, t_hi = min(c[0]["t"] for c in coins.values()), max(c[-1]["t"] for c in coins.values())
    mid, days = (t_lo + t_hi) // 2, (t_hi - t_lo) / 86400000
    L = [f"WALK-FORWARD by coin groups, stage={stage}. {len(coins)} coins -> " + ", ".join(f"{f}:{sum(1 for s in coins if folds[s] == f)}" for f in "ABCD") + f"; {days:.0f} days; {len(ev)} candidate candles (volume>=5x, green, not thin)",
         "rule parts: " + "; ".join(f"{k} = {v}" for k, v in HELP.items()), ""]
    if stage == "final":
        p = job["rule"]
        L.append("FROZEN RULE (chosen earlier on A, validated on B; C and D never used before this run)")
        L += report("rule", p, ev, coins, folds, ["A", "B", "CD"], mid)
        pk = pick([e for e in ev if folds[e["sym"]] in "CD"], p)
        tr = seq(pk, p["EXIT"])
        L += ["", f"Rs400 on C+D (50% of coins), one trade at a time, strongest coin if several fire together; {len(tr)} trades in {days:.0f} days:"] + cap_table(tr)
        return "\n".join(L)
    nmin, need_nb = int(job.get("nmin", 25)), job.get("neighbor_need", 0.5)
    evA = [e for e in ev if folds[e["sym"]] == "A"]
    combos = [dict(zip(KEYS, v)) for v in __import__("itertools").product(*GRID.values())]
    sc = {}
    for p in combos:
        sc[tuple(p[k] for k in KEYS)] = score(pick(evA, p), p["EXIT"], nmin)
    valid = sum(v is not None for v in sc.values())
    L.append(f"STEP 1: {len(combos)} rule settings tried on group A only; {valid} had at least {nmin} trades.")
    ranked = []
    for key, s in sc.items():
        if s is None or s <= 0:
            continue
        nb = []
        for k_i, k in enumerate(KEYS):
            vals = GRID[k]
            j = vals.index(key[k_i])
            for jj in (j - 1, j + 1):
                if 0 <= jj < len(vals):
                    nb.append(sc.get(key[:k_i] + (vals[jj],) + key[k_i + 1:]))
        ok = [x for x in nb if x is not None]
        if len(ok) < need_nb * len(nb):
            continue
        ranked.append((sum(ok + [s]) / (len(ok) + 1), key))
    ranked.sort(reverse=True)
    L.append(f"STEP 2: smoothed score = average of the setting and its one-step neighbours (a plateau, not a lucky spike). {len(ranked)} settings have a positive score on A and enough working neighbours.")
    if not ranked:
        L.append("NOTHING works on group A: no rule family member has positive expectancy. Do not go to B. Change the rule family.")
        return "\n".join(L)
    L += ["", "STEP 3: the best 5 on A, then the SAME settings on B (never changed after seeing B). Good = B also positive with decent win% and reward/risk."]
    for k, (s, key) in enumerate(ranked[:5], 1):
        L += report(f"#{k} smoothed score {s:+.2f}", dict(zip(KEYS, key)), ev, coins, folds, ["A", "B"], mid)
    top = dict(zip(KEYS, ranked[0][1]))
    pk = pick([e for e in ev if folds[e["sym"]] == "B"], top)
    tr = seq(pk, top["EXIT"])
    L += ["", f"Rs400 on group B with rule #1 ({len(tr)} trades, one at a time; group B is only 25% of coins so a real run has more chances):"] + cap_table(tr)
    return "\n".join(L)
