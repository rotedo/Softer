"""Simple price action (swing support/resistance, flip retest, breakout, trend line) on REAL CoinDCX candles, 90 days (GitHub Actions: lab34.yml).
Chosen ONLY on group A days 1-60 (win rate first, target >= 1R), then judged on A days 61-90 and group B. Rs 1000 account, 5x. -> lab_results/price_action_test.md"""
import os
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L
import lab32 as M32
import lab33 as G

L.T0 = L.NOW - 90 * L.DAY
L.FEE, L.SLIP = 0.0008, 0.001
B1, B2 = L.T0 + 30 * L.DAY, L.T0 + 60 * L.DAY
LEV, CAP, SLOTS = 5.0, 1000.0, 5
RRS = (1.0, 1.5, 2.0)
MAXSL = (0.05, 0.08, 0.12)
PUMPED = (0.0, 0.20, 0.50)     # 72h high/low range needed (pump-dump coins only)
SETUPS = ("bounce", "flip", "breakout", "trendline")


def bars(rows, n):
    step = n * L.STEP
    out, cur, key, last = [], None, None, 0
    for i, r in enumerate(rows):
        k = r["t"] // step
        if k != key:
            if cur: out.append((*cur, last))
            key, cur = k, [r["o"], r["h"], r["l"], r["c"], r["q"]]
        else:
            cur[1] = max(cur[1], r["h"]); cur[2] = min(cur[2], r["l"]); cur[3] = r["c"]; cur[4] += r["q"]
        last = i
    if cur and rows[-1]["t"] % step == step - L.STEP: out.append((*cur, last))
    return out


def signals(rows, n, K=3):
    """(setup, side, 5m index of signal close, stop price, features) using only closed bars"""
    b = bars(rows, n)
    if len(b) < 200: return []
    o, h, l, c, q, idx = (np.array(x) for x in zip(*b))
    idx = idx.astype(int)
    per = 288 // n
    ph, pl, out = [], [], []
    for i in range(max(per * 3, 60), len(b)):
        j = i - K                      # pivot confirmed K bars later
        if h[j] == h[j - K:i + 1].max(): ph.append((j, h[j]))
        if l[j] == l[j - K:i + 1].min(): pl.append((j, l[j]))
        atr = float(np.mean(h[i - 14:i] - l[i - 14:i]))
        if atr <= 0 or idx[i] < 288 * 3: continue
        rng = h[i - 3 * per:i + 1].max() / l[i - 3 * per:i + 1].min() - 1
        vx = q[i] / max(1e-9, np.mean(q[i - 20:i]))
        ema = c[i - 50:i + 1].mean()
        dq = q[i - per:i].sum()
        for d, side in ((1, "LONG"), (-1, "SHORT")):
            sup, res = (pl, ph) if d == 1 else (ph, pl)
            ext, far = (l, h) if d == 1 else (h, l)
            green = d * (c[i] - o[i]) > 0 and d * (c[i] - (h[i] + l[i]) / 2) > 0
            ft = (float(rng), float(vx), bool(d * (c[i] - ema) > 0), float(dq))
            stop = ext[i] - d * 0.3 * atr
            def add(name, s=stop): out.append((name, side, int(idx[i]), float(s), ft))
            near = [p for k, p in sup[-12:] if i - k < 120]
            if green and any(d * (ext[i] - p) <= 0.4 * atr and d * (c[i] - p) > 0 and d * (ext[i] - p) > -0.8 * atr for p in near):
                add("bounce")
            old = [(k, p) for k, p in res[-12:] if i - k < 120]
            if green and any(d * (ext[i] - p) <= 0.4 * atr and d * (c[i] - p) > 0 and (d * (c[k:i - 1] - p) > 0.8 * atr).any() for k, p in old):
                add("flip")
            if old and green:
                p = old[-1][1]
                if d * (c[i] - p) > 0 >= d * (c[i - 1] - p): add("breakout", min(stop, p - 0.5 * atr) if d == 1 else max(stop, p + 0.5 * atr))
            if green and len(sup) >= 2:
                (k1, p1), (k2, p2) = sup[-2], sup[-1]
                if d * (p2 - p1) > 0 and i - k2 < 80:
                    lv = p2 + (p2 - p1) / (k2 - k1) * (i - k2)
                    if d * (ext[i] - lv) <= 0.4 * atr and d * (c[i] - lv) > 0 and d * (ext[i] - lv) > -0.8 * atr: add("trendline")
    return out


