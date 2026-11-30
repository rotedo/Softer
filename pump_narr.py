"""NARRATIVE test (lab only, real data on the GitHub Action). A narrative = a CoinGecko category (AI, memes, RWA, gaming...).
Question: in which narratives did the big pumps (+100% within 3 days) and the early-start alerts (BIG-MOVE WATCH rules) happen, and how often did those alerts really run?
Caveat: category membership is TODAY's membership applied to the last 60 days (hindsight), so use it to rank narratives, not as a promise."""
import json, time, urllib.request
import pump_multi as MU
import pump_big as PB

CG = "https://api.coingecko.com/api/v3"
SKIP = ("exchange", "binance", "coinbase", "ecosystem", "portfolio", "capital", "ventures", "stablecoin", "wrapped", "bridged", "tokenized", "yield-bearing", "liquid staking")


def _get(url):
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 narrative-lab"})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception:
            time.sleep(20 * (k + 1))
    return None


def category_map(limit=70):
    """{SYMBOL: [category names]} from the biggest categories (excluding generic or ecosystem-only ones)"""
    cats = _get(CG + "/coins/categories") or []
    cats = [c for c in cats if (c.get("market_cap") or 0) > 1e8 and not any(s in (c.get("id") or "") for s in SKIP)]
    cats.sort(key=lambda c: -(c.get("market_cap") or 0))
    m = {}
    for c in cats[:limit]:
        time.sleep(2.3)
        rows = _get(f"{CG}/coins/markets?vs_currency=usd&category={c['id']}&order=market_cap_desc&per_page=250&page=1") or []
        for r in rows:
            m.setdefault((r.get("symbol") or "").upper(), []).append(c["name"])
    return m


def run_narr(his, uni, folds, notes):
    BPD = MU.BPD
    days = max(len(c) for c in uni.values()) / BPD
    cmap = category_map()
    allc = {**his, **uni}
    base = lambda s: s[:-4] if s.endswith("USDT") else s
    cats = lambda s: cmap.get(base(s).upper()) or cmap.get(base(s).upper().lstrip("1000000").lstrip("1000")) or []
    ep = {s: PB.episodes(c, BPD, 2.0) for s, c in allc.items()}
    ev = {s: PB.coin_events(s, c, BPD) for s, c in allc.items()}

    def alerts(s):  # BIG-MOVE WATCH rules (loose): vol>=8x, 1h>=6%, <=30% from 24h low, one alert per coin per 3 days
        out, last = [], -10 ** 9
        for e in sorted(ev[s], key=lambda z: z["i"]):
            if e["v5"] >= 8 and e["m1"] >= 6 and e["i"] - last >= 3 * BPD:
                out.append(e); last = e["i"]
        return out
    AL = {s: alerts(s) for s in allc}
    tag = lambda s: cats(s) or ["(no category found)"]
    G = {}
    for s in allc:
        for t in tag(s):
            g = G.setdefault(t, {"coins": set(), "al": [], "pumps": 0, "caught": 0})
            g["coins"].add(s); g["al"] += AL[s]; g["pumps"] += len(ep[s])
            for (s0, pk, hi_) in ep[s]:
                if any(s0 - 12 <= e["i"] <= pk and hi_ / e["px"] - 1 >= 0.3 for e in AL[s]):
                    g["caught"] += 1
    tot_p = sum(len(v) for v in ep.values()); tot_c = len(allc)
    tot_al = [e for s in allc for e in AL[s]]
    pc = lambda a, f: 100 * sum(f(e) for e in a) / len(a) if a else 0.0
    L = [f"NARRATIVE test ({days:.0f} days, 5-min charts, {tot_c} coins). pump = +100% within 3 days. alert = BIG-MOVE WATCH rule (green 5m candle, vol>=8x, 1h>=6%, <=30% above 24h low).",
         f"All coins: {tot_p} pumps ({tot_p / tot_c:.2f} per coin), {len(tot_al)} alerts, {pc(tot_al, lambda e: e['up3'] >= 50):.0f}% of alerts reached +50% in 3d, {pc(tot_al, lambda e: e['up3'] >= 20):.0f}% reached +20%.",
         "Categories = TODAY's CoinGecko membership (hindsight). A coin can sit in several narratives. Narratives with <5 coins are hidden.", "",
         "1) NARRATIVES by pump rate (pumps per coin). pumps/coin vs market average, alerts, % alerts reaching +50% / +100% in 3d, pumps the alert caught early (alert before the peak, >=30% still left)",
         "narrative                          coins pumps pumps/coin  x-avg | alerts  +50%  +100% | caught"]
    rows = [(k, g) for k, g in G.items() if len(g["coins"]) >= 5]
    rows.sort(key=lambda kg: -kg[1]["pumps"] / len(kg[1]["coins"]))
    avg = tot_p / tot_c if tot_c else 0
    for k, g in rows[:25]:
        r = g["pumps"] / len(g["coins"])
        L.append(f"{k[:34]:34} {len(g['coins']):5} {g['pumps']:5} {r:10.2f} {r / avg if avg else 0:6.1f} | {len(g['al']):6} {pc(g['al'], lambda e: e['up3'] >= 50):5.0f}% {pc(g['al'], lambda e: e['up3'] >= 100):5.0f}% | {g['caught']}/{g['pumps']}")
    L += ["", "2) WHICH NARRATIVES HAD THE PUMP COINS you know (hindsight)"]
    for s in his:
        if ep.get(s):
            L.append(f"{base(s):10} pumps {len(ep[s])}: " + ", ".join(tag(s)[:6]))
    L += ["", "3) STABILITY: narratives in the top 10 for pump rate in BOTH halves of the data (first 30 days vs last 30 days) are more trustworthy than one-time stars"]
    half = {}
    for h, (a, b) in (("first", (0, 0.5)), ("last", (0.5, 1.0))):
        cnt = {}
        for s in allc:
            n = len(allc[s])
            for (s0, pk, hi_) in ep[s]:
                if a * n <= s0 < b * n:
                    for t in tag(s):
                        cnt[t] = cnt.get(t, 0) + 1
        top = sorted(((k, v / len(G[k]["coins"])) for k, v in cnt.items() if len(G.get(k, {"coins": ()})["coins"]) >= 5), key=lambda kv: -kv[1])[:10]
        half[h] = [k for k, _ in top]
        L.append(f"{h} 30 days top: " + ", ".join(f"{k} ({v:.2f})" for k, v in top))
    both = [k for k in half["first"] if k in half["last"]]
    L.append("Top 10 in BOTH halves: " + (", ".join(both) if both else "none (narrative leadership changed completely: do not trust a fixed narrative list)"))
    L += ["", "Reading: narratives rotate fast. Use the live narrative board only to ADD a coin to your watch, never as a reason alone. " + "; ".join(notes[:1])]
    return "\n".join(L)
