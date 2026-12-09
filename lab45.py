"""RENKO strategy test, last 30 days, REAL CoinDCX 5m candles (GitHub Actions: lab45.yml). FAKE=1 runs on random data (code check only).
Renko bricks are built from 15m and 1h closes, brick = ATR-like size (mult x mean bar range of the warm-up days).
Setups: REVERSAL (red,red,GREEN or mirror) and PULLBACK (green,green,red,GREEN or mirror). Entry at close of the bar that completes the signal brick.
SL = bottom of the last opposite brick. Exits: swing high/low of last 40 bars (needs >=1R), fixed 2R, or the next opposite Renko brick.
Filters: confirmation (volume spike 1.5x or reversal candle) and the 1-day counter-trend rule (against the daily SMA20 trend (last 20 daily closes averaged) only on 15m, not on 1h).
Honest split: choose on coin group A days 1-15, judge on A days 16-30 and on the other coins (group B). Rs 1000 at 5x. -> lab_results/renko_test.md"""
import os, random, datetime as dt
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L

DAY, STEP = 86400000, 300000
FEE, SLIP, FUND8 = L.FEE, L.SLIP, L.FUND8
MARGIN, LEV = 1000.0, 5.0
POS = MARGIN * LEV
HOLD = 864
TFS = {"15m": 3, "1h": 12}
MULTS = (1.0, 2.0)
STRATS = ("rev", "pull")
EXITS = ("swing", "2R", "flip")
FAKE = os.environ.get("FAKE") == "1"
TDAYS, WARMD = 30, 25
T0 = L.NOW - TDAYS * DAY


def load(pair):
    try:
        if FAKE:
            rng = np.random.default_rng(abs(hash(pair)) % 2**32)
            n = (TDAYS + WARMD) * 288
            c = 1.0 * np.exp(np.cumsum(rng.normal(0, 0.004, n)))
            o = np.r_[c[0], c[:-1]]
            h = np.maximum(o, c) * (1 + abs(rng.normal(0, 0.002, n)))
            lo = np.minimum(o, c) * (1 - abs(rng.normal(0, 0.002, n)))
            v = rng.uniform(1, 3, n) * (1 + 4 * (rng.random(n) < 0.03))
            t0 = (L.NOW - n * STEP) // STEP * STEP
            rows = [{"t": int(t0 + i * STEP), "o": o[i], "h": h[i], "l": lo[i], "c": c[i], "v": v[i], "q": v[i] * c[i]} for i in range(n)]
        else:
            L.T0, L.WARM = T0, WARMD
            rows = L.dcx_candles(pair)
        return pair[2:-5], rows if len(rows) > 3000 else None
    except Exception as e:
        print("fail", pair, str(e)[:80])
        return pair[2:-5], None


def make_bars(T, H, Lo, O, C, Q, k):
    key = T // (STEP * k)
    chg = np.flatnonzero(np.diff(key)) + 1
    st, en = np.r_[0, chg], np.r_[chg, len(T)]
    ok = ((en - st) == k) & ((T[en - 1] - T[st]) == (k - 1) * STEP)
    st, en = st[ok], en[ok]
    Hs, Ls, Qs = np.maximum.reduceat(H, np.r_[0, chg]), np.minimum.reduceat(Lo, np.r_[0, chg]), np.add.reduceat(Q, np.r_[0, chg])
    full = np.flatnonzero(ok)
    return O[st], Hs[full], Ls[full], C[en - 1], Qs[full], en - 1


def renko(c, size):
    """bricks: (dir, open, close, bar index)"""
    out, ld, top, bot = [], 0, c[0], c[0]
    for bi in range(1, len(c)):
        x = c[bi]
        while True:
            if ld == 0:
                if x >= top + size: bot, top, ld = top, top + size, 1
                elif x <= bot - size: top, bot, ld = bot, bot - size, -1
                else: break
            elif ld == 1:
                if x >= top + size: bot, top = top, top + size
                elif x <= bot - size: top, bot, ld = bot, bot - size, -1
                else: break
            else:
                if x <= bot - size: top, bot = bot, bot - size
                elif x >= top + size: bot, top, ld = top, top + size, 1
                else: break
            out.append((ld, bot if ld == 1 else top, top if ld == 1 else bot, bi))
    return out


