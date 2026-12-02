"""free intervals + candle-pattern scan on fake data (no network). Run: python3 test_candle_scan.py"""
import os, sys, tempfile, time
TMP = tempfile.mkdtemp()
os.environ.update(DB_PATH=os.path.join(TMP, "orderflow.db"), APP_DB=os.path.join(TMP, "app.db"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candle_scan as S, market_live as M, candle_patterns as P

assert [S.ok_tf(x) for x in (5, 15, 45, 240, 1440, 10080, 4, 7, 10085, 0, "x", None, "90")] == [True, True, True, True, True, True, False, False, False, False, False, False, True]
# 5m memory -> any interval up to 2h (complete buckets only)
base = 1_700_000_100 // 300 * 300
cs = [[base + i * 300, 10 + i * 0.01, 10.1 + i * 0.01, 9.9 + i * 0.01, 10.05 + i * 0.01, 100.0] for i in range(400)]
a = S.series("B-X_USDT", cs, 45)
assert a and all(len(x) == 6 for x in a) and abs(a[1][0] - a[0][0] - 2700) < 1, "45-minute candles"
assert S.series("B-X_USDT", cs, 5) == cs
now5 = int(time.time()) // 300 * 300
assert len(S.series("B-X_USDT", cs + [[now5, 1, 1, 1, 1, 1]], 5)) == len(cs), "a candle that is still forming is never used"
# coarse intervals come from CoinDCX 1D / 4h / 1h candles (fake server), aggregated and cached
CALLS = []
def fake(url):
    CALLS.append(url)
    res = url.split("resolution=")[1].split("&")[0]
    step = {"1D": 86400, "240": 14400, "60": 3600}[res]
    t0 = 1_700_000_000 // 86400 * 86400
    return {"data": [{"time": (t0 + i * step) * 1000, "open": 10, "high": 12, "low": 9, "close": 11, "volume": 5} for i in range(300)]}
S.GET = fake
d1 = S.series("B-X_USDT", cs, 1440)
assert d1 and any("resolution=1D" in u for u in CALLS), CALLS
n = len(CALLS); d3 = S.series("B-X_USDT", cs, 4320)
assert len(CALLS) == n, "3-day candles reuse the cached daily candles"
assert d3 and len(d3) in (len(d1) // 3, len(d1) // 3 + 1, len(d1) // 3 - 1) and abs(d3[1][0] - d3[0][0] - 3 * 86400) < 1
h4 = S.series("B-Y_USDT", cs, 480)
assert any("resolution=240" in u for u in CALLS) and abs(h4[1][0] - h4[0][0] - 28800) < 1
assert S.series("B-X_USDT", cs, 125) == [], "an interval that no base candle divides gives nothing, not an error"
# pattern scan end to end with a fake market
M.C.clear()
fall = [[base + i * 300, 10 - i * 0.02, 10.0 - i * 0.02 + 0.005, 9.9 - i * 0.02 - 0.005, 9.92 - i * 0.02, 100.0] for i in range(60)]
last = fall[-1][4]
fall.append([base + 60 * 300, last - 0.02, last + 0.01, last - 0.6, last + 0.005, 100.0])  # hammer-like candle at the end
M.C["B-AAA_USDT"] = fall
M.C["B-BBB_USDT"] = cs
rows = [{"sym": "AAA", "q24": 5e6, "px": 9, "c60": -1, "vx": 1}, {"sym": "BBB", "q24": 5e6, "px": 10, "c60": 1, "vx": 1}, {"sym": "CCC", "q24": 10, "px": 1}]
r = S.scan_patterns(rows, [5], ["hammer", "bull_pin"], 0)
assert r["scanned"] == 2 and r["rows"] and r["rows"][0]["sym"] == "AAA" and "hammer" in r["rows"][0]["pats"], r
x = r["rows"][0]["mini"]
assert len(x["ohlc"]) <= 40 and len(x["ohlc"][0]) == 4 and x["type"] == "candles"
assert S.scan_patterns(rows, [999999], [], 0)["tfs"] == [15], "bad interval falls back"
assert all(m["desc"] and m["name"] for m in S.meta()) and len(S.meta()) >= 25
print("CANDLE SCAN + FREE INTERVALS: ALL TESTS PASSED (fake data only)")

# ---- Daily Range scanner (fake data) ----
import candle_scan as S2
now = int(time.time()); day0 = now // 86400 * 86400
def mk(rngs):  # daily candles, oldest first, the last one is "forming" and gets dropped
    return [[day0 - (len(rngs) - i) * 86400, 10, 10 * (1 + r / 100), 10, 10, 1000.0] for i, r in enumerate(rngs)] + [[day0, 10, 10, 10, 10, 1.0]]
FAKE = {"B-HOT_USDT": mk([40, 38, 45, 35, 42, 50]), "B-MID_USDT": mk([20, 25, 30, 22, 28, 24]), "B-COLD_USDT": mk([40, 38, 45, 35, 42, 50]), "B-NEW_USDT": mk([40, 50])}
S2._CACHE.clear()
for pr, rs in FAKE.items():
    S2._CACHE[(pr, 1440)] = (time.time(), rs[:-1])
def c5(r): return [[now - (288 - i) * 300, 10, 10 * (1 + r / 100) if i == 5 else 10, 10, 10, 50.0] for i in range(288)]
M.C.clear(); M.C.update({"B-HOT_USDT": c5(30), "B-MID_USDT": c5(30), "B-COLD_USDT": c5(2), "B-NEW_USDT": c5(30)})
rows2 = [{"sym": s, "px": 10, "q24": 5e6, "vx": 1.0} for s in ("HOT", "MID", "COLD", "NEW")]
res = S2.range_scan(rows2, days=5, avg_min=30, min_hit=4, today_min=10)
assert [r["sym"] for r in res["rows"]] == ["HOT"], res          # MID too small, COLD went quiet, NEW has too little history
assert res["rows"][0]["avg"] == 42.0 and res["rows"][0]["hits"] == 5 and len(res["rows"][0]["days"]) == 5
assert [r["sym"] for r in S2.range_scan(rows2, 5, 30, 4, 0)["rows"]] == ["HOT", "COLD"], "today filter off -> COLD returns, biggest avg first"
assert [r["sym"] for r in S2.range_scan(rows2, 5, 20, 3, 10)["rows"]] == ["HOT", "MID"]
assert S2.range_scan(rows2, 5, 30, 4, 10, minvol_m=10)["rows"] == [], "volume filter"
# gap day (no candle for a day, like a dormant coin): the slot stays empty, older candles are NOT pulled forward
gap = mk([40, 38, 45, 35, 42, 50])
del gap[-3]                                   # remove the candle of 2 days ago (index -1 is the forming one)
S2._CACHE[("B-HOT_USDT", 1440)] = (time.time(), gap[:-1])
g = S2.range_scan(rows2, 5, 30, 3, 10)["rows"][0]
assert g["days"][-2] is None and g["days"][-1] == 50 and g["days"][0] == 38, g["days"]   # 5 closed days: [38, 45, None(gap), 42, 50]
assert g["dates"][-1] - g["dates"][-2] == 86400 and g["dates"][-1] == day0 - 86400
# fetch_base: newest candle is dropped only when it is really still forming
import candle_scan as _c
S2._CACHE.clear()
_c.GET = lambda url: {"data": [{"time": (day0 - 2 * 86400) * 1000, "open": 1, "high": 2, "low": 1, "close": 2, "volume": 1}, {"time": (day0 - 86400) * 1000, "open": 1, "high": 3, "low": 1, "close": 2, "volume": 1}]}
assert len(S2.fetch_base("B-X_USDT", 1440, "1D", 5 * 86400)) == 2, "closed days must all be kept"
S2._CACHE.clear()
_c.GET = lambda url: {"data": [{"time": (day0 - 86400) * 1000, "open": 1, "high": 3, "low": 1, "close": 2, "volume": 1}, {"time": day0 * 1000, "open": 1, "high": 3, "low": 1, "close": 2, "volume": 1}]}
assert len(S2.fetch_base("B-X_USDT", 1440, "1D", 5 * 86400)) == 1, "the running day must be dropped"
print("range_scan OK")
