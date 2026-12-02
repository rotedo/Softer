"""On-chain / DEX facts for a coin that is pumping. Used ONLY by the AI step (ai_gate.py), which runs only when an AI key is saved; cfg.ONCHAIN['on'] is the switch.
NOTHING is saved here (no candles, no trades, no transfers): every call fetches, summarises and forgets.
  spot_summary(sym)  DexScreener, NO key, every chain: DEX volume, buys/sells, liquidity, price change of the coin's main token (+ its main pool)
  dex_trades(...)    GeckoTerminal, NO key, every chain (BNB, Solana, TON, ...): buys vs sells and the biggest trades / wallets of the main pool (newest 300 trades of 24h)
  big_transfers(...) Etherscan V2 (free key) or, when that fails / has no key, Blockscout PRO (free key): the largest recent token transfers. EVM chains only
  facts(sym)         all together as a small dict + plain-text notes. Returns None while the switch is off. Never raises."""
import json, re, time, urllib.parse, urllib.request
from datetime import datetime, timezone
import pump_config as cfg

DS = "https://api.dexscreener.com"
GT = "https://api.geckoterminal.com/api/v2"  # keyless public API (about 10 calls/min per IP: one call per alert is far below that)
GT_NET = {"ethereum": "eth", "bsc": "bsc", "base": "base", "solana": "solana", "ton": "ton", "arbitrum": "arbitrum", "polygon": "polygon_pos", "optimism": "optimism", "avalanche": "avax"}  # DexScreener chainId -> GeckoTerminal network id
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
    if len(sym) < 2:  # DexScreener refuses one-letter searches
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
    # real data showed fake tokens with 'liquidity' of billions (more than their own market cap): those are dropped, the rest is ranked by 24h volume (hard to fake), then liquidity
    vol24 = lambda ps: sum(_n((p.get("volume") or {}).get("h24")) for p in ps)
    sane = lambda ps: not (max(_n(p.get("fdv")) for p in ps) > 0 and liq(ps) > max(_n(p.get("fdv")) for p in ps))
    good = {k: v for k, v in toks.items() if sane(v)}
    if not good:
        return {"found": False, "sym": sym, "reason": "only suspicious tokens with this ticker (liquidity above their market cap), probably fake or wrapped copies"}
    ranked = sorted(good.items(), key=lambda kv: (-vol24(kv[1]), -liq(kv[1])))
    (chain, addr), ps = ranked[0]
    total = liq(ps)
    if total < cfg.ONCHAIN["min_liq_usd"]:
        return {"found": False, "sym": sym, "reason": "DEX liquidity $%d is below the minimum" % total}
    top = max(ps, key=lambda p: _n((p.get("liquidity") or {}).get("usd")))
    vol = {k: round(sum(_n((p.get("volume") or {}).get(k)) for p in ps)) for k in ("m5", "h1", "h6", "h24")}
    tx = lambda k, s: sum(_n(((p.get("txns") or {}).get(k) or {}).get(s)) for p in ps)
    b1, s1, b24, s24 = tx("h1", "buys"), tx("h1", "sells"), tx("h24", "buys"), tx("h24", "sells")
    born = [p["pairCreatedAt"] for p in ps if p.get("pairCreatedAt")]
    return {"found": True, "sym": sym, "chain": chain, "token": addr, "pair": top.get("pairAddress"), "price": _n(top.get("priceUsd")), "liq_usd": round(total), "fdv": _n(top.get("fdv")),
            "vol": vol, "buys_1h": int(b1), "sells_1h": int(s1), "buys_24h": int(b24), "sells_24h": int(s24), "buy_share_1h": round(100 * b1 / (b1 + s1), 1) if b1 + s1 else None,
            "chg": {k: (top.get("priceChange") or {}).get(k) for k in ("h1", "h6", "h24")},
            "age_h": round((time.time() * 1000 - min(born)) / 3600000, 1) if born else None,
            "ambiguous": len(ranked) > 1 and (vol24(ranked[1][1]) >= 0.5 * vol24(ps) and liq(ranked[1][1]) >= 0.5 * total)}


