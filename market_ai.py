"""RSI scanner for the AI chat and the Telegram bot.

Why it exists: "which coins are RSI overbought right now?" must NOT need an AI call. The server already has the data (CoinDCX futures
candles), RSI is plain arithmetic, so the answer comes from this code: instant, same answer every time, no AI tokens, no limit.
fast_answer(text) returns a ready text for such questions (or None -> the normal AI chat handles it).
The same function is also exposed to the AI as the tool rsi_scan (for harder questions that mix RSI with other data).
Candles are CLOSED candles only (the forming candle is dropped). Data: CoinDCX futures, same universe as the pump scanner.
"""
import re, time
from concurrent.futures import ThreadPoolExecutor
import pump_live as L

# memecoin list: EDIT HERE (base names, without 1000 / 1M prefixes). Coins that CoinDCX does not list are simply skipped.
MEMES = {"DOGE", "SHIB", "PEPE", "BONK", "WIF", "FLOKI", "MEME", "TURBO", "MEW", "POPCAT", "BRETT", "NEIRO", "PNUT", "GOAT", "ACT", "FARTCOIN",
         "MOODENG", "GIGA", "SPX", "MOG", "BOME", "DOGS", "HMSTR", "CATI", "TRUMP", "PENGU", "CHILLGUY", "BABYDOGE", "TOSHI", "MYRO", "PONKE", "DEGEN", "SATS", "WEN", "SLERF"}
MAJOR_PAIRS = ["B-BTC_USDT", "B-ETH_USDT", "B-SOL_USDT", "B-XRP_USDT", "B-BNB_USDT"]
RES = {"5m": ("5", 300), "15m": ("15", 900), "30m": ("30", 1800), "1h": ("60", 3600), "4h": ("240", 14400), "1d": ("1D", 86400)}
CAP_ALL = 250      # "all coins" = the 250 most liquid pairs (keeps one scan to about a minute)
WORKERS = 8
_CACHE = {}        # (tf, pair) -> (time, rsi, price, prev rsi)


def rsi(closes, n=14):
    """Wilder RSI of the last close; None if there are not enough candles"""
    if len(closes) < n + 2:
        return None
    d = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    ag = sum(max(x, 0) for x in d[:n]) / n
    al = sum(max(-x, 0) for x in d[:n]) / n
    out = []
    for x in d[n:]:
        ag = (ag * (n - 1) + max(x, 0)) / n
        al = (al * (n - 1) + max(-x, 0)) / n
        out.append(100.0 if al == 0 else 100 - 100 / (1 + ag / al))
    return out[-1], (out[-2] if len(out) > 1 else None)


def _candles(pair, tf, n=70):
    res, step = RES[tf]
    t1 = int(time.time())
    d = L.GET(f"{L.DCX_PUB}/market_data/candlesticks?pair={pair}&from={t1 - (n + 3) * step}&to={t1}&resolution={res}&pcode=f")
    now, rows = time.time() * 1000, []
    for k in d["data"] if isinstance(d, dict) else d:
        t = int(k["time"])
        t = t * 1000 if t < 1e11 else t
        if t + step * 1000 > now:  # still forming
            continue
        rows.append((t, float(k["close"])))
    rows.sort()
    return [c for _, c in rows]


def _one(pair, tf):
    hit = _CACHE.get((tf, pair))
    if hit and time.time() - hit[0] < 120:
        return hit[1:]
    try:
        cl = _candles(pair, tf)
        r = rsi(cl)
        res = (round(r[0], 1), cl[-1], round(r[1], 1) if r[1] is not None else None) if r else None
    except Exception:
        res = None
    _CACHE[(tf, pair)] = (time.time(),) + (res or (None, None, None))
    return _CACHE[(tf, pair)][1:]


def _base(pair):
    b = L.base(pair)
    for p in ("1000000", "1000", "1M"):
        if b.startswith(p):
            return b[len(p):]
    return b


def _pairs(group):
    L.refresh_universe()
    pairs = list(L.U["pairs"])
    if isinstance(group, (list, tuple, set)):
        want = {str(x).upper().replace("USDT", "") for x in group}
        extra = [p for p in MAJOR_PAIRS if L.base(p) in want and p not in pairs]
        return [p for p in pairs + extra if _base(p) in want]
    if group == "meme":
        return [p for p in pairs if _base(p) in MEMES]
    vol = L.U.get("bn_vol", {})
    pairs.sort(key=lambda p: -(vol.get(L.bn_symbol(L.base(p)) or "", 0)))
    return (MAJOR_PAIRS + [p for p in pairs if p not in MAJOR_PAIRS])[:CAP_ALL]


