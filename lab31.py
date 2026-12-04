"""Who warned FIRST? Per pump: which indicator / chart type fired first, and do 1-2 confirmations help. Reuses lab30 (real data, GitHub Actions only: lab31.yml).
Money: Rs 400 margin, 5x, one fixed exit (not tuned): SL 8%, no target, after +10% trail 8%. Writes lab_results/pump31_first.md"""
import os, time, traceback
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L

FIXED = L.EXITS.index((0.08, 99.0, (0.10, 0.08)))
WIN6 = 6 * 3600000


def evaluate(data, sel):
    """-> dict for one signal list"""
    res = L.catches(data, sel)
    hits, good = [r for r in res if r[2]], set()
    for s, e, h in res:
        for t, sym, j in sel:
            if sym == s and e["ts"] - 3600000 <= t < e["tp"] and e["lo"] * (1 + e["gain"]) / data[s][1][j][5] - 1 >= 0.2:
                good.add((t, sym))
    p = np.array([data[s][1][j][3][FIXED] for _, s, j in sel], dtype=float)
    tr = np.array([t < L.TSPLIT for t, _, _ in sel], dtype=bool)
    trh = sum(1 for t, s in good if t < L.TSPLIT)
    return {"n": len(sel), "caught": len(hits), "pumps": len(res), "prec": 100 * len(good) / max(1, len(sel)),
            "trprec": trh / max(1, tr.sum()), "trh": trh, "late": 100 * float(np.median([h[2][2] for h in hits])) if hits else 0,
            "net": float(p.sum()), "win": 100 * float((p > 0).mean()) if len(p) else 0, "ntr": int(tr.sum()), "nte": int((~tr).sum()),
            "tr": float(p[tr].mean()) if tr.any() else 0, "te": float(p[~tr].mean()) if (~tr).any() else 0}


def confirm(a, b):
    """both indicators on the same coin within 6h -> signal at the time of the SECOND one; one per coin per 24h"""
    ev = sorted([(t, s, j, 0) for t, s, j in a] + [(t, s, j, 1) for t, s, j in b])
    seen, last, out = {}, {}, []
    for t, s, j, w in ev:
        o = seen.get((s, 1 - w))
        seen[(s, w)] = t
        if o is not None and t - o <= WIN6 and t - last.get(s, -10 ** 15) >= L.DAY:
            out.append((t, s, j))
            last[s] = t
    return out


def row(name, r):
    return f"| {name} | {r['caught']}/{r['pumps']} | {r['n']} | {r['prec']:.0f}% | +{r['late']:.0f}% | {r['win']:.0f}% | {r['net']:+,.0f} | {r['tr']:+.1f} | {r['te']:+.1f} |"


HEAD = ["| Indicator | Pump pakde | Total signal | Signal jo sach me pump nikle | Signal tak chal chuka (median) | Trade jeet | Net Rs (400, 5x) | Pehle 20 din Rs/trade | Aakhri 10 din Rs/trade |",
        "|---|---|---|---|---|---|---|---|---|"]


