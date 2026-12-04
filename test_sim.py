import tempfile, os, json, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import unusual_log as U
T = 1_700_000_000
def mk(f):
    return [[t, f(t), f(t) * 1.002, f(t) * 0.998, f(t), 1] for t in range(T - 86400, T + 86400 + 900, 900)]
# A: flat 100 then +25% pump 2h after catch, stays up  B: dips -6% first then pumps  C: flat
def A(t): return 100 if t < T + 7200 else 125
def B(t): return 100 if t < T else (93 if t < T + 3600 else 130)
def C(t): return 100
data = {"AAA": mk(A), "BBB": mk(B), "CCC": mk(C)}
for s_ in data:
    U.snapshot([{"sym": s_, "px": 100.0, "tag": "EARLY", "why": [], "up_lo": 5}], now=T)
U.judge_events(now=T + 90000, fetch=lambda p, a, b, r: data[p[2:-5]])
d = store.db()
rows = {r["sym"]: r for r in d.execute("select * from unusual_events")}
a = json.loads(rows["AAA"]["sim"])
assert rows["AAA"]["max_gain"] > 24 and a["pre"] < 1 and a["tp"]["20"] == 2.0 and a["sl"]["3"] is None and a["close"] > 24, (rows["AAA"]["max_gain"], a)
b = json.loads(rows["BBB"]["sim"]); assert b["sl"]["5"] is not None and b["tp"]["20"] is not None and b["sl"]["5"] < b["tp"]["20"]  # stop hit first
o = U.simulate("unusual_events", 200, 5, 20, 5)
by = {c["sym"]: c for c in o["coins"]}
assert by["AAA"]["how"] == "TP" and by["BBB"]["how"] == "SL" and by["CCC"]["how"] == "24h", by
# AAA: +20% of 1000 = 200 - 1.2 fee ; BBB: -5% = -50 - 1.2 ; CCC: ~0 - 1.2
assert abs(by["AAA"]["pnl"] - 198.8) < 0.2 and abs(by["BBB"]["pnl"] + 51.2) < 0.2 and o["n"] == 3 and o["wins"] == 1 and o["win_rate"] == 33.3, o
assert o["buckets"]["<10%"]["n"] == 3
# old events judged without the full numbers get measured again
d.execute("update unusual_events set sim=NULL"); d.commit()
U.judge_events(now=T + 90000, fetch=lambda p, a, b, r: data[p[2:-5]])
assert d.execute("select count(*) from unusual_events where sim is not null").fetchone()[0] == 3
print("SIM OK")
