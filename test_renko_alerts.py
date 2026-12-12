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

# --- EARLY signals: alert on the brick that forms the entry
def _walk(pts):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        s = 1 if b > a else -1
        out += list(range(a + s, b + s, s))
    return out
def _br(pts):
    rr = [[1_700_000_000 + i * 300, p, p + .01, p - .01, p, 1e6] for i, p in enumerate(_walk(pts))]
    return R.bricks(rr, 1, 300)
# downtrend 30->20, pullback to 23, then falls again: PB short must fire on the FIRST brick that crosses back below the 6 EMA
b = _br([30, 20, 23, 21])
print("PB bricks", [x["d"] for x in b][-8:], [(e["kind"], e["d"], e["sl"]) for e in R.early_signals(b, 1)])
pb = [e for e in R.early_signals(b, 1) if e["kind"] == "PB"]
assert pb and pb[0]["d"] == -1 and pb[0]["sl"] >= 23, pb
# the same pattern one brick EARLIER (still pulling back, no cross yet) gives no PB
b0 = _br([30, 20, 23])
assert not [e for e in R.early_signals(b0, 1) if e["kind"] == "PB"]
# REV: first brick against a run of >= 3 bricks = alert at the bottom (long), SL under that brick
b = _br([30, 20, 22])
rev = [e for e in R.early_signals(b, 1) if e["kind"] == "REV"]
print("REV", [x["d"] for x in b][-4:], rev)
assert rev and rev[0]["d"] == 1 and rev[0]["sl"] == 20, rev
# mirror: uptrend, top reversal = SHORT
b = _br([10, 20, 18])
rev = [e for e in R.early_signals(b, 1) if e["kind"] == "REV"]
assert rev and rev[0]["d"] == -1
# a straight run alone is not a signal
assert R.early_signals(_br([10, 25]), 1) == []
# late kinds are off, text carries price and SL
assert R.LATE_KINDS_ON is False and R.LOOP_S <= 90 and R.EMA_N == 6
t = R.text({"sym": "XUSDT", "tf": "5m", "d": -1, "kind": "PB", "t": 1_700_000_000, "tr": {"1D": -1, "4h": -1, "4hR": -1, "1hR": -1}, "px": 24.5, "sl": 25.0, "risk": 2.0})
assert "SHORT" in t and "SL 25.00" in t and "6 EMA" in t, t
print("EARLY RENKO OK")
