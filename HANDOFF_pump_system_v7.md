# HANDOFF v7 (30 Nov 2026) - read this first in a new chat
Older detail: HANDOFF_pump_system_v6.md (UPDATE 1-12 inside). This file = what changed after.

## Owner
Ayush, CoinDCX futures hand-trader, Android only, no terminal, free Claude plan (small limits). Wants SHORT Hinglish replies, tables for numbers, 2-4 questions at the end. No emoji icons. Light-blue design, obsidian flow colours (grey = up, black = down).

## Goal
Catch the START of rare 100-400% one-sided pumps (FIGHT, EVAA). Give LONG/SHORT candidates. App = PWA website (app.html) + Python server + Telegram alerts.

## Live detectors (pump_live.py, config in pump_config.py BIG)
- Old pipeline (3-of-4 sensors, filters, SELECT 1 coin/cycle) = late; it alerts after +30..60%.
- BIG-MOVE WATCH (went live 30 Nov ~08:00, so FIGHT/EVAA of the last 2 days were NOT covered):
  - Trigger A: green 5m candle, volume >= 8x usual, 1h move >= 6%.
  - Trigger B (new): 1h volume >= 6x usual and 1h move >= 3% and price <= 30% above 24h low. Catches dead-base coins like FIGHT.
  - Continuation alerts every +10%, max 5 per coin. Tests: test_big.py.
- Lab early5m result: V1 (= trigger B) best recall (9/14 and 9/13 on coin folds) at ~18 alerts/day, ~4% reach +50%. V0 (= trigger A) ~6-7/day, ~9% reach +50%. EVAA starts 15-Nov / 18-Nov / 26-Nov still missed by every detector (OPEN).
- Episode "start" in lab tables = up to 3 days before the real pump, so those tables show a dead base.

## App (app.html, drawer menu)
Dashboard (Movers 5m/15m/30m/1h/4h/24h, hot narratives, alerts), Market board (live CoinDCX), Money flow (new: coin type All/Large/Mid/Small/Meme via /api/cap, 1h/4h/24h, money in/out/"Pump chance"; flow = green minus red candle USD volume, a proxy), Draw & scan (new), Narratives, AI, Scripts, Pump system, Lab results (new, reads /api/lab), Settings.
- Draw & scan: draw price / volume / RSI shape with a finger, "Scan live now" matches every coin's last n candles (shape_scan.py, score = 0.6*(1-2*rmse)+0.4*corr), "Check past" slides over stored candles and shows what happened after (only ~2.5 days of 5m candles are in memory, KEEP=720, so small sample). POST /api/scan.
- Pull-to-refresh disabled with overscroll-behavior. It is a website/PWA (install via browser "Add to Home screen"). Real APK possible later via PWABuilder from an HTTPS URL; not done.

## Backend map
api.py routes: /api/market, /api/narratives, /api/narr/coins, /api/chat (+/api/chat/job), /api/cap, POST /api/scan, /api/lab, /api/lab?f=file.md.
market_live.py (in-memory CoinDCX 5m candles, refresher sleeps 10 min after last view), shape_scan.py, news.py (CoinGecko narratives, cap_map), market_assistant.py + agents.py (AI chat), llm.py (multi-key provider failover).
Lab: GitHub Action runs lab/job.json -> lab_results/<name>.md (also visible in app: Lab results, and on GitHub).
Tests: test_big, test_pump, test_market, test_lab, test_shape (python3 file.py).

## Decisions
- Gemini to be replaced by free providers (Groq / OpenRouter / Cerebras keys in Settings > AI keys). OmniRoute not installed (MITM component, unaudited, "11.3B tokens" claim = ended offers). Owner will send OmniRoute + Free LLM API repo code; audit before running on his server.
- Never commit app.db (in .gitignore).
- Narratives = "where to look" helper only (leadership rotates).

## Pending
1. Logo (blue circle, grey/black candles) -> icons in pwa.py.
2. Delete unused files (verify imports/tests first).
3. Lab rerun on last 2 days (FIGHT, EVAA) with trigger B; EVAA early starts.
4. Combined "Top candidates" list (narrative heat + early trigger + acceleration).
5. Settings presets for Groq/OpenRouter/Cerebras; replace Gemini fully.
6. Forward test with Live ON; "final run" C+D folds only on owner's command.
