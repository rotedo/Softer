"""RENKO v2 (owner's rules), last 30 days, REAL CoinDCX 5m candles (GitHub Actions: lab46.yml). FAKE=1 = random data, code check only.
Costs: brokerage 0.07% + slippage 0.08% per side (no funding). Entry AND exit on Renko of 15m or 1h.
Trend rule: a 15m trade must follow the 1h Renko trend (colour of the last finished 1h brick); a 1h trade must follow the 1-day trend (last daily close vs average of last 20 daily closes).
Entries: REVERSAL (red,red,GREEN), PULLBACK (green,green,red,GREEN) or EMA9 CROSS (close crosses its 9-EMA; SL = last 5 bars low/high), mirrored for shorts.
SL = bottom of the last opposite brick (EMA entry: 5-bar low). Exit = next opposite brick or 2x risk. Rs1000 margin at 5x per trade.
Honest split: coins A/B x days 1-15/16-30 = 4 slices. -> lab_results/renko2_test.md (+ renko2_trades.csv)"""
import os, random, datetime as dt
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L

DAY, STEP = 86400000, 300000
FEE, SLIP = 0.0007, 0.0008   # owner: brokerage 0.07% + slippage 0.08% per side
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
    net = d * (x * (1 - d * SLIP) / e - 1) - 2 * FEE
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
    return settle(d, e, x, hold), how, hold, max(mfe, 0.0), int(i0 + 1 + k), x


def daily_trend(T, C):
    """owner's rule: trend = last daily close vs the average of the last 20 daily closes (SMA20). Key = day number of the day just ended."""
    day = T // DAY
    chg = np.flatnonzero(np.diff(day))
    dc, dd = C[chg], day[chg]
    out = {}
    for n in range(19, len(dc)):
        out[int(dd[n])] = 1 if dc[n] > dc[n - 19:n + 1].mean() else -1
    return out


def ema(c, n=9):
    a, out = 2 / (n + 1), np.empty(len(c))
    out[0] = c[0]
    for i in range(1, len(c)): out[i] = out[i - 1] + a * (c[i] - out[i - 1])
    return out


