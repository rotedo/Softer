"""30-DAY PUMP STUDY on REAL data (GitHub Actions only: .github/workflows/lab30.yml). Candles: CoinDCX futures 5m.
Extra data: Binance Vision (taker buy, trade count, open interest, funding, order-book depth bands). CoinGecko: category, market cap.
Writes lab_results/pump30_1_summary.md, pump30_2_connection.md, pump30_3_backtest.md. Signals only past data; pump labels are the answer key."""
import bisect, csv, datetime as dt, io, json, os, random, statistics as st, sys, time, traceback, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import pump_multi as MU, pump_vision as VI
import signals10 as S10
from lab30_triggers import extra_triggers

PUB = "https://public.coindcx.com"
DAY = 86400000
STEP = 300000
NOW = int(os.environ.get("L30_NOW", time.time() * 1000)) // STEP * STEP
T0 = NOW - 30 * DAY                 # study window
TSPLIT = NOW - 10 * DAY             # choose settings before this, judge honestly after it
WARM = 8                            # warm-up days
HOLD = 864                          # max hold: 72h in 5m candles
MARGIN, LEV = 400.0, 5.0
POS = MARGIN * LEV
FEE, SLIP, FUND8 = 0.00059, 0.001, 0.0001   # per side fee (incl GST), per side slippage, funding per 8h
SLS, TPS = (0.03, 0.05, 0.08, 0.12), (0.10, 0.20, 0.50, 99.0)
TRAILS = ((99.0, 0.0), (0.05, 0.05), (0.10, 0.08), (0.20, 0.15))   # (activate after +x, trail distance)
EXITS = [(s, p, tr) for s in SLS for p in TPS for tr in TRAILS]
VOLG, LATEG, LIQG = (0, 3, 5, 10), (0.15, 0.30, 1.0), (1e5, 1e6, 5e6)
TFS = {"5m": 1, "15m": 3, "1h": 12}
MAJ = {"BTC", "ETH"}


def ex_name(e):
    s, p, (a, d) = EXITS[e]
    return f"SL {s*100:.0f}% | target {'koi nahi' if p > 9 else '+%d%%' % round(p*100)} | trailing {'off' if a > 9 else '+%d%% ke baad %d%% peeche' % (round(a*100), round(d*100))}"


def ist(ms):
    return time.strftime("%d-%b %I:%M %p", time.gmtime((ms + 19800000) / 1000))


def GET(url, tries=4):
    err = None
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 lab30"}), timeout=30))
        except Exception as e:
            err = e
            time.sleep(2 + 4 * k)
    raise err


def dcx_pairs():
    d = GET("https://api.coindcx.com/exchange/v1/derivatives/futures/data/active_instruments?margin_currency_short_name[]=USDT")
    ps = [p if isinstance(p, str) else (p.get("pair") or p.get("symbol")) for p in d]
    return sorted(p for p in ps if p and p.startswith("B-") and p.endswith("_USDT"))


def dcx_candles(pair):
    out, a, step = {}, (T0 - WARM * DAY) // 1000, 800 * 300
    end = NOW // 1000
    while a < end:
        b = min(end, a + step)
        d = GET(f"{PUB}/market_data/candlesticks?pair={pair}&from={a}&to={b}&resolution=5&pcode=f")
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"])
            t = t if t > 1e11 else t * 1000
            o, h, l, c, v = (float(k[x]) for x in ("open", "high", "low", "close", "volume"))
            if min(o, h, l, c) > 0 and t + STEP <= NOW:
                out[t] = {"t": t, "o": o, "h": h, "l": l, "c": c, "v": v, "q": v * c}
        a = b
    return [out[t] for t in sorted(out)]


def enrich(sym, rows):
    """add Binance taker-buy share, trade count, open interest, taker ratio, funding (as known at that time)"""
    d0 = dt.datetime.fromtimestamp(rows[0]["t"] / 1000, dt.timezone.utc).date()
    d1 = dt.datetime.fromtimestamp(NOW / 1000, dt.timezone.utc).date() - dt.timedelta(days=1)
    bn = []
    for name in (sym + "USDT", "1000" + sym + "USDT"):
        if VI._klines(name, d1 - dt.timedelta(days=1)):
            bn, _ = VI.fetch(name, d0, d1)
            break
    m = {r["t"]: r for r in bn}
    for r in rows:
        b = m.get(r["t"])
        r["tb"] = r["v"] * (b["tb"] / b["v"]) if b and b["v"] > 0 else r["v"] * 0.5
        r["n"] = b["n"] if b else 0
        r["oi"] = b["oi"] if b else None
        r["fr"] = b["fr"] if b else None
        r["bn"] = bool(b)
    return bool(bn)


def load_one(pair):
    sym = pair[2:-5]
    try:
        rows = dcx_candles(pair)
        if len(rows) < 600:
            return sym, None, False
        try:
            has = enrich(sym, rows)
        except Exception:
            has = False
            for r in rows:
                r.update(tb=r["v"] * 0.5, n=0, oi=None, fr=None, bn=False)
        return sym, rows, has
    except Exception as e:
        print("fail", sym, type(e).__name__, str(e)[:80], flush=True)
        return sym, None, False


# ---------------- pumps ----------------
def episodes(rows, need=0.5):
    n = len(rows)
    h = np.array([r["h"] for r in rows])
    l = np.array([r["l"] for r in rows])
    t = [r["t"] for r in rows]
    i, out = bisect.bisect_left(t, T0), []
    while i < n - 2:
        seg = h[i + 1:i + 1 + HOLD]
        if seg.max() >= l[i] * (1 + need):
            j = i + 1 + int(seg.argmax())
            while True:
                nx = h[j + 1:j + 289]
                if len(nx) and nx.max() > h[j]:
                    j = j + 1 + int(nx.argmax())
                else:
                    break
            s = i + int(l[i:j].argmin())
            # real start = last candle before the top that was still within 5% of the bottom
            near = np.nonzero(l[s:j] <= l[s] * 1.05)[0]
            a = s + int(near[-1])
            out.append({"s": a, "p": j, "ts": t[a], "tp": t[j], "lo": float(l[s]), "gain": float(h[j] / l[s] - 1)})
            i = j + 288
        else:
            i += 1
    return out


# ---------------- signals ----------------
def aggtf(rows, k):
    if k == 1:
        return rows
    MU.K = k
    return MU.agg15(rows)


