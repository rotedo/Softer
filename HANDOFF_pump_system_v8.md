# HANDOFF v8 (2 Dec 2026) - read ONLY this file in a new chat (replaces v6 + v7). Repo: rotedo/Softer (main)

## How to work
- Owner = Ayush, CoinDCX futures hand-trader (Rs100 margin x10, 4-5% SL, longs and shorts, capital ~Rs400), ANDROID ONLY, no terminal, FREE Claude plan (small limit). Reply in SHORT Hinglish, tables for numbers, end with 2-4 questions, no emoji icons. Never ask him to paste secrets. Say when something ran on FAKE data only. He is under money/psychological pressure (turned 400 into 1000, back to 400): be kind and honest, mention leverage risk at most once.
- Goal: catch the START of rare 100-400% one-sided pumps (FIGHT, EVAA); app only SIGNALS (Telegram), never trades. App = PWA (app.html) + Python server + Telegram.
- Rules: chart candles only from CoinDCX; nothing stored except what he ticks (20 GB limit); code never sees the future; live scanner OFF by default (kv `pump_live`); never run on real Telegram without him; never commit app.db (.gitignore). Server pulls GitHub main every ~10 min and restarts.
- Real-network tests only via GitHub Actions (sandbox has no internet): `lab/job.json` -> pump-lab; `chain_scan.trigger` -> chain-scan (lab_results/chain_map.md); `mine.trigger` -> pattern-mine (lab_results/pattern_mine.md). Push, then `git fetch` and look for the file (about 5-10 min). Results are also readable in the app: Lab results.
- Before building: `git pull --rebase origin main` (he also uploads files from other chats; one such upload = pump_research.py + a "Pump Explorer" page with SIMULATED data, not wired to real data yet). Commit trailers: Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> + Claude-Session line from the system reminder.
- Tests (plain python files, fake data): test_big, test_pump, test_market, test_lab, test_shape, test_server, test_exchanges, test_inbox, test_onchain, test_ai_gate, test_patterns, test_candle_scan. test_extras fails (old, unrelated).

## Live pump detectors (pump_live.py, config pump_config.py BIG)
- BIG-MOVE WATCH. Trigger A: green 5m candle, volume >= 8x usual, 1h move >= 6%. Trigger B: 1h volume >= 6x and 1h move >= 3% and price <= 30% above 24h low (dead-base coins like FIGHT). Continuation alerts every +10%, max 5 per coin. Old 3-of-4-sensor pipeline alerts late (+30..60%).
- Real-data facts (60 days, 5m): auto-trading these alerts has NO edge; judged as a CANDIDATE FEED for a human: ~12 alerts/day, ~10% reach +50%, ~85% hit a 5% SL. Trigger B best recall (9/14, 9/13). Detector settings were NOT changed this session.

## Built in the last sessions (all tested on fake data; parsing of DexScreener/GeckoTerminal verified on real data)
1. 24h Alert Inbox (Inbox page): every alert kept 24h with price, trigger, volume x, 1h move, max % after; tick button; ticked coin keeps ONLY name + alert time forever (kv pump_hits); daily hit-rate; "AI chance ticked vs others".
2. AI step before alerts (ai_gate.py): when AI keys exist and cfg.AIGATE on (wait_sec 90), a thread asks the LLMs (our numbers + on-chain/DEX notes + news) for a chance %, alert ALWAYS goes out (with "AI chance: N%" only if answered). Pending alerts are saved (kv pump_pending) and sent after a restart.
3. On-chain/DEX facts (onchain.py, only ai_gate uses it): DexScreener (token picked by 24h volume; tokens whose liquidity exceeds their market cap are dropped as fake - real data showed billions of fake liquidity), GeckoTerminal DEX trades for EVERY chain without key (buys vs sells, biggest trade, busiest wallet; ~10 calls/min limit, 429 possible), Etherscan V2 key then Blockscout PRO key for token transfers (EVM; BNB has no free source). TON Center / Helius keys can be stored but are not used.
4. Settings > Blockchain keys (where to get each key is written there) and AI keys with presets incl. FreeLLMAPI (own router, http://127.0.0.1:3001/v1, not running on his server - he must self-host it; models "auto").
5. Pattern screener: any interval (5 min - 7 days, steps of 5; up to 4 at once; > 2h loaded from CoinDCX 1h/4h/1D candles, codes "60","240","1D" verified) and a "Candle patterns" card: 30 candle/indicator signals (candle_patterns.py, no look-ahead), tap = explanation, scans newest closed candle of every coin (candle_scan.py, /api/candles/patterns, /api/candles/scan).

## Real-data results this session
- Chain map (lab_results/chain_map.md): of 493 CoinDCX futures coins (without majors) main DEX chain = Solana 214, Ethereum 96, BNB 61, Base 59, TON 5, Sui 4, rest 1-3 each; 28 exchange-only. Many "ethereum/solana" matches for L1 coins (FIL, SUI, TAO, APT) are wrapped/fake - the ranking was fixed afterwards but L1 coins still have no real DEX token.
- Pattern mining (lab_results/pattern_mine.md): 162 coins pumped 10-200% in 2 days vs 49 control; 5m/15m/4h/1d; 30 signals. NO candlestick pattern has an edge (best +0.09R, win ~38-41% = random 40%). Only momentum signals appear before big moves more often (lift on 5m/15m/4h/1d): volume spike 1.6-2.3x, breakout of 20-candle high 1.5-2.3x, RSI crossing above 70 1.5-2.6x; control group shows similar lifts, so they are "move already starting" signals, not predictions. Conclusion: do not add more patterns; improve alert FILTERING (fewer, better alerts) instead.

## Pending / ideas
1. Wire pump_research.py (his upload) to real data or delete it; its "Pump Explorer" page is simulated.
2. Use mining result: gate alerts by volume spike + 20-candle breakout + RSI>70 agreement, test with lab on last 60 days.
3. Combined "Top candidates" list (narrative heat + early trigger + acceleration). Logo/icons in pwa.py.
4. User must create: AI keys (Groq/OpenRouter/Cerebras etc., 3-4 are enough), Etherscan key (done by him), optional Blockscout key. Claude cannot create accounts or log in with his email (free plan has no browser/computer control; never share email passwords).
5. Old lab results were deleted (still in git history); only early5m, big5m, chain_map, pattern_mine remain.

## 2 Dec 2026 (later): scripts screener
- aggregator.rest_candles now uses CoinDCX candles ONLY (Binance REST removed): chart, AI chat tools, backtest, scripts all use CoinDCX. Open: pump_download/pump_lab (research, Binance), OI/funding/24h-volume still from Binance/Bybit, screener spike detector still reads the Binance ticker (watch list empty while COLLECT=0).
- Scripts: TF box accepts several ("5m, 15m, 1H"); screener loop wakes 12 s after each 5m boundary; Test coin box empty (uses first favourite coin).
- New preset script id 201 "Unlock Pump/Dump 10min" (5m, coins STABLE PIEVERSE PUMP CRO ZRO, pump >= 5% / dump >= 10% inside 2 candles; kv presets_unlock_v1). CRO is probably not on CoinDCX futures (not in chain_map). Test: test_unlock.py.
