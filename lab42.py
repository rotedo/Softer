"""Point-in-time trade finder: using ONLY data up to a cut-off time, list the best 1h price-action setups (max SL 5%, TP 15% = 1:3 or better). No future data is used.
Cut-offs (IST): 05-Nov-2026 07:15 and 05-Dec-2026 07:15. -> lab_results/pit.md"""
import os, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import lab30 as L, lab32 as M32, lab34 as P, lab38 as Q

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
CUTS = [dt.datetime(2026, 11, 5, 7, 15, tzinfo=IST), dt.datetime(2026, 12, 5, 7, 15, tzinfo=IST)]


def find(raw, cut_ms):
    out = []
    for s, rows in raw.items():
        r = [x for x in rows if x["t"] + L.STEP <= cut_ms]
        if len(r) < 3000: continue
        T = [x["t"] for x in r]
        b = P.bars(r, L.TFS["1h"])
        if len(b) < 400: continue
        o, h, l, c, q, idx = (np.array(x) for x in zip(*b)); idx = idx.astype(int)
        tm = np.array([T[i] for i in idx], dtype=np.int64)
        rng = (h[-24:].max() - l[-24:].min()) / c[-1]
        for side, d, arr in (("LONG", 1, (o, h, l, c)), ("SHORT", -1, (-o, -l, -h, -c))):
            for bi, stop, tags, marks in Q.longs(*arr, q, idx, tm):
                if bi < len(c) - 3: continue                       # signal on the last 3 closed 1h bars only
                stop *= d
                e = c[bi] * (1 + d * L.SLIP)
                risk = d * (e - stop) / e
                if not 0.01 <= risk <= 0.05: continue
                tpd = max(0.15, 3 * risk)
                out.append(dict(sym=s, side=side, bar_close=L.ist(int(tm[bi]) + 3600000), entry=e, stop=stop, tp=e * (1 + d * tpd), risk=risk, tpd=tpd, tags=sorted(tags, key=Q.TAGS.index), n=len(tags), rng=rng,
                                ago=len(c) - 1 - bi))
    out.sort(key=lambda x: (-x["n"], -x["rng"]))
    return out


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    raw = {s: r for s, r in raw.items() if s not in L.MAJ}
    P_ = ["# POINT-IN-TIME 1h TRADE (only data before the cut-off; SL max 5%, TP 15% or 1:3 or better)", ""]
    for cut in CUTS:
        ms = int(cut.timestamp() * 1000)
        res = find(raw, ms)
        P_ += [f"## As of {cut.strftime('%d-%b-%Y %H:%M')} IST ({len(res)} setups)", "", "| Rank | Coin | Side | 1h candle closed | Entry | SL | TP | SL % | TP % | Concepts | 24h range |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, x in enumerate(res[:5], 1):
            P_.append(f"| {k} | {x['sym']} | {x['side']} | {x['bar_close']} | {x['entry']:.6g} | {x['stop']:.6g} | {x['tp']:.6g} | {x['risk']*100:.1f}% | {x['tpd']*100:.1f}% | {x['n']}: {', '.join(x['tags'])} | {x['rng']*100:.0f}% |")
        P_.append("")
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/pit.md", "w").write("\n".join(P_) + "\n")
    print("\n".join(P_))


if __name__ == "__main__":
    main()
