import time
"""The only entry point web.py calls:  handle(method, path, headers, body, client_ip) -> (status, content_type, bytes, extra_headers)"""
import json, os, subprocess
from urllib.parse import urlparse, parse_qs
import os, re, sys, threading, config, vision, https_proxy, aggregator as a, agents, analysis, archive, auth, backtester, jobs, news, scanner, screener, store

HEALTH = lambda: {}  # web.py replaces this with its snapshot()
J = "application/json"


_JOBS = {}


def _r(code, obj, hdr=None):
    return code, J, json.dumps(obj, default=str).encode(), hdr or {}


def _cookie(headers):
    for part in (headers.get("Cookie") or headers.get("cookie") or "").split(";"):
        k, _, v = part.strip().partition("=")
        if k == "ft":
            return v
    return ""


def _q(qs, k, d=None, cast=str):
    try:
        return cast(qs[k][0]) if k in qs else d
    except Exception:
        return d


def _ask_fn():
    return (lambda p: agents.gemini(agents.keys(), "Reply exactly as asked.", p)) if agents.keys() else None


def _sys_health():
    h = HEALTH() or {}
    try:
        h["restarts"] = int(subprocess.run(["systemctl", "show", "orderflow", "-p", "NRestarts", "--value"], capture_output=True, text=True, timeout=3).stdout.strip() or 0)
    except Exception:
        h["restarts"] = None
    try:
        h["db_mb"] = round(os.path.getsize(a.DB_PATH) / 1e6, 1)
    except OSError:
        h["db_mb"] = None
    h["collector"] = os.environ.get("COLLECT", "0") == "1"
    live = {}
    try:
        import market_live as M
        live["board"] = {"coins": M.ST["coins"], "total": M.ST["total"], "age_s": round(time.time() - M.ST["t"]) if M.ST["t"] else None, "cycles": M.ST["cycles"], "cycle_s": M.ST["cycle_s"], "err": M.ST["err"], "running": M.ST["running"]}
    except Exception as e:
        live["board"] = {"err": str(e)[:80]}
    try:
        import pump_live as PL
        st = PL.status()
        live["scanner"] = {"on": st["on"], "cycles": st["cycles"], "coins": st["coins"], "last_cycle_s": st["last_cycle_s"], "err": st["last_error"], "big_alerts": PL.ST.get("big_n", 0)}
    except Exception as e:
        live["scanner"] = {"err": str(e)[:80]}
    h["live"] = live
    h["gemini"] = bool(agents.keys())
    h["gemini_keys"] = len(agents.keys())
    h["ai_keys"] = len(agents.keys())
    return h


