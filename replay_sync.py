"""Pushes the saved replay results to GitHub (branch `replay-saves`, file replay_saves/saves.json) so Claude can read them.
Needs a token the owner pasted on the Replay page (stored on this server only). Never touches main, so the server is not restarted."""
import base64
import json
import urllib.error
import urllib.request

import store

REPO, BRANCH, PATH = "rotedo/Softer", "replay-saves", "replay_saves/saves.json"


def _req(method, url, token, body=None):
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json", "User-Agent": "softer-replay", "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=12) as x:
        return json.loads(x.read() or b"{}")


def push(text):
    """-> 'ok' | 'no_token' | short error text. Never raises."""
    tok = (store.kv_get("gh_token", "") or "").strip()
    if not tok:
        return "no_token"
    api = f"https://api.github.com/repos/{REPO}"
    try:
        try:
            _req("GET", f"{api}/git/ref/heads/{BRANCH}", tok)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            base = _req("GET", f"{api}/git/ref/heads/main", tok)["object"]["sha"]
            _req("POST", f"{api}/git/refs", tok, {"ref": "refs/heads/" + BRANCH, "sha": base})
        sha = None
        try:
            sha = _req("GET", f"{api}/contents/{PATH}?ref={BRANCH}", tok).get("sha")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        body = {"message": "replay saves", "branch": BRANCH, "content": base64.b64encode(text.encode()).decode()}
        if sha:
            body["sha"] = sha
        _req("PUT", f"{api}/contents/{PATH}", tok, body)
        return "ok"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}" + (" (invalid token or missing permission)" if e.code in (401, 403, 404) else "")
    except Exception as e:
        return str(e)[:60]
