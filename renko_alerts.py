"""Renko PATTERN alerts (Telegram only). Spec: HANDOFF.md ("Renko alerts" section).
5m + 15m, brick = ATR14 of that timeframe, 100 coins picked daily, bricks from CLOSED candles only.
Pattern: after a run of bricks one way, a reversal brick R forms and the old trend goes on (next brick N).
Later price comes back and we alert on: L1 = new brick exactly at R's level, L2 = new brick at N's level,
BRK = new brick that reaches and breaks R. (Short = mirror.) One alert per level, max 100 alerts a day.
Every failure is caught: this module can never crash the app."""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
import store, notify_tg

TFS = {"5m": 5, "15m": 15}
CODES = {5: "5", 15: "15", 60: "60", 240: "240", 1440: "1D"}
MAX_COINS, MIN_Q24, MIN_RUN, MIN_AWAY, LOOP_S = 100, 1_000_000, 3, 2, 90
EMA_N, MAX_PULL = 6, 3                 # fast EMA on Renko brick closes (owner: 6 EMA); pullback of 1..3 bricks
LATE_KINDS_ON = False                  # 11 Dec: L1/L2/BRK come AFTER the move (price must go 2 bricks away and come back) = too late: off
TTL = {5: 55, 15: 170}                 # candle cache seconds (was 270 / 870 = alerts up to ~10 min late)
SKIP = ("BTC", "ETH", "XAU", "XAG", "PAXG", "XAUT", "GOLD", "SILVER")
KIND_TXT = {"PB": "Pullback khatam + 6 EMA tooti, trend ke saath entry (abhi)", "REV": "Lambi run ke baad PEHLI reversal brick (top/bottom se, abhi)",
            "L1": "Level: price wapas reversal brick ke level par", "L2": "After-brick level: price reversal ke baad wali brick ke level par",
            "BRK": "Break: price reversal brick ko tod kar nikla"}
ST = {"on": False}
_L = threading.Lock()
_FRAMES = {}   # (pair, minutes) -> (fetched_at, rows)
_SIZE = {}     # (pair, tf) -> brick size (kept while ATR changes < 25%)


# ---------- candles ----------
def _get(url):
    import candle_scan
    return candle_scan.GET(url)


def candles(pair, m, days, ttl):
    """CLOSED candles only: [t, o, h, l, c, quote_vol]; cached for ttl seconds"""
    key = (pair, m)
    with _L:
        hit = _FRAMES.get(key)
        if hit and time.time() - hit[0] < ttl:
            return hit[1]
    import candle_scan
    step, t1, out = m * 60, int(time.time()), {}
    a = t1 - days * 86400
    while a < t1:
        b = min(t1, a + 800 * step)
        d = _get("%s/market_data/candlesticks?pair=%s&from=%d&to=%d&resolution=%s&pcode=f" % (candle_scan.PUB, pair, a, b, CODES[m]))
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"]); t = t // 1000 if t > 1e11 else t
            c = float(k["close"]); out[t] = [t, float(k["open"]), float(k["high"]), float(k["low"]), c, float(k["volume"]) * c]
        a = b
    now = time.time()
    rows = [out[t] for t in sorted(out) if t + step <= now]
    with _L:
        _FRAMES[key] = (time.time(), rows)
        if len(_FRAMES) > 3000:
            for k in sorted(_FRAMES, key=lambda k: _FRAMES[k][0])[:800]:
                _FRAMES.pop(k, None)
    return rows


# ---------- renko ----------
def atr14(rows):
    if len(rows) < 16:
        return 0.0
    tr = [max(r[2] - r[3], abs(r[2] - p[4]), abs(r[3] - p[4])) for p, r in zip(rows, rows[1:])]
    a = sum(tr[:14]) / 14
    for x in tr[14:]:
        a = (a * 13 + x) / 14
    return a


def brick_size(pair, tf, rows):
    a = atr14(rows)
    old = _SIZE.get((pair, tf))
    if old and a > 0 and abs(a / old - 1) < 0.25:
        return old
    if a > 0:
        _SIZE[(pair, tf)] = a
    return a


