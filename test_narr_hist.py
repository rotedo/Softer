import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
store.narr_hist_add([{"id": "ai", "name": "AI", "chg": 5.5, "mcap": 1e9, "vol": 1e8}], ts=1000000)
store.narr_hist_add([{"id": "ai", "name": "AI", "chg": 6.0, "mcap": 1e9, "vol": 1e8}], ts=1000100)
import time
store.narr_hist_add([{"id": "ai", "name": "AI", "chg": 7.0, "mcap": 1e9, "vol": 1e8}])
r = store.narr_hist("ai", 30)
assert len(r) == 1 and r[0]["chg"] == 7.0, r
print("NARR HISTORY OK")
