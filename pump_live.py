"""Live toll booth. Nothing is saved: every 5 minutes the freshly closed 5m candles of the CoinDCX futures coins drive past the sensors,
unusual ones raise a Telegram alert, the rest are forgotten (only the last 30 alerts stay in memory for the /pump page).
 * CANDLES come only from CoinDCX. All other data (open interest, funding, order book) comes from other exchanges and is never used for charts.
 * Stage 1 (cheap, all coins): volume_spike + price_momentum on the last candles. Stage 2 (only the few that pass): open interest + funding + all sensors.
 * An alert needs at least MIN_STRATEGIES sensors. The Telegram alert goes out FIRST; the AI 'why is it rising' message follows as a 2nd message.
ON/OFF is saved in the app database (store.kv key 'pump_live'), default OFF, and survives restarts."""
import asyncio, json, logging, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pump_config as cfg
import pump_download as D
import pump_strategies as S
import pump_select as SEL

DCX, DCX_PUB = "https://api.coindcx.com", "https://public.coindcx.com"
STEP = 300_000
MAJORS = {"BTC", "ETH", "BNB", "XRP", "SOL", "USDC"}
ST = {"watch": {}, "on": None, "cycles": 0, "coins": 0, "caught": 0, "last_cycle_s": None, "last_error": "", "recent": [], "last_alert": {}, "selector": SEL.Selector(), "skipped": []}
U = {"t": 0, "pairs": [], "all": [], "bn": {}, "bn_vol": {}}
HR = {}  # pair -> (time, avg 5m USD volume over ~7 days, 24h low): hourly cache for the big-move watch
BIGST = {}  # pair -> {"n": alerts today, "px": last alert price, "t": last alert time}  # universe cache (refreshed hourly)


def GET(url):
    """plain JSON GET (replaceable in tests)"""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 pump-system"})
    return json.load(urllib.request.urlopen(req, timeout=20))


def is_on():
    if ST["on"] is None:
        try:
            import store
            ST["on"] = bool(store.kv_get("pump_live", False))
        except Exception:
            ST["on"] = False
    return ST["on"]


def set_on(on):
    ST["on"] = bool(on)
    try:
        import store
        store.kv_set("pump_live", ST["on"])
    except Exception:
        pass


SENSOR_HI = {"volume_spike": "volume अचानक बढ़ा", "price_momentum": "कीमत तेज़ी से ऊपर + पुरानी high टूटी", "open_interest": "Open Interest तेज़ी से बढ़ा",
             "funding_rate": "funding असामान्य", "oi_build": "OI जमा हो रहा है", "trades_spike": "ट्रेड की संख्या उछली", "range_expansion": "कैंडल का आकार फैला"}
JOURNAL = []  # forward test: every alert with its reasons, and later its outcome. Only alerts are kept (small), saved in the app database.
JLOADED = [False]


def _jload():
    if not JLOADED[0]:
        JLOADED[0] = True
        try:
            import store
            JOURNAL[:] = store.kv_get("pump_journal", []) or []
        except Exception:
            pass


def _jsave():
    try:
        import store
        store.kv_set("pump_journal", JOURNAL[:100])
    except Exception:
        pass


# 24h ALERT INBOX: every alert (big-move A/B + continuation, fast lane, old sensor pipeline) is kept for 24 hours, then auto-deleted.
# Only the alert row is stored (small), never candles. Saved in the app database (store.kv key 'pump_inbox'), same way as JOURNAL.
INBOX = []
ILOADED = [False]
IL = threading.Lock()
INBOX_TTL_MS = 24 * 3600 * 1000


def _iload():
    if not ILOADED[0]:
        ILOADED[0] = True
        try:
            import store
            INBOX[:] = store.kv_get("pump_inbox", []) or []
        except Exception:
            pass


def _isave():  # caller holds IL
    try:
        import store
        store.kv_set("pump_inbox", INBOX)
    except Exception:
        pass


def _iprune(now_ms):  # caller holds IL
    INBOX[:] = [e for e in INBOX if now_ms - e["ts"] < INBOX_TTL_MS]