def bricks(rows, size, step_s):
    """classic Renko on closes, integer cells. up brick in cell k spans [k, k+1) bricks.
    -> [{d:+1/-1, c:cell, t:close time of the candle that made it}]"""
    out = []
    if size <= 0 or not rows:
        return out
    import math
    base = None
    for r in rows:
        u, t = r[4] / size, r[0] + step_s
        if base is None:
            base = math.floor(u)
            continue
        while True:
            if not out:
                if u >= base + 1:
                    out.append({"d": 1, "c": base, "t": t})
                elif u <= base - 1:
                    out.append({"d": -1, "c": base - 1, "t": t})
                else:
                    break
                continue
            b = out[-1]; k = b["c"]
            if b["d"] == 1:
                if u >= k + 2:
                    out.append({"d": 1, "c": k + 1, "t": t})
                elif u <= k - 1:
                    out.append({"d": -1, "c": k - 1, "t": t})
                else:
                    break
            else:
                if u <= k - 1:
                    out.append({"d": -1, "c": k - 1, "t": t})
                elif u >= k + 2:
                    out.append({"d": 1, "c": k + 1, "t": t})
                else:
                    break
    return out


def find_alerts(br):
    """walk the bricks once; -> [(brick index, kind, rec)] for every pattern hit.  rec = {r, n, cr, cn, dR}"""
    hits, last_at, recs = [], {}, []
    for i, b in enumerate(br):
        c, d = b["c"], b["d"]
        for rec in recs:
            if rec["n"] is None or i - rec["r"] > 300:
                continue
            away = max(rec["away"], -rec["dR"] * (c - rec["cr"]))   # how many bricks away from R the price has been
            rec["away"] = away
            if i <= rec["n"] or away < MIN_AWAY or rec["done"] >= 3:
                continue
            la = last_at.get(c)
            if c == rec["cr"] and la == rec["r"] and "L1" not in rec["fired"]:
                kind = "L1"
            elif c == rec["cn"] and la == rec["n"] and "L2" not in rec["fired"]:
                kind = "L2"
            elif d == rec["dR"] and c == rec["cr"] + rec["dR"] and "BRK" not in rec["fired"]:
                kind = "BRK"
            else:
                continue
            rec["fired"].add(kind)
            hits.append((i, kind, rec))
        # a new reversal brick R (after a run of >= MIN_RUN bricks the other way)?
        if i >= MIN_RUN and all(br[i - 1 - j]["d"] == -d for j in range(MIN_RUN)):
            recs.append({"r": i, "n": None, "cr": c, "cn": None, "dR": d, "away": 0, "fired": set(), "done": 0})
        # the brick right after R, going on in the old direction = N
        if i >= 1:
            for rec in recs:
                if rec["n"] is None and rec["r"] == i - 1:
                    if d == -rec["dR"]:
                        rec["n"], rec["cn"] = i, c
                    else:
                        rec["n"] = -1       # R was a real turn, not a pullback: pattern void
        last_at[c] = i
        recs = [x for x in recs if x["n"] != -1 and i - x["r"] <= 300]
    return hits



# ---------- EARLY signals (alert on the brick that forms the entry, not later) ----------
def brick_closes(br, size):
    return [(b["c"] + 1) * size if b["d"] == 1 else b["c"] * size for b in br]


def ema_series(vals, n):
    if not vals:
        return []
    k, e, out = 2.0 / (n + 1), vals[0], []
    for v in vals:
        e = v * k + e * (1 - k)
        out.append(e)
    return out


def early_signals(br, size, ema_n=None):
    """newest brick only. -> list of dicts {kind:'PB'|'REV', d, sl}.
    PB  = run >= MIN_RUN bricks one way (d), pullback of 1..MAX_PULL bricks against it, newest brick goes with d again AND its close crosses
          back through the EMA (short: closes below it after the pullback was at/above it; long: mirror). SL beyond the pullback bricks.
    REV = newest brick is the FIRST brick against a run of >= MIN_RUN bricks (turn at the top/bottom). SL = far end of the last opposite brick."""
    n = ema_n or EMA_N
    out = []
    if size <= 0 or len(br) < MIN_RUN + 2:
        return out
    i, d = len(br) - 1, br[-1]["d"]
    bc = brick_closes(br, size)
    em = ema_series(bc, n)
    # REV
    if all(br[i - 1 - j]["d"] == -d for j in range(MIN_RUN)):
        sl = br[i - 1]["c"] * size if d == 1 else (br[i - 1]["c"] + 1) * size      # far end of the LAST opposite brick (low for long, top for short)
        out.append({"kind": "REV", "d": d, "sl": sl})
    # PB
    j, pull = i - 1, 0
    while j >= 0 and br[j]["d"] == -d and pull <= MAX_PULL:
        pull, j = pull + 1, j - 1
    if 1 <= pull <= MAX_PULL and j >= 0:
        run = 0
        while j - run >= 0 and br[j - run]["d"] == d:
            run += 1
        if run >= MIN_RUN:
            pb = range(i - pull, i)
            crossed = (bc[i] < em[i] and any(bc[k] >= em[k] for k in pb)) if d == -1 else (bc[i] > em[i] and any(bc[k] <= em[k] for k in pb))
            if crossed:
                lo, hi = min(br[k]["c"] for k in pb), max(br[k]["c"] for k in pb)
                out.append({"kind": "PB", "d": d, "sl": lo * size if d == 1 else (hi + 1) * size})
    return out

