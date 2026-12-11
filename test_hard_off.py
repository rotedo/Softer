import tempfile, os, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import notify_tg as N, archive
sent = []
archive.tg_message = lambda t: sent.append(t) or {"ok": True}
store.scripts_set([{"id": 7, "name": "T", "tf": "15m", "on": True, "code": "", "coins": []}])
N.set_pref("spike", True); N.set_pref("pump", True); N.set_pref("unusual", True)      # even switched ON in the UI, code keeps them off
for k in ("unusual", "narr", "gainers", "setup10", "spike", "pump", "script:7"):
    assert N.send(k, "x") is False, k
assert sent == []
p = N.prefs()
assert not any(p[k] for k in ("unusual", "narr", "gainers", "setup10", "spike", "pump")) and p["renko"] and p["entry"], p
assert N.send("renko", "r") is True and N.send("entry", "e") is True and sent == ["r", "e"]
print("HARD OFF OK")
