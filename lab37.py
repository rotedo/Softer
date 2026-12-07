"""Smart-money / price-action confluence test on REAL CoinDCX candles, 90 days (GitHub Actions: lab37.yml).
Concepts: swing structure (HH/HL), BOS, MSS/CHoCH, CISD, FVG, IFVG, order block (supply/demand), liquidity sweep, S/R bounce + flip, trendline,
order flow proxy = volume spike. A signal needs a LOCATION (fvg/ifvg/ob/sr/flip/trendline) + a green/red rejection candle; the other concepts add to its score.
Chosen only on group A days 1-60, judged on group A days 61-90 and group B. Risk model: Rs 1000, Rs 200 risk per trade (20% margin, leverage so the stop = liquidation of that margin), max 5 open.
-> lab_results/smc_test.md"""
import os, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L, lab32 as M32, lab33 as G, lab34 as P

L.T0 = L.NOW - 90 * L.DAY
L.FEE, L.SLIP = 0.0008, 0.001
P.LEV = 1.0                         # trade() now returns the net return on the POSITION; R = that / risk
B1, B2 = L.T0 + 30 * L.DAY, L.T0 + 60 * L.DAY
RRS, K = P.RRS, 3
LOC = {"fvg", "ifvg", "ob", "sr", "flip", "trendline"}
REQ = ((), ("mss",), ("sweep",), ("vol",), ("trend",), ("cisd",), ("mss", "vol"), ("sweep", "vol"))


def longs(o, h, l, c, q, idx):
    """bullish setups on closed bars only -> [(bar i, stop, tags)]"""
    n, out, ph, pl, fv, obs = len(c), [], [], [], [], []
    last = {"mss": -999, "bos": -999, "cisd": -999, "sweep": -999}
    for i in range(60, n):
        j = i - K
        if h[j] == h[j - K:i + 1].max(): ph.append((j, h[j]))
        if l[j] == l[j - K:i + 1].min(): pl.append((j, l[j]))
        atr = float(np.mean(h[i - 14:i] - l[i - 14:i]))
        if atr <= 0 or idx[i] < 288 * 3 or len(ph) < 2 or len(pl) < 2: continue
        if l[i] > h[i - 2] and l[i] - h[i - 2] > 0.3 * atr: fv.append(dict(k="bull", lo=h[i - 2], hi=l[i], t=i, inv=-1))
        if h[i] < l[i - 2] and l[i - 2] - h[i] > 0.3 * atr: fv.append(dict(k="bear", lo=h[i], hi=l[i - 2], t=i, inv=-1))
        fv = [z for z in fv if i - z["t"] <= 100 and not (z["k"] == "bull" and c[i] < z["lo"])][-40:]
        for z in fv:
            if z["k"] == "bear" and z["inv"] < 0 and z["t"] < i - 1 and c[i] > z["hi"]: z["inv"] = i
        pph = ph[-1][1]
        if c[i] > pph >= c[i - 1] and i - ph[-1][0] < 100:                      # break of the last swing high
            dn = ph[-2][1] > ph[-1][1] and pl[-2][1] > pl[-1][1]
            last["mss" if dn else "bos"] = i
            p = pl[-1][0]
            for m in range(min(p + 1, i - 1), max(0, p - 6), -1):
                if c[m] < o[m]: obs.append(dict(lo=l[m], hi=h[m], t=i)); break
        obs = [z for z in obs if i - z["t"] <= 100 and c[i] >= z["lo"]][-10:]
        r = 0
        while c[i - 1 - r] < o[i - 1 - r] and r < 12: r += 1
        if r >= 2 and c[i] > o[i - r]: last["cisd"] = i
        if l[i] < pl[-1][1] and c[i] > pl[-1][1] and i - pl[-1][0] < 80: last["sweep"] = i
        if not (c[i] > o[i] and c[i] > (h[i] + l[i]) / 2): continue
        tags, zl = set(), []
        near = lambda lo, hi: l[i] <= hi and l[i] >= lo - 0.3 * atr and c[i] > lo
        for z in fv:
            if z["k"] == "bull" and z["t"] < i and near(z["lo"], z["hi"]): tags.add("fvg"); zl.append(z["lo"])
            if z["k"] == "bear" and z["inv"] >= 0 and i > z["inv"] and i - z["inv"] <= 80 and near(z["lo"], z["hi"]): tags.add("ifvg"); zl.append(z["lo"])
        for z in obs:
            if near(z["lo"], z["hi"]): tags.add("ob"); zl.append(z["lo"])
        td = lambda p: l[i] - p <= 0.4 * atr and c[i] > p and l[i] - p > -0.8 * atr
        if any(td(p) for k, p in pl[-12:] if i - k < 120): tags.add("sr")
        if any(td(p) and (c[k:i - 1] > p + 0.8 * atr).any() for k, p in ph[-12:] if i - k < 120): tags.add("flip")
        (k1, p1), (k2, p2) = pl[-2], pl[-1]
        if p2 > p1 and i - k2 < 80 and td(p2 + (p2 - p1) / (k2 - k1) * (i - k2)): tags.add("trendline")
        if not tags & LOC: continue
        if ph[-1][1] > ph[-2][1] and pl[-1][1] > pl[-2][1]: tags.add("trend")
        for key in ("mss", "bos"):
            if i - last[key] <= 40: tags.add(key)
        if i - last["cisd"] <= 30: tags.add("cisd")
        if i - last["sweep"] <= 20: tags.add("sweep")
        if q[i] >= 1.5 * float(np.mean(q[i - 20:i])): tags.add("vol")
        out.append((i, min([l[i]] + zl) - 0.3 * atr, frozenset(tags)))
    return out


