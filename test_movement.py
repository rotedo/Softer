import tempfile, os, time, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import movement as M, renko_alerts as R
NOW = int(time.time()) // 900 * 900 - 900
def rows(path, step):
    n = len(path); t0 = NOW - (n - 1) * step
    return [[t0 + i * step, p, p * 1.004, p * .996, p, 5e6] for i, p in enumerate(path)]
import math
mk = lambda f, n: [100 + f(i) for i in range(n)]
data = {"FAST": {15: rows(mk(lambda i: i * .3, 200), 900), 60: rows(mk(lambda i: i * 1.2 + (2 if i % 2 else -2), 100), 3600), 240: rows(mk(lambda i: i * .5, 260), 14400)},
        "CHOP": {15: rows(mk(lambda i: 3 * math.sin(i), 200), 900), 60: rows(mk(lambda i: 3 * math.sin(i), 100), 3600), 240: rows(mk(lambda i: 3 * math.sin(i), 260), 14400)}}
R.candles = lambda pair, m, days, ttl: data[pair.split("-")[1].split("_")[0]][m]
r = M.one({"pair": "B-FAST_USDT", "sym": "FASTUSDT", "q24": 5e6}); print(r)
assert r["side"] == 1 and r["er"] > .9 and r["move15"] > .7 and r["lev100"] and r["rsi15"] > 90
c = M.one({"pair": "B-CHOP_USDT", "sym": "CHOPUSDT", "q24": 5e6}); print(c)
assert c["er"] < .3
M.ST["rows"], M.ST["ts"] = [dict(r, sym="A", ema_dist=2.0), dict(r, sym="B", ema_dist=.5), dict(c, sym="C", ema_dist=.1, move15=.1)], int(time.time())
p = M.page("ema"); assert [x["sym"] for x in p["rows"]] == ["B", "A"], p       # C fails the movement filter; B (closer to EMA) first
assert [x["sym"] for x in M.page("move")["rows"]][0] in ("A", "B")
print("MOVEMENT OK")
