import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import unusual_log as U, unusual_time as UT
T = 1_000_000_000
U.snapshot([{"sym": "AAA", "px": 1, "tag": "EARLY", "why": []}], now=T)
UT._SEEN.clear()   # simulate restart + long gap
r = [{"sym": "AAA", "tag": "EARLY"}]
UT.stamp(r, now=T + 49 * 60)
assert r[0]["first_ts"] == T, r
print("first_ts survives restart OK")
