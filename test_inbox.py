"""24h ALERT INBOX on FAKE data (no network). Run:  python3 test_inbox.py
Proves: alerts are saved with all fields, 24h auto-delete, tick, daily hit-rate, max % after the alert, saved in app.db, and that a broken inbox never stops an alert."""
import os, sys, tempfile, time
TMP = tempfile.mkdtemp()
os.environ.update(DB_PATH=os.path.join(TMP, "orderflow.db"), APP_DB=os.path.join(TMP, "app.db"), PUMP_DATA_DIR=os.path.join(TMP, "pump_data"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pump_live as L, pump_download as D, store

now = int(time.time()) // 300 * 300
STEP = 300_000
def cand(i, px, v):
    o = px / 1.003
    return {"t": (now - (60 - i) * 300) * 1000, "o": o, "h": px * 1.001, "l": min(o, px) * .999, "c": px, "v": v, "q": v * px, "n": None, "tb": None, "oi": None, "fr": None}
def series(final_move):  # flat, then climbs over the last 12 candles with big volume on the last one (same shape as test_big.py)
    return [cand(i, 1.0 * (1 + final_move * max(0, i - 47) / 12), 20000 if i == 59 else 1000) for i in range(60)]
def hour(url):  # 7 days hourly, normal volume 1000 per 5m
    t = int(time.time())
    return [{"time": (t - i * 3600) * 1000, "low": .99, "high": 1.01, "open": 1, "close": 1, "volume": 12000} for i in range(168, 0, -1)]
def fake_get(url):
    if "active_instruments" in url:
        return ["B-AAA_USDT"]
    if "resolution=60" in url:
        return hour(url)
    raise OSError("no network in tests")
def no_net(url):
    raise OSError("no network in tests")

L.GET, D.HTTP = fake_get, no_net
L.dcx_candles = lambda pair, n: series(.10)
sent = []
L._tg = lambda t: sent.append(t) or {"ok": True}
L.explain = lambda pair, text: None

# 1) a real big-move alert goes through cycle() -> one inbox row (trigger A) with every field
n = L.cycle()
rows = [e for e in L.INBOX if e["trig"] == "A"]
assert len(rows) == 1, L.INBOX
e = rows[0]
assert e["sym"] == "AAA" and e["pair"] == "B-AAA_USDT" and e["n"] == 1 and e["tick"] is False and e["max_pct"] == 0.0, e
assert abs(e["price"] - 1.10) < 1e-9 and e["vx"] > 15 and 9 < e["m1"] < 11 and e["up"] > 5 and "big_vol_5m" in e["sensors"], e
print("row:", {k: e[k] for k in ("sym", "trig", "price", "vx", "m1", "up", "sensors", "max_pct")})
L.cycle()
assert len([x for x in L.INBOX if x["trig"] == "A"]) == 1, "no new big alert at the same price"
assert all(x["id"] != y["id"] for i, x in enumerate(L.INBOX) for y in L.INBOX[i + 1:]), "ids are unique"

# 2) trigger B and continuation rows (hook arguments of the big-move watch)
L.inbox_add("B-DDD_USDT", 0.5, "B", 9.0, 4.0, 12.0, ["big_vol_1h", "move_1h"], 1, now * 1000)
L.inbox_add("B-DDD_USDT", 0.56, "A", 6.0, 12.0, 25.0, ["continuation", "big_vol_5m", "move_1h"], 2, now * 1000)
assert [x["trig"] for x in L.INBOX[:2]] == ["A", "B"] and L.INBOX[0]["n"] == 2

# 3) max % after the alert: only candles from the alert on count (an old spike before it is ignored)
L.INBOX.clear()
L.inbox_add("B-EEE_USDT", 1.0, "A", 10, 8, 5, ["x"], 1, now * 1000)
fr = L.INBOX[0]["from"]
L.dcx_candles = lambda pair, n: [dict(cand(59, 1.0, 1), t=fr - STEP, h=2.0), dict(cand(59, 1.0, 1), t=fr, h=1.07), dict(cand(59, 1.0, 1), t=fr + STEP, h=1.03)]
L.inbox_follow()
assert L.INBOX[0]["max_pct"] == 7.0, L.INBOX[0]
L.dcx_candles = lambda pair, n: [dict(cand(59, 1.0, 1), t=fr, h=1.02)]
L.inbox_follow()
assert L.INBOX[0]["max_pct"] == 7.0, "max never goes down"
L.dcx_candles = lambda pair, n: (_ for _ in ()).throw(OSError("down"))
L.inbox_follow()  # candle fetch fails: nothing breaks, nothing changes
assert L.INBOX[0]["max_pct"] == 7.0

# 4) tick / un-tick, and the daily hit-rate (alerts today vs ticked)
L.INBOX.clear()
for k in range(4):
    L.inbox_add("B-F%d_USDT" % k, 1.0, "A", 10, 8, 5, ["x"], 1)
old = L.INBOX[-1]  # make one alert from yesterday (still inside 24h)
old["ts"] -= 20 * 3600_000
day0 = (time.time() - 3600) * 1000  # "today" started an hour ago for this test
assert L.inbox_tick(L.INBOX[0]["id"]) and L.inbox_tick(L.INBOX[1]["id"]) and L.inbox_tick(old["id"])
v = L.inbox_view(day0)
assert v["stats"]["today"] == 3 and v["stats"]["ticked"] == 2 and v["stats"]["rate"] == 66.7, v["stats"]
assert v["stats"]["total"] == 4 and v["stats"]["ticked_total"] == 3 and all("from" not in x for x in v["items"])
assert L.inbox_tick(L.INBOX[0]["id"], False) and L.inbox_view(day0)["stats"]["ticked"] == 1
assert L.inbox_tick(123) is False
assert L.inbox_view(time.time() * 1000 + 1000)["stats"]["rate"] is None, "no alerts today -> no rate"

# 5) auto-delete after 24h (ticked or not), also when only viewing
L.INBOX[1]["ts"] -= 25 * 3600_000
L.INBOX[0]["ts"] -= 24 * 3600_000 + 1
assert len(L.inbox_view()["items"]) == 2
L.dcx_candles = lambda pair, n: []
L.INBOX[0]["ts"] -= 25 * 3600_000
L.inbox_follow()
assert len(L.INBOX) == 1

# 6) saved in app.db like JOURNAL: survives a restart
L.INBOX[0]["tick"] = True; L.inbox_tick(L.INBOX[0]["id"])
saved = store.kv_get("pump_inbox", [])
L.INBOX.clear(); L.ILOADED[0] = False
assert L.inbox_view()["items"] == [{k: v for k, v in e.items() if k != "from"} for e in saved] and saved and saved[0]["tick"] is True

# 7) a broken inbox can never stop an alert
L.INBOX.clear()
L.inbox_add("B-GGG_USDT", None, "A", "bad", object(), 1, 5)  # garbage arguments: must not raise
assert [x for x in L.INBOX if x["pair"] == "B-GGG_USDT"] == []
L.dcx_candles = lambda pair, n: series(.10)
L.INBOX.clear(); L.BIGST.clear(); L.HR.clear()
good = store.kv_set
store.kv_set = lambda k, v: (_ for _ in ()).throw(OSError("disk full")) if k == "pump_inbox" else good(k, v)  # saving the inbox fails
sent.clear()
L.cycle()
assert sent and "BIG-MOVE WATCH" in sent[0], sent  # alert still went out
assert [x for x in L.INBOX if x["trig"] == "A"], "row is kept in memory even if the save failed"
store.kv_set = good

# 8) a tick keeps ONLY {coin, alert time} forever (store 'pump_hits'); un-tick removes it; the 24h delete never touches it
store.kv_set("pump_hits", [])
L.INBOX.clear()
L.inbox_add("B-HHH_USDT", 1.0, "A", 10, 8, 5, ["x"], 1)
L.inbox_add("B-III_USDT", 1.0, "A", 10, 8, 5, ["x"], 1)
hid, hts = L.INBOX[0]["id"], L.INBOX[0]["ts"]
assert L.inbox_tick(hid) and L.inbox_tick(L.INBOX[1]["id"])
assert L.inbox_tick(L.INBOX[1]["id"], False)
assert store.kv_get("pump_hits") == [{"id": hid, "sym": "III", "ts": hts}], store.kv_get("pump_hits")
for e in L.INBOX:
    e["ts"] -= 30 * 3600_000
L.inbox_follow()
assert L.INBOX == [], "all alerts older than 24h are gone"
assert [(h["sym"], h["ts"]) for h in L.inbox_view()["hits"]] == [("III", hts)], "ticked coin is still there"
print("24h ALERT INBOX: ALL TESTS PASSED (fake data only)")
