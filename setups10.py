"""Live scanner for the 10% target setups (LONG and SHORT) that lab30.py chose (lab_results/setups10.json). Runs on a timer set on the Lab results page.
Candles: CoinDCX 5m, last 14 days (4h setups need 60+ candles), never stored. Only coins with 24h volume >= $1M. Only the last result is kept (kv setups10_last). The app only signals, never trades."""
import json, os, threading, time
import store, signals10 as S

HERE = os.path.dirname(os.path.abspath(__file__))
N5 = 4000
EVERY = (0, 15, 30, 60)
FRESH = 45 * 60000      # a signal candle older than this is not shown
MAXMOVE = 0.01          # price already ran more than this past the entry -> not shown
_busy = threading.Lock()
ST = {"running": False, "done": 0, "total": 0}


def config():
    try:
        return json.load(open(os.path.join(HERE, "lab_results", "setups10.json"), encoding="utf-8"))
    except Exception:
        return None


def every():
    try:
        v = int(store.kv_get("setups10_every", 30))
    except Exception:
        v = 30
    return v if v in EVERY else 30


def set_every(v):
    v = int(v)
    if v not in EVERY:
        raise ValueError("bad timer")
    store.kv_set("setups10_every", v)


def candles(pair, now=None):
    import market_live as M
    end = int(now or time.time())
    a, out = end - N5 * 300, {}
    while a < end:
        b = min(end, a + 800 * 300)
        d = M.GET(f"{M.DCX_PUB}/market_data/candlesticks?pair={pair}&from={a}&to={b}&resolution=5&pcode=f")
        for k in (d["data"] if isinstance(d, dict) else d):
            t = int(k["time"])
            t = t if t > 1e11 else t * 1000
            o, h, l, c, v = (float(k[x]) for x in ("open", "high", "low", "close", "volume"))
            if min(o, h, l, c) > 0:
                out[t] = {"t": t, "o": o, "h": h, "l": l, "c": c, "v": v, "q": v * c}
        a = b
    return [out[t] for t in sorted(out)]


def check(sym, rows, setups, now_ms):
    """rows may end with the still-forming candle (used only as the current price)"""
    if len(rows) < 800:
        return []
    price = rows[-1]["c"]
    closed = [r for r in rows if r["t"] + S.STEP <= now_ms]
    out, got = [], set()
    for side in ("LONG", "SHORT"):
        mine = [s for s in setups if s["side"] == side]
        if not mine:
            continue
        sig = S.scan(S.plain(closed) if side == "LONG" else S.invert(closed), now_ms - FRESH)
        for j in sorted(sig, reverse=True):
            liq, rg = S.context(closed, j)
            for s in mine:
                vx = sig[j].get((s["tf"], s["trig"]))
                if side in got or vx is None or vx < s["vol"] or liq < s["liq"] or rg < s["rng"]:
                    continue
                px = closed[j]["c"]
                ran = (price / px - 1) * (1 if side == "LONG" else -1)
                sl, tp = S.levels(px, side, s["sl"])
                if abs(ran) > MAXMOVE:
                    continue
                got.add(side)
                out.append({"sym": sym, "side": side, "entry": px, "now": price, "sl": sl, "tp": tp, "sl_pct": round(s["sl"] * 100),
                            "ts": (closed[j]["t"] + S.STEP) // 1000, "setup": "%s %s" % (s["trig"], s["tf"]), "vx": round(vx, 1),
                            "liq": round(liq), "range": round(rg * 100, 1), "trail": s["trail"], "proven": bool(s.get("proven")),
                            "hist_tp": round(s["tp"]), "hist_n": s["n"], "hist_test": round(s["test"])})
    return out


def ai_note(found):
    try:
        import agents
        return agents.gemini(None, "You are a careful crypto futures analyst. Reply in short simple Hinglish. For each coin give one line: for or against the trade, using only the numbers given, "
                             "and name the biggest risk. 'proven': false means the setup FAILED on new data: say so. Never promise profit, never invent news or data.",
                             json.dumps(found[:8]), timeout=45)
    except Exception as e:
        return "AI analysis nahi hua: %s" % str(e)[:160]


