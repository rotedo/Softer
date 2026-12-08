"""per-script favourite coins on fake data (no network). Run: python3 test_script_coins.py"""
import os, sys, tempfile
TMP = tempfile.mkdtemp()
os.environ.update(DB_PATH=os.path.join(TMP, "orderflow.db"), APP_DB=os.path.join(TMP, "app.db"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import screener as S, store, archive

assert S._coins("pepe, WIF  B-DOGE_USDT;SHIBUSDT pepe") == ["PEPEUSDT", "WIFUSDT", "DOGEUSDT", "SHIBUSDT"]
assert S._coins("") == [] and S._coins(None) == [] and S._coins(["btc", "BTCUSDT"]) == ["BTCUSDT"]

# fake candles: every coin gives a long signal on the last closed candle
CALLED = []
def fake_bundle(sym, tf, n):
    CALLED.append(sym)
    return {"candles": [{"t": i * 900, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1} for i in range(60)]}
S.a.bundle = fake_bundle
S.a.tier1 = lambda: [{"sym": "AAAUSDT"}, {"sym": "BBBUSDT"}]
S.a.tiers = S.a.tier1
import market_live
market_live.view = lambda: {"rows": [{"sym": "AAA", "q24": 5e6}, {"sym": "BIG", "q24": 9e6}, {"sym": "TINY", "q24": 1e4}]}  # wide universe = tier 1 + coins with $1M+ daily volume
S.bt.run_code = lambda code, cs, f: [0] * (len(cs) - 2) + [1, 0]
S.bt.features = lambda cs: {}
archive.tg_message = lambda m: {"ok": True}
store.scripts_set([{"id": 1, "name": "T", "tf": "15m", "on": True, "uni": "", "code": "x"}])
S.PRESETS.clear(); store.kv_set("presets_renko_v1", True); store.kv_set("presets_unlock_v1", True)

S.run_once(); assert sorted(set(CALLED)) == ["AAAUSDT", "BBBUSDT", "BIGUSDT"], "no coins added -> all liquid coins (tier 1 + $1M volume, not the tiny one)"
CALLED.clear(); S.SENT.clear()
sc = S.scripts(); sc[0]["coins"] = S._coins("pepe, wif"); store.scripts_set(sc)
S.run_once(); assert sorted(set(CALLED)) == ["PEPEUSDT", "WIFUSDT"], CALLED
# toggling ON/OFF from the app posts the whole script back: the coins must survive
S.save_script({**S.scripts()[0], "on": False, "code": "def signals(c, f):\n    return [0] * len(c)\n"})
assert S.scripts()[0]["coins"] == ["PEPEUSDT", "WIFUSDT"] and not S.scripts()[0]["on"]
S.save_script({**S.scripts()[0], "coins": ""}); assert S.scripts()[0]["coins"] == [], "cleared -> all coins again"
print("SCRIPT COINS: ALL TESTS PASSED (fake data only)")
