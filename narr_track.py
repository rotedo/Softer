"""Narrative tracking (kept forever, owner allowed it): which coins were members of a HOT narrative on which day, and did the narrative really move.
event = a narrative that entered our hot list (top positive, no event for it in the last 24h). Members (CoinDCX coins) + their price at that moment are stored.
Judged later on REAL CoinDCX 15m candles (not stored): for the best member
  pre_move  = % the coin had already risen from its 24h low when the narrative turned hot
  gain_after = % from the entry price to the highest high in the next 3 days
  lead_h    = hours from entry to the start (lowest low before the peak) of the move. + = we were EARLY, - = narrative came that late
classes: early_win (gain_after >= WIN and pre_move < LATE), late_win (gain_after >= WIN, pre_move >= LATE; a late catch that still gave a big move counts as a WIN),
         ran_before (pre_move >= 30% and gain_after < WIN: the move was already over), no_pump (nothing)."""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
import store

WIN, LATE, WINDOW_D, MAX_MEMBERS = 20.0, 5.0, 3, 40
_LOCK = threading.Lock()
_BUSY = {"on": False}


def _db():
    d = store.db()
    d.execute("CREATE TABLE IF NOT EXISTS narr_events(id INTEGER PRIMARY KEY, nid TEXT, name TEXT, ts INTEGER, chg REAL, members TEXT, result TEXT, final INTEGER DEFAULT 0)")
    d.execute("CREATE TABLE IF NOT EXISTS narr_members(ts INTEGER, nid TEXT, sym TEXT, px REAL, c60 REAL)")
    d.execute("CREATE INDEX IF NOT EXISTS narr_members_i ON narr_members(sym, ts)")
    return d


def record(nid, name, chg, coins, now=None):
    """called every time the narrative -> coins list is rebuilt. coins = [{sym, px, c60, ...}] (all CoinDCX members). Never raises."""
    try:
        now = int(now or time.time())
        d = _db()
        coins = [c for c in coins if c.get("px")][:MAX_MEMBERS]
        d.executemany("INSERT INTO narr_members VALUES(?,?,?,?,?)", [(now, nid, c["sym"], c["px"], c.get("c60")) for c in coins])
        last = d.execute("SELECT MAX(ts) FROM narr_events WHERE nid=?", (nid,)).fetchone()[0]
        if coins and (not last or now - last > 86400):
            d.execute("INSERT INTO narr_events(nid,name,ts,chg,members) VALUES(?,?,?,?,?)", (nid, name, now, chg, json.dumps({c["sym"]: c["px"] for c in coins})))
            d.commit()
            try:
                import notify_tg
                notify_tg.narr(name, chg, [c["sym"] for c in coins], now)
            except Exception:
                pass
        d.commit()
    except Exception:
        pass


def judge(c, entry_ts, px0, win=WIN, late=LATE):
    """c = [[t,o,h,l,c,q],...] 15m candles around entry. -> dict or None"""
    pre = [x for x in c if entry_ts - 86400 <= x[0] < entry_ts]
    post = [x for x in c if entry_ts <= x[0] <= entry_ts + WINDOW_D * 86400]
    if not post or px0 <= 0:
        return None
    lo24 = min([x[3] for x in pre] or [px0])
    pre_move = (px0 / lo24 - 1) * 100 if lo24 > 0 else 0.0
    peak = max(post, key=lambda x: x[2])
    gain = (peak[2] / px0 - 1) * 100
    seg = [x for x in c if entry_ts - 86400 <= x[0] <= peak[0]]
    if seg:
        m = min(x[3] for x in seg)
        start = [x for x in seg if x[3] <= m * 1.005][-1]  # last candle still at the base, not the first flat one
    else:
        start = peak
    return {"pre_move": round(pre_move, 1), "gain_after": round(gain, 1), "lead_h": round((start[0] - entry_ts) / 3600, 1), "peak_t": peak[0]}