def report(data):
    keys = sorted({k for ev, _, _ in data.values() for k in ev if k[0] != "rnd" and not k[1].startswith("APP_")})
    sels = {k: L.select(data, k, 3, 1.0, 1e5) for k in keys}
    sels = {k: v for k, v in sels.items() if len(v) >= 20}
    st = {k: evaluate(data, v) for k, v in sels.items()}
    nm = lambda k: f"{k[1]} {k[0]}"
    pumps = [(s, e) for s, (_, _, eps) in data.items() for e in eps]
    first = {}      # (sym, start) -> (t, keys)
    for k, v in sels.items():
        for s, e, h in L.catches(data, v):
            if h:
                cur = first.get((s, e["ts"]))
                if cur is None or h[0] < cur[0]:
                    first[(s, e["ts"])] = (h[0], [k], h[2], h[3], e, data[s][1][h[1]][3][FIXED])
                elif h[0] == cur[0]:
                    cur[1].append(k)
    count = {}
    for v in first.values():
        for k in v[1]:
            count[k] = count.get(k, 0) + 1
    P = ["# 5. Sabse pehle kisne warning di + 1-2 confirmation", "",
         f"30 din, {len(data)} coins, {len(pumps)} pump (+50% ya zyada). {len(sels)} indicator+time jodi (volume 3x ke saath). Trade: Rs 400, 5x, SL 8%, +10% ke baad 8% trailing, fee kata hua.",
         "Dhyan: jo indicator sabse zyada signal deta hai wo 'sabse pehle' bhi zyada hoga. Isliye 'sach me pump nikle' % saath me dekho.", "",
         "## A. Sabse zyada baar SABSE PEHLE", "", "| Indicator | Kitne pump me sabse pehle |", "|---|---|"]
    P += [f"| {nm(k)} | {c} |" for k, c in sorted(count.items(), key=lambda kv: -kv[1])[:12]]
    P += ["", "## B. Sabse bharosemand akele indicator", ""] + HEAD
    P += [row(nm(k), r) for k, r in sorted(st.items(), key=lambda kv: -kv[1]["prec"])[:15]]
    cand = sorted((k for k in st if st[k]["trh"] >= 3), key=lambda k: -st[k]["trprec"] * st[k]["trh"] ** 0.5)[:30]
    pairs = []
    for i, a in enumerate(cand):
        for b in cand[i + 1:]:
            if a[1] == b[1]:
                continue
            v = confirm(sels[a], sels[b])
            if len(v) >= 20:
                r = evaluate(data, v)
                if r["ntr"] >= 12 and r["nte"] >= 5:
                    pairs.append((r["tr"], f"{nm(a)} + {nm(b)}", r, v))
    pairs.sort(key=lambda x: -x[0])
    held = [x for x in pairs[:15] if x[2]["te"] > 0]
    P += ["", f"## C. 2 confirmation (6 ghante ke andar dono): {len(pairs)} jodiyan test hui", "",
          f"Pehle 20 din ke top 15 me se {len(held)} aakhri 10 din me bhi profit me rahe.", ""] + HEAD
    P += [row(n, r) for _, n, r, _ in pairs[:15]]
    if pairs:
        _, n, r, v = pairs[0]
        P += ["", f"## D. Best jodi ({n}) ne kab kya pakda (purane se naya)", "", "| Signal time | Coin | Tab tak chala | Baad me bacha | Trade Rs |", "|---|---|---|---|---|"]
        for s, e, h in sorted((x for x in L.catches(data, v) if x[2]), key=lambda x: x[2][0]):
            P.append(f"| {L.ist(h[0] + L.STEP)} | {s} | +{h[2]*100:.0f}% | +{h[3]*100:.0f}% | {data[s][1][h[1]][3][FIXED]:+.0f} |")
        P.append(f"\nIs jodi ke saare {r['n']} signal par trade lete to net: Rs {r['net']:+,.0f}")
    P += ["", "## E. Har pump: sabse pehli warning kisne di", "", "| Coin | Pump | Pump start | Pehli warning | Kisne | Tab tak chala | Trade Rs |", "|---|---|---|---|---|---|---|"]
    for s, e in sorted(pumps, key=lambda x: -x[1]["gain"]):
        v = first.get((s, e["ts"]))
        P.append(f"| {s} | +{e['gain']*100:.0f}% | {L.ist(e['ts'])} | {L.ist(v[0] + L.STEP)} | {', '.join(nm(k) for k in v[1][:3])} | +{v[2]*100:.0f}% | {v[5]:+.0f} |" if v
                 else f"| {s} | +{e['gain']*100:.0f}% | {L.ist(e['ts'])} | kisi ne nahi | - | - | - |")
    return "\n".join(P) + "\n"


def main():
    pairs = L.dcx_pairs()
    with ThreadPoolExecutor(6) as ex:
        got = list(ex.map(L.load_one, pairs))
    raw = {s: r for s, r, _ in got if r}
    if len(raw) < int(os.environ.get("L30_MIN", 200)):
        raise RuntimeError(f"only {len(raw)} coins loaded of {len(pairs)}")
    data = {}
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        for s, ev, cache, eps in ex.map(L.work, list(raw.items()), chunksize=2):
            if s not in L.MAJ:
                data[s] = (ev, cache, eps)
    txt = report(data)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/pump31_first.md", "w", encoding="utf-8").write(txt)
    print(txt[:8000])


if __name__ == "__main__":
    main()
