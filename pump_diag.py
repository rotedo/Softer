"""DIAG: why do alerts lose, and which entry / exit / filter is least bad? Real data (run by the lab). Everything a filter uses is the PAST at the alert candle;
the future path is used only to score the trade afterwards. Results in % of the traded amount (net of fee+slippage), so they do not depend on capital."""
import random, statistics as st, time
import pump_config as cfg, pump_engine as E, pump_strategies as S

COST = 0.004  # round trip: fee 0.1% + slippage 0.1% each side
HOLD = 72  # 6h
EXITS = {  # name: (stop, take-profit or None, trail_after, trail)
    "stop3 tp10": (0.03, 0.10, None, None), "stop5 tp10": (0.05, 0.10, None, None), "stop5 none": (0.05, None, None, None),
    "stop5 trail5@5": (0.05, None, 0.05, 0.05), "stop3 trail3@3": (0.03, None, 0.03, 0.03), "stop2 trail3@3": (0.02, None, 0.03, 0.03)}
HR = lambda ms: time.gmtime(ms / 1000).tm_hour


def features(c, i, lb):
    w = c[max(0, i + 1 - lb):i + 1]
    last = w[-1]
    avg = sum(x["q"] for x in w[-49:-1]) / 48 if len(w) >= 50 else 0
    low36 = min(x["l"] for x in w[-36:])
    hi288 = max(x["h"] for x in w[-288:])
    rng = last["h"] - last["l"]
    return {"strength": S.strength(w), "volx": last["q"] / avg if avg > 0 else 0, "run36": (last["c"] / low36 - 1) * 100,
            "ret12": (last["c"] / w[-13]["c"] - 1) * 100 if len(w) > 13 else 0, "ret48": (last["c"] / w[-49]["c"] - 1) * 100 if len(w) > 49 else 0,
            "below24hHigh": (1 - last["c"] / hi288) * 100, "usd24h": sum(x["q"] for x in w[-288:]) / 1e6,
            "wick": (last["h"] - last["c"]) / rng if rng > 0 else 0, "hour": HR(last["t"])}


def path(c, i, entry_mode):
    """-> (entry price, index where the trade starts) or None if a pullback entry never fills"""
    base = c[i]["c"]
    if entry_mode == "close":
        return base * 1.001, i
    lim = base * 0.98  # buy limit 2% under the alert price, valid for 6 candles; cancelled if price runs +8% first
    for j in range(i + 1, min(i + 7, len(c))):
        if c[j]["l"] <= lim:
            return lim, j
        if c[j]["h"] >= base * 1.08:
            return None
    return None


def exit_trade(c, j, entry, rule):
    stop, tp, ta, tr = rule
    sp, peak = entry * (1 - stop), entry
    tp_px = entry * (1 + tp) if tp else None
    best = 0.0
    out, k = None, j
    for k in range(j + 1, min(j + 1 + HOLD, len(c))):
        x = c[k]
        if x["l"] <= sp:  # stop first (pessimistic)
            out = sp
            break
        if tp_px and x["h"] >= tp_px:
            out = tp_px
            break
        peak = max(peak, x["h"])
        best = max(best, peak / entry - 1)
        if ta and best >= ta:
            sp = max(sp, peak * (1 - tr))
    if out is None:
        out = c[k]["c"]
    return (out * 0.999 / entry - 1 - COST), best, k


def trades_for(coins, events, entry_mode, rule):
    res = []
    for t, sym, i, f in events:
        c = coins[sym]
        if i + 2 >= len(c):
            continue
        p = path(c, i, entry_mode)
        if not p:
            continue
        r, best, k = exit_trade(c, p[1], p[0], rule)
        res.append((t, sym, r * 100, best * 100, f))
    return res


def summ(tr):
    if not tr:
        return "no trades"
    r = [x[2] for x in tr]
    w, l = sum(v for v in r if v > 0), -sum(v for v in r if v < 0)
    ls = m = 0
    for v in r:
        ls = ls + 1 if v <= 0 else 0
        m = max(m, ls)
    return f"n={len(r):4} win={100 * sum(v > 0 for v in r) / len(r):3.0f}% avg={st.mean(r):+6.2f}% median={st.median(r):+6.2f}% PF={w / l if l else 99:4.2f} worst-lose-streak={m}"


