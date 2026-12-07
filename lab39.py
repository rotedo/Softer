"""News-pump proxy test on REAL CoinDCX 1-minute candles, 30 days (GitHub Actions: lab39.yml).
We cannot read old tweets. Proxy for 'news hits': a 1m candle that closes +2% or more, body >= 70% of range, volume >= 5x the average of the previous 30 candles.
That fires for real pumps AND for false alarms, so the result includes both (no hindsight).
Entry: close of the trigger candle (earliest possible) + 0.10% slippage; delay 0..3 candles tested.
Exit: hard SL 5% below entry; when price is +8% the stop jumps to cost (entry + fees); then trailing stop TR below the peak. Max hold 6h.
Money: Rs 1000, risk Rs 200 per trade (leverage so that a 5% stop = Rs 200 -> Rs 1000 position, 100% margin... capped at 5x)."""
import os, json, time, random
from concurrent.futures import ThreadPoolExecutor
import lab30 as L

DAY, MIN = 86400000, 60000
NOW = L.NOW
T0 = NOW - 30 * DAY
FEE, SLIP = 0.0008, 0.001
SL, ARM, HOLD = 0.05, 0.08, 360


def candles(pair):
    out, a, end, step = {}, T0 // 1000, NOW // 1000, 800 * 60
    while a < end:
        b = min(end, a + step)
        try:
            d = L.GET(f"{L.PUB}/market_data/candlesticks?pair={pair}&from={a}&to={b}&resolution=1&pcode=f")
        except Exception:
            d = []
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"]); t = t if t > 1e11 else t * 1000
            o, h, l, c, v = (float(k[x]) for x in ("open", "high", "low", "close", "volume"))
            if min(o, h, l, c) > 0: out[t] = (t, o, h, l, c, v * c)
        a = b
    return pair, [out[t] for t in sorted(out)]


def trades_for(sym, rows):
    """triggers on one coin -> list of dicts with result for each delay"""
    res, n, last = [], len(rows), -999
    for i in range(31, n - 2):
        t, o, h, l, c, q = rows[i]
        if i - last < 60 or c < o * 1.02 or (c - o) < 0.7 * (h - l): continue
        avg = sum(r[5] for r in rows[i - 30:i]) / 30
        if avg <= 0 or q < 5 * avg or rows[i - 1][4] <= 0: continue
        last = i
        by = {}
        for d in range(4):
            j = i + d
            if j + 1 >= n: continue
            by[d] = sim(rows, j)
        if len(by) == 4: res.append(dict(sym=sym, i=i, t=t, by=by))
    return res


def sim(rows, j, tr=None):
    """enter at close of candle j; returns {tr: (pct_result, minutes, exit_i, how)} for trailing widths"""
    e = rows[j][4] * (1 + SLIP)
    out = {}
    for tr in (0.03, 0.05, 0.08):
        sl, armed, peak, res = e * (1 - SL), False, e, None
        for k in range(j + 1, min(len(rows), j + 1 + HOLD)):
            _, o, h, l, c, _q = rows[k]
            if l <= sl:
                px = min(sl, o); res = (px / e - 1, k - j, k, "sl" if not armed else "trail"); break
            if h > peak: peak = h
            if not armed and peak >= e * (1 + ARM): armed = True; sl = max(sl, e * (1 + 2 * FEE + 0.002))
            if armed: sl = max(sl, peak * (1 - tr))
        if res is None:
            k = min(len(rows) - 1, j + HOLD); res = (rows[k][4] / e - 1, k - j, k, "time")
        out[tr] = (res[0] - 2 * FEE, res[1], res[2], res[3])
    return out


def account(rs):
    """rs list of net % results in time order -> Rs after risking Rs200 (cap 5x lev)"""
    eq = 1000.0; peak = eq; dd = 0
    for r in rs:
        pos = min(200 / SL, eq * 5)          # position size so that a full 5% stop = Rs 200
        eq += pos * r
        if eq <= 0: eq = 0; break
        peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    return eq, dd


