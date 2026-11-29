# useful5m  (multi)
```
USEFUL-ALERT test (15-min charts). Useful = price rises >=10% within 24h after the alert (long only). A = search, B = unseen check, C/D untouched.
45 days, 121 + 121 coins in A + B. Alerts/day is for ALL ~500 coins (A+B scaled x2).
universe coins (CoinDCX-listed, without your coins): 484; folds A/B/C/D by fixed order; only A and B loaded
O: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:30 UTC
VELVET: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:30 UTC
ONE: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:30 UTC
FET: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
BIGTIME: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
CFG: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
INIT: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
HAEDAL: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
BLUR: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
BULLA: 9727 five-min candles from CoinDCX, 9727 candles, last 11-29 02:35 UTC
EVAA: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
MMT: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
PORTAL: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
LISTA: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
ICNT: 13248 five-min candles from CoinDCX, 13248 candles, last 11-29 02:35 UTC
universe coins with data: 242 (download 488s)

TOP 12 settings by the WORSE of A and B (so both groups must agree). columns: alerts, % useful(+10%/24h), % +20%, % +30%. est/day = alerts per day over all coins.
trigger | volume gate x | late gate %                    |  A: n  +10%  +20%  +30% |  B: n  +10%  +20%  +30% | est alerts/day
renko2pct_2up            vol>=10  late<=50  |   85  25%  12%   8% |  115  25%  14%   8% |   8.9
renko1pct_2up            vol>=10  late<=50  |  171  24%   9%   7% |  231  23%   8%   5% |  17.9
renko1pct_3up            vol>=10  late<=50  |  187  24%  12%  10% |  210  22%   8%   5% |  17.6
renko2pct_3up            vol>=3   late<=50  |  340  22%  10%   5% |  345  22%  13%   6% |  30.4
renko2pct_2up            vol>=10  late<=20  |   79  23%   9%   6% |  106  22%  12%   7% |   8.2
kagi4pct_yang            vol>=5   late<=50  |  238  25%  11%   6% |  242  21%  10%   5% |  21.3
kagi4pct_yang            vol>=3   late<=50  |  367  22%  10%   5% |  375  21%   9%   5% |  33.0
renko2pct_3up            vol>=5   late<=50  |  225  21%  10%   6% |  231  24%  16%   8% |  20.3
kagi2pct_yang            vol>=10  late<=50  |  180  21%   9%   8% |  202  21%   9%   7% |  17.0
renko1pct_2up            vol>=10  late<=20  |  154  21%   6%   5% |  211  23%   7%   5% |  16.2
renko2pct_2up            vol>=5   late<=50  |  237  23%  11%   6% |  287  21%  10%   5% |  23.3
renko1pct_3up            vol>=10  late<=20  |  169  21%   9%   7% |  191  20%   8%   4% |  16.0
for comparison, ANY green 15-min candle with volume >=3x and a trigger: A 15375  15%   6%   4% | B 16836  15%   6%   4%

CHOSEN: renko2pct_2up vol>=10x late<=50%. It gave 40 alerts in the last 14 days in A+B (with 24h of future known).
BLIND LIST (5 random alerts, times = IST when the 15-min candle closed). Answers below are for Claude only, do not show before the user reports:
  TREE      20-Nov 19:50 IST  price 0.03219
  RIVER     23-Nov 19:30 IST  price 0.6421
  HEMI      23-Nov 19:30 IST  price 0.003396
  SAHARA    24-Nov 06:40 IST  price 0.005263
  LYN       25-Nov 16:15 IST  price 0.01765
ANSWERS (best price within 24h after the alert):
  TREEUSDT  +0% in 24h
  RIVERUSDT +5% in 24h
  HEMIUSDT  +3% in 24h
  SAHARAUSDT +18% in 24h
  LYNUSDT   +1% in 24h

SUCCESSFUL PUMPS (labelled): 8 alerts in the last 30 days were followed by +30% within 24h; 5 random ones. 'already' = how much price had risen from the low of the previous 24h when the alert came; 'left' = best price within 24h after the alert; 'caught' = left / (already + left).
coin      alert IST            alert price    already   left(24h)   caught
ESPORTS   31-Oct 19:00 IST  0.008403     +   24%   +   84%     78%
LYN       01-Nov 21:55 IST  0.01582      +   13%   +   42%     76%
CLANKER   04-Nov 04:55 IST  14.86        +   35%   +   82%     70%
HANA      08-Nov 18:20 IST  0.01433      +    8%   +   38%     82%
BTW       10-Nov 19:10 IST  1.0277       +    8%   +   32%     79%
```
(took 558s; real data: CoinDCX candles for your coins, Binance Vision for the rest)