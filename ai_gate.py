"""AI STEP BEFORE AN ALERT. Collects the facts of one alert (our numbers + on-chain/DEX facts + public news), asks the AI for ONE number:
the chance (%) that the coin rises cfg.AIGATE['target_pct'] % more within cfg.AIGATE['horizon_h'] hours. Nothing is saved here. Never raises.
pump_live.send_alert() uses it: the alert always goes out, with one extra line when this returns a number."""
import json, re
import pump_config as cfg

SYSTEM = ("You are a strict crypto futures analyst. You get ONE pump alert with its numbers, DEX / on-chain facts and public news notes. "
          "Estimate the chance, in percent, that the coin rises at least {t:g}% MORE from the alert price within the next {h} hours. "
          "About 9 of 10 alerts like this fail, so be sceptical: a high number needs clear support in the facts, missing data is NOT support. "
          "Warning signs: big transfers right before the move, a few wallets moving a lot of the supply, sells matching buys, thin liquidity, a move that already ran far from the 24h low. "
          "Use ONLY the facts given, never invent data. Reply with ONLY this JSON and nothing else: {{\"chance_pct\": <integer 0-100>}}")


def prompt(pair, ctx, text, notes, news):
    sym = pair.replace("B-", "").replace("_USDT", "")
    g = lambda k, f="{}": "n/a" if ctx.get(k) is None else f.format(ctx[k])
    return (f"Coin: {sym}USDT (CoinDCX futures)\nAlert #{ctx.get('n', 1)} (trigger {ctx.get('trig', '?')}) at price {g('px')}\n"
            f"Volume vs normal: {g('vx', '{}x')}; move last 1h: {g('m1', '{}%')}; distance above 24h low: {g('up', '{}%')}; sensors: {', '.join(ctx.get('sensors') or []) or 'n/a'}\n\n"
            f"Alert message:\n{text}\n\nDEX / on-chain facts:\n" + ("\n".join("- " + n for n in notes) if notes else "none available") + f"\n\nPublic news notes:\n{news or 'none'}")


def parse(ans):
    """first JSON object in the answer -> chance_pct as int 0..100, else None"""
    m = re.search(r"\{.*?\}", str(ans or ""), re.S)
    if not m:
        return None
    try:
        v = json.loads(m.group(0)).get("chance_pct")
        v = float(str(v).replace("%", "").strip())
    except (ValueError, TypeError, AttributeError):
        return None
    return max(0, min(100, int(round(v))))


def analyze(pair, text, ctx):
    """-> {'pct': int, 'notes': [...]} or None. Runs in a worker thread (the caller waits at most cfg.AIGATE['wait_sec'])."""
    import agents, llm, onchain
    llm.TL.task = "alerts"  # keys marked "Alert notes" in Settings are tried first
    keys = agents.keys()
    if not keys:
        return None
    sym = pair.replace("B-", "").replace("_USDT", "")
    notes = []
    try:
        f = onchain.facts(sym)  # None while cfg.ONCHAIN['on'] is False; never raises
        notes = (f or {}).get("notes") or []
    except Exception:
        pass
    try:
        news = llm.web_context(keys, f"Why might the crypto coin {sym} be pumping right now? Recent news, listings, partnerships, social buzz.")
    except Exception:
        news = ""
    A = cfg.AIGATE
    ans = llm.complete(keys, SYSTEM.format(t=A["target_pct"], h=int(A["horizon_h"])), prompt(pair, ctx, text, notes, news), json_mode=True, timeout=45)
    pct = parse(ans)
    return None if pct is None else {"pct": pct, "notes": notes}