def classify(j, win=WIN, late=LATE):
    if j is None:
        return "no_pump"
    if j["gain_after"] >= win:
        return "late_win" if j["pre_move"] >= late else "early_win"
    return "ran_before" if j["pre_move"] >= 30 else "no_pump"


def evaluate(ev, now=None, fetch=None):
    """ev = row dict. -> result dict {cls, best, n, age_d}. fetch(pair,t0,t1,res) injectable for tests"""
    now = now or time.time()
    if fetch is None:
        import pump_research
        fetch = pump_research.candles
    mem = json.loads(ev["members"] or "{}")
    t1 = min(int(now), ev["ts"] + WINDOW_D * 86400 + 900)

    def one(kv):
        sym, px = kv
        try:
            j = judge(fetch("B-%s_USDT" % sym, ev["ts"] - 86400, t1, 15), ev["ts"], px)
        except Exception:
            return None
        return dict(j, sym=sym) if j else None
    with ThreadPoolExecutor(4) as ex:
        js = [j for j in ex.map(one, list(mem.items())) if j]
    if not js:
        return {"cls": "no_data", "n": 0}
    best = max(js, key=lambda j: j["gain_after"])
    return {"cls": classify(best), "best": best, "n": len(js), "movers": sorted([j["sym"] for j in js if j["gain_after"] >= WIN])[:8],
            "all": [{k: j[k] for k in ("sym", "pre_move", "gain_after", "lead_h")} for j in js]}  # every member kept so the win line can be re-checked at 30/40/50%


def refresh(now=None, fetch=None):
    """judge events older than 24h that are not final yet; final once older than 3 days. Runs in the background."""
    now = now or time.time()
    d = _db()
    rows = d.execute("SELECT * FROM narr_events WHERE final=0 AND ts<?", (int(now) - 86400,)).fetchall()
    for r in rows:
        r = dict(r)
        res = evaluate(r, now, fetch)
        fin = 1 if now - r["ts"] >= WINDOW_D * 86400 and res.get("cls") != "no_data" else 0
        d.execute("UPDATE narr_events SET result=?, final=? WHERE id=?", (json.dumps(res), fin, r["id"]))
        d.commit()


def _bg():
    if _BUSY["on"]:
        return
    _BUSY["on"] = True

    def run():
        try:
            refresh()
        except Exception:
            pass
        _BUSY["on"] = False
    threading.Thread(target=run, daemon=True).start()


def winrate(days=90, start=True, win=WIN):
    """pie data + event list. Starts a background judge of new events (answers at once with what is already judged)."""
    d = _db()
    if start:
        _bg()
    now = time.time()
    rows = d.execute("SELECT * FROM narr_events WHERE ts>? ORDER BY ts DESC", (int(now - days * 86400),)).fetchall()
    cnt = {"early_win": 0, "late_win": 0, "ran_before": 0, "no_pump": 0}
    ev, pending = [], 0
    for r in rows:
        res = json.loads(r["result"]) if r["result"] else None
        if not res or res.get("cls") not in cnt:
            pending += 1
            ev.append({"name": r["name"], "ts": r["ts"], "cls": "pending", "members": len(json.loads(r["members"] or "{}"))})
            continue
        al = res.get("all")
        if al:  # re-judge at the chosen win line (default 20%)
            best = max(al, key=lambda j: j["gain_after"])
            cls = classify(best, win)
            movers = sorted(j["sym"] for j in al if j["gain_after"] >= win)
        else:
            best, cls, movers = res.get("best"), res["cls"], res.get("movers")
        cnt[cls] += 1
        ev.append({"name": r["name"], "ts": r["ts"], "cls": cls, "best": best, "movers": movers[:8] if movers else [], "n_movers": len(movers or []), "final": bool(r["final"])})
    try:  # events cleared from the server earlier (Settings > Saved data) still count
        import unusual_log
        old = unusual_log.totals()
        for k in cnt:
            cnt[k] += int(old.get("n%d_%s" % (int(win), k), 0))
    except Exception:
        pass
    tot = sum(cnt.values())
    wins = cnt["early_win"] + cnt["late_win"]
    return {"counts": cnt, "judged": tot, "pending": pending, "win_rate": round(wins / tot * 100, 1) if tot else None,
            "win_line": win, "rule": "WIN = best CoinDCX member rose >= %d%% after the narrative turned hot (within %d days). late_win = it had already risen >= %d%% before (still counted as win). ran_before = move was over before. no_pump = nothing." % (win, WINDOW_D, LATE),
            "events": ev[:60]}