# ---------- trend ----------
def _sma_dir(rows, n=20):
    if len(rows) < n:
        return 0
    m = sum(r[4] for r in rows[-n:]) / n
    return 1 if rows[-1][4] > m else -1


def _brick_dir(rows, m, pair, tf):
    sz = atr14(rows)
    b = bricks(rows, sz, m * 60)
    return b[-1]["d"] if b else 0


def trend(pair):
    """1D candles only; 4h candle AND renko; 1h renko. No 1m. -> dict of +1/-1/0"""
    d1 = candles(pair, 1440, 60, 3600)
    h4 = candles(pair, 240, 60, 1200)
    h1 = candles(pair, 60, 20, 600)
    return {"1D": _sma_dir(d1), "4h": _sma_dir(h4), "4hR": _brick_dir(h4, 240, pair, "4h"), "1hR": _brick_dir(h1, 60, pair, "1h")}


def allowed(d, tr):
    """5m/15m pattern with the 1D trend -> ok. Against 1D -> needs 4h (candle or renko) or 1h renko with it."""
    if tr["1D"] == d:
        return True
    return d in (tr["4h"], tr["4hR"], tr["1hR"])


_NM = {1: "UP", -1: "DOWN", 0: "?"}


def trend_txt(tr):
    return "1D %s | 4h candle %s | 4h renko %s | 1h renko %s" % (_NM[tr["1D"]], _NM[tr["4h"]], _NM[tr["4hR"]], _NM[tr["1hR"]])


# ---------- coin list ----------
def pick_coins(cands, get_daily):
    """cands: [{'pair','sym','q24'}]; get_daily(pair)->daily candles. -> 100 best coin dicts.
    Out: BTC/ETH/gold/silver; coins that pumped/dumped recently (last 3 days a daily move > 18% or range > 30%, or 7-day move > 40%).
    Rank: average of volume rank and movement rank (low volume + good movement is fine)."""
    pool = []
    for c in cands:
        s = str(c["sym"]).upper()
        base = s[:-4] if s.endswith("USDT") else s
        if base in SKIP or (c.get("q24") or 0) < MIN_Q24:
            continue
        try:
            d = get_daily(c["pair"])
        except Exception:
            continue
        if len(d) < 10:
            continue
        last3, bad = d[-3:], False
        for r in last3:
            if abs(r[4] / r[1] - 1) > 0.18 or (r[2] / max(r[3], 1e-12) - 1) > 0.30:
                bad = True
        if abs(d[-1][4] / d[-8][4] - 1) > 0.40:
            bad = True
        if bad:
            continue
        mv = sum(r[2] / max(r[3], 1e-12) - 1 for r in d[-7:]) / 7     # average daily range = "movement"
        pool.append(dict(c, mv=mv))
    for key, rk in (("q24", "rv"), ("mv", "rm")):
        for i, c in enumerate(sorted(pool, key=lambda x: -(x.get(key) or 0))):
            c[rk] = i
    pool.sort(key=lambda x: x["rv"] + x["rm"])
    return pool[:MAX_COINS]


def _candidates():
    import market_live, candle_scan
    out = []
    for r in market_live.view()["rows"]:
        if (r.get("q24") or 0) >= MIN_Q24:
            out.append({"sym": str(r["sym"]) + "USDT", "pair": "B-%s_USDT" % r["sym"], "q24": r["q24"]})
    out.sort(key=lambda x: -x["q24"])
    return out[:260]


