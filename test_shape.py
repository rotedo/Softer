"""Draw & Scan on FAKE candles"""
import os, sys, time, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market_live as M, shape_scan as S
r = random.Random(5)
now = int(time.time()) // 300 * 300
def coin(kind):
    out, px = [], 1.0
    N = 400
    for i in range(N):
        if kind == "ramp" and i > N - 30: px *= 1.006                 # steady climb at the end
        elif kind == "down" and i > N - 30: px *= 0.994
        else: px *= 1 + r.gauss(0, .0008)
        t = now - (N - i) * 300
        out.append([t, px, px * 1.001, px * .999, px, 1000.0 * (1 + (i > N - 30) * 3 if kind == "ramp" else 1)])
    return out
M.C.clear()
for k in ("ramp", "down", "flat"):
    M.C["B-%s_USDT" % k.upper()] = coin(k)
rows = [{"sym": k.upper(), "px": 1.0, "q24": 5e6, "c60": 1, "vx": 1, "up_lo": 1} for k in ("ramp", "down", "flat")]
ramp = [i / 19 for i in range(20)]
res = S.scan(rows, S.prep_query({"price": ramp}, 24), 5, 24, "live")
assert res["rows"][0]["sym"] == "RAMP" and res["rows"][0]["score"] > 85 and res["rows"][-1]["sym"] in ("DOWN", "FLAT"), res
vol = S.scan(rows, S.prep_query({"price": ramp, "vol": [0.1] * 10 + [1.0] * 10}, 24), 5, 24, "live")
assert vol["rows"][0]["sym"] == "RAMP"
past = S.scan(rows, S.prep_query({"price": ramp}, 24), 5, 24, "past")
assert past["mode"] == "past" and "summary" in past
rs = S.rsi_series([1 + i * .01 for i in range(40)]); assert rs[-1] > 95
try: S.scan(rows, {}, 15, 24, "live"); assert 0
except ValueError: pass
print("shape_scan: ALL TESTS PASSED (fake data only)")
br = S.scan(rows, {"pat": [], "opts": {"type": "renko", "mode": "pct", "pct": 1, "bricks": [1, 1, 1, 1], "minscore": 90}}, 5)
assert [x["sym"] for x in br["rows"]] == ["RAMP"], br["rows"]
print("bricks OK")
