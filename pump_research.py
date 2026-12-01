"""Pump Research module (NEW, standalone). Nothing in the old app is changed except 3 small hooks (see CHANGES.md).

  detect(candles, max_s, min_pct)  -> pump events (exact Low -> High, uses real timestamps)
  start_scan(days, dur_h, pct)     -> background job over every CoinDCX USDT pair, no limit on the number of coins
  report(pair, low_ts, high_ts)    -> one evidence bundle + AI timeline for ONE pump event (cached in research.db)
  patterns()                       -> signals that repeat across the reports saved so far
  snapshot_loop()                  -> optional: every 5 min stores order-book averages (CoinDCX has NO historical order book)

Data labels used everywhere:  verified = exchange / API data, observed = computed from it, hypothesis = AI text, missing = could not be checked.
Candle source = the same CoinDCX public candles the app already uses (market_live.GET). Never raises to the caller: every section is wrapped."""
import json, os, sqlite3, statistics, threading, time, uuid, urllib.parse, urllib.request
from collections import deque
from concurrent.futures import ThreadPoolExecutor

DCX_PUB = "https://public.coindcx.com"
HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("RESEARCH_DB") or os.path.join(HERE, "research.db")
JOBS = {}
RETRACE = 0.5      # a pump event is closed when price gave back 50% of its Low->High move
_lock = threading.Lock()


# ------------------------------------------------------------------ small helpers
def GET(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 pump-research", "Accept": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def _db():
    con = sqlite3.connect(DB, timeout=10)
    con.execute("CREATE TABLE IF NOT EXISTS reports(pair TEXT, low_ts INTEGER, made INTEGER, body TEXT, PRIMARY KEY(pair, low_ts))")
    con.execute("CREATE TABLE IF NOT EXISTS book5(ts INTEGER, pair TEXT, bid_usd REAL, ask_usd REAL, imb REAL, wall_usd REAL, spread_bps REAL)")
    con.execute("CREATE INDEX IF NOT EXISTS ix_book5 ON book5(pair, ts)")
    return con


def base(pair):  # B-PEPE_USDT -> PEPE
    return pair.split("-", 1)[-1].rsplit("_", 1)[0]


def iso(ts):
    return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(ts)) if ts else None


# ------------------------------------------------------------------ candles
def candles(pair, t0, t1, res=5):
    """[[t, o, h, l, c, quote_vol], ...] oldest first. Fetched in chunks so a 30 day window works."""
    step = res * 60 if res < 1440 else 86400
    out, a = {}, int(t0)
    while a < t1:
        b = min(int(t1), a + 900 * step)
        d = GET(f"{DCX_PUB}/market_data/candlesticks?pair={pair}&from={a}&to={b}&resolution={res}&pcode=f")
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"])
            t = t // 1000 if t > 1e11 else t
            c = float(k["close"])
            out[t] = [t, float(k["open"]), float(k["high"]), float(k["low"]), c, float(k["volume"]) * c]
        a = b
    return [out[t] for t in sorted(out)]


def pairs():
    import market_live
    return market_live.pairs()


# ------------------------------------------------------------------ exact pump detection
def detect(c, max_s, min_pct):
    """c = candles oldest first. Returns events (oldest first).
    Rules: Low must be BEFORE the High and inside the max duration; a lower price after the pump never replaces the start Low;
    an event stays open while it makes new highs; it closes when price gives back RETRACE of the move or the duration window ended;
    after it closes a new event needs a new Low after that High (= several pumps in one coin are separate events).
    O(n) (monotone deque), so 30 days of 5m candles for 200 coins is fast."""
    ev, out, dq, n = None, [], deque(), len(c)

    def close(e):
        out.append(e)

    for i in range(n):
        t, o, h, l, cl = c[i][:5]
        if ev is None:
            while dq and t - c[dq[0]][0] > max_s:
                dq.popleft()
            lo_i = dq[0] if dq else None
            if cl >= o and (lo_i is None or l < c[lo_i][3]):  # green candle may start and finish inside itself
                lo_i = i
            if lo_i is not None and c[lo_i][3] > 0 and (h / c[lo_i][3] - 1) * 100 >= min_pct:
                ev = {"li": lo_i, "hi": i, "high": h}
            else:
                while dq and c[dq[-1]][3] >= l:
                    dq.pop()
                dq.append(i)
        else:
            low = c[ev["li"]][3]
            if h > ev["high"] and t - c[ev["li"]][0] <= max_s:
                ev["hi"], ev["high"] = i, h
            gone = (ev["high"] - cl) >= RETRACE * (ev["high"] - low)
            if gone or t - c[ev["li"]][0] > max_s and i > ev["hi"]:
                close(ev)
                ev, dq = None, deque([i])
    if ev:
        ev["open"] = True
        close(ev)
    res, last = [], c[-1] if c else None
    for e in out:
        lo, hi = c[e["li"]], c[e["hi"]]
        low, high = lo[3], e["high"]
        row = {"low": low, "low_ts": lo[0], "high": high, "high_ts": hi[0], "pct": round((high / low - 1) * 100, 2), "dur_s": hi[0] - lo[0]}
        if last:
            cur = last[4]
            r = (high - cur) / (high - low) if high > low else 0
            row.update(cur=cur, cur_pct=round((cur / low - 1) * 100, 2), retrace=round(r * 100, 1))
            fresh = last[0] - hi[0] <= 3 * (c[1][0] - c[0][0] if n > 1 else 300)
            row["status"] = "Ongoing" if (fresh and r < 0.05) else "Near High" if r <= 0.1 else "Retracing" if r < RETRACE else "Completed"
        res.append(row)
    return res


