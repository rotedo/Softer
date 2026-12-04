"""Tools for the in-app AI chat so it can reach every page of the app (agents.py loads TOOLS and DOC).
All read data that already exists in the app (live board, saved narrative history, scanners, research, scripts, inbox, lab files); nothing here places trades."""
import json, os, re, time

DOC = ("APP tools (use them when the user asks about a page of his app; every number must come from a tool result): "
       "board(sort,n) live board of all CoinDCX coins, sort = c60|c240|c1440|vx|q24|f1|f4|f24; coin(sym) one coin's row; "
       "unusual(min_vx,min_c60,n) coins with unusual volume/move right now; money_flow(kind,window,n) kind in|out|sudden|early, window f1|f4|f24; "
       "narr_now() hot narratives; narr_coins() CoinDCX coins inside hot narratives; narr_winrate() how many hot narratives really moved (early/late/miss/no pump) + lead time; "
       "narr_coin_days(sym) days a coin was in a hot narrative; narr_history(id,days) % history of one narrative; "
       "range_scan(days,avg_min,min_hit,today_min,top) Daily Range scanner (coins with big average daily candle range); "
       "candle_scan(pats,tfs,minvol) candle-pattern screener on newest closed candle (pats = names from pattern_list()); pattern_list(); "
       "research_pumps(days,dur_h,pct) real Pump Research scan of all CoinDCX pairs (takes up to ~90 s); research_report(pair,low,high) evidence report of one pump; "
       "scripts_list(); script_test(code,sym,tf) dry-run a script on CoinDCX candles; (run_backtest and save_script already exist); "
       "inbox() the 24h alert inbox; lab_list(); lab_read(name) a Lab result file; wallet_flow(sym) real on-chain big transfers/trades of a coin; unusual_onchain(n) runs the on-chain check on the CURRENT unusual coins (use this for 'is any unusual coin moving with a wallet transfer', never answer that from memory); calls_check() the owner's saved Telegram-group calls with real TP/SL results.")


def _rows():
    import market_live
    t0 = time.time()
    d = market_live.view()
    while d["warming"] and time.time() - t0 < 40:
        time.sleep(3)
        d = market_live.view()
    return d["rows"]


def _s(k):
    return re.sub(r"(USDT|/|-)", "", str(k.get("sym", "")).upper())


_KEEP = ("sym", "px", "c5", "c15", "c60", "c240", "c1440", "vx", "q24", "f1", "f4", "f24", "up_lo")
_slim = lambda r: {k: r.get(k) for k in _KEEP if k in r}


def board(g, **k):
    key = k.get("sort", "c60")
    key = key if key in _KEEP and key != "sym" else "c60"
    rs = [r for r in _rows() if r.get("q24", 0) >= 100000 and r.get(key) is not None]
    rs.sort(key=lambda r: -r[key])
    return [_slim(r) for r in rs[:min(int(k.get("n", 15)), 30)]]


def coin(g, **k):
    s = _s(k)
    return next((_slim(r) for r in _rows() if r["sym"].upper() == s), "coin not on the live board")


def unusual(g, **k):
    mv, mc = float(k.get("min_vx", 3)), float(k.get("min_c60", 2))
    rs = [r for r in _rows() if (r.get("vx") or 0) >= mv and (r.get("c60") or 0) >= mc and r.get("q24", 0) >= 100000]
    rs.sort(key=lambda r: -(r.get("vx") or 0))
    return [_slim(r) for r in rs[:min(int(k.get("n", 15)), 30)]]


def unusual_page(min_vx=3.0, min_c60=2.0, min_q=100000.0):
    """live CoinDCX board -> unusual coins with a plain reason + early/late tag (no stored data)"""
    import market_live
    d = market_live.view()
    out = []
    for r in d["rows"]:
        if (r.get("q24") or 0) < min_q:
            continue
        vx, c60, c5 = r.get("vx") or 0, r.get("c60") or 0, r.get("c5") or 0
        why = []
        if vx >= min_vx:
            why.append("volume %.1fx usual" % vx)
        if c60 >= min_c60:
            why.append("1h %+.1f%%" % c60)
        if (r.get("f1") or 0) >= 20000 and r.get("f24") is not None and r["f1"] / max(abs(r["f24"]) / 24, 5000) >= 3:
            why.append("money in suddenly started")
        if len(why) < 2 and not (vx >= min_vx * 2 and c60 > 0):
            continue
        late = (r.get("up_lo") or 0) > 60
        out.append(dict(_slim(r), why=why, tag="LATE (already ran)" if late else "EARLY", score=round(vx + max(c60, 0) * 0.5 + (0 if late else 3), 1)))
    out.sort(key=lambda x: -x["score"])
    import unusual_time
    now = unusual_time.stamp(out)  # EARLY coins get first_ts (exact first-caught time)
    return {"age_s": d.get("age_s"), "now": now, "warming": d.get("warming"), "rows": out[:40], "total_coins": d.get("coins")}


