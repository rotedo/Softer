import tempfile, os, time, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import entry_scan as E, renko_alerts as R, notify_tg as N, archive
sent = []
archive.tg_message = lambda t: sent.append(t) or {"ok": True}

def walk(pts):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        s = 1 if b > a else -1
        out += list(range(a + s, b + s, s))
    return out


# --- indicators
assert abs(E.ema([1.0] * 300, 200) - 1.0) < 1e-9 and E.ema([1.0] * 10, 200) is None
up = [100 + i for i in range(60)]
assert E.rsi(up) == 100.0 and E.rsi(up[::-1]) < 1
r = E.rsi([100 + (i % 2) for i in range(60)])
assert 40 < r < 60, r

# --- renko entry: run of 4 up bricks, 2 down, then an up brick = LONG; mirror = SHORT
def mk(ds, c0=100):
    out, c = [], c0
    for d in ds:
        out.append({"d": d, "c": c, "t": 1000 + len(out)}); c += d
    return out
s = E.entry_signal(mk([1, 1, 1, 1, -1, -1, 1]))
assert s and s["d"] == 1 and s["run"] == 4 and s["pull"] == 2, s
assert E.entry_signal(mk([1, 1, -1, -1, 1])) is None            # run too short
assert E.entry_signal(mk([1, 1, 1, 1, 1])) is None              # no pullback
assert E.entry_signal(mk([1, 1, 1, -1, -1, -1, -1, 1])) is None  # pullback too deep
sm = E.entry_signal(mk([-1, -1, -1, -1, 1, -1]))
assert sm and sm["d"] == -1 and sm["pull"] == 1, sm
sl, risk = E.levels({"d": 1, "lo_c": 10, "hi_c": 11}, 2.0, 24.0)
assert sl == 20.0 and abs(risk - 20.0) < 1e-9
sl, risk = E.levels({"d": -1, "lo_c": 10, "hi_c": 11}, 2.0, 22.0)
assert sl == 24.0

# --- full evaluate on fake candles (choppy uptrend on 4h/1d, 1h: run of 6 up bricks, 2 down, 1 up)
NOW = int(time.time()) // 3600 * 3600 - 3600
def rows(path, step):
    n = len(path); t0 = NOW - (n - 1) * step
    return [[t0 + i * step, p, p + .01, p - .01, p, 5e6] for i, p in enumerate(path)]
c4 = rows([100 + i * 0.12 + (1.5 if i % 2 else -1.5) for i in range(260)], 14400)
btc = rows([100 + i * 0.01 for i in range(260)], 14400)
H1 = rows([float(x) for x in walk([100, 101] * 30 + [100, 106, 103, 105])], 3600)
D1 = rows([100 + i * 0.5 + (2 if i % 2 else -2) for i in range(60)], 86400)
R.candles = lambda pair, m, days, ttl: btc if pair == "B-BTC_USDT" else {240: c4, 60: H1, 1440: D1}[m]
R.brick_size = lambda pair, tf, r: 1.0
a = E.evaluate({"pair": "B-TEST_USDT", "sym": "TESTUSDT"}, btc)
assert a and a["d"] == 1 and a["tgt"] == 12.0 and a["sl"] == 103.0 and a["rr"] > 1.5, a
assert "LONG" in E.text(a) and "117.60" in E.text(a)
# price BELOW the 4h EMA200 = no long even with the same 1h pattern
c4_dn = rows([200 - i * 0.12 + (1.5 if i % 2 else -1.5) for i in range(260)], 14400)
R.candles = lambda pair, m, days, ttl: btc if pair == "B-BTC_USDT" else {240: c4_dn, 60: H1, 1440: D1}[m]
assert E.evaluate({"pair": "B-TEST_USDT", "sym": "TESTUSDT"}, btc) is None
# too-wide stop (>8%) is rejected
R.candles = lambda pair, m, days, ttl: btc if pair == "B-BTC_USDT" else {240: c4, 60: H1, 1440: D1}[m]
R.brick_size = lambda pair, tf, r: 5.0
assert E.evaluate({"pair": "B-TEST_USDT", "sym": "TESTUSDT"}, btc) is None
# scan_once: one alert per brick, switch respected
fake = {"sym": "TESTUSDT", "pair": "B-TEST_USDT", "d": 1, "px": 100.0, "sl": 95.0, "risk": 5.0, "tgt": 12.0, "tp": 112.0, "rr": 2.4, "pts": 0, "why": [],
        "e200": 90.0, "rsi": (55, 60, 62), "run": 4, "pull": 2, "t": int(time.time())}
E.evaluate = lambda c, b: dict(fake, t=int(time.time()))
n, k, found = E.scan_once([{"pair": "B-TEST_USDT", "sym": "TESTUSDT", "q24": 5e6}], btc)
assert (n, k, len(found)) == (1, 1, 1) and "ENTRY" in sent[-1] and "LONG" in sent[-1] and "112" in sent[-1], sent
# same brick again: no second alert
assert E.scan_once([{"pair": "B-TEST_USDT", "sym": "TESTUSDT", "q24": 5e6}], btc)[0] == 0
# switch OFF is respected
N.set_pref("entry", False)
E.evaluate = lambda c, b: dict(fake, t=int(time.time()) + 5)
assert E.scan_once([{"pair": "B-TEST_USDT", "sym": "TESTUSDT", "q24": 5e6}], btc)[0] == 0
assert any(x["kind"] == "entry" and not x["on"] for x in N.listing())
# target rule: weak = 12, strong = 20
assert E.MIN_TARGET == 12.0 and E.STRONG_TARGET == 20.0
print("test_entry_scan OK")
