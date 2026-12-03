import tempfile, os, json, store, news
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import unusual_log as U, narr_track as N
T = 1_000_000_000
U.signal("PUMP-A", "B-PEPE_USDT", 0.5, "vx 9", ts=T)
U.signal("SCRIPT:x", "BTCUSDT", 100, "5m", "short", ts=T)
d = store.db()
assert [r[0] for r in d.execute("select sym from signal_events order by id")] == ["PEPE", "BTC"]
U.judge_events(now=T + 90000, fetch=lambda p, a, b, r: [[T + 900, 0.5, 0.5, 0.5, 0.5, 1], [T + 7200, 0.5, 0.75, 0.5, 0.7, 1]] if "PEPE" in p else [])
s = U.signal_stats(20)
assert s["judged"] == 1 and s["pumped"] == 1 and s["by_kind"][0]["kind"] == "PUMP-A" and s["pending"] == 1, s
assert U.clear("signal_events") == 1 and U.signal_stats(20)["judged"] == 1
# narrative detail
N.record("ai", "AI", 5, [{"sym": "AAA", "px": 100.0}, {"sym": "BBB", "px": 10.0}], now=T)
news._get = lambda url, t=10: json.dumps([{"symbol": "aaa", "market_cap_rank": 50}, {"symbol": "zzz"}])
rows = [{"sym": "AAA", "px": 130.0, "c60": 2, "c1440": 20, "vx": 4, "q24": 1e6}]
fetch = lambda p, a, b, r: [[T + 3600, 100, 160, 100, 130, 1]]
out = N.detail("ai", rows, fetch=fetch, now=T + 7200)
c = out["coins"][0]
assert out["available"] == 1 and out["entry_ago_h"] == 2.0 and c["now_pct"] == 30.0 and c["max_pct"] == 60.0 and c["max_after_h"] == 1.0, out
print("SIGNALS + NARR DETAIL OK")
