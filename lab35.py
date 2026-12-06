"""Replay data: the first 10 trades of the 5 chosen price-action setups on group B, last 30 days (the honest test). Real CoinDCX candles.
Writes lab_results/replay_trades.json: candles before + after each entry so the app page can replay them one candle at a time."""
import json, os
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L, lab32 as M32, lab33 as G, lab34 as P


def pick(data, p):
    key, ms, pm, vg, tr, sess, x = p
    free, out = {}, []
    for t, s, risk, (rng, vx, up, dq), res, i, stop in data.get(key, []):
        if risk > ms or rng < pm or vx < vg or dq < 5e5 or (tr == 1 and not up) or (tr == 2 and up) or not G.in_sess(t, sess): continue
        if t >= free.get(s, 0):
            free[s] = t + res[x][1] * L.STEP
            out.append((t, s, key, i, stop, P.RRS[x], res[x]))
    return out


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    if len(raw) < 150: raise RuntimeError(f"only {len(raw)} coins")
    ga, gb, _ = G.groups({s: r for s, r in raw.items() if s not in L.MAJ})
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(P.work, [(s, raw[s]) for s in ga + gb]))
    A, B = P.merge(res, ga), P.merge(res, gb)
    top, nf, tried = P.choose(A)
    allt = sorted((e for p in top for e in pick(B, p) if e[0] >= P.B2), key=lambda e: e[0])
    trades, used = [], set()
    for t, s, key, i, stop, rr, r in allt:
        if len(trades) == 10: break
        if s in used: continue
        used.add(s)
        n = L.TFS[key[0]]
        b = P.bars(raw[s], n)
        pos = next(j for j, x in enumerate(b) if x[5] == i)
        d = 1 if key[2] == "LONG" else -1
        C = raw[s][i]["c"]; e = C * (1 + d * L.SLIP); risk = d * (e - stop) / e
        a, z = max(0, pos - 100), min(len(b), pos + 1 + (72 * 12 // n))
        trades.append(dict(id=len(trades) + 1, sym=s, tf=key[0], setup=key[1], side=key[2], when=L.ist(t), entry=e, stop=stop, tp=e * (1 + d * risk * rr), rr=rr,
                           ei=pos - a, ret=float(r[0]), held=int(r[1]), hit=int(r[2]), bars=[[raw[s][x[5]]["t"] - (n - 1) * L.STEP, x[0], x[1], x[2], x[3]] for x in b[a:z]]))
    os.makedirs("lab_results", exist_ok=True)
    json.dump({"made": L.ist(L.NOW), "trades": trades}, open("lab_results/replay_trades.json", "w"), separators=(",", ":"))
    print(len(trades), "trades;", [(t["sym"], t["side"], t["setup"], t["tf"], round(t["ret"], 2)) for t in trades])


if __name__ == "__main__":
    main()