def coin(item):
    sym, rows = item
    T = np.array([r["t"] for r in rows], dtype=np.int64)
    H, Lo, O, C, Q = (np.array([r[k] for r in rows]) for k in "hlocq")
    dtr = daily_trend(T, C)
    o1, h1, l1, c1, q1, ie1 = make_bars(T, H, Lo, O, C, Q, 12)
    te1 = T[ie1] + STEP
    w1 = te1 < T0
    if w1.sum() < 150: return sym, {}
    br1 = renko(c1, float((h1 - l1)[w1].mean()))
    tb = np.array([te1[b[3]] for b in br1], dtype=np.int64); td = np.array([b[0] for b in br1])
    res = {}
    for tf, k in TFS.items():
        o, h, l, c, q, ie = make_bars(T, H, Lo, O, C, Q, k)
        te = T[ie] + STEP
        warm = te < T0
        if warm.sum() < 150 or (~warm).sum() < 50: continue
        base = float((h - l)[warm].mean())
        qa = np.convolve(q, np.ones(20) / 20, mode="full")[:len(q)]
        e9 = ema(c, 9)
        for mult in MULTS:
            br = renko(c, base * mult)
            bidx = np.array([b[3] for b in br]); bdir = np.array([b[0] for b in br])

            def trade(bi, d, sl):
                if te[bi] < T0: return None
                i0 = int(ie[bi])
                if i0 + 3 >= len(C): return None
                e = C[i0] * (1 + d * SLIP)
                risk = d * (e - sl) / e
                if not 0.006 <= risk <= 0.06: return None
                if tf == "15m":
                    n = int(np.searchsorted(tb, te[bi], side="right")) - 1
                    tr = int(td[n]) if n >= 0 else 0
                else:
                    tr = dtr.get(int(te[bi] // DAY) - 1, 0)
                m = np.flatnonzero((bidx > bi) & (bdir == -d))
                fl = int(ie[bidx[m[0]]]) if len(m) else None
                r = {"flip": sim(H, Lo, O, C, i0, d, e, sl, None, fl), "2R": sim(H, Lo, O, C, i0, d, e, sl, e * (1 + d * 2 * risk), None)}
                for kx, v in list(r.items()):
                    if v is not None: r[kx] = v[:4] + (int(T[min(v[4], len(T) - 1)]), v[5])
                return (int(te[bi]), d, risk, e, sl, tr == d, r)
            sig = {"rev": [], "pull": [], "ema": []}
            for j in range(3, len(br)):
                d, bi = br[j][0], br[j][3]
                if j + 1 < len(br) and br[j + 1][3] == bi: continue
                p = [b[0] for b in br[j - 3:j + 1]]
                if p[3] == d and p[2] == -d and p[1] == -d: sig["rev"].append((bi, d, br[j - 1][2]))
                if p[3] == d and p[2] == -d and p[1] == d and p[0] == d: sig["pull"].append((bi, d, br[j - 1][2]))
            for bi in range(10, len(c)):
                if c[bi - 1] <= e9[bi - 1] and c[bi] > e9[bi]: sig["ema"].append((bi, 1, float(l[bi - 4:bi + 1].min())))
                elif c[bi - 1] >= e9[bi - 1] and c[bi] < e9[bi]: sig["ema"].append((bi, -1, float(h[bi - 4:bi + 1].max())))
            for typ, lst in sig.items():
                out = [x for x in (trade(*s_) for s_ in lst) if x]
                res[(tf, mult, typ)] = out
    return sym, res


def path(tr):
    """one account, Rs1000, one trade at a time, full equity as margin at 5x. tr: (t_entry, hold_h, net)"""
    eq, free = MARGIN, 0
    for t, hold, net in sorted(tr):
        if t < free: continue
        eq *= 1 + LEV * net
        free = t + hold * 3600000
        if eq <= 0: return 0.0
    return eq


def path_fixed(tr, margin=200.0, cap=5):
    cash, openl, taken, skip = MARGIN, [], 0, 0
    for t, hold, net in sorted(tr):
        for x in [x for x in openl if x[0] <= t]:
            cash += x[1]; openl.remove(x)
        if cash - margin * len(openl) < margin or len(openl) >= cap: skip += 1; continue
        openl.append((t + hold * 3600000, margin + max(margin * LEV * net, -margin))); cash -= margin; taken += 1
    return cash + sum(x[1] for x in openl), taken, skip


def sane(rows):
    bad, prev = 0, rows[0]["c"]
    for r in rows:
        if r["l"] <= 0 or r["h"] / r["l"] > 1.25:
            r["o"] = r["h"] = r["l"] = r["c"] = prev; bad += 1
        prev = r["c"]
    return bad


TYP = {"rev": "ulta (reversal)", "pull": "pullback", "ema": "EMA9 cross"}
NM = {"flip": "agli ulti brick", "2R": "2x risk"}
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
ft = lambda ms: dt.datetime.fromtimestamp(ms / 1000, IST).strftime("%d %b %I:%M %p").lstrip("0")
pf = lambda x: f"{x:.6g}"


def label(c): return f"{c[0]} · brick {c[1]:g}x · {TYP[c[2]]} · exit {NM[c[3]]}"


def main():
    pairs = ["B-C%02d_USDT" % i for i in range(24)] if FAKE else L.dcx_pairs()
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(load, pairs) if r}
    raw = {s: r for s, r in raw.items() if s not in L.MAJ}
    bad = sum(sane(r) for r in raw.values())
    print("coins", len(raw), "glitch candles", bad)
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(coin, sorted(raw.items())))
    syms = sorted(s for s in res if res[s])
    grp = {s: ("A" if i % 2 == 0 else "B") for i, s in enumerate(syms)}
    cfgs = [(tf, m, typ, ex_) for tf in TFS for m in MULTS for typ in ("rev", "pull", "ema") for ex_ in ("flip", "2R") if not (typ == "ema" and ex_ == "2R" and m != 1.0)]

    def pick(cfg, trend=True, g=None, d0=0, d1=TDAYS):
        tf, m, typ, ex_ = cfg
        out = []
        for sym in syms:
            if g and grp[sym] != g: continue
            for t, d, risk, e, sl, okt, r in res[sym].get((tf, m, typ), []):
                if not d0 <= (t - T0) // DAY < d1: continue
                if trend and not okt: continue
                x = r[ex_]
                if x is None: continue
                out.append((x[0], t, x[2], sym, d, e, sl, x[4], x[5], x[1]))   # net, t, hold_h, sym, side, entry, sl, t_exit, px_exit, how
        return out
    rs = lambda tr: sum(x[0] for x in tr) * POS
    stats = []
    for c in cfgs:
        tr = pick(c)
        if not tr: continue
        sl_ = [pick(c, True, g, a, b) for g, a, b in (("A", 0, 15), ("A", 15, 30), ("B", 0, 15), ("B", 15, 30))]
        w = [x[0] for x in tr if x[0] > 0]; lo = [x[0] for x in tr if x[0] <= 0]
        stats.append((rs(tr), c, tr, len(w) / len(tr) * 100, (np.mean(w) * 100 if w else 0), (np.mean(lo) * 100 if lo else 0), sum(1 for s_ in sl_ if len(s_) >= 10 and rs(s_) > 0), [rs(s_) for s_ in sl_]))
    stats.sort(key=lambda z: -z[0])
    P = ["# RENKO v2 (pichhle 30 din, asli CoinDCX candles)" if not FAKE else "# RENKO v2 - FAKE RANDOM DATA, code check only", "",
         f"- Coins: {len(syms)} (BTC/ETH nahi). Kharcha: brokerage 0.07% + slippage 0.08% har taraf (entry aur exit). Funding nahi joda. Har trade = Rs 1000 margin x 5x = Rs 5000.",
         "- Entry aur exit Renko par: 15m aur 1h. 15m trade sirf 1 ghante ke Renko trend ki taraf (aakhri 1h brick ka rang). 1h trade sirf pichhle din ke trend ki taraf (din ka close vs pichhle 20 din ka average).",
         "- Entry 3 tarah: ulta (reversal), pullback, aur EMA9 cross (close 9-EMA ko trend ki disha me kaate). SL = aakhri ulti brick ke neeche (EMA entry me pichhli 5 bar ka low/high).",
         f"- Data safai: {bad} kharab candle seedhi ki. News/narrative ka purana data nahi, test sirf price par.",
         "- Rs ke aankde = us setup ke SAARE signals ka jod, ek account ka nahi.", "",
         "## 1. Saari setups (trend ke saath)", "",
         "| Setup | Trades | Win | Avg jeet | Avg haar | Kul Rs | 4 hisson me profit |", "|---|---|---|---|---|---|---|"]
    for z in stats:
        P.append(f"| {label(z[1])} | {len(z[2])} | {z[3]:.0f}% | {z[4]:+.1f}% | {z[5]:+.1f}% | {z[0]:+,.0f} | {z[6]}/4 |")
    P += ["", "4 hisse = coins ka A/B aadha-aadha x pehle/baad ke 15 din. 4/4 matlab har hisse me chali.", "",
          "## 2. Trend rule ka asar (top 3)", "", "| Setup | Trend ke saath | Bina trend rule ke |", "|---|---|---|"]
    for z in stats[:3]:
        a = pick(z[1], False)
        P.append(f"| {label(z[1])} | {z[0]:+,.0f} ({len(z[2])} trades) | {rs(a):+,.0f} ({len(a)} trades) |")
    rob = [z for z in stats if z[6] == 4]
    rob.sort(key=lambda z: -min(z[7]))
    best = (rob or stats)[0] if stats else None
    P += ["", "## 3. Rs 1000 ka account (5x), pure 30 din", "", "| Setup | Trades | Sab Rs1000 ek trade me | Rs200 har trade me (max 5 saath) |", "|---|---|---|---|"]
    for z in ((rob[:3] or stats[:3]) if stats else []):
        tr = [(t, h, n) for n, t, h, *_r in z[2]]
        fx, taken, skip = path_fixed(tr)
        P.append(f"| {label(z[1])} | {len(tr)} | Rs {path(tr):,.0f} | Rs {fx:,.0f} ({taken} liye, {skip} chhute) |")
    if best:
        z = best
        trs = sorted(z[2], key=lambda x: x[1])
        row = lambda x: f"| {x[3]} | {'LONG' if x[4] == 1 else 'SHORT'} | {ft(x[1])} | {pf(x[5])} | {ft(x[7])} | {pf(x[8])} | {x[0] * 100:+.1f}% | {x[0] * POS:+,.0f} |"
        hdr = ["| Coin | Side | Entry samay | Entry | Exit samay | Exit | Natija | Rs |", "|---|---|---|---|---|---|---|---|"]
        P += ["", f"## 4. Trade ki list: {label(z[1])}", "", f"{'4 hisson me chali' if z[6] == 4 else 'sabse zyada Rs wali (4 hisson me nahi chali)'}. Entry samay = us bar ka close jab signal bana. Exit samay = 5 minute ki candle jisme exit hua.", "",
              "### Pehle 12 trade (samay ke hisaab se)", ""] + hdr + [row(x) for x in trs[:12]]
        P += ["", "### 8 sabse bade jeet", ""] + hdr + [row(x) for x in sorted(trs, key=lambda x: -x[0])[:8]]
        P += ["", "### 8 sabse bade haar", ""] + hdr + [row(x) for x in sorted(trs, key=lambda x: x[0])[:8]]
        top5 = sum(sorted((x[0] for x in trs), reverse=True)[:max(1, len(trs) // 20)]) * POS
        P += ["", f"Top 5% trade ne akele Rs {top5:+,.0f} kamaye, kul Rs {z[0]:+,.0f} me se. Poori list: renko2_trades.csv (branch lab46)."]
        os.makedirs("lab_results", exist_ok=True)
        with open("lab_results/renko2_trades.csv", "w", encoding="utf-8") as f:
            f.write("coin,side,entry_time_ist,entry,exit_time_ist,exit,net_pct,rs\n")
            for x in trs: f.write(f"{x[3]},{'LONG' if x[4] == 1 else 'SHORT'},{ft(x[1])},{pf(x[5])},{ft(x[7])},{pf(x[8])},{x[0] * 100:.2f},{x[0] * POS:.0f}\n")
    os.makedirs("lab_results", exist_ok=True)
    name = "renko2_test_fake.md" if FAKE else "renko2_test.md"
    open("lab_results/" + name, "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("\n".join(P))


if __name__ == "__main__":
    main()