def handle(method, path, headers, body, client_ip="?"):
    u = urlparse(path)
    p, qs = u.path.rstrip("/"), parse_qs(u.query)
    try:
        data = json.loads(body) if body else {}
    except Exception:
        return _r(400, {"error": "bad json"})
    try:
        if p == "/api/ping":
            return _r(200, {"ok": True, "auth_configured": auth.configured()})
        if p == "/api/login" and method == "POST":
            if not auth.configured():
                return _r(503, {"error": "ADMIN_PASSWORD not configured on the server"})
            if auth.limited(client_ip):
                return _r(429, {"error": "too many attempts, wait 15 minutes"})
            t = auth.login(data.get("password", ""), client_ip)
            if not t:
                return _r(401, {"error": "wrong password"})
            return _r(200, {"ok": True}, {"Set-Cookie": f"ft={t}; HttpOnly; SameSite=Strict; Path=/; Max-Age={auth.TTL}" + ("; Secure" if str({k.lower(): v for k, v in headers.items()}.get("x-forwarded-proto", "")).lower() == "https" else "")})
        if p == "/api/logout":
            return _r(200, {"ok": True}, {"Set-Cookie": "ft=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"})
        if not auth.configured():
            return _r(503, {"error": "ADMIN_PASSWORD not configured on the server"})
        if not auth.valid(_cookie(headers)):
            return _r(401, {"error": "login required"})
        sym = _q(qs, "sym", "BTCUSDT").upper()
        if p == "/api/chart":  # candles + footprint + GEX / liquidation / volume / reversal levels, one call
            return _r(200, analysis.chart(sym, _q(qs, "tf", "15m"), min(_q(qs, "n", 200, int), 600)))
        if p == "/api/coins":
            tm = {t["sym"]: t["tier"] for t in jobs.CACHE.get("tiers") or []} or None
            return _r(200, analysis.coins(tm))
        if p == "/api/symbols":
            return _r(200, analysis.symbols(_q(qs, "q", "")))
        if p == "/api/derivs":
            return _r(200, analysis.derivs(sym))
        if p == "/api/transcribe" and method == "POST":
            import llm
            llm.TL.task = "voice"
            return _r(200, {"text": llm.transcribe(agents.keys(), str(data.get("audio", "")), str(data.get("mime") or "audio/webm"))})
        if p == "/api/chat/job":  # the answer keeps being written on the server even if the app is closed; the app asks again later
            j = _JOBS.get(_q(qs, "id", ""))
            return _r(200, j if j else {"state": "gone"})
        if p == "/api/chat" and method == "POST":
            import uuid, time as _tm
            jid = uuid.uuid4().hex[:12]
            for k in [k for k, v in _JOBS.items() if _tm.time() - v["t"] > 3600]:
                _JOBS.pop(k, None)
            _JOBS[jid] = {"state": "run", "t": _tm.time()}

            def work(d=dict(data)):
                try:
                    import llm
                    llm.TL.task = "chat"
                    text = str(d.get("text", ""))
                    r = agents.chat(d.get("syms") or str(d.get("sym", "BTCUSDT")).upper(), text, d.get("history"), str(d.get("tf", "15m")))
                    _JOBS[jid].update(state="done", result=r)
                except Exception as e:
                    _JOBS[jid].update(state="error", error=f"{type(e).__name__}: {e}"[:300])
            threading.Thread(target=work, daemon=True).start()
            return _r(200, {"job": jid})
        if p == "/api/narr/coins":
            import market_live
            return _r(200, news.narr_coins(market_live.view()["rows"]))
        if p == "/api/keys":
            if method == "POST":
                return _r(200, {"id": store.gemini_key_save(data)})
            if method == "DELETE":
                store.gemini_key_del(_q(qs, "id", 0, int))
                return _r(200, {"ok": True})
            return _r(200, {"keys": store.gemini_keys(), "model": agents.MODEL()})
        if p == "/api/keys/test" and method == "POST":
            k = next((x for x in store.gemini_keys(True) if x["id"] == int(data.get("id", 0))), None)
            if not k:
                raise ValueError("key not found")
            return _r(200, agents.test_key({"provider": k.get("provider") or "", "key": k["key"], "model": k.get("model", ""), "base": k.get("base", "")} if k.get("provider") else k["key"]))
        if p == "/api/scripts":
            if method == "POST":
                return _r(200, {"id": screener.save_script(data)})
            if method == "DELETE":
                screener.delete_script(_q(qs, "id", 0, int))
                return _r(200, {"ok": True})
            return _r(200, {"scripts": screener.scripts(), "cfg": screener.cfg(), "last": screener.LAST, "alerts": screener.recent()})
        if p == "/api/scripts/test" and method == "POST":
            return _r(200, screener.test_script(str(data.get("code", "")), str(data.get("sym", "BTCUSDT")).upper(), str(data.get("tf", "15m"))))
        if p == "/api/scripts/ai" and method == "POST":
            return _r(200, screener.ai_script(data.get("prompt"), data.get("name"), str(data.get("tf") or "15m")))
        if p == "/api/screener/run" and method == "POST":
            return _r(200, {"new": screener.run_once()})
        if p == "/api/screener/cfg" and method == "POST":
            sp = data.get("spike") or {}
            store.kv_set("screener_cfg", {"every_min": max(1, min(int(data.get("every_min", 5)), 120)), "ai": bool(data.get("ai")),
                                          "universe": "tier2" if data.get("universe") == "tier2" else "tier1",
                                          "spike": {"on": bool(sp.get("on", True)), "pct": max(0.5, min(float(sp.get("pct", 3)), 50)),
                                                    "mins": max(1, min(int(sp.get("mins", 5)), 15)), "cooldown": max(1, min(int(sp.get("cooldown", 10)), 120))}})
            return _r(200, screener.cfg())
        if p == "/api/dashboard":
            t = jobs.CACHE.get("tiers") or a.tiers()
            return _r(200, {"tiers": t, "alerts": screener.recent()[:10], "scripts_on": sum(1 for x in screener.scripts() if x.get("on")), "ai_keys": len(agents.keys()), "last": screener.LAST})
        if p == "/api/telegram":
            if method == "POST":
                store.telegram_save(data)
            st = archive.status()
            return _r(200, store.telegram_get() | {"archive_every_days": st["every_days"], "next_due": st["next_due"], "last_sent": st["last_sent"], "db_mb": st["db_mb"], "waiting": any(not x["deleted"] and not x["delivered"] for x in st["archives"])})
        if p == "/api/onchain/keys":  # free Etherscan key for the on-chain module (module is OFF; the key is only stored)
            if method == "POST":
                store.onchain_save(data)
            return _r(200, store.onchain_get())
        if p == "/api/telegram/test" and method == "POST":
            return _r(200, archive.tg_message("Hi \U0001F44B Orderflow Terminal is connected. Your weekly data archives will arrive in this chat."))
        if p == "/api/archive":
            return _r(200, archive.status())
        if p == "/api/archive/run" and method == "POST":
            return _r(200, archive.run_once(force=True))
        if p == "/api/archive/ack" and method == "POST":
            return _r(200, archive.ack(data.get("id", "")))
        if p == "/api/archive/get":
            name = _q(qs, "name", "")
            return 200, "application/zip" if name.endswith(".zip") else "application/octet-stream", archive.read_part(name), {"Content-Disposition": f'attachment; filename="{name}"'}
        if p == "/api/bundle":
            return _r(200, a.bundle(sym, _q(qs, "tf", "15m"), min(_q(qs, "n", 200, int), 1000)))
        if p == "/api/liq":
            return _r(200, a.liq_zones(sym, _q(qs, "hours", 72, int)))
        if p == "/api/gex":
            return _r(200, a.gex(_q(qs, "ccy", "BTC").upper()))
        if p == "/api/book":
            return _r(200, a.book(sym))
        if p == "/api/tape":
            return _r(200, a.tape(sym))
        if p == "/api/futures":
            return _r(200, a.futures(sym))
        if p == "/api/sentiment":
            return _r(200, a.sentiment(sym))
        if p == "/api/tiers":
            return _r(200, jobs.CACHE.get("tiers") or a.tiers())
        if p == "/api/scan/pattern" and method == "POST":
            syms = data.get("syms")
            syms = analysis.all_syms() if syms == "all" else (syms if isinstance(syms, list) and syms else None)
            return _r(200, scanner.scan_pattern(data.get("points", []), data.get("tfs") or ["15m"], int(data.get("min", 70)), syms))
        if p == "/api/suggestions":
            return _r(200, jobs.CACHE.get("suggestions") or scanner.suggestions())
        if p == "/api/suggestions/refresh" and method == "POST":
            jobs.refresh()
            return _r(200, jobs.CACHE.get("suggestions", []))
        if p == "/api/https":
            if method == "POST":
                if data.get("off"):
                    return _r(200, https_proxy.disable())
                return _r(200, https_proxy.save(data.get("domain"), data.get("token"), True))
            return _r(200, https_proxy.status())
        if p == "/api/watchlist":
            if method == "POST":
                base = config.base_watchlist()
                coins = []
                for x in data.get("coins") or []:
                    x = re.sub(r"[^A-Z0-9]", "", str(x).upper().replace("USDT", ""))[:12]
                    if len(x) >= 2 and x not in base and x not in coins:
                        coins.append(x)
                if len(base) + len(coins) > config.MAX_WATCH:
                    return _r(400, {"error": f"at most {config.MAX_WATCH} coins in the watchlist"})
                store.kv_set("watchlist", coins)
                threading.Timer(2.0, lambda: os.execv(sys.executable, [sys.executable] + sys.argv)).start()  # collector reads the list at start
                return _r(200, {"ok": True, "restart": True})
            return _r(200, {"coins": config.watchlist(), "fixed": config.base_watchlist(), "max": config.MAX_WATCH})
        if p == "/api/vision":
            sym = str(qs.get("sym", ["BTCUSDT"])[0]).upper()
            sym = sym if sym.endswith("USDT") else sym + "USDT"
            return _r(200, vision.pump_study(sym, qs.get("day", [""])[0]))
        if p == "/api/backtest" and method == "POST":
            keep = ("strategy", "params", "sym", "tf", "n", "cap", "lev", "sl", "tp", "fee", "code")
            return _r(200, backtester.run(**{k: v for k, v in data.items() if k in keep}))
        if p == "/api/news":
            return _r(200, news.headlines(_ask_fn()))
        if p == "/api/market":
            import market_live
            return _r(200, market_live.view())
        if p == "/api/cap":
            m = news.cap_map()
            return _r(200, m if isinstance(m, dict) else {})
        if p == "/api/scan" and method == "POST":
            import market_live, shape_scan
            rows = market_live.view()["rows"]
            if not rows:
                return _r(400, {"error": "market data is still loading, try again in a minute"})
            try:
                return _r(200, shape_scan.scan(rows, data.get("layers") or {}, data.get("tf", 15), data.get("n", 24), data.get("mode", "live")))
            except ValueError as e:
                return _r(400, {"error": str(e)})
        if p == "/api/candles/patterns":
            import candle_scan
            return _r(200, {"patterns": candle_scan.meta()})
        if p == "/api/candles/scan" and method == "POST":
            import market_live, candle_scan
            rows = market_live.view()["rows"]
            if not rows:
                return _r(400, {"error": "market data is still loading, try again in a minute"})
            return _r(200, candle_scan.scan_patterns(rows, data.get("tfs") or [15], data.get("pats") or [], data.get("minvol", 0)))
        if p == "/api/candles/range" and method == "POST":  # Daily Range scanner (candle_scan.range_scan)
            import market_live, candle_scan
            rows = market_live.view()["rows"]
            if not rows:
                return _r(400, {"error": "market data is still loading, try again in a minute"})
            try:
                return _r(200, candle_scan.range_scan(rows, data.get("days", 5), data.get("avg_min", 30), data.get("min_hit"), data.get("today_min", 10), data.get("minvol", 1), data.get("top", 10)))
            except (TypeError, ValueError):
                return _r(400, {"error": "bad numbers"})
        if p == "/api/pa" and method == "POST":  # price action scanner (price_action.py)
            import market_live, price_action
            rows = market_live.view()["rows"]
            if not rows:
                return _r(400, {"error": "market data is still loading, try again in a minute"})
            try:
                return _r(200, price_action.scan(rows, data.get("kind"), data.get("tf", 15), data.get("meme", True), data.get("near", 2), data.get("minvol", 0.5)))
            except (TypeError, ValueError):
                return _r(400, {"error": "bad choice"})
        if p == "/api/setups10":  # live 10% target scanner (setups10.py)
            import setups10
            if method == "POST":
                try:
                    if "every" in data:
                        setups10.set_every(data["every"])
                    if data.get("scan"):
                        setups10.start_scan()
                except (TypeError, ValueError):
                    return _r(400, {"error": "bad value"})
            return _r(200, setups10.state())
        if p == "/api/replay":  # replay page: lab_results/replay_trades.json (made by lab35)
            f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab_results", "replay_trades.json")
            if not os.path.isfile(f):
                return _r(404, {"error": "replay data is not available yet"})
            import json as _j
            return _r(200, _j.load(open(f, encoding="utf-8")))
        if p == "/api/replay_saves":  # results saved from the replay chart (kept on this server)
            import json as _j
            return _r(200, _j.loads(store.kv_get("replay_saves", "{}") or "{}"))
        if p == "/api/replay_save" and method == "POST":
            import json as _j
            cur = _j.loads(store.kv_get("replay_saves", "{}") or "{}")
            cur[str(data.get("id"))] = data.get("data") or {}
            store.kv_set("replay_saves", _j.dumps(cur, separators=(",", ":")))
            import replay_sync
            return _r(200, {"ok": True, "n": len(cur), "sync": replay_sync.push(_j.dumps(cur, indent=1))})
        if p == "/api/replay_token":
            if method == "POST":
                store.kv_set("gh_token", str(data.get("token", "")).strip())
                return _r(200, {"ok": True})
            return _r(200, {"set": bool(store.kv_get("gh_token", ""))})
        if p == "/api/lab_live":  # newest labNN branches + their Actions run + result files (GitHub, token from Settings)
            import lab_live
            b, f = _q(qs, "b", ""), _q(qs, "f", "")
            if b and f:
                t = lab_live.text(b, f)
                return _r(200, {"text": t}) if t else _r(404, {"error": "not found"})
            return _r(200, lab_live.listing())
        if p == "/api/lab":
            pass  # os, re are imported at the top of this file
            d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab_results")
            f = _q(qs, "f", "")
            if f:
                if not re.fullmatch(r"[A-Za-z0-9_.-]+\.md", f) or not os.path.isfile(os.path.join(d, f)):
                    return _r(404, {"error": "not found"})
                return _r(200, {"name": f, "text": open(os.path.join(d, f), encoding="utf-8", errors="replace").read()[:200000]})
            fs = sorted(((os.path.getmtime(os.path.join(d, x)), x) for x in os.listdir(d) if x.endswith(".md")), reverse=True) if os.path.isdir(d) else []
            return _r(200, {"files": [{"name": x, "mtime": int(t * 1000)} for t, x in fs]})
        if p == "/api/inbox":  # 24h Alert Inbox (pump_live.INBOX); ?day=<ms of the owner's local midnight> for the daily hit-rate
            import pump_live as PL
            return _r(200, PL.inbox_view(_q(qs, "day", None, float)))
        if p == "/api/inbox/tick" and method == "POST":
            import pump_live as PL
            return _r(200, {"ok": PL.inbox_tick(data.get("id", 0), data.get("on", True))})
        if p == "/api/onchain/ai":  # wallet-to-wallet flow explained by AI (real transfer rows only)
            import onchain
            return _r(200, onchain.ai_wallets(sym, agents.keys()))
        if p.startswith("/api/research/"):  # Pump Research (real CoinDCX candles), pump_research.handle
            import pump_research
            try:
                st, obj = pump_research.handle(p, qs)
            except (TypeError, ValueError):
                return _r(400, {"error": "bad parameters"})
            return _r(st, obj)
        if p == "/api/narr/detail":
            import narr_track, app_tools
            return _r(200, narr_track.detail(_q(qs, "id", ""), app_tools._rows()))
        if p == "/api/signals/stats":
            import unusual_log
            return _r(200, unusual_log.signal_stats(_q(qs, "win", 20, float)))
        if p == "/api/narr/winrate":
            import narr_track
            return _r(200, narr_track.winrate(_q(qs, "days", 90, float), True, _q(qs, "win", 20, float)))
        if p == "/api/narr/coin":
            import narr_track
            return _r(200, narr_track.coin_days(_q(qs, "sym", "")))
        if p == "/api/sim":  # what-if: Rs capital at lev x on every judged catch (table = unusual_events | signal_events)
            import unusual_log
            tbl = _q(qs, "table", "unusual_events")
            if tbl not in ("unusual_events", "signal_events"):
                return _r(400, {"error": "bad table"})
            o = unusual_log.simulate(tbl, _q(qs, "cap", 200, float), _q(qs, "lev", 5, float), int(_q(qs, "tp", 20, float)), int(_q(qs, "sl", 5, float)))
            o["coins"] = o["coins"][:60]
            return _r(200, o)
        if p == "/api/unusual/stats":
            import unusual_log
            return _r(200, unusual_log.summary(_q(qs, "win", 20, float)))
        if p == "/api/calls":  # check a signal group's calls on real candles (calls_log.py)
            import calls_log
            try:
                if method == "POST" and data.get("delete"):
                    calls_log.delete(data["delete"])
                elif method == "POST":
                    calls_log.add(data.get("sym"), data.get("side"), data.get("entry"), [data.get("tp1"), data.get("tp2"), data.get("tp3")], data.get("sl"), data.get("ts"), data.get("grp", ""), data.get("note", ""))
                    calls_log.refresh()
                else:
                    threading.Thread(target=calls_log.refresh, daemon=True).start()
            except (ValueError, TypeError) as e:
                return _r(400, {"error": str(e)})
            return _r(200, calls_log.listing())
        if p == "/api/notify/prefs":
            import notify_tg
            if method == "POST":
                try:
                    return _r(200, notify_tg.set_pref(str(data.get("kind", "")), bool(data.get("on"))))
                except ValueError as e:
                    return _r(400, {"error": str(e)})
            return _r(200, dict(notify_tg.prefs(), status=notify_tg.status()))
        if p == "/api/ages":  # when each data source was last refreshed (unix seconds), for the "updated X ago" line on pages
            import market_live
            t = time.time()
            v = market_live.view()
            ages = {"board": (t - v["age_s"]) if v.get("age_s") is not None else None}
            for key, name in (("narr", "narratives"), ("narr_coins", "narr_coins")):
                c = news._CACHE.get(key)
                ages[name] = c[0] if c else None
            return _r(200, ages)
        if p == "/api/security":  # read-only checklist of this machine (owner only)
            import sec_check
            return _r(200, sec_check.run(str({kk.lower(): v for kk, v in headers.items()}.get("x-forwarded-proto", "")).lower() == "https"))
        if p == "/api/export/info":
            import unusual_log
            return _r(200, unusual_log.info())
        if p == "/api/export":
            import unusual_log
            try:
                return _r(200, unusual_log.export(_q(qs, "name", ""), _q(qs, "since", 0, float)))
            except ValueError as e:
                return _r(400, {"error": str(e)})
        if p == "/api/export/clear" and method == "POST":
            import unusual_log
            try:
                return _r(200, {"deleted": unusual_log.clear(str(data.get("name", "")), data.get("before"))})
            except ValueError as e:
                return _r(400, {"error": str(e)})
        if p == "/api/export/logging" and method == "POST":
            store.kv_set("unusual_log", "1" if data.get("on", True) else "0")
            return _r(200, {"ok": True})
        if p == "/api/unusual":  # Unusual coins page, live CoinDCX board
            import app_tools
            return _r(200, app_tools.unusual_page(_q(qs, "vx", 3, float), _q(qs, "c60", 2, float), _q(qs, "minq", 100000, float)))
        if p == "/api/narr/history":
            return _r(200, store.narr_hist(_q(qs, "id", ""), _q(qs, "days", 30, float)))
        if p == "/api/narratives":
            return _r(200, news.narratives())
        if p == "/api/calendar":
            return _r(200, news.calendar())
        if p == "/api/journal":
            if method == "POST":
                return _r(200, {"id": store.journal_add(data)})
            if method == "DELETE":
                store.journal_del(_q(qs, "id", 0, int))
                return _r(200, {"ok": True})
            return _r(200, store.journal_list())
        for name, default in (("drawings", []), ("settings", {}), ("watchlist", [])):
            if p == "/api/" + name:
                if method == "POST":
                    store.kv_set(name, data.get("value", data))
                    return _r(200, {"ok": True})
                if method == "DELETE":
                    store.kv_set(name, default)
                    return _r(200, {"ok": True})
                return _r(200, store.kv_get(name, default))
        if p == "/api/agents":
            if method == "POST":
                return _r(200, {"id": store.agent_save(data)})
            if method == "DELETE":
                store.agent_del(_q(qs, "id", 0, int))
                return _r(200, {"ok": True})
            return _r(200, store.agents_list())
        if p == "/api/agents/link" and method == "POST":
            store.link(data["a"], data["b"], data.get("on", True))
            return _r(200, {"ok": True})
        if p == "/api/ask" and method == "POST":
            return _r(200, agents.ask(data["agent"], str(data.get("text", ""))[:2000], data.get("ctx")))
        if p == "/api/health":
            return _r(200, _sys_health())
        if p == "/api/admin/password" and method == "POST":
            if not auth.check_password(str(data.get("current", ""))):
                raise ValueError("current password is wrong")
            auth.set_password(str(data.get("password", "")))
            return _r(200, {"ok": True})
        return _r(404, {"error": "not found"})
    except ValueError as e:
        return _r(400, {"error": str(e)})
    except Exception as e:  # never leak a traceback
        return _r(500, {"error": f"{type(e).__name__}: {e}"[:200]})
