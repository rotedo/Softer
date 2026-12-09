"""Ask the terminal from Telegram, even with the app closed and the phone locked.
The server (not the phone) runs 24/7, so this is the real "background" mode: send a message to your bot, the server answers in seconds.
  - Only the chat id saved in Settings > Telegram is answered (nobody else can use your bot or your AI keys).
  - RSI questions are answered by code (market_ai.fast_answer): instant, no AI call. Other questions go to the AI chat.
  - Voice: use the microphone on the Telegram keyboard (speech-to-text on the phone), then send.
"""
import json, logging, threading, time, urllib.error, urllib.parse, urllib.request
import archive
import tg_inbox
import store

HELP = ("Hi. Ask me anything about the market:\n"
        "• which meme coins are RSI overbought\n• 1h rsi oversold\n• BTC levels today\n"
        "RSI answers are instant (no AI). Other questions use your AI key.")


def _api(token, method, wait=60, **params):  # NOTE: the HTTP wait must not be called "timeout": getUpdates itself takes a `timeout` parameter (this clash made the listener fail every time)
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", urllib.parse.urlencode(params).encode())
    return json.load(urllib.request.urlopen(req, timeout=wait))


def _send(token, chat, text):
    text = str(text) or "(empty)"
    for i in range(0, len(text), 3900):
        _api(token, "sendMessage", 20, chat_id=chat, text=text[i:i + 3900])


def answer(text):
    """reply text for one incoming message"""
    t = (text or "").strip()
    if t in ("/start", "/help"):
        return HELP
    import agents, llm
    fa = agents.market_ai.fast_answer(t) if agents.market_ai else None
    if fa:
        return fa
    llm.TL.task = "chat"
    return agents.chat("BTCUSDT", t, None, "15m").get("answer") or "No answer."


def _hb(err="", n=0):
    """heartbeat shown in Settings: is the bot listening, and the last error (so a silent bot is visible)"""
    try:
        store.kv_set("tg_bot_hb", json.dumps({"ts": int(time.time()), "err": err, "n": n}))
    except Exception:
        pass


def _loop():
    offset, bad = None, 0
    while True:
        token, chat = archive.tg_cfg()
        if not (token and chat):
            time.sleep(30)
            continue
        try:
            params = {"timeout": 50, "allowed_updates": json.dumps(["message"])}
            if offset is not None:
                params["offset"] = offset
            ups = _api(token, "getUpdates", 65, **params).get("result", [])
            bad = 0
            _hb("", len(ups))
        except urllib.error.HTTPError as e:  # 409 = another program is polling the same bot (or a webhook is set), 401 = wrong token
            bad += 1
            logging.warning("telegram bot: HTTP %s", e.code)
            _hb("HTTP %s from Telegram%s" % (e.code, " (another program is using this bot, or a webhook is set)" if e.code == 409 else ""))
            if e.code == 409:
                try:
                    _api(token, "deleteWebhook", 15)  # a leftover webhook blocks getUpdates; removing it is harmless for sending alerts
                except Exception:
                    pass
            time.sleep(min(300, 30 * bad))
            continue
        except Exception as e:
            bad += 1
            _hb("%s: %s" % (type(e).__name__, str(e)[:100]))
            time.sleep(min(60, 5 * bad))
            continue
        saved = 0
        for u in ups:
            offset = u["update_id"] + 1
            m = u.get("message") or {}
            if str((m.get("chat") or {}).get("id")) != str(chat):
                continue  # strangers are ignored
            if tg_inbox.wants(m):  # forwarded messages / photos are kept for Claude (GitHub branch tg-inbox), not answered by AI
                try:
                    saved += 1 if tg_inbox.add(m) else 0
                except Exception as e:
                    logging.warning("tg inbox add failed: %s", e)
                continue
            if not m.get("text"):
                continue
            try:
                _send(token, chat, answer(m["text"]))
            except Exception as e:
                logging.warning("telegram bot answer failed: %s", e)
                try:
                    _send(token, chat, f"Error: {type(e).__name__}. Try again.")
                except Exception:
                    pass

        if saved:
            try:
                res = tg_inbox.flush(token)  # copy to GitHub right now so the result is visible here
                note = "copied to GitHub, Claude can read them" if res == "ok" else ("GitHub token missing: add it in Settings" if res == "no_token" else "NOT copied to GitHub: " + res)
                _send(token, chat, f"Saved {saved} forwarded message(s). Total in the inbox: {tg_inbox.count()}. {note}.")
            except Exception:
                pass


def start():
    tg_inbox.start()
    threading.Thread(target=_loop, daemon=True, name="tg-bot").start()
