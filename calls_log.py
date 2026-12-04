"""Check a Telegram signal group honestly: the owner types each call (coin, long/short, entry, TP1..3, SL, time it was posted); real CoinDCX candles then say
- was the price really near the entry when the call was posted (a call posted AFTER the target was already hit is fake / late),
- did the entry price ever trade, and what came first afterwards: TP or SL (one candle touching both = SL counted first),
- how far price went for / against the call.
Saved forever (tiny). Judged again on every open until it is final (TP or SL hit, or 7 days)."""
import json, time
import store

MAXD = 7


def _db():
    d = store.db()
    d.execute("CREATE TABLE IF NOT EXISTS group_calls(id INTEGER PRIMARY KEY, ts INTEGER, sym TEXT, side TEXT, entry REAL, tps TEXT, sl REAL, grp TEXT, note TEXT, result TEXT, final INTEGER DEFAULT 0)")
    return d


def add(sym, side, entry, tps, sl, ts=None, grp="", note=""):
    sym = str(sym).upper().replace("USDT", "").replace("/", "").replace("-", "").strip()
    side = "short" if str(side).lower().startswith("s") else "long"
    entry, sl = float(entry), float(sl)
    tps = sorted({float(x) for x in tps if x not in (None, "", 0)}, reverse=(side == "short"))
    if not sym or entry <= 0 or sl <= 0 or not tps:
        raise ValueError("coin, entry, SL and at least one TP are needed")
    if side == "long" and not (sl < entry < tps[0]):
        raise ValueError("long: SL < entry < TP chahiye")
    if side == "short" and not (tps[0] < entry < sl):
        raise ValueError("short: TP < entry < SL chahiye")
    d = _db()
    cur = d.execute("INSERT INTO group_calls(ts,sym,side,entry,tps,sl,grp,note) VALUES(?,?,?,?,?,?,?,?)", (int(ts or time.time()), sym, side, entry, json.dumps(tps), sl, str(grp)[:40], str(note)[:120]))
    d.commit()
    return cur.lastrowid


def judge(c, call, now=None):
    """c = real 5m candles [[t,o,h,l,c,v]] from a bit before the post to now. -> dict"""
    now = now or time.time()
    ts, side, entry, sl, tps = call["ts"], call["side"], call["entry"], call["sl"], json.loads(call["tps"]) if isinstance(call["tps"], str) else call["tps"]
    L = side == "long"
    hit_tp = lambda x, p: x[2] >= p if L else x[3] <= p
    hit_sl = lambda x: x[3] <= sl if L else x[2] >= sl
    before = [x for x in c if x[0] < ts]
    near = [x for x in c if ts - 600 <= x[0] <= ts + 600]
    out = {"checked_to": int(now)}
    if not c or not near:
        out.update(verdict="no_data", text="Is time par candle data nahi mila")
        return out
    # posted late? target already traded before the post
    late = [i + 1 for i, p in enumerate(tps) if any(hit_tp(x, p) for x in before[-12:])]  # last hour before post
    out["tp_before_post"] = late
    nlo, nhi = min(x[3] for x in near), max(x[2] for x in near)
    out["entry_near_at_post"] = nlo * 0.998 <= entry <= nhi * 1.002
    out["price_at_post"] = near[0][1]
    if late:
        out["flag"] = "Call post hone se pehle hi TP%s chhu chuka tha: call late thi" % ",".join(map(str, late))
    elif not out["entry_near_at_post"]:
        out["flag"] = "Post ke time price entry se door tha"
    after = [x for x in c if x[0] >= ts]
    fill = next((x for x in after if x[3] <= entry <= x[2]), None)
    if not fill:
        out.update(verdict="no_fill", text="Entry price ke baad tak trade hi nahi hui (entry nahi lagti)")
        return out
    out["fill_after_min"] = round((fill[0] - ts) / 60)
    run = [x for x in after if x[0] >= fill[0]]
    best = adverse = 0.0
    tp_hit, how, sl_h = {}, None, None
    for x in run:
        sl_now = hit_sl(x)
        for i, p in enumerate(tps):
            if str(i + 1) not in tp_hit and hit_tp(x, p) and not (sl_now and not tp_hit):
                tp_hit[str(i + 1)] = round((x[0] - ts) / 3600, 2)
        if sl_now and sl_h is None and not tp_hit:
            sl_h, how = round((x[0] - ts) / 3600, 2), "SL"
            break
        if sl_now and tp_hit:
            sl_h = round((x[0] - ts) / 3600, 2)
            break
        if tp_hit and len(tp_hit) == len(tps):
            break
    seg = run if how != "SL" else [x for x in run if x[0] <= ts + sl_h * 3600]
    if seg:
        best = max((x[2] / entry - 1) * 100 if L else (1 - x[3] / entry) * 100 for x in seg)
        adverse = min((x[3] / entry - 1) * 100 if L else (1 - x[2] / entry) * 100 for x in seg)
    out.update(tp_hit=tp_hit, sl_hit_h=sl_h, best_pct=round(best, 1), worst_pct=round(adverse, 1), age_h=round((now - ts) / 3600, 1))
    if tp_hit and (sl_h is None or sl_h > max(tp_hit.values())):
        out.update(verdict="tp", text="TP%s pehle laga" % ",".join(sorted(tp_hit)))
    elif sl_h is not None and not tp_hit:
        out.update(verdict="sl", text="SL pehle laga (%.1f ghante baad)" % sl_h)
    elif sl_h is not None:
        out.update(verdict="tp_then_sl", text="TP%s laga, phir SL (%.1f ghante baad)" % (",".join(sorted(tp_hit)), sl_h))
    else:
        out.update(verdict="open", text="Abhi na TP na SL, trade khuli hai")
    return out