def _ts(s):
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()


def dex_trades(chain, pair, hours=None):
    """who is buying / selling on the coin's main DEX pool, any chain, no key. GeckoTerminal returns the newest 300 trades of the last 24h ('capped' = the window may be shorter).
    top_wallet = the single wallet with the most volume and its share of all volume (a few wallets doing most of the volume = a warning sign)."""
    net = GT_NET.get(chain)
    if not net:
        return {"skipped": "no GeckoTerminal network known for chain '%s'" % chain}
    if not pair:
        return {"skipped": "no pool address"}
    d = GET("%s/networks/%s/pools/%s/trades" % (GT, net, urllib.parse.quote(str(pair), safe="")))
    rows = d.get("data")
    if not isinstance(rows, list):
        return {"error": "unexpected answer from GeckoTerminal"}
    now, hrs = time.time(), hours or cfg.ONCHAIN["hours"]
    t, wal, big = {"buy": [0, 0.0], "sell": [0, 0.0]}, {}, []
    for r in rows:
        a = (r or {}).get("attributes") or {}
        k = a.get("kind")
        try:
            if a.get("is_anomalous") or k not in t:
                continue
            ts, usd = _ts(a["block_timestamp"]), float(a.get("volume_in_usd") or 0)
        except (KeyError, TypeError, ValueError):
            continue
        if now - ts > hrs * 3600:
            continue
        t[k][0] += 1
        t[k][1] += usd
        w = str(a.get("tx_from_address") or "")
        wal[w] = wal.get(w, 0.0) + usd
        big.append({"kind": k, "usd": round(usd), "wallet": w, "ago_h": round((now - ts) / 3600, 1), "tx": a.get("tx_hash", "")})
    big.sort(key=lambda r: -r["usd"])
    total = t["buy"][1] + t["sell"][1]
    tw = max(wal.items(), key=lambda kv: kv[1]) if wal else None
    return {"n": t["buy"][0] + t["sell"][0], "buys": t["buy"][0], "sells": t["sell"][0], "buy_usd": round(t["buy"][1]), "sell_usd": round(t["sell"][1]), "net_usd": round(t["buy"][1] - t["sell"][1]),
            "largest": big[0] if big else None, "big": [r for r in big if r["usd"] >= cfg.ONCHAIN["big_usd"]][:5],
            "top_wallet": {"wallet": tw[0], "usd": round(tw[1]), "share": round(100 * tw[1] / total, 1)} if tw and total > 0 else None, "capped": len(rows) >= 300}


def _short(w):
    return (w[:6] + "…" + w[-4:]) if len(w) > 12 else (w or "?")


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


