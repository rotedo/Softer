"""Collects messages you FORWARD to your own bot (text and photos) and copies them to GitHub (branch `tg-inbox`, folder tg_inbox/) so Claude can read and analyse them.
Only your chat id (Settings > Telegram) is accepted. Forwarded messages keep their ORIGINAL time (forward_date), which is what trade matching needs.
Needs the GitHub token from Settings. Never touches main, so the server is not restarted."""
import base64
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import replay_sync as RS
import store

BRANCH, KEY = "tg-inbox", "tg_inbox"
_lock = threading.Lock()


def _load():
    try:
        return json.loads(store.kv_get(KEY, "[]") or "[]")
    except Exception:
        return []


def wants(m):
    return bool(m.get("forward_origin") or m.get("forward_date") or m.get("photo"))


def add(m):
    """store one incoming message; returns True if it was new"""
    ph = (m.get("photo") or [])
    fo = m.get("forward_origin") or {}
    src = fo.get("chat", {}).get("title") or fo.get("sender_user_name") or (fo.get("sender_user") or {}).get("first_name") or ""
    e = {"id": m.get("message_id"), "t": m.get("forward_date") or fo.get("date") or m.get("date"), "in": m.get("date"), "from": src,
         "text": m.get("text") or m.get("caption") or "", "photo": (max(ph, key=lambda p: p.get("file_size", 0) or p.get("width", 0))["file_id"] if ph else ""), "img": ""}
    with _lock:
        cur = _load()
        if any(x["id"] == e["id"] and x["in"] == e["in"] for x in cur):
            return False
        cur.append(e)
        store.kv_set(KEY, json.dumps(cur[-3000:], separators=(",", ":")))
        store.kv_set(KEY + "_dirty", "1")
    return True


def count():
    return len(_load())


def _tg(token, path):
    with urllib.request.urlopen(f"https://api.telegram.org/file/bot{token}/{path}", timeout=30) as x:
        return x.read()


def flush(token):
    """push messages.json (+ new photos) to GitHub. -> 'ok' | 'no_token' | error"""
    tok = (store.kv_get("gh_token", "") or "").strip()
    if not tok:
        return "no_token"
    api = f"https://api.github.com/repos/{RS.REPO}"
    try:
        try:
            RS._req("GET", f"{api}/git/ref/heads/{BRANCH}", tok)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            RS._req("POST", f"{api}/git/refs", tok, {"ref": "refs/heads/" + BRANCH, "sha": RS._req("GET", f"{api}/git/ref/heads/main", tok)["object"]["sha"]})
        with _lock:
            cur = _load()
        for e in cur:
            if e["photo"] and not e["img"]:
                try:
                    fi = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{token}/getFile", urllib.parse.urlencode({"file_id": e["photo"]}).encode()), timeout=20))
                    data = _tg(token, fi["result"]["file_path"])
                    p = f"tg_inbox/img/{e['in']}_{e['id']}.jpg"
                    RS._req("PUT", f"{api}/contents/{p}", tok, {"message": "tg photo", "branch": BRANCH, "content": base64.b64encode(data).decode()})
                    e["img"] = p
                except Exception:
                    pass
        with _lock:
            now = {(x["id"], x["in"]): x for x in _load()}
            for e in cur:
                if (e["id"], e["in"]) in now:
                    now[(e["id"], e["in"])]["img"] = e["img"]
            final = list(now.values())
            store.kv_set(KEY, json.dumps(final, separators=(",", ":")))
        sha = None
        try:
            sha = RS._req("GET", f"{api}/contents/tg_inbox/messages.json?ref={BRANCH}", tok).get("sha")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        body = {"message": "tg inbox", "branch": BRANCH, "content": base64.b64encode(json.dumps(final, indent=1, ensure_ascii=False).encode()).decode()}
        if sha:
            body["sha"] = sha
        RS._req("PUT", f"{api}/contents/tg_inbox/messages.json", tok, body)
        store.kv_set(KEY + "_dirty", "")
        return "ok"
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read() or b"{}").get("message", "")
        except Exception:
            msg = ""
        return f"HTTP {e.code} {msg}"[:200] + " | fix: GitHub token needs repository rotedo/Softer + Contents: Read and write"
    except Exception as e:
        return str(e)[:160]


def _loop():
    import archive
    while True:
        time.sleep(45)
        try:
            if store.kv_get(KEY + "_dirty", ""):
                tok, _ = archive.tg_cfg()
                if tok:
                    flush(tok)
        except Exception:
            pass


def start():
    threading.Thread(target=_loop, daemon=True, name="tg-inbox").start()
