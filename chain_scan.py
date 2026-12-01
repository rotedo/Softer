"""One-off real-network check (run by .github/workflows/chain.yml, never by the server): which blockchain does each CoinDCX futures coin live on?
Writes lab_results/chain_map.md. Also tries the live DexScreener + GeckoTerminal code on a few coins, so the parsing is proven on real data."""
import json, os, sys, time, traceback, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PUMP_DATA_DIR", "/tmp/pd"); os.environ.setdefault("DB_PATH", "/tmp/of.db"); os.environ.setdefault("APP_DB", "/tmp/app.db")
import onchain as O, pump_config as cfg

OUT = []
def w(s=""):
    OUT.append(s); print(s, flush=True)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 chain-scan"})
    return json.load(urllib.request.urlopen(req, timeout=25))

def coins():
    try:
        ins = get("https://api.coindcx.com/exchange/v1/derivatives/futures/data/active_instruments?margin_currency_short_name[]=USDT")
        ps = [p if isinstance(p, str) else (p.get("pair") or p.get("symbol")) for p in ins]
        names = sorted({p.split("-", 1)[1].rsplit("_", 1)[0] for p in ps if p and p.startswith("B-") and p.endswith("_USDT")})
        return names, "CoinDCX"
    except Exception as e:
        w("CoinDCX list failed (%s: %s), using Binance futures list instead" % (type(e).__name__, str(e)[:80]))
    d = get("https://fapi.binance.com/fapi/v1/ticker/24hr")
    return sorted({t["symbol"][:-4] for t in d if t["symbol"].endswith("USDT")}), "Binance futures (fallback)"

MAJORS = {"BTC", "ETH", "BNB", "XRP", "SOL", "ADA", "DOGE", "TRX", "LTC", "BCH", "DOT", "LINK", "AVAX"}
try:
    names, src = coins()
    names = [n for n in names if n not in MAJORS]
    w("# Chain map (%s, %d coins without the big majors)" % (src, len(names)))
    cfg.ONCHAIN["min_liq_usd"] = 0.0
    rows, by, none, errs = [], {}, [], 0
    for n in names:
        try:
            s = O.spot_summary(n)
        except Exception as e:
            errs += 1; s = None
            if errs <= 5: w("error %s: %s: %s" % (n, type(e).__name__, str(e)[:100]))
        if not s:
            none.append(n)
        else:
            by.setdefault(s["chain"], []).append((n, s["liq_usd"], s["ambiguous"], s.get("pair")))
        time.sleep(0.35)
    w(); w("| chain | coins | coins with liquidity >= $20k |"); w("|---|---|---|")
    for ch, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        w("| %s | %d | %d |" % (ch, len(v), sum(1 for x in v if x[1] >= 20000)))
    w("| not on any DEX (exchange-only) | %d | |" % len(none))
    w(); w("DexScreener errors: %d" % errs)
    w(); w("## Per coin (chain, DEX liquidity $, '?' = same ticker on another token with similar liquidity)")
    for ch, v in sorted(by.items()):
        w("**%s**: " % ch + ", ".join("%s $%s%s" % (n, format(l, ","), "?" if a else "") for n, l, a, p in sorted(v, key=lambda x: -x[1])))
    w(); w("**Not on DEX**: " + ", ".join(none))
    w(); w("## Live test of DEX trades (GeckoTerminal, 1 call per 8 s)")
    tested = 0
    for ch, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        for n, l, a, p in sorted(v, key=lambda x: -x[1])[:2]:
            if tested >= 8: break
            tested += 1
            try:
                time.sleep(8)
                t = O.dex_trades(ch, p)
                w("- %s (%s): %s" % (n, ch, json.dumps({k: t[k] for k in ("n", "buys", "sells", "buy_usd", "sell_usd", "net_usd", "capped", "top_wallet") if k in t} or t)[:300]))
            except Exception as e:
                w("- %s (%s): FAILED %s: %s" % (n, ch, type(e).__name__, str(e)[:150]))
    w(); w("## Full facts() sample")
    for n in [x for x in names if x in by][:2]:
        try:
            cfg.ONCHAIN["min_liq_usd"] = 0.0
            f = O.facts(n); w("- %s: %s" % (n, "; ".join(f["notes"])))
        except Exception as e:
            w("- %s FAILED %s" % (n, e))
except Exception:
    w("SCAN CRASHED"); w(traceback.format_exc()[-1500:])
os.makedirs("lab_results", exist_ok=True)
open("lab_results/chain_map.md", "w", encoding="utf-8").write("\n".join(OUT) + "\n")
