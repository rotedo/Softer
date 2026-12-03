"""Unusual coins: exact time a coin was FIRST caught as EARLY. Only this one thing, only EARLY coins.
To change what it covers, edit ONLY_EARLY / GAP below. Wired in by 3 lines in app_tools.unusual_page (stamp) and app.html (shows r.first_ts).
Already-seen coins: first time is back-filled from the saved unusual_events table (first catch, kept 6h); survives restart (kv 'unusual_seen')."""
import time

ONLY_EARLY = True      # False = stamp LATE coins too
GAP = 20 * 60          # coin missing from the list longer than this = new run, new time
_SEEN = {}


def _first_seen(sym, now):
    global _SEEN
    if not _SEEN:
        try:
            import store
            _SEEN = store.kv_get("unusual_seen", {}) or {}
        except Exception:
            _SEEN = {}
    e = _SEEN.get(sym)
    if e and now - e["last"] <= GAP:
        e["last"] = now
        return e["first"]
    first, prev = now, now
    try:  # after a restart / long gap: the saved first catch (unusual_events, kept in the database) is the truth if it is recent
        import unusual_log
        r = unusual_log._db().execute("SELECT MAX(ts) FROM unusual_events WHERE sym=?", (sym,)).fetchone()[0]
        if r and now - r < 6 * 3600:
            first = r
    except Exception:
        pass
    _SEEN[sym] = {"first": first, "last": now}
    return first


def stamp(rows, now=None):
    """adds first_ts (unix seconds) to each EARLY row of unusual_page()['rows']; returns now"""
    now = int(now or time.time())
    for r in rows:
        if not ONLY_EARLY or r.get("tag") == "EARLY":
            r["first_ts"] = _first_seen(r["sym"], now)
    for k in [k for k, v in _SEEN.items() if now - v["last"] > 86400]:
        del _SEEN[k]
    try:
        import store
        store.kv_set("unusual_seen", _SEEN)
    except Exception:
        pass
    return now
