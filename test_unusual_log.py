import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import unusual_log as U
T = 1_000_000_000
row = {"sym": "AAA", "px": 100.0, "vx": 5, "c5": 1, "c60": 4, "c240": 5, "c1440": 6, "f1": 50000, "f24": 60000, "up_lo": 8, "q24": 3e6, "tag": "EARLY", "why": ["volume 5.0x usual", "1h +4.0%"]}
U.snapshot([row], now=T); U.snapshot([row], now=T + 300)
d = store.db()
assert d.execute("select count(*) from unusual_log").fetchone()[0] == 2 and d.execute("select count(*) from unusual_events").fetchone()[0] == 1
U.judge_events(now=T + 90000, fetch=lambda p, a, b, r: [[T + 900, 100, 180, 95, 150, 1], [T + 1800, 150, 160, 90, 120, 1]])
e = d.execute("select max_gain,max_dd,final from unusual_events").fetchone()
assert tuple(e) == (80.0, -10.0, 1), tuple(e)
x = U.export("unusual_log"); assert len(x["rows"]) == 2 and "sym" in x["cols"]
assert U.info()["tables"][3]["rows"] == 2
assert U.clear("unusual_log", T + 100) == 1 and U.clear("unusual_log") == 1
try: U.export("kv"); assert 0
except ValueError: pass
print("UNUSUAL LOG OK")
