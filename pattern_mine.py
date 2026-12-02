"""Pattern mining on REAL CoinDCX futures candles (run by .github/workflows/mine.yml, never by the server).
1) coins that pumped >= PUMP_MIN % (and <= 200%) from a low to a later high inside the last 2 days   (= "pumped set")
2) on those coins, for 5m / 15m / 4h / 1d candles: every candle pattern + indicator signal of candle_patterns.py
3) for each (timeframe, pattern):  n signals | win% = price hit +1.5 ATR before -1 ATR within 12 candles (trade in the pattern's own direction, entry = next candle open)
   | expectancy in R | 'lift' = how much more often a big move (>= 4 ATR) followed within 12 candles than after an average candle
4) the same on a CONTROL group (coins that did not pump) so we can see whether a pattern really separates pumping coins, or just always looks the same.
Honest limits are written into the report. Output: lab_results/pattern_mine.md"""
import json, os, random, sys, time, traceback, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candle_patterns as P

PUB = "https://public.coindcx.com"
PUMP_MIN, PUMP_MAX = float(os.environ.get("PUMP_MIN", 10)), 200.0
TFS = [("5m", ["5"], 7 * 86400, 300), ("15m", ["15"], 30 * 86400, 900), ("4h", ["240"], 150 * 86400, 14400), ("1d", ["1D", "1440"], 400 * 86400, 86400)]
H, TP, SL, BIG = 12, 1.5, 1.0, 4.0
OUT = []
RES_USED = {}
def w(s=""):
    OUT.append(s); print(s, flush=True)

def GET(url):
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 pattern-mine"})
            return json.load(urllib.request.urlopen(req, timeout=25))
        except Exception as e:
            err = e; time.sleep(1 + k)
    raise err

def candles(pair, res, secs, step):
    t1 = int(time.time()); out = {}; a = t1 - secs
    while a < t1:
        b = min(t1, a + 800 * step)
        d = GET("%s/market_data/candlesticks?pair=%s&from=%d&to=%d&resolution=%s&pcode=f" % (PUB, pair, a, b, res))
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"]); t = t // 1000 if t > 1e11 else t
            c = float(k["close"]); out[t] = [t, float(k["open"]), float(k["high"]), float(k["low"]), c, float(k["volume"]) * c]
        a = b
    rows = [out[t] for t in sorted(out)]
    return rows[:-1] if rows else rows   # drop the candle still forming

def pump_gain(c):
    mn, best = None, 0.0
    for r in c:
        if mn is not None and mn > 0:
            best = max(best, (r[2] / mn - 1) * 100)
        mn = r[3] if mn is None else min(mn, r[3])
    return best

def atr(c, p=14):
    out, a = [None] * len(c), None
    for i in range(1, len(c)):
        tr = max(c[i][2] - c[i][3], abs(c[i][2] - c[i - 1][4]), abs(c[i][3] - c[i - 1][4]))
        a = tr if a is None else (a * (p - 1) + tr) / p
        out[i] = a if i >= p else None
    return out

def evaluate(c, stats, base):
    """adds every signal of this candle list to stats[pattern] = [n, wins, sumR, big]; base = [bars, big bars]"""
    A = atr(c); n = len(c)
    hits = P.scan_all(c)
    def outcome(i, direction):
        if i + 1 + H > n or not A[i] or A[i] <= 0:
            return None
        e = c[i + 1][1]
        up, dn = e + (TP if direction > 0 else SL) * A[i], e - (SL if direction > 0 else TP) * A[i]
        if direction < 0:
            up, dn = e + SL * A[i], e - TP * A[i]
        for r in c[i + 1:i + 1 + H]:
            hit_up, hit_dn = r[2] >= up, r[3] <= dn
            if direction > 0:
                if hit_dn: return -SL
                if hit_up: return TP
            else:
                if hit_up: return -SL
                if hit_dn: return TP
        return 0.0
    def big(i):
        if i + 1 + H > n or not A[i] or A[i] <= 0:
            return None
        return 1 if max(r[2] for r in c[i + 1:i + 1 + H]) >= c[i][4] + BIG * A[i] else 0
    for i in range(20, n):
        b = big(i)
        if b is not None:
            base[0] += 1; base[1] += b
    for name, idx in hits.items():
        d = -1 if P.PATTERNS[name][0] == "bear" else 1
        for i in idx:
            if i < 20: continue
            o, b = outcome(i, d), big(i)
            if o is None: continue
            s = stats.setdefault(name, [0, 0, 0.0, 0, 0])
            s[0] += 1; s[1] += 1 if o > 0 else 0; s[2] += o
            if b is not None: s[3] += b; s[4] += 1

def table(stats, base, minn):
    pb = base[1] / base[0] if base[0] else 0
    rows = []
    for k, s in stats.items():
        if s[0] < minn: continue
        win, ex = 100 * s[1] / s[0], s[2] / s[0]
        lift = (s[3] / s[4]) / pb if s[4] and pb else None
        rows.append((k, s[0], win, ex, lift))
    return rows, pb