def refresh(fetch=None, now=None, only_open=True):
    now = now or time.time()
    if fetch is None:
        import pump_research
        fetch = pump_research.candles
    d = _db()
    for r in d.execute("SELECT * FROM group_calls" + (" WHERE final=0" if only_open else "")).fetchall():
        r = dict(r)
        try:
            c = fetch("B-%s_USDT" % r["sym"], r["ts"] - 7200, int(min(now, r["ts"] + MAXD * 86400)), 5)
            res = judge(c, r, now)
        except Exception as e:
            res = {"verdict": "no_data", "text": "candle fetch fail: %s" % str(e)[:60]}
        fin = 1 if res.get("verdict") in ("tp", "sl", "tp_then_sl", "no_fill") and (res.get("verdict") != "tp" or len(res.get("tp_hit", {})) >= len(json.loads(r["tps"]))) or now - r["ts"] > MAXD * 86400 else 0
        d.execute("UPDATE group_calls SET result=?, final=? WHERE id=?", (json.dumps(res), fin, r["id"]))
        d.commit()


def listing():
    d = _db()
    rows = []
    for r in d.execute("SELECT * FROM group_calls ORDER BY ts DESC LIMIT 200").fetchall():
        res = json.loads(r["result"]) if r["result"] else None
        rows.append({"id": r["id"], "ts": r["ts"], "sym": r["sym"], "side": r["side"], "entry": r["entry"], "tps": json.loads(r["tps"]), "sl": r["sl"], "grp": r["grp"], "note": r["note"], "res": res})
    judged = [x for x in rows if x["res"] and x["res"].get("verdict") in ("tp", "sl", "tp_then_sl")]
    wins = sum(1 for x in judged if x["res"]["verdict"] == "tp")
    late = sum(1 for x in rows if x["res"] and x["res"].get("flag") and "late" in x["res"]["flag"])
    return {"rows": rows, "n": len(rows), "judged": len(judged), "tp_first": wins, "sl_first": len(judged) - wins, "win_rate": round(wins / len(judged) * 100, 1) if judged else None, "late_calls": late}


def delete(cid):
    _db().execute("DELETE FROM group_calls WHERE id=?", (int(cid),))
    _db().commit()
