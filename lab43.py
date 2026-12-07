"""Daily 2-trade test, last 30 days, point in time (GitHub Actions: lab43.yml).
For every day and 8 times of day (IST hh:45) take the setups that closed on the last 1h candle (signals use only data before that moment), rank by number of concepts
(24 price-action / smart-money concepts, lab38), take the top 2 coins, long or short. Control: 2 random setups from the same list.
SL = zone stop (max 5%), TP = 3x SL distance, SL moves to cost when 25% of the TP distance is covered, max hold 48h, fee 0.08% + slippage 0.10% per side.
Hours are compared on days 1-15 and then judged on days 16-30. -> lab_results/daily_test.md, daily_trades.md"""
import os, random, datetime as dt
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L, lab32 as M32, lab34 as P, lab38 as Q

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
HRS = (1, 4, 7, 10, 13, 16, 19, 22)
HOLDB = 576


def sigs(a):
    s, rows = a
    T = np.array([r["t"] for r in rows], dtype=np.int64)
    H, Lo, O, C = (np.array([r[k] for r in rows]) for k in "hloc")
    b = P.bars(rows, L.TFS["1h"])
    if len(b) < 400: return s, []
    o, h, l, c, q, idx = (np.array(x) for x in zip(*b)); idx = idx.astype(int)
    tm = np.array([T[i] for i in idx], dtype=np.int64)
    out = []
    for side, d, arr in (("LONG", 1, (o, h, l, c)), ("SHORT", -1, (-o, -l, -h, -c))):
        for bi, stop, tags, marks in Q.longs(*arr, q, idx, tm):
            stop *= d; i = int(idx[bi]); e = C[i] * (1 + d * L.SLIP); risk = d * (e - stop) / e
            if not 0.01 <= risk <= 0.05: continue
            rng = (h[max(0, bi - 23):bi + 1].max() - l[max(0, bi - 23):bi + 1].min()) / c[bi]
            out.append((int(T[i]) + L.STEP, s, side, e, stop, risk, len(tags), float(rng), i, sorted(tags, key=Q.TAGS.index)))
    return s, out


