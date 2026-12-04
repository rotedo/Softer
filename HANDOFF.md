# HANDOFF (4 Dec 2026). Repo rotedo/Softer (main). Read ONLY this in a new chat.

## How to work with the owner
- Ayush: CoinDCX futures hand-trader, ANDROID phone only, no terminal, FREE Claude plan (small limit, gets tired). Replies: SHORT Hinglish, tables for numbers, no icons spam. Do not ask many questions; end with a clear next step. Say honestly when something ran on FAKE data only.
- Goal: catch the START of rare 100-400% pumps. App only SIGNALS (Telegram + later own notifications), never trades. PWA app.html + Python server + Telegram. Repo is the only way Claude reaches the server: Claude pushes to main, server auto-pulls ~10 min later and RESTARTS (every push = restart: batch pushes; in-memory state is lost, keep state in the DB).
- Sandbox has NO internet: nothing is verified on real data here. Real checks only on his server/phone or via GitHub Actions. Always `git pull --rebase origin main` first (he uploads files from other chats; once someone left uncommitted work in this clone: check `git status` before committing and do not delete others' work).
- Commit trailers: Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> + Claude-Session line.
- Tests (fake data): test_sim, test_unusual_log, test_signals, test_notify, test_narr_track, test_narr_hist, test_app_tools, test_ai_wallets, test_security, test_server, test_candle_scan, test_unlock, test_market, test_onchain, test_inbox, test_pump, test_ai_gate, test_lab. test_extras fails (old, unrelated).
- Rules: candles from CoinDCX only; raw candles/liquidations are NOT stored; narratives, unusual catches and alert/signal results ARE stored (owner allowed, 20 GB) and downloaded by him from Settings > Saved data; all times 12-hour clock (IST) with exact date+time AND 'X ago'.

## Pages (app.html)
Dashboard, Market board, Money flow (in / out / Pump chance / Suddenly started), Pattern screener, Daily Range (calendar-slot fix, NOT verified on live AKE), Narratives (pie win rate, tap = CoinDCX member coins + % since the narrative turned hot + history), Unusual coins (live list + track record + Rs200x5 simulation card), Signal record (every alert judged after 24h), AI chat (tools for every page: app_tools.py), Scripts (multi-timeframe, Unlock preset 201), Pump system, Alert Inbox, Lab results, Pump Research (real candles, Wallet flow AI card), Settings (AI keys, Telegram alert switches, Security check, HTTPS, Saved data).

## What the data does (all in app.db, judged on REAL CoinDCX 15m candles 24h later)
- unusual_events: first catch of a coin (none in last 6h). Judge stores max_gain, max_dd, start_h (hours from catch until pump started), peak_h and `sim` JSON (pre = rise from 24h low before catch, tot = whole pump, tp/sl first-touch hours). Loop every 60 s (unusual_log._loop) keeps market_live alive, saves catches, gainers(), judges events.
- signal_events: every pump alert (PUMP-A/B), script alert (SCRIPT:name), GAINER. Same judge. Page Signal record.
- narr_events / narr_members / narr_hist: narrative history + hot events (top-10 narratives), judged 24h/3d (early_win, late_win, ran_before, no_pump), win line 20% default (buttons 20/30/40/50 re-judge from stored per-coin gains).
- Clear (Settings > Saved data) deletes judged rows but first counts them into kv `cleared_totals`, so pie/hit-rate never reset. Download = CSV.
- simulate() (unusual_log.py, /api/sim): Rs200 at 5x (position Rs1000) on every judged catch, TP/SL selectable, SL assumed first if one candle touches both, fee FEE=0.12% of position (entry+exit), loss capped at margin. Buckets by 'up_lo' (already risen from 24h low at catch): <10% / 10-30% / >30%. Do NOT define another module-level FEE/MARGIN in unusual_log.py (that broke the sim once).
- Telegram alerts (notify_tg.py): unusual / narr / gainers, each ON/OFF in Settings, max 30 per kind per day.
- 4 Dec question from owner: track record said ~2-4 pumps of 49 judged, but the list looks full of pumps. Explanation (NOT yet verified on his data): the old track record counted only the rise AFTER the catch price; most coins had already pumped before the catch (late catches; EARLY tag was only 'up_lo <= 60%'). Track record now also shows 'kul pump (low se, catch se pehle ka bhi)'. The sim card lists every coin: pehle +X%, baad +Y%, kul +Z%. Ask him to open Unusual page and show the screenshot.

## Security (done in code)
Login limit (5 per IP, 40 total per 15 min, X-Real-IP only trusted from localhost), /mode and /diag need login, /health minimal when logged out, security headers, Secure cookie on https, Settings > Security check (read-only checklist). Password reset-by-file was built and REVERTED at his request. Owner forgot admin password on 3 Dec: said ignore for now (he may find it himself); if needed again: reset via a repo file would need rebuilding (see git history ea7097f / revert 815381f).

## AWS state (owner did these)
t3.micro Sydney, Elastic IP 52.65.195.181 attached, credit mode Standard, termination protection ON, port 0 rule removed, DuckDNS IP updated. Security group has 8000 and 8443. NOT done yet: HTTPS ON in Settings > HTTPS (DuckDNS name + token; app downloads Caddy itself, DNS challenge, port 8443, no commands) and test https://NAME.duckdns.org:8443/app; then delete port 8000 rule; check SSH 22 rule (My IP only); EBS snapshot; strong new password; Security check card. IAM role: do NOT attach. EBS encryption / CloudWatch: skip. Old IP 13.238.142.205 is dead.

## Remaining work (priority)
1. EARLY/LATE tag bug: a coin that already pumped and fell back (BREV 3 Dec) is still EARLY. Use recent peak (1h/4h high) / 'tot' so far; mark LATE if far below peak or most of the move done. Compare tags in the track record.
2. Gainers Telegram message is too long/noisy: sirf liquid coins, one short line; he may have switched it OFF.
3. 'Updated X ago' line only on Narratives, Board, Flow, Unusual; add to Daily Range, Pattern screener, Alerts, Scripts.
4. After HTTPS: Install app (PWA), then APK via pwabuilder.com (check manifest + service worker first); own notifications: ntfy first (needs only a secret topic), then Web Push (VAPID, needs library check on server), then maybe FCM native. Fix 'Failed to fetch': auto-retry + refresh on visibility.
5. AI keys in Settings (Gemini = Main chat, Groq = Backup, one more = Alert notes). FreeLLMAPI needs separate hosting: later. ONCHAIN.on default True in pump_config only adds on-chain notes to automatic alerts when an AI key exists; wallet-flow AI button works anyway.
6. Narrative history has no backfill: pie empty until events are 24h old. Month-end: he sends the downloaded CSVs to analyse what really worked (pumped vs not: vx, up_lo, why, tag; narratives that moved).
7. Older gaps: OI/liquidity filters silently off if Binance blocked; news.context ignores query; pump_download/pump_lab still Binance; TON/Helius keys unused; Etherscan transfers capped at 100; research_pumps chat tool waits up to 90 s.
