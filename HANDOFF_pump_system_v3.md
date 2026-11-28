# HANDOFF v3 — FlowMap/Softer pump system (NEW CHAT: read ONLY this file; old handoffs were deleted on purpose)
Written 2026-11-28 ~20:30 IST. Goal: keep the next chat SHORT (limit!). Read lab_results with `head -100`/grep only. ONE add_repo + ONE shallow clone. Write code in one go, test once, push once.

## User (Ayush)
Crypto futures trader, ANDROID PHONE ONLY (no terminal), FREE Claude plan, speaks Hinglish by voice. Reply in SHORT HINDI, points, end with a few lines, and ASK a few questions every time (doubts, other ways to catch). Never ask him to paste secrets. Say clearly when something was tested only on fake data. Mention leverage/tiny-capital risk once, kindly (capital ~Rs 400, thinks 5x). Wants everything built in ONE go, problems reported after.
Wants: catch big pump moves on CoinDCX futures coins (~505), FEW trades but good win rate (even 18 trades/month is fine), not necessarily from the very bottom (missing the first 5-10% is OK), one best coin when several pump together, none while a trade runs. Win rate need not be 100%: pumps keep running so reward/risk matters (report minimum reward/risk). Wants leverage vs result checked, Rs400 capital simulated.
He also wants pumps from coins with NO earlier pump history (sudden first pump), plus repeat pumpers. He once started "एक और चीज़" and never finished: ask him.
His process (walk-forward by COIN groups, anti-overfitting): split coins into 4 groups of 25% (A,B,C,D). Find what abnormal happened BEFORE pumps on A, build ONE professional setup, run it UNCHANGED on B; if good -> run on the remaining C+D (50%); if bad -> try other setups (back to A). Never tune on the group being tested.

## Rules (unchanged)
- Chart candles ONLY CoinDCX (live). OI/funding/order book/taker/history from any exchange (Binance), never for charts. Only CoinDCX-listed coins.
- Nothing stored (20 GB limit): lab keeps data in memory only and deletes it as it goes. GitHub holds only Python code; thresholds in UI /pump Settings tab. Server pulls GitHub main ~10 min.
- Code must NEVER see the future. Own setups in pump_custom.py. Telegram alerts with Hindi "कारण:".
- Live is OFF by default (kv `pump_live`), NEVER run on real CoinDCX/Telegram: expect first-run bugs. Forward-test first 3-4 live alerts WITHOUT real trades.

## Repo
github.com/rotedo/softer (GitHub says it moved to rotedo/Softer; pushes still work), branch main. add_repo tool (user linked GitHub). Python stdlib + websockets.
Files: main.py, web.py, app.html, pump_config.py (defaults+validation), pump_strategies.py (sensors, quality(), decide(), strength()), pump_engine.py (label_pumps, alerts_for, run_coin), pump_select.py (Selector), pump_live.py, pump_web.py, pump_ai.py, pump_vision.py (Binance Vision loader), pump_lab.py (modes profile/test/universe/history/dcxcheck/diag/wf), pump_diag.py (NEW: why alerts lose, exits, Rs400 bootstrap), pump_wf.py (NEW: walk-forward by coin groups), pump_custom.py, tests test_pump.py/test_lab.py (FAKE data only, all pass).
Real-data lab: sandbox has no Binance access. Write lab/job.json (dict or LIST) -> push main -> GitHub Action runs pump_lab.py and commits lab_results/<name>.md. Poll: `git fetch -q --depth=1 origin main; git ls-tree -r origin/main --name-only | grep lab_results/<name>.md; git show origin/main:lab_results/<name>.md | head -150` (1-15 min). Before push: `git fetch --depth=50 origin main && git rebase origin/main`, `git push origin HEAD:main`.
Vision: newest day missing; OI/funding/taker/candles exist for any OLDER day (30-day limit is only Binance live API). CoinDCX public candles API has old 5m candles (candles only).
Commit trailers: Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> + Claude-Session line from the system reminder.