def trade(H, Lo, O, C, i, side, stop, rr):
    """-> (return on margin, candles held, hit) ; stop first if both in one candle"""
    d = 1 if side == "LONG" else -1
    e = C[i] * (1 + d * L.SLIP)
    risk = d * (e - stop) / e
    tp = e * (1 + d * risk * rr)
    h, l, o = H[i + 1:i + 1 + L.HOLD], Lo[i + 1:i + 1 + L.HOLD], O[i + 1:i + 1 + L.HOLD]
    ws = (l <= stop) if d == 1 else (h >= stop)
    wt = (h >= tp) if d == 1 else (l <= tp)
    m = len(h)
    ks = int(ws.argmax()) if ws.any() else m
    kt = int(wt.argmax()) if wt.any() else m
    if ks <= kt and ks < m: k, x, hit = ks, (min if d == 1 else max)(stop, o[ks]), -1
    elif kt < m: k, x, hit = kt, tp, 1
    else: k, x, hit = m - 1, C[i + m], 0
    x *= 1 - d * L.SLIP
    r = d * (x / e - 1) - L.FEE * (1 + x / e) - L.FUND8 * (k + 1) / 96
    return max(-1.0, LEV * r), k + 1, hit


def work(a):
    s, rows = a
    H, Lo, O, C = (np.array([r[k] for r in rows]) for k in "hloc")
    T = [r["t"] for r in rows]
    out = {}
    for tf in ("15m", "1h"):
        for name, side, i, stop, ft in signals(rows, L.TFS[tf]):
            if T[i] < L.T0 or i + 2 >= len(rows): continue
            d = 1 if side == "LONG" else -1
            risk = d * (C[i] * (1 + d * L.SLIP) - stop) / C[i]
            if not 0.015 <= risk <= MAXSL[-1]: continue
            res = [trade(H, Lo, O, C, i, side, stop, rr) for rr in RRS]
            done = [len(H) - i - 1 >= L.HOLD or r[2] != 0 for r in res]
            if all(done): out.setdefault((tf, name, side), []).append((T[i] + L.STEP, s, risk, ft, res, i, stop))
    return s, out


def merge(res, syms):
    m = {}
    for s in syms:
        for k, v in res.get(s, {}).items(): m.setdefault(k, []).extend(v)
    for v in m.values(): v.sort(key=lambda e: e[0])
    return m


def select(data, p):
    key, ms, pm, vg, tr, sess, x = p
    free, out = {}, []
    for t, s, risk, (rng, vx, up, dq), res, *_ in data.get(key, []):
        if risk > ms or rng < pm or vx < vg or dq < 5e5 or (tr == 1 and not up) or (tr == 2 and up) or not G.in_sess(t, sess): continue
        if t >= free.get(s, 0):
            free[s] = t + res[x][1] * L.STEP
            out.append((t, s, res[x][0], res[x][1], risk))
    return out


def stats(tr):
    if not tr: return 0, 0.0, 0.0
    r = np.array([e[2] for e in tr])
    return len(r), float((r > 0).mean()), float(r.mean())


def account(tr, frac=1.0 / SLOTS):
    """Rs 1000, each trade margin = equity*frac, max SLOTS open, compounding"""
    eq, peak, dd, opened, n, w, gp, gl = CAP, CAP, 0.0, [], 0, 0, 0.0, 0.0
    def close(upto):
        nonlocal eq, peak, dd, w, gp, gl
        opened.sort()
        while opened and opened[0][0] <= upto:
            _, mg, r = opened.pop(0)
            v = mg * r; eq += v; w += v > 0; gp += max(v, 0); gl += min(v, 0)
            peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    for t, s, r, k, _ in tr:
        close(t)
        free = eq - sum(m for _, m, _ in opened)
        mg = min(eq * frac, free)
        if len(opened) < SLOTS and mg >= 20:
            opened.append((t + k * L.STEP, mg, r)); n += 1
    close(1 << 62)
    return n, w, gp, gl, eq, dd


def choose(A):
    found, tried = [], 0
    for key in sorted(A):
        for ms in MAXSL:
            for pm in PUMPED:
                for vg in (0, 2, 4):
                    for tr in (0, 1, 2):
                        for sess in range(len(G.SESS)):
                            for x in range(len(RRS)):
                                p = (key, ms, pm, vg, tr, sess, x); tried += 1
                                s = [e for e in select(A, p) if e[0] < B2 - 3 * L.DAY]
                                a, b = [e for e in s if e[0] < B1], [e for e in s if e[0] >= B1]
                                if min(len(a), len(b)) < 25: continue
                                (_, wa, ea), (_, wb, eb) = stats(a), stats(b)
                                if min(ea, eb) <= 0 or min(wa, wb) < 0.45: continue
                                _, w, e = stats(s)
                                found.append((min(ea, eb) * min(wa, wb) * len(s) ** 0.5, p))
    found.sort(key=lambda r: -r[0])
    top, got = [], set()
    for _, p in found:
        if p[0] not in got and len(top) < 5: got.add(p[0]); top.append(p)
    return top, len(found), tried