def facts(sym, force=False):
    """everything we can learn about this coin on-chain, as data + short notes. None while cfg.ONCHAIN['on'] is False. Never raises."""
    if not force and not cfg.ONCHAIN.get("on"):
        return None
    out = {"sym": sym, "spot": None, "trades": None, "transfers": None, "notes": []}
    N = out["notes"]
    fmt = lambda v: format(v, ",")
    try:
        s = out["spot"] = spot_summary(sym)
    except Exception as e:
        N.append("on-chain check failed: %s: %s" % (type(e).__name__, str(e)[:100]))
        return out
    if not s:
        N.append("no DEX token found for this ticker (maybe only on exchanges)")
        return out
    if not s["found"]:
        N.append(s["reason"])
        return out
    N.append("DEX (%s): liquidity $%s, volume 1h $%s / 24h $%s, 1h buys %d vs sells %d" % (s["chain"], fmt(s["liq_usd"]), fmt(s["vol"]["h1"]), fmt(s["vol"]["h24"]), s["buys_1h"], s["sells_1h"]))
    if s["ambiguous"]:
        N.append("WARNING: another token with the same ticker has similar liquidity, this may be the wrong coin")
    try:  # who trades on the main pool (every chain, no key)
        t = out["trades"] = dex_trades(s["chain"], s.get("pair"))
        if t.get("skipped") or t.get("error"):
            N.append("DEX trades not checked: " + (t.get("skipped") or t["error"]))
        elif t["n"]:
            N.append("DEX trades%s: %d buys $%s vs %d sells $%s (net %s$%s)" % (" (newest 300)" if t["capped"] else "", t["buys"], fmt(t["buy_usd"]), t["sells"], fmt(t["sell_usd"]), "+" if t["net_usd"] >= 0 else "-", fmt(abs(t["net_usd"]))))
            L = t["largest"]
            N.append("largest trade: %s $%s by %s, %.1fh ago" % (L["kind"], fmt(L["usd"]), _short(L["wallet"]), L["ago_h"]))
            if t["top_wallet"]:
                N.append("busiest wallet %s did %s%% of the trade volume ($%s)" % (_short(t["top_wallet"]["wallet"]), t["top_wallet"]["share"], fmt(t["top_wallet"]["usd"])))
        else:
            N.append("no DEX trades found in the window")
    except Exception as e:
        N.append("DEX trades check failed: %s: %s" % (type(e).__name__, str(e)[:100]))
    try:  # token transfers between wallets (EVM chains, needs an Etherscan / Blockscout key)
        t = out["transfers"] = big_transfers(s["chain"], s["token"], s["price"])
        if t.get("skipped") or t.get("error"):
            N.append("transfers not checked: " + (t.get("skipped") or t["error"]))
        elif t["largest"]:
            L = t["largest"]
            N.append("%d transfers in the window (total $%s), largest $%s %.1fh ago%s" % (t["n"], fmt(t["total_usd"]), fmt(L["usd"]), L["ago_h"], " (newest 100 only)" if t["capped"] else ""))
        else:
            N.append("no transfers found in the window")
    except Exception as e:
        N.append("transfers check failed: %s: %s" % (type(e).__name__, str(e)[:100]))
    return out


def ai_wallets(sym, keys):
    """On demand (button in the app): which wallets moved money where for this coin, explained by the AI from REAL transfer data.
    Works even while cfg.ONCHAIN['on'] is False (that switch is only for the automatic alert step). Never invents wallets: the AI only sees the rows below."""
    import llm
    f = facts(sym.upper(), force=True) or {}
    rows, notes = [], f.get("notes") or []
    for key in ("transfers", "trades"):
        d = f.get(key) or {}
        for r in d.get("big") or []:
            rows.append((key, r))
    if not rows:
        return {"facts": notes, "ai": "", "note": "no big wallet transfers/trades found (EVM chain + Etherscan/Blockscout key needed, or DEX data only)"}
    lines = [("%s%s: $%s  %s -> %s  %sh ago" % (k, (" " + r["kind"]) if r.get("kind") else "", format(r.get("usd", 0), ","), r.get("from") or r.get("wallet", "?"), r.get("to", "?"), r.get("ago_h", "?"))) for k, r in rows[:15]]
    sysm = "You read REAL on-chain rows for one crypto coin. Say in 5 short lines: which wallets sent money where (use the shortened addresses given), whether it looks like exchange deposit (sell pressure), exchange withdrawal / accumulation, or one busy wallet. Use ONLY the rows given, never invent addresses or numbers. If data is thin, say so. Reply in simple Hinglish."
    try:
        ans = llm.complete(keys, sysm, "Coin %s\n" % sym.upper() + "\n".join(notes[:8]) + "\n" + "\n".join(lines), timeout=45)
    except Exception as e:
        return {"facts": notes, "rows": lines, "ai": "", "note": "AI failed: %s" % str(e)[:120]}
    return {"facts": notes, "rows": lines, "ai": ans if isinstance(ans, str) else str(ans)}
