# filter5m  (multi)
```
FILTER test (5-min charts, no SL/TP). Base alerts = Renko/Kagi trigger + volume>=3x + late<=50% (1 per coin per day). Useful = +10% within 24h after alert.
universe coins with data: 242 (download 442s)
60 days. Base: A 1259 alerts (15% useful), B 1345 alerts (15% useful); ~87 alerts/day over all coins.

WHY FAKE? Which alert features separate real from fake. Rule is picked on A (best of 4 cut-offs, >=25 alerts), then checked on B with the SAME cut-off. lift = useful% with rule minus base.
feature                          rule from A   |  A: n  useful%  lift |  B: n  useful%  lift | holds in both?
1h range% (volatility)           >=4.559      |  420     27%   +12 |  431     28%   +13 | YES
body% of alert candle            >=1.398      |  420     25%   +10 |  451     26%   +11 | YES
late% (already up from 24h low)  >=7.929      |  420     25%   +10 |  382     24%    +9 | YES
1h move %                        >=3.113      |  420     23%    +7 |  401     23%    +8 | YES
6h move %                        >=3.48       |  420     22%    +7 |  396     21%    +6 | YES
close vs 24h high %              <=-2.135     |  420     21%    +6 |  480     21%    +6 | YES
24h volume / 6-day avg           >=1.078      |  420     21%    +5 |  486     18%    +3 | YES
avg daily volume (liquidity)     >=1.194e+07  |  420     20%    +5 |  430     20%    +6 | YES
alerts same coin last 7d         >=2          |  607     19%    +4 |  664     20%    +5 | YES
alerts all coins last 1h         <=2          |  619     19%    +3 |  603     21%    +6 | YES
upper wick share                 >=0.2727     |  420     16%    +1 |  432     17%    +2 | YES
volx (volume spike)              <=4.188      |  420     16%    +1 |  424     12%    -3 | no

Chosen filters (features that hold in both, best A lift first; B only used to drop features whose direction flipped): 1h range% (volatility) >=4.559 ; body% of alert candle >=1.398 ; late% (already up from 24h low) >=7.929

QUALITY per variant (group A = where rules were learned, B = unseen). up = best price within 24h after alert vs alert price; opp = worst price within 24h (the opposite move). est/day over ALL coins (x2); best-N/day is per group so ~2x that on the whole market.
variant                     grp |   n  est/day | +10%  +20%  +30% | avg up  med up  MAX up | avg opp  MAX opp  opp>=10% | big moves caught (+30%/24h) avg left
no filter                   A   | 1259   42.0  |  15%    6%    3% |   +6.7    +3.3    +213 |   -5.9      -40     16%  | 76/143  +29%
no filter                   B   | 1345   44.8  |  15%    6%    3% |   +6.4    +3.2    +400 |   -6.0      -61     15%  | 64/135  +28%
filter 1 feature            A   | 420   14.0  |  27%   13%    7% |  +10.7    +5.3    +213 |   -7.8      -40     27%  | 58/143  +30%
filter 1 feature            B   | 431   14.4  |  28%   11%    5% |  +10.2    +5.1    +400 |   -8.6      -61     29%  | 42/135  +27%
filter 2 features           A   | 282    9.4  |  31%   17%   10% |  +12.2    +6.3    +129 |   -8.8      -40     34%  | 54/143  +30%
filter 2 features           B   | 301   10.0  |  33%   14%    7% |  +12.1    +5.6    +400 |   -9.5      -61     32%  | 37/135  +28%
filter 3 features           A   | 180    6.0  |  33%   22%   13% |  +14.1    +6.2    +129 |   -9.7      -38     39%  | 47/143  +30%
filter 3 features           B   | 169    5.6  |  38%   18%    9% |  +14.6    +6.2    +400 |  -11.6      -61     40%  | 28/135  +28%
best-1 per day (score)      A   |  53    1.8  |  49%   38%   21% |  +22.9   +10.0    +213 |  -13.4      -40     55%  | 19/143  +32%
best-1 per day (score)      B   |  53    1.8  |  43%   19%    8% |  +20.2    +8.2    +400 |  -18.1      -61     64%  | 8/135  +37%
best-2 per day (score)      A   | 106    3.5  |  39%   29%   16% |  +17.5    +7.1    +213 |  -11.8      -40     50%  | 29/143  +32%
best-2 per day (score)      B   | 106    3.5  |  42%   18%    8% |  +16.9    +7.9    +400 |  -14.2      -61     50%  | 18/135  +28%
filter 3 + best-1/day       A   |  49    1.6  |  47%   39%   24% |  +20.5    +9.9    +108 |  -14.0      -36     59%  | 21/143  +32%
filter 3 + best-1/day       B   |  50    1.7  |  44%   20%    8% |  +22.1    +9.1    +400 |  -17.7      -61     64%  | 8/135  +36%

MONEY, margin Rs1000 per alert, ALL alerts traded, NO stop-loss, NO take-profit. Rs total = sum over all alerts. LIQ = liquidated (move against >= ~95%/lev) = -100% of margin. Cost 0.4% of position + funding included.
EXIT-A: hold 24h then close.   EXIT-B: your plan, exit when 2 Renko(2%) bricks go against (5-min closes), max 3 days.
variant                     grp |  n | EXIT-A  1x: Rs  win% | 5x: Rs  LIQ | 10x: Rs  LIQ || EXIT-B  1x: Rs | 5x: Rs  LIQ | 10x: Rs  LIQ
no filter                   A   | 1259 |   -15702   34% |   -80326  30 |  -187096 218 ||   -22635 |  -113686   1 |  -229605  29
no filter                   B   | 1345 |   -20310   34% |  -113079  45 |  -210010 225 ||   -25506 |  -127528   0 |  -255018  25
filter 1 feature            A   | 420 |    -2203   39% |   -11453  25 |   -36799 121 ||    -4045 |   -20224   0 |   -41977  14
filter 1 feature            B   | 431 |    -6910   36% |   -42388  40 |   -60344 135 ||    -6150 |   -30752   0 |   -60522  12
filter 2 features           A   | 282 |    -1650   37% |    -9226  22 |   -19881 102 ||    -2460 |   -12299   0 |   -26039  12
filter 2 features           B   | 301 |    -3707   35% |   -28165  35 |   -31374 102 ||    -3762 |   -18809   0 |   -36280  10
filter 3 features           A   | 180 |    -1006   36% |    -5046  16 |   -10474  76 ||    -2058 |   -10288   0 |   -21997  11
filter 3 features           B   | 169 |    -2239   28% |   -16821  28 |   -12280  72 ||    -3569 |   -17844   0 |   -34527   8
best-1 per day (score)      A   |  53 |    +2376   49% |   +12311  10 |   +11981  31 ||    -1150 |    -5748   0 |   -11921   8
best-1 per day (score)      B   |  53 |     -717   25% |    -7899  20 |    -1054  35 ||    -1612 |    -8058   0 |   -14898   4
best-2 per day (score)      A   | 106 |    +1699   42% |    +8590  17 |    +3363  55 ||    -2073 |   -10367   0 |   -21673  12
best-2 per day (score)      B   | 106 |    -2710   28% |   -15818  26 |   -10451  55 ||    -2652 |   -13261   0 |   -25269   6
filter 3 + best-1/day       A   |  49 |     +794   47% |    +4659  10 |    +8657  30 ||    -1237 |    -6183   0 |   -12679   7
filter 3 + best-1/day       B   |  50 |      +32   22% |    -4906  18 |    +3532  33 ||    -1606 |    -8028   0 |   -14838   4

NOTE: 'est/day' counts only the ~242 coins of groups A+B (x2 = whole market). Group C/D untouched. Rules were picked on A and only the direction-check used B, so B is a mild (not perfect) test; the real final check is C+D.
```
(took 499s; real data: CoinDCX candles for your coins, Binance Vision for the rest)