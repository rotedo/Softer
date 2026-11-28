"""SWING test for multi-day pumps (2-10 days, +50% .. +500%). 1-hour candles (made from 5-min candles). Rule = volume spike + 1-day rise + breakout above the 2-day high + not too late,
exit = trailing stop from the peak (wide, so a running pump is held for days). TRAIN set = the coins the user showed (CoinDCX candles); VALIDATION = other CoinDCX coins in groups A,B
(Binance Vision candles); groups C,D stay untouched for the final test. Past only at every alert. Costs: fee 0.1% + slippage 0.1% each side + funding 0.03% per 8h."""
import statistics as st, time, itertools, json
import pump_config as cfg, pump_engine as E, pump_wf as W

GRID = {"VOL": [5, 10], "RISE": [10, 20], "LATE": [30, 60], "TRAIL": [0.12, 0.20]}
KEYS = list(GRID)
FUND, HOLD = 0.0003, 336  # funding per 8h, max hold 14 days (hours)
LATE_MAX = 60  # base filter (the grid goes up to 60)


def agg(c5):
    """5-min candles -> 1-hour candles (only full hours)"""
    out, cur, n = [], None, 0
    for x in c5:
        h = x["t"] // 3600000
        if cur is None or cur["_h"] != h:
            if cur and n >= 12:
                out.append(cur)
            cur, n = {"_h": h, "t": h * 3600000, "o": x["o"], "h": x["h"], "l": x["l"], "c": x["c"], "v": x["v"], "q": x["q"]}, 0
        else:
            cur["h"], cur["l"], cur["c"] = max(cur["h"], x["h"]), min(cur["l"], x["l"]), x["c"]
            cur["v"] += x["v"]
            cur["q"] += x["q"]
        n += 1
    if cur and n >= 12:
        out.append(cur)
    return out


def trade(c, i, T):
    entry = c[i]["c"] * 1.001
    peak, stop, out, k = entry, entry * (1 - T), None, i
    for k in range(i + 1, min(i + 1 + HOLD, len(c))):
        x = c[k]
        if x["l"] <= stop:
            out = min(stop, x["o"])
            break
        peak = max(peak, x["h"])
        stop = max(stop, peak * (1 - T))
    if out is None:
        out = c[k]["c"]
    return ((out * 0.999 / entry - 1 - 0.002 - FUND * (k - i) / 8) * 100, c[k]["t"], (peak / entry - 1) * 100)


def build(sym, c):
    ev, n = [], len(c)
    if n < 400:
        return ev
    for i in range(170, n - 2):
        x = c[i]
        if x["c"] <= x["o"]:
            continue
        avg = sum(y["q"] for y in c[i - 72:i]) / 72
        if avg < 20000 or x["q"] / avg < 5:
            continue
        rise = (x["c"] / c[i - 24]["c"] - 1) * 100
        late = (x["c"] / min(y["l"] for y in c[i - 168:i + 1]) - 1) * 100
        if rise < 10 or late > LATE_MAX or x["c"] <= max(y["h"] for y in c[i - 48:i]):
            continue
        ev.append({"sym": sym, "i": i, "t": x["t"], "volx": x["q"] / avg, "rise": rise, "late": late, "res": {T: trade(c, i, T) for T in GRID["TRAIL"]}})
    return ev


def pick(events, p):
    out, last = [], {}
    for e in events:
        if e["volx"] < p["VOL"] or e["rise"] < p["RISE"] or e["late"] > p["LATE"] or e["i"] - last.get(e["sym"], -10 ** 9) <= 168:
            continue
        last[e["sym"]] = e["i"]
        out.append(e)
    return out


def moves(c, pct=50, window=168):
    old = dict(cfg.PUMP)
    cfg.PUMP.update(pct=pct, window=window, merge_candles=window)
    try:
        return [p for p in E.label_pumps(c) if p["start"] >= 170]
    finally:
        cfg.PUMP.clear()
        cfg.PUMP.update(old)


def day(ms):
    return time.strftime("%m-%d %H:%M", time.gmtime(ms / 1000))


def seq(picks, T):
    by = {}
    for e in picks:
        by.setdefault(e["t"], []).append(e)
    free, out = 0, []
    for t in sorted(by):
        if t < free:
            continue
        e = max(by[t], key=lambda x: x["volx"])
        out.append((e["res"][T][0], T, t))
        free = e["res"][T][1]
    return out


