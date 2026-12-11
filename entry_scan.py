"""ENTRY scanner (Telegram only): 2-3 day swing entries on CoinDCX futures coins, min 12% target. Owner's rules (11 Dec 2026):
  - only coins that exist on CoinDCX futures (market_live board), only liquid ones
  - direction by the 4h EMA200: price above -> LONG only, below -> SHORT only
  - RSI(14) must agree on 1h, 4h and 1d (1w shown if there are enough candles)
  - entry trigger = Renko pullback / reversal on 1h bricks (brick = ATR14), bricks from CLOSED candles only
  - SL below (above for short) the last opposite brick; SL must be <= MAX_SL_PCT and reward:risk >= MIN_RR
  - target: at least 12% (weak coin); 20% when the coin is 'strong' (relative strength vs BTC, volume, hot narrative)
Every failure is caught: this module can never crash the app. Alerts are signals only, never trades."""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
import store, notify_tg
import renko_alerts as R

LOOP_S, MAX_COINS, MIN_Q24 = 300, 150, 1_000_000
EMA_N, RSI_N = 200, 14
MIN_RUN, MAX_PULL = 3, 3            # run of >= 3 bricks with the trend, then a pullback of 1..3 bricks, then a brick with the trend again
MIN_TARGET, STRONG_TARGET = 12.0, 20.0
MAX_SL_PCT, MIN_RR = 8.0, 1.5       # 5x: SL 8% = 40% of margin; liquidation sits near 18%
LEV = 5
MAX_AGE_S = 2 * 3600                # only a brick of the last 2 hours is fresh
ST = {"on": False}
SKIP = R.SKIP


# ---------- indicators ----------
def ema(vals, n):
    if len(vals) < n:
        return None
    k, e = 2.0 / (n + 1), sum(vals[:n]) / n
    for v in vals[n:]:
        e = v * k + e * (1 - k)
    return e


def rsi(closes, n=RSI_N):
    if len(closes) < n + 2:
        return None
    g = l = 0.0
    for a, b in zip(closes[:n], closes[1:n + 1]):
        d = b - a
        g, l = g + max(d, 0), l + max(-d, 0)
    g, l = g / n, l / n
    for a, b in zip(closes[n:], closes[n + 1:]):
        d = b - a
        g, l = (g * (n - 1) + max(d, 0)) / n, (l * (n - 1) + max(-d, 0)) / n
    return 100.0 if l == 0 else 100 - 100 / (1 + g / l)


def closes(rows):
    return [r[4] for r in rows]


# ---------- renko entry ----------
def entry_signal(br):
    """br = renko bricks (oldest first). Pullback entry: a run of >= MIN_RUN bricks one way (d), then 1..MAX_PULL bricks against it,
    then the newest brick goes with d again. -> dict(d, i, run, pull, sl_cell) or None.  sl_cell = brick cell of the last opposite brick's far end."""
    if len(br) < MIN_RUN + 2:
        return None
    i, d = len(br) - 1, br[-1]["d"]
    j = i - 1
    pull = 0
    while j >= 0 and br[j]["d"] == -d and pull <= MAX_PULL:
        pull, j = pull + 1, j - 1
    if not 1 <= pull <= MAX_PULL or j < 0:
        return None
    run = 0
    while j - run >= 0 and br[j - run]["d"] == d:
        run += 1
    if run < MIN_RUN:
        return None
    opp = br[i - pull: i]                       # the pullback bricks
    lo, hi = min(b["c"] for b in opp), max(b["c"] for b in opp)
    return {"d": d, "i": i, "run": run, "pull": pull, "lo_c": lo, "hi_c": hi, "t": br[i]["t"]}


def levels(sig, size, px):
    """price levels from brick cells: long SL = bottom of the pullback, short SL = top of it."""
    if sig["d"] == 1:
        sl = sig["lo_c"] * size
    else:
        sl = (sig["hi_c"] + 1) * size
    risk = abs(px / sl - 1) * 100 if sl else 99
    return sl, risk


# ---------- strength ----------
def strength(pair, sym, d, c4, btc4):
    """-> (points 0..3, reasons).  1) 7-day move vs BTC with the trade side  2) volume of the last 1h vs avg  3) coin was in a hot narrative lately"""
    pts, why = 0, []
    try:
        if len(c4) > 43 and len(btc4) > 43:
            rel = (c4[-1][4] / c4[-43][4] - btc4[-1][4] / btc4[-43][4]) * 100
            if d * rel >= 5:
                pts += 1
                why.append("7d BTC se %+.0f%% %s" % (rel, "mazboot" if d > 0 else "kamzor"))
    except Exception:
        pass
    try:
        h1 = R.candles(pair, 60, 20, 600)
        if len(h1) > 25:
            avg = sum(r[5] for r in h1[-25:-1]) / 24
            vx = h1[-1][5] / avg if avg > 0 else 0
            if vx >= 1.5:
                pts += 1
                why.append("volume %.1fx" % vx)
    except Exception:
        pass
    try:
        import narr_track
        if d > 0 and narr_track.coin_days(sym, 3):
            pts += 1
            why.append("hot narrative me aaya (3 din)")
    except Exception:
        pass
    return pts, why