def main():
    pairs = GET("https://api.coindcx.com/exchange/v1/derivatives/futures/data/active_instruments?margin_currency_short_name[]=USDT")
    pairs = [p if isinstance(p, str) else (p.get("pair") or p.get("symbol")) for p in pairs]
    pairs = sorted(p for p in pairs if p and p.startswith("B-") and p.endswith("_USDT"))
    w("# Pattern mining (real CoinDCX futures candles)"); w()
    def two_day(p):
        try:
            c = candles(p, "5", 2 * 86400, 300); return p, pump_gain(c), len(c)
        except Exception as e:
            return p, None, 0
    with ThreadPoolExecutor(8) as ex:
        sel = list(ex.map(two_day, pairs))
    ok = [x for x in sel if x[1] is not None]
    pumped = [x[0] for x in ok if PUMP_MIN <= x[1] <= PUMP_MAX]
    rest = [x[0] for x in ok if x[1] < PUMP_MIN / 2]
    random.seed(7); control = random.sample(rest, min(60, len(rest)))
    w("Coins checked: %d. Pumped >= %g%% (and <= 200%%) low->high within the last 2 days: **%d**. Control group (moved < %g%%): %d coins." % (len(ok), PUMP_MIN, len(pumped), PUMP_MIN / 2, len(control)))
    top = sorted([x for x in ok if x[0] in pumped], key=lambda x: -x[1])[:25]
    w("Biggest 2-day pumps: " + ", ".join("%s %+.0f%%" % (x[0].split('-')[1][:-5], x[1]) for x in top)); w()
    results = {}
    for tfname, resl, secs, step in TFS:
        res_ok = None
        for grp, names in (("P", pumped), ("C", control)):
            stats, base = {}, [0, 0]; used = 0
            def run(p):
                nonlocal res_ok
                for r in resl:
                    try:
                        c = candles(p, r, secs, step)
                    except Exception:
                        continue
                    if len(c) >= 60:
                        return p, r, c
                return p, None, []
            with ThreadPoolExecutor(8) as ex:
                got = list(ex.map(run, names))
            for p, r, c in got:
                if r is None: continue
                res_ok = r; used += 1
                evaluate(c, stats, base)
            results[(tfname, grp)] = (stats, base, used)
        RES_USED[tfname] = res_ok
        w("- %s: resolution code accepted by CoinDCX = %s; pumped coins with data %d, control %d" % (tfname, res_ok, results[(tfname, "P")][2], results[(tfname, "C")][2]))
    w()
    for tfname, *_ in TFS:
        sp, bp, up_ = results[(tfname, "P")]; sc, bc, uc = results[(tfname, "C")]
        minn = 15 if tfname in ("4h", "1d") else 40
        rows, pb = table(sp, bp, minn); crow, cb = table(sc, bc, 1)
        cmap = {r[0]: r for r in crow}
        w("## %s candles  (pumped coins: %d, candles checked: %d; chance of a big move after ANY candle: %.1f%%; control: %.1f%%)" % (tfname, up_, bp[0], 100 * pb, 100 * cb)); w()
        if not rows:
            w("not enough signals / data for this timeframe"); w(); continue
        w("Trade test = +%.1f ATR target vs -%.1f ATR stop within %d candles; random entry would win about %.0f%%." % (TP, SL, H, 100 * SL / (TP + SL))); w()
        w("| pattern | dir | signals | win % | expectancy R | big-move lift | control win % | control lift |"); w("|---|---|---|---|---|---|---|---|")
        for k, n, win, ex_, lift in sorted(rows, key=lambda r: -r[3])[:14]:
            cr = cmap.get(k)
            w("| %s | %s | %d | %.0f | %+.2f | %s | %s | %s |" % (k, P.PATTERNS[k][0], n, win, ex_, "%.1fx" % lift if lift else "-", "%.0f (n=%d)" % (cr[2], cr[1]) if cr else "-", "%.1fx" % cr[4] if cr and cr[4] else "-"))
        w(); w("Most common signals right BEFORE a big move (lift, min %d signals):" % minn); w()
        w("| pattern | signals | big-move lift | win % |"); w("|---|---|---|---|")
        for k, n, win, ex_, lift in sorted([r for r in rows if r[4]], key=lambda r: -r[4])[:8]:
            w("| %s | %d | %.1fx | %.0f |" % (k, n, lift, win))
        w()
    w("## Honest limits"); w("- Coins were chosen BECAUSE they pumped (hindsight). The control group shows whether a pattern is special to pumping coins or just common everywhere.")
    w("- Only the last 7 days (5m), 30 days (15m), 150 days (4h), 400 days (1d) of each coin; 4h/1d numbers rest on few signals. Win % ignores fees and slippage.")
    w("- A pattern with expectancy below about +0.15R after many signals, or a lift close to 1.0x, is noise, not an edge.")

try:
    main()
except Exception:
    w("MINE CRASHED"); w(traceback.format_exc()[-1500:])
os.makedirs("lab_results", exist_ok=True)
open("lab_results/pattern_mine.md", "w", encoding="utf-8").write("\n".join(OUT) + "\n")
