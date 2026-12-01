"""On-chain / DEX facts for a coin that is pumping. BUILT BUT SWITCHED OFF: cfg.ONCHAIN['on'] is False and nothing in the live scanner calls this file yet.
It gets connected when the AI step is added. NOTHING is saved here (no candles, no transfers): every call fetches, summarises and forgets.
  spot_summary(sym)  DexScreener, NO key, every chain: DEX volume, buys/sells, liquidity, price change of the coin's main token
  big_transfers(...) Etherscan V2 (free key) or, when that fails / has no key, Blockscout PRO (free key): the largest recent transfers of that token. EVM chains only
                     (TON Center / Helius keys can be saved in Settings, support for those chains comes later)
  facts(sym)         both together as a small dict + plain-text notes. Returns None while the switch is off. Never raises."""
import json, re, time, urllib.parse, urllib.request
import pump_config as cfg

DS = "https://api.dexscreener.com"
ES = "https://api.etherscan.io/v2/api"
BS = "https://api.blockscout.com/v2/api"  # Etherscan-compatible; key looks like proapi_...; chain given as chain_id
BS_CHAINS = {"polygon", "arbitrum", "optimism", "base"}  # BNB Chain is not on Blockscout (docs); Base is listed inconsistently, a failure just shows up in the notes
EVM = {"ethereum": 1, "bsc": 56, "base": 8453, "arbitrum": 42161, "polygon": 137, "optimism": 10, "avalanche": 43114}