def collect(coins):
    lb, events = int(cfg.EVAL["lookback"]), []
    for sym, c in coins.items():
        for i in E.alerts_for(c).get("combined", []):
            if i + 2 < len(c):
                events.append((c[i]["t"], sym, i, features(c, i, lb)))
    events.sort(key=lambda e: e[0])
    return events


def bootstrap(r, cap0=400.0, n=60, risk=0.05, stop=0.05, lev=5.0, runs=2000, seed=1):
    """draw n trades at random (with replacement) from the real trade results r (% per trade); capital path; -> (median final, % runs ending below 200, % runs ending below 400, median worst lose streak)"""
    rnd, fin, ls = random.Random(seed), [], []
    for _ in range(runs):
        cap, m, s = cap0, 0, 0
        for _ in range(n):
            notional = min(lev * cap, risk * cap / stop)
            p = notional * rnd.choice(r) / 100
            cap += p
            s = s + 1 if p <= 0 else 0
            m = max(m, s)
            if cap <= 0:
                cap = 0
                break
        fin.append(cap)
        ls.append(m)
    fin.sort()
    return round(fin[len(fin) // 2]), round(100 * sum(x < 200 for x in fin) / runs), round(100 * sum(x < cap0 for x in fin) / runs), sorted(ls)[len(ls) // 2]


def report(coins, events, split_t, tag, days=30):
    L = [f"===== {tag}: {len(events)} alerts (NO selector: every alert; {len(events) / max(1, days):.1f}/day) ====="]
    tr0 = trades_for(coins, events, "close", EXITS["stop5 none"])
    L += ["", "1) WHY STOPS HIT: what price did in the first hours after the alert (entry at alert close)"]
    mae = lambda c, i, n: (min(x["l"] for x in c[i + 1:i + 1 + n]) / c[i]["c"] - 1) * 100
    for n, lab in ((3, "15 min"), (12, "1 h"), (72, "6 h")):
        m = [mae(coins[s], i, n) for _, s, i, _ in events]
        L.append(f"   worst dip within {lab}: below -1%: {100 * sum(x <= -1 for x in m) / len(m):.0f}%  -2%: {100 * sum(x <= -2 for x in m) / len(m):.0f}%  -3%: {100 * sum(x <= -3 for x in m) / len(m):.0f}%  -5%: {100 * sum(x <= -5 for x in m) / len(m):.0f}%  (median {st.median(m):.1f}%)")
    fut = [(max(x["h"] for x in coins[s][i + 1:i + 73]) / coins[s][i]["c"] - 1) * 100 for _, s, i, _ in events]
    L.append(f"   best rise within 6h: >=3%: {100 * sum(x >= 3 for x in fut) / len(fut):.0f}%  >=5%: {100 * sum(x >= 5 for x in fut) / len(fut):.0f}%  >=10%: {100 * sum(x >= 10 for x in fut) / len(fut):.0f}%  >=20%: {100 * sum(x >= 20 for x in fut) / len(fut):.0f}%")
    tr3 = trades_for(coins, events, "close", EXITS["stop3 tp10"])
    lost = [x for x in tr3 if x[2] <= 0]
    never = sum(x[3] < 1 for x in lost)
    fade = sum(1 <= x[3] < 5 for x in lost)
    gave = sum(x[3] >= 5 for x in lost)
    L.append(f"   with stop 3% / tp 10%: {len(lost)} of {len(tr3)} trades lose. Of those: never went +1% = {never} ({100 * never / max(1, len(lost)):.0f}%, wrong from the start), went +1..5% then fell = {fade}, went +5% or more then fell back = {gave}")
    L += ["", "2) EXIT RULES x ENTRY (all alerts, % of traded amount, after 0.4% costs). Entry 'close' = buy at alert; 'pullback' = limit 2% lower, only if filled within 30 min"]
    for em in ("close", "pullback"):
        for name, rule in EXITS.items():
            tr = trades_for(coins, events, "close" if em == "close" else "pb2", rule)
            a = [x for x in tr if x[0] < split_t]
            b = [x for x in tr if x[0] >= split_t]
            L.append(f"   {em:8} {name:15} ALL {summ(tr)}")
            L.append(f"   {'':8} {'':15} first part: {summ(a)}")
            L.append(f"   {'':8} {'':15} last part : {summ(b)}")
    L += ["", "3) WHAT SEPARATES WINNERS FROM LOSERS (exit 'stop5 trail5@5', entry close). avg% per bucket, first part | last part. A feature is only believable if both parts agree."]
    tr = trades_for(coins, events, "close", EXITS["stop5 trail5@5"])
    cuts = {"strength": [3, 5, 8, 12], "volx": [3, 5, 10, 20], "run36": [2, 5, 8, 12], "ret12": [1, 3, 6, 10], "ret48": [0, 3, 8, 15], "below24hHigh": [2, 5, 10, 20],
            "usd24h": [5, 20, 60, 200], "wick": [0.1, 0.25, 0.4, 0.5], "hour": [6, 12, 18]}
    for k, cs in cuts.items():
        L.append(f"   {k}:")
        edges = [-1e9] + cs + [1e9]
        for lo, hi in zip(edges, edges[1:]):
            part = lambda sel: [x[2] for x in tr if lo <= x[4][k] < hi and sel(x[0])]
            a, b = part(lambda t: t < split_t), part(lambda t: t >= split_t)
            f = lambda r: f"n={len(r):3} avg={st.mean(r):+6.2f}% win={100 * sum(v > 0 for v in r) / len(r):3.0f}%" if r else "n=  0"
            lab = (f"<{hi:g}" if lo < -1e8 else f">={lo:g}" if hi > 1e8 else f"{lo:g}..{hi:g}")
            L.append(f"      {lab:>10}: {f(a)} | {f(b)}")
    L += ["", "4) ONE-FILTER RULES that keep the alert only if the feature is on the good side (stop5 trail5@5). Needs avg>0 in BOTH parts and n>=15 in each to count as 'HOLDS'"]
    found = 0
    for k, cs in cuts.items():
        for c_ in cs:
            for side in (">=", "<"):
                sel = [x for x in tr if (x[4][k] >= c_ if side == ">=" else x[4][k] < c_)]
                a = [x[2] for x in sel if x[0] < split_t]
                b = [x[2] for x in sel if x[0] >= split_t]
                ok = len(a) >= 15 and len(b) >= 15 and st.mean(a) > 0 and st.mean(b) > 0
                found += ok
                if ok:
                    L.append(f"   HOLDS {k} {side} {c_:g}: first n={len(a)} avg={st.mean(a):+.2f}% | last n={len(b)} avg={st.mean(b):+.2f}%")
    L.append(f"   ({found} rules hold. If 0, no single feature makes these alerts profitable; with ~{len(cuts) * 5 * 2} rules tried, 1-3 holding by luck is normal)")
    return L, tr


def run(coins, job):
    out, days = [], max(len(c) for c in coins.values()) / 288
    t_all = sorted(c[0]["t"] for c in coins.values())
    t_end = max(c[-1]["t"] for c in coins.values())
    split_t = t_end - int(job.get("test_days", 10)) * 86400000
    for cand in job["candidates"]:
        cfg.reset()
        err = cfg.apply(job.get("settings", {})) or cfg.apply(cand.get("settings", {}))
        if err:
            raise ValueError("; ".join(err))
        cfg.SELECT["enabled"] = False
        ev = collect(coins)
        L, tr = report(coins, ev, split_t, cand["tag"] + f" (days={days:.0f}, last {job.get('test_days', 10)} days = 'last part')", days)
        out += L
        out += ["", "5) YOUR Rs400: bootstrap = draw 60 trades at random from the real results above (stop5 trail5@5), risk per trade = share of capital lost if stopped",
                "   risk/trade  lev | median end | chance end<Rs200 | chance end<Rs400 | median worst lose streak"]
        r = [x[2] for x in tr] or [0.0]
        for risk in (0.02, 0.05, 0.10, 0.25):
            for lev in (1, 2, 5):
                m, p200, p400, ls = bootstrap(r, risk=risk, lev=lev)
                out.append(f"   {int(risk * 100):>7}%  {lev:>4}x | {m:>9} | {p200:>13}% | {p400:>13}% | {ls:>5}")
        out.append("   (stop 5%: risk 5% => position = the whole capital at 1x; leverage only raises position if risk/stop > 1)")
    return "\n".join(out)
