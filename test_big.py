"""BIG-MOVE WATCH on FAKE candles (no network)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pump_live as L, pump_config as cfg
now = int(time.time()) // 300 * 300
def cand(i, px, v, up=True):
    o = px / 1.003 if up else px * 1.003
    return {"t": (now - (60 - i) * 300) * 1000, "o": o, "h": px * 1.001, "l": min(o, px) * .999, "c": px, "v": v, "q": v * px, "n": None, "tb": None, "oi": None, "fr": None}
def series(final_move):  # flat, then climbs `final_move` over the last 12 candles with big volume on the last one
    c = []
    for i in range(60):
        k = max(0, i - 47)
        px = 1.0 * (1 + final_move * k / 12)
        c.append(cand(i, px, 20000 if i == 59 else 1000))
    return c
def hour(url):  # 7 days hourly: normal volume 12000/h = 1000 per 5m, low 0.99
    t = int(time.time()); out = []
    for i in range(168, 0, -1):
        out.append({"time": (t - i * 3600) * 1000, "low": .99, "high": 1.01, "open": 1, "close": 1, "volume": 12000})
    return out
L.GET = lambda u: hour(u)
# 1) real early start: +10% in 1h, 20x volume, still near 24h low -> alert
b = L.big_check("B-AAA_USDT", series(.10)); assert b and b["n"] == 1 and b["vx"] > 15, b
print(L.big_text(b))
# 1b) FIGHT-type: dead-flat base, last HOUR has 8x volume, +4% in the hour but last candle is red -> trigger B alerts
L.HR.clear(); L.BIGST.clear()
dead = series(.04)
for k, x in enumerate(dead):
    x["q"] = 1000.0 if k < 48 else 1000.0 * 8
dead[-1]["o"], dead[-1]["c"] = dead[-1]["c"] * 1.001, dead[-1]["c"]  # red last candle: trigger A cannot fire
bb = L.big_check("B-DDD_USDT", dead); assert bb and bb["why"] == "B", bb
L.HR.clear(); L.BIGST.clear()
# 2) no volume -> no alert
c = series(.10); c[-1]["q"] = c[-1]["q"] / 20; assert L.big_check("B-BBB_USDT", c) is None
# 3) already up 80% from the low (late) -> no first alert
L.HR.clear(); late = series(.10)
for x in late: 
    for k in ("o", "h", "l", "c"): x[k] *= 1.8
assert L.big_check("B-CCC_USDT", late) is None
# 4) continuation: after an alert, +12% more -> alert #2 even though it is far above the low; +3% more -> silent
L.BIGST["B-AAA_USDT"] = {"n": 1, "px": 1.10, "t": time.time()}
c = series(.10)
for x in c:
    for k in ("o", "h", "l", "c"): x[k] *= 1.3
b2 = L.big_check("B-AAA_USDT", c); assert b2 and b2["n"] == 2, b2
c3 = series(.10)
for x in c3:
    for k in ("o", "h", "l", "c"): x[k] *= 1.02
assert L.big_check("B-AAA_USDT", c3) is None
# settings page accepts the new numbers
assert cfg.apply({"BIG": {"big_vol_x": 10}}) == [] and cfg.BIG["big_vol_x"] == 10 and cfg.apply({"BIG": {"big_vol_x": 0}})
cfg.reset()
print("BIG-MOVE WATCH: ALL TESTS PASSED (fake data only)")


def test_fast_lane():
    import pump_live as P
    P.BIGST.clear()
    rows = [
        {"sym": "FIGHT", "px": 0.02, "c5": 4.5, "c15": 9.0, "c60": 12.0, "vx": 7.0, "up_lo": 14.0, "q1": 60000, "q24": 900000},  # moving now, near low
        {"sym": "OLD", "px": 1.0, "c5": 0.1, "c15": 0.5, "c60": 80.0, "vx": 9.0, "up_lo": 90.0, "q1": 90000, "q24": 9e6},       # already ran
        {"sym": "THIN", "px": 1.0, "c5": 6.0, "c15": 9.0, "c60": 9.0, "vx": 1.5, "up_lo": 5.0, "q1": 90000, "q24": 9e6},       # no volume
    ]
    got = P.fast_alerts(rows)
    assert [b["sym"] for b in got] == ["FIGHT"], got
    assert "FAST MOVE FIGHTUSDT" in P.fast_text(got[0])
    P.BIGST["B-FIGHT_USDT"] = {"n": 1, "px": 0.02, "t": __import__("time").time()}
    assert P.fast_alerts(rows) == []             # same price: no repeat
    rows[0].update(px=0.0225, c5=2.0)
    assert P.fast_alerts(rows)[0]["n"] == 2      # +12% since last alert: continuation
    P.BIGST.clear()
test_fast_lane(); print('fast lane ok')
