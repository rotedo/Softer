"""Telegram news backtest, last 30 days (GitHub Actions: lab40.yml; public channel web previews t.me/s/<channel>).
Reads public channel posts, finds coin tickers that exist as CoinDCX futures, enters LONG at the open of the first 1m candle after the post (+0.10% slippage),
exits: SL 5%, at +8% stop moves to cost, then trails 5% below the peak, max 6h. Also reports best/worst move in 2h and for 1 minute later entry.
-> lab_results/tg_test.md, lab_results/replay_news.json"""
import os, re, json, random, time, html, urllib.request, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import lab30 as L
import lab39 as N

CH = ["binance_announcements", "BinanceExchange", "Binance_Announcements", "binance_listing", "cryptonews", "WatcherGuru", "whale_alert_io", "wublockchainenglish",
      "TreeNewsFeed", "CoinDeskTelegram", "cointelegraph", "upbit_news", "UpbitAnnouncements", "upbit_listing_alert", "bitgetglobal", "BybitAnnouncements", "OKXAnnouncements",
      "coinbaseassets", "CryptoRankNews", "crypto_news_alerts", "Cryptoquant_Official", "binance_pump", "lookonchain", "PhoenixNewsTelegram", "bitcoin_news", "CoinTelegraphNews"]
NOW, T0 = N.NOW, N.T0
BAD = set("USDT USD USDC ETF CEO SEC FED CPI GDP USA NEW AND THE FOR NFT DEX CEX API APY ATH ALL BIG TOP MAX SOL BTC ETH BNB XRP AMA KYC OTC IEO ICO IDO TGE LIVE FREE WILL HAS NOW OUT NEWS BUY SELL WITH FROM THIS THAT PRE AI ONE SUN".split())


def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"})
    return urllib.request.urlopen(r, timeout=25).read().decode("utf-8", "replace")