## Key results so far (real data)
- Pump facts (history study Jan-Oct 2026, 499 coins): ~12 pumps/month of +70% in 24h; pre-pump first sign = volume x10 + trades x5 spike (fires on ~99/119 pumps, false ~0.76/day/coin), OI often FALLS 5-20% before the bottom and rises only after the move starts, taker-buy share useless, funding-negative fires late. First spike is often only a warning; real run can come hours later. Some coins pump again and again (AKE, AIN, BLESS, ARIA, BULLA, BTW).
- Old live defaults (3 sensors agree + selector 3/day): 30 days, 499 coins: 24.7% right (+10%/6h), caught 20/240 pumps. Selector picks the FIRST firing coin after its window opens, not the best.
- diag1 (796 alerts/30 days, no selector): median worst dip -4.3% in 6h, only 18% reach +10%; all 6 exit rules x (alert-close entry / 2% pullback entry) NEGATIVE (-0.5..-1.4% per trade after 0.4% costs, PF 0.45-0.84); 0 of ~90 single filters positive in both time halves; Rs400 best case median Rs310 (risk 2%/trade). Leverage 5x irrelevant at risk<=5% (position=1x capital when stop 5%).
- CONCLUSION: the old 3-sensor setup has no edge. Do not trade real money. Live ON = watch only.

## New design in code: pump_wf.py (tested on FAKE data only until wf1 result below)
Rule family (settings, not hard numbers): V volume>=Vx (5/10/20), T trades>=Tx (0/3/5), R 1h rise>=R% (0/3/6), RUN max % above 3h low (8/15/30), OI any/fall/rise, BRK breakout above 2h high, EXIT (stop3 trail3@3 / stop5 trail5@5 / stop5 none). Base: green candle, not thin, wick<=0.6. Cooldown 288 candles per coin. stage "discover": 1458 settings scored on group A only (score = mean - 0.5*stderr, n>=nmin), smoothed with one-step neighbours (plateau), best 5 tested unchanged on B (also first/second half of period, pumps caught, reward/risk, win rate needed), Rs400 table (leverage 1-10x x risk 5-100%, one trade at a time, strongest coin). stage "final": job {"stage":"final","rule":{V,T,R,RUN,OI,BRK,EXIT}} runs on C+D (never used) — run ONCE, user phrase "फाइनल चलाओ". Folds = md5 order of symbols (job "fold_of" overrides, used in tests). Caveat: groups share the same dates (market regime), so also check the half-period split.

## RESULT wf1 (real data, 60 days Sep28-Nov26, 499 coins, groups A/B/C/D = 125/125/125/124; lab_results/wf1.md — read with head -40)
- Searched 1458 rules on A only. Only 19 had a positive plateau-smoothed score. Best (#1-#4 all same): V=20 T=3 R=6 RUN=15 OI=rise BRK=0 EXIT=stop3 trail3@3. On A: 69 trades, win 41%, avg +0.51%, reward/risk 1.9. On B (unchanged): 78 trades, win 37%, avg -0.59%, PF 0.71, reward/risk 1.2 (needs 45% win). Negative in BOTH halves of the period on B. => OVERFIT to A. Rs400 on B: Rs209-282 (best, 1x) ; leverage >=3x with 10%+ risk -> Rs0-100. C and D were NOT touched (frozen final test still available).
- Catch stats of that rule: caught ~22-27 of 117-123 pumps (+30%) per group, only 2-4 early (<=10% up); big +100% pumps caught 2-5 of 12-20.
- So: even a plateau-checked rule from the pre-pump pattern (volume x20 + trades x3 + OI rise) fails out-of-sample with 5-min candles + buy-at-alert. Honest: no edge found yet. Do NOT run the final stage with this rule.
## Ideas for next chat (ask user which first; keep each test one job)
1. Alert is AFTER the first spike candle, so entry is late and costly: test entry on pullback/retest after the spike (price drops back 30-60% of spike then breaks the spike high), with stop under the retest low (tighter, better reward/risk).
2. Two-stage: first volume x10 spike = put coin on a WATCHLIST (no trade); trade only if within 2-6h price breaks the spike high with volume again (second leg).
3. Rank by coin: repeat pumpers (pumped in the last 30-60 days, from PAST data only) vs coins with no history; compare separately.
4. Larger sample: 120-180 days instead of 60 (more pumps per group), same A->B protocol; add rules as new GRID keys in pump_wf.py.
5. If still nothing: tell the user plainly that pump alerts from public candles/OI have no tradable edge at his costs; use Live only as a watch-list.