def _announce(found):
    import notify_tg, unusual_log
    try:
        seen = json.loads(store.kv_get("setups10_seen", "{}") or "{}")
    except Exception:
        seen = {}
    now = int(time.time())
    seen = {k: v for k, v in seen.items() if now - v < 6 * 3600}
    for f in found:
        k = f["sym"] + f["side"]
        if k in seen:
            continue
        seen[k] = now
        unusual_log.signal("SETUP10", f["sym"], f["entry"], f["setup"], side=f["side"].lower())
        if f["proven"]:  # Telegram only for setups that also made money on new data
            notify_tg.send("setup10", "10%% SETUP %s %s\nEntry %.6g\nSL %.6g (%d%%)\nTarget %.6g (10%%)\nSetup: %s\nPurane test me target %d%% baar laga\nSignal: %s" % (
                f["side"], f["sym"], f["entry"], f["sl"], f["sl_pct"], f["tp"], f["setup"], f["hist_tp"], notify_tg.when(f["ts"])))
    store.kv_set("setups10_seen", json.dumps(seen))


def scan(pairs=None, now=None, pause=0.15):
    if not _busy.acquire(blocking=False):
        return None
    try:
        cfg = config()
        res = {"ts": int(time.time()), "found": [], "ai": "", "coins": 0, "failed": 0, "note": ""}
        if not cfg or not cfg.get("setups"):
            res["note"] = "Backtest ka result abhi nahi aaya (setups10.json)."
        else:
            if pairs is None:
                import market_live as M
                for _ in range(40):  # wait for the live board (it knows each coin's 24h volume)
                    v = M.view()
                    if not v["warming"] and v["filled"] >= 0.9 * (v["total"] or 1):
                        break
                    time.sleep(5)
                liquid = {r["sym"] for r in v["rows"] if r.get("q24", 0) >= 1e6}
                pairs = [p for p in M.pairs() if M.base(p) in liquid and M.base(p) not in ("BTC", "ETH")]
            ST.update(running=True, done=0, total=len(pairs))
            for p in pairs:
                try:
                    sym = p.split("-", 1)[1].rsplit("_", 1)[0]
                    res["found"] += check(sym, candles(p, now), cfg["setups"], int((now or time.time()) * 1000))
                    res["coins"] += 1
                except Exception as e:
                    res["failed"] += 1
                    res["note"] = "kuch coins fail: %s" % str(e)[:100]
                ST["done"] += 1
                time.sleep(pause)
            res["found"].sort(key=lambda f: (not f["proven"], -f["hist_test"], -f["vx"]))
            if res["found"]:
                res["ai"] = ai_note(res["found"])
                res["total"] = len(res["found"])
                res["found"] = res["found"][:15]
                _announce(res["found"][:5])  # never flood: best 5 only
        store.kv_set("setups10_last", json.dumps(res))
        return res
    finally:
        ST["running"] = False
        _busy.release()


def state():
    try:
        last = json.loads(store.kv_get("setups10_last", "null") or "null")
    except Exception:
        last = None
    cfg = config()
    return {"every": every(), "last": last, "run": dict(ST), "setups": len((cfg or {}).get("setups", [])), "made": (cfg or {}).get("made")}


def start_scan():
    threading.Thread(target=scan, daemon=True, name="setups10-now").start()


def _loop():
    time.sleep(120)
    while True:
        try:
            e = every()
            last = state()["last"]
            if e and config() and (not last or time.time() - last["ts"] >= e * 60):
                scan()
        except Exception as ex:
            print("setups10:", type(ex).__name__, str(ex)[:120])
        time.sleep(60)


def start():
    threading.Thread(target=_loop, daemon=True, name="setups10").start()
