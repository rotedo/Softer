"""ON-CHAIN module on FAKE data (no network). Run:  python3 test_onchain.py
Proves: only the AI step (ai_gate.py) calls it and the switch cfg.ONCHAIN['on'] works, picks the real token among same-ticker fakes, reads DEX numbers, reads big transfers
(Etherscan first, Blockscout as fallback), skips cleanly without a key / on chains no saved key covers, never raises, never leaks a key, and the keys are validated and stored."""
import glob, os, sys, tempfile, time
from datetime import datetime, timezone
TMP = tempfile.mkdtemp()
os.environ.update(DB_PATH=os.path.join(TMP, "orderflow.db"), APP_DB=os.path.join(TMP, "app.db"), PUMP_DATA_DIR=os.path.join(TMP, "pump_data"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import onchain as O, pump_config as cfg, store

def pair(sym, addr, liq, chain="ethereum", h1=(120, 40), h24=(900, 700), px="2.0"):
    return {"chainId": chain, "pairAddress": "0xp" + addr, "baseToken": {"address": addr, "name": sym, "symbol": sym}, "priceUsd": px, "fdv": 5_000_000, "pairCreatedAt": int((time.time() - 7200) * 1000),
            "liquidity": {"usd": liq}, "volume": {"m5": 1000, "h1": 20000, "h6": 90000, "h24": 400000}, "priceChange": {"h1": 12.5, "h6": 30, "h24": 80},
            "txns": {"h1": {"buys": h1[0], "sells": h1[1]}, "h24": {"buys": h24[0], "sells": h24[1]}}}
ASKED = []
def ds(pairs):
    def get(url):
        ASKED.append(url)
        if "dexscreener" in url:
            return {"pairs": pairs}
        raise AssertionError("unexpected url " + url)
    return get

# 0) the switch works, and ONLY the AI step (ai_gate.py) uses this module (the scanner itself never does)
assert cfg.ONCHAIN["on"] is True, "default: on (the AI step needs it; without an AI key nothing calls it)"
cfg.ONCHAIN["on"] = False
assert O.facts("AAA") is None, "switched off = no facts, no network"
for f in glob.glob(os.path.join(HERE, "*.py")):
    n = os.path.basename(f)
    if n in ("onchain.py", "ai_gate.py", "chain_scan.py", "pump_research.py", "api.py", "app_tools.py") or n.startswith("test_"):
        continue
    src = open(f, encoding="utf-8").read()
    assert "import onchain" not in src and "onchain.facts" not in src and "from onchain" not in src, n + " uses the on-chain module (only ai_gate.py may)"
assert cfg.apply({"ONCHAIN": {"hours": 0}}), "hours 0 is refused"
assert cfg.apply({"ONCHAIN": {"on": True, "big_usd": "1000"}}) == [] and cfg.ONCHAIN["on"] is True and cfg.ONCHAIN["big_usd"] == 1000
cfg.ONCHAIN["on"] = False
cfg.reset()
assert cfg.ONCHAIN["on"] is True and cfg.ONCHAIN["big_usd"] == 50000, "reset brings back the defaults"

# 1) the real token wins over a thin fake with the same ticker; pairs of the same token are summed
O.GET = ds([pair("AAA", "0xfake", 30000), pair("AAA", "0xreal", 300000), pair("AAA", "0xreal", 200000), pair("AAAB", "0xother", 9e9)])
s = O.spot_summary("AAA")
assert s["found"] and s["token"] == "0xreal" and s["chain"] == "ethereum" and s["liq_usd"] == 500000 and s["ambiguous"] is False, s
assert s["vol"]["h1"] == 40000 and s["buys_1h"] == 240 and s["sells_1h"] == 80 and s["buy_share_1h"] == 75.0 and s["chg"]["h1"] == 12.5 and 1.9 < s["age_h"] < 2.1, s

# 1b) a fake token with billions of 'liquidity' (more than its own market cap) never wins; if only such tokens exist the coin is "not found"; one-letter tickers are not searched
fake = pair("AAA", "0xscam", 3e9); fake["fdv"] = 1e6
O.GET = ds([fake, pair("AAA", "0xreal", 300000)])
assert O.spot_summary("AAA")["token"] == "0xreal"
O.GET = ds([fake])
r = O.spot_summary("AAA")
assert r["found"] is False and "suspicious" in r["reason"], r
O.GET = lambda url: (_ for _ in ()).throw(AssertionError("must not search"))
assert O.spot_summary("A") is None

# 2) a second token with similar liquidity = ambiguous warning; too thin = not found; unknown ticker = None
O.GET = ds([pair("AAA", "0xa", 400000), pair("AAA", "0xb", 300000)])
assert O.spot_summary("AAA")["ambiguous"] is True
O.GET = ds([pair("AAA", "0xa", 5000)])
t = O.spot_summary("AAA")
assert t["found"] is False and "below the minimum" in t["reason"]
O.GET = ds([pair("ZZZ", "0xa", 9e6)])
assert O.spot_summary("AAA") is None and O.spot_summary("!!") is None

# 3) futures name 1000PEPE is searched as PEPE
ASKED.clear()
O.GET = ds([pair("PEPE", "0xp", 1e6)])
assert O.spot_summary("1000PEPE")["found"] and ASKED[-1].endswith("q=PEPE"), ASKED

# 4) big transfers (Etherscan): key needed, EVM only, old rows ignored, USD = amount x price, key never leaks
now = int(time.time())
def tx(value, hours_ago, dec="18"):
    return {"timeStamp": str(now - int(hours_ago * 3600)), "value": str(value), "tokenDecimal": dec, "from": "0xfrom", "to": "0xto", "hash": "0xh%d" % value}
assert "no Etherscan / Blockscout key" in O.big_transfers("ethereum", "0xreal", 2.0)["skipped"]
assert "not an EVM" in O.big_transfers("solana", "So1", 2.0)["skipped"]
for bad in ("short", "has space and !!! symbols 123456789", ""):
    if bad:
        try:
            store.onchain_save({"etherscan": bad}); assert False, "bad key accepted"
        except ValueError:
            pass
KEY = "ABCDEFGHIJKLMNOPQRSTUVWXYZ012345AB"
store.onchain_save({"etherscan": KEY})
g = store.onchain_get()
it = {i["name"]: i for i in g["items"]}
assert list(it) == ["etherscan", "blockscout", "toncenter", "helius"], list(it)
assert it["etherscan"]["has"] and not it["blockscout"]["has"] and KEY not in str(g), g
assert all(i["where"] and i["chains"] and i["label"] for i in g["items"]), "every key says where to get it and which chains it covers"
assert [it[n]["used"] for n in it] == [True, True, False, False], "TON / Solana keys are only stored for now"
def es(result, status="1"):
    def get(url):
        assert KEY in url and "action=tokentx" in url and "chainid=1" in url and "contractaddress=0xreal" in url, url
        return {"status": status, "message": "OK", "result": result}
    return get
O.GET = es([tx(30000 * 10**18, 1), tx(1000 * 10**18, 2), tx(99999 * 10**18, 30), tx(10**18 * 5, 3)])
r = O.big_transfers("ethereum", "0xreal", 2.0)
assert r["n"] == 3 and r["largest"]["usd"] == 60000 and [b["usd"] for b in r["big"]] == [60000] and r["capped"] is False and r["total_usd"] == 62010, r
assert r["largest"]["ago_h"] == 1.0
O.GET = es("Max rate limit reached " + KEY, "0")
e = O.big_transfers("ethereum", "0xreal", 2.0)
assert "error" in e and KEY not in str(e), e
O.GET = es("No transactions found", "0")
assert O.big_transfers("ethereum", "0xreal", 2.0)["n"] == 0

# 4b) Blockscout: used when Etherscan refuses, covers only the chains it lists, never leaks its key; TON / Solana keys are stored, not used yet
BKEY = "proapi_ABCDEFGHIJKLMNOPQRST12"
store.onchain_save({"blockscout": BKEY, "toncenter": "TONKEY1234567890ABCDEF", "helius": "helius-key-1234567890abcd"})
assert store.onchain_key("toncenter") == "TONKEY1234567890ABCDEF" and store.onchain_key("etherscan") == KEY
CALLS = []
def two(etherscan_result):
    def get(url):
        CALLS.append("E" if "etherscan" in url else "B")
        if "etherscan" in url:
            return {"status": "0", "message": "NOTOK", "result": etherscan_result} if not isinstance(etherscan_result, list) else {"status": "1", "result": etherscan_result}
        assert BKEY in url and "chain_id=137" in url and "action=tokentx" in url, url
        return {"status": "1", "message": "OK", "result": [tx(40000 * 10**18, 2)]}
    return get
O.GET = two("Free API access is not supported for this chain. Please upgrade " + KEY)
r = O.big_transfers("polygon", "0xreal", 2.0)
assert r["via"] == "Blockscout" and r["largest"]["usd"] == 80000 and CALLS == ["E", "B"], (r, CALLS)
CALLS.clear(); O.GET = two([tx(10**18, 1)])
r = O.big_transfers("polygon", "0xreal", 2.0)
assert r["via"] == "Etherscan" and CALLS == ["E"], "Blockscout is not called when Etherscan answers"
CALLS.clear(); O.GET = two("Free API access is not supported for this chain")
e = O.big_transfers("bsc", "0xreal", 2.0)  # BNB Chain: Blockscout does not cover it, only Etherscan is tried
assert "error" in e and CALLS == ["E"] and KEY not in str(e) and BKEY not in str(e), (e, CALLS)
store.onchain_save({"clear": "etherscan"})
assert "no Etherscan / Blockscout key" in O.big_transfers("bsc", "0xreal", 2.0)["skipped"]
assert O.big_transfers("polygon", "0xreal", 2.0)["via"] == "Blockscout", "Blockscout alone is enough for its chains"
for bad in ("x", "bad key with spaces 12345678"):
    try:
        store.onchain_save({"blockscout": bad}); assert False, "bad key accepted"
    except ValueError:
        pass
store.onchain_save({"etherscan": KEY, "clear": "blockscout"})
assert not {i["name"]: i for i in store.onchain_get()["items"]}["blockscout"]["has"], "one key can be removed on its own"

# 4c) GeckoTerminal DEX trades (no key, any chain): buys vs sells, biggest trade, busiest wallet, old / anomalous rows ignored
def gt_row(kind, usd, hours_ago, wallet="0xwhale1234567890abcd", anomalous=False):
    ts = datetime.fromtimestamp(now - hours_ago * 3600, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"attributes": {"kind": kind, "volume_in_usd": str(usd), "block_timestamp": ts, "tx_from_address": wallet, "tx_hash": "0xt%d" % usd, "is_anomalous": anomalous}}
def gt(rows):
    def get(url):
        assert "geckoterminal" in url and "/networks/bsc/pools/0xppool/trades" in url, url
        return {"data": rows}
    return get
O.GET = gt([gt_row("buy", 80000, 1), gt_row("buy", 2000, 2, "0xsmall0000000000000000"), gt_row("sell", 5000, 3, "0xother0000000000000000"), gt_row("buy", 9e6, 2, anomalous=True), gt_row("sell", 9e6, 40)])
r = O.dex_trades("bsc", "0xppool")
assert r["buys"] == 2 and r["sells"] == 1 and r["buy_usd"] == 82000 and r["sell_usd"] == 5000 and r["net_usd"] == 77000 and r["capped"] is False, r
assert r["largest"]["usd"] == 80000 and r["largest"]["ago_h"] == 1.0 and [b["usd"] for b in r["big"]] == [80000], r
assert r["top_wallet"]["wallet"].startswith("0xwhale") and r["top_wallet"]["share"] == 92.0, r
assert "skipped" in O.dex_trades("unknownchain", "0xp") and "skipped" in O.dex_trades("bsc", None)
O.GET = lambda url: {"oops": 1}
assert "error" in O.dex_trades("bsc", "0xppool")
O.GET = gt([gt_row("buy", 1000, 1)] * 300)
assert O.dex_trades("bsc", "0xppool")["capped"] is True
O.GET = gt([])
assert O.dex_trades("bsc", "0xppool")["n"] == 0

# 5) facts(): all parts together, notes in plain words, each step fails on its own, and it NEVER raises
cfg.ONCHAIN["on"] = True
def both(url):
    if "geckoterminal" in url:
        return {"data": [gt_row("buy", 80000, 1), gt_row("sell", 5000, 3)]}
    return ds([pair("AAA", "0xreal", 500000)])(url) if "dexscreener" in url else es([tx(30000 * 10**18, 1)])(url)
O.GET = both
f = O.facts("AAA")
assert f["spot"]["found"] and f["transfers"]["largest"]["usd"] == 60000 and any("largest $60,000" in n for n in f["notes"]), f["notes"]
assert f["trades"]["buys"] == 1 and any("DEX trades" in n and "net +$75,000" in n for n in f["notes"]) and any("largest trade: buy $80,000" in n for n in f["notes"]), f["notes"]
def gt_down(url):
    if "geckoterminal" in url:
        raise OSError("gt down")
    return both(url)
O.GET = gt_down
f = O.facts("AAA")
assert any("DEX trades check failed" in n for n in f["notes"]) and f["transfers"]["largest"]["usd"] == 60000, "a failing GeckoTerminal does not hide the transfers"
O.GET = both
store.onchain_save({"clear": True})
f = O.facts("AAA")
assert any("transfers not checked" in n for n in f["notes"]) and f["spot"]["found"]
def boom(url):
    raise OSError("network down")
O.GET = boom
f = O.facts("AAA")
assert f["spot"] is None and any("failed" in n for n in f["notes"]), f
cfg.ONCHAIN["on"] = False
assert O.facts("AAA") is None
print("ON-CHAIN MODULE: ALL TESTS PASSED (fake data only)")
