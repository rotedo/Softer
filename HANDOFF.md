# HANDOFF (2 Dec 2026, single file - replaces v6..v10). Repo rotedo/Softer (main). Read ONLY this in a new chat.

## How to work
- Owner = Ayush, CoinDCX futures hand-trader, ANDROID ONLY, no terminal, FREE Claude plan (small limit). Reply SHORT Hinglish, tables for numbers, no emoji icons. He asked: DO NOT end with questions in the long-running chats; ask only when truly blocked. Never ask him to paste secrets. Say when something ran on FAKE data only.
- Goal: catch the START of rare 100-400% one-sided pumps. App only SIGNALS (Telegram), never trades. PWA (app.html) + Python server + Telegram.
- Rules: chart candles only from CoinDCX; raw candles / liquidations NOT stored; narratives history + Unusual coins log ARE stored (he allowed, 20 GB; he downloads from Settings > Saved data, then clears there); code never sees the future; live scanner OFF by default (kv pump_live); never run on real Telegram without him; never commit app.db. Server pulls GitHub main every ~10 min and restarts. Push clone: /home/claude/softer.
- Sandbox has NO internet and no pip: real-network tests only via GitHub Actions (`lab/job.json` -> pump-lab; `chain_scan.trigger`; `mine.trigger`), results in lab_results/*.md and in app > Lab results. Before building: `git pull --rebase origin main` (he also uploads files from other chats).
- Commit trailers: Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> + Claude-Session line from the system reminder.
- Tests (plain python, fake data): test_narr_track, test_narr_hist, test_app_tools, test_ai_wallets, test_candle_scan, test_unlock, test_server, test_market, test_onchain, test_inbox, test_pump, test_ai_gate, test_lab, test_shape, test_big, test_patterns, test_exchanges. test_extras fails (old, unrelated).

## Pages (app.html NAV)
Dashboard, Market board, Money flow (tabs: Money in / out / Pump chance / Suddenly started), Pattern screener (+30 candle patterns), Daily Range, Narratives, Unusual coins (NEW, live CoinDCX board, /api/unusual), AI chat, Scripts, Pump system, Alert Inbox, Lab results, Pump Research (+ Wallet flow AI card), Settings.

## Done and what was wrong before (all fake-data tested only)
| Item | Before | Now |
|---|---|---|
| Pump Explorer | simulated random coins | deleted; Pump Research (real CoinDCX candles) wired at /api/research/* (route was missing) |
| Candles for chart/AI/backtest/scripts | Binance fallback | CoinDCX only |
| Daily Range | positional slicing, 2-day shift (AKE) | calendar slots, only forming candle dropped, dates on chips, 'no candle' for gaps. NOT verified on live AKE |
| Scripts | one timeframe | up to 6 TFs per script; Unlock Pump/Dump preset id 201 |
| Narratives | only 24h snapshot | history saved each 10 min (store.narr_hist, tap card); top-10 hot narratives -> CoinDCX member coins (news.narr_coins) |
| Narrative truth | none | narr_track.py: event when narrative enters hot top-10 (none in last 24h); members + prices saved; judged after 24h / final after 3d on real 15m candles: pre_move, gain_after, lead_h (+ early, - late). Classes early_win, late_win (pre>=5% but gain>=win still WIN), ran_before, no_pump. Pie + win rate on Narratives page; win line default 20%, buttons 20/30/40/50% re-judge from stored per-coin gains. /api/narr/winrate?win=, /api/narr/coin?sym= (days coin was in hot narrative) |
| AI chat | RSI + levels + pump tools | app_tools.py: board, coin, unusual, money_flow, narr_*, range_scan, candle_scan, research_pumps/report, scripts_list, script_test, inbox, lab_list/read, wallet_flow + run_backtest, save_script (saved OFF; he turns ON). market_assistant.LEVELS regex routes these to the tool loop |
| On-chain AI | none | onchain.ai_wallets: AI reads real Etherscan/DEX rows (EVM only; Etherscan free lacks BNB/Base); works even if cfg.ONCHAIN.on False |

## Live pump detectors (pump_live.py, pump_config.py BIG) - unchanged
- Trigger A: green 5m candle, vol >= 8x, 1h move >= 6%. Trigger B: 1h vol >= 6x, 1h >= 3%, price <= 30% above 24h low. Continuation alerts every +10%, max 5/coin. Real 60-day data: no auto-trading edge; ~12 alerts/day, ~10% reach +50%, ~85% hit a 5% SL: use as candidate feed for a human.
- 24h Alert Inbox (tick keeps only name+time); AI step before alerts (ai_gate.py, alert always sent); on-chain notes in alerts (pump_config ONCHAIN['on'] True = alerts call Etherscan/DEX when an AI key exists; he doesn't need to touch it); FreeLLMAPI preset (needs his own self-hosting).
- Pattern mining (lab_results/pattern_mine.md): no candlestick pattern has edge; momentum signals (volume spike, 20-candle breakout, RSI>70) appear before big moves 1.5-2.6x more. Chain map in lab_results/chain_map.md.

## Saved data (unusual_log.py, tables in app.db)
- Unusual coins: ONLY the first catch of a coin (none in last 6h) is saved in unusual_events (sym, time, price, why, tag). After 24h judged on real 15m candles: max_gain, max_dd, start_h (hours from catch until the pump started), peak_h, pumped yes/no at the win line (20% default; buttons 20/30/40/50). No 5-minute log (old unusual_log table is dropped). Loop (every 5 min check, not saved) started in main.py; switch kv `unusual_log`.
- Unusual page top = track record (/api/unusual/stats?win=): judged, pumped, no pump, median start hour, last 10 catches.
- Settings > Saved data: Download (CSV, /api/export?name=) and Clear (POST /api/export/clear) for narr_hist, narr_events, narr_members, unusual_events. CLEAR DOES NOT RESET PIE/HIT-RATE: judged (final) events are first counted into kv `cleared_totals` (narrative classes per line 20/30/40/50; unusual judged + pumped per line), then deleted; unjudged events stay. narr_hist/narr_members just go. Claude cannot reach his EC2; he clears himself.
- Idea he wants: compare pumped vs no-pump unusual catches (why text, up_lo, vx) to improve detectors.

## Unusual page details (3 Dec)
- Page shows 'Pakda gaya' time (unusual_time.py, by another chat): first time a coin was seen EARLY; kept in kv `unusual_seen`; after restart/gap it uses the first catch saved in unusual_events (<6h). Catch loop runs every 60 s on the server (unusual_log._loop), even if the app is closed.
- EVERY push of Claude = server auto-pull + RESTART (~10 min). Batch changes into few pushes. In-memory state is lost on restart; keep important state in the database.
- BUG TO FIX FIRST: tag EARLY is only 'up_lo <= 60%' (price vs 24h low). A coin that already pumped and fell back (e.g. BREV 3 Dec: pumped 0.0534 -> 0.0628 in 07:00-07:40, at 08:01 back to 0.0574, still shown EARLY with vol 54.9x) is wrongly EARLY. Fix: use the recent peak (e.g. 1h/4h high from 5m candles in market_live) and mark LATE if price is far below peak or the 1h move is mostly done. Judge result (24h later) already records start_h, so compare EARLY vs LATE tags there.
- Shared repo: the owner also uploads files from other chats (he re-uploaded app.html once). ALWAYS `git pull --rebase origin main` first and merge conflicts by hand, never overwrite his files.

## Open ideas / known gaps
1. Gate live alerts by volume spike + 20-candle breakout + RSI>70 and test with lab on 60 days.
2. Narrative history has no backfill: pie is empty until events are 24h old.
3. OI/liquidity filters silently off if Binance blocked; news.context ignores its query; pump_download/pump_lab still Binance; TON/Helius keys unused; Etherscan transfers capped at 100.
4. research_pumps chat tool waits up to 90 s; chat loop max 5 tool steps.
5. Needs from him: AI keys (3-4), optional Blockscout key. Claude cannot create accounts.