HEAD = ["| Test | Trades | Jeet/haar | Win % | Avg SL % | Kul profit | Kul loss | Rs 1000 ban gaya | Max girawat |", "|---|---|---|---|---|---|---|---|---|"]


def line(name, tr):
    if not tr: return f"| {name} | 0 | - | - | - | - | - | - | - |"
    n, w, gp, gl, eq, dd = account(tr)
    return f"| {name} | {n} | {w}/{n-w} | {100*w/max(1,n):.0f}% | {100*np.mean([e[4] for e in tr]):.1f} | {gp:+,.0f} | {gl:,.0f} | Rs {eq:,.0f} | {100*dd:.0f}% |"


def run(raw):
    ga, gb, _ = G.groups({s: r for s, r in raw.items() if s not in L.MAJ})
    want = ga + gb + (["EVAA"] if "EVAA" in raw and "EVAA" not in ga + gb else [])
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(work, [(s, raw[s]) for s in want]))
    A, B = merge(res, ga), merge(res, gb)
    top, nf, tried = choose(A)
    P = ["# SIMPLE PRICE ACTION TEST (real CoinDCX, 90 din)", "", f"{L.ist(L.T0)} se {L.ist(L.NOW)} IST | Rs 1000, 5x, har trade equity ka 20% margin, max {SLOTS} khule | fee 0.08% + slippage 0.10% har side | funding",
         f"Combinations {tried:,}, pass {nf}. Chunav sirf Group A din 1-60 par.", ""]
    if not top: P.append("Group A din 1-60 par koi setup (win>=45%, dono mahine profit) pass nahi hua.")
    combo = [[], [], []]
    for n, p in enumerate(top, 1):
        key, ms, pm, vg, tr, sess, x = p
        a, b = select(A, p), select(B, p)
        parts = ([e for e in a if e[0] < B2 - 3 * L.DAY], [e for e in a if e[0] >= B2], b)
        for c, v in zip(combo, parts): c.extend(v)
        P += [f"## S{n}: {key[2]} {key[1]} {key[0]} | max SL {ms*100:.0f}% | 72h range {pm*100:.0f}%+ | volume {vg}x | trend {('koi bhi','saath','ulta')[tr]} | {G.SESS[sess][0]} | target {RRS[x]}R", ""] + HEAD
        P += [line("A din 1-60 (chunav)", parts[0]), line("A din 61-90 (naya time)", parts[1]), line("B 90 din (naye coin)", b), line("B din 61-90", [e for e in b if e[0] >= B2])]
        if "EVAA" in res: P.append(line("EVAA akela 90 din", select(merge(res, ["EVAA"]), p)))
        P.append("")
    if top:
        for c in combo: c.sort(key=lambda e: e[0])
        P += ["## Sab chune setup ek saath", ""] + HEAD + [line("A din 1-60", combo[0]), line("A din 61-90", combo[1]), line("B 90 din", combo[2]),
              line("B aakhri 30 din (ASLI 1 mahina)", [e for e in combo[2] if e[0] >= B2])]
        last = [e for e in combo[2] if e[0] >= B2]
        P += ["", "## Risk badhane par (B aakhri 30 din)", "", "| Margin har trade | Rs 1000 ban gaya | Max girawat |", "|---|---|---|"]
        for f in (0.2, 0.5, 1.0):
            _, _, _, _, eq, dd = account(last, f); P.append(f"| {f*100:.0f}% | Rs {eq:,.0f} | {100*dd:.0f}% |")
    P += ["", "## Base setups bina filter (Group B, 90 din, target 1R)", ""] + HEAD
    for key in sorted(B): P.append(line(" ".join(key), select(B, (key, 0.12, 0.0, 0, 0, 0, 0))))
    return "\n".join(P) + "\n"


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    if len(raw) < int(os.environ.get("L34_MIN", 150)): raise RuntimeError(f"only {len(raw)} coins")
    txt = run(raw)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/price_action_test.md", "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