def sim(rows_arr, i, side, e, stop, risk):
    H, Lo, O, C = rows_arr
    d = 1 if side == "LONG" else -1
    tp = e + d * 3 * risk * e
    sl, be = stop, False
    lo, hi = i + 1, min(len(C), i + 1 + HOLDB)
    for k in range(lo, hi):
        if (d == 1 and Lo[k] <= sl) or (d == -1 and H[k] >= sl):
            x = min(sl, O[k]) if d == 1 else max(sl, O[k]); how = "be" if be else "sl"; break
        if (d == 1 and H[k] >= tp) or (d == -1 and Lo[k] <= tp): x, how = tp, "tp"; break
        if not be and ((d == 1 and H[k] >= e + 0.25 * (tp - e)) or (d == -1 and Lo[k] <= e - 0.25 * (e - tp))): be = True; sl = e * (1 + d * 0.0036)
    else:
        k = hi - 1; x, how = C[k], "time"
    x *= 1 - d * L.SLIP
    r = (d * (x / e - 1) - 2 * L.FEE) / risk
    return max(-1.2, r), how, (k - i) * 5


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    raw = {s: r for s, r in raw.items() if s not in L.MAJ}
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(sigs, list(raw.items())))
    arrs = {s: tuple(np.array([r[k] for r in rows]) for k in "hloc") for s, rows in raw.items()}
    allsig = sorted((x for v in res.values() for x in v), key=lambda x: x[0])
    st = [x[0] for x in allsig]
    import bisect
    end = L.NOW - 2 * 86400000
    day0 = (dt.datetime.fromtimestamp((end - 30 * 86400000) / 1000, IST).replace(hour=0, minute=0, second=0, microsecond=0))
    random.seed(5)
    rec = {h: {"rank": [], "rand": []} for h in HRS}
    log = []
    for dd in range(30):
        for h in HRS:
            cut = int((day0 + dt.timedelta(days=dd, hours=h, minutes=45)).timestamp() * 1000)
            if cut + 2 * 86400000 > L.NOW: continue
            a, b = bisect.bisect_right(st, cut - 3600000), bisect.bisect_right(st, cut)
            cand = allsig[a:b]
            if not cand: continue
            for name, order in (("rank", sorted(cand, key=lambda x: (-x[6], -x[7]))), ("rand", random.sample(cand, len(cand)))):
                used, n = set(), 0
                for x in order:
                    if x[1] in used: continue
                    used.add(x[1]); n += 1
                    r, how, mins = sim(arrs[x[1]], x[8], x[2], x[3], x[4], x[5])
                    rec[h][name].append((dd, r, how))
                    if name == "rank": log.append((dd, h, x, r, how, mins))
                    if n == 2: break
    def row(lst):
        if not lst: return "| 0 | - | - | - |"
        tp = sum(1 for _, r, w in lst if w == "tp"); be = sum(1 for _, r, w in lst if w == "be"); sl = sum(1 for _, r, w in lst if w == "sl")
        return f"| {len(lst)} | {tp} / {be} / {sl} | {sum(r for _, r, w in lst)/len(lst):+.2f} | {sum(r for _, r, w in lst)*200:+.0f} |"
    HD = "| Trades | TP / cost / SL | Avg R | Rs at Rs200 risk |"
    P_ = ["# DAILY 2-TRADE TEST (last 30 days, point in time)", "", f"Cut-offs every day at {', '.join(f'{h:02d}:45' for h in HRS)} IST. Top 2 coins by number of concepts (1h chart), SL max 5%, TP 3x SL, SL to cost after 25% of TP, max 48h, fees + slippage included. Funding ignored.", "",
          "## Which time of day works (ranked picks)", "", "| Time (IST) | Days 1-15 " + HD[1:] + " | Days 16-30 " + HD[1:], "|---|---|---|---|---|---|---|---|---|"]
    for h in HRS:
        a = [t for t in rec[h]["rank"] if t[0] < 15]; b = [t for t in rec[h]["rank"] if t[0] >= 15]
        P_.append(f"| {h:02d}:45 {row(a)} {row(b)}")
    P_ += ["", "## All times together", "", "| Method " + HD[1:], "|---|---|---|---|---|"]
    P_.append("| Ranked top 2 " + row([t for h in HRS for t in rec[h]["rank"]]))
    P_.append("| Random 2 (control) " + row([t for h in HRS for t in rec[h]["rand"]]))
    best = max(HRS, key=lambda h: sum(r for d, r, w in rec[h]["rank"] if d < 15))
    P_ += ["", f"Best hour on days 1-15: {best:02d}:45 IST. Its days 16-30 result (the honest one):", "", "| Method " + HD[1:], "|---|---|---|---|---|", "| Ranked, days 16-30 " + row([t for t in rec[best]["rank"] if t[0] >= 15]), "| Random, days 16-30 " + row([t for t in rec[best]["rand"] if t[0] >= 15])]
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/daily_test.md", "w", encoding="utf-8").write("\n".join(P_) + "\n")
    D = ["| Day | Time | Coin | Side | Entry | SL | Concepts | Result R | How | Hours held |", "|---|---|---|---|---|---|---|---|---|---|"]
    for dd, h, x, r, how, mins in log:
        if h == best: D.append(f"| {(day0 + dt.timedelta(days=dd)).strftime('%d-%b')} | {h:02d}:45 | {x[1]} | {x[2]} | {x[3]:.6g} | {x[4]:.6g} | {x[6]} | {r:+.2f} | {how} | {mins/60:.0f} |")
    open("lab_results/daily_trades.md", "w", encoding="utf-8").write("\n".join(D) + "\n")
    print("\n".join(P_))


if __name__ == "__main__":
    main()
