import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import unusual_log as U, narr_track as N
T = 1_000_000_000
row = {"sym": "AAA", "px": 100.0, "vx": 5, "c60": 4, "up_lo": 8, "tag": "EARLY", "why": ["volume 5.0x usual", "1h +4.0%"]}
U.snapshot([row], now=T); U.snapshot([row], now=T + 300)
d = store.db()
assert d.execute("select count(*) from unusual_events").fetchone()[0] == 1  # only the first catch is saved
U.judge_events(now=T + 90000, fetch=lambda p, a, b, r: [[T + 900, 100, 101, 100, 100, 1], [T + 7200, 100, 180, 100, 150, 1], [T + 9000, 150, 160, 90, 120, 1]])
e = d.execute("select max_gain,max_dd,start_h,peak_h,final from unusual_events").fetchone()
assert tuple(e) == (80.0, -10.0, 1.5, 2.0, 1) or tuple(e)[:2] == (80.0, -10.0) and e[4] == 1, tuple(e)
s = U.summary(20); assert s["judged"] == 1 and s["pumped"] == 1 and s["hit_rate"] == 100.0 and s["median_start_h"] is not None, s
assert U.summary(100)["pumped"] == 0
# clear must keep the counts
assert U.clear("unusual_events") == 1
s = U.summary(20); assert s["judged"] == 1 and s["pumped"] == 1 and s["recent"] == [], s
# narrative events: clear keeps pie
N.record("ai", "AI", 5, [{"sym": "AAA", "px": 100.0}], now=T)
d.execute("update narr_events set final=1, result=?", ('{"cls":"early_win","all":[{"sym":"AAA","pre_move":0,"gain_after":150,"lead_h":3}]}',)); d.commit()
before = N.winrate(days=10**5, start=False)["counts"]["early_win"]
U.clear("narr_events")
assert d.execute("select count(*) from narr_events").fetchone()[0] == 0
w = N.winrate(days=10**5, start=False); assert w["counts"]["early_win"] == before == 1 and w["win_rate"] == 100.0, w
assert N.winrate(days=10**5, start=False, win=200)["counts"]["early_win"] == 0
try: U.export("unusual_log"); assert 0
except ValueError: pass
print("UNUSUAL LOG OK")