def coin_list(force=False):
    day = time.strftime("%Y%m%d", time.gmtime(time.time() + 19800))
    cur = store.kv_get("renko_coins", {}) or {}
    if not force and cur.get("day") == day and cur.get("coins"):
        return cur["coins"]
    cands = _candidates()
    if not cands:
        return cur.get("coins", [])
    with ThreadPoolExecutor(8) as ex:
        daily = dict(zip([c["pair"] for c in cands], ex.map(lambda c: _safe(lambda: candles(c["pair"], 1440, 12, 3600)), cands)))
    coins = pick_coins(cands, lambda p: daily.get(p) or [])
    if coins:
        store.kv_set("renko_coins", {"day": day, "coins": [{"sym": c["sym"], "pair": c["pair"]} for c in coins]})
    return [{"sym": c["sym"], "pair": c["pair"]} for c in coins]


def _safe(f):
    try:
        return f()
    except Exception:
        return []


# ---------- scan ----------
def _seen():
    d = store.kv_get("renko_seen", {}) or {}
    cut = time.time() - 3 * 86400
    return {k: v for k, v in d.items() if v > cut}


def scan_coin(c, seen):
    """-> list of alert dicts for one coin (both timeframes). seen is updated in place."""
    out, tr = [], None
    for tf, m in TFS.items():
        rows = candles(c["pair"], m, 2 if m == 5 else 6, TTL[m])
        if len(rows) < 40:
            continue
        sz = brick_size(c["pair"], tf, rows)
        br = bricks(rows, sz, m * 60)
        if not br:
            continue
        found = []
        b = br[-1]
        if time.time() - b["t"] <= 3 * m * 60:                      # only a brick of the last 3 candles is news
            for e in early_signals(br, sz):
                found.append((e["kind"], b["d"], b["t"], e["sl"], b["c"], sz))
        if LATE_KINDS_ON:
            for i, kind, rec in find_alerts(br):
                bb = br[i]
                if time.time() - bb["t"] <= 3 * m * 60:
                    found.append((kind, bb["d"], bb["t"], None, bb["c"], sz))
        for kind, d, t, sl, cell, size in found:
            key = "%s|%s|%s|%d" % (c["pair"], tf, kind, t)
            if key in seen:
                continue
            if tr is None:
                tr = trend(c["pair"])
            seen[key] = time.time()    # judged once: not re-checked every scan
            if not allowed(d, tr):
                continue
            px = rows[-1][4]
            out.append({"sym": c["sym"], "tf": tf, "d": d, "kind": kind, "t": t, "tr": tr, "px": px, "sl": sl,
                        "risk": (abs(px / sl - 1) * 100 if sl else None)})
    return out


def _fmt(x):
    return ("%.4f" % x) if x < 100 else ("%.2f" % x)


def text(a):
    sl = ("\nAbhi ~%s | SL %s (%.1f%%)" % (_fmt(a["px"]), _fmt(a["sl"]), a["risk"])) if a.get("sl") else ""
    return "%s %s %s | RENKO %s\n%s%s\nTrend: %s\n%s" % ("🟢" if a["d"] > 0 else "🔴", a["sym"], "LONG" if a["d"] > 0 else "SHORT", a["tf"],
                                                      KIND_TXT[a["kind"]], sl, trend_txt(a["tr"]), notify_tg.when(a["t"]))


def scan_once(coins=None):
    seen = _seen()
    coins = coins if coins is not None else coin_list()
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda c: _safe_scan(c, seen), coins))
    sent = 0
    for lst in res:
        for a in lst:
            if notify_tg.send("renko", text(a)):
                sent += 1
    store.kv_set("renko_seen", seen)
    return sent, len(coins)


def _safe_scan(c, seen):
    try:
        return scan_coin(c, seen)
    except Exception:
        return []


def loop():
    while True:
        err = ""
        try:
            if notify_tg.prefs().get("renko"):          # switch OFF: nothing is even scanned
                n, k = scan_once()
                today = (json.loads(store.kv_get("notify_cnt_renko", "{}") or "{}")).get("n", 0)
                store.kv_set("renko_status", {"coins": k, "last_scan": int(time.time()), "today": today, "err": ""})
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, e)
            store.kv_set("renko_status", dict(store.kv_get("renko_status", {}) or {}, err=err[:150]))
        time.sleep(LOOP_S)


def start():
    if ST["on"]:
        return
    ST["on"] = True
    threading.Thread(target=loop, daemon=True, name="renko_alerts").start()