def unusual_onchain(g, **k):
    """for the current unusual coins: did a big wallet transfer / DEX trade happen? (EVM chains with an Etherscan key only; slow: ~2 s per coin)"""
    import onchain
    out = []
    for r in unusual_page()["rows"][:int(min(float(k.get("n", 6)), 8))]:
        try:
            f = onchain.facts(r["sym"], force=True) or {}
            out.append({"sym": r["sym"], "why": r["why"], "tag": r["tag"], "notes": (f.get("notes") or [])[:4], "big_transfers": [{"usd": x.get("usd"), "from": x.get("from"), "to": x.get("to")} for x in ((f.get("transfers") or {}).get("big") or [])[:3]]})
        except Exception as e:
            out.append({"sym": r["sym"], "error": str(e)[:80]})
    return out or "no unusual coins right now"


def calls_check(g, **k):
    import calls_log
    return calls_log.listing()


def money_flow(g, **k):
    w = k.get("window", "f1")
    w = w if w in ("f1", "f4", "f24") else "f1"
    kind = k.get("kind", "in")
    rs = [r for r in _rows() if r.get("q24", 0) >= 100000 and r.get(w) is not None]
    if kind == "out":
        rs = sorted([r for r in rs if r[w] < 0], key=lambda r: r[w])
    elif kind == "sudden":
        rs = [r for r in rs if (r.get("f1") or 0) >= 20000 and r.get("f24") is not None and r["f1"] / max(abs(r["f24"]) / 24, 5000) >= 3]
        rs.sort(key=lambda r: -r["f1"] / max(abs(r["f24"]) / 24, 5000))
    elif kind == "early":
        rs = sorted([r for r in rs if (r.get("vx") or 0) >= 3 and (r.get("up_lo") or 0) <= 40 and (r.get("c60") or 0) > 0 and (r.get("f1") or 0) > 0], key=lambda r: -(r.get("vx") or 0))
    else:
        rs = sorted([r for r in rs if r[w] > 0], key=lambda r: -r[w])
    return [_slim(r) for r in rs[:min(int(k.get("n", 15)), 30)]]


def narr_now(g, **k):
    import news
    n = news.narratives()
    return n[:15] if isinstance(n, list) else n


def narr_coins(g, **k):
    import news
    return news.narr_coins(_rows())


def narr_winrate(g, **k):
    import narr_track
    w = narr_track.winrate(float(k.get("days", 90)))
    w["events"] = w["events"][:25]
    return w


def narr_coin_days(g, **k):
    import narr_track
    return narr_track.coin_days(_s(k), float(k.get("days", 60)))


def narr_history(g, **k):
    import store
    return store.narr_hist(str(k.get("id", "")), float(k.get("days", 14)))[-60:]


def range_scan(g, **k):
    import candle_scan
    return candle_scan.range_scan(_rows(), k.get("days", 5), k.get("avg_min", 30), k.get("min_hit"), k.get("today_min", 10), k.get("minvol", 1), k.get("top", 10))


def pattern_list(g, **k):
    import candle_scan
    return [{"name": x["name"], "dir": x["dir"], "desc": x["desc"][:80]} for x in candle_scan.meta()]


def candle_scan(g, **k):
    import candle_scan as C
    return C.scan_patterns(_rows(), k.get("tfs") or [15], k.get("pats") or [], k.get("minvol", 0))


def research_pumps(g, **k):
    import pump_research as R
    jid = R.start_scan(float(k.get("days", 7)), float(k.get("dur_h", 24)), float(k.get("pct", 20)))
    t0 = time.time()
    while time.time() - t0 < 90:
        j = R.job(jid)
        if j.get("state") != "running":
            break
        time.sleep(4)
    j = R.job(jid)
    return {"state": j.get("state"), "done": f"{j.get('done')}/{j.get('total')}", "pumps": j.get("rows", [])[:20]}


def research_report(g, **k):
    import pump_research as R
    return R.report(str(k["pair"]), int(k["low"]), int(k["high"]))


def scripts_list(g, **k):
    import store
    v = store.scripts_get()
    return [{"id": x.get("id"), "name": x.get("name"), "tf": x.get("tf"), "on": x.get("on"), "coins": x.get("coins")} for x in (v if isinstance(v, list) else [])][:30]


def script_test(g, **k):
    import screener
    return screener.test_script(str(k.get("code", "")), k.get("sym", "BTCUSDT"), k.get("tf", "15m"))


def inbox(g, **k):
    import pump_live as PL
    d = PL.inbox_view(None)
    return json.loads(json.dumps(d, default=str))


_LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab_results")


def lab_list(g, **k):
    return sorted(x for x in os.listdir(_LAB) if x.endswith(".md")) if os.path.isdir(_LAB) else []


def lab_read(g, **k):
    n = str(k.get("name", ""))
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.md", n) or not os.path.isfile(os.path.join(_LAB, n)):
        return "file not found, call lab_list first"
    return open(os.path.join(_LAB, n), encoding="utf-8", errors="replace").read()[:5000]


def wallet_flow(g, **k):
    import onchain
    f = onchain.facts(_s(k), force=True) or {}
    return {"notes": f.get("notes"), "transfers": (f.get("transfers") or {}).get("big"), "trades": (f.get("trades") or {}).get("big")}


TOOLS = {f.__name__: f for f in (board, coin, unusual, money_flow, narr_now, narr_coins, narr_winrate, narr_coin_days, narr_history, range_scan, pattern_list,
                                  candle_scan, research_pumps, research_report, scripts_list, script_test, inbox, lab_list, lab_read, wallet_flow, unusual_onchain, calls_check)}
