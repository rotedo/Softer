"""COMBO v2 (lab48): lab47 + 7-day extension buckets + Rs1000 account sim (20% margin per trade, leverage so liquidation sits just beyond the SL, max 5 open).
Original lab47 doc: COMBO test (owner's request 12 Dec 2026): which Renko setup + extra filter gives the best RISK:REWARD, last 30 days, REAL CoinDCX candles (GitHub Actions lab47.yml).
Builds on lab46 (same data loader, Renko, costs 0.07% brokerage + 0.08% slippage per side, SL = far end of the last opposite brick, trend rule).
Setups: rev (red,red,GREEN), pull (green,green,red,GREEN), pb6 (run>=3, pullback 1-3 bricks, brick crosses back through the 6 EMA = the live alert PB), rev3 (first brick against a run>=3 = the live alert REV).
Timeframes 5m / 15m / 1h. Exits: next opposite brick, 2R, 3R. Filters: RSI (candles / Renko), EMA50 side, support-resistance touch, FVG touch, combinations.
Output in R (profit divided by risk), win rate, profit factor, 4 honest slices (coins A/B x first/second 15 days). FAKE=1 = random data, code check only."""
import os, datetime as dt
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab46 as B
from lab46 import STEP, DAY, SLIP, POS, T0, TDAYS, make_bars, renko, sim, ema, daily_trend, sane, load
L = B.L
TFS = {"5m": 1, "15m": 3, "1h": 12}
EXITS = ("flip", "2R", "3R")
TYPES = ("rev", "pull", "pb6", "rev3")
EMA_B = 6


def rsi_arr(x, n=14):
    out = np.full(len(x), np.nan)
    if len(x) <= n + 1:
        return out
    d = np.diff(x)
    g, l = np.maximum(d, 0), np.maximum(-d, 0)
    ag, al = g[:n].mean(), l[:n].mean()
    out[n] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    for i in range(n, len(d)):
        ag, al = (ag * (n - 1) + g[i]) / n, (al * (n - 1) + l[i]) / n
        out[i + 1] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def pivots(h, l, w=5):
    ph, pl = [], []
    for i in range(w, len(h) - w):
        if h[i] >= h[i - w:i + w + 1].max(): ph.append(i)
        if l[i] <= l[i - w:i + w + 1].min(): pl.append(i)
    return np.array(ph, dtype=int), np.array(pl, dtype=int)


