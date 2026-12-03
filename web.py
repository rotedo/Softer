"""Health + latency JSON API and tiny auto-refresh dashboard (stdlib only)."""
import json, os, sqlite3, subprocess, threading, time
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import collector as c
import api, pwa
try:  # pump system page (pump_web.py); the rest of the app keeps working even if it fails to load
    import pump_web
except Exception:
    pump_web = None

TABLES = c.TABLES
START = time.time()


def snapshot(db, state):
    t, tb = c.now(), {}
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        for n in TABLES:
            rows = con.execute(f"SELECT max(rowid) FROM {n}").fetchone()[0] or 0
            last = con.execute(f"SELECT max(ts) FROM {n}").fetchone()[0]
            tb[n] = {"rows": rows, "age_s": round((t - last) / 1000, 1) if last else None}
        for tb_name in ("ls", "klines"):  # per-venue freshness for the small tables
            tb[tb_name]["by_venue_age_s"] = {v: round((t - ts) / 1000) for v, ts in con.execute(f"SELECT venue, max(ts) FROM {tb_name} GROUP BY venue")}
        con.close()
    except Exception as e:
        tb = {"error": str(e)}
    feeds = {k: dict(v, age_s=round((t - v["last_rx"]) / 1000, 1) if v["last_rx"] else None) for k, v in c.STATS.items()}
    t1 = state.get("tier1", [])
    return {"uptime_s": int(time.time() - START), "feeds": feeds, "tables": tb, "live": bool(state.get("live")), "tier1_count": len(t1), "tier1": t1[:60]}


def diag(db):
    """read-only: restarts, memory, OOM kills, db size"""
    def sh(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=4).stdout.strip()
        except Exception as e:
            return f"n/a ({e})"
    mem = {}
    try:
        for ln in open("/proc/meminfo"):
            k, v = ln.split(":")
            if k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
                mem[k] = f"{int(v.split()[0]) // 1024} MB"
    except OSError:
        pass
    size = {}
    for f in (db, os.path.join(os.path.dirname(os.path.abspath(db)), "app.db")):
        try:
            size[os.path.basename(f)] = f"{os.path.getsize(f) / 1e6:.1f} MB"
        except OSError:
            pass
    return {"restarts": sh(["systemctl", "show", "orderflow", "-p", "NRestarts", "--value"]), "since": sh(["systemctl", "show", "orderflow", "-p", "ActiveEnterTimestamp", "--value"]),
            "memory": mem, "db": size, "oom": sh(["journalctl", "-k", "-g", "Out of memory", "--no-pager", "-n", "5"]),
            "journal": sh(["journalctl", "-u", "orderflow", "--no-pager", "-n", "25"]) }