def work(a):
    s, rows = a
    H, Lo, O, C = (np.array([r[k] for r in rows]) for k in "hloc")
    T = [r["t"] for r in rows]
    out = {}
    for tf in ("15m", "1h"):
        b = P.bars(rows, L.TFS[tf])
        if len(b) < 200: continue
        o, h, l, c, q, idx = (np.array(x) for x in zip(*b)); idx = idx.astype(int)
        for side, d, arr in (("LONG", 1, (o, h, l, c)), ("SHORT", -1, (-o, -l, -h, -c))):
            for bi, stop, tags in longs(*arr, q, idx):
                i = int(idx[bi]); stop *= d
                if T[i] < L.T0 or i + 2 >= len(rows): continue
                risk = d * (C[i] * (1 + d * L.SLIP) - stop) / C[i]
                if not 0.015 <= risk <= 0.12: continue
                res = [P.trade(H, Lo, O, C, i, side, stop, rr) for rr in RRS]
                if all(len(H) - i - 1 >= L.HOLD or r[2] != 0 for r in res):
                    out.setdefault(tf, []).append((T[i] + L.STEP, s, risk, tags, res, side))
    return s, out


def merge(res, syms):
    m = {}
    for s in syms:
        for k, v in res.get(s, {}).items(): m.setdefault(k, []).extend(v)
    for v in m.values(): v.sort(key=lambda e: e[0])
    return m


def select(data, p, extra=None):
    tf, mt, req, ms, sess, x = p
    free, out = {}, []
    for t, s, risk, tags, res, side in data.get(tf, []):
        if risk > ms or len(tags) < mt or not set(req) <= tags or not G.in_sess(t, sess) or (extra and extra not in tags): continue
        if t >= free.get(s, 0):
            free[s] = t + res[x][1] * L.STEP
            out.append((t, s, res[x][0] / risk, res[x][1], risk))
    return out


def stats(tr):
    if not tr: return 0, 0.0, 0.0
    r = np.array([e[2] for e in tr]); return len(r), float((r > 0).mean()), float(r.mean())


def choose(A):
    found, tried, seen = [], 0, set()
    for tf in sorted(A):
        for mt in (1, 2, 3, 4):
            for req in REQ:
                for ms in (0.05, 0.08, 0.12):
                    for sess in range(len(G.SESS)):
                        for x in range(len(RRS)):
                            p = (tf, mt, req, ms, sess, x); tried += 1
                            s = [e for e in select(A, p) if e[0] < B2 - 3 * L.DAY]
                            a, b = [e for e in s if e[0] < B1], [e for e in s if e[0] >= B1]
                            if min(len(a), len(b)) < 20: continue
                            (_, wa, ea), (_, wb, eb) = stats(a), stats(b)
                            if min(ea, eb) <= 0.05 or min(wa, wb) < 0.40: continue
                            sig = hash(tuple((e[0], e[1]) for e in s))
                            if sig in seen: continue
                            seen.add(sig); found.append((min(ea, eb) * len(s) ** 0.5, p))
    found.sort(key=lambda r: -r[0])
    return [p for _, p in found[:5]], len(found), tried


HEAD = ["| Test | Trades | Win/Loss | Win % | Avg R | Total R | Rs 1000 became | Max drawdown |", "|---|---|---|---|---|---|---|---|"]