# ------------------------------------------------------------------ scan job (all coins, no limit)
def start_scan(days, dur_h, pct):
    jid = uuid.uuid4().hex[:10]
    J = JOBS[jid] = {"state": "running", "done": 0, "total": 0, "rows": [], "errors": 0, "t": time.time(), "args": [days, dur_h, pct]}

    def one(pair):
        try:
            now = int(time.time())
            res = 5 if days <= 7 else 15
            c = candles(pair, now - int((days + dur_h / 24) * 86400), now, res)
            for e in detect(c, int(dur_h * 3600), pct):
                if e["high_ts"] >= now - days * 86400:
                    e.update(pair=pair, sym=base(pair), res=res)
                    J["rows"].append(e)
        except Exception:
            J["errors"] += 1
        J["done"] += 1

    def run():
        try:
            ps = pairs()
            J["total"] = len(ps)
            with ThreadPoolExecutor(6) as ex:
                list(ex.map(one, ps))
            J["rows"].sort(key=lambda r: -r["pct"])
            J["state"] = "done"
        except Exception as e:
            J["state"], J["error"] = "error", str(e)[:200]
    threading.Thread(target=run, daemon=True).start()
    return jid


def job(jid):
    return JOBS.get(jid) or {"state": "gone"}


def chart(pair, low_ts, high_ts, res=5):
    """line chart points: 1 day before low .. 1 day after high (or now)"""
    now = int(time.time())
    c = candles(pair, low_ts - 86400, min(now, high_ts + 86400), res)
    return {"pts": [[r[0], r[4]] for r in c], "low_ts": low_ts, "high_ts": high_ts}


# ------------------------------------------------------------------ evidence sections
def _win(ts, a, b):  # window [ts-a, ts-b] in seconds before ts
    return ts - a, ts - b


def volume_section(c, low_ts, high_ts, move5_ts):
    """candle quote-volume vs the coin's own normal (median of the earliest 3 days of the window). Trade COUNT is not in CoinDCX candles."""
    base_v = [r[5] for r in c if r[0] < low_ts - 2 * 86400] or [r[5] for r in c if r[0] < low_ts] or [1]
    med = statistics.median(base_v) or 1e-9
    wins = [("4-5 days before", low_ts - 5 * 86400, low_ts - 4 * 86400), ("1-2 days before", low_ts - 2 * 86400, low_ts - 86400),
            ("last 6h before", low_ts - 6 * 3600, low_ts - 3600), ("last 1h before", low_ts - 3600, low_ts),
            ("pump start (first 1h)", low_ts, low_ts + 3600), ("at +5..10%", move5_ts, move5_ts + 3600), ("rest of pump", move5_ts + 3600, high_ts + 1)]
    out = []
    for name, a, b in wins:
        v = [r[5] for r in c if a <= r[0] < b]
        if v:
            mx = max(v)
            out.append({"window": name, "avg_x": round(statistics.mean(v) / med, 2), "max_x": round(mx / med, 1), "max_ts": next(r[0] for r in c if r[5] == mx and a <= r[0] < b),
                        "unusual": statistics.mean(v) / med >= 3 or mx / med >= 8})
    return {"normal_5m_usd": round(med), "windows": out, "note": "x = multiple of the coin's normal 5m volume. Trade count / single big trades are not in candles (missing)."}


