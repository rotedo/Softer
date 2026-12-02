import onchain, llm
onchain.facts = lambda sym, force=False: {"notes": ["DEX (base): liquidity $1"], "transfers": {"big": [{"usd": 90000, "from": "0xaa..11", "to": "0xbin..", "ago_h": 2}]}, "trades": {"big": [{"kind": "sell", "usd": 60000, "wallet": "0xcc", "ago_h": 1}]}}
seen = {}
llm.complete = lambda keys, sysm, text, **k: seen.update(t=text) or "ok answer"
r = onchain.ai_wallets("pepe", [{"key": "x"}])
assert r["ai"] == "ok answer" and "0xaa..11 -> 0xbin.." in seen["t"] and "sell" in seen["t"], r
onchain.facts = lambda sym, force=False: {"notes": []}
assert onchain.ai_wallets("pepe", [])["ai"] == ""
print("AI WALLETS OK")