def app_triggers(c5):
    """the app's own two alert styles, on 5m candles"""
    n = len(c5)
    q = [x["q"] for x in c5]
    cs = [0.0]
    for v in q:
        cs.append(cs[-1] + v)
    A, B = [False] * n, [False] * n
    from collections import deque
    lows = deque()
    for i in range(n):
        while lows and c5[lows[-1]]["l"] >= c5[i]["l"]:
            lows.pop()
        lows.append(i)
        while lows[0] <= i - 288:
            lows.popleft()
        if i < 2016:
            continue
        x = c5[i]
        late = x["c"] / c5[lows[0]]["l"] - 1
        avg7 = (cs[i] - cs[i - 2016]) / 2016
        m1 = x["c"] / c5[i - 12]["c"] - 1
        hv = (cs[i + 1] - cs[i - 11]) / (12 * avg7) if avg7 > 0 else 0
        A[i] = late <= 0.30 and avg7 >= 300 and ((x["c"] > x["o"] and x["q"] >= 8 * avg7 and m1 >= 0.06) or (hv >= 6 and m1 >= 0.03))
        base = (cs[i] - cs[i - 48]) / 48
        v = base > 0 and x["q"] >= 3 * base and x["c"] > x["o"]
        mom = x["c"] / c5[i - 3]["c"] - 1 >= 0.02 and x["c"] > max(y["h"] for y in c5[i - 24:i])
        oi = bool(x["oi"] and c5[i - 12]["oi"]) and x["oi"] / c5[i - 12]["oi"] >= 1.05
        B[i] = v and mom and (oi or (x["fr"] is not None and (x["fr"] <= -0.0002 or x["fr"] >= 0.0008))) and late <= 0.15
    return {"APP_big_move_watch": A, "APP_pump_alert_3of4": B}


def simulate(H, L, O, C, i):
    """entry at close of 5m candle i. -> (pnl rupees per exit variant, exit offset per variant)"""
    e = C[i] * (1 + SLIP)
    h, l, o = H[i + 1:i + 1 + HOLD], L[i + 1:i + 1 + HOLD], O[i + 1:i + 1 + HOLD]
    m = len(h)
    peak = np.maximum.accumulate(np.concatenate(([e], h[:-1])))   # best price BEFORE this candle
    pnl, dur = np.empty(len(EXITS)), np.empty(len(EXITS), dtype=np.int32)
    tpi = {}
    for p in TPS:
        w = h >= e * (1 + p)
        k = int(w.argmax())
        tpi[p] = k if w[k] else m
    stops = {}
    for tr in TRAILS:
        a, d = tr
        trail = np.where(peak >= e * (1 + a), peak * (1 - d), 0.0) if a < 9 else None
        for s in SLS:
            lvl = np.maximum(trail, e * (1 - s)) if trail is not None else e * (1 - s)
            w = l <= lvl
            k = int(w.argmax())
            if w[k]:
                px = min(lvl[k] if trail is not None else lvl, o[k])
                stops[(s, tr)] = (k, px)
            else:
                stops[(s, tr)] = (m, 0.0)
    for x, (s, p, tr) in enumerate(EXITS):
        ks, px = stops[(s, tr)]
        kt = tpi[p]
        if ks <= kt and ks < m:
            k, out = ks, px
        elif kt < m:
            k, out = kt, e * (1 + p)
        else:
            k, out = m - 1, C[i + m]
        out *= 1 - SLIP
        r = out / e - 1 - FEE * (1 + out / e) - FUND8 * (k + 1) / 96
        pnl[x] = max(-MARGIN, POS * r)
        dur[x] = k + 1
    return pnl.astype(np.float32), dur


def work(item):
    """one coin -> candidate signals with their trade results, pumps, features"""
    sym, rows = item
    try:
        n5 = len(rows)
        t5 = [r["t"] for r in rows]
        H, L, O, C = (np.array([r[k] for r in rows]) for k in ("h", "l", "o", "c"))
        cq = np.concatenate(([0.0], np.cumsum([r["q"] for r in rows])))
        low24 = np.array([L[max(0, i - 287):i + 1].min() for i in range(n5)])
        sig = {}        # i5 -> {(tf, trigger): volx}
        for tf, k in TFS.items():
            c = aggtf(rows, k)
            per_day = 288 // k
            MU.K, MU.BPD = k, per_day
            T = MU.triggers(c) if len(c) > 60 else {}
            T.update(extra_triggers(c, per_day))
            if k == 1:
                T.update(app_triggers(c))
            cqq = np.concatenate(([0.0], np.cumsum([x["q"] for x in c])))
            for i in range(30, len(c)):
                end = c[i]["t"] + k * STEP
                if end <= T0:
                    continue
                j = bisect.bisect_left(t5, end) - 1      # last 5m candle inside this candle
                if j < 288 or j >= n5 - 2 or t5[j] < c[i]["t"]:
                    continue
                w = min(per_day, i)
                base = (cqq[i] - cqq[i - w]) / w
                vx = c[i]["q"] / base if base > 0 else 0.0
                names = [nm for nm, a in T.items() if a[i]]
                if vx >= 5 and c[i]["c"] > c[i]["o"]:
                    names.append("volume_spike_only")
                real = [x for x in names if not x.startswith("APP_")]
                for m in (3, 5, 7):
                    if len(real) >= m:
                        names.append(f"confluence_{m}plus")
                for nm in names:
                    sig.setdefault(j, {})[(tf, nm)] = vx
        rng = random.Random(sym)
        lo_i = bisect.bisect_left(t5, T0)
        rand = set()
        if n5 - 3 > max(lo_i, 288):
            rand = {rng.randrange(max(lo_i, 288), n5 - 2) for _ in range(40)}
        cache = {}
        for j in set(sig) | rand:
            pnl, dur = simulate(H, L, O, C, j)
            cache[j] = (t5[j], float(cq[j + 1] - cq[j - 287]), float(C[j] / low24[j] - 1), pnl, dur, float(C[j]))
        ev = {}
        for j in sorted(sig):
            t, liq, late, pnl, dur, px = cache[j]
            for key, vx in sig[j].items():
                ev.setdefault(key, []).append((t, vx, late, liq, j))
        for j in sorted(rand):
            ev.setdefault(("rnd", "RANDOM_entry"), []).append((cache[j][0], 99.0, cache[j][2], cache[j][1], j))
        return sym, ev, cache, episodes(rows)
    except Exception:
        print("work fail", sym, traceback.format_exc()[-600:], flush=True)
        return sym, {}, {}, []


# ---------------- evaluation ----------------
def select(data, key, vg, lg, lq):
    """signals of one setup, one per coin per 24h. -> [(t, sym, j)]"""
    out = []
    for sym, (ev, cache, eps) in data.items():
        last = -10 ** 15
        for t, vx, late, liq, j in ev.get(key, ()):
            if vx >= vg and late <= lg and liq >= lq and t - last >= DAY:
                out.append((t, sym, j))
                last = t
    out.sort()
    return out


def matrix(data, sel):
    return np.stack([data[s][1][j][3] for _, s, j in sel]) if sel else np.zeros((0, len(EXITS)), np.float32)