def book_section(pair, low_ts, high_ts):
    """Order book history is NOT available from CoinDCX. We only have what snapshot_loop() stored (research.db) or the old collector 'book' table."""
    rows = []
    try:
        con = _db()
        rows = con.execute("SELECT ts, bid_usd, ask_usd, imb, wall_usd FROM book5 WHERE pair=? AND ts BETWEEN ? AND ? ORDER BY ts", (pair, low_ts - 5 * 86400, high_ts)).fetchall()
        con.close()
    except Exception:
        pass
    if len(rows) < 6:
        return {"available": False, "note": "No order-book snapshots were stored for this period. CoinDCX gives no historical order book; turn on the snapshot job (CHANGES.md step 4) so FUTURE pumps have it."}
    imb = [r[3] for r in rows]
    norm = statistics.median([r[3] for r in rows if r[0] < low_ts - 86400] or imb)
    out = []
    for name, a, b in (("1-5 days before", low_ts - 5 * 86400, low_ts - 86400), ("last 24h before", low_ts - 86400, low_ts - 900), ("last 15 min before", low_ts - 900, low_ts), ("during pump", low_ts, high_ts)):
        w = [r for r in rows if a <= r[0] < b]
        if w:
            out.append({"window": name, "avg_bid_usd": round(statistics.mean(r[1] for r in w)), "avg_ask_usd": round(statistics.mean(r[2] for r in w)), "avg_imbalance": round(statistics.mean(r[3] for r in w), 3),
                        "max_wall_usd": round(max(r[4] for r in w)), "snapshots": len(w), "unusual": statistics.mean(r[3] for r in w) > norm + 0.15})
    return {"available": True, "normal_imbalance": round(norm, 3), "windows": out, "note": "imbalance = bid / (bid + ask) within 1% of mid; 0.5 = balanced."}


def snapshot_once(plist):
    con = _db()
    now = int(time.time())
    for p in plist:
        try:
            d = GET(f"{DCX_PUB}/market_data/orderbook?pair={p}", 8)
            bids = sorted(((float(k), float(v)) for k, v in d["bids"].items()), reverse=True)
            asks = sorted((float(k), float(v)) for k, v in d["asks"].items())
            mid = (bids[0][0] + asks[0][0]) / 2
            b = [(x, q) for x, q in bids if x >= mid * 0.99]
            a = [(x, q) for x, q in asks if x <= mid * 1.01]
            bu, au = sum(x * q for x, q in b), sum(x * q for x, q in a)
            wall = max([x * q for x, q in b] or [0])
            con.execute("INSERT INTO book5 VALUES(?,?,?,?,?,?,?)", (now, p, bu, au, bu / (bu + au) if bu + au else 0.5, wall, (asks[0][0] / bids[0][0] - 1) * 1e4))
        except Exception:
            pass
    con.commit()
    con.close()


def snapshot_loop(every=300, keep_days=40):
    """optional background loop: one order-book snapshot per pair every 5 min (tiny rows, 5-min average is what the report uses)"""
    while True:
        try:
            snapshot_once(pairs())
            con = _db()
            con.execute("DELETE FROM book5 WHERE ts < ?", (int(time.time()) - keep_days * 86400,))
            con.commit()
            con.close()
        except Exception:
            pass
        time.sleep(every)