def stats(ev, d, tr):
    rs = [e["by"][d][tr][0] for e in ev]
    if not rs: return "| - | 0 | - | - | - | - |"
    w = sum(r > 0 for r in rs)
    eq, dd = account(rs)
    return f"| {len(rs)} | {w}/{len(rs)-w} | {w/len(rs)*100:.0f}% | {sum(rs)/len(rs)*100:+.2f}% | Rs {eq:.0f} | {dd*100:.0f}% |"


def run(raw):
    ev = []
    for s, rows in raw.items(): ev += trades_for(s, rows)
    ev.sort(key=lambda e: e["t"])
    for e in ev:
        rows = raw[e["sym"]]
        e["mx"] = max(r[2] for r in rows[e["i"]: e["i"] + 120]) / rows[e["i"]][4] - 1
    P = ["# NEWS-PUMP PROXY TEST (real CoinDCX 1-minute candles, last 30 days)", "",
         f"{L.ist(T0)} to {L.ist(NOW)} IST | trigger = 1m candle +2% or more, strong body, volume >= 5x average. Fees 0.08% + slippage 0.10% per side. SL 5%, after +8% the stop moves to cost, then trails.",
         f"Coins loaded: {len(raw)}. Triggers found: {len(ev)}. Of them {sum(e['mx'] >= 0.08 for e in ev)} went +8% or more within 2 hours (real pumps), the others were false alarms.", "",
         "Each row = what happens if the bot enters N candles after the trigger candle closes (0 = instantly).", ""]
    H = ["| Trades | Win/Loss | Win % | Avg per trade | Rs 1000 became | Max drawdown |", "|---|---|---|---|---|---|"]
    for tr in (0.03, 0.05, 0.08):
        P += [f"## Trailing {tr*100:.0f}% below the peak (after +8%)", "", "| Entry delay " + H[0], "|---" + H[1]]
        for d in range(4): P.append(f"| {d} candles " + stats(ev, d, tr))
        P.append("")
    real = [e for e in ev if e["mx"] >= 0.08]
    P += ["## Only the real pumps (hindsight: reached +8%), trailing 5%", "", "| Entry delay " + H[0], "|---" + H[1]]
    for d in range(4): P.append(f"| {d} candles " + stats(real, d, 0.05))
    P += ["", "This last table is NOT tradable: the bot cannot know in advance which trigger will pump. It only shows the ceiling.", ""]
    random.seed(7)
    pick = sorted(random.sample(ev, min(10, len(ev))), key=lambda e: e["t"])
    out = []
    for n, e in enumerate(pick, 1):
        rows = raw[e["sym"]]; i = e["i"]
        r = e["by"][0][0.05]
        c = [list(x[:5]) for x in rows[max(0, i - 120): i + 361]]
        out.append(dict(id=200 + n, sym=e["sym"], when=L.ist(e["t"]), sig=e["t"] + MIN, entry=rows[i][4] * (1 + SLIP), stop=rows[i][4] * (1 + SLIP) * (1 - SL),
                        side="LONG", setup="news", pct=r[0] * 100, mins=r[1], how=r[3], mx=e["mx"] * 100, m1=c))
    P += ["## 10 random triggers (for the News page), instant entry, trailing 5%", "", "| # | Coin | Time | Result | Held (min) | Exit | Best move in 2h |", "|---|---|---|---|---|---|---|"]
    P += [f"| {o['id']} | {o['sym']} | {o['when']} | {o['pct']:+.1f}% | {o['mins']} | {o['how']} | {o['mx']:+.1f}% |" for o in out]
    return "\n".join(P) + "\n", out


def main():
    with ThreadPoolExecutor(6) as ex:
        raw = {s: r for s, r in ex.map(candles, L.dcx_pairs()) if len(r) > 2000}
    if len(raw) < int(os.environ.get("L39_MIN", 80)): raise RuntimeError(f"only {len(raw)} coins")
    txt, trades = run(raw)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/news_test.md", "w", encoding="utf-8").write(txt)
    json.dump({"made": L.ist(NOW), "v": 1, "trades": trades}, open("lab_results/replay_news.json", "w"), separators=(",", ":"))
    print(txt)


if __name__ == "__main__":
    main()
