"""Two-group test on REAL CoinDCX 5m candles (GitHub Actions only: lab33.yml). 90 days. Group A = 50 coins (strategy is CHOSEN on A, days 1-60 only),
group B = 50 OTHER coins (same fixed strategy, never used for choosing). Rs 400 margin, 5x, brokerage 0.08% per side, slippage 0.10% per side, funding.
Also: time-of-day (IST) of every pump/dump start. Writes lab_results/two_group.md"""
import os, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L
import lab32 as M32
S = L.S10

DAYS = 90
L.T0 = L.NOW - DAYS * L.DAY
L.FEE, L.SLIP = 0.0008, 0.001
LEV = 5.0
B1, B2 = L.T0 + 30 * L.DAY, L.T0 + 60 * L.DAY
VAR = [(s, t, tr) for s in (0.02, 0.03, 0.04) for t, tr in ((0.05, False), (0.10, False), (0.10, True))]
SESS = (("koi bhi time", 0, 1440), ("4-8 PM", 960, 1200), ("5:30 AM-12:30 PM", 330, 750), ("12:30-6:30 PM", 750, 1110), ("6:30 PM-2:30 AM", 1110, 1590))


def vname(x):
    s, t, tr = VAR[x]
    return "SL %d%%, target %d%%%s" % (round(s * 100), round(t * 100), ", +5% ke baad 3% trail" if tr else "")


