# HANDOFF v10 (2 Dec 2026) - read this + v9 (what was fake/fixed) + v8 (detectors, inbox, AI gate, lab). Repo rotedo/Softer (main)
Owner rules are in v8. Sandbox has NO network: everything below was tested on FAKE data only; first real run happens on his server.

## Built this session
1. Narrative history (store.narr_hist): % / cap / vol of every CoinGecko narrative saved forever each 10 min. Tap a narrative card -> day list. /api/narr/history.
2. Narrative tracking (narr_track.py, tables narr_events + narr_members in app.db, kept forever, owner allowed 20 GB):
   - member history: which CoinDCX coin was in which hot narrative on which day (/api/narr/coin?sym=)
   - event = narrative enters hot top-6 (no event for it in 24h) with member prices at that moment
   - judged after 24h (final after 3 days) on REAL CoinDCX 15m candles (not stored): best member pre_move, gain_after, lead_h (+ = we were early, - = narrative came that many hours after move start)
   - classes: early_win, late_win (pre_move >= 5% but gain >= 20% still counts as WIN, as owner asked), ran_before (move already over), no_pump
   - Narratives page top: pie + win rate + last 10 events. /api/narr/winrate. Thresholds WIN=20, LATE=5, WINDOW 3d at top of narr_track.py (owner can change).
   - History starts from first server run; no backfill possible.
3. AI chat reaches every page (app_tools.py, loaded in agents.py TOOLS + CHAT_SYS): board, coin, unusual, money_flow(in/out/sudden/early), narr_now, narr_coins, narr_winrate, narr_coin_days, narr_history, range_scan, pattern_list, candle_scan, research_pumps, research_report, scripts_list, script_test, inbox, lab_list, lab_read, wallet_flow; plus old run_backtest, save_script (saves OFF), scan_pattern. market_assistant.LEVELS regex widened so these questions use the tool loop (open 'suggest memes' questions still use the live-board assistant).
   - AI cannot switch scripts ON, edit settings of other pages or trade.
4. 'Suddenly started' money flow tab, Wallet flow (AI) card, Pump Explorer removed (see v9).

## Open
1. Pump Research 'unusual coins now' page list: AI tool `unusual` exists; no page yet (owner said nothing built there).
2. pump_config ONCHAIN['on'] default True: owner did not understand 'default switch'; it only controls on-chain notes inside automatic alerts. Explain simply (ON = alerts call Etherscan/DEX when AI key exists) before changing.
3. Chat tools could be slow for research_pumps (waits up to 90 s). Chat loop max 5 tool steps.
4. Older list: OI/liquidity filters off if Binance blocked; news.context ignores query; pump_download/pump_lab still Binance; test_extras fails (old).
