"""Lab page live feed: lists the newest labNN branches of the repo, their latest GitHub Actions run and the result files (lab_results/*.md) so the app shows answers by itself.
Uses the GitHub token the owner saved in Settings. Read-only, never touches main."""
import base64
import json
import re
import time
import urllib.error
import urllib.request

import store

REPO = "rotedo/Softer"
_C = {}


def _get(path, tok):
    r = urllib.request.Request("https://api.github.com/repos/" + REPO + path, headers={"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json", "User-Agent": "softer-lab"})
    with urllib.request.urlopen(r, timeout=12) as x:
        return json.loads(x.read() or b"null")


def _tok():
    return (store.kv_get("gh_token", "") or "").strip()


def _main_files(tok):
    """result files that already exist on main = old results carried into every lab branch; the new ones are listed (and opened) first"""
    c = _C.get("main")
    if c and time.time() - c[0] < 600:
        return c[1]
    try:
        s = {f["name"] for f in _get("/contents/lab_results?ref=main", tok)}
    except Exception:
        s = set()
    _C["main"] = (time.time(), s)
    return s


def listing(n=8):
    tok = _tok()
    if not tok:
        return {"error": "no_token"}
    c = _C.get("list")
    if c and time.time() - c[0] < 45:
        return c[1]
    try:
        br = []
        for pg in (1, 2, 3):
            part = _get(f"/branches?per_page=100&page={pg}", tok)
            br += [b["name"] for b in part]
            if len(part) < 100:
                break
        labs = sorted((b for b in br if re.fullmatch(r"lab\d+", b)), key=lambda b: -int(b[3:]))[:n]
        out = []
        for b in labs:
            run = None
            try:
                rs = _get(f"/actions/runs?branch={b}&per_page=1", tok).get("workflow_runs") or []
                if rs:
                    r = rs[0]
                    run = {"status": r["status"], "conclusion": r.get("conclusion"), "at": r.get("run_started_at") or r.get("created_at"), "title": (r.get("display_title") or "")[:90]}
            except Exception:
                pass
            files = []
            try:
                files = [f["name"] for f in _get(f"/contents/lab_results?ref={b}", tok) if f["name"].endswith(".md")]
            except urllib.error.HTTPError:
                pass
            mf = _main_files(tok)
            files = [f for f in files if f not in mf] + [f for f in files if f in mf]
            out.append({"b": b, "run": run, "files": files})
        res = {"labs": out}
        _C["list"] = (time.time(), res)
        return res
    except Exception as e:
        return {"error": str(e)[:160]}


def text(b, f):
    tok = _tok()
    if not tok or not re.fullmatch(r"lab\d+", b or "") or not re.fullmatch(r"[A-Za-z0-9_.-]+\.md", f or ""):
        return None
    try:
        d = _get(f"/contents/lab_results/{f}?ref={b}", tok)
        return base64.b64decode(d["content"]).decode("utf-8", "replace")[:200000]
    except Exception:
        return None