def inbox_add(pair, px, trig, vx, m1, up, sensors, n=1, from_t=None):
    """one inbox row per alert. trig: A / B (big-move watch), F (fast lane), S (old sensor pipeline). n: alert number (>1 = continuation).
    from_t: start (ms) of the first candle that counts for the 'max % reached afterwards'. Never raises: the inbox can not stop an alert."""
    try:
        _iload()
        ts = int(time.time() * 1000)
        r1 = lambda v: None if v is None else round(float(v), 1)
        with IL:
            _iprune(ts)
            i = ts
            while any(e["id"] == i for e in INBOX):
                i += 1
            INBOX.insert(0, {"id": i, "ts": ts, "pair": pair, "sym": base(pair), "price": px, "trig": trig, "n": int(n), "vx": r1(vx), "m1": r1(m1), "up": r1(up),
                             "sensors": list(sensors), "max_pct": 0.0, "from": int(from_t or ts // STEP * STEP), "tick": False, "chance": None})
            del INBOX[500:]
            _isave()
            try:
                import unusual_log
                unusual_log.signal("PUMP-%s%s" % (trig, "" if int(n) == 1 else "+"), pair, px, "vx %s, 1h %s%%" % (r1(vx), r1(m1)))
            except Exception:
                pass
            return i
    except Exception as e:
        logging.warning("inbox add failed: %s", e)
    return None


def inbox_set_chance(i, pct):
    """the AI step's chance (%) for one alert (shown in the Inbox next to the tick). No-op if the entry is already gone."""
    if i is None:
        return
    try:
        _iload()
        with IL:
            for e in INBOX:
                if e["id"] == i:
                    e["chance"] = int(pct)
                    _isave()
                    return
    except Exception as e:
        logging.warning("inbox chance failed: %s", e)


def inbox_follow():
    """every cycle: delete entries older than 24h and raise 'max % reached afterwards' from the closed 5m candles after each alert (one fetch per coin)"""
    _iload()
    now = time.time() * 1000
    with IL:
        _iprune(now)
        todo = [(e["id"], e["pair"], e["price"], e["from"], e["ts"]) for e in INBOX]
    by = {}
    for t in todo:
        by.setdefault(t[1], []).append(t)
    new = {}
    for pair, rows in by.items():
        try:
            c = dcx_candles(pair, min(300, int((now - min(r[4] for r in rows)) // STEP) + 4))
        except Exception:
            continue
        for i, _, p0, frm, _ in rows:
            hs = [x["h"] for x in c if x["t"] >= frm]
            if hs and p0 > 0:
                new[i] = round(max(0.0, (max(hs) / p0 - 1) * 100), 1)
    with IL:
        ch = False
        for e in INBOX:
            if e["id"] in new and new[e["id"]] > e["max_pct"]:
                e["max_pct"], ch = new[e["id"]], True
        if ch:
            _isave()


def _hits():
    try:
        import store
        return store.kv_get("pump_hits", []) or []
    except Exception:
        return []


def _hits_save(h):
    try:
        import store
        store.kv_set("pump_hits", h)
    except Exception:
        pass


def inbox_tick(i, on=True):
    """owner marks (or un-marks) an alert as 'really pumped'. -> True if the entry still exists.
    A ticked coin is kept FOREVER as just {coin name, alert time} in store.kv 'pump_hits' (nothing else); every other alert is deleted after 24h."""
    _iload()
    with IL:
        for e in INBOX:
            if e["id"] == int(i):
                e["tick"] = bool(on)
                _isave()
                h = [x for x in _hits() if x["id"] != e["id"]]
                if on:
                    h.insert(0, {"id": e["id"], "sym": e["sym"], "ts": e["ts"]})
                _hits_save(h[:2000])
                return True
    return False


def inbox_view(day_start_ms=None):
    """entries (newest first) + hit-rate of today: alerts today vs ticked. day_start_ms = start of the owner's day (the app sends it; default = server midnight)"""
    _iload()
    now = time.time() * 1000
    if day_start_ms is None:
        lt = time.localtime()
        day_start_ms = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1)) * 1000
    with IL:
        _iprune(now)
        items = [{k: v for k, v in e.items() if k != "from"} for e in INBOX]
    today = [e for e in items if e["ts"] >= day_start_ms]
    tk = sum(1 for e in today if e["tick"])
    av = lambda xs: round(sum(xs) / len(xs)) if xs else None  # does the AI's chance really differ between coins you ticked and the others?
    ch = [e for e in items if e.get("chance") is not None]
    return {"items": items, "ai": {"n": len(ch), "avg_ticked": av([e["chance"] for e in ch if e["tick"]]), "avg_other": av([e["chance"] for e in ch if not e["tick"]])}, "hits": _hits()[:200], "stats": {"today": len(today), "ticked": tk, "rate": round(100 * tk / len(today), 1) if today else None, "total": len(items), "ticked_total": sum(1 for e in items if e["tick"])}}


def diagnose(rec, peak, peak_min, trough, trough_min, end):
    """plain-words verdict. -> (verdict RIGHT/WRONG, reason text). Uses only what was recorded at alert time + the price path after it."""
    hit = cfg.EVAL["hit_pct"]
    f = rec.get("feat", {})
    if peak >= hit:
        txt = f"✅ सही: {peak_min} मिनट में +{peak:.1f}% तक गया"
        if trough <= -5:
            txt += f" (पर पहले {trough_min} मिनट पर {trough:.1f}% तक गिरा था: जोखिम)"
        return "RIGHT", txt
    why = []
    if peak < 3:
        why.append(f"कोई follow-through नहीं: सबसे ऊपर सिर्फ़ +{peak:.1f}%")
    elif peak_min <= 30 and end < peak / 2:
        why.append(f"तेज़ स्पाइक जो लौट गया (pump & dump): {peak_min} मिनट में +{peak:.1f}%, अंत में {end:+.1f}%")
    else:
        why.append(f"उछाल +{peak:.1f}% तक ही पहुँचा, लक्ष्य +{hit:g}% था")
    if trough <= -5 and trough_min <= 30:
        why.append(f"alert के बाद {trough_min} मिनट में ही {trough:.1f}% गिरा")
    if f.get("imb") is not None and f["imb"] < 0.45:
        why.append(f"ऑर्डरबुक में बेचने वाले ज़्यादा थे (सिर्फ़ {int(f['imb'] * 100)}% bids)")
    if f.get("run", 0) > 8:
        why.append(f"alert के समय तक पहले ही +{f['run']:.0f}% चढ़ चुका था (देर से पकड़ा)")
    if f.get("fr") is not None and f["fr"] > 0.0005:
        why.append(f"funding बहुत ऊँची ({f['fr'] * 100:.3f}%): खरीदार पहले से भरे हुए थे")
    if not any(k in rec["reasons"] for k in ("open_interest", "oi_build", "funding_rate")):
        why.append("सिर्फ़ volume और कीमत के सेंसर थे, OI/funding से पुष्टि नहीं मिली")
    return "WRONG", "❌ गलत: " + "; ".join(why)


def follow_up():
    """checks pending alerts against the price after them; finalises after EVAL.horizon candles and tells Telegram"""
    _jload()
    now, changed = time.time(), False
    for rec in JOURNAL:
        if rec.get("verdict"):
            continue
        age = now - rec["ts"] / 1000
        if age < 600:
            continue
        try:
            n = min(300, int(age // 300) + 4)
            c = [x for x in dcx_candles(rec["pair"], n) if x["t"] >= rec["ts"] - 300_000 * 0]
        except Exception:
            continue
        c = [x for x in c if x["t"] + STEP > rec["ts"]]
        if not c:
            continue
        p0 = rec["price"]
        hi = max(c, key=lambda x: x["h"])
        lo = min(c, key=lambda x: x["l"])
        peak, trough = (hi["h"] / p0 - 1) * 100, (lo["l"] / p0 - 1) * 100
        pm, tm = max(0, (hi["t"] - rec["ts"]) // 60000), max(0, (lo["t"] - rec["ts"]) // 60000)
        end = (c[-1]["c"] / p0 - 1) * 100
        rec["path"] = {"peak": round(peak, 1), "peak_min": int(pm), "trough": round(trough, 1), "trough_min": int(tm), "now": round(end, 1)}
        done = age >= cfg.EVAL["horizon"] * 300 or peak >= cfg.EVAL["hit_pct"] * 2
        if done:
            rec["verdict"], rec["why"] = diagnose(rec, peak, int(pm), trough, int(tm), end)
            _tg(f"📋 {rec['sym']} अलर्ट का नतीजा ({time.strftime('%H:%M', time.localtime(rec['ts'] / 1000))} का)\n{rec['why']}")
        changed = True
    if changed:
        _jsave()


WATCH_MIN = 120  # a coin stays on the watch list this long after it last showed a sensor


def journal_view():
    _jload()
    return [{"ts": r["ts"], "sym": r["sym"], "price": r["price"], "verdict": r.get("verdict", ""), "why": r.get("why", ""), "path": r.get("path"),
             "reasons": r["reasons"]} for r in JOURNAL[:30]]


def status():
    now = time.time()
    watch = sorted(({"sym": base(p), "since_min": round((now - w["since"]) / 60), "sensors": w["sensors"], "alerted": w["alerted"]} for p, w in ST["watch"].items()), key=lambda w: w["since_min"])
    return {"watch": watch, "custom": list(S.CUSTOM), "custom_error": S.CUSTOM_ERROR, "on": is_on(), "cycles": ST["cycles"], "coins": ST["coins"], "caught": ST["caught"], "last_cycle_s": ST["last_cycle_s"],
            "last_error": ST["last_error"], "recent": ST["recent"][:30], "journal": journal_view()}


def base(pair):  # B-PEPE_USDT -> PEPE
    return pair.split("-", 1)[1].rsplit("_", 1)[0]


def bn_symbol(b):
    for s in (b + "USDT", "1000" + b + "USDT", "1000000" + b + "USDT"):
        if s in U["bn_vol"]:
            return s
    return None


def refresh_universe():
    """CoinDCX futures pairs (+ Binance 24h volume as the liquidity filter where the coin exists there)"""
    if time.time() - U["t"] < 3600 and U["pairs"]:
        return
    ins = GET(f"{DCX}/exchange/v1/derivatives/futures/data/active_instruments?margin_currency_short_name[]=USDT")
    pairs = [p if isinstance(p, str) else (p.get("pair") or p.get("symbol")) for p in ins]
    pairs = [p for p in pairs if p and p.startswith("B-") and p.endswith("_USDT") and base(p) not in MAJORS]
    try:
        U["bn_vol"] = {t["symbol"]: float(t["quoteVolume"]) for t in D.HTTP(D.BASE + "/fapi/v1/ticker/24hr")}
    except Exception as e:  # liquidity filter is optional
        logging.warning("binance 24h volume failed: %s", e)
        U["bn_vol"] = {}
    U["all"] = list(pairs)  # unfiltered: the big-move watch also looks at thin coins
    keep = []
    for p in pairs:
        s = bn_symbol(base(p))
        if s is None or U["bn_vol"].get(s, 0) >= cfg.LIVE["min_quote_vol_24h"]:
            keep.append(p)
    U["pairs"], U["t"] = keep, time.time()


def dcx_candles(pair, n):
    """last n CLOSED 5m candles of one CoinDCX futures pair, oldest first"""
    t1 = int(time.time())
    d = GET(f"{DCX_PUB}/market_data/candlesticks?pair={pair}&from={t1 - (n + 3) * 300}&to={t1}&resolution=5&pcode=f")
    out, now = [], int(time.time() * 1000)
    for k in d["data"] if isinstance(d, dict) else d:
        t = int(k["time"])
        t = t * 1000 if t < 1e11 else t
        if t + STEP > now:  # still forming
            continue
        o, h, l, c, v = (float(k[x]) for x in ("open", "high", "low", "close", "volume"))
        out.append({"t": t, "o": o, "h": h, "l": l, "c": c, "v": v, "q": v * c, "n": None, "tb": None, "oi": None, "fr": None})
    out.sort(key=lambda r: r["t"])
    return out[-n:]


def dcx_hourly(pair):
    """(avg 5m USD volume over ~7 days, 24h low, median hourly USD volume) from hourly candles; cached 1 hour"""
    h = HR.get(pair)
    if h and time.time() - h[0] < 3600:
        return h[1], h[2], h[3]
    t1 = int(time.time())
    d = GET(f"{DCX_PUB}/market_data/candlesticks?pair={pair}&from={t1 - 7 * 86400}&to={t1}&resolution=60&pcode=f")
    rows = []
    for k in d["data"] if isinstance(d, dict) else d:
        t = int(k["time"])
        rows.append((t * 1000 if t < 1e11 else t, float(k["low"]), float(k["volume"]) * float(k["close"])))
    rows.sort()
    rows = rows[:-1] if rows and rows[-1][0] + 3600_000 > time.time() * 1000 else rows  # drop the forming hour
    if len(rows) < 24:
        raise ValueError("too little history")
    avg5 = sum(r[2] for r in rows) / len(rows) / 12
    low24 = min(r[1] for r in rows[-24:])
    med = sorted(r[2] for r in rows)[len(rows) // 2]
    HR[pair] = (time.time(), avg5, low24, med)
    return avg5, low24, med


def big_check(pair, c):
    """BIG-MOVE WATCH test on closed 5m candles c. -> dict (what to show) or None. Uses only the past.
    Trigger A: green candle with >= big_vol_x times the usual 5m volume and 1h >= big_move_1h %.
    Trigger B (found best in the early5m test, catches FIGHT-type dead-base starts at +2%): last hour's volume >= big_hour_x times the usual hour and 1h >= big_hour_move %."""
    B = cfg.BIG
    if not B["big_on"] or len(c) < 14:
        return None
    last = c[-1]
    m1 = (last["c"] / c[-13]["c"] - 1) * 100
    st = BIGST.get(pair)
    again = bool(st and time.time() - st["t"] < 86400)
    if again:  # continuation: already alerted today, wants more % than last time and still some volume
        if st["n"] >= int(B["big_max_alerts"]) or last["c"] < st["px"] * (1 + B["big_repeat_pct"] / 100) or last["q"] < B["big_min_usd"]:
            return None
    elif m1 < min(B["big_move_1h"], B["big_hour_move"]):
        return None
    avg5, low24, medh = dcx_hourly(pair)
    if avg5 <= 0:
        return None
    vx = last["q"] / avg5
    v1h = sum(x["q"] for x in c[-12:])
    hx = v1h / medh if medh > 0 else 0
    low = min(low24, min(x["l"] for x in c))
    up = (last["c"] / low - 1) * 100 if low > 0 else 0
    if again:
        if vx < B["big_vol_x"] / 2 and hx < B["big_hour_x"] / 2:
            return None
        why = "A"
    else:
        a = last["c"] > last["o"] and last["q"] >= B["big_min_usd"] and vx >= B["big_vol_x"] and m1 >= B["big_move_1h"]
        b = hx >= B["big_hour_x"] and m1 >= B["big_hour_move"] and v1h >= B["big_min_usd"]
        if not (a or b) or up > B["big_max_up"]:
            return None
        why = "A" if a else "B"
    return {"pair": pair, "px": last["c"], "m1": m1, "up": up, "vx": vx, "hx": hx, "n": (st["n"] + 1) if again else 1, "t": last["t"], "why": why}


def big_text(b):
    ln = [f"🔥 BIG-MOVE WATCH {base(b['pair'])}USDT", f"Price: {b['px']:g}", f"1h change: {b['m1']:+.1f}%", f"Up from 24h low: {b['up']:+.0f}%", f"Volume: {b['vx']:.0f}x normal (last hour {b['hx']:.0f}x)"]
    ln.append("Alert #1: early signal" if b["n"] == 1 else f"Alert #{b['n']}: still going, +{cfg.BIG['big_repeat_pct']:g}% or more since last")
    ln.append("(Candidate only: about 1 in 10 becomes +50%. Check the chart yourself. Not advice)")
    return "\n".join(ln)


def bybit_funding():
    """funding rate of every Bybit perp in one call (used for coins that are not on Binance)"""
    try:
        d = GET("https://api.bybit.com/v5/market/tickers?category=linear")
        return {t["symbol"]: float(t["fundingRate"]) for t in d["result"]["list"] if t.get("fundingRate") not in (None, "")}
    except Exception:
        return {}


def extras(c, pair, fund, byb):
    """stage 2: put open interest (Binance) and funding (Binance, else Bybit) on the candles. Nothing is stored."""
    sym, b = bn_symbol(base(pair)), base(pair)
    if sym:
        try:
            h = D.HTTP(f"{D.BASE}/futures/data/openInterestHist?symbol={sym}&period=5m&limit=30")
            pts = sorted((int(r["timestamp"]), float(r["sumOpenInterestValue"])) for r in h)
            D._asof(c, pts, "oi", STEP)
        except Exception:
            pass
    fr = fund.get(sym) if sym else None
    if fr is None:
        fr = next((byb[x] for x in (b + "USDT", "1000" + b + "USDT") if x in byb), None)
    if fr is not None:
        for x in c[-20:]:
            x["fr"] = fr


def book_imbalance(pair):
    """share of bid volume in the top 50 CoinDCX levels (0.5 = balanced), or None"""
    try:
        d = GET(f"{DCX_PUB}/market_data/v3/orderbook/{pair}-futures/50")
        val = lambda side: sum(float(p) * float(q) for p, q in (side.items() if isinstance(side, dict) else [(l[0], l[1]) if isinstance(l, (list, tuple)) else (l["price"], l["quantity"]) for l in side]))
        b, a = val(d["bids"]), val(d["asks"])
        return round(b / (a + b), 2) if a + b else None
    except Exception:
        return None


def alert_text(pair, c, res, imb):
    ok = {k: n for k, (b, n) in res.items() if b}
    px = (c[-1]["c"] / c[-13]["c"] - 1) * 100 if len(c) > 13 else 0
    nm = base(pair) + "USDT"
    lines = [f"🚨 PUMP ALERT {nm}", f"Price: {c[-1]['c']:g}", f"1h change: {px:+.1f}%", f"Sensors: {len(ok)}/{len(res)}", "कारण (Reason):"]
    lines += [f"• {n[:1].upper() + n[1:]}" for k, n in ok.items()]
    if imb is not None:
        lines.append(f"• Orderbook: {int(imb * 100)}% bids")
    lines.append("(Auto scan, not advice)")
    return "\n".join(lines)


def _tg(text):
    try:
        import notify_tg
        ok = notify_tg.send("pump", text)   # the PUMP switch is checked right here, right now
        return {"ok": ok, "error": "" if ok else "switch off or Telegram error (see Alerts page)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _ai_keys():
    try:
        import agents
        return bool(agents.keys())
    except Exception:
        return False


def send_alert(pair, text, ctx, ref=None):
    """Sends one alert. AI step ON and an AI key saved: the AI first estimates the chance (%) from the alert's numbers + on-chain/DEX facts + news (waits at most
    cfg.AIGATE['wait_sec'] seconds, in its own thread so the scanner never waits), then the alert goes out with one extra line. Otherwise it goes out right now, exactly
    as before. The alert is ALWAYS sent: AI slow, AI error, no answer = no extra line. ref['id'] = the inbox row of this alert (filled by inbox_add)."""
    if not (cfg.AIGATE["on"] and _ai_keys()):
        _tg(text)
        return
    pid = _pending_add(pair, text)
    threading.Thread(target=_gated, args=(pair, text, ctx, ref if ref is not None else {}, pid), daemon=True, name="ai-gate").start()


_PL = threading.Lock()


def _pending_add(pair, text):
    """an alert waiting for the AI is kept in kv 'pump_pending' (only pair + text, gone as soon as it is sent) so a server restart can never swallow it"""
    pid = "%d-%s" % (int(time.time() * 1000), pair)
    try:
        import store
        with _PL:
            q = store.kv_get("pump_pending", []) or []
            q.append({"id": pid, "pair": pair, "text": text, "ts": time.time()})
            store.kv_set("pump_pending", q[-50:])
    except Exception as e:
        logging.warning("pending save failed: %s", e)
    return pid


def _pending_done(pid):
    try:
        import store
        with _PL:
            store.kv_set("pump_pending", [r for r in (store.kv_get("pump_pending", []) or []) if r.get("id") != pid])
    except Exception as e:
        logging.warning("pending clear failed: %s", e)


def pending_flush():
    """on startup: alerts that were still waiting for the AI when the server stopped are sent now, as plain text (the alert is never lost)"""
    try:
        import store
        with _PL:
            q = store.kv_get("pump_pending", []) or []
            store.kv_set("pump_pending", [])
        for r in q:
            _tg(r["text"] + "\n(server restarted, AI step skipped)")
        return len(q)
    except Exception as e:
        logging.warning("pending flush failed: %s", e)
        return 0


def _gated(pair, text, ctx, ref, pid=None):
    box = {}

    def work():
        try:
            import ai_gate
            box["r"] = ai_gate.analyze(pair, text, ctx)
        except Exception as e:
            box["err"] = f"{type(e).__name__}: {e}"[:160]
    w = threading.Thread(target=work, daemon=True, name="ai-gate-work")
    w.start()
    w.join(float(cfg.AIGATE["wait_sec"]))
    r = box.get("r")
    ST["ai_last"] = (f"{r['pct']}%" if r else (box.get("err") or ("no answer in %ss" % cfg.AIGATE["wait_sec"] if w.is_alive() else "no number in the answer")))
    _tg(text + (f"\n🤖 AI chance: {r['pct']}%" if r else ""))
    _pending_done(pid)  # send first, clear after: if the process dies in between, a duplicate is better than a lost alert
    if r:
        inbox_set_chance(ref.get("id"), r["pct"])


def explain(pair, text):
    """2nd message: AI looks for possible reasons. Runs in its own thread so the alert is never delayed."""
    try:
        import agents, llm
        e = agents.keys()
        if not e:
            return
        q = f"Why might the crypto coin {base(pair)} be pumping right now? Recent news, listings, partnerships, social buzz."
        web = llm.web_context(e, q)
        ans = llm.complete(e, "You are a crypto analyst. Reply in simple Hinglish (English coin/finance words, short Hindi). Max 4 bullet lines, each under 12 words, each starting with '• '. Only possible reasons this coin is rising now. If unsure, one short line saying so. No intro, no closing.",
                           f"Alert:\n{text}\n\nWeb notes:\n{web or 'none'}\n\n{q}", timeout=60)
        _tg(f"🔎 {base(pair)}USDT: possible reasons\n{ans}"[:3900])
    except Exception as ex:
        logging.warning("pump explain failed: %s", ex)


def fast_alerts(rows):
    """FAST LANE: looks at the live board (includes the candle still forming, refreshed every ~75 s) instead of waiting for a closed 5m candle.
    A coin is flagged when it is moving NOW with real volume and is still near its 24h low. Returns list of dicts."""
    B, out, now = cfg.BIG, [], time.time()
    for r in rows:
        try:
            c5, c15, c60, vx, lo, q1, q24 = r.get("c5"), r.get("c15"), r.get("c60"), r.get("vx"), r.get("up_lo"), r.get("q1") or 0, r.get("q24") or 0
            if None in (c15, c60, lo) or vx is None or q24 < 100000:
                continue
            key = "B-" + r["sym"] + "_USDT"
            st = BIGST.get(key)
            if st and now - st["t"] < 86400:
                if st["n"] >= int(B["big_max_alerts"]) or r["px"] < st["px"] * (1 + B["big_repeat_pct"] / 100) or (c5 or 0) <= 0:
                    continue
                n = st["n"] + 1
            else:
                fire = (c15 >= B["fast_move_15m"] or (c5 or 0) >= B["fast_move_5m"]) and vx >= B["fast_vol_x"] and q1 >= B["fast_min_usd"] and lo <= B["big_max_up"] + B["fast_move_15m"]
                if not fire:
                    continue
                n = 1
            out.append({"pair": key, "sym": r["sym"], "px": r["px"], "c5": c5, "c15": c15, "c60": c60, "vx": vx, "up": lo, "q1": q1, "n": n})
        except Exception:
            continue
    return sorted(out, key=lambda x: -(x["c15"] or 0))


def fast_text(b):
    ln = [f"\U0001F525 FAST MOVE {b['sym']}USDT", f"Price: {b['px']:g}", f"Last 5m: {b['c5']:+.1f}% | 15m: {b['c15']:+.1f}% | 1h: {b['c60']:+.1f}%", f"Up from 24h low: {b['up']:+.0f}%", f"Hour volume: {b['vx']:.1f}x normal (${b['q1']:,.0f})"]
    ln.append("Alert #1: moving right now" if b["n"] == 1 else f"Alert #{b['n']}: still going, +{cfg.BIG['big_repeat_pct']:g}% or more since last")
    ln.append("(Candidate only. Check the chart yourself. Not advice)")
    return "\n".join(ln)


def fast_run():
    """background thread: every ~45 s while the scanner is ON"""
    import market_live as M
    seeded = False
    while True:
        time.sleep(45)
        try:
            if not (is_on() and cfg.BIG["big_on"] and cfg.BIG["fast_on"]):
                continue
            v = M.view()  # also keeps the live board refreshing
            if v["warming"] or M.ST["cycles"] < 1:
                continue
            if not seeded:  # first look after start: remember what is already moving, do not alert on old moves
                seeded = True
                for b in fast_alerts(v["rows"]):
                    BIGST[b["pair"]] = {"n": 1, "px": b["px"], "t": time.time()}
                continue
            for b in fast_alerts(v["rows"]):
                BIGST[b["pair"]] = {"n": b["n"], "px": b["px"], "t": time.time()}
                ref = {}
                send_alert(b["pair"], fast_text(b), {"trig": "F", "n": b["n"], "px": b["px"], "vx": b["vx"], "m1": b["c60"], "up": b["up"], "sensors": ["fast_move"]}, ref)
                ST["recent"].insert(0, {"ts": int(time.time() * 1000), "sym": b["sym"], "score": 0, "price": b["px"], "reasons": {"fast_move": f"#{b['n']} 15m {b['c15']:+.0f}%, vol {b['vx']:.1f}x"}})
                ST["big_n"] = ST.get("big_n", 0) + 1
                ref["id"] = inbox_add(b["pair"], b["px"], "F", b["vx"], b["c60"], b["up"], (["continuation"] if b["n"] > 1 else []) + ["fast_move"], b["n"])
        except Exception as e:
            ST["last_error"] = f"fast lane: {type(e).__name__}: {e}"[:160]


def cycle():
    """one pass over the whole universe. -> number of alerts"""
    t0 = time.time()
    cfg.load_saved()
    refresh_universe()
    n, errors, stage2, bigs = int(cfg.LIVE["klines"]), [0], [], []
    main_set = set(U["pairs"])

    def stage1(pair):
        try:
            c = dcx_candles(pair, n)
            if len(c) < 50:
                return None
            try:
                b = big_check(pair, c)
                if b:
                    bigs.append(b)
            except Exception:
                pass  # thin/new coin without history: skip it for the watch only
            if pair not in main_set:
                return None
            res = S.run_all(c, only=("volume_spike", "price_momentum"))
            hit = [k for k, (b, _) in res.items() if b]
            mine = {k: nt for k, (b, nt) in S.run_custom(c).items() if b}
            return (pair, c, hit, mine) if hit or mine else None
        except Exception:
            errors[0] += 1
            return None

    with ThreadPoolExecutor(max_workers=int(cfg.LIVE["workers"])) as ex:
        for r in ex.map(stage1, U["all"] or U["pairs"]):
            if r:
                stage2.append(r)
    ST["last_error"] = f"CoinDCX candles failed for {errors[0]}/{len(U['pairs'])} coins" if U["pairs"] and errors[0] > len(U["pairs"]) / 2 else ""
    now = time.time()
    for pair, _, hit, _ in stage2:  # AI-free watch list: coins that show a sensor now stay listed for WATCH_MIN minutes
        w = ST["watch"].setdefault(pair, {"since": now, "seen": now, "sensors": [], "alerted": False})
        w["seen"], w["sensors"] = now, hit
    for p in [p for p, w in ST["watch"].items() if now - w["seen"] > WATCH_MIN * 60]:
        del ST["watch"][p]
    sent = 0
    for b in sorted(bigs, key=lambda x: -x["vx"]):  # big-move watch: own feed, no daily cap, no 1-coin selection
        BIGST[b["pair"]] = {"n": b["n"], "px": b["px"], "t": time.time()}
        sens = (["continuation"] if b["n"] > 1 else []) + (["big_vol_1h", "move_1h"] if b["why"] == "B" else ["big_vol_5m", "move_1h"])
        ref = {}
        send_alert(b["pair"], big_text(b), {"trig": b["why"], "n": b["n"], "px": b["px"], "vx": b["vx"], "m1": b["m1"], "up": b["up"], "sensors": sens}, ref)
        ST["recent"].insert(0, {"ts": int(time.time() * 1000), "sym": base(b["pair"]), "score": 0, "price": b["px"], "reasons": {"big_move_watch": f"#{b['n']} vol {b['vx']:.0f}x, 1h {b['m1']:+.0f}%"}})
        ST["big_n"] = ST.get("big_n", 0) + 1
        ref["id"] = inbox_add(b["pair"], b["px"], b["why"], b["vx"], b["m1"], b["up"], sens, b["n"], b["t"] + STEP)
        sent += 1
    fund, byb = {}, {}
    if any(hit for _, _, hit, _ in stage2):
        try:
            fund = {r["symbol"]: float(r["lastFundingRate"]) for r in D.HTTP(D.BASE + "/fapi/v1/premiumIndex")}
        except Exception:
            pass
        byb = bybit_funding()
    cands = []  # coins whose sensors + garbage filters agree right now
    for pair, c, hit, mine in stage2:
        for name, note in mine.items():  # your own setups (pump_custom.py): alert on their own
            key = (pair, name)
            if time.time() - ST["last_alert"].get(key, 0) >= cfg.LIVE["cooldown_min"] * 60:
                ST["last_alert"][key] = time.time()
                _tg(f"🎯 MY SETUP {name}: {base(pair)} (CoinDCX)\nprice {c[-1]['c']:g}\n{note}")
                ST["recent"].insert(0, {"ts": int(time.time() * 1000), "sym": base(pair), "score": 0, "price": c[-1]["c"], "reasons": {"my_" + name: note}})
                sent += 1
        if not hit:
            continue
        extras(c, pair, fund, byb)
        views, res, why = S.decide(c)  # same decision code as the backtest (sensors + garbage filters + confirmation)
        if "combined" not in views:
            continue
        if time.time() - ST["last_alert"].get(pair, 0) < cfg.LIVE["cooldown_min"] * 60:
            continue
        cands.append((pair, S.strength(c), c, res))
    # cross-coin selection (same code as the backtest): best of the coins firing together, daily cap, pause, market-wide filter
    best, others, why = ST["selector"].step(int(time.time() * 1000), [(x[0], x[1]) for x in cands])
    if cands and not best and cfg.SELECT["enabled"]:
        ST["skipped"].insert(0, {"ts": int(time.time() * 1000), "coins": [base(x[0]) for x in cands][:8], "why": why})
        del ST["skipped"][20:]
    for pair, strength, c, res in cands:
        if cfg.SELECT["enabled"] and (not best or pair != best[0]):
            continue
        linked = [base(o[0]) for o in others] if cfg.SELECT["enabled"] else []
        ST["last_alert"][pair] = time.time()
        ST["watch"].setdefault(pair, {"since": now, "seen": now, "sensors": [], "alerted": True})["alerted"] = True
        imb = book_imbalance(pair)
        text = alert_text(pair, c, res, imb)
        if linked:
            text += "\nजुड़े coins (साथ में फायर हुए, ये नहीं चुने): " + ", ".join(linked)
        text += f"\nताकत: {strength}"
        ref = {}
        send_alert(pair, text, {"trig": "S", "n": 1, "px": c[-1]["c"], "vx": None, "m1": (c[-1]["c"] / c[-13]["c"] - 1) * 100 if len(c) > 13 else None, "up": None,
                                "sensors": [k for k, (b, _) in res.items() if b]}, ref)
        reasons = {k: n_ for k, (b, n_) in res.items() if b}
        ST["recent"].insert(0, {"ts": int(time.time() * 1000), "sym": base(pair), "score": round(100 * len(reasons) / max(1, len(res))), "price": c[-1]["c"], "reasons": reasons})
        low = min(x["l"] for x in c[-int(cfg.FILTER["run_candles"]):])
        _jload()
        JOURNAL.insert(0, {"ts": int(c[-1]["t"] + STEP), "pair": pair, "sym": base(pair), "price": c[-1]["c"], "reasons": reasons,
                           "feat": {"imb": imb, "run": round((c[-1]["c"] / low - 1) * 100, 1), "fr": c[-1].get("fr"), "strength": strength, "linked": linked}})
        del JOURNAL[100:]
        _jsave()
        try:
            h = HR.get(pair)  # volume multiple / distance from 24h low only if the hourly cache already has this coin
            lo = min(h[2], min(x["l"] for x in c)) if h else None
            ref["id"] = inbox_add(pair, c[-1]["c"], "S", (c[-1]["q"] / h[1]) if h and h[1] > 0 else None, (c[-1]["c"] / c[-13]["c"] - 1) * 100 if len(c) > 13 else None,
                      (c[-1]["c"] / lo - 1) * 100 if lo else None, list(reasons), 1, c[-1]["t"] + STEP)
        except Exception as e:
            logging.warning("inbox (sensor alert) failed: %s", e)
        ST["caught"] += 1
        sent += 1
        threading.Thread(target=explain, args=(pair, text), daemon=True).start()
    del ST["recent"][30:]
    try:
        follow_up()
    except Exception as e:
        logging.warning("journal follow-up failed: %s", e)
    try:
        inbox_follow()
    except Exception as e:
        logging.warning("inbox follow-up failed: %s", e)
    ST["cycles"] += 1
    ST["coins"] = len(U["pairs"])
    ST["last_cycle_s"] = round(time.time() - t0, 1)
    return sent


async def loop():
    """runs 24x7 with the server; scans only while ON"""
    cfg.load_saved()
    pending_flush()
    threading.Thread(target=fast_run, daemon=True, name="fast-lane").start()
    while True:
        now = time.time()
        nxt = (int(now // 300) + 1) * 300 + float(cfg.LIVE["delay_s"])
        await asyncio.sleep(max(1.0, nxt - now))
        if not is_on():
            continue
        try:
            await asyncio.get_running_loop().run_in_executor(None, cycle)
        except Exception as e:
            ST["last_error"] = f"{type(e).__name__}: {e}"[:160]
            logging.exception("pump live cycle failed")