def minute(ms):
    return int((ms + 19800000) // 60000 % 1440)


def in_sess(ms, k):
    _, a, b = SESS[k]
    m = minute(ms)
    return a <= m < b or a <= m + 1440 < b


def simulate(H, Lo, O, C, i, side):
    c = C[i]
    h, l, o = H[i + 1:i + 1 + L.HOLD], Lo[i + 1:i + 1 + L.HOLD], O[i + 1:i + 1 + L.HOLD]
    last = C[min(i + len(h), len(C) - 1)]
    if side == "SHORT":
        h, l, o, last = 2 * c - l, 2 * c - h, 2 * c - o, 2 * c - last
    e = c * (1 + L.SLIP)
    m = len(h)
    peak = np.maximum.accumulate(np.concatenate(([e], h[:-1])))
    pnl, dur, res = np.empty(len(VAR), np.float32), np.empty(len(VAR), np.int32), np.zeros(len(VAR), np.int8)
    for x, (s, t, tr) in enumerate(VAR):
        lvl = np.full(m, e * (1 - s))
        if tr:
            lvl = np.maximum(lvl, np.where(peak >= e * 1.05, peak * 0.97, 0.0))
        w = l <= lvl
        ks = int(w.argmax()) if w.any() else m
        w = h >= e * (1 + t)
        kt = int(w.argmax()) if w.any() else m
        if ks <= kt and ks < m:      # same candle: stop first
            k, out, res[x] = ks, min(lvl[ks], o[ks]), -1
        elif kt < m:
            k, out, res[x] = kt, e * (1 + t), 1
        else:
            k, out = m - 1, last
        out *= 1 - L.SLIP
        r = out / e - 1 - L.FEE * (1 + out / e) - L.FUND8 * (k + 1) / 96
        pnl[x], dur[x] = max(-L.MARGIN, L.MARGIN * LEV * r), k + 1
    return pnl, dur, res


L.simulate10 = simulate


def one_at_a_time(data, side, sel, x):
    free, out = 0, []
    for t, s, j in sel:
        if t >= free:
            out.append((t, s, j))
            free = t + int(data[s][1][(side, j)][2][x]) * L.STEP
    return out


def report(title, data, side, sel, x, days):
    if not sel:
        return [f"### {title}", "- koi trade nahi", ""]
    p = np.array([data[s][1][(side, j)][1][x] for _, s, j in sel], dtype=float)
    r = np.array([data[s][1][(side, j)][3][x] for _, s, j in sel])
    eq = np.cumsum(p)
    dd = float(np.max(np.maximum.accumulate(np.maximum(eq, 0)) - eq))
    ls = m = 0
    for v in p:
        ls = ls + 1 if v <= 0 else 0
        m = max(m, ls)
    ev = []
    for t, s, j in sel:
        ev += [(t, 1), (t + int(data[s][1][(side, j)][2][x]) * L.STEP, -1)]
    cur = mx = 0
    for _, v in sorted(ev):
        cur += v
        mx = max(mx, cur)
    return [f"### {title}", "| Cheez | Value |", "|---|---|", f"| Total trades | {len(p)} |", f"| Jeet / haar | {(p>0).sum()} / {(p<=0).sum()} ({100*(p>0).mean():.0f}% jeet) |",
            f"| Target laga / SL ya trail | {(r==1).sum()} / {(r==-1).sum()} |", f"| Kul profit | Rs {p[p>0].sum():+,.0f} |", f"| Kul loss | Rs {p[p<=0].sum():,.0f} |",
            f"| NET | Rs {p.sum():+,.0f} |", f"| Har trade | Rs {p.mean():+.1f} |", f"| 30 din ka ausat | Rs {p.sum()*30/days:+,.0f} |",
            f"| Sabse badi girawat | Rs {dd:,.0f} |", f"| Lagataar haar (max) | {m} |", f"| Ek saath khule trade (max) | {mx} = Rs {mx*L.MARGIN:,.0f} |", ""]


def choose(data):
    """only days 1-60 of group A are looked at"""
    keys = sorted({k for ev, _ in data.values() for k in ev if k[1] != "rnd"})
    found, tried = [], 0
    for key in keys:
        side = key[0]
        for vg in S.VOLG:
            for lq in S.LIQG:
                for rg in S.RNGG:
                    base = [e for e in L.sel10(data, key, vg, lq, rg) if e[0] < B2 - 3 * L.DAY]   # 72h hold must end before day 61
                    for k in range(len(SESS)):
                        tried += len(VAR)
                        sel = [e for e in base if in_sess(e[0] + L.STEP, k)]
                        if len(sel) < 30:
                            continue
                        t = np.array([e[0] for e in sel])
                        m1 = t < B1
                        if min(m1.sum(), (~m1).sum()) < 12:
                            continue
                        P = np.stack([data[s][1][(side, j)][1] for _, s, j in sel])
                        score = np.minimum(P[m1].mean(0), P[~m1].mean(0)) - 0.5 * P.std(0) / np.sqrt(len(sel))
                        x = int(score.argmax())
                        if score[x] > 0:
                            found.append((float(score[x]), key, vg, lq, rg, k, x))
    found.sort(key=lambda r: -r[0])
    top, got = [], set()
    for r in found:
        if r[1] not in got and len(top) < 3:
            got.add(r[1])
            top.append(r)
    return top, len(found), tried


def starts(rows, up, need):
    """start times (ms) of moves of `need` within 24h"""
    H = np.array([r["h"] for r in rows]); Lo = np.array([r["l"] for r in rows])
    i, out = max(288, int(np.searchsorted([r["t"] for r in rows], L.T0))), []
    while i < len(rows) - 2:
        j = min(len(rows), i + 289)
        hit = np.nonzero(H[i + 1:j] >= Lo[i] * (1 + need))[0] if up else np.nonzero(Lo[i + 1:j] <= H[i] * (1 - need))[0]
        if not len(hit):
            i += 1
            continue
        end = i + 1 + int(hit[0])
        a = i + int(Lo[i:end].argmin() if up else H[i:end].argmax())
        near = np.nonzero(Lo[a:end] <= Lo[a] * 1.03 if up else H[a:end] >= H[a] * 0.97)[0]
        out.append(rows[a + int(near[-1])]["t"])
        i = end + 288
    return out


def time_table(raw):
    P = ["## Pump / dump kis time shuru hue (90 din, 100 coin, IST)", "", "| Move (24h ke andar) | Kitne | " + " | ".join(s[0] for s in SESS[1:]) + " |", "|---|---|" + "---|" * 4,
         "| barabar hota to | - | " + " | ".join("%.0f%%" % ((b - a) / 14.4) for _, a, b in SESS[1:]) + " |"]
    for nm, up, need in (("pump +10%", True, .10), ("pump +25%", True, .25), ("pump +50%", True, .50), ("dump -10%", False, .10), ("dump -20%", False, .20)):
        ts = [t for r in raw.values() for t in starts(r, up, need)]
        P.append(f"| {nm} | {len(ts)} | " + " | ".join("%.0f%%" % (100 * sum(in_sess(t, k) for t in ts) / max(1, len(ts))) for k in range(1, 5)) + " |")
    return P + [""]


def groups(raw):
    """memes first (by traded value), then most volatile liquid others; dealt A,B,A,B so both groups are alike. Ranked on days before the test, not on results"""
    def pre(s, f):
        w = [r for r in raw[s] if r["t"] < L.T0 + 7 * L.DAY]
        return f(w) if w else 0
    liq = lambda w: sum(r["q"] for r in w) / len(w)
    vol = lambda w: float(np.median([(r["h"] - r["l"]) / r["l"] for r in w]))
    memes = sorted((s for s in raw if s in M32.MEME), key=lambda s: -pre(s, liq))
    rest = [s for s in raw if s not in M32.MEME and s not in L.MAJ and pre(s, liq) >= 700]     # >= ~$200k a day
    rest.sort(key=lambda s: -pre(s, vol))
    pick = (memes + rest)[:100]
    return pick[0::2], pick[1::2], len([s for s in pick if s in M32.MEME])


def run(raw):
    btc_free = {s: r for s, r in raw.items() if s not in L.MAJ}
    ga, gb, nm = groups(btc_free)
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        data = {s: (ev, c) for s, ev, c in ex.map(L.work10, [(s, raw[s]) for s in ga + gb])}
    A, B = {s: data[s] for s in ga if s in data}, {s: data[s] for s in gb if s in data}
    top, nfound, tried = choose(A)
    P = ["# DO GROUP TEST (real CoinDCX candles, 90 din)", "", f"Period: {L.ist(L.T0)} se {L.ist(L.NOW)} IST | {nm} meme coin + baaki volatile alts",
         f"Rs 400 margin, 5x | brokerage 0.08% har side | slippage 0.10% har side | funding | max hold 72h | combinations: {tried:,} | pass: {nfound}", "",
         "Group A: " + " ".join(ga), "", "Group B: " + " ".join(gb), ""] + time_table({s: raw[s] for s in ga + gb})
    if not top:
        P += ["## Faisla", "Group A ke din 1-60 par koi bhi setup dono mahine profit me nahi."]
    for n, (_, key, vg, lq, rg, k, x) in enumerate(top, 1):
        side = key[0]
        sel = lambda d: [e for e in L.sel10(d, key, vg, lq, rg) if in_sess(e[0] + L.STEP, k)]
        sa, sb = sel(A), sel(B)
        P += [f"## Strategy {n}: {side} {key[2]} {key[1]} | volume {vg}x+ | 24h range {rg*100:.0f}%+ | 24h trade ${lq/1e6:g}M+ | {SESS[k][0]} | {vname(x)}", ""]
        P += report("Group A, din 1-60 (isi par chuna: sabse kam bharose wala)", A, side, [e for e in sa if e[0] < B2 - 3 * L.DAY], x, 57)
        P += report("Group A, din 61-90 (naya time)", A, side, [e for e in sa if e[0] >= B2], x, 30)
        P += report("Group B, 90 din (naye 50 coin)", B, side, sb, x, 90)
        P += report("Group B, din 61-90 (naye coin + naya time: ASLI TEST)", B, side, [e for e in sb if e[0] >= B2], x, 30)
        P += report("Group B, sirf Rs 400 (ek time me ek hi trade), 90 din", B, side, one_at_a_time(B, side, sb, x), x, 90)
    for side in ("LONG", "SHORT"):
        rs = L.sel10(B, (side, "rnd", "RANDOM_entry"), 0, 1e6, 0.0)
        if rs:
            P.append(f"- Group B random {side} (SL 3%, target 10%): har trade Rs {np.mean([B[s][1][(side, j)][1][4] for _, s, j in rs]):+.1f}")
    return "\n".join(P) + "\n"


def main():
    pairs = L.dcx_pairs()
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, pairs) if r}
    print("loaded", len(raw), flush=True)
    if len(raw) < int(os.environ.get("L33_MIN", 150)):
        raise RuntimeError(f"only {len(raw)} coins loaded")
    txt = run(raw)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/two_group.md", "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
