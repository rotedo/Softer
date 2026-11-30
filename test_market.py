"""market_live on FAKE candles (no network)"""
import os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market_live as M
r = random.Random(3)
M.ST["last_view"] = time.time(); M.ST["running"] = True  # no background thread in the test
def fake(url):
    if "active_instruments" in url:
        return ["B-AAA_USDT", "B-BBB_USDT", "B-NEW_USDT", "B-SOL_USDT"]
    pair = url.split("pair=")[1].split("&")[0]
    n = {"B-NEW_USDT": 8}.get(pair, 300)
    now = int(time.time()) // 300 * 300
    out, px = [], 1.0
    for i in range(n):
        o = px; px *= 1 + (0.02 if pair == "B-AAA_USDT" and i > n - 13 else r.gauss(0, .003)); 
        out.append({"time": (now - (n - i) * 300) * 1000, "open": o, "high": max(o, px), "low": min(o, px), "close": px, "volume": 1000})
    return out
M.GET = fake
M.cycle()
v = M.view()
rows = {x["sym"]: x for x in v["rows"]}
assert "NEW" not in rows, "coin with too little data must be skipped"
assert set(rows) == {"AAA", "BBB", "SOL"}, rows.keys()
a = rows["AAA"]
assert a["c60"] > 10 and a["c5"] is not None and a["c1440"] is not None, a
assert a["f1"] > 0 and a["vx"] is not None and a["q24"] > 0, a
assert v["filled"] == 4 and not v["warming"] and v["age_s"] is not None
# second cycle only merges a few candles and keeps history
M.cycle(); assert len(M.C["B-AAA_USDT"]) <= M.KEEP and M.ST["cycles"] == 2
print("market_live: ALL TESTS PASSED (fake data only)")
