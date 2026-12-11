import tempfile, os, time, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import renko_alerts as R, notify_tg as N, archive, candle_scan
sent = []
archive.tg_message = lambda t: sent.append(t) or {"ok": True}


def rows_from(path, step=300, t0=1_700_000_000):
    return [[t0 + i * step, p, p + .01, p - .01, p, 1e6] for i, p in enumerate(path)]


def walk(pts):  # straight-line price path through the points, steps of 1
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        s = 1 if b > a else -1
        out += list(range(a + s, b + s, s))
    return out


# --- bricks: classic renko needs a 2-brick move to reverse
br = R.bricks(rows_from(walk([10, 15, 13])), 1, 300)
assert [b["d"] for b in br][-3:] == [1, 1, -1] or br[-1]["d"] == -1, br
# --- long pattern: downtrend, reversal R, N, drop away, come back: L2, then L1, then BRK
path = walk([30, 20, 22, 20, 17, 24])
br = R.bricks(rows_from(path), 1, 300)
hits = R.find_alerts(br)
kinds = [k for _, k, _ in hits]
print([(b["d"], b["c"]) for b in br], kinds)
assert kinds == ["L2", "L1", "BRK"], kinds
# each kind once per pattern
assert len(kinds) == len(set((id(r), k) for _, k, r in hits))
# --- mirror: price * -1 gives the opposite directions
brm = R.bricks(rows_from(walk([70, 80, 78, 80, 82, 76])), 1, 300)
hm = R.find_alerts(brm)
assert [k for _, k, _ in hm] == ["L2", "L1", "BRK"] and all(brm[i]["d"] == -1 for i, _, _ in hm), hm
# --- no pattern in a straight trend
assert R.find_alerts(R.bricks(rows_from(walk([10, 40])), 1, 300)) == []
# --- trend rule
up = {"1D": 1, "4h": 1, "4hR": 1, "1hR": 1}
assert R.allowed(1, up) and not R.allowed(-1, up)
assert R.allowed(-1, dict(up, **{"1hR": -1}))
assert R.allowed(-1, {"1D": 1, "4h": -1, "4hR": 1, "1hR": 1}) and R.allowed(-1, {"1D": 1, "4h": 1, "4hR": 1, "1hR": -1})
assert not R.allowed(-1, {"1D": 1, "4h": 1, "4hR": 1, "1hR": 1})
# --- coin selection
def day(o, c, h, l): return [0, o, h, l, c, 1]
calm = [day(1, 1.01, 1.03, .99)] * 12
cands = [{"pair": "B-%s_USDT" % s, "sym": s + "USDT", "q24": q} for s, q in
         [("BTC", 9e9), ("ETH", 8e9), ("PAXG", 5e6), ("PUMPED", 5e6), ("LOWVOL", 1.2e6), ("TINY", 5e5), ("OK1", 3e6)] + [("C%d" % i, 2e6 + i) for i in range(150)]]
pumped = calm[:-1] + [day(1, 1.25, 1.3, 1)]
daily = lambda p: pumped if "PUMPED" in p else calm
sel = R.pick_coins(cands, daily)
names = [c["sym"] for c in sel]
assert len(sel) == 100 and not {"BTCUSDT", "ETHUSDT", "PAXGUSDT", "PUMPEDUSDT", "TINYUSDT"} & set(names)
# --- scan_coin end to end with fake candles (fresh bricks only) + dedupe + cap 100
now = int(time.time()); step = 300
n = 400
t0 = (now // step) * step - n * step
pp = walk([300, 200, 202, 200, 197, 204])
pp = [pp[0]] * (n - len(pp)) + pp
fake = [[t0 + i * step, p, p + .01, p - .01, p, 1e6] for i, p in enumerate(pp)]
R.candles = lambda pair, m, days, ttl: fake if m == 5 else (fake[::3] if m == 15 else fake)
R.brick_size = lambda pair, tf, rows: 1.0
R.trend = lambda pair: {"1D": 1, "4h": 1, "4hR": 1, "1hR": 1}
seen = {}
c = {"sym": "XUSDT", "pair": "B-X_USDT"}
a1 = R.scan_coin(c, seen)
a2 = R.scan_coin(c, seen)
print(len(a1), len(a2))
assert a2 == []                                   # same pattern never alerts twice
assert all(x["d"] == 1 for x in a1)               # trend up: only long allowed
for x in a1:
    assert "SL" not in R.text(x) and "target" not in R.text(x).lower()
# send path: renko cap and switch
sent.clear()
for i in range(130): N.send("renko", "z")
assert len(sent) == 100
N.set_pref("renko", False)
assert R.scan_once(coins=[]) == (0, 0)
print("RENKO OK")