def posts(ch):
    out, before, pages = [], None, 0
    while pages < 300:
        try: t = get(f"https://t.me/s/{ch}" + (f"?before={before}" if before else ""))
        except Exception as e: return out, f"error {e}"
        pages += 1
        items = re.findall(r'data-post="[^"/]+/(\d+)".*?<time[^>]*datetime="([^"]+)"', t, re.S)
        txts = re.findall(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', t, re.S)
        blocks = re.split(r'<div class="tgme_widget_message_wrap', t)[1:]
        got = []
        for b in blocks:
            m = re.search(r'data-post="[^"/]+/(\d+)"', b); tm = re.search(r'<time[^>]*datetime="([^"]+)"', b); tx = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', b, re.S)
            if m and tm:
                ts = int(dt.datetime.fromisoformat(tm.group(1)).timestamp() * 1000)
                got.append((int(m.group(1)), ts, html.unescape(re.sub(r"<[^>]+>", " ", tx.group(1))).strip() if tx else ""))
        if not got: break
        out += got
        if min(g[1] for g in got) < T0: break
        before = min(g[0] for g in got)
        time.sleep(0.4)
    return [p for p in out if T0 <= p[1] <= NOW], f"ok {pages} pages"


def tickers(text, bases):
    s = set(re.findall(r"\$([A-Za-z0-9]{2,10})", text))
    s = {x.upper() for x in s}
    s |= {x for x in re.findall(r"\b([A-Z0-9]{3,10})\b", text)}
    return [x for x in s if x in bases and x not in BAD]


def simE(rows, j, e):
    out = {}
    for tr in (0.05,):
        sl, armed, peak, res = e * 0.95, False, e, None
        for k in range(j, min(len(rows), j + N.HOLD)):
            _, o, h, l, c, _q = rows[k]
            if l <= sl: res = (min(sl, o) / e - 1, k - j, "sl" if not armed else "trail"); break
            peak = max(peak, h)
            if not armed and peak >= e * 1.08: armed = True; sl = max(sl, e * (1 + 2 * N.FEE + 0.002))
            if armed: sl = max(sl, peak * (1 - tr))
        if res is None:
            k = min(len(rows) - 1, j + N.HOLD); res = (rows[k][4] / e - 1, k - j, "time")
        out[tr] = (res[0] - 2 * N.FEE,) + res[1:]
    return out[0.05]


def main():
    pairs = L.dcx_pairs()
    bases = {p[2:-5]: p for p in pairs if p[2:-5] not in ("BTC", "ETH")}
    allp, status = {}, {}
    with ThreadPoolExecutor(6) as ex:
        for ch, (ps, st) in zip(CH, ex.map(posts, CH)): allp[ch] = ps; status[ch] = f"{len(ps)} posts, {st}"
    ev = []
    for ch, ps in allp.items():
        for pid, ts, tx in ps:
            for tk in tickers(tx, bases): ev.append(dict(ch=ch, ts=ts, tk=tk, text=tx[:260]))
    ev.sort(key=lambda e: e["ts"])
    seen, ev2 = {}, []
    for e in ev:                                                            # first mention of a coin per 6 hours
        if e["ts"] - seen.get(e["tk"], 0) >= 6 * 3600000: ev2.append(e)
        seen[e["tk"]] = e["ts"] if e["ts"] - seen.get(e["tk"], 0) >= 6 * 3600000 else seen[e["tk"]]
    need = sorted({bases[e["tk"]] for e in ev2})
    with ThreadPoolExecutor(6) as ex: raw = dict(ex.map(N.candles, need))
    res = []
    for e in ev2:
        rows = raw.get(bases[e["tk"]]) or []
        if len(rows) < 500: continue
        j = next((k for k, r in enumerate(rows) if r[0] >= e["ts"]), None)
        if j is None or j + 130 >= len(rows) or rows[j][0] - e["ts"] > 120000: continue
        ent = rows[j][1] * (1 + N.SLIP)
        r0 = simE(rows, j, ent)
        e1 = rows[j + 1][1] * (1 + N.SLIP); r1 = simE(rows, j + 1, e1)
        up = max(r[2] for r in rows[j:j + 120]) / ent - 1; dn = min(r[3] for r in rows[j:j + 120]) / ent - 1
        e.update(sym=bases[e["tk"]], r0=r0, r1=r1, up=up, dn=dn, j=j, rows=rows); res.append(e)
    P = ["# TELEGRAM NEWS BACKTEST (last 30 days, public channels)", "", f"{L.ist(T0)} to {L.ist(NOW)} IST. Rule: LONG at the open of the next 1m candle after the post, SL 5%, at +8% stop to cost, then 5% trail, max 6h. Fee 0.08% + slippage 0.10% per side.", "",
         "## Channels read", "", "| Channel | Result |", "|---|---|"] + [f"| {c} | {s} |" for c, s in status.items()] + [""]
    P += [f"Posts with a CoinDCX coin ticker: {len(ev)}; after removing repeats (same coin within 6h): {len(ev2)}; with usable 1m data: {len(res)}.", ""]
    def tab(name, key):
        rs = [e[key][0] for e in res]
        if not rs: return f"| {name} | 0 | - | - | - | - |"
        w = sum(r > 0 for r in rs); eq, dd = N.account(rs)
        return f"| {name} | {len(rs)} | {w}/{len(rs)-w} ({w/len(rs)*100:.0f}%) | {sum(rs)/len(rs)*100:+.2f}% | Rs {eq:.0f} | {dd*100:.0f}% |"
    P += ["| Entry | Trades | Win/Loss | Avg per trade | Rs 1000 became (Rs 200 risk) | Max drawdown |", "|---|---|---|---|---|---|", tab("instant (next candle open)", "r0"), tab("1 candle later", "r1"), ""]
    if res:
        pump = sum(e["up"] >= 0.08 for e in res); dump = sum(e["dn"] <= -0.08 for e in res)
        P += [f"Within 2 hours after the post: {pump} coins went +8% or more, {dump} went -8% or more (a long loses on those).", ""]
        for ch in sorted({e['ch'] for e in res}):
            sub = [e for e in res if e["ch"] == ch]
            P.append(f"- {ch}: {len(sub)} trades, avg {sum(e['r0'][0] for e in sub)/len(sub)*100:+.2f}%")
        P.append("")
    random.seed(11)
    pick = sorted(random.sample(res, min(10, len(res))), key=lambda e: e["ts"])
    out = []
    for n, e in enumerate(pick, 1):
        rows, j = e["rows"], e["j"]
        ent = rows[j][1] * (1 + N.SLIP)
        out.append(dict(id=300 + n, sym=e["sym"], when=L.ist(e["ts"]), sig=rows[j][0], entry=ent, stop=ent * 0.95, side="LONG", setup="news", channel=e["ch"], text=e["text"],
                        pct=e["r0"][0] * 100, mins=e["r0"][1], how=e["r0"][2], up=e["up"] * 100, dn=e["dn"] * 100, m1=[list(x[:5]) for x in rows[max(0, j - 120): j + 361]]))
    P += ["## 10 random news trades (for the News page)", "", "| # | Coin | Time | Channel | Result | Held (min) | Best 2h | Worst 2h |", "|---|---|---|---|---|---|---|---|"]
    P += [f"| {o['id']} | {o['sym']} | {o['when']} | {o['channel']} | {o['pct']:+.1f}% | {o['mins']} | {o['up']:+.1f}% | {o['dn']:+.1f}% |" for o in out]
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/tg_test.md", "w", encoding="utf-8").write("\n".join(P) + "\n")
    json.dump({"made": L.ist(NOW), "v": 2, "trades": out}, open("lab_results/replay_news.json", "w"), separators=(",", ":"))
    print("\n".join(P))


if __name__ == "__main__":
    main()