def GET(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 pump-system", "Accept": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=20))


def _n(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def _key(name="etherscan"):
    try:
        import store
        return store.onchain_key(name)
    except Exception:
        return ""


def spot_summary(sym):
    """main DEX token that carries this ticker (the one with the most liquidity) + its numbers. None = not found.
    'ambiguous' = another token with the same ticker has similar liquidity (the match may be the wrong coin)."""
    sym = re.sub(r"[^A-Za-z0-9]", "", str(sym)).upper()
    sym = re.sub(r"^1000+", "", sym) or sym  # 1000PEPE (futures) -> PEPE (spot)
    if not sym:
        return None
    d = GET(DS + "/latest/dex/search?q=" + urllib.parse.quote(sym))
    toks = {}
    for p in d.get("pairs") or []:
        b = p.get("baseToken") or {}
        if str(b.get("symbol", "")).upper() == sym:
            toks.setdefault((str(p.get("chainId")), str(b.get("address"))), []).append(p)
    if not toks:
        return None
    liq = lambda ps: sum(_n((p.get("liquidity") or {}).get("usd")) for p in ps)
    ranked = sorted(toks.items(), key=lambda kv: -liq(kv[1]))
    (chain, addr), ps = ranked[0]
    total = liq(ps)
    if total < cfg.ONCHAIN["min_liq_usd"]:
        return {"found": False, "sym": sym, "reason": "DEX liquidity $%d is below the minimum" % total}
    top = max(ps, key=lambda p: _n((p.get("liquidity") or {}).get("usd")))
    vol = {k: round(sum(_n((p.get("volume") or {}).get(k)) for p in ps)) for k in ("m5", "h1", "h6", "h24")}
    tx = lambda k, s: sum(_n(((p.get("txns") or {}).get(k) or {}).get(s)) for p in ps)
    b1, s1, b24, s24 = tx("h1", "buys"), tx("h1", "sells"), tx("h24", "buys"), tx("h24", "sells")
    born = [p["pairCreatedAt"] for p in ps if p.get("pairCreatedAt")]
    return {"found": True, "sym": sym, "chain": chain, "token": addr, "price": _n(top.get("priceUsd")), "liq_usd": round(total), "fdv": _n(top.get("fdv")),
            "vol": vol, "buys_1h": int(b1), "sells_1h": int(s1), "buys_24h": int(b24), "sells_24h": int(s24), "buy_share_1h": round(100 * b1 / (b1 + s1), 1) if b1 + s1 else None,
            "chg": {k: (top.get("priceChange") or {}).get(k) for k in ("h1", "h6", "h24")},
            "age_h": round((time.time() * 1000 - min(born)) / 3600000, 1) if born else None,
            "ambiguous": len(ranked) > 1 and liq(ranked[1][1]) >= 0.5 * total}


def _sources(chain, token):
    q = {"module": "account", "action": "tokentx", "contractaddress": token, "page": 1, "offset": 100, "sort": "desc"}
    out, k = [], _key("etherscan")
    if k:
        out.append(("Etherscan", ES, dict(q, chainid=EVM[chain], apikey=k), k))
    k = _key("blockscout")
    if k and chain in BS_CHAINS:
        out.append(("Blockscout", BS, dict(q, chain_id=EVM[chain], apikey=k), k))
    return out


def big_transfers(chain, token, price, hours=None):
    """largest transfers of the token in the last `hours`. Etherscan first, Blockscout if Etherscan refuses (e.g. a chain that is paid there).
    The explorers return the newest 100 only ('capped' = the window may be shorter than asked)"""
    if chain not in EVM:
        return {"skipped": "chain '%s' is not an EVM chain, transfers need an explorer for that chain" % chain}
    srcs = _sources(chain, token)
    if not srcs:
        return {"skipped": "no Etherscan / Blockscout key saved that covers '%s' (Settings > Blockchain keys)" % chain}
    errs, res, via = [], None, ""
    for name, url, q, key in srcs:
        try:
            d = GET(url + "?" + urllib.parse.urlencode(q))
        except Exception as e:
            errs.append("%s: %s" % (name, type(e).__name__))
            continue
        r = d.get("result")
        if isinstance(r, list):
            res, via = r, name
            break
        msg = str(r or d.get("message") or "")
        if "no transactions" in msg.lower():
            res, via = [], name
            break
        errs.append("%s: %s" % (name, msg.replace(key, "***")[:100]))
    if res is None:
        return {"error": "; ".join(errs)[:220]}
    now, hrs = time.time(), hours or cfg.ONCHAIN["hours"]
    rows = []
    for t in res:
        try:
            ts = int(t["timeStamp"])
            if now - ts > hrs * 3600:
                continue
            usd = int(t["value"]) / 10 ** int(t.get("tokenDecimal") or 0) * price
        except (KeyError, TypeError, ValueError):
            continue
        rows.append({"usd": round(usd), "from": t.get("from", ""), "to": t.get("to", ""), "ago_h": round((now - ts) / 3600, 1), "tx": t.get("hash", "")})
    rows.sort(key=lambda r: -r["usd"])
    return {"n": len(rows), "total_usd": sum(r["usd"] for r in rows), "largest": rows[0] if rows else None, "via": via,
            "big": [r for r in rows if r["usd"] >= cfg.ONCHAIN["big_usd"]][:5], "capped": len(res) >= 100}


def facts(sym):
    """everything we can learn about this coin on-chain, as data + short notes. None while cfg.ONCHAIN['on'] is False. Never raises."""
    if not cfg.ONCHAIN.get("on"):
        return None
    out = {"sym": sym, "spot": None, "transfers": None, "notes": []}
    N = out["notes"]
    try:
        s = out["spot"] = spot_summary(sym)
        if not s:
            N.append("no DEX token found for this ticker (maybe only on exchanges)")
        elif not s["found"]:
            N.append(s["reason"])
        else:
            N.append("DEX (%s): liquidity $%s, volume 1h $%s / 24h $%s, 1h buys %d vs sells %d" % (s["chain"], format(s["liq_usd"], ","), format(s["vol"]["h1"], ","), format(s["vol"]["h24"], ","), s["buys_1h"], s["sells_1h"]))
            if s["ambiguous"]:
                N.append("WARNING: another token with the same ticker has similar liquidity, this may be the wrong coin")
            t = out["transfers"] = big_transfers(s["chain"], s["token"], s["price"])
            if t.get("skipped") or t.get("error"):
                N.append("transfers not checked: " + (t.get("skipped") or t["error"]))
            elif t["largest"]:
                L = t["largest"]
                N.append("%d transfers in the window (total $%s), largest $%s %.1fh ago%s" % (t["n"], format(t["total_usd"], ","), format(L["usd"], ","), L["ago_h"], " (newest 100 only)" if t["capped"] else ""))
            else:
                N.append("no transfers found in the window")
    except Exception as e:
        N.append("on-chain check failed: %s: %s" % (type(e).__name__, str(e)[:100]))
    return out
