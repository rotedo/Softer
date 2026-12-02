# HANDOFF v9 (2 Dec 2026) - read this + v8 (v8 = detectors, inbox, AI gate, lab). Repo rotedo/Softer (main)
Owner rules are in v8 (short Hinglish, tables, 2-4 questions, Android only, no market data stored, sandbox has NO network: real-data checks only via GitHub Actions).

## What was SIMULATED / WRONG and is now fixed
| Item | Was | Now |
|---|---|---|
| Pump Explorer page | random fake coins (simCoin), fake AI text | deleted; menu item removed; Pump Research is the real one |
| /api/research/* | pump_research.py was never routed in api.py (page would 404) | routed in api.py |
| Chart/AI/backtest/scripts candles | Binance REST fallback | CoinDCX only (aggregator.rest_candles) |
| Daily Range | positional slicing: dropped wrong candle, gaps shifted days (AKE 2-day shift) | calendar-slot mapping, only the forming candle dropped, dates shown on chips, 'no candle' for gaps. Could NOT be verified on live AKE (no network) - check in app |
| Scripts | one timeframe | many (max 6) in one script, e.g. '5m, 15m, 1H' |
## New
- Money flow: 4th tab 'Suddenly started' (1h inflow >= 3x own 24h hourly average, >= $20k).
- Wallet flow (AI) card on Pump Research page -> /api/onchain/ai?sym=PEPE -> onchain.ai_wallets: AI reads real Etherscan/DEX rows (who sent to whom). Works even if cfg.ONCHAIN['on'] is False (that switch is for the automatic alert step). EVM chains only; Etherscan free lacks BNB/Base.
- Narratives 'Coins to watch inside hot narratives' already existed (news.narr_coins, /api/narr/coins): top-6 rising CoinGecko categories -> coins on CoinDCX sorted by volume x, 1h move, flow; 'late' ones last.
- Unlock Pump/Dump preset script (id 201).
- Narrative history: every CoinGecko narratives fetch (10 min) is saved forever in app.db table narr_hist (owner allowed; ~40 rows/10 min). /api/narr/history?id=&days=; tap a narrative card = daily % list. Starts from first run (no past backfill).
## Still open
1. Pump Research backend still has no 'unusual coins now' list (Explorer idea). snapshot_loop (order-book averages) is NOT started anywhere - good, nothing stored.
2. ONCHAIN.on default True in pump_config (he wants OFF until FreeLLMAPI works).
3. OI/liquidity filters silently off if Binance blocked; news.context ignores query; AI alerts get no OI/funding; pump_download/pump_lab still Binance; TON/Helius keys unused; test_extras fails (old, unrelated: trades tid assertion).
4. Nothing here was run on real network.
