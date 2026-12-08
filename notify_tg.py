"""Telegram alerts for the new signals (Unusual coins, new hot narrative, new top gainers). Each kind has an on/off switch in Settings (kv notify_prefs).
Daily cap per kind so Telegram never floods. Time is always written exactly (12-hour clock, IST) plus how long ago."""
import json, time
import store

KINDS = ("unusual", "narr", "gainers", "setup10")
CAP = 30


def prefs():
    try:
        d = json.loads(store.kv_get("notify_prefs", "{}") or "{}")
    except Exception:
        d = {}
    return {k: bool(d.get(k, True)) for k in KINDS}


def set_pref(kind, on):
    if kind not in KINDS:
        raise ValueError("unknown kind")
    d = prefs()
    d[kind] = bool(on)
    store.kv_set("notify_prefs", json.dumps(d))
    return d


def when(ts):
    """'03 Dec, 02:15:30 PM' in IST"""
    return time.strftime("%d %b, %I:%M:%S %p", time.gmtime(ts + 19800))


def ago(sec):
    m = max(0, int(sec // 60))
    return "%d min" % m if m < 60 else "%d ghanta %d min" % (m // 60, m % 60)


def _note(kind, res):
    try:
        d = json.loads(store.kv_get("notify_last", "{}") or "{}")
        d[kind] = {"ts": int(time.time()), "res": res}
        store.kv_set("notify_last", json.dumps(d))
    except Exception:
        pass


def status():
    """what the Settings card shows: last try per kind + whether the catch loop is alive (so a silent failure is visible)"""
    try:
        last = json.loads(store.kv_get("notify_last", "{}") or "{}")
        hb = json.loads(store.kv_get("unusual_hb", "{}") or "{}")
        bot = json.loads(store.kv_get("tg_bot_hb", "{}") or "{}")
    except Exception:
        last, hb, bot = {}, {}, {}
    return {"last": last, "loop": hb, "bot": bot}


def send(kind, text):
    """-> True if sent. Never raises."""
    try:
        if not prefs().get(kind):
            _note(kind, "off (switch)")
            return False
        day = time.strftime("%Y%m%d", time.gmtime(time.time() + 19800))
        key = "notify_cnt_%s" % kind
        c = json.loads(store.kv_get(key, "{}") or "{}")
        if c.get("d") != day:
            c = {"d": day, "n": 0}
        if c["n"] >= CAP:
            _note(kind, "cap %d/day reached" % CAP)
            return False
        c["n"] += 1
        store.kv_set(key, json.dumps(c))
        import archive
        r = archive.tg_message(text)
        _note(kind, "sent" if r.get("ok") else "Telegram error: %s" % str(r.get("error"))[:100])
        return bool(r.get("ok"))
    except Exception as e:
        _note(kind, "error: %s" % str(e)[:100])
        return False


def unusual(sym, px, tag, why, ts):
    send("unusual", "UNUSUAL COIN %s [%s]\n%s\nPrice %s\nPakda gaya: %s (abhi)" % (sym, tag, why, px, when(ts)))


def narr(name, chg, coins, ts):
    cs = ", ".join(coins[:6])
    send("narr", "NAYA HOT NARRATIVE: %s (24h %+.1f%%)\nCoinDCX coins: %s\nHot hua: %s (abhi)" % (name, chg or 0, cs or "-", when(ts)))


def gainer(sym, px, c1440, ts):
    send("gainers", "NAYA TOP GAINER: %s +%.1f%% (24h)\nPrice %s\nTop-10 mein aaya: %s (abhi)" % (sym, c1440, px, when(ts)))
