"""Saves the Unusual-coins list every 5 min (owner wants it: ideas to improve the system, kept until he downloads and clears it in Settings > Saved data).
unusual_log    = one row per unusual coin per snapshot (price, volume x, moves, flow, tag, why)
unusual_events = first time a coin turns unusual (none in the last 6h); after 24h the REAL CoinDCX 15m candles give max_gain / max_dd after it (final).
Also: export / clear for every saved table (narrative history, narrative events, unusual log/events). Switch: kv `unusual_log` ('0' = off), default ON."""
import json, threading, time
import store

TABLES = ("narr_hist", "narr_events", "narr_members", "unusual_events", "signal_events")
LINES = (20, 30, 40, 50)
EVERY = 60


def _db():
    d = store.db()
    d.execute("DROP TABLE IF EXISTS unusual_log")  # was a 5-minute log, owner wants events only
    d.execute("CREATE TABLE IF NOT EXISTS unusual_events(id INTEGER PRIMARY KEY, sym TEXT, ts INTEGER, px REAL, vx REAL, c60 REAL, up_lo REAL, tag TEXT, why TEXT, max_gain REAL, max_dd REAL, final INTEGER DEFAULT 0, start_h REAL, peak_h REAL)")
    for col in ("start_h REAL", "peak_h REAL"):
        try:
            d.execute("ALTER TABLE unusual_events ADD COLUMN " + col)
        except Exception:
            pass
    d.execute("CREATE TABLE IF NOT EXISTS signal_events(id INTEGER PRIMARY KEY, kind TEXT, sym TEXT, ts INTEGER, px REAL, why TEXT, side TEXT, max_gain REAL, max_dd REAL, final INTEGER DEFAULT 0, start_h REAL, peak_h REAL)")
    d.execute("CREATE TABLE IF NOT EXISTS narr_events(id INTEGER PRIMARY KEY, nid TEXT, name TEXT, ts INTEGER, chg REAL, members TEXT, result TEXT, final INTEGER DEFAULT 0)")
    d.execute("CREATE TABLE IF NOT EXISTS narr_members(ts INTEGER, nid TEXT, sym TEXT, px REAL, c60 REAL)")
    return d


def snapshot(rows, now=None):
    """rows = app_tools.unusual_page()['rows']. Saves ONLY the first catch of a coin (none in the last 6h) - not every 5 minutes."""
    now = int(now or time.time())
    d = _db()
    for r in rows:
        why = "; ".join(r.get("why") or [])
        last = d.execute("SELECT MAX(ts) FROM unusual_events WHERE sym=?", (r["sym"],)).fetchone()[0]
        if not last or now - last > 6 * 3600:
            d.execute("INSERT INTO unusual_events(sym,ts,px,vx,c60,up_lo,tag,why) VALUES(?,?,?,?,?,?,?,?)", (r["sym"], now, r.get("px"), r.get("vx"), r.get("c60"), r.get("up_lo"), r.get("tag"), why))
            d.commit()
            try:
                import notify_tg
                notify_tg.unusual(r["sym"], r.get("px"), r.get("tag"), why, now)
            except Exception:
                pass
    d.commit()


def _judge_table(table, now=None, fetch=None):
    now = now or time.time()
    if fetch is None:
        import pump_research
        fetch = pump_research.candles
    d = _db()
    for e in d.execute("SELECT * FROM %s WHERE final=0 AND ts<?" % table, (int(now) - 86400,)).fetchall():
        try:
            c = [x for x in fetch("B-%s_USDT" % e["sym"], e["ts"], e["ts"] + 86400, 15) if x[0] >= e["ts"]]
            if not c or not e["px"]:
                continue
            pk = max(c, key=lambda x: x[2])
            g = round((pk[2] / e["px"] - 1) * 100, 1)
            dd = round((min(x[3] for x in c) / e["px"] - 1) * 100, 1)
            seg = [x for x in c if x[0] <= pk[0]]
            m = min(x[3] for x in seg)
            st = [x for x in seg if x[3] <= m * 1.005][-1]  # last candle at the base before the peak = start of the pump
            d.execute("UPDATE %s SET max_gain=?, max_dd=?, start_h=?, peak_h=?, final=1 WHERE id=?" % table, (g, dd, round((st[0] - e["ts"]) / 3600, 1), round((pk[0] - e["ts"]) / 3600, 1), e["id"]))
            d.commit()
        except Exception:
            continue