def line(name, tr):
    if not tr: return f"| {name} | 0 | - | - | - | - | - | - |"
    n, w, gp, gl, eq, dd = P.account(tr, 0.2)
    r = np.array([e[2] for e in tr])
    return f"| {name} | {n} | {w}/{n-w} | {100*w/max(1,n):.0f}% | {r.mean():+.2f} | {r.sum():+.1f} | Rs {eq:,.0f} | {100*dd:.0f}% |"


def probe():
    out = []
    for name, u in (("Binance OI history", "https://fapi.binance.com/futures/data/openInterestHist?symbol=BTCUSDT&period=5m&limit=5"),
                    ("Bybit OI history", "https://api.bybit.com/v5/market/open-interest?category=linear&symbol=BTCUSDT&intervalTime=5min&limit=5")):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "x"}), timeout=15) as r: out.append(f"{name}: reachable (HTTP {r.status})")
        except urllib.error.HTTPError as e: out.append(f"{name}: HTTP {e.code}")
        except Exception as e: out.append(f"{name}: {str(e)[:50]}")
    return out


def run(raw):
    ga, gb, _ = G.groups({s: r for s, r in raw.items() if s not in L.MAJ})
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        res = dict(ex.map(work, [(s, raw[s]) for s in ga + gb]))
    A, B = merge(res, ga), merge(res, gb)
    top, nf, tried = choose(A)
    TAGS = ("fvg", "ifvg", "ob", "sr", "flip", "trendline", "trend", "mss", "bos", "cisd", "sweep", "vol")
    Pm = ["# SMART MONEY / PRICE ACTION CONFLUENCE TEST (real CoinDCX, 90 days)", "", f"{L.ist(L.T0)} to {L.ist(L.NOW)} IST | Rs 1000 account, Rs 200 risk per trade (20% margin, leverage = 1/stop distance), max 5 open | fee 0.08% + slippage 0.10% per side | funding",
          f"Combinations tried {tried:,}, passed {nf}. Chosen on group A days 1-60 only (win >= 40% and positive expectancy in both 30-day halves).", "",
          "Order flow: volume spike (>= 1.5x the 20-bar average) is tested. Open interest: " + "; ".join(probe()) + ". CoinDCX candles carry no OI history, so OI is not in the rules.", ""]
    combo = [[], [], []]
    for n, p in enumerate(top, 1):
        tf, mt, req, ms, sess, x = p
        a, b = select(A, p), select(B, p)
        parts = ([e for e in a if e[0] < B2 - 3 * L.DAY], [e for e in a if e[0] >= B2], b)
        for c, v in zip(combo, parts): c.extend(v)
        Pm += [f"## S{n}: {tf} | at least {mt} concepts | must include {', '.join(req) or 'nothing extra'} | max SL {ms*100:.0f}% | {G.SESS[sess][0]} | target {RRS[x]}R", ""] + HEAD
        Pm += [line("A days 1-60 (chosen here)", parts[0]), line("A days 61-90 (new time)", parts[1]), line("B 90 days (new coins)", b), line("B last 30 days", [e for e in b if e[0] >= B2])] + [""]
    if top:
        for c in combo: c.sort(key=lambda e: e[0])
        Pm += ["## All chosen setups together", ""] + HEAD + [line("A days 1-60", combo[0]), line("A days 61-90", combo[1]), line("B 90 days", combo[2]), line("B last 30 days (the honest month)", [e for e in combo[2] if e[0] >= B2])] + [""]
    else:
        Pm += ["No setup passed the group A filter (win >= 40% and positive expectancy in both halves).", ""]
    Pm += ["## Each concept alone, no selection (group B, 90 days, target 1.5R, both sides, 15m + 1h)", ""] + HEAD
    allB = {tf: B.get(tf, []) for tf in ("15m", "1h")}
    for tag in (None,) + TAGS:
        tr = []
        for tf in allB: tr += select(allB, (tf, 1, (), 0.12, 0, 1), tag)
        tr.sort(key=lambda e: e[0]); Pm.append(line(tag or "any signal", tr))
    Pm += ["", "## By number of concepts present (group B, 90 days, target 1.5R)", ""] + HEAD
    for mt in (1, 2, 3, 4, 5):
        tr = []
        for tf in allB: tr += select(allB, (tf, mt, (), 0.12, 0, 1))
        tr.sort(key=lambda e: e[0]); Pm.append(line(f"{mt}+ concepts", tr))
    return "\n".join(Pm) + "\n"


def main():
    with ThreadPoolExecutor(5) as ex:
        raw = {s: r for s, r in ex.map(M32.load, L.dcx_pairs()) if r}
    if len(raw) < int(os.environ.get("L37_MIN", 150)): raise RuntimeError(f"only {len(raw)} coins")
    txt = run(raw)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/smc_test.md", "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
