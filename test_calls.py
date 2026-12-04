import tempfile, os, store, json
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import calls_log as C
T = 1_700_000_000
def mk(f): return [[t, f(t)[0], f(t)[1], f(t)[2], f(t)[0], 1] for t in range(T - 7200, T + 86400, 300)]
# long entry 100, TP 110/120, SL 95
def good(t): p = 100 if t < T + 3600 else (112 if t < T + 7200 else 121); return (p, p * 1.003, p * 0.997)
def bad(t):  p = 100 if t < T + 3600 else 94; return (p, p * 1.003, p * 0.997)
def late(t): p = 100 if t < T - 1800 else 125; return (p, p * 1.002, p * 0.998)   # TP already hit 30 min BEFORE the post
for name, f in (("GOOD", good), ("BAD", bad), ("LATE", late)):
    C.add(name, "long", 100, [110, 120], 95, ts=T)
    fetch = (lambda f: lambda p, a, b, r: mk(f) if p[2:-5] == name else mk(f))(f)
C.refresh(fetch=lambda p, a, b, r: mk({"GOOD": good, "BAD": bad, "LATE": late}[p[2:-5]]), now=T + 90000)
r = {x["sym"]: x for x in C.listing()["rows"]}
assert r["GOOD"]["res"]["verdict"] == "tp" and r["GOOD"]["res"]["tp_hit"]["2"] > 1, r["GOOD"]
assert r["BAD"]["res"]["verdict"] == "sl" and r["BAD"]["res"]["sl_hit_h"] >= 1, r["BAD"]
assert "late" in (r["LATE"]["res"].get("flag") or "") and r["LATE"]["res"]["tp_before_post"], r["LATE"]
l = C.listing(); assert l["judged"] >= 2 and l["tp_first"] == 1 and l["late_calls"] == 1, l
try: C.add("X", "long", 100, [90], 95); assert 0
except ValueError: pass
print("CALLS OK")
