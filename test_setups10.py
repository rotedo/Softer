import tempfile, os, json, random, time, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import setups10 as T, signals10 as S, archive, market_live, agents
archive.tg_message = lambda t: {"ok": True}
agents.gemini = lambda *a, **k: "ai ok"
now = 1_700_000_100
def kl(url):
    a = int(url.split("from=")[1].split("&")[0]); b = int(url.split("to=")[1].split("&")[0])
    out = []
    for t in range(a // 300 * 300 + 300, b, 300):
        last = (now - t) < 900
        p = 1.05 if (now - t) < 600 else 1.0
        o = 1.0 if (now - t) >= 300 or not last else p
        o = 1.0 if 300 <= (now - t) < 600 else p
        out.append({"time": t * 1000, "open": o, "high": max(o, p) * 1.001, "low": min(o, p) * .999, "close": p, "volume": 90000 if last else 10000})
    return {"data": out}
market_live.GET = kl
base = {"tf": "5m", "trig": "candle_jump3pct", "vol": 0, "liq": 1e6, "rng": 0, "sl": .03, "trail": False, "proven": True, "tp": 30, "n": 50, "test": 10}
T.config = lambda: {"setups": [dict(base, side="LONG"), dict(base, side="SHORT")]}
r = T.scan(pairs=["B-AAA_USDT"], now=now, pause=0)
assert r["coins"] == 1 and len(r["found"]) == 1, r
f = r["found"][0]
assert f["side"] == "LONG" and f["sl"] < f["entry"] < f["tp"] and r["ai"] == "ai ok", f
assert tuple(store.db().execute("select kind, side from signal_events").fetchone()) == ("SETUP10", "long")
T.set_every(15); assert T.state()["every"] == 15 and T.state()["last"]["found"]
print("SETUPS10 OK")
