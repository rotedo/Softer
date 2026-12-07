# SMART MONEY / PRICE ACTION CONFLUENCE TEST (real CoinDCX, 90 days)

08-Sep 03:10 PM to 07-Dec 03:10 PM IST | Rs 1000 account, Rs 200 risk per trade (20% margin, leverage = 1/stop distance), max 5 open | fee 0.08% + slippage 0.10% per side | funding
Combinations tried 2,880, passed 0. Chosen on group A days 1-60 only (win >= 40% and positive expectancy in both 30-day halves).

Order flow: volume spike (>= 1.5x the 20-bar average) is tested. Open interest: Binance OI history: HTTP 451; Bybit OI history: HTTP 403. CoinDCX candles carry no OI history, so OI is not in the rules.

No setup passed the group A filter (win >= 40% and positive expectancy in both halves).

## Each concept alone, no selection (group B, 90 days, target 1.5R, both sides, 15m + 1h)

| Test | Trades | Win/Loss | Win % | Avg R | Total R | Rs 1000 became | Max drawdown |
|---|---|---|---|---|---|---|---|
| any signal | 61 | 31/30 | 51% | -0.16 | -3154.2 | Rs -102 | 102% |
| fvg | 44 | 17/27 | 39% | -0.14 | -1574.0 | Rs 89 | 97% |
| ifvg | 11 | 2/9 | 18% | -0.16 | -1950.9 | Rs -87 | 109% |
| ob | 57 | 21/36 | 37% | -0.14 | -1331.6 | Rs 78 | 95% |
| sr | 108 | 48/60 | 44% | -0.16 | -2766.9 | Rs 86 | 97% |
| flip | 43 | 19/24 | 44% | -0.15 | -2303.1 | Rs 34 | 98% |
| trendline | 40 | 19/21 | 48% | -0.16 | -1554.0 | Rs -173 | 106% |
| trend | 5 | 0/5 | 0% | -0.14 | -1894.4 | Rs -102 | 110% |
| mss | 27 | 9/18 | 33% | -0.14 | -1637.4 | Rs -26 | 103% |
| bos | 15 | 3/12 | 20% | -0.14 | -2514.2 | Rs -6 | 101% |
| cisd | 5 | 0/5 | 0% | -0.15 | -2002.8 | Rs -119 | 112% |
| sweep | 24 | 8/16 | 33% | -0.16 | -2676.3 | Rs 56 | 99% |
| vol | 15 | 3/12 | 20% | -0.16 | -1888.6 | Rs -1 | 100% |

## By number of concepts present (group B, 90 days, target 1.5R)

| Test | Trades | Win/Loss | Win % | Avg R | Total R | Rs 1000 became | Max drawdown |
|---|---|---|---|---|---|---|---|
| 1+ concepts | 61 | 31/30 | 51% | -0.16 | -3154.2 | Rs -102 | 102% |
| 2+ concepts | 63 | 32/31 | 51% | -0.16 | -3096.7 | Rs -133 | 102% |
| 3+ concepts | 54 | 22/32 | 41% | -0.15 | -2874.4 | Rs -5 | 100% |
| 4+ concepts | 5 | 0/5 | 0% | -0.15 | -2657.1 | Rs -112 | 111% |
| 5+ concepts | 5 | 0/5 | 0% | -0.15 | -2173.6 | Rs -111 | 111% |