def settle(d, e, x, hold_h):
    net = d * (x * (1 - d * SLIP) / e - 1) - 2 * FEE - FUND8 * hold_h / 8
    return max(net, -1 / LEV)


def sim(H, Lo, O, C, i0, d, e, sl, tp, flip_i):
    hi = min(len(C), i0 + 1 + HOLD)
    if hi - (i0 + 1) < 2: return None
    h, l = H[i0 + 1:hi], Lo[i0 + 1:hi]
    big = 10**9
    if tp is None: tp = e * (1 + d * 100)
    slh, tph = (l <= sl, h >= tp) if d == 1 else (h >= sl, l <= tp)
    k_sl = int(np.argmax(slh)) if slh.any() else big
    k_tp = int(np.argmax(tph)) if tph.any() else big
    k_fl = (flip_i - (i0 + 1)) if (flip_i is not None and flip_i < hi) else big
    if k_sl <= k_tp and k_sl <= k_fl and k_sl < big:
        k, x, how = k_sl, (min(sl, O[i0 + 1 + k_sl]) if d == 1 else max(sl, O[i0 + 1 + k_sl])), "sl"
    elif k_tp < k_fl and k_tp < big: k, x, how = k_tp, tp, "tp"
    elif k_fl < big: k, x, how = k_fl, C[i0 + 1 + k_fl], "flip"
    else: k, x, how = hi - i0 - 2, C[hi - 1], "time"
    hold = (k + 1) * 5 / 60
    mfe = (h[:k + 1].max() / e - 1) if d == 1 else (1 - l[:k + 1].min() / e)
    return settle(d, e, x, hold), how, hold, max(mfe, 0.0)


def daily_trend(T, C):
    """owner's rule: trend = last daily close vs the average of the last 20 daily closes (SMA20). Key = day number of the day just ended."""
    day = T // DAY
    chg = np.flatnonzero(np.diff(day))
    dc, dd = C[chg], day[chg]
    out = {}
    for n in range(19, len(dc)):
        out[int(dd[n])] = 1 if dc[n] > dc[n - 19:n + 1].mean() else -1
    return out