def judge_events(now=None, fetch=None):
    _judge_table("unusual_events", now, fetch)
    _judge_table("signal_events", now, fetch)


def signal(kind, sym, px, why="", side="long", ts=None):
    """every alert / signal the app sends (pump alerts, script alerts) is saved here and judged after 24h on real candles. Never raises."""
    try:
        import re as _re
        sym = str(sym).upper()
        sym = sym[2:] if sym.startswith("B-") else sym
        sym = _re.sub(r"(USDT|/|-|_)", "", sym)
        if not sym or not px:
            return
        d = _db()
        d.execute("INSERT INTO signal_events(kind,sym,ts,px,why,side) VALUES(?,?,?,?,?,?)", (str(kind)[:40], sym, int(ts or time.time()), float(px), str(why)[:200], side))
        d.commit()
    except Exception:
        pass


def gainers(rows, now=None):
    """coins that just entered the top-10 of 24h gainers (liquid coins only). First run only seeds the list (no flood). Each new one is saved as a signal (kind GAINER) and sent to Telegram."""
    now = now or time.time()
    seen = json.loads(store.kv_get("gainer_seen", "null") or "null")
    top = sorted([r for r in rows if (r.get("q24") or 0) >= 500000 and (r.get("c1440") or 0) > 0], key=lambda r: -r["c1440"])[:10]
    first = seen is None
    seen = {k: v for k, v in (seen or {}).items() if now - v < 12 * 3600}
    new = []
    for r in top:
        if r["sym"] not in seen:
            new.append(r)
        seen[r["sym"]] = seen.get(r["sym"], now)
    store.kv_set("gainer_seen", json.dumps(seen))
    if first:
        return []
    for r in new:
        signal("GAINER", r["sym"], r.get("px"), "24h %+.1f%%" % r["c1440"], ts=now)
        try:
            import notify_tg
            notify_tg.gainer(r["sym"], r.get("px"), r["c1440"], now)
        except Exception:
            pass
    return [r["sym"] for r in new]


def _loop():
    import app_tools, market_live
    n = 0
    while True:
        try:
            if str(store.kv_get("unusual_log", "1")) != "0":
                market_live.touch()  # keeps the live board refreshing even when the app is closed
                gainers(market_live.view()["rows"])
                u = app_tools.unusual_page()
                if not u.get("warming") and u["rows"]:
                    snapshot(u["rows"])
                n += 1
                if n % 60 == 0:
                    judge_events()
        except Exception:
            pass
        time.sleep(EVERY)


def start():
    threading.Thread(target=_loop, daemon=True, name="unusual-log").start()


def info():
    d = _db()
    out = []
    for t in TABLES:
        n, a, b = d.execute("SELECT COUNT(*), MIN(ts), MAX(ts) FROM %s" % t).fetchone()
        out.append({"name": t, "rows": n, "from": a, "to": b})
    return {"tables": out, "logging": str(store.kv_get("unusual_log", "1")) != "0"}


def export(name, since=0, limit=200000):
    if name not in TABLES:
        raise ValueError("unknown table")
    d = _db()
    cur = d.execute("SELECT * FROM %s WHERE ts>=? ORDER BY ts LIMIT ?" % name, (int(since), int(limit)))
    cols = [x[0] for x in cur.description]
    return {"name": name, "cols": cols, "rows": [list(r) for r in cur.fetchall()]}


def _add(key, add):
    t = json.loads(store.kv_get(key, "{}") or "{}")
    for k, v in add.items():
        t[k] = t.get(k, 0) + v
    store.kv_set(key, json.dumps(t))


def totals():
    """counts of rows that were cleared from the server (so pie / hit rate keep them): {'u20': n pumped>=20%, 'un': judged, ...}"""
    return json.loads(store.kv_get("cleared_totals", "{}") or "{}")


