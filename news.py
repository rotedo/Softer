"""Economic calendar + crypto headlines (titles and links only; ranking by keywords or Gemini)."""
import threading
import urllib.error
import json, os, time, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime

CAL_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
FEEDS = {"CoinDesk": "https://www.coindesk.com/arc/outboundfeeds/rss/", "Cointelegraph": "https://cointelegraph.com/rss"}
KEYS = ("fed", "cpi", "nfp", "etf", "hack", "sec ", "binance", "rate", "liquidat", "fomc", "inflation", "ban", "lawsuit", "exploit")
_CACHE = {}
_FAILED = {}
_SAVED = {"t": 0}


_CG = {"last": 0.0, "lock": threading.Lock()}
CG_GAP = 7.0  # CoinGecko free plan allows only ~10 calls a minute for the whole server: one call every 7 s, shared by every page


def _get(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 orderflow-terminal"})
    if "coingecko.com" not in url:
        return urllib.request.urlopen(req, timeout=timeout).read()
    with _CG["lock"]:  # one CoinGecko call at a time, spaced out; on HTTP 429 wait and try once more
        for attempt in (0, 1):
            wait = CG_GAP - (time.time() - _CG["last"])
            if wait > 0:
                time.sleep(wait)
            _CG["last"] = time.time()
            try:
                return urllib.request.urlopen(req, timeout=timeout).read()
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt:
                    raise
                try:
                    ra = float(e.headers.get("Retry-After") or 30)
                except ValueError:
                    ra = 30.0
                time.sleep(min(max(ra, 10.0), 45.0))
                _CG["last"] = time.time()


def _cached(k, ttl, fn):
    t = time.time()
    if k in _CACHE and t - _CACHE[k][0] < ttl:
        return _CACHE[k][1]
    if k in _FAILED and t - _FAILED[k][0] < 90:  # failed a moment ago: do not hammer CoinGecko, show old data / the same error
        return _CACHE[k][1] if k in _CACHE else _FAILED[k][1]
    try:
        v = fn()
        _CACHE[k] = (t, v)
        _FAILED.pop(k, None)
        return v
    except Exception as e:
        err = {"error": ("CoinGecko ne abhi limit lagayi (HTTP 429), 1-2 min baad apne aap chalega" if "429" in str(e) else f"{type(e).__name__}: {e}")[:140]}
        _FAILED[k] = (t, err)
        if k in _CACHE:
            return _CACHE[k][1]
        return err


_RUN = set()


def _bg(k, ttl, fn):
    """slow job (many CoinGecko calls, ~1 min): answer at once with the last good result; recompute in a background thread when it is old."""
    t = time.time()
    c = _CACHE.get(k)
    if c and t - c[0] < ttl:
        return c[1]
    if k not in _RUN and not (k in _FAILED and t - _FAILED[k][0] < 90):
        _RUN.add(k)

        def job():
            try:
                _CACHE[k] = (time.time(), fn())
                _FAILED.pop(k, None)
            except Exception as e:
                _FAILED[k] = (time.time(), {"error": str(e)[:120]})
            finally:
                _RUN.discard(k)
        threading.Thread(target=job, daemon=True).start()
    if c:
        return c[1]
    return _FAILED[k][1] if k in _FAILED else {"error": "Coins match ho rahe hain (CoinGecko ki limit ki wajah se 1-2 min lagte hain). Thodi der baad dobara kholo."}


def calendar():
    def f():
        out = []
        for e in json.loads(_get(CAL_URL)):
            if e.get("country") != "USD" or e.get("impact") not in ("High", "Medium"):
                continue
            try:
                ts = int(datetime.fromisoformat(e["date"]).timestamp() * 1000)
            except Exception:
                continue
            out.append({"title": e.get("title"), "country": "USD", "ts": ts, "impact": e["impact"], "forecast": e.get("forecast"), "previous": e.get("previous")})
        return sorted(out, key=lambda x: x["ts"])
    return _cached("cal", 1800, f)


def _rss(name, url):
    root = ET.fromstring(_get(url))
    return [{"title": (i.findtext("title") or "").strip(), "link": (i.findtext("link") or "").strip(), "source": name} for i in root.iter("item")][:20]


def headlines(ask=None):
    """ask: optional callable(prompt)->text (Gemini). Without it, keyword ranking."""
    def f():
        items = []
        for n, u in FEEDS.items():
            try:
                items += _rss(n, u)
            except Exception:
                pass
        return items
    items = _cached("rss", 900, f)
    if isinstance(items, dict):
        return items
    for it in items:
        s = sum(k in it["title"].lower() for k in KEYS)
        it["impact"] = "High" if s >= 2 else "Medium" if s == 1 else "Low"
        it["summary"] = ""
    items.sort(key=lambda x: {"High": 0, "Medium": 1, "Low": 2}[x["impact"]])
    items = items[:15]
    if ask and items:
        try:
            r = ask("Rank these crypto headlines by likely market impact and write a one-line (max 15 words) summary in your own words for each. "
                    'Reply JSON only: [{"i":index,"impact":"High|Medium|Low","summary":"..."}]\n' + "\n".join(f"{i}. {x['title']}" for i, x in enumerate(items)))
            for r_ in json.loads(r.strip().strip("`").removeprefix("json").strip()):
                it = items[int(r_["i"])]
                it["impact"], it["summary"] = r_.get("impact", it["impact"]), r_.get("summary", "")[:160]
        except Exception:
            pass
    return items


def narratives():
    """Top crypto narratives = CoinGecko categories (free API), sorted by 24h market-cap change. Cached 10 min."""
    def f():
        d = json.loads(_get("https://api.coingecko.com/api/v3/coins/categories", 12))
        out = []
        for x in d:
            mc, ch = x.get("market_cap"), x.get("market_cap_change_24h")
            if not mc or ch is None or mc < 5e7:
                continue
            out.append({"id": x.get("id"), "name": x.get("name"), "chg": round(ch, 2), "mcap": mc, "vol": x.get("volume_24h"), "top": (x.get("top_3_coins_id") or [])[:3]})
        out.sort(key=lambda r: -r["chg"])
        try:
            import store
            store.narr_hist_add(out[:40])
        except Exception:
            pass
        return out[:40]
    r = _cached("narr", 600, f)
    try:
        import store
        if isinstance(r, list) and r:
            if _CACHE["narr"][0] != _SAVED["t"]:
                _SAVED["t"] = _CACHE["narr"][0]
                store.kv_set("narr_last", {"ts": int(_SAVED["t"]), "rows": r})
        else:  # CoinGecko refused (often right after a restart): show the last good list with its time
            old = store.kv_get("narr_last", None)
            if old and old.get("rows"):
                return [dict(x, saved_ts=old["ts"]) for x in old["rows"]]
    except Exception:
        pass
    return r


def narr_coins(rows, top_n=10, per=6):
    """Top narratives -> coins listed on CoinDCX (rows = market_live rows) that look early: volume rising, not yet far above the 24h low.
    Information only: a narrative being hot does not make a coin pump."""
    def f():
        out = []
        have = {r["sym"].upper().lstrip("1000000").lstrip("1000"): r for r in rows}
        for n in [x for x in (narratives() if isinstance(narratives(), list) else []) if x.get("id") and x["chg"] > 0][:top_n]:
            try:
                d = json.loads(_get(f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category={n['id']}&order=volume_desc&per_page=60&page=1", 12))
            except Exception:
                continue
            cs = []
            for c in d:
                r = have.get((c.get("symbol") or "").upper())
                if not r or r.get("c60") is None:
                    continue
                score = (r.get("vx") or 0) * 1.0 + max(0, r["c60"]) * 0.5 + max(0, r.get("f1") or 0) / max(r.get("q24") or 1, 1) * 20
                late = (r.get("up_lo") or 0) > 60
                cs.append({"sym": r["sym"], "px": r.get("px"), "c60": r["c60"], "c1440": r.get("c1440"), "vx": r.get("vx"), "up_lo": r.get("up_lo"), "late": late, "score": round(score, 2)})
            cs.sort(key=lambda z: (z["late"], -z["score"]))
            try:
                import narr_track
                narr_track.record(n["id"], n["name"], n["chg"], cs)
            except Exception:
                pass
            out.append({"name": n["name"], "chg": n["chg"], "coins": cs[:per]})
        return out
    return _bg("narr_coins", 900, f)


def context(question=""):
    """Plain-text news notes for the AI, no Gemini and no key needed: headlines + hot narratives + CoinGecko trending"""
    def f():
        lines = []
        h = headlines(None)
        if isinstance(h, list):
            lines += ["News: " + x["title"] for x in h[:8]]
        n = narratives()
        if isinstance(n, list):
            lines += ["Hot narratives (24h cap change): " + ", ".join(f"{x['name']} {x['chg']:+.1f}%" for x in n[:8])]
        try:
            t = json.loads(_get("https://api.coingecko.com/api/v3/search/trending", 10))
            lines.append("CoinGecko trending: " + ", ".join(c["item"]["symbol"] for c in t.get("coins", [])[:10]))
        except Exception:
            pass
        return "\n".join(lines)
    r = _cached("ctx", 600, f)
    return r if isinstance(r, str) else ""


def cap_map():
    """{SYMBOL: [market cap USD, is_meme]} for ~500 coins from CoinGecko (3 free calls, cached 1 hour). Used for Large/Mid/Small/Meme filters."""
    def f():
        out, memes = {}, set()
        for page in (1, 2):
            try:
                for c in json.loads(_get(f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}", 15)):
                    out.setdefault((c.get("symbol") or "").upper(), c.get("market_cap") or 0)
            except Exception:
                pass
        try:
            for c in json.loads(_get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category=meme-token&order=market_cap_desc&per_page=250&page=1", 15)):
                memes.add((c.get("symbol") or "").upper())
        except Exception:
            pass
        return {k: [v, k in memes] for k, v in out.items()} | {k: [out.get(k, 0), True] for k in memes}
    return _cached("capmap", 3600, f)