# ---------- one coin ----------
def evaluate(c, btc4):
    """-> alert dict or None. Never raises (caller wraps it)."""
    pair, sym = c["pair"], c["sym"]
    c4 = R.candles(pair, 240, 60, 1200)
    if len(c4) < EMA_N + 2:
        return None
    e200 = ema(closes(c4), EMA_N)
    px = c4[-1][4]
    d = 1 if px > e200 else -1                                  # 200 EMA decides the side: above = LONG only, below = SHORT only
    h1 = R.candles(pair, 60, 20, 600)
    if len(h1) < 60:
        return None
    sz = R.brick_size(pair, "1h", h1)
    br = R.bricks(h1, sz, 3600)
    sig = entry_signal(br)
    if not sig or sig["d"] != d or time.time() - sig["t"] > MAX_AGE_S:
        return None
    r1, r4 = rsi(closes(h1)), rsi(closes(c4))
    d1 = R.candles(pair, 1440, 60, 3600)
    r1d = rsi(closes(d1))
    if None in (r1, r4, r1d):
        return None
    if d > 0 and not (50 < r4 < 78 and 45 < r1d < 80 and 40 <= r1 <= 70):     # with the trend, not already overheated on 1h
        return None
    if d < 0 and not (22 < r4 < 50 and 20 < r1d < 55 and 30 <= r1 <= 60):
        return None
    last = h1[-1][4]
    sl, risk = levels(sig, sz, last)
    if risk > MAX_SL_PCT or risk < 0.5:
        return None
    pts, why = strength(pair, sym, d, c4, btc4)
    tgt = STRONG_TARGET if pts >= 2 else MIN_TARGET
    if tgt / risk < MIN_RR:
        return None
    t_px = last * (1 + d * tgt / 100)
    return {"sym": sym, "pair": pair, "d": d, "px": last, "sl": sl, "risk": risk, "tgt": tgt, "tp": t_px, "rr": tgt / risk, "pts": pts, "why": why,
            "e200": e200, "rsi": (r1, r4, r1d), "run": sig["run"], "pull": sig["pull"], "t": sig["t"]}


def fmt(x):
    return ("%.4f" % x) if x < 100 else ("%.2f" % x)


def text(a):
    side = "LONG" if a["d"] > 0 else "SHORT"
    lm = a["risk"] * LEV
    return ("%s %s %s | ENTRY (1h Renko pullback)\nEntry ~%s | SL %s (%.1f%%, %dx par -%d%% margin)\nTarget %s (+%d%%) | RR %.1f\n"
            "RSI 1h %.0f | 4h %.0f | 1d %.0f | 4h EMA200 %s\nTaakat: %d/3 %s\nBrick: %d ka run, %d pullback\n%s"
            % ("🟢" if a["d"] > 0 else "🔴", a["sym"], side, fmt(a["px"]), fmt(a["sl"]), a["risk"], LEV, round(lm), fmt(a["tp"]), a["tgt"], a["rr"],
               a["rsi"][0], a["rsi"][1], a["rsi"][2], "upar" if a["d"] > 0 else "neeche", a["pts"], ", ".join(a["why"]) or "koi extra taakat nahi (chhota target)",
               a["run"], a["pull"], notify_tg.when(a["t"])))


# ---------- scan ----------
def _safe(f, default=None):
    try:
        return f()
    except Exception:
        return default


def _seen():
    d = store.kv_get("entry_seen", {}) or {}
    cut = time.time() - 2 * 86400
    return {k: v for k, v in d.items() if v > cut}


def coins():
    out = []
    for c in R._candidates():
        base = c["sym"][:-4] if c["sym"].endswith("USDT") else c["sym"]
        if base in SKIP or c["q24"] < MIN_Q24:
            continue
        out.append(c)
    return out[:MAX_COINS]


def scan_once(cs=None, btc4=None):
    cs = cs if cs is not None else coins()
    btc4 = btc4 if btc4 is not None else (_safe(lambda: R.candles("B-BTC_USDT", 240, 60, 1200), []) or [])
    seen, sent, found = _seen(), 0, []
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda c: _safe(lambda: evaluate(c, btc4)), cs))
    for a in res:
        if not a:
            continue
        key = "%s|%d|%d" % (a["pair"], a["d"], a["t"])
        if key in seen:
            continue
        seen[key] = time.time()
        found.append(a)
        if notify_tg.send("entry", text(a)):
            sent += 1
    store.kv_set("entry_seen", seen)
    return sent, len(cs), found


def loop():
    while True:
        try:
            if notify_tg.prefs().get("entry"):          # switch OFF: nothing is even scanned
                n, k, found = scan_once()
                today = (json.loads(store.kv_get("notify_cnt_entry", "{}") or "{}")).get("n", 0)
                store.kv_set("entry_status", {"coins": k, "last_scan": int(time.time()), "today": today, "err": ""})
        except Exception as e:
            store.kv_set("entry_status", dict(store.kv_get("entry_status", {}) or {}, err=("%s: %s" % (type(e).__name__, e))[:150]))
        time.sleep(LOOP_S)


def start():
    if ST["on"]:
        return
    ST["on"] = True
    threading.Thread(target=loop, daemon=True, name="entry_scan").start()
