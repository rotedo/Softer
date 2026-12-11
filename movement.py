"""MOVEMENT board (app page 'Movement', info only, nothing saved): which CoinDCX futures coins move a lot in a short time and in ONE direction.
Per coin: avg 15m range %, 4h-zone swing % (bottom to top), one-sidedness (efficiency ratio), leverage needed for +100% on a typical 4h swing,
RSI(14) on candles AND on Renko bricks (15m, 1h), distance to the fast EMA on 15m (EMA_FAST, default 9: owner wrote '6 EMA', confirm), trend side.
Sort: 'ema' = closest to the EMA first (among coins that pass the movement filter), 'move' = biggest movement first.
Real CoinDCX candles only (renko_alerts.candles). Never raises into the app."""
import threading, time
from concurrent.futures import ThreadPoolExecutor
import renko_alerts as R
import entry_scan as E

EMA_FAST = 9
MIN_MOVE15, MIN_ER, TTL, MAX_COINS = 0.35, 0.18, 300, 150
ST = {"on": False, "rows": [], "ts": 0, "err": "", "busy": False}
_L = threading.Lock()


def renko_rsi(rows, step_s):
    sz = R.atr14(rows)
    br = R.bricks(rows, sz, step_s)
    if sz <= 0 or len(br) < 16:
        return None
    return E.rsi([(b["c"] + 1) * sz if b["d"] == 1 else b["c"] * sz for b in br])


def one(c):
    pair = c["pair"]
    m15 = R.candles(pair, 15, 2, 240)
    h1 = R.candles(pair, 60, 20, 600)
    c4 = R.candles(pair, 240, 60, 1200)
    if len(m15) < 100 or len(h1) < 60:
        return None
    cl = [r[4] for r in m15]
    last = cl[-1]
    rng = [(r[2] - r[3]) / r[4] * 100 for r in m15[-16:]]
    move15 = sum(rng) / len(rng)                                        # avg 15m candle range % over the last 4h
    wins = [m15[i:i + 16] for i in range(len(m15) - 96, len(m15), 16)] if len(m15) >= 96 else [m15[-16:]]
    swing = [(max(r[2] for r in w) / min(r[3] for r in w) - 1) * 100 for w in wins]
    swing4h = sum(swing) / len(swing)                                    # avg 4h-zone bottom-to-top move % (last 24h)
    path = sum(abs(b - a) for a, b in zip(cl[-96:], cl[-95:]))
    er = abs(cl[-1] - cl[-96]) / path if path > 0 else 0                 # 1 = straight line (one-sided), 0 = choppy
    side = 1 if cl[-1] > cl[-96] else -1
    e = E.ema(cl, EMA_FAST)
    dist = abs(last / e - 1) * 100 if e else 99
    e200 = E.ema([r[4] for r in c4], E.EMA_N) if len(c4) > E.EMA_N + 1 else None
    return {"sym": c["sym"][:-4] if c["sym"].endswith("USDT") else c["sym"], "px": last, "move15": round(move15, 2), "swing4h": round(swing4h, 1),
            "er": round(er, 2), "side": side, "lev100": round(100 / swing4h, 1) if swing4h > 0 else None, "ema_dist": round(dist, 2),
            "ema_side": 1 if e and last > e else -1, "side200": (1 if last > e200 else -1) if e200 else 0,
            "rsi15": _r(E.rsi(cl)), "rsi1h": _r(E.rsi([r[4] for r in h1])), "rsiR15": _r(renko_rsi(m15, 900)), "rsiR1h": _r(renko_rsi(h1, 3600)),
            "q24": c.get("q24", 0)}


def _r(x):
    return None if x is None else round(x)


def refresh():
    with _L:
        if ST["busy"]:
            return
        ST["busy"] = True
    try:
        cs = E.coins()[:MAX_COINS]
        with ThreadPoolExecutor(8) as ex:
            out = list(ex.map(lambda c: E._safe(lambda: one(c)), cs))
        ST["rows"], ST["ts"], ST["err"] = [x for x in out if x], int(time.time()), ""
    except Exception as e:
        ST["err"] = ("%s: %s" % (type(e).__name__, e))[:150]
    finally:
        ST["busy"] = False


def page(sort="ema", follow=True, n=40):
    if time.time() - ST["ts"] > TTL and not ST["busy"]:
        threading.Thread(target=refresh, daemon=True, name="movement").start()
    rows = [r for r in ST["rows"] if r["move15"] >= MIN_MOVE15 and (not follow or r["er"] >= MIN_ER)]
    rows.sort(key=(lambda r: -r["move15"]) if sort == "move" else (lambda r: r["ema_dist"]))
    return {"warming": not ST["ts"], "ts": ST["ts"], "err": ST["err"], "ema": EMA_FAST, "rows": rows[:n], "total": len(ST["rows"]),
            "rule": "move15 >= %.2f%%, one-sidedness >= %.2f (trend follow)" % (MIN_MOVE15, MIN_ER)}
