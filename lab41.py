"""10 RANDOM trades from the 24-concept signal set, one per different setup, last 30 days, any coin, long or short, winners and losers alike (GitHub Actions: lab41.yml).
Nothing is chosen by result. Target 1.5R, SL under/over the zone. -> lab_results/replay_smc.json"""
import os, json, random
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import lab30 as L, lab32 as M32, lab33 as G, lab34 as P
import lab38 as Q


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    if len(raw) < int(os.environ.get("L41_MIN", 150)): raise RuntimeError(f"only {len(raw)} coins")
    ga, gb, _ = G.groups({s: r for s, r in raw.items() if s not in L.MAJ})
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = list(ex.map(Q.work, [(s, raw[s]) for s in ga + gb]))
    pool = []
    for s, o in res:
        for tf, v in o.items():
            for e in v:
                if e[0] >= Q.B2: pool.append((tf, e))
    random.seed(2026)
    random.shuffle(pool)
    want = ["fvg", "ifvg", "ob", "breaker", "sr", "flip", "trendline", "ote", "sweep", "mss"]
    out, used = [], set()
    for tg in want:
        for tf, e in pool:
            if e[1] in used or not e[3] & Q.BIT[tg]: continue
            if any(abs(e[0] - o["sig"]) < 6 * 3600000 for o in out): continue
            used.add(e[1])
            s, risk, side, stop, mk, i5 = e[1], e[2], e[5], e[6], e[7], e[8]
            x = 1; rr = P.RRS[x]; r_pos, held, hit = e[4][x]
            R = r_pos / risk; sig = e[0]
            d = 1 if side == "LONG" else -1
            rows = raw[s]; entry = rows[i5]["c"] * (1 + d * L.SLIP)
            tags = [t for t in Q.TAGS if e[3] & Q.BIT[t]]
            m5 = [[r["t"], r["o"], r["h"], r["l"], r["c"]] for r in rows if sig - 3 * L.DAY <= r["t"] <= sig + 3.3 * L.DAY]
            out.append(dict(id=100 + len(out) + 1, sym=s, tf=tf, setup=tg, side=side, when=L.ist(sig), entry=entry, stop=stop, tp=entry * (1 + d * risk * rr), rr=rr,
                            ret=float(R * risk * 5), r=float(R), rs=float(200 * R), hit=int(hit), held=int(held), sig=sig, tags=tags,
                            why=Q.explain(set(tags), side, tf, entry, stop, rr), marks=[list(m) for m in mk], m5=m5))
            break
    out.sort(key=lambda o: o["sig"])
    for n, o in enumerate(out, 1): o["id"] = 100 + n
    txt = ["| # | Coin | Side | TF | Time | Main setup | Result (R) | Rs at Rs200 risk |", "|---|---|---|---|---|---|---|---|"] + [f"| {o['id']} | {o['sym']} | {o['side']} | {o['tf']} | {o['when']} | {o['setup']} | {o['r']:+.2f} | {o['rs']:+.0f} |" for o in out]
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/random10.md", "w").write("\n".join(txt) + f"\n\nTotal: Rs {sum(o['rs'] for o in out):+.0f}\n")
    json.dump({"made": L.ist(L.NOW), "v": 3, "trades": out}, open("lab_results/replay_smc.json", "w"), separators=(",", ":"))
    print("\n".join(txt))


if __name__ == "__main__":
    main()
