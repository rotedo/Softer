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
