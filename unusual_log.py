"""Saves the Unusual-coins list every 5 min (owner wants it: ideas to improve the system, kept until he downloads and clears it in Settings > Saved data).
unusual_log    = one row per unusual coin per snapshot (price, volume x, moves, flow, tag, why)
unusual_events = first time a coin turns unusual (none in the last 6h); after 24h the REAL CoinDCX 15m candles give max_gain / max_dd after it (final).
Also: export / clear for every saved table (narrative history, narrative events, unusual log/events). Switch: kv `unusual_log` ('0' = off), default ON."""
import json, threading, time
import store

TABLES = ("narr_hist", "narr_events", "narr_members", "unusual_log", "unusual_events")
EVERY = 300


def _db():
    d = store.db()
    d.execute("CREATE TABLE IF NOT EXISTS unusual_log(ts INTEGER, sym TEXT, px REAL, vx REAL, c5 REAL, c60 REAL, c240 REAL, c1440 REAL, f1 REAL, f24 REAL, up_lo REAL, q24 REAL, tag TEXT, why TEXT)")
    d.execute("CREATE INDEX IF NOT EXISTS unusual_log_i ON unusual_log(ts)")
    d.execute("CREATE TABLE IF NOT EXISTS unusual_events(id INTEGER PRIMARY KEY, sym TEXT, ts INTEGER, px REAL, vx REAL, c60 REAL, up_lo REAL, tag TEXT, why TEXT, max_gain REAL, max_dd REAL, final INTEGER DEFAULT 0)")
    d.execute("CREATE TABLE IF NOT EXISTS narr_events(id INTEGER PRIMARY KEY, nid TEXT, name TEXT, ts INTEGER, chg REAL, members TEXT, result TEXT, final INTEGER DEFAULT 0)")
    d.execute("CREATE TABLE IF NOT EXISTS narr_members(ts INTEGER, nid TEXT, sym TEXT, px REAL, c60 REAL)")
    return d


def snapshot(rows, now=None):
    """rows = app_tools.unusual_page()['rows']"""
    now = int(now or time.time())
    d = _db()
    for r in rows:
        why = "; ".join(r.get("why") or [])
        d.execute("INSERT INTO unusual_log VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (now, r["sym"], r.get("px"), r.get("vx"), r.get("c5"), r.get("c60"), r.get("c240"), r.get("c1440"), r.get("f1"), r.get("f24"), r.get("up_lo"), r.get("q24"), r.get("tag"), why))
        last = d.execute("SELECT MAX(ts) FROM unusual_events WHERE sym=?", (r["sym"],)).fetchone()[0]
        if not last or now - last > 6 * 3600:
            d.execute("INSERT INTO unusual_events(sym,ts,px,vx,c60,up_lo,tag,why) VALUES(?,?,?,?,?,?,?,?)", (r["sym"], now, r.get("px"), r.get("vx"), r.get("c60"), r.get("up_lo"), r.get("tag"), why))
    d.commit()


def judge_events(now=None, fetch=None):
    now = now or time.time()
    if fetch is None:
        import pump_research
        fetch = pump_research.candles
    d = _db()
    for e in d.execute("SELECT * FROM unusual_events WHERE final=0 AND ts<?", (int(now) - 86400,)).fetchall():
        try:
            c = [x for x in fetch("B-%s_USDT" % e["sym"], e["ts"], e["ts"] + 86400, 15) if x[0] >= e["ts"]]
            if not c or not e["px"]:
                continue
            g = round((max(x[2] for x in c) / e["px"] - 1) * 100, 1)
            dd = round((min(x[3] for x in c) / e["px"] - 1) * 100, 1)
            d.execute("UPDATE unusual_events SET max_gain=?, max_dd=?, final=1 WHERE id=?", (g, dd, e["id"]))
            d.commit()
        except Exception:
            continue


def _loop():
    import app_tools, market_live
    n = 0
    while True:
        try:
            if str(store.kv_get("unusual_log", "1")) != "0":
                market_live.touch()  # keeps the live board refreshing even when the app is closed
                u = app_tools.unusual_page()
                if not u.get("warming") and u["rows"]:
                    snapshot(u["rows"])
                n += 1
                if n % 12 == 0:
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


def clear(name, before=None):
    """delete rows (before = unix ts, None = all). Only the tables above."""
    if name not in TABLES:
        raise ValueError("unknown table")
    d = _db()
    cur = d.execute("DELETE FROM %s WHERE ts<?" % name, (int(before if before is not None else time.time() + 10),))
    d.commit()
    return cur.rowcount