def coin_days(sym, days=60):
    """on which days this coin was a member of a hot narrative"""
    q = _db().execute("SELECT DISTINCT date(ts+19800,'unixepoch') d, nid FROM narr_members WHERE sym=? AND ts>? ORDER BY d DESC", (sym.upper(), int(time.time() - days * 86400))).fetchall()
    return [{"day": r["d"], "narrative": r["nid"]} for r in q]


_DET = {}


def detail(nid, rows, fetch=None, now=None):
    """tap on a narrative: its CoinDCX member coins now (from the live board rows), when this narrative last turned hot (our saved event) and, for each member,
    what we would have caught if we had bought when the narrative came: % now and highest % since then (real 15m candles, cached 5 min)."""
    now = now or time.time()
    c = _DET.get(nid)
    if c and now - c[0] < 900 and fetch is None:
        return c[1]
    import news
    try:
        d = json.loads(news._get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=%s&order=volume_desc&per_page=100&page=1" % nid, 12))
    except Exception as e:
        if c:
            return c[1]  # old answer is better than an error
        return {"error": ("CoinGecko ne abhi limit lagayi (HTTP 429), 1-2 min baad dobara tap karo" if "429" in str(e) else "CoinGecko: %s" % str(e)[:80])}
    have = {}
    for r in rows:
        have.setdefault(r["sym"].upper().lstrip("1000000").lstrip("1000"), r)
    mem = [(have[(x.get("symbol") or "").upper()], x) for x in d if (x.get("symbol") or "").upper() in have]
    ev = _db().execute("SELECT * FROM narr_events WHERE nid=? ORDER BY ts DESC LIMIT 1", (nid,)).fetchone()
    entry = json.loads(ev["members"] or "{}") if ev else {}
    ets = ev["ts"] if ev else None
    if fetch is None:
        import pump_research
        fetch = pump_research.candles

    def one(rx):
        r, x = rx
        o = {"sym": r["sym"], "px": r.get("px"), "c60": r.get("c60"), "c1440": r.get("c1440"), "vx": r.get("vx"), "q24": r.get("q24"), "mcap_rank": x.get("market_cap_rank")}
        p0 = entry.get(r["sym"])
        if p0 and r.get("px"):
            o["entry_px"] = p0
            o["now_pct"] = round((r["px"] / p0 - 1) * 100, 1)
            try:
                cs = [k for k in fetch("B-%s_USDT" % r["sym"], ets, int(now), 15) if k[0] >= ets - 900]
                if cs:
                    pk = max(cs, key=lambda k: k[2])
                    o["max_pct"] = round((pk[2] / p0 - 1) * 100, 1)
                    o["max_after_h"] = round((pk[0] - ets) / 3600, 1)
            except Exception:
                pass
        return o
    with ThreadPoolExecutor(4) as ex:
        coins = list(ex.map(one, mem[:40]))
    coins.sort(key=lambda o: -(o.get("max_pct") if o.get("max_pct") is not None else (o.get("c1440") or -999)))
    out = {"id": nid, "available": len(coins), "entry_ts": ets, "entry_ago_h": round((now - ets) / 3600, 1) if ets else None,
           "tracked": bool(ets), "coins": coins,
           "note": None if ets else "Ye narrative abhi hot list mein track nahi hua (ya cold hai): entry se % nahi, sirf abhi ka move dikhega."}
    if fetch is not None:
        _DET[nid] = (now, out)
    return out
