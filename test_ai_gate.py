"""AI STEP before an alert + FreeLLMAPI preset on FAKE data (no network). Run:  python3 test_ai_gate.py
Proves: the AI answer is parsed safely, the alert ALWAYS goes out (no key / AI off / error / slow / garbage answer) and only gets one extra line when the AI gave a number,
the chance is saved on the Inbox row, a real cycle() alert goes through it, and the FreeLLMAPI provider works, fails over to the next key and only allows local http."""
import os, sys, tempfile, time, urllib.error
TMP = tempfile.mkdtemp()
os.environ.update(DB_PATH=os.path.join(TMP, "orderflow.db"), APP_DB=os.path.join(TMP, "app.db"), PUMP_DATA_DIR=os.path.join(TMP, "pump_data"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pump_live as L, pump_download as D, pump_config as cfg, store, llm, agents, ai_gate, onchain
REAL_COMPLETE = llm.complete  # the tests below replace it with fakes; section 6 needs the real one

now = int(time.time()) // 300 * 300
def cand(i, px, v):
    o = px / 1.003
    return {"t": (now - (60 - i) * 300) * 1000, "o": o, "h": px * 1.001, "l": min(o, px) * .999, "c": px, "v": v, "q": v * px, "n": None, "tb": None, "oi": None, "fr": None}
def series(final_move):
    return [cand(i, 1.0 * (1 + final_move * max(0, i - 47) / 12), 20000 if i == 59 else 1000) for i in range(60)]
def hour(url):
    t = int(time.time())
    return [{"time": (t - i * 3600) * 1000, "low": .99, "high": 1.01, "open": 1, "close": 1, "volume": 12000} for i in range(168, 0, -1)]
def fake_get(url):
    if "active_instruments" in url:
        return ["B-AAA_USDT"]
    if "resolution=60" in url:
        return hour(url)
    raise OSError("no network in tests")
def no_net(url):
    raise OSError("no network in tests")
def wait(cond, sec=5):
    t = time.time()
    while time.time() - t < sec and not cond():
        time.sleep(0.02)
    return cond()

L.GET, D.HTTP = fake_get, no_net
L.dcx_candles = lambda pair, n: series(.10)
sent = []
L._tg = lambda t: sent.append(t) or {"ok": True}
L.explain = lambda pair, text: None
KEYS = [{"provider": "groq", "key": "gsk_" + "x" * 30, "model": "", "base": "", "role": "alerts", "work": ""}]

# 1) an AI answer is turned into 0..100 or into nothing, never an error
P = ai_gate.parse
assert P('{"chance_pct": 37}') == 37 and P('Sure! {"chance_pct": "45%"} done') == 45 and P('{"chance_pct": 150}') == 100 and P('{"chance_pct": -5}') == 0 and P('{"chance_pct": 12.6}') == 13
assert P("no json") is None and P('{"chance_pct": "high"}') is None and P('{"chance_pct": null}') is None and P("{bad}") is None and P("") is None and P(None) is None

# 2) analyze(): the AI gets our numbers + DEX/on-chain notes + news, nothing is invented when a source fails
agents.keys = lambda primary=None: []
assert ai_gate.analyze("B-AAA_USDT", "ALERT TEXT", {}) is None, "no AI key = no analysis"
agents.keys = lambda primary=None: KEYS
seen = {}
def fake_complete(entries, system, text, json_mode=False, timeout=40):
    seen.update(system=system, text=text, json=json_mode, task=getattr(llm.TL, "task", None))
    return '{"chance_pct": 23}'
llm.complete = fake_complete
llm.web_context = lambda entries, q, timeout=40: "Listing on a big exchange announced"
NOTES = ["DEX (ethereum): liquidity $500,000", "1 transfers in the window, largest $60,000 1.0h ago"]
onchain.facts = lambda sym: {"notes": NOTES}
ctx = {"trig": "A", "n": 2, "px": 1.1, "vx": 18.0, "m1": 10.0, "up": 12.0, "sensors": ["continuation", "big_vol_5m"]}
r = ai_gate.analyze("B-AAA_USDT", "ALERT TEXT", ctx)
assert r == {"pct": 23, "notes": NOTES}, r
assert seen["json"] is True and seen["task"] == "alerts"
for must in ("AAAUSDT", "18.0x", "+" if False else "10.0%", "continuation", "ALERT TEXT", "largest $60,000", "Listing on a big exchange"):
    assert must in seen["text"], (must, seen["text"])
assert "10% MORE" in seen["system"] and "6 hours" in seen["system"] and "chance_pct" in seen["system"]
def boom(*a, **k):
    raise RuntimeError("source down")
onchain.facts, llm.web_context = boom, boom
r = ai_gate.analyze("B-AAA_USDT", "ALERT TEXT", ctx)
assert r == {"pct": 23, "notes": []} and "none available" in seen["text"] and "Public news notes:\nnone" in seen["text"], "failing sources are skipped, not invented"
llm.complete = lambda *a, **k: "I cannot say"
assert ai_gate.analyze("B-AAA_USDT", "T", ctx) is None
llm.complete = fake_complete
onchain.facts = lambda sym: {"notes": NOTES}
llm.web_context = lambda entries, q, timeout=40: ""

# 3) the alert ALWAYS goes out; the extra line only when the AI gave a number
def ref_row():
    L.INBOX.clear()
    return {"id": L.inbox_add("B-AAA_USDT", 1.1, "A", 18, 10, 12, ["big_vol_5m"], 1)}
agents.keys = lambda primary=None: []
sent.clear(); L.send_alert("B-AAA_USDT", "TXT", ctx, {})
assert sent == ["TXT"], "no AI key: sent at once, exactly as before"
agents.keys = lambda primary=None: KEYS
cfg.AIGATE["on"] = False
sent.clear(); L.send_alert("B-AAA_USDT", "TXT", ctx, {})
assert sent == ["TXT"], "AI step switched off: sent at once"
cfg.AIGATE["on"] = True
ai_gate.analyze = lambda pair, text, c: {"pct": 37, "notes": []}
ref = ref_row(); sent.clear()
L._gated("B-AAA_USDT", "TXT", ctx, ref)
assert sent == ["TXT\n\U0001F916 AI chance: 37%"] and L.ST["ai_last"] == "37%", sent
assert L.INBOX[0]["chance"] == 37, "the chance is saved on the Inbox row"
def slow_ok(pair, text, c):
    time.sleep(0.4); return {"pct": 61, "notes": []}
ai_gate.analyze = slow_ok
ref = ref_row(); sent.clear(); t0 = time.time()
L.send_alert("B-AAA_USDT", "TXT", ctx, ref)
assert time.time() - t0 < 0.3, "send_alert never makes the scanner wait"
assert wait(lambda: sent) and sent == ["TXT\n\U0001F916 AI chance: 61%"], sent
assert wait(lambda: L.INBOX[0]["chance"] == 61)
def err(pair, text, c):
    raise RuntimeError("boom")
ai_gate.analyze = err
ref = ref_row(); sent.clear()
L._gated("B-AAA_USDT", "TXT", ctx, ref)
assert sent == ["TXT"] and L.ST["ai_last"].startswith("RuntimeError") and L.INBOX[0]["chance"] is None, "AI error: alert still sent, no line"
ai_gate.analyze = lambda pair, text, c: None
sent.clear(); L._gated("B-AAA_USDT", "TXT", ctx, ref_row())
assert sent == ["TXT"] and "no number" in L.ST["ai_last"], "garbage answer: alert still sent"
def too_slow(pair, text, c):
    time.sleep(1.5); return {"pct": 99, "notes": []}
ai_gate.analyze = too_slow
cfg.AIGATE["wait_sec"] = 0.2
sent.clear(); t0 = time.time()
L._gated("B-AAA_USDT", "TXT", ctx, ref_row())
assert sent == ["TXT"] and time.time() - t0 < 1.0 and "no answer in" in L.ST["ai_last"], "AI too slow: alert goes without the line"
time.sleep(1.6)
assert sent == ["TXT"], "a late answer is never sent as a second alert"
cfg.AIGATE["wait_sec"] = 90

# 3b) restart safety: an alert waiting for the AI is kept on disk until it is sent; after a restart it is sent plain, never lost, never twice
import store
store.kv_set("pump_pending", [])
ai_gate.analyze = lambda pair, text, c: {"pct": 50, "notes": []}
sent.clear(); L.send_alert("B-AAA_USDT", "TXT", ctx, ref_row())
assert wait(lambda: sent) and wait(lambda: store.kv_get("pump_pending", []) == []), "sent alert leaves no pending row"
def hang(pair, text, c):
    time.sleep(3); return None
ai_gate.analyze = hang
sent.clear(); L.send_alert("B-AAA_USDT", "LOST?", ctx, ref_row())
time.sleep(0.2)
pend = store.kv_get("pump_pending", [])
assert len(pend) == 1 and pend[0]["text"] == "LOST?" and sent == [], pend
assert L.pending_flush() == 1 and sent == ["LOST?\n(server restarted, AI step skipped)"] and store.kv_get("pump_pending", []) == [], sent
assert L.pending_flush() == 0, "nothing is sent twice"
time.sleep(0.1)
cfg.AIGATE["wait_sec"] = 90

# 4) the Inbox compares the AI's chance for coins you ticked vs the rest (is the AI worth anything?)
L.INBOX.clear()
ids = [L.inbox_add("B-C%d_USDT" % k, 1.0, "A", 10, 8, 5, ["x"], 1) for k in range(3)]
for i, p in zip(ids, (70, 20, 40)):
    L.inbox_set_chance(i, p)
L.inbox_tick(ids[0])
assert L.inbox_view()["ai"] == {"n": 3, "avg_ticked": 70, "avg_other": 30}, L.inbox_view()["ai"]
L.inbox_set_chance(None, 5); L.inbox_set_chance(999, 5)  # gone / unknown row: nothing happens

# 5) a real cycle() alert: without an AI key as before, with a key it carries the chance and the Inbox row too
L.INBOX.clear(); L.BIGST.clear(); sent.clear()
agents.keys = lambda primary=None: []
L.cycle()
assert len(sent) == 1 and "BIG-MOVE WATCH" in sent[0] and "AI chance" not in sent[0] and L.INBOX[0]["chance"] is None, sent
L.INBOX.clear(); L.BIGST.clear(); sent.clear()
agents.keys = lambda primary=None: KEYS
def mid(pair, text, c):
    time.sleep(0.3); return {"pct": 42, "notes": []}  # a real AI call takes seconds, the inbox row exists long before
ai_gate.analyze = mid
L.cycle()
assert wait(lambda: sent) and "BIG-MOVE WATCH" in sent[0] and sent[0].endswith("AI chance: 42%"), sent
assert wait(lambda: L.INBOX and L.INBOX[0]["chance"] == 42), L.INBOX

# 6) FreeLLMAPI provider: key is recognised, one fixed model name "auto", address default = this server, failover to the next key
FK = "freellmapi-" + "a" * 30
assert llm.detect(FK) == "freellmapi" and llm.detect("gsk_" + "a" * 30) == "groq"
assert llm.candidates("freellmapi", FK) == ["auto"] and llm.candidates("freellmapi", FK, "my-model") == ["my-model"]
assert llm.pick_model("freellmapi", FK) == "auto" and llm.pick_model("freellmapi", FK, "x") == "x"
CALLS, DOWN = [], [False]
def fake_http(url, headers, body=None, timeout=40):
    CALLS.append((url, headers.get("Authorization"), (body or {}).get("model")))
    if url.endswith("/models"):
        return {"data": [{"id": "llama-3.3-70b-versatile"}]}
    if "127.0.0.1" in url or "my.host" in url:
        if DOWN[0]:
            raise urllib.error.URLError("connection refused")
        return {"choices": [{"message": {"content": "hello from router"}}]}
    return {"choices": [{"message": {"content": "hello from groq"}}]}
llm._http = fake_http
llm.complete = REAL_COMPLETE
RT = {"provider": "freellmapi", "key": FK, "model": "", "base": ""}
assert llm.complete([RT], "sys", "hi") == "hello from router"
assert CALLS == [("http://127.0.0.1:3001/v1/chat/completions", "Bearer " + FK, "auto")], CALLS
CALLS.clear()
assert llm.complete([dict(RT, base="https://my.host/v1")], "sys", "hi") == "hello from router" and CALLS[0][0] == "https://my.host/v1/chat/completions"
CALLS.clear(); DOWN[0] = True
assert llm.complete([RT, KEYS[0]], "sys", "hi") == "hello from groq", "router down: the next key answers"
assert CALLS[0][0].startswith("http://127.0.0.1") and CALLS[-1][0].startswith("https://api.groq.com")
DOWN[0] = False
t = agents.test_key(RT)
assert t["ok"] and "FreeLLMAPI (auto)" in t["detail"], t

# 7) the address check: plain http only for this very machine, nothing else; saving a freellmapi- key picks the provider by itself
ok = store._base_ok
assert ok("", "freellmapi") == "" and ok("http://127.0.0.1:3001/v1/", "freellmapi") == "http://127.0.0.1:3001/v1" and ok("http://localhost:3001/v1", "freellmapi") and ok("https://my.host/v1", "freellmapi")
for bad in ("http://evil.com/v1", "http://127.0.0.1.evil.com/v1", "http://localhost.evil.com", "ftp://x/v1", "http://169.254.169.254/latest"):
    try:
        ok(bad, "freellmapi"); assert False, "accepted " + bad
    except ValueError:
        pass
try:
    ok("http://127.0.0.1:3001/v1", "custom"); assert False, "custom must stay https only"
except ValueError:
    pass
assert ok("https://a.b/v1", "groq") == ""
i = store.gemini_key_save({"name": "router", "key": FK, "provider": "", "base": "", "role": "alerts"})
k = [x for x in store.gemini_keys(True) if x["id"] == i][0]
assert k["provider"] == "freellmapi" and k["base"] == "" and agents._stored()[0]["provider"] == "freellmapi"
try:
    store.gemini_key_save({"name": "x", "key": FK + "b", "provider": "freellmapi", "base": "http://evil.com/v1"}); assert False
except ValueError:
    pass
print("AI STEP + FREELLMAPI: ALL TESTS PASSED (fake data only)")
