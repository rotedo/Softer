"""Telegram alerts for the new signals (Unusual coins, new hot narrative, new top gainers). Each kind has an on/off switch in Settings (kv notify_prefs).
Daily cap per kind so Telegram never floods. Time is always written exactly (12-hour clock, IST) plus how long ago."""
import json, time
import store

KINDS = ("unusual", "narr", "gainers", "setup10", "spike", "pump", "renko", "entry")
NAMES = {"unusual": "Unusual coins (naya coin pakda gaya)", "narr": "Naya hot narrative", "gainers": "Naye top gainers (top-10 mein aaye)",
         "setup10": "10% target setup (Lab page scanner)", "spike": "SPIKE (kuch minute me tez chaal)", "pump": "PUMP system ke saare message",
         "renko": "RENKO pattern (5m aur 15m, 100 coins)",
         "entry": "ENTRY setup (2-3 din swing, min 12% target, 200 EMA + RSI + 1h Renko)"}
# 11 Dec 2026: owner asked to switch these OFF IN CODE (the UI switches did not stop them). Only "renko" and "entry" stay alive.
# To bring one back: remove it from HARD_OFF (script alerts: set HARD_OFF_SCRIPTS = False).
HARD_OFF = ("unusual", "narr", "gainers", "setup10", "spike", "pump")
HARD_OFF_SCRIPTS = True
CAP = 30                                   # per day per kind (the 4 original kinds)
CAPS = {"renko": 100, "entry": 20, "spike": None, "pump": None}   # None = no daily cap (they never had one)


def _spike_on():
    try:
        return bool(((store.kv_get("screener_cfg", {}) or {}).get("spike") or {}).get("on", True))
    except Exception:
        return True


def _pump_on():
    try:
        import sys
        m = sys.modules.get("pump_live")
        return bool(m.is_on()) if m else bool(store.kv_get("pump_live", False))
    except Exception:
        return False


def _script_on(sid):
    """read FRESH from the saved scripts each time: a script switched off in the middle of a long scan must stop at once"""
    try:
        return any(int(x["id"]) == int(sid) and bool(x.get("on")) for x in (store.scripts_get() or []))
    except Exception:
        return False


def prefs():
    try:
        d = json.loads(store.kv_get("notify_prefs", "{}") or "{}")
    except Exception:
        d = {}
    out = {k: bool(d.get(k, True)) for k in KINDS}
    out["spike"], out["pump"] = _spike_on(), _pump_on()      # these two ARE the SPIKE setting and the pump scanner switch
    for k in HARD_OFF:
        out[k] = False
    return out


def set_pref(kind, on):
    on = bool(on)
    if str(kind).startswith("script:"):
        import screener
        if not screener.set_script_on(int(kind[7:]), on):
            raise ValueError("unknown script")
        return prefs()
    if kind not in KINDS:
        raise ValueError("unknown kind")
    if kind == "spike":
        got = store.kv_get("screener_cfg", {}) or {}
        got["spike"] = dict(got.get("spike") or {}, on=on)
        store.kv_set("screener_cfg", got)
    elif kind == "pump":
        try:
            import pump_live
            pump_live.set_on(on)
        except Exception:
            store.kv_set("pump_live", on)
    else:
        try:
            d = json.loads(store.kv_get("notify_prefs", "{}") or "{}")
        except Exception:
            d = {}
        d[kind] = on
        store.kv_set("notify_prefs", json.dumps(d))
    return prefs()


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


def listing():
    """rows of the Alerts page: every alert type + every screener script, each with its ON/OFF and the last attempt"""
    pr, last = prefs(), status()["last"]
    rows = []
    for k in KINDS:
        info = ""
        if k == "renko":
            try:
                r = store.kv_get("renko_status", {}) or {}
                info = ("%d coins, aakhri scan %s, aaj %d alert" % (r.get("coins", 0), when(r["last_scan"]) if r.get("last_scan") else "abhi nahi hua", r.get("today", 0))) + (", error: " + r["err"] if r.get("err") else "")
            except Exception:
                pass
        if k == "entry":
            try:
                r = store.kv_get("entry_status", {}) or {}
                info = ("%d coins, aakhri scan %s, aaj %d alert" % (r.get("coins", 0), when(r["last_scan"]) if r.get("last_scan") else "abhi nahi hua", r.get("today", 0))) + (", error: " + r["err"] if r.get("err") else "")
            except Exception:
                pass
        rows.append({"kind": k, "name": NAMES[k], "on": pr[k], "last": last.get(k), "info": info})
    try:
        for x in store.scripts_get() or []:
            k = "script:%s" % x["id"]
            rows.append({"kind": k, "name": "Script: %s (%s)" % (x.get("name"), x.get("tf")), "on": bool(x.get("on")), "last": last.get(k), "info": ""})
    except Exception:
        pass
    return rows


def send(kind, text, check=None):
    """-> True if sent. Never raises. THE one place that decides: the switch is read right now, at send time (check() = an extra last-moment test)."""
    try:
        sc = str(kind).startswith("script:")
        if kind in HARD_OFF or (sc and HARD_OFF_SCRIPTS):
            _note(kind, "off (code)")
            return False
        on = _script_on(kind[7:]) if sc else bool(prefs().get(kind))
        if on and check is not None:
            on = bool(check())
        if not on:
            _note(kind, "off (switch)")
            return False
        cap = None if sc else CAPS.get(kind, CAP)
        if cap is not None:
            day = time.strftime("%Y%m%d", time.gmtime(time.time() + 19800))
            key = "notify_cnt_%s" % kind
            c = json.loads(store.kv_get(key, "{}") or "{}")
            if c.get("d") != day:
                c = {"d": day, "n": 0}
            if c["n"] >= cap:
                _note(kind, "cap %d/day reached" % cap)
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
