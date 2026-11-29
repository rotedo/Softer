# fail5m  (multi)
```
FAILURE test (5-min). Alerts = best setting of the 'useful' report. Useful = +10% within 24h.
45 days. universe coins with data: 242 (download 384s)
setting: renko2pct_2up vol>=10 late<=50.  alerts A 85, B 115; useful A 25%, B 25%

REASON TAGS: % of alerts that FAILED (<+10% in 24h) when the tag is present, vs without. Base fail rate shown. 'lift' = with-tag fail rate minus base.
tag                      |  A: n   fail%  lift | B: n   fail%  lift
late>20%                 |    6    50%  -25    |    9    33%  -41
late<5%                  |    -                |    2   100%  +25
big body>5%              |    8    75%   -0    |   11    45%  -29
upper wick>35%           |   22    73%   -3    |   33    67%   -8
below 24h high by >5%    |    8    88%  +12    |   14    43%  -32
1h move already>10%      |    1   100%  +25    |    2    50%  -25
vol>=30x                 |   13    85%   +9    |   16    94%  +19
night 00-06 IST          |   11    64%  -12    |   18    72%   -3
base fail rate: A 75%, B 75%

EARLY WARNING: a 5-min candle closes >1.5% below the alert price within the first 6 candles (30 min).
group | with warning: n  useful%  | without: n  useful%
A     |    38    18%   |    47    30%
B     |    43    23%   |    72    26%

EXIT RULES (long, entry = alert candle close, up to 24h, cost 0.4% round trip). avg% = per trade before leverage. Rs/trade = Rs400 margin x5 leverage (Rs2000 position), no compounding.
rule                                            grp |  n  win%  avg%  avgWin avgLoss  Rs/trade | lost+out<=1h%
SL 4% + trail 4% (your style)                   A  |   85   24 -1.22   +3.7   -2.7   -24.3  |   38
SL 4% + trail 4% (your style)                   B  |  115   31 -0.73   +3.9   -2.8   -14.5  |   33
SL at alert-candle low (1.5-4%) + trail 4%      A  |   85   19 -0.98   +4.4   -2.2   -19.6  |   58
SL at alert-candle low (1.5-4%) + trail 4%      B  |  115   27 -0.65   +3.9   -2.3   -12.9  |   47
SL 3% + exit if no +3% in 1h + trail 4% after + A  |   85   28 -0.71   +3.1   -2.2   -14.2  |   62
SL 3% + exit if no +3% in 1h + trail 4% after + B  |  115   30 -0.51   +3.2   -2.1   -10.3  |   63
C + exit at once on early warning               A  |   85   25 -0.70   +3.5   -2.1   -13.9  |   66
C + exit at once on early warning               B  |  115   28 -0.82   +2.4   -2.1   -16.5  |   67
SL 3%, breakeven at +3%, trail 5%               A  |   85   19 -0.68   +7.0   -2.5   -13.6  |   33
SL 3%, breakeven at +3%, trail 5%               B  |  115   24 -1.03   +4.2   -2.7   -20.7  |   33
```
(took 459s; real data: CoinDCX candles for your coins, Binance Vision for the rest)