def futures_section(sym, low_ts, high_ts):
    """Binance + Bybit public data (no key): open interest, funding, long/short. Compared against the CoinDCX low/high time."""
    out, t0, t1 = {}, (low_ts - 5 * 86400) * 1000, (high_ts + 3600) * 1000

    def chg(rows, f, a, b):  # % change of metric between two moments
        x = [f(r) for r in rows if a <= r[0] < b]
        return round((x[-1] / x[0] - 1) * 100, 1) if len(x) > 1 and x[0] else None
    try:
        s = sym + "USDT"
        oi = GET(f"https://fapi.binance.com/futures/data/openInterestHist?symbol={s}&period=5m&limit=500&endTime={t1}")
        rows = [(int(r["timestamp"]) // 1000, float(r["sumOpenInterestValue"])) for r in oi]
        out["binance_oi"] = {"before_pump_6h_pct": chg(rows, lambda r: r[1], low_ts - 6 * 3600, low_ts), "during_pump_pct": chg(rows, lambda r: r[1], low_ts, high_ts + 1), "points": len(rows)}
        fr = GET(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}&startTime={t0}&endTime={t1}&limit=1000")
        f = [(int(r["fundingTime"]) // 1000, float(r["fundingRate"])) for r in fr]
        out["binance_funding"] = {"min_before": min([x[1] for x in f if x[0] < low_ts] or [None]), "max_during": max([x[1] for x in f if low_ts <= x[0] <= high_ts] or [None]), "last_before": next((x[1] for x in reversed(f) if x[0] < low_ts), None)}
        ls = GET(f"https://fapi.binance.com/futures/data/globalLongShortAccountRatio?symbol={s}&period=5m&limit=500&endTime={t1}")
        l2 = [(int(r["timestamp"]) // 1000, float(r["longShortRatio"])) for r in ls]
        out["binance_long_short"] = {"before": next((x[1] for x in reversed(l2) if x[0] < low_ts), None), "at_high": next((x[1] for x in l2 if x[0] >= high_ts), None)}
    except Exception as e:
        out["binance_error"] = f"{type(e).__name__} (coin may not be on Binance futures, or Binance is blocked from this server)"
    try:
        oi = GET(f"https://api.bybit.com/v5/market/open-interest?category=linear&symbol={sym}USDT&intervalTime=5min&startTime={t0}&endTime={t1}&limit=200")["result"]["list"]
        rows = sorted((int(r["timestamp"]) // 1000, float(r["openInterest"])) for r in oi)
        out["bybit_oi"] = {"before_pump_6h_pct": chg(rows, lambda r: r[1], low_ts - 6 * 3600, low_ts), "during_pump_pct": chg(rows, lambda r: r[1], low_ts, high_ts + 1), "points": len(rows)}
    except Exception as e:
        out["bybit_error"] = type(e).__name__
    try:  # liquidations are only in the old collector (live feed); history is not public
        import sqlite3 as s3
        con = s3.connect(f"file:{os.environ.get('DB_PATH', 'orderflow.db')}?mode=ro", uri=True, timeout=2)
        r = con.execute("SELECT count(*), sum(notional), max(notional) FROM liqs WHERE sym=? AND ts BETWEEN ? AND ?", (sym + "USDT", (low_ts - 3600) * 1000, high_ts * 1000)).fetchone()
        out["liquidations"] = {"count": r[0], "total_usd": r[1], "largest_usd": r[2]} if r and r[0] else {"note": "no liquidation records for this period (history is not public; collector only keeps live data)"}
        con.close()
    except Exception:
        out["liquidations"] = {"note": "no liquidation records for this period (history is not public; collector only keeps live data)"}
    return out


def chain_section(sym, low_ts, high_ts):
    """Reuses onchain.py (DexScreener / GeckoTerminal / Etherscan / Blockscout). Explorers return the NEWEST 100 transfers only, so old pumps may be capped."""
    import onchain
    out = {"dex": None, "transfers": None, "notes": []}
    s = onchain.spot_summary(sym)
    if not s or not s.get("found"):
        out["notes"].append((s or {}).get("reason") or "no DEX token found for this ticker (exchange-only coin, or non-EVM chain without explorer key)")
        return out
    out["dex"] = {k: s.get(k) for k in ("chain", "token", "liq_usd", "vol", "buys_1h", "sells_1h", "buy_share_1h", "age_h", "ambiguous")}
    out["notes"].append("DEX liquidity / volume are LIVE numbers (DexScreener has no history); past liquidity additions or removals cannot be verified from here.")
    try:
        hrs = (time.time() - low_ts) / 3600 + 24 * 5
        t = onchain.big_transfers(s["chain"], s["token"], s["price"], hours=hrs)
        now = time.time()
        for r in t.get("big", []) or []:
            ts = now - r["ago_h"] * 3600
            r["time"], r["vs_pump_start_min"], r["phase"] = iso(ts), round((ts - low_ts) / 60), "before pump" if ts < low_ts else "during pump" if ts <= high_ts else "after high"
            r["network"] = s["chain"]
        out["transfers"] = t
        if t.get("capped"):
            out["notes"].append("Explorer returned its newest 100 transfers only: transfers from the pump day may be missing (capped).")
    except Exception as e:
        out["notes"].append("transfers not checked: " + type(e).__name__)
    return out


def market_section(c, low_ts, high_ts):
    """did BTC / ETH move first? lag between their move and the coin's pump start + correlation of 5m returns"""
    out = {}
    for name, pair in (("BTC", "B-BTC_USDT"), ("ETH", "B-ETH_USDT")):
        try:
            m = candles(pair, low_ts - 2 * 86400, high_ts, 5)
            hr, first = 12, None  # 1h = 12 candles; "moved" = 1h change >= 1.0%
            for i in range(hr, len(m)):
                ch = (m[i][4] / m[i - hr][4] - 1) * 100
                if abs(ch) >= 1.0 and m[i][0] <= low_ts + 3600:
                    first = (m[i][0], round(ch, 2))
            by = {r[0]: r[4] for r in m}
            xs = [(c[i][4] / c[i - 1][4] - 1, by[c[i][0]] / by[c[i - 1][0]] - 1) for i in range(1, len(c)) if low_ts <= c[i][0] <= high_ts and c[i][0] in by and c[i - 1][0] in by]
            corr = statistics.correlation([a for a, b in xs], [b for a, b in xs]) if len(xs) > 10 else None
            out[name] = {"last_1h_move_before_pump": first and {"time": iso(first[0]), "pct": first[1], "min_before_pump_start": round((low_ts - first[0]) / 60)}, "return_corr_during_pump": round(corr, 2) if corr is not None else None,
                         "pct_during_coin_pump": round((m[-1][4] / next(r[4] for r in m if r[0] >= low_ts) - 1) * 100, 2)}
        except Exception as e:
            out[name] = {"error": type(e).__name__}
    return out


def news_section(sym, low_ts, high_ts):
    """Gemini + Google Search grounding (llm.TL.search). Output is AI-generated text: the report labels it 'hypothesis / verify the links'."""
    import agents, llm
    ks = agents.keys()
    if not ks:
        return {"text": None, "note": "no AI key saved (Settings > AI keys)"}
    q = (f"Crypto coin {sym}. Its price rose sharply from {iso(low_ts)} to {iso(high_ts)}. Search the web for everything that could explain it in the 5 days before and during that time: "
         "project announcements, exchange listings, token burns, partnerships, upgrades, ecosystem news, regulation, influencer/social attention, market-wide news, news about BTC/ETH or related coins. "
         "For EACH item write one line: [date time UTC] | what happened | source URL | published before or after the pump start. If nothing relevant is found say so. Never invent items or links.")
    llm.TL.search, llm.TL.task = True, "chat"
    try:
        return {"text": agents.gemini(ks, "You are a careful crypto researcher. Only report what you can source.", q, timeout=90)}
    finally:
        llm.TL.search = False


# ------------------------------------------------------------------ full report
def report(pair, low_ts, high_ts, force=False):
    low_ts, high_ts = int(low_ts), int(high_ts)
    con = _db()
    if not force:
        r = con.execute("SELECT body FROM reports WHERE pair=? AND low_ts=?", (pair, low_ts)).fetchone()
        if r:
            con.close()
            return json.loads(r[0])
    sym = base(pair)
    rep = {"pair": pair, "sym": sym, "low_ts": low_ts, "high_ts": high_ts, "made": int(time.time()), "sections": {}}
    S = rep["sections"]
    c = []
    try:
        c = candles(pair, low_ts - 6 * 86400, min(int(time.time()), high_ts + 86400), 5)
        lo = next(r for r in c if r[0] == low_ts)
        mv = next((r[0] for r in c if r[0] >= low_ts and r[4] >= lo[3] * 1.05), low_ts)
        rep["move5_ts"] = mv
        rep["move5_after_min"] = round((mv - low_ts) / 60)
        S["volume"] = volume_section(c, low_ts, high_ts, mv)
    except Exception as e:
        S["volume"] = {"error": f"{type(e).__name__}: {str(e)[:80]}"}
    for name, fn, args in (("order_book", book_section, (pair, low_ts, high_ts)), ("futures", futures_section, (sym, low_ts, high_ts)), ("chain", chain_section, (sym, low_ts, high_ts)),
                           ("market", market_section, (c, low_ts, high_ts)), ("news", news_section, (sym, low_ts, high_ts))):
        try:
            S[name] = fn(*args)
        except Exception as e:
            S[name] = {"error": f"{type(e).__name__}: {str(e)[:80]}"}
    rep["flags"] = flags(S)
    rep["ai"] = ai_story(rep)
    con.execute("INSERT OR REPLACE INTO reports VALUES(?,?,?,?)", (pair, low_ts, rep["made"], json.dumps(rep, default=str)))
    con.commit()
    con.close()
    return rep


def flags(S):
    """simple yes / no list used by patterns(): which signals were present BEFORE the pump started"""
    f = {}
    v = (S.get("volume") or {}).get("windows") or []
    f["volume_spike_before"] = any(w["unusual"] for w in v if w["window"] in ("1-2 days before", "last 6h before", "last 1h before"))
    f["volume_spike_early_5_10pct"] = any(w["unusual"] for w in v if w["window"] == "at +5..10%")
    ob = (S.get("order_book") or {})
    f["orderbook_buy_pressure_before"] = bool(ob.get("available") and any(w["unusual"] for w in ob["windows"] if "before" in w["window"]))
    fu = S.get("futures") or {}
    oi = (fu.get("binance_oi") or {}).get("before_pump_6h_pct")
    f["oi_rise_before"] = bool(oi is not None and oi >= 5)
    fr = (fu.get("binance_funding") or {}).get("last_before")
    f["funding_negative_before"] = bool(fr is not None and fr < 0)
    tr = ((S.get("chain") or {}).get("transfers") or {}).get("big") or []
    f["big_transfer_before"] = any(r.get("phase") == "before pump" for r in tr)
    mk = S.get("market") or {}
    f["btc_or_eth_moved_first"] = any((mk.get(k) or {}).get("last_1h_move_before_pump") for k in ("BTC", "ETH"))
    return f


def ai_story(rep):
    """Final written report: chronological, every claim labelled VERIFIED / OBSERVED / CORRELATION / HYPOTHESIS / NOT VERIFIED."""
    import agents, llm
    ks = agents.keys()
    if not ks:
        return {"text": None, "note": "no AI key saved (Settings > AI keys); the data sections above are still complete"}
    data = json.dumps({k: v for k, v in rep.items() if k != "ai"}, default=str)[:24000]
    sys_p = ("You write a chronological research report about ONE crypto pump from the JSON evidence only. Label every statement with exactly one tag: "
             "[VERIFIED] (exchange/API number), [OBSERVED] (computed unusual activity), [CORRELATION] (happened near the pump, causality unproven), [HYPOTHESIS] (your idea), [NOT VERIFIED] (data missing). "
             "Never claim a transfer, news item or whale CAUSED the pump. State the minutes between each unusual event and the pump start (negative = before). "
             "Separate 'signals that appeared BEFORE the pump' from 'signals only AFTER it started'. Mention missing data honestly (e.g. order book not stored). Keep it under 350 words, plain text, Hindi-English mix is fine.")
    try:
        llm.TL.task = "chat"
        return {"text": agents.gemini(ks, sys_p, data, timeout=90)}
    except Exception as e:
        return {"text": None, "note": "AI step failed: " + type(e).__name__}


def patterns():
    """what repeats across all saved reports"""
    con = _db()
    rows = [json.loads(b) for (b,) in con.execute("SELECT body FROM reports")]
    con.close()
    if not rows:
        return {"n": 0, "note": "No reports saved yet. Open reports for several pumps first."}
    keys = sorted({k for r in rows for k in r.get("flags", {})})
    tab = [{"signal": k, "count": sum(1 for r in rows if r["flags"].get(k)), "of": len(rows), "pct": round(100 * sum(1 for r in rows if r["flags"].get(k)) / len(rows))} for k in keys]
    lead = [r["move5_after_min"] for r in rows if "move5_after_min" in r]
    return {"n": len(rows), "signals": sorted(tab, key=lambda x: -x["pct"]), "median_minutes_to_plus5pct": statistics.median(lead) if lead else None,
            "coins": [{"sym": r["sym"], "low": iso(r["low_ts"]), "flags": [k for k, v in r["flags"].items() if v]} for r in rows]}


# ------------------------------------------------------------------ HTTP entry used by api.py
def handle(p, qs):
    """p = path, qs = parse_qs dict -> (status, obj)"""
    g = lambda k, d=None: (qs.get(k) or [d])[0]
    if p == "/api/research/scan":
        return 200, {"id": start_scan(float(g("days", 7)), float(g("dur_h", 24)), float(g("pct", 20)))}
    if p == "/api/research/job":
        return 200, job(g("id", ""))
    if p == "/api/research/chart":
        return 200, chart(g("pair"), int(g("low")), int(g("high")))
    if p == "/api/research/report":
        return 200, report(g("pair"), int(g("low")), int(g("high")), g("force") == "1")
    if p == "/api/research/patterns":
        return 200, patterns()
    return 404, {"error": "unknown research route"}