def coin(item):
    sym, rows = item
    T = np.array([r["t"] for r in rows], dtype=np.int64)
    H, Lo, O, C, Q = (np.array([r[k] for r in rows]) for k in "hlocq")
    dtr = daily_trend(T, C)
    res = {}
    for tf, k in TFS.items():
        o, h, l, c, q, ie = make_bars(T, H, Lo, O, C, Q, k)
        te = T[ie] + STEP
        warm = te < T0
        if warm.sum() < 150 or (~warm).sum() < 50: continue
        base = float((h - l)[warm].mean())
        qa = np.convolve(q, np.ones(20) / 20, mode="full")[:len(q)]
        for mult in MULTS:
            br = renko(c, base * mult)
            for strat in STRATS:
                lst = []
                for j in range(3, len(br)):
                    d, bi = br[j][0], br[j][3]
                    if j + 1 < len(br) and br[j + 1][3] == bi: continue
                    p = [b[0] for b in br[j - 3:j + 1]]
                    if strat == "rev": ok = p[3] == d and p[2] == -d and p[1] == -d
                    else: ok = p[3] == d and p[2] == -d and p[1] == d and p[0] == d
                    if not ok or te[bi] < T0: continue
                    i0 = int(ie[bi])
                    if i0 + 3 >= len(C): continue
                    e = C[i0] * (1 + d * SLIP)
                    sl = br[j - 1][2]
                    risk = d * (e - sl) / e
                    if not 0.006 <= risk <= 0.06: continue
                    spike = bi >= 20 and q[bi] >= 1.5 * qa[bi - 1]
                    rg = h[bi] - l[bi]
                    pin = rg > 0 and ((d == 1 and c[bi] > o[bi] and (min(o[bi], c[bi]) - l[bi]) >= 0.4 * rg) or (d == -1 and c[bi] < o[bi] and (h[bi] - max(o[bi], c[bi])) >= 0.4 * rg))
                    conf = bool(spike or pin)
                    tr = dtr.get(int(te[bi] // DAY) - 1, 0)
                    ctr = (tr != 0 and tr != d)
                    flip_i = None
                    for m in range(j + 1, len(br)):
                        if br[m][0] == -d: flip_i = int(ie[br[m][3]]); break
                    swing = (h[max(0, bi - 39):bi + 1].max() if d == 1 else l[max(0, bi - 39):bi + 1].min())
                    sw_ok = d * (swing - e) >= risk * e
                    r = {}
                    r["swing"] = sim(H, Lo, O, C, i0, d, e, sl, swing, None) if sw_ok else None
                    r["2R"] = sim(H, Lo, O, C, i0, d, e, sl, e * (1 + d * 2 * risk), None)
                    r["flip"] = sim(H, Lo, O, C, i0, d, e, sl, None, flip_i)
                    md = -d
                    mir = sim(H, Lo, O, C, i0, md, C[i0] * (1 + md * SLIP), C[i0] * (1 + md * SLIP) * (1 - md * risk), C[i0] * (1 + md * SLIP) * (1 + md * 2 * risk), None)
                    lst.append((int(te[bi]), d, risk, conf, ctr, r, mir))
                res[(tf, mult, strat)] = lst
    return sym, res


def st(tr):
    if not tr: return (0, 0, 0, 0, 0)
    n = len(tr)
    return (n, sum(1 for x in tr if x[0] > 0) / n * 100, sum(x[0] for x in tr) / n * 100, sum(x[0] for x in tr) * POS, sum(x[3] for x in tr) / n * 100)


def fmt(s): return f"| {s[0]} | {s[1]:.0f}% | {s[2]:+.2f}% | {s[3]:+.0f} |"


def path(tr):
    """one account, Rs 1000, one trade at a time, full equity as margin at 5x. tr: (t_entry, hold_h, net)"""
    eq, free = MARGIN, 0
    for t, hold, net in sorted(tr):
        if t < free: continue
        eq *= 1 + LEV * net
        free = t + hold * 3600000
        if eq <= 0: return 0.0
    return eq


def main():
    pairs = ["B-C%02d_USDT" % i for i in range(24)] if FAKE else L.dcx_pairs()
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(load, pairs) if r}
    raw = {s: r for s, r in raw.items() if s not in L.MAJ}
    print("coins", len(raw))
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(coin, sorted(raw.items())))
    syms = sorted(res)
    grp = {s: ("A" if i % 2 == 0 else "B") for i, s in enumerate(syms)}
    cfgs = [(tf, m, s, cf, ct, ex) for tf in TFS for m in MULTS for s in STRATS for cf in (0, 1) for ct in (0, 1) for ex in EXITS]

    def pick(cfg, g=None, d0=0, d1=TDAYS, mirror=False):
        tf, m, s, cf, ct, ex = cfg
        out = []
        for sym in syms:
            if g and grp[sym] != g: continue
            for t, d, risk, conf, ctr, r, mir in res[sym].get((tf, m, s), []):
                dd = (t - T0) // DAY
                if not d0 <= dd < d1: continue
                if cf and not conf: continue
                if ct and tf == "1h" and ctr: continue
                x = mir if mirror else r[ex]
                if x is None or (mirror and ex != "2R"): continue
                out.append((x[0], t, x[2], x[3], sym))
        return out
    P = ["# RENKO TEST (last 30 days, real CoinDCX 5m candles)" if not FAKE else "# RENKO TEST - FAKE RANDOM DATA, code check only", "",
         f"Coins {len(syms)} (BTC/ETH excluded). Rs 1000 margin at 5x = Rs 5000 per trade, fee {FEE*100:.3f}% + slippage {SLIP*100:.2f}% per side, funding included, loss capped at margin. SL = bottom of last opposite brick, risk 0.6-6%, max hold 72h.",
         "News / narrative reasons cannot be tested for the past (no news history is stored): this test is price + volume only.", "",
         "## 1. Kitna move pakda (every signal, no filter, exit = next opposite brick)", "",
         "| Time frame | Brick | Setup | Trades | Avg best move (MFE) | Avg risk | Win | Avg net | Rs (1 trade = Rs1000 5x) |", "|---|---|---|---|---|---|---|---|---|"]
    for tf in TFS:
        for m in MULTS:
            for s in STRATS:
                tr = pick((tf, m, s, 0, 0, "flip"))
                rk = [d for sym in syms for _, _, d, _, _, _, _ in res[sym].get((tf, m, s), [])]
                S = st(tr)
                P.append(f"| {tf} | {m}x | {s} | {S[0]} | {S[4]:.2f}% | {(np.mean(rk) * 100 if rk else 0):.2f}% | {S[1]:.0f}% | {S[2]:+.2f}% | {S[3]:+.0f} |")
    ranked = sorted([c for c in cfgs if len(pick(c, "A", 0, 15)) >= 25], key=lambda c: -st(pick(c, "A", 0, 15))[3])
    P += ["", "## 2. Honest test: choose on group A days 1-15, then judge", "",
          "| Rank | tf | brick | setup | conf | 1d rule | exit | A d1-15 (n/win/avg/Rs) | A d16-30 (n/win/avg/Rs) | B d16-30 (n/win/avg/Rs) | B all 30d Rs | Reverse side (control) A+B d16-30 Rs |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    both = 0
    for c in cfgs:
        if st(pick(c, "A", 15))[3] > 0 and st(pick(c, "B", 15))[3] > 0 and len(pick(c, "A", 15)) >= 10 and len(pick(c, "B", 15)) >= 10: both += 1
    for i, c in enumerate(ranked[:10], 1):
        a1, a2, b2, b = st(pick(c, "A", 0, 15)), st(pick(c, "A", 15)), st(pick(c, "B", 15)), st(pick(c))
        ctl = st(pick(c, None, 15, TDAYS, mirror=True))[3] if c[5] == "2R" else None
        f = lambda s: f"{s[0]}/{s[1]:.0f}%/{s[2]:+.2f}%/{s[3]:+.0f}"
        P.append(f"| {i} | {c[0]} | {c[1]}x | {c[2]} | {'yes' if c[3] else 'no'} | {'on' if c[4] else 'off'} | {c[5]} | {f(a1)} | {f(a2)} | {f(b2)} | {b[3]:+.0f} | {'-' if ctl is None else f'{ctl:+.0f}'} |")
    P += ["", f"Configs tested: {len(cfgs)}. Profitable BOTH on group A d16-30 and group B d16-30 (min 10 trades each): **{both}**. By luck alone about a quarter would pass, so judge by the table, not by one row.", "",
          "## 3. Rs 1000 at 5x, one account, one trade at a time, all coins, full 30 days (top 3 configs from table 2)", "", "| Rank | tf | brick | setup | exit | Trades taken | Rs 1000 became |", "|---|---|---|---|---|---|---|"]
    for i, c in enumerate(ranked[:3], 1):
        tr = [(t, h, n) for n, t, h, _, _ in pick(c)]
        eq = path(tr)
        taken, free = 0, 0
        for t, h, n in sorted(tr):
            if t >= free: taken += 1; free = t + h * 3600000
        P.append(f"| {i} | {c[0]} | {c[1]}x | {c[2]} | {c[5]} | {taken} | {eq:,.0f} |")
    P += ["", "Caution: a 30-day path is one sample. Picking the config AFTER seeing 30 days flatters it, which is why table 2 judges on unseen coins and days."]
    os.makedirs("lab_results", exist_ok=True)
    name = "renko_test_fake.md" if FAKE else "renko_test.md"
    open("lab_results/" + name, "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("\n".join(P))


if __name__ == "__main__":
    main()