PAGE = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>orderflow health</title>
<style>body{font:14px monospace;background:#111;color:#ddd;padding:8px}td,th{padding:3px 8px;text-align:left}.ok{color:#4c4}.bad{color:#e55}</style>
<h3>Feeds</h3><table id=f></table><h3>Tables</h3><table id=t></table><h3 id=h></h3><div id=t1></div>
<script>
async function r(){try{const d=await (await fetch('/health')).json();
let f='<tr><th>feed<th>ok<th>lat ms<th>age s<th>msgs<th>reconn<th>err<th>last error</tr>';
for(const[k,v]of Object.entries(d.feeds)){const ok=v.age_s!==null&&v.age_s<(v.max_age_s||(v.kind=='rest'?400:30));
f+=`<tr><td>${k}<td class=${ok?'ok':'bad'}>${ok?'OK':'STALE'}<td>${v.lat_ms??'-'}<td>${v.age_s??'-'}<td>${v.msgs}<td>${v.reconnects}<td>${v.errors}<td>${(v.last_err||'').slice(0,60)}</tr>`}
document.getElementById('f').innerHTML=f;
let t='<tr><th>table<th>rows<th>last row age s</tr>';
for(const[k,v]of Object.entries(d.tables))t+=`<tr><td>${k}<td>${v.rows??v}<td>${v.age_s??'-'}</tr>`;
document.getElementById('t').innerHTML=t;
document.getElementById('h').textContent='uptime '+d.uptime_s+'s | mode: '+(d.live?'LIVE':'lite')+' (/mode?live=1 or 0) | tier1 pairs: '+d.tier1_count;
document.getElementById('t1').textContent=d.tier1.join(' ');}catch(e){} }
r();setInterval(r,2000);
</script>"""


def start_server(db, state, port):
    api.HEALTH = lambda: snapshot(db, state)
    here = os.path.dirname(os.path.abspath(__file__))

    class H(BaseHTTPRequestHandler):
        def _send(self, code, ct, body, extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ct)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            for k, v in (("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer"), ("Permissions-Policy", "camera=(), microphone=(), geolocation=()")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _ip(self):
            """X-Real-IP is only believed when the request comes from this machine (own reverse proxy); otherwise an attacker could fake it and skip the login limit"""
            peer = self.client_address[0]
            return (self.headers.get("X-Real-IP") or peer) if peer in ("127.0.0.1", "::1") else peer

        def _authed(self):
            return api.auth.valid(api._cookie(dict(self.headers)))

        def _api(self, method):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(min(n, 1_000_000)) if n else b""
            ip = self._ip()
            self._send(*api.handle(method, self.path, dict(self.headers), body, ip))

        def _stream(self):
            """Server-sent events: the forming candle, pushed about 4x a second (tick by tick)."""
            q = parse_qs(urlparse(self.path).query)
            if not api.auth.valid(api._cookie(dict(self.headers))):
                return self._send(401, "application/json", b'{"error": "login required"}')
            try:
                sym = (q.get("sym") or ["BTCUSDT"])[0].upper()
                tfm = api.a.tf_minutes((q.get("tf") or ["15m"])[0]) * 60000
            except ValueError as e:
                return self._send(400, "application/json", json.dumps({"error": str(e)}).encode())
            pref = [v for v in (q.get("venue") or [""]) if v] + api.a.PREF
            self.send_response(200)
            for k, v in (("Content-Type", "text/event-stream"), ("Cache-Control", "no-cache"), ("Connection", "close"), ("X-Accel-Buffering", "no")):
                self.send_header(k, v)
            self.end_headers()
            last, idle, t0 = None, 0, time.time()
            try:
                while time.time() - t0 < 1800:  # the browser reconnects by itself
                    cd = c.live_candle(sym, tfm, pref)
                    if cd is None:
                        msg = b'data: {"live": false}\n\n' if idle % 20 == 0 else b""
                    elif (cd["seq"], cd["t"]) != last:
                        last = (cd["seq"], cd["t"])
                        msg = ("data: " + json.dumps(cd) + "\n\n").encode()
                    else:
                        msg = b": ka\n\n" if idle % 60 == 59 else b""
                    idle = 0 if (msg and msg.startswith(b"data: {\"t")) else idle + 1
                    if msg:
                        self.wfile.write(msg)
                        self.wfile.flush()
                    time.sleep(0.25)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass

        def do_POST(self):
            self._api("POST") if self.path.startswith("/api/") else self._send(404, "text/plain", b"not found")

        def do_DELETE(self):
            self._api("DELETE") if self.path.startswith("/api/") else self._send(404, "text/plain", b"not found")

        def do_GET(self):
            if self.path.startswith("/api/stream"):
                return self._stream()
            if self.path.startswith("/api/"):
                return self._api("GET")
            if (self.path.startswith("/mode") or self.path.startswith("/diag")) and not self._authed():
                return self._send(401, "application/json", b'{"error": "login required"}')
            if self.path.startswith("/mode"):
                q = parse_qs(urlparse(self.path).query)
                if "live" in q:
                    state["live"] = q["live"][0] in ("1", "true", "on")
                return self._send(200, "application/json", json.dumps({"live": bool(state.get("live"))}).encode())
            if self.path.startswith("/diag"):
                return self._send(200, "application/json", json.dumps(diag(db), indent=1).encode())
            if pump_web and self.path.startswith("/pump"):
                return self._send(*pump_web.handle(self.path, dict(self.headers)))
            hit = pwa.asset(self.path)
            if hit:
                return self._send(200, hit[0], hit[1], {"Cache-Control": hit[2], "Service-Worker-Allowed": "/"})
            if self.path.startswith("/app"):
                try:
                    with open(os.path.join(here, "app.html"), "rb") as f:
                        return self._send(200, "text/html; charset=utf-8", f.read())
                except OSError:
                    return self._send(404, "text/plain", b"app.html not found")
            if self.path.startswith("/health") and not self._authed():
                return self._send(200, "application/json", b'{"ok": true}')  # details only for a logged-in owner
            if self.path.startswith("/health"):
                return self._send(200, "application/json", json.dumps(snapshot(db, state)).encode())
            self._send(200, "text/html", PAGE.encode())

        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("0.0.0.0", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