def fvg_zones(h, l):
    bull, bear = [], []
    for k in range(2, len(h)):
        if l[k] > h[k - 2]: bull.append((k, float(h[k - 2]), float(l[k])))
        elif h[k] < l[k - 2]: bear.append((k, float(h[k]), float(l[k - 2])))
    return bull, bear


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
    day = T // DAY
    dchg = np.flatnonzero(np.diff(day))
    dcl, dkey = C[dchg], day[dchg]                  # close of each finished day, key = that day
    drsi = rsi_arr(dcl)
    res = {}
    for tf, k in TFS.items():
        o, h, l, c, q, ie = make_bars(T, H, Lo, O, C, Q, k)
        te = T[ie] + STEP
        warm = te < T0
        if warm.sum() < 150 or (~warm).sum() < 50: continue
        size = float((h - l)[warm].mean())
        br = renko(c, size)
        if len(br) < 12: continue
        bidx = np.array([b[3] for b in br]); bdir = np.array([b[0] for b in br]); bcl = np.array([b[2] for b in br])
        e6 = np.empty(len(bcl)); a = 2 / (EMA_B + 1); e6[0] = bcl[0]
        for i in range(1, len(bcl)): e6[i] = e6[i - 1] + a * (bcl[i] - e6[i - 1])
        rsi_r = rsi_arr(bcl)
        rsi_c = rsi_arr(c)
        e50 = ema(c, 50)
        ph, pl = pivots(h, l)
        bull, bear = fvg_zones(h, l)

        def feat(bi, j, d, e):
            f = {"rsi_c": float(rsi_c[bi]), "rsi_r": float(rsi_r[j]), "e50": 1 if c[bi] > e50[bi] else -1}
            near = 2 * size
            if d == 1:
                s = l[pl[(pl <= bi - 5) & (pl >= bi - 150)]] if len(pl) else []
                f["sr"] = int(len(s) > 0 and np.abs(s - e).min() <= near)
                zs = [z for z in bull if bi - 40 <= z[0] < bi and l[bi] <= z[2] and e >= z[1] and c[z[0] + 1:bi + 1].min(initial=z[1]) >= z[1]]
            else:
                s = h[ph[(ph <= bi - 5) & (ph >= bi - 150)]] if len(ph) else []
                f["sr"] = int(len(s) > 0 and np.abs(s - e).min() <= near)
                zs = [z for z in bear if bi - 40 <= z[0] < bi and h[bi] >= z[1] and e <= z[2] and c[z[0] + 1:bi + 1].max(initial=z[2]) <= z[2]]
            f["fvg"] = int(len(zs) > 0)
            return f

        def trade(j, d, sl):
            bi = br[j][3]
            if te[bi] < T0: return None
            i0 = int(ie[bi])
            if i0 + 3 >= len(C): return None
            e = C[i0] * (1 + d * SLIP)
            risk = d * (e - sl) / e
            if not 0.006 <= risk <= 0.06: return None
            if tf != "1h":
                n = int(np.searchsorted(tb, te[bi], side="right")) - 1
                tr = int(td[n]) if n >= 0 else 0
            else:
                tr = dtr.get(int(te[bi] // DAY) - 1, 0)
            m = np.flatnonzero((bidx > bi) & (bdir == -d))
            fl = int(ie[bidx[m[0]]]) if len(m) else None
            r = {"flip": sim(H, Lo, O, C, i0, d, e, sl, None, fl), "2R": sim(H, Lo, O, C, i0, d, e, sl, e * (1 + d * 2 * risk), None),
                 "3R": sim(H, Lo, O, C, i0, d, e, sl, e * (1 + d * 3 * risk), None)}
            r = {kx: (v[0], v[2]) if v is not None else None for kx, v in r.items()}
            f = feat(bi, j, d, e)
            f["trend"] = tr == d
            ii = max(0, i0 - 7 * 288)
            f["ext7"] = float(C[i0] / C[ii] - 1) * d                 # how much the coin already moved IN the trade direction in 7 days
            kd = int(np.searchsorted(dkey, int(te[bi] // DAY) - 1, side="right")) - 1
            f["rsi_d"] = float(drsi[kd]) if kd >= 0 else float("nan")
            return (int(te[bi]), d, risk, r, f)
        sig = {t: [] for t in TYPES}
        for j in range(8, len(br)):
            d = br[j][0]
            if j + 1 < len(br) and br[j + 1][3] == br[j][3]: continue
            p = [b[0] for b in br[j - 3:j + 1]]
            if p[3] == d and p[2] == -d and p[1] == -d: sig["rev"].append((j, d, br[j - 1][2]))
            if p[3] == d and p[2] == -d and p[1] == d and p[0] == d: sig["pull"].append((j, d, br[j - 1][2]))
            if all(br[j - 1 - x][0] == -d for x in range(3)): sig["rev3"].append((j, d, br[j - 1][2]))
            q_, pull = j - 1, 0
            while q_ >= 0 and br[q_][0] == -d and pull <= 3: pull, q_ = pull + 1, q_ - 1
            if 1 <= pull <= 3 and q_ >= 0:
                run = 0
                while q_ - run >= 0 and br[q_ - run][0] == d: run += 1
                if run >= 3:
                    pbk = range(j - pull, j)
                    cross = (bcl[j] < e6[j] and any(bcl[x] >= e6[x] for x in pbk)) if d == -1 else (bcl[j] > e6[j] and any(bcl[x] <= e6[x] for x in pbk))
                    if cross:
                        sl = min(bcl[x] for x in pbk) if d == 1 else max(bcl[x] for x in pbk)
                        sig["pb6"].append((j, d, float(sl)))
        for typ, lst in sig.items():
            res[(tf, typ)] = [x for x in (trade(*s_) for s_ in lst) if x]
    return sym, res


FILT = {
    "koi nahi": lambda f, d: True,
    "RSI candle trend ke saath": lambda f, d: (f["rsi_c"] > 50) if d == 1 else (f["rsi_c"] < 50),
    "RSI renko trend ke saath": lambda f, d: (f["rsi_r"] > 50) if d == 1 else (f["rsi_r"] < 50),
    "RSI ovrbought/oversold nahi": lambda f, d: (f["rsi_c"] < 70) if d == 1 else (f["rsi_c"] > 30),
    "RSI ulta zone (long<45, short>55)": lambda f, d: (f["rsi_c"] < 45) if d == 1 else (f["rsi_c"] > 55),
    "EMA50 trend ke saath": lambda f, d: f["e50"] == d,
    "Support/Resistance ke paas": lambda f, d: f["sr"] == 1,
    "FVG touch": lambda f, d: f["fvg"] == 1,
    "S/R ya FVG": lambda f, d: f["sr"] == 1 or f["fvg"] == 1,
    "7 din me <40% chala": lambda f, d: f["ext7"] < 0.40,
    "7 din me <20% chala": lambda f, d: f["ext7"] < 0.20,
    "RSI 1h aur 1d dono 65 se kam (long) / 35 se zyada (short)": lambda f, d: (f["rsi_c"] < 65 and f["rsi_d"] < 65) if d == 1 else (f["rsi_c"] > 35 and f["rsi_d"] > 35),
    "S/R + RSI nahi-extreme": lambda f, d: f["sr"] == 1 and ((f["rsi_c"] < 70) if d == 1 else (f["rsi_c"] > 30)),
}
TYP = {"rev": "ulta (red,red,GREEN)", "pull": "pullback", "pb6": "pullback + 6EMA cross (live PB)", "rev3": "pehli ulti brick (live REV)"}
NM = {"flip": "agli ulti brick", "2R": "2R", "3R": "3R"}
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def sess(t):
    h = dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).hour
    return "Asia (00-08 UTC)" if h < 8 else "London (08-13 UTC)" if h < 13 else "NewYork (13-21 UTC)" if h < 21 else "Raat (21-24 UTC)"


LEVCAP, MARGIN_PCT, MAXOPEN = 25, 0.20, 5


def account(tr, start=1000.0, mpct=None, maxopen=None, levcap=None):
    """tr items: (R, net, t_entry_ms, side, risk, sym, hold_h, ext7). 20% of current equity as margin, leverage = min(25, 0.9/risk) so liquidation is just beyond the SL,
    first come first served, max 5 open. Loss capped at the margin. -> (final Rs, trades taken, skipped, max drawdown %, worst single trade % of equity)"""
    mpct, maxopen, levcap = mpct or MARGIN_PCT, maxopen or MAXOPEN, levcap or LEVCAP
    cash, openl, taken, skip, peak, mdd, worst = start, [], 0, 0, start, 0.0, 0.0
    for R_, net, t, d, risk, sym, hold, ext in sorted(tr, key=lambda x: x[2]):
        for x in sorted([x for x in openl if x[0] <= t]):
            cash += x[1]; openl.remove(x)
            eq = cash + sum(y[2] for y in openl)
            peak = max(peak, eq); mdd = max(mdd, (peak - eq) / peak)
        eq = cash + sum(y[2] for y in openl)
        m = round(eq * mpct, 2)
        if len(openl) >= maxopen or cash < m or m < 1: skip += 1; continue
        lev = max(1.0, min(levcap, 0.9 / risk))
        back = m * (1 + max(lev * net, -1.0))
        worst = max(worst, -(back - m) / eq if back < m else 0)
        openl.append((t + hold * 3600000, back, m)); cash -= m; taken += 1
    for x in openl: cash += x[1]
    return cash, taken, skip, mdd * 100, worst * 100


def main():
    pairs = ["B-C%02d_USDT" % i for i in range(24)] if B.FAKE else L.dcx_pairs()
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(load, pairs) if r}
    raw = {s: r for s, r in raw.items() if s not in L.MAJ}
    bad = sum(sane(r) for r in raw.values())
    print("coins", len(raw), "glitch", bad)
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(coin, sorted(raw.items())))
    syms = sorted(s for s in res if res[s])
    grp = {s: ("A" if i % 2 == 0 else "B") for i, s in enumerate(syms)}

    def pick(tf, typ, ex_, fl, g=None, d0=0, d1=TDAYS):
        out = []
        for sym in syms:
            if g and grp[sym] != g: continue
            for t, d, risk, r, f in res[sym].get((tf, typ), []):
                if not d0 <= (t - T0) // DAY < d1 or not f["trend"] or r[ex_] is None: continue
                if not (f["rsi_c"] == f["rsi_c"] and f["rsi_r"] == f["rsi_r"]): continue
                if not FILT[fl](f, d): continue
                out.append((r[ex_][0] / risk, r[ex_][0], t, d, risk, sym, r[ex_][1], f["ext7"]))     # R, net, time, side, risk, coin, hold_h
        return out
    stats = []
    for tf in TFS:
        for typ in TYPES:
            for ex_ in EXITS:
                for fl in FILT:
                    tr = pick(tf, typ, ex_, fl)
                    if len(tr) < 60: continue
                    sl_ = [pick(tf, typ, ex_, fl, g, a, b) for g, a, b in (("A", 0, 15), ("A", 15, 30), ("B", 0, 15), ("B", 15, 30))]
                    R = np.array([x[0] for x in tr]); w, lo = R[R > 0], R[R <= 0]
                    pf_ = w.sum() / -lo.sum() if len(lo) and lo.sum() < 0 else 99.0
                    pos = sum(1 for s_ in sl_ if len(s_) >= 10 and np.mean([x[0] for x in s_]) > 0)
                    stats.append({"tf": tf, "typ": typ, "ex": ex_, "fl": fl, "n": len(tr), "win": len(w) / len(R) * 100, "avgR": R.mean(), "pf": pf_, "totR": R.sum(),
                                  "pos": pos, "minS": min(np.mean([x[0] for x in s_]) if len(s_) >= 10 else -9 for s_ in sl_), "tr": tr,
                                  "hold": float(np.mean([x[6] for x in tr]))})
    P = ["# COMBO v3: Renko setup + RSI / S-R / FVG / EMA (pichhle 30 din, asli CoinDCX candles)" if not B.FAKE else "# COMBO test - FAKE RANDOM DATA, code check only", "",
         f"- Coins: {len(syms)} (BTC/ETH nahi). Kharcha: brokerage 0.07% + slippage 0.08% har taraf. Funding nahi joda. Result R me: 1R = us trade ka SL wala risk. +2R = risk ka 2 guna kamaya.",
         "- Trend rule: 5m/15m trade 1h Renko ke rang ke saath, 1h trade din ke trend (SMA20) ke saath. SL = aakhri ulti brick ka door wala sira.",
         f"- Data safai: {bad} kharab candle. 5m me bricks chhote hote hain: SL 0.6%-6% wala filter bahut trades hata deta hai.",
         "- Sirf price par test: news/narrative ka purana data nahi. Order block abhi nahi (LuxAlgo code aane ke baad).",
         "- AGAH: 3 timeframe x 4 setup x 3 exit x 10 filter = 360 mel. Itne mel me upar wale kuch sirf kismat se dikhte hain, isliye '4 hisso me profit' wali shart zaroori hai.", "",
         "## 1. Sabse achhe (kam se kam 150 trades, 4 me se 3+ hisso me profit), avg R ke hisaab se", "",
         "| TF | Setup | Filter | Exit | Trades | Win | Avg R | Profit factor | Kul R | Hisse | Avg hold |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    good = sorted([s for s in stats if s["n"] >= 150 and s["pos"] >= 3], key=lambda s: -s["avgR"])
    for s in good[:20]:
        P.append(f"| {s['tf']} | {TYP[s['typ']]} | {s['fl']} | {NM[s['ex']]} | {s['n']} | {s['win']:.0f}% | {s['avgR']:+.2f} | {s['pf']:.2f} | {s['totR']:+.0f} | {s['pos']}/4 | {s['hold']:.1f} ghanta |")
    if not good: P.append("| koi nahi | | | | | | | | | | |")
    P += ["", "## 2. Filter ka asar (har setup, exit = agli ulti brick, 15m aur 1h): Avg R", "", "| Setup | TF | " + " | ".join(FILT) + " |", "|---|---|" + "---|" * len(FILT)]
    for typ in TYPES:
        for tf in ("15m", "1h"):
            cells = []
            for fl in FILT:
                s = next((x for x in stats if (x["tf"], x["typ"], x["ex"], x["fl"]) == (tf, typ, "flip", fl)), None)
                cells.append(f"{s['avgR']:+.2f} ({s['n']})" if s else "-")
            P.append(f"| {TYP[typ]} | {tf} | " + " | ".join(cells) + " |")
    P += ["", "## 3. Live alert wale setup (PB / REV) ka sach, koi filter nahi", "", "| TF | Setup | Exit | Trades | Win | Avg R | Profit factor | Hisse |", "|---|---|---|---|---|---|---|---|"]
    for tf in TFS:
        for typ in ("pb6", "rev3"):
            for ex_ in EXITS:
                s = next((x for x in stats if (x["tf"], x["typ"], x["ex"], x["fl"]) == (tf, typ, ex_, "koi nahi")), None)
                if s: P.append(f"| {tf} | {TYP[typ]} | {NM[ex_]} | {s['n']} | {s['win']:.0f}% | {s['avgR']:+.2f} | {s['pf']:.2f} | {s['pos']}/4 |")
    if good:
        b = good[0]
        P += ["", f"## 4. Session ka asar: {b['tf']} · {TYP[b['typ']]} · {b['fl']} · exit {NM[b['ex']]}", "", "| Session | Trades | Win | Avg R |", "|---|---|---|---|"]
        for nm in ("Asia (00-08 UTC)", "London (08-13 UTC)", "NewYork (13-21 UTC)", "Raat (21-24 UTC)"):
            x = [t for t in b["tr"] if sess(t[2]) == nm]
            if x:
                R = np.array([t[0] for t in x])
                P.append(f"| {nm} | {len(x)} | {(R > 0).mean() * 100:.0f}% | {R.mean():+.2f} |")
    # ---- 5. 7 din ka chadhav (jo coin pehle hi chadh chuka) ----
    P += ["", "## 5. Coin 7 din me trade ki disha me kitna chal chuka tha (1h pullback, exit 3R, koi filter nahi): avg R", "", "| 7 din ka move | Trades | Win | Avg R | Profit factor |", "|---|---|---|---|---|"]
    base = next((x for x in stats if (x["tf"], x["typ"], x["ex"], x["fl"]) == ("1h", "pull", "3R", "koi nahi")), None)
    if base:
        for nm, a, b in (("ulta (-ve)", -9, 0), ("0 se 20%", 0, .2), ("20 se 40%", .2, .4), ("40 se 80%", .4, .8), ("80% se zyada", .8, 99)):
            x = [t for t in base["tr"] if a <= t[7] < b]
            if len(x) >= 10:
                R = np.array([t[0] for t in x]); w, lo = R[R > 0], R[R <= 0]
                P.append(f"| {nm} | {len(x)} | {(R > 0).mean() * 100:.0f}% | {R.mean():+.2f} | {(w.sum() / -lo.sum() if len(lo) and lo.sum() < 0 else 99):.2f} |")
    # ---- 6. Rs1000 account ----
    P += ["", "## 6. Rs1000 account, har trade me 20% kaptal, leverage = SL ke hisaab se (max 25x), ek saath max 5 trade, pure 30 din", "",
          "| TF | Setup | Filter | Exit | Signals | Liye | Chhute | Rs1000 se bana | Max girawat | Sabse bada ek haar |", "|---|---|---|---|---|---|---|---|---|---|"]
    pick_ = [s for s in good[:6]] + [s for s in stats if (s["tf"], s["typ"], s["ex"], s["fl"]) in (("1h", "pb6", "3R", "koi nahi"), ("1h", "pb6", "3R", "7 din me <40% chala"), ("1h", "pull", "3R", "7 din me <40% chala"), ("1h", "pull", "3R", "7 din me <20% chala"), ("15m", "pull", "flip", "koi nahi"))]
    seen_ = set()
    for s in pick_:
        key_ = (s["tf"], s["typ"], s["ex"], s["fl"])
        if key_ in seen_: continue
        seen_.add(key_)
        fin, tk, sk, dd, wr = account(s["tr"])
        P.append(f"| {s['tf']} | {TYP[s['typ']]} | {s['fl']} | {NM[s['ex']]} | {s['n']} | {tk} | {sk} | Rs {fin:,.0f} | -{dd:.0f}% | -{wr:.0f}% |")
    P += ["", "Leverage = min(25, 0.9 / SL%): liquidation SL se thoda door. SL ke baad slippage/gap me asli liquidation pehle ho sakta hai. Funding nahi joda. Signals bahut hain (~25 roz): pehle aaye hue liye gaye, baki chhute."]
    # ---- 7. Kam size ka hisaab (same signals) ----
    P += ["", "## 7. Kam size: Rs1000 account, leverage = min(max, 0.9/SL%), pure 30 din", "",
          "| Setup | Margin har trade me | Ek saath max | Leverage max | Liye | Rs1000 se bana | Max girawat |", "|---|---|---|---|---|---|---|"]
    for key_ in (("1h", "pull", "3R", "7 din me <20% chala"), ("1h", "pull", "3R", "koi nahi"), ("1h", "pb6", "3R", "7 din me <20% chala")):
        s = next((x for x in stats if (x["tf"], x["typ"], x["ex"], x["fl"]) == key_), None)
        if not s: continue
        for mp, mo, lc in ((0.20, 5, 25), (0.10, 5, 25), (0.05, 5, 25), (0.05, 3, 25), (0.10, 3, 10), (0.05, 5, 10), (0.02, 5, 25)):
            fin, tk, sk, dd, wr = account(s["tr"], 1000.0, mp, mo, lc)
            P.append(f"| {s['tf']} {TYP[s['typ']]} · {s['fl']} · {NM[s['ex']]} | {mp * 100:.0f}% | {mo} | {lc}x | {tk} | Rs {fin:,.0f} | -{dd:.0f}% |")
    os.makedirs("lab_results", exist_ok=True)
    with open("lab_results/combo3_trades.csv", "w", encoding="utf-8") as f:
        f.write("tf,setup,filter,exit,coin,side,entry_ms,risk_pct,net_pct,R,hold_h,ext7_pct\n")
        for key_ in (("1h", "pull", "3R", "koi nahi"), ("1h", "pb6", "3R", "koi nahi")):
            s = next((x for x in stats if (x["tf"], x["typ"], x["ex"], x["fl"]) == key_), None)
            for x in (s["tr"] if s else []):
                f.write(f"{key_[0]},{key_[1]},{key_[3]},{key_[2]},{x[5]},{'LONG' if x[3] == 1 else 'SHORT'},{x[2]},{x[4] * 100:.2f},{x[1] * 100:.2f},{x[0]:.2f},{x[6]:.1f},{x[7] * 100:.0f}\n")
    os.makedirs("lab_results", exist_ok=True)
    name = "combo3_test_fake.md" if B.FAKE else "combo3_test.md"
    open("lab_results/" + name, "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("\n".join(P))


if __name__ == "__main__":
    main()