def stats(data, sel, x):
    if not sel:
        return None
    p = np.array([data[s][1][j][3][x] for _, s, j in sel], dtype=float)
    d = [int(data[s][1][j][4][x]) for _, s, j in sel]
    eq = np.cumsum(p)
    dd = float(np.max(np.maximum.accumulate(np.maximum(eq, 0)) - eq))
    ev = []
    for (t, s, j), dd_ in zip(sel, d):
        ev.append((t, 1))
        ev.append((t + dd_ * STEP, -1))
    cur = mx = 0
    for _, v in sorted(ev):
        cur += v
        mx = max(mx, cur)
    ls = m = 0
    for v in p:
        ls = ls + 1 if v <= 0 else 0
        m = max(m, ls)
    top = float(np.sort(p)[-3:].sum())
    return {"n": len(p), "win": 100 * float((p > 0).mean()), "total": float(p.sum()), "avg": float(p.mean()), "profit": float(p[p > 0].sum()),
            "loss": float(p[p <= 0].sum()), "dd": dd, "open": mx, "streak": m, "no_top3": float(p.sum()) - top, "best": float(p.max()), "worst": float(p.min())}


def catches(data, sel, x=None):
    """how many of the real pumps got a signal between 1h before the start and the top, while at least +20% was still left"""
    by = {}
    for t, s, j in sel:
        by.setdefault(s, []).append((t, j))
    out = []
    for s, (ev, cache, eps) in data.items():
        for e in eps:
            hit = None
            for t, j in by.get(s, ()):
                if e["ts"] - 3600000 <= t < e["tp"]:
                    px = cache[j][5]
                    left = e["lo"] * (1 + e["gain"]) / px - 1
                    if left >= 0.2:
                        hit = (t, j, px / e["lo"] - 1, left)
                        break
            out.append((s, e, hit))
    return out


def tier(g):
    return "300%+" if g >= 3 else "100-300%" if g >= 1 else "50-100%"


def catch_lines(res):
    L = []
    for name in ("50-100%", "100-300%", "300%+"):
        a = [r for r in res if tier(r[1]["gain"]) == name]
        h = [r for r in a if r[2]]
        L.append(f"- {name} wale pump: {len(a)} me se {len(h)} pakde ({100*len(h)/len(a):.0f}%)" if a else f"- {name} wale pump: is mahine koi nahi")
    h = [r for r in res if r[2]]
    L.append(f"- TOTAL: {len(res)} me se {len(h)} pakde ({100*len(h)/max(1,len(res)):.0f}%)")
    if h:
        L.append(f"- Signal aane tak coin low se median +{100*st.median(r[2][2] for r in h):.0f}% chal chuka tha, upar median +{100*st.median(r[2][3] for r in h):.0f}% bacha tha")
    return L


def money_lines(s, days=30):
    if not s:
        return ["- Koi signal nahi aaya"]
    return [f"- Signals/trades: {s['n']} (lagbhag {s['n']/days:.1f} roz)",
            f"- Jeete: {s['win']:.0f}%  | haare: {100-s['win']:.0f}%",
            f"- Kul profit wale trades: +Rs {s['profit']:,.0f}",
            f"- Kul loss wale trades: -Rs {-s['loss']:,.0f}",
            f"- NET RESULT: {'+' if s['total']>=0 else '-'}Rs {abs(s['total']):,.0f} (har trade Rs {s['avg']:+.1f})",
            f"- 3 sabse bade winner hata do to: Rs {s['no_top3']:+,.0f}",
            f"- Sabse bada ek profit Rs {s['best']:+,.0f}, sabse bada ek loss Rs {s['worst']:+,.0f}",
            f"- Lagataar haar (max): {s['streak']}",
            f"- Beech me sabse badi girawat: Rs {s['dd']:,.0f}",
            f"- Ek saath khule trade (max): {s['open']} = Rs {s['open']*MARGIN:,.0f} margin chahiye"]


