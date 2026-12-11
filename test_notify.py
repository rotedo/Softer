import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import notify_tg as N, archive, unusual_log as U, narr_track as T
N.HARD_OFF, N.HARD_OFF_SCRIPTS = (), False   # this test checks the switch logic itself; the code-level OFF has its own test
sent = []
archive.tg_message = lambda t: sent.append(t) or {"ok": True}
_b = (1_700_000_000 // 86400) * 86400
assert N.when(_b + 8 * 3600 + 40 * 60 + 5).endswith("02:10:05 PM"), N.when(_b + 8 * 3600 + 40 * 60 + 5)
# unusual new catch -> message once; second snapshot (same coin) -> none
row = {"sym": "AAA", "px": 1.5, "tag": "EARLY", "why": ["volume 5x"]}
U.snapshot([row], now=1_700_000_000); U.snapshot([row], now=1_700_000_100)
assert len(sent) == 1 and "AAA" in sent[0] and "PM" in sent[0] or "AM" in sent[0], sent
# switch off -> nothing
N.set_pref("unusual", False)
U.snapshot([dict(row, sym="BBB")], now=1_700_000_200)
assert len(sent) == 1 and N.prefs() == {"unusual": False, "narr": True, "gainers": True, "setup10": True, "spike": True, "pump": False, "renko": True, "entry": True}
# narrative event
T.record("ai", "AI", 5.0, [{"sym": "X1", "px": 1.0}], now=1_700_000_300)
assert len(sent) == 2 and "AI" in sent[1] and "X1" in sent[1]
# gainers: first run seeds silently, next new entrant notifies and is saved as GAINER signal
rows = [{"sym": "G%d" % i, "px": 1.0, "q24": 1e6, "c1440": 50 - i} for i in range(12)]
assert U.gainers(rows, now=1_700_001_000) == [] and len(sent) == 2
rows.append({"sym": "NEW", "px": 2.0, "q24": 1e6, "c1440": 99})
assert U.gainers(rows, now=1_700_001_100) == ["NEW"] and len(sent) == 3 and "NEW" in sent[2]
assert store.db().execute("select kind from signal_events").fetchone()[0] == "GAINER"
# daily cap
for i in range(40): N.send("narr", "x")
assert sum(1 for m in sent if m == "x") == N.CAP - 1 or len(sent) <= 3 + N.CAP, len(sent)
# new kinds: spike follows SPIKE setting, pump follows pump scanner, scripts follow their own ON, renko capped at 100
n0 = len(sent)
N.set_pref("spike", False)
assert store.kv_get("screener_cfg")["spike"]["on"] is False and N.send("spike", "s") is False and len(sent) == n0
N.set_pref("spike", True); assert N.send("spike", "s") is True
assert N.send("pump", "p") is False            # pump scanner is off by default
N.set_pref("pump", True); assert N.send("pump", "p") is True
store.scripts_set([{"id": 7, "name": "T", "tf": "15m", "on": True, "code": "", "coins": []}])
assert N.send("script:7", "sc") is True
N.set_pref("script:7", False)
assert N.send("script:7", "sc") is False and not N._script_on(7)
N.set_pref("script:7", True); assert N.send("script:7", "sc2") is True
assert N.send("renko", "r", check=lambda: False) is False   # last-moment check
for i in range(130): N.send("renko", "R")
assert sum(1 for m in sent if m == "R") == 100, sum(1 for m in sent if m == "R")
N.set_pref("renko", False); assert N.send("renko", "R") is False
try:
    N.set_pref("nope", True); raise SystemExit("should fail")
except ValueError:
    pass
rows = N.listing(); assert {r["kind"] for r in rows} >= set(N.KINDS) | {"script:7"}
print("NOTIFY OK")
