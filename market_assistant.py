"""Plain market assistant for the in-app chat: answers what the user actually asked (meme coins, narratives, early movers, what to watch) from the LIVE board of
all CoinDCX futures coins. One AI call, no tool loop: faster, and it works with any free provider. The old tool-based analyst (agents.py) stays for level/liquidation questions."""
import re, time
import llm, market_live, news

SYS = ("You are a crypto market assistant for an Indian futures trader who trades by hand on CoinDCX (small capital, high leverage). "
       "Answer EXACTLY what was asked, in the user's language (Hinglish if they write Hinglish). Short bullets. "
       "If they ask for meme coins, narratives, small coins or 'suggest coins', pick from the LIVE BOARD below (all CoinDCX coins) and NEVER fall back to BTC or ETH unless asked. "
       "Use only numbers from the board; if a number is not there, do not invent it. Name 3-6 coins with one short reason each (volume x, % change, narrative). "
       "Say which are EARLY (small move so far) and which are LATE (already ran a lot). Add one risk line: a pump can reverse in minutes, most signals fail, use a stop. "
       "Never promise profit. Not financial advice.")
MEME = {"DOGE", "SHIB", "PEPE", "BONK", "WIF", "FLOKI", "MEME", "TURBO", "MEW", "POPCAT", "BRETT", "NEIRO", "PNUT", "GOAT", "ACT", "FARTCOIN", "MOODENG", "GIGA", "SPX", "MOG", "BOME",
        "DOGS", "HMSTR", "CATI", "TRUMP", "PENGU", "CHILLGUY", "BABYDOGE", "TOSHI", "MYRO", "PONKE", "DEGEN", "SATS", "WEN", "SLERF", "PIPPIN", "BULLA", "BAN"}
LEVELS = re.compile(r"\b(level|levels|support|resistance|liquidation|gex|entry|stop ?loss|sl|target|order ?book|delta|backtest|script|scripts|backtest|narrative|narratives|win ?rate|history|range|pattern|patterns|scan|flow|unusual|research|inbox|lab|wallet|onchain|on-chain|etherscan|average)\b", re.I)


def wants_analyst(text, syms=None):
    return bool(LEVELS.search(text))


def board(limit=45):
    d = market_live.view()
    t0 = time.time()
    while d["warming"] and time.time() - t0 < 45:
        time.sleep(3)
        d = market_live.view()
    rows = [r for r in d["rows"] if r["q24"] >= 100_000]
    if not rows:
        return "LIVE BOARD: not available yet (market data is still loading)."
    f = lambda r: f"{r['sym']}: 5m {r['c5']:+.1f}% 15m {r['c15']:+.1f}% 1h {r['c60']:+.1f}% 4h {r['c240']:+.1f}% 24h {r['c1440']:+.1f}% | vol x{(r['vx'] or 0):.1f} | up {r['up_lo']:.0f}% from 24h low | 24h turnover ${r['q24'] / 1e6:.1f}M" if None not in (r["c5"], r["c15"], r["c60"], r["c240"], r["c1440"], r["up_lo"]) else None
    pick = lambda rs, n: [x for x in map(f, rs[:n]) if x]
    top1h = sorted(rows, key=lambda r: -(r["c60"] or -999))
    volx = sorted(rows, key=lambda r: -(r["vx"] or 0))
    memes = sorted([r for r in rows if r["sym"].upper().lstrip("1000000").lstrip("1000") in MEME], key=lambda r: -(r["c60"] or -999))
    out = ["LIVE BOARD (CoinDCX futures, closed 5m candles, %ds old)" % (d["age_s"] or 0), "Top 1h gainers:"] + pick(top1h, limit // 3)
    out += ["Highest volume vs normal:"] + pick(volx, limit // 3) + ["Meme coins (top by 1h):"] + pick(memes, 12)
    return "\n".join(out)


def narratives_text():
    n = news.narratives()
    if not isinstance(n, list):
        return ""
    return "HOT NARRATIVES (CoinGecko categories, 24h market-cap change): " + ", ".join(f"{x['name']} {x['chg']:+.1f}%" for x in n[:10])


def answer(entries, text, history=None):
    hist = "\n".join(f"{'USER' if h.get('role') == 'user' else 'ASSISTANT'}: {str(h.get('text', ''))[:500]}" for h in (history or [])[-4:] if isinstance(h, dict))
    ctx = board() + "\n" + narratives_text() + "\n" + news.context(text)
    msg = f"{ctx}\n\n" + (f"Conversation so far:\n{hist}\n\n" if hist else "") + "USER QUESTION: " + str(text)[:1500]
    ans = llm.complete(entries, SYS, msg, timeout=60)
    return {"answer": ans, "draw": [], "trace": [{"tool": "live_board"}, {"tool": "narratives"}]}