# ---------------- connection study ----------------
def hourly(rows):
    out = {}
    for r in rows:
        out[r["t"] // 3600000] = r["c"]
    return out


def features(rows, i):
    if i < 2016 + 12:
        return None
    q = [r["q"] for r in rows[i - 2016:i]]
    wk = sum(q) / 2016
    if wk <= 0:
        return None
    day = rows[i - 288:i]
    c = rows[i - 1]["c"]
    f = {"liq24": sum(r["q"] for r in day), "vol6h": sum(q[-72:]) / 72 / wk, "vol1h": sum(q[-12:]) / 12 / wk,
         "rng24": max(r["h"] for r in day) / min(r["l"] for r in day) - 1,
         "chg24": c / day[0]["o"] - 1, "chg7": c / rows[i - 2016]["o"] - 1,
         "from7hi": c / max(r["h"] for r in rows[i - 2016:i]) - 1}
    a, b = rows[i - 1], rows[i - 289]
    f["oi24"] = a["oi"] / b["oi"] - 1 if a.get("oi") and b.get("oi") else None
    f["fr"] = a.get("fr")
    f["tbuy"] = sum(r["tb"] for r in rows[i - 12:i]) / max(1e-9, sum(r["v"] for r in rows[i - 12:i])) if a.get("bn") else None
    return f


def gecko(syms):
    """market cap + categories (free CoinGecko, slow on purpose)"""
    out = {}
    try:
        mk = {}
        for page in range(1, 9):
            d = GET(f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}", 6)
            for x in d:
                mk.setdefault(x["symbol"].upper(), x)
            time.sleep(8)
        for s in syms:
            x = mk.get(s) or mk.get(s.replace("1000000", "").replace("1000", ""))
            if not x:
                continue
            out[s] = {"id": x["id"], "mc": x.get("market_cap") or 0, "cats": []}
        for s in list(out)[:60]:
            try:
                d = GET(f"https://api.coingecko.com/api/v3/coins/{out[s]['id']}?localization=false&tickers=false&market_data=false&community_data=false&developer_data=false", 5)
                bad = ("Portfolio", "Ecosystem", "Index", "Listing", "Alpha", "Holdings")
                out[s]["cats"] = [c for c in d.get("categories", []) if c and not any(b in c for b in bad)]
                out[s]["eco"] = [c for c in d.get("categories", []) if c and "Ecosystem" in c]
            except Exception:
                pass
            time.sleep(8)
    except Exception as e:
        print("gecko failed", e)
    return out


def connection(raw, data):
    pumps = sorted(({"sym": s, **e} for s, (_, _, eps) in data.items() for e in eps), key=lambda e: e["ts"])
    L = ["# 2. Pumps aapas me jude hain ya nahi (30 din, real data)", ""]
    L.append(f"Total pump (3 din me low se +50% ya zyada): {len(pumps)}, alag coins: {len(set(p['sym'] for p in pumps))}")
    if not pumps:
        return "\n".join(L), pumps, {}
    L += ["", "## Saare pumps (naya sabse upar)"]
    for p in reversed(pumps):
        L.append(f"- {p['sym']}: +{p['gain']*100:.0f}% | start {ist(p['ts'])} | top {ist(p['tp'])} ({(p['tp']-p['ts'])/3600000:.0f} ghante)")
    # same-time clustering vs random
    ts = [p["ts"] for p in pumps]

    def near(v, w):
        v = sorted(v)
        return sum(1 for i, x in enumerate(v) if (i and x - v[i - 1] <= w) or (i + 1 < len(v) and v[i + 1] - x <= w))
    L += ["", "## Test 1: kya pumps ek saath shuru hote hain?"]
    rng = random.Random(1)
    for mins in (30, 90, 240):
        w = mins * 60000
        real = near(ts, w)
        sh = [near([T0 + rng.random() * (NOW - T0 - DAY) for _ in ts], w) for _ in range(500)]
        p = sum(1 for x in sh if x >= real) / 500
        L.append(f"- {mins} min ke andar kisi aur pump ke saath: {real}/{len(ts)}. Bilkul random hota to ~{st.mean(sh):.0f}. {'Matlab sach me jhund me aate hain' if p < 0.05 else 'Matlab ye sirf ittefaq jitna hai'}")
    cl, cur = [], [pumps[0]]
    for p in pumps[1:]:
        if p["ts"] - cur[-1]["ts"] <= 90 * 60000:
            cur.append(p)
        else:
            cl.append(cur)
            cur = [p]
    cl.append(cur)
    L += ["", "## Ek saath shuru hue groups (90 min)"]
    for g in sorted((g for g in cl if len(g) >= 3), key=len, reverse=True)[:15]:
        L.append(f"- {ist(g[0]['ts'])}: " + ", ".join(f"{p['sym']} +{p['gain']*100:.0f}%" for p in g[:12]))
    L += ["", "## Test 2: din ka time (IST)"]
    hrs = [int(((p["ts"] + 19800000) // 3600000) % 24) for p in pumps]
    for a in range(0, 24, 4):
        k = sum(1 for h in hrs if a <= h < a + 4)
        L.append(f"- {a:02d}:00 se {a+4:02d}:00: {k} pump ({100*k/len(hrs):.0f}%, barabar hota to 17%)")
    # BTC state
    L += ["", "## Test 3: BTC ka asar (start se pehle 24 ghante)"]
    if "BTC" in raw:
        b = raw["BTC"]
        bt = [r["t"] for r in b]

        def ch(t):
            i = bisect.bisect_left(bt, t)
            return b[i - 1]["c"] / b[i - 289]["c"] - 1 if i > 289 else None
        a = [x for x in (ch(p["ts"]) for p in pumps) if x is not None]
        r = [x for x in (ch(t) for t in range(T0, NOW - DAY, 3600000)) if x is not None]
        for nm, f in (("BTC upar (+1% se zyada)", lambda x: x > 0.01), ("BTC flat", lambda x: -0.01 <= x <= 0.01), ("BTC neeche (-1% se zyada)", lambda x: x < -0.01)):
            L.append(f"- {nm}: pump starts {100*sum(map(f,a))/max(1,len(a)):.0f}% | aam time {100*sum(map(f,r))/max(1,len(r)):.0f}%")
    # correlation between pumped coins (market move removed)
    L += ["", "## Test 4: kaunse coins saath-saath chalte hain (market ka asar hata ke, 1h returns)"]
    hs = {s: hourly(raw[s]) for s in raw}
    hours = list(range(T0 // 3600000, NOW // 3600000))
    M = {}
    for s, h in hs.items():
        v = np.full(len(hours), np.nan)
        for k, x in enumerate(hours):
            if x in h and x - 1 in h:
                v[k] = h[x] / h[x - 1] - 1
        M[s] = v
    med = np.nanmedian(np.stack(list(M.values())), axis=0)
    R = {s: np.nan_to_num(np.clip(v - med, -0.3, 0.3)) for s, v in M.items()}

    def corr(a, b):
        x, y = R[a], R[b]
        return float(np.corrcoef(x, y)[0, 1]) if x.std() > 0 and y.std() > 0 else 0.0
    ps = sorted({p["sym"] for p in pumps})
    pr = sorted(((corr(a, b), a, b) for i, a in enumerate(ps) for b in ps[i + 1:]), reverse=True)
    al = sorted(R)
    rp = [corr(*rng.sample(al, 2)) for _ in range(3000)]
    cut = float(np.percentile(rp, 99))
    L.append(f"- Pumped coins ki jodiyon ka ausat judaav: {np.mean([x[0] for x in pr]) if pr else 0:.3f} | koi bhi 2 random coin: {np.mean(rp):.3f}  (0 = koi rishta nahi, 1 = bilkul saath)")
    L.append(f"- Strong judi jodiyan (random ke top 1% = {cut:.2f} se upar): {sum(1 for x in pr if x[0] > cut)} / {len(pr)}")
    for v, a, b in pr[:20]:
        L.append(f"  {a} <-> {b}: {v:.2f}")
    # follow the leader
    L += ["", "## Test 5: ek coin pump hua to uske judwa coin ka kya hua? (pehle 15 din se judwa chuna, baad ke pumps par check)"]
    mid = T0 + 15 * DAY
    half = (mid - T0) // 3600000
    stds = np.stack([R[s][:half] for s in al])
    stds = stds - stds.mean(1, keepdims=True)
    stds /= np.maximum(np.linalg.norm(stds, axis=1, keepdims=True), 1e-12)
    ix = {s: i for i, s in enumerate(al)}

    def fwd(s, t):
        r = raw[s]
        tt = [x["t"] for x in r]
        i = bisect.bisect_left(tt, t)
        if i < 1 or i + 288 >= len(r) or tt[i] - t > 3600000:
            return None
        return max(x["h"] for x in r[i + 1:i + 289]) / r[i]["c"] - 1
    tw, ctl = [], []
    for p in pumps:
        if p["ts"] < mid or p["sym"] not in ix:
            continue
        i = bisect.bisect_left([x["t"] for x in raw[p["sym"]]], p["ts"])
        # the moment a trader could notice the leader: first candle +15% above the low
        seen = next((x["t"] for x in raw[p["sym"]][i:] if x["c"] >= p["lo"] * 1.15), None)
        if seen is None:
            continue
        sim = stds @ stds[ix[p["sym"]]]
        top = [al[k] for k in np.argsort(-sim) if al[k] != p["sym"]][:3]
        tw += [x for x in (fwd(s, seen) for s in top) if x is not None]
        ctl += [x for x in (fwd(s, seen) for s in rng.sample(al, min(15, len(al)))) if x is not None]
    for th in (0.10, 0.20, 0.50):
        L.append(f"- 24h me +{th*100:.0f}%: judwa coins {100*np.mean([x>=th for x in tw]) if tw else 0:.1f}% baar | random coins {100*np.mean([x>=th for x in ctl]) if ctl else 0:.1f}% baar  (cases {len(tw)} vs {len(ctl)})")
    # common features before the start
    L += ["", "## Test 6: pump se THEEK PEHLE sab me kya common tha (pump vs aam time, median)"]
    A, B = [], []
    for s, rows in raw.items():
        eps = data[s][2] if s in data else []
        for e in eps:
            f = features(rows, e["s"])
            if f:
                A.append(f)
        for _ in range(6):
            if len(rows) > 2400:
                f = features(rows, rng.randrange(2030, len(rows) - 1))
                if f:
                    B.append(f)
    names = [("liq24", "24h ka trade (USDT)", "usd"), ("vol1h", "pichle 1h ka volume / 7 din ausat", "x"), ("vol6h", "pichle 6h ka volume / 7 din ausat", "x"),
             ("rng24", "24h ki range", "%"), ("chg24", "24h price change", "%"), ("chg7", "7 din price change", "%"), ("from7hi", "7 din ke high se doori", "%"),
             ("oi24", "open interest 24h change", "%"), ("fr", "funding rate", "f"), ("tbuy", "1h taker BUY share", "%")]
    for k, nm, u in names:
        a = [f[k] for f in A if f.get(k) is not None]
        b = [f[k] for f in B if f.get(k) is not None]
        if not a or not b:
            continue
        sh = lambda v: f"${v:,.0f}" if u == "usd" else f"{v:.2f}x" if u == "x" else f"{v*100:.3f}%" if u == "f" else f"{v*100:.1f}%"
        L.append(f"- {nm}: pump se pehle {sh(st.median(a))} | aam time {sh(st.median(b))}")
    # category / market cap / chain
    G = gecko(sorted(ps, key=lambda s: -max(p["gain"] for p in pumps if p["sym"] == s)))
    L += ["", "## Test 7: category / narrative / market cap (CoinGecko, ticker se match: kabhi galat ho sakta hai)"]
    if G:
        mc = [G[s]["mc"] for s in ps if s in G and G[s]["mc"]]
        if mc:
            L.append(f"- Pumped coins ka median market cap: ${st.median(mc):,.0f}")
            for nm, lo, hi in (("$50M se chhote", 0, 5e7), ("$50M se $300M", 5e7, 3e8), ("$300M se bade", 3e8, 1e15)):
                L.append(f"- {nm}: {sum(1 for x in mc if lo <= x < hi)} coin")
        for key, title in (("cats", "Narratives"), ("eco", "Blockchain ecosystem")):
            cnt = {}
            for s in ps:
                for c in G.get(s, {}).get(key, []):
                    cnt.setdefault(c, []).append(s)
            L.append(f"{title} jo 3+ pumped coins me common:")
            for c, v in sorted(cnt.items(), key=lambda kv: -len(kv[1]))[:15]:
                if len(v) >= 3:
                    L.append(f"- {c}: {len(v)} ({', '.join(v[:10])})")
        L.append("(Dhyan: ye sirf ginti hai; jo category me coins zyada hain wo zyada dikhegi.)")
    else:
        L.append("- CoinGecko ne jawab nahi diya, ye test nahi hua.")
    return "\n".join(L), pumps, {"A": A, "B": B}


# ---------------- order book (Binance Vision bookDepth bands) ----------------
_BOOK = {}


def book_day(sym, day):
    k = (sym, day)
    if k not in _BOOK:
        rows = []
        for name in (sym + "USDT", "1000" + sym + "USDT"):
            t = VI._table(VI.GET(f"{VI.BASE}/daily/bookDepth/{name}/{name}-bookDepth-{day}.zip"))
            if t:
                snap = {}
                for r in t[1:]:
                    try:
                        ms = VI._ms(r[0])
                        snap.setdefault(ms, {})[float(r[1])] = float(r[3])
                    except (ValueError, IndexError):
                        pass
                rows = sorted(snap.items())
                break
        _BOOK[k] = (rows, [x[0] for x in rows])
    return _BOOK[k]


def book_feat(sym, t):
    """order book in the 30 min before time t. -> {imb1, imb5, bidchg}"""
    day = time.strftime("%Y-%m-%d", time.gmtime(t / 1000))
    rows, ts = book_day(sym, day)
    a, b = bisect.bisect_left(ts, t - 1800000), bisect.bisect_right(ts, t)
    w = rows[a:b]
    if len(w) < 6:
        return None

    def side(s, sign, lim):
        v = [x for p, x in s.items() if p * sign > 0 and abs(p) <= lim]
        return max(v) if v else 0.0     # bands are cumulative
    f = {}
    for lim, nm in ((1.0, "imb1"), (5.0, "imb5")):
        vals = []
        for _, s in w[-10:]:
            bd, ak = side(s, -1, lim), side(s, 1, lim)
            if bd + ak > 0:
                vals.append((bd - ak) / (bd + ak))
        if not vals:
            return None
        f[nm] = sum(vals) / len(vals)
    n = max(2, len(w) // 4)
    early = sum(side(s, -1, 5) for _, s in w[:n]) / n
    late = sum(side(s, -1, 5) for _, s in w[-n:]) / n
    f["bidchg"] = late / early - 1 if early > 0 else 0.0
    return f


BOOKF = [("bid zyada (1% ke andar)", lambda f: f["imb1"] > 0), ("bid bahut zyada (1%, +0.2)", lambda f: f["imb1"] > 0.2),
         ("ask zyada (1% ke andar)", lambda f: f["imb1"] < 0), ("bid zyada (5% ke andar)", lambda f: f["imb5"] > 0),
         ("bid bahut zyada (5%, +0.2)", lambda f: f["imb5"] > 0.2), ("ask bahut zyada (5%, -0.2)", lambda f: f["imb5"] < -0.2),
         ("bid wall badh rahi (+10% 30 min me)", lambda f: f["bidchg"] > 0.1), ("bid wall ghat rahi (-10%)", lambda f: f["bidchg"] < -0.1)]


# ---------------- 10% target setups, LONG and SHORT, 10x ----------------
LEV10 = 10.0


def simulate10(H, L, O, C, i, side):
    """-> (pnl rupees, exit offset, result 1 target / -1 stop or trail / 0 time) per variant. A short is the long of the price mirrored around its close."""
    c = C[i]
    h, l, o = H[i + 1:i + 1 + HOLD], L[i + 1:i + 1 + HOLD], O[i + 1:i + 1 + HOLD]
    last = C[min(i + len(h), len(C) - 1)]
    if side == "SHORT":
        h, l, o, last = 2 * c - l, 2 * c - h, 2 * c - o, 2 * c - last
    e = c * (1 + SLIP)
    m = len(h)
    peak = np.maximum.accumulate(np.concatenate(([e], h[:-1])))
    n = len(S10.VAR10)
    pnl, dur, res = np.empty(n, np.float32), np.empty(n, np.int32), np.zeros(n, np.int8)
    w = h >= e * (1 + S10.TP10)
    kt = int(w.argmax()) if w.any() else m
    for x, (s, tr) in enumerate(S10.VAR10):
        lvl = np.full(m, e * (1 - s))
        if tr:
            lvl = np.maximum(lvl, np.where(peak >= e * 1.05, peak * 0.97, 0.0))
        w = l <= lvl
        ks = int(w.argmax()) if w.any() else m
        if ks <= kt and ks < m:
            k, out, res[x] = ks, min(lvl[ks], o[ks]), -1
        elif kt < m:
            k, out, res[x] = kt, e * (1 + S10.TP10), 1
        else:
            k, out = m - 1, last
        out *= 1 - SLIP
        r = out / e - 1 - FEE * (1 + out / e) - FUND8 * (k + 1) / 96
        pnl[x] = max(-MARGIN, MARGIN * LEV10 * r)
        dur[x] = k + 1
    return pnl, dur, res


def work10(item):
    sym, rows = item
    try:
        n = len(rows)
        H, L, O, C = (np.array([r[k] for r in rows]) for k in ("h", "l", "o", "c"))
        ev, cache = {}, {}
        rng = random.Random(sym + "10")
        lo_i = max(bisect.bisect_left([r["t"] for r in rows], T0), 288)
        for side in ("LONG", "SHORT"):
            sig = S10.scan(S10.plain(rows) if side == "LONG" else S10.invert(rows), T0)
            if n - 3 > lo_i:
                for j in rng.sample(range(lo_i, n - 2), min(40, n - 2 - lo_i)):
                    sig.setdefault(j, {})[("rnd", "RANDOM_entry")] = 99.0
            for j in sorted(sig):
                liq, rg = S10.context(rows, j)
                if liq < min(S10.LIQG):
                    continue
                if (side, j) not in cache:
                    cache[(side, j)] = (rows[j]["t"],) + simulate10(H, L, O, C, j, side) + (float(C[j]),)
                for (tf, nm), vx in sig[j].items():
                    ev.setdefault((side, tf, nm), []).append((rows[j]["t"], vx, liq, rg, j))
        return sym, ev, cache
    except Exception:
        print("work10 fail", sym, traceback.format_exc()[-600:], flush=True)
        return sym, {}, {}


def sel10(data, key, vg, lq, rg):
    out = []
    for sym, (ev, cache) in data.items():
        last = -10 ** 15
        for t, vx, liq, r, j in ev.get(key, ()):
            if vx >= vg and liq >= lq and r >= rg and t - last >= DAY:
                out.append((t, sym, j))
                last = t
    out.sort()
    return out


def part4(raw):
    items = [(s, r) for s, r in raw.items() if s not in MAJ]
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        data = {s: (ev, c) for s, ev, c in ex.map(work10, items, chunksize=2)}
    keys = sorted({k for ev, _ in data.values() for k in ev if k[1] != "rnd"})
    table, nset = [], 0
    for key in keys:
        side = key[0]
        for vg in S10.VOLG:
            for lq in S10.LIQG:
                for rg in S10.RNGG:
                    nset += 1
                    sel = sel10(data, key, vg, lq, rg)
                    tr = np.array([t < TSPLIT for t, _, _ in sel], dtype=bool)
                    if len(sel) < 40 or tr.sum() < 30 or (~tr).sum() < 10:
                        continue
                    M = np.stack([data[s][1][(side, j)][1] for _, s, j in sel])
                    R = np.stack([data[s][1][(side, j)][3] for _, s, j in sel])
                    am = M[tr].mean(0)
                    score = am - 0.5 * M[tr].std(0) / np.sqrt(tr.sum())
                    x = int(score.argmax())
                    table.append({"side": side, "tf": key[1], "trig": key[2], "vol": vg, "liq": lq, "rng": rg, "x": x, "sl": S10.VAR10[x][0], "trail": S10.VAR10[x][1],
                                  "score": float(score[x]), "n": len(sel), "tp": float(100 * (R[:, x] == 1).mean()), "win": float(100 * (M[:, x] > 0).mean()),
                                  "net": float(M[:, x].sum()), "avg": float(M[:, x].mean()), "train": float(am[x]), "test": float(M[~tr, x].mean()), "ntest": int((~tr).sum())})
    table.sort(key=lambda r: -r["score"])
    P = ["# 4. 10% target setup (Long aur Short), Rs 400 margin, 10x", "",
         f"Test: {len(keys)} trigger+time+side jodi | {nset:,} filter setups x {len(S10.VAR10)} SL/trail = {nset*len(S10.VAR10):,} combinations | judge ho sake: {len(table)}",
         "Target hit par lagbhag +Rs 385, SL 3% par lagbhag -Rs 135 (fee + slippage ke saath). 10x isolated me liquidation ~9.5% ulta chalne par, SL usse pehle hai.", ""]
    chosen = []
    for side in ("LONG", "SHORT"):
        rs = sel10(data, (side, "rnd", "RANDOM_entry"), 0, 1e6, 0.0)
        if rs:
            M = np.stack([data[s][1][(side, j)][1] for _, s, j in rs])
            R = np.stack([data[s][1][(side, j)][3] for _, s, j in rs])
            P.append(f"- Bina indicator random {side} (SL 3%): 10% target {100*(R[:,2]==1).mean():.0f}% baar, har trade Rs {M[:,2].mean():+.0f}")
        mine = [r for r in table if r["side"] == side]
        pos = [r for r in mine if r["train"] > 0]
        held = [r for r in pos if r["test"] > 0]
        P.append(f"- {side}: pehle 20 din me profit wale setups {len(pos)}, unme se aakhri 10 din me bhi profit {len(held)}")
        good, used = [], set()
        for r in (held or mine):
            if r["trig"] not in used:
                used.add(r["trig"])
                good.append(dict(r, proven=bool(held)))
            if len(good) == 6:
                break
        chosen += good
        P += ["", f"## Top {side} setups" + ("" if held else " (KOI BHI naye data par pass nahi hua: bharosa mat karo)"), "",
              "| Setup | Trades | 10% target laga | Net Rs | Pehle 20 din Rs/trade | Aakhri 10 din Rs/trade |", "|---|---|---|---|---|---|"]
        for r in good:
            P.append(f"| {r['trig']} {r['tf']}, vol {r['vol']}x, 24h range {r['rng']*100:.0f}%+, liq ${r['liq']/1e6:g}M, {S10.var_name(r['x'])} | {r['n']} | {r['tp']:.0f}% | {r['net']:+,.0f} | {r['train']:+.0f} | {r['test']:+.0f} ({r['ntest']}) |")
        P.append("")
    P.append("Note: 'pass' setups aakhri 10 din dekh kar chhante gaye hain, isliye aage ka result isse kamzor hone ki sambhavna hai.")
    P += ["", f"## Run ke waqt ke setup (pichle 3 ghante, {ist(NOW)} IST tak)", "",
          "| Signal time | Coin | Side | Entry | Stop loss | Target | Setup | Naya data |", "|---|---|---|---|---|---|---|---|"]
    seen = set()
    for r in chosen:
        for t, s, j in sel10(data, (r["side"], r["tf"], r["trig"]), r["vol"], r["liq"], r["rng"]):
            if t + STEP >= NOW - 3 * 3600000 and (s, r["side"]) not in seen:
                seen.add((s, r["side"]))
                px = data[s][1][(r["side"], j)][4]
                sl, tp = S10.levels(px, r["side"], r["sl"])
                P.append(f"| {ist(t+STEP)} | {s} | {r['side']} | {px:.6g} | {sl:.6g} | {tp:.6g} | {r['trig']} {r['tf']} | {'pass' if r['proven'] else 'FAIL'} |")
    if not seen:
        P.append("| - | koi coin is waqt setup me nahi | - | - | - | - | - | - |")
    P += ["", "Purana signal = purani entry. Price entry se 1% se zyada door ho to trade mat lo."]
    os.makedirs("lab_results", exist_ok=True)
    json.dump({"made": NOW, "setups": chosen}, open("lab_results/setups10.json", "w"), indent=1)
    open("lab_results/pump30_4_setup10.md", "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("\n".join(P), flush=True)


def main():
    t_start = time.time()
    pairs = dcx_pairs()
    print("pairs", len(pairs), flush=True)
    with ThreadPoolExecutor(6) as ex:
        got = list(ex.map(load_one, pairs))
    raw = {s: r for s, r, _ in got if r}
    nbn = sum(1 for s, r, h in got if r and h)
    print("loaded", len(raw), "binance", nbn, time.time() - t_start, flush=True)
    if len(raw) < int(os.environ.get("L30_MIN", 200)):
        raise RuntimeError(f"only {len(raw)} coins loaded of {len(pairs)}")
    data = {}
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        for n, (s, ev, cache, eps) in enumerate(ex.map(work, [(s, r) for s, r in raw.items()], chunksize=2)):
            if s not in MAJ:
                data[s] = (ev, cache, eps)
            if n % 50 == 0:
                print("computed", n, time.time() - t_start, flush=True)
    keys = sorted({k for ev, _, _ in data.values() for k in ev if k[0] != "rnd"})
    # ---- every setup: choose on the first 20 days, judge on the last 10
    table, nsig = [], 0
    for key in keys:
        for vg in VOLG:
            for lg in LATEG:
                for lq in LIQG:
                    sel = select(data, key, vg, lg, lq)
                    nsig += 1
                    if len(sel) < 40:
                        continue
                    M = matrix(data, sel)
                    tr = np.array([t < TSPLIT for t, _, _ in sel])
                    if tr.sum() < 30 or (~tr).sum() < 10:
                        continue
                    a, b, f = M[tr], M[~tr], M
                    am, bm = a.mean(0), b.mean(0)
                    score = am - 0.5 * a.std(0) / np.sqrt(len(a))
                    x = int(score.argmax())
                    table.append({"key": key, "g": (vg, lg, lq), "x": x, "score": float(score[x]), "n": len(sel), "ntr": int(tr.sum()), "nte": int((~tr).sum()),
                                  "tr": float(am[x]), "te": float(bm[x]), "tot": float(f[:, x].sum()), "all": f.sum(0), "teall": b.sum(0)})
    ncombo = nsig * len(EXITS)
    print("setups", nsig, "combos", ncombo, "usable", len(table), time.time() - t_start, flush=True)
    ntrig = len({k[1] for k in keys})
    table.sort(key=lambda r: -r["score"])
    best = table[0]
    pos_tr = [r for r in table if r["tr"] > 0]
    held = [r for r in pos_tr if r["te"] > 0]
    top50 = table[:50]

    def label(r):
        vg, lg, lq = r["g"]
        return f"{r['key'][1]} ({r['key'][0]} candle) | volume >= {vg}x | 24h low se max +{lg*100:.0f}% | 24h trade >= ${lq/1e6:g}M"

    def run(r, x=None):
        sel = select(data, r["key"], *r["g"])
        return sel, stats(data, sel, r["x"] if x is None else x)
    bsel, bst = run(best)
    btr = stats(data, [e for e in bsel if e[0] < TSPLIT], best["x"])
    bte = stats(data, [e for e in bsel if e[0] >= TSPLIT], best["x"])
    rsel = select(data, ("rnd", "RANDOM_entry"), 0, 1.0, 1e5)
    rst = stats(data, rsel, best["x"])
    # apps own signals with one fixed, simple exit (not tuned)
    fixed = EXITS.index((0.08, 99.0, (0.10, 0.08)))
    apps = []
    for nm in ("APP_big_move_watch", "APP_pump_alert_3of4"):
        sel = select(data, ("5m", nm), 0, 1.0, 0)
        M = matrix(data, sel)
        apps.append((nm, sel, stats(data, sel, fixed), int(M.sum(0).argmax()) if len(sel) else fixed))

    B = ["# 3. Poora backtest: har indicator, har setting", "",
         f"Triggers/indicators: {ntrig} | candle time: 5m, 15m, 1h | trigger+time jodi: {len(keys)}",
         f"Filters: volume {VOLG} x late {[int(l*100) for l in LATEG]}% x liquidity $0.1M/1M/5M",
         f"Signal setups: {nsig} | exit tareeke (SL/target/trailing): {len(EXITS)}",
         f"TOTAL combinations test hue: {ncombo:,}", f"Jinme kaafi signal the (40+): {len(table)} setups", ""]
    B += ["## Har indicator ka sabse accha version (pehle 20 din se chuna, aakhri 10 din = asli imtihaan)", "",
          "| Indicator | Setting | Exit | Trades | Jeet | Net Rs (30 din) | Pehle 20 din Rs/trade | Aakhri 10 din Rs/trade | Pump pakde |", "|---|---|---|---|---|---|---|---|---|"]
    seen = {}
    for r in table:
        seen.setdefault(r["key"][1], r)
    total_p = sum(len(v[2]) for v in data.values())
    for nm, r in sorted(seen.items(), key=lambda kv: -kv[1]["te"]):
        sel, s = run(r)
        c = [h for _, _, h in catches(data, sel) if h]
        B.append(f"| {nm} | {r['key'][0]}, vol {r['g'][0]}x, late {r['g'][1]*100:.0f}%, liq ${r['g'][2]/1e6:g}M | {ex_name(r['x']).replace(' | ', ', ')} | {s['n']} | {s['win']:.0f}% | {s['total']:+,.0f} | {r['tr']:+.1f} | {r['te']:+.1f} | {len(c)}/{total_p} |")
    B.append("")
    miss = sorted({k[1] for k in keys} - set(seen))
    if miss:
        B.append("Bahut kam signal (judge nahi ho sake): " + ", ".join(miss))
    B += ["", "## Top 15 setups (pehle 20 din ke hisaab se) aur aakhri 10 din me unka haal", ""]
    for i, r in enumerate(table[:15], 1):
        B += [f"{i}. {label(r)}", f"   {ex_name(r['x'])}", f"   pehle 20 din Rs {r['tr']:+.1f}/trade ({r['ntr']}) -> aakhri 10 din Rs {r['te']:+.1f}/trade ({r['nte']})"]
    B += ["", "## Kaunsa SL / target / trailing behtar (top 50 setups ka ausat, 30 din net Rs)", ""]
    avg = np.mean([r["all"] / r["n"] for r in top50], axis=0)
    for x in np.argsort(-avg)[:10]:
        B.append(f"- {ex_name(int(x))}: har trade Rs {avg[x]:+.1f}")
    B.append("Sabse kharab 3:")
    for x in np.argsort(avg)[:3]:
        B.append(f"- {ex_name(int(x))}: har trade Rs {avg[x]:+.1f}")
    # ---- order book on the best setup and on the app signal
    print("order book", flush=True)
    B += ["", "## Order book filter (Binance depth data, signal se pehle ke 30 min)", ""]
    nbook = 0
    for title, sel, x in (("Best setup", bsel, best["x"]), ("App BIG MOVE signal", apps[0][1], fixed), ("Top-2 setup", run(table[min(1, len(table) - 1)])[0], table[min(1, len(table) - 1)]["x"])):
        smp = sel if len(sel) <= 500 else sorted(random.Random(5).sample(sel, 500))
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(lambda e: book_day(e[1], time.strftime("%Y-%m-%d", time.gmtime(e[0] / 1000))), smp))
        fs = [(e, book_feat(e[1], e[0] + STEP)) for e in smp]
        fs = [(e, f) for e, f in fs if f]
        B.append(f"### {title}: {len(fs)} signals par order book mila")
        if len(fs) >= 20:
            s = stats(data, [e for e, _ in fs], x)
            B.append(f"- bina filter: jeet {s['win']:.0f}%, har trade Rs {s['avg']:+.1f}")
            for nm, fn in BOOKF:
                nbook += 1
                q = [e for e, f in fs if fn(f)]
                s = stats(data, q, x)
                B.append(f"- {nm}: {s['n']} trade, jeet {s['win']:.0f}%, har trade Rs {s['avg']:+.1f}" if s and s["n"] >= 10 else f"- {nm}: bahut kam signal")
        B.append("")
    conn, pumps, _ = connection(raw, data)
    # order book before real pumps vs normal moments
    rng = random.Random(9)
    pa = [book_feat(p["sym"], p["ts"]) for p in pumps]
    pb = [book_feat(s, rng.randrange(T0 + DAY, NOW - 2 * DAY)) for s in rng.sample(sorted(data), min(150, len(data)))]
    pa, pb = [x for x in pa if x], [x for x in pb if x]
    if pa and pb:
        conn += f"\n\n## Test 8: pump start se pehle order book ({len(pa)} pump vs {len(pb)} aam moment)\n"
        for k, nm in (("imb1", "1% ke andar bid-ask jhukaav"), ("imb5", "5% ke andar bid-ask jhukaav"), ("bidchg", "30 min me bid wall badlaav")):
            conn += f"- {nm}: pump {st.median(x[k] for x in pa):+.2f} | aam {st.median(x[k] for x in pb):+.2f}\n"
    # ---- union: how many pumps were caught by ANY of the top setups
    union = []
    for r in table[:10]:
        union += select(data, r["key"], *r["g"])
    union.sort()
    S = ["# 1. SEEDHA JAWAB: 30 din ka real backtest", "",
         f"Period: {ist(T0)} se {ist(NOW)} IST", f"CoinDCX futures coins: {len(data)} (inme {nbn} ka Binance OI/funding/order data bhi mila)",
         f"Paisa: har signal par Rs {MARGIN:.0f} margin, {LEV:.0f}x (position Rs {POS:.0f}), isolated. Fee+GST, slippage 0.1% dono taraf, funding kata hai.",
         "SL aur target ek hi candle me lage to SL maana gaya.", "",
         f"Test: {ntrig} indicators/triggers, {nsig} signal setups, {len(EXITS)} exit tareeke = {ncombo:,} combinations, plus {nbook} order book filters.", "",
         "## A. Aapke app ke abhi wale signal", f"Exit (fix, tune nahi kiya): {ex_name(fixed)}", ""]
    for nm, sel, s, bx in apps:
        S += [f"### {'BIG MOVE WATCH' if 'big' in nm else 'PUMP ALERT (3 sensor)'}"] + money_lines(s) + catch_lines(catches(data, sel))
        if len(sel):
            t = stats(data, sel, bx)
            S.append(f"- Hindsight me iske liye best exit: {ex_name(bx)} => Rs {t['total']:+,.0f} (ye baad me dekh ke chuna hai)")
        S.append("")
    S += ["## B. Sabse accha setup jo mila", label(best), ex_name(best["x"]), "", "### Poore 30 din"] + money_lines(bst) + catch_lines(catches(data, bsel))
    S += ["", "### Imaandari wala check"]
    if btr and bte:
        S += [f"- Pehle 20 din (inhi se chuna): {btr['n']} trade, net Rs {btr['total']:+,.0f}", f"- Aakhri 10 din (naya data): {bte['n']} trade, net Rs {bte['total']:+,.0f}, jeet {bte['win']:.0f}%"]
    S += [f"- Bina kisi indicator, random time par entry, same exit: har trade Rs {rst['avg']:+.1f}, jeet {rst['win']:.0f}%" if rst else "- random check nahi hua",
          f"- Pehle 20 din me profit wale setups: {len(pos_tr)}. Inme se aakhri 10 din me bhi profit: {len(held)} ({100*len(held)/max(1,len(pos_tr)):.0f}%)",
          f"- Top 50 setups ka aakhri 10 din ausat: har trade Rs {np.mean([r['te'] for r in top50]):+.1f}", ""]
    S += ["## C. Top 10 setups ke signal milake kitne pump pakde"] + catch_lines(catches(data, union))
    S += [f"- Par iske liye trades lene padte: {len(union)}", ""]
    S += ["## D. Best setup ne kaunse pump pakde / chhode", ""]
    for s, e, h in sorted(catches(data, bsel), key=lambda r: -r[1]["gain"]):
        if h:
            S.append(f"- PAKDA {s} +{e['gain']*100:.0f}%: signal {ist(h[0] + STEP)}, tab tak +{h[2]*100:.0f}%, trade Rs {data[s][1][h[1]][3][best['x']]:+.0f}")
        else:
            S.append(f"- chhoda {s} +{e['gain']*100:.0f}% (start {ist(e['ts'])})")
    S += ["", "## E. Best setup ke aakhri 30 trade", ""]
    for t, s, j in bsel[-30:][::-1]:
        S.append(f"- {ist(t + STEP)} {s} @ {data[s][1][j][5]:.6g}: Rs {data[s][1][j][3][best['x']]:+.0f} ({data[s][1][j][4][best['x']]*5/60:.1f} ghante)")
    S += ["", "## Seema (limit)", "- Sirf 30 din. Itne combinations me best wala kismat se bhi accha dikhta hai.",
          "- Coins wahi jo aaj CoinDCX par listed hain (delist hue coin nahi).", "- Order book: sirf Binance ke depth bands; pending single orders ka purana data kahin free nahi.",
          "- Real trade me slippage chhote coins par isse zyada ho sakta hai. 72 ghante baad trade band."]
    os.makedirs("lab_results", exist_ok=True)
    for nm, txt in (("pump30_1_summary", "\n".join(S)), ("pump30_2_connection", conn), ("pump30_3_backtest", "\n".join(B))):
        open(f"lab_results/{nm}.md", "w", encoding="utf-8").write(txt + "\n")
    print("\n".join(S), flush=True)
    print(conn[-6000:], flush=True)
    part4(raw)
    print("done", time.time() - t_start)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        tb = traceback.format_exc()
        print(tb)
        os.makedirs("lab_results", exist_ok=True)
        open("lab_results/pump30_1_summary.md", "w").write("# Run fail hua\n" + tb[-2000:])
        sys.exit(1)
