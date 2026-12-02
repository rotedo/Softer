"""Token-unlock script + CoinDCX-only candles + multi-timeframe scripts. Fake data only, no network."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DB_PATH", "/tmp/test_unlock.db")
import aggregator as a, backtester as bt, screener as S

def cs_from(closes, t0=0):
    out, prev = [], closes[0]
    for i, c in enumerate(closes):
        o = prev
        out.append({"t": t0 + i * 300000, "o": o, "h": max(o, c), "l": min(o, c), "c": c, "v": 1.0})
        prev = c
    return out

def sig(closes):
    cs = cs_from(closes)
    return bt.run_code(S.UNLOCK_CODE, cs, bt.features(cs))

flat = [100.0] * 30
# pump: +3% then +3% again (6% inside two candles) -> one LONG, not repeated on the next candle
r = sig(flat + [103.0, 106.1, 106.5, 106.6])
assert r.count(1) == 1 and r.count(-1) == 0, r
# small pump (+4%) -> nothing
assert not any(sig(flat + [102.0, 104.0, 104.0])), "4% must not alert"
# dump -11% in two candles -> one SHORT; -9% -> nothing
r = sig(flat + [95.0, 89.0, 89.0, 89.0]); assert r.count(-1) == 1 and r.count(1) == 0, r
assert not any(sig(flat + [95.5, 91.0, 91.0])), "9% dump must not alert"
# slow drift +6% over 5 candles -> nothing (not inside 10 minutes)
assert not any(sig(flat + [101.2, 102.4, 103.6, 104.8, 106.0, 106.0])), "slow drift must not alert"
print("unlock script OK")

# CoinDCX only: aggregator must never call Binance; 10m is built from 5m
calls = []
def fake_rows(base, code, step_s, n):
    calls.append((base, code))
    t0 = int(time.time()) // 300 * 300 - 40 * 300
    return [{"t": (t0 + i * 300) * 1000, "o": 1.0, "h": 1.1, "l": 0.9, "c": 1.0, "v": 2.0} for i in range(40)]
a._dcx_rows = fake_rows
a._RC.clear()
assert len(a.rest_candles("ZROUSDT", "5m", 30)) == 30 and calls[-1] == ("ZRO", "5")
c10 = a.rest_candles("ZROUSDT", "10m", 15)
assert calls[-1] == ("ZRO", "5") and 15 >= len(c10) >= 10 and c10[1]["v"] == 4.0, (calls, len(c10))
assert a.rest_candles("ZRO-1", "5m", 10) == [] and a.rest_candles("ZROUSDT", "7m", 10) == []
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aggregator.py")).read()
assert "fapi.binance.com" not in src, "aggregator still talks to Binance"
print("coindcx-only candles OK")

# timeframes list
assert S._tfs("5m, 15m  1H;5m xx") == ["5m", "15m", "1H"] and S._tfs("") == []
print("multi timeframe parse OK")

# run_once: one script, two timeframes, two coins -> alerts per (coin, tf), no repeats
sent = []
S.archive.tg_message = lambda m: (sent.append(m) or {"ok": True})
S.store.kv_set = lambda *a_, **k: None
S.store.kv_get = lambda *a_, **k: ([] if a_ and a_[0] == "alerts" else None)
S.scripts = lambda: [{"id": 9, "name": "T", "tf": "5m, 15m", "on": True, "uni": "", "coins": ["ZROUSDT", "NOPEUSDT"], "code": S.UNLOCK_CODE}]
S.universe = lambda: []
pump = cs_from([100.0] * 45 + [103.0, 106.1, 106.5])  # the last candle is the one still forming
S.a.bundle = lambda sym, tf, n: {"candles": pump if sym == "ZROUSDT" else []}
al = S.run_once(); err = S.LAST["error"]; al2 = S.run_once()
assert len(al) == 2 and {x["tf"] for x in al} == {"5m", "15m"} and not al2, (al, al2)
assert "NOPEUSDT" in err, err
print("run_once multi-tf OK:", sent[0])
print("ALL UNLOCK TESTS PASSED (fake data only)")