def run(his, uni, folds, notes):
    L = ["SWING test: 1h candles. TRAIN = your coins (" + ", ".join(f"{s}:{len(c)}h" for s, c in his.items()) + ")",
         f"VALIDATION = other CoinDCX coins: groups A and B only ({sum(1 for s in uni if folds[s] == 'A')} + {sum(1 for s in uni if folds[s] == 'B')} coins). C and D NOT used."] + notes
    ev_h = [e for s, c in his.items() for e in build(s, c)]
    ev = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
    days_u = max((len(c) for c in uni.values()), default=0) / 24
    L += ["", f"rule parts: VOL = this hour's volume >= VOL x average of previous 3 days; RISE = price up >= RISE% in 24h; LATE = price at most LATE% above the 7-day low; always: close above the 2-day high.",
          "exit TRAIL = sell when price falls TRAIL (12% or 20%) from the highest point since entry (and the same distance below entry at the start). Max hold 14 days.", "",
          "STEP 1: all 16 settings (no hiding). train = your coins; A and B = untouched coins. avg% is per trade after costs; RR = average win / average loss; trades/month are for the whole group.",
          "setting                          | YOUR COINS: moves caught  trades win%  avg%   RR | group A: trades win%  avg%   PF   RR | group B: trades win%  avg%   PF   RR"]
    mv = {s: moves(c) for s, c in his.items()}
    nmv = sum(len(v) for v in mv.values())
    table = []
    for v in itertools.product(*GRID.values()):
        p = dict(zip(KEYS, v))
        T = p["TRAIL"]
        ph = pick(ev_h, p)
        rh = [e["res"][T][0] for e in ph]
        got = 0
        for s, ms in mv.items():
            al = [e["i"] for e in ph if e["sym"] == s]
            got += sum(1 for m in ms if any(m["start"] - 6 <= i <= m["peak"] for i in al))
        cols = []
        for f in "AB":
            r = [e["res"][T][0] for e in pick(ev[f], p)]
            w = [x for x in r if x > 0]
            l = [-x for x in r if x <= 0]
            cols.append(f"{len(r):6} {100 * len(w) // max(1, len(r)):4}% {st.mean(r) if r else 0:+6.2f} {sum(w) / sum(l) if l else 99:5.2f} {st.mean(w) / st.mean(l) if w and l else 0:4.1f}")
        w = [x for x in rh if x > 0]
        l = [-x for x in rh if x <= 0]
        lab = f"VOL{p['VOL']:>3} RISE{p['RISE']:>3} LATE{p['LATE']:>3} TRAIL{int(T * 100):>3}%"
        L.append(f"{lab:32} | {got:>8}/{nmv:<3} {len(rh):9} {100 * len(w) // max(1, len(rh)):4}% {st.mean(rh) if rh else 0:+6.2f} {st.mean(w) / st.mean(l) if w and l else 0:4.1f} | {cols[0]} | {cols[1]}")
        table.append((got, st.mean(rh) if rh else -99, p))
    best = max(table, key=lambda x: (x[0] >= nmv * 0.5, x[1]))
    p = best[2]
    T = p["TRAIL"]
    L += ["", f"STEP 2: details for the setting with the best result on YOUR coins: {p}", "your big moves found by the label (+50% within 7 days) and what the rule did:"]
    ph = pick(ev_h, p)
    for s, ms in mv.items():
        c = his[s]
        for m in ms:
            a = next((e for e in ph if e["sym"] == s and m["start"] - 6 <= e["i"] <= m["peak"]), None)
            head = f"  {s:7} {day(c[m['start']]['t'])} -> {day(c[m['peak']]['t'])} +{m['gain']:.0f}%: "
            L.append(head + (f"CAUGHT at {day(c[a['i']]['t'])} (already +{(c[a['i']]['c'] / c[m['start']]['l'] - 1) * 100:.0f}%), trade result {a['res'][T][0]:+.1f}%, price went up to +{a['res'][T][2]:.0f}% after entry" if a else "MISSED"))
    L.append(f"  alerts on your coins that were NOT inside a big move (false): {sum(1 for e in ph if not any(m['start'] - 6 <= e['i'] <= m['peak'] for m in mv[e['sym']]))} of {len(ph)}")
    both = pick(ev["A"], p) + pick(ev["B"], p)
    tr = seq(both, T)
    L += ["", f"STEP 3: Rs400 on groups A+B ({days_u:.0f} days, {len(tr)} trades, one at a time, strongest volume if several fire together). Swing stop is wide ({int(T * 100)}%), so 5x+ leverage is not possible without liquidation; position = min(lev x capital, risk x capital / stop)."] + W.cap_table(tr)
    return "\n".join(L)