def clear(name, before=None):
    """Clear = delete from the server after he downloaded. The pie / hit rates must NOT reset, so finished events are first counted into small totals (kv cleared_totals):
    narr_events -> n{line}_{class}; unusual_events -> un, u{line} (pumped at that line). Unfinished events (not judged yet) are kept. narr_hist / narr_members just go."""
    if name not in TABLES:
        raise ValueError("unknown table")
    d = _db()
    cut = int(before if before is not None else time.time() + 10)
    if name == "narr_events":
        import narr_track
        add = {}
        for r in d.execute("SELECT * FROM narr_events WHERE final=1 AND ts<?", (cut,)).fetchall():
            res = json.loads(r["result"] or "{}")
            al = res.get("all")
            if not al:
                continue
            best = max(al, key=lambda j: j["gain_after"])
            for w in LINES:
                k = "n%d_%s" % (w, narr_track.classify(best, w))
                add[k] = add.get(k, 0) + 1
        _add("cleared_totals", add)
        cur = d.execute("DELETE FROM narr_events WHERE final=1 AND ts<?", (cut,))
    elif name == "unusual_events":
        add = {}
        for r in d.execute("SELECT * FROM unusual_events WHERE final=1 AND ts<?", (cut,)).fetchall():
            add["un"] = add.get("un", 0) + 1
            for w in LINES:
                if (r["max_gain"] or 0) >= w:
                    add["u%d" % w] = add.get("u%d" % w, 0) + 1
        _add("cleared_totals", add)
        cur = d.execute("DELETE FROM unusual_events WHERE final=1 AND ts<?", (cut,))
    elif name == "signal_events":
        add = {}
        for r in d.execute("SELECT * FROM signal_events WHERE final=1 AND ts<?", (cut,)).fetchall():
            add["sg"] = add.get("sg", 0) + 1
            for w in LINES:
                if (r["max_gain"] or 0) >= w:
                    add["s%d" % w] = add.get("s%d" % w, 0) + 1
        _add("cleared_totals", add)
        cur = d.execute("DELETE FROM signal_events WHERE final=1 AND ts<?", (cut,))
    else:
        cur = d.execute("DELETE FROM %s WHERE ts<?" % name, (cut,))
    d.commit()
    return cur.rowcount


def summary(win=20.0):
    """track record of the Unusual list: of the judged catches, how many pumped >= win% within 24h, after how many hours the pump started, how much."""
    d = _db()
    rows = d.execute("SELECT * FROM unusual_events WHERE final=1 ORDER BY ts DESC").fetchall()
    pend = d.execute("SELECT COUNT(*) FROM unusual_events WHERE final=0").fetchone()[0]
    t = totals()
    n = len(rows) + int(t.get("un", 0))
    hit = [r for r in rows if (r["max_gain"] or 0) >= win] 
    k = "u%d" % int(win)
    npump = len(hit) + int(t.get(k, 0))
    sh = sorted(r["start_h"] for r in hit if r["start_h"] is not None)
    return {"win_line": win, "judged": n, "pumped": npump, "no_pump": n - npump, "pending": pend, "hit_rate": round(npump / n * 100, 1) if n else None,
            "median_start_h": sh[len(sh) // 2] if sh else None,
            "recent": [{"sym": r["sym"], "ts": r["ts"], "why": r["why"], "tag": r["tag"], "pumped": (r["max_gain"] or 0) >= win, "max_gain": r["max_gain"], "start_h": r["start_h"], "peak_h": r["peak_h"]} for r in rows[:30]]}


def signal_stats(win=20.0):
    d = _db()
    t = totals()
    rows = d.execute("SELECT * FROM signal_events WHERE final=1 ORDER BY ts DESC").fetchall()
    pend = d.execute("SELECT COUNT(*) FROM signal_events WHERE final=0").fetchone()[0]
    kinds = {}
    for r in rows:
        k = kinds.setdefault(r["kind"], {"n": 0, "hit": 0, "st": []})
        k["n"] += 1
        if (r["max_gain"] or 0) >= win:
            k["hit"] += 1
            if r["start_h"] is not None:
                k["st"].append(r["start_h"])
    out = [{"kind": k, "judged": v["n"], "pumped": v["hit"], "hit_rate": round(v["hit"] / v["n"] * 100, 1), "median_start_h": sorted(v["st"])[len(v["st"]) // 2] if v["st"] else None} for k, v in kinds.items()]
    n = len(rows) + int(t.get("sg", 0))
    hit = sum(v["hit"] for v in kinds.values()) + int(t.get("s%d" % int(win), 0))
    return {"win_line": win, "judged": n, "pumped": hit, "hit_rate": round(hit / n * 100, 1) if n else None, "pending": pend, "by_kind": out,
            "recent": [{"kind": r["kind"], "sym": r["sym"], "ts": r["ts"], "side": r["side"], "max_gain": r["max_gain"], "max_dd": r["max_dd"], "start_h": r["start_h"]} for r in rows[:30]]}