def rsi_scan(tf="15m", group="all", min_rsi=None, max_rsi=None, limit=10):
    """RSI(14) of closed candles for many CoinDCX futures coins. group: 'all' (250 most liquid), 'meme', or a list of coins.
    min_rsi=70 -> overbought, max_rsi=30 -> oversold. Sorted: highest RSI first (or lowest first if only max_rsi)."""
    tf = tf if tf in RES else "15m"
    pairs = _pairs(group)
    with ThreadPoolExecutor(WORKERS) as ex:
        got = list(ex.map(lambda p: (p, _one(p, tf)), pairs))
    rows = [{"coin": _base(p), "rsi": r[0], "prev_rsi": r[2], "price": r[1]} for p, r in got if r and r[0] is not None]
    if min_rsi is not None:
        rows = [x for x in rows if x["rsi"] >= float(min_rsi)]
    if max_rsi is not None:
        rows = [x for x in rows if x["rsi"] <= float(max_rsi)]
    rows.sort(key=lambda x: x["rsi"], reverse=not (max_rsi is not None and min_rsi is None))
    return {"tf": tf, "group": group if isinstance(group, str) else "list", "checked": len(got), "with_data": len([1 for _, r in got if r and r[0] is not None]),
            "rsi_period": 14, "candles": "closed only", "source": "CoinDCX futures", "rows": rows[:int(limit)]}


# ---------- instant answers (no AI) ----------
def _tf(t):
    m = re.search(r"(\d+)\s*(m|min|minute|minutes|मिनट|h|hr|hrs|hour|hours|घंटा|घंटे|d|day|दिन)\b", t)
    if not m:
        return "15m"
    n, u = int(m.group(1)), m.group(2)
    u = "m" if u in ("m", "min", "minute", "minutes", "मिनट") else "h" if u in ("h", "hr", "hrs", "hour", "hours", "घंटा", "घंटे") else "d"
    tf = f"{n}{u}"
    return tf if tf in RES else "15m"


def fast_answer(text):
    """text of an RSI question -> answer text; anything else -> None (the AI handles it)"""
    t = str(text or "").lower()
    if "rsi" not in t and "आरएसआई" not in t:
        return None
    over = any(w in t for w in ("overbought", "over bought", "ओवरबॉट", "ओवर बॉट"))
    under = any(w in t for w in ("oversold", "over sold", "ओवरसोल्ड", "ओवर सोल्ड"))
    group = "meme" if ("meme" in t or "मीम" in t) else "all"
    tf = _tf(t)
    try:
        if over or not under:
            r = rsi_scan(tf, group, min_rsi=70 if over else None, limit=10)
        else:
            r = rsi_scan(tf, group, max_rsi=30, limit=10)
    except Exception as e:
        return f"RSI data abhi nahi mila ({type(e).__name__}). Thodi der baad try karo."
    name = "meme coins" if group == "meme" else "top 250 liquid coins"
    kind = "overbought (RSI >= 70)" if over else "oversold (RSI <= 30)" if under and not over else "highest RSI"
    if not r["rows"]:
        return f"{tf} RSI(14), {name}: abhi koi coin {kind} nahi hai. Checked {r['with_data']}/{r['checked']}."
    lines = [f"{tf} RSI(14) | {name} | {kind}", ""]
    for i, x in enumerate(r["rows"], 1):
        arrow = "" if x["prev_rsi"] is None or x["rsi"] == x["prev_rsi"] else (" ↑" if x["rsi"] > x["prev_rsi"] else " ↓")
        lines.append(f"{i}. {x['coin']}  RSI {x['rsi']}{arrow}  price {x['price']:g}")
    lines += ["", f"Data: CoinDCX futures, closed candles. Checked {r['with_data']}/{r['checked']} coins. Other timeframe: say e.g. '1h rsi overbought'. Not advice."]
    return "\n".join(lines)


TOOLS = {"rsi_scan": lambda g, **k: rsi_scan(str(k.get("tf", "15m")), k.get("group", "all"), k.get("min_rsi"), k.get("max_rsi"), int(k.get("limit", 10)))}
DOC = ("RSI tool: rsi_scan(tf, group, min_rsi, max_rsi, limit) = RSI(14) of closed candles on CoinDCX futures. tf 5m|15m|30m|1h|4h|1d; group 'all' (250 most liquid), 'meme' or a list of coins; "
       "min_rsi=70 gives overbought, max_rsi=30 oversold. Use it for any RSI question; never guess RSI values.")
