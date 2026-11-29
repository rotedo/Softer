# daily5m  (multi)
```
DAILY test: GOOD alert = price reaches >= +20% within 24h after the alert (you may be up to ~10% late). 5-min charts, only SIGNALS (no trades simulated).
universe coins with data: 242 (download 445s)
60 days, 242 coins (A+B = half the market, so 'per day' below is x2). Base alerts: A 1259, B 1345 (~87/day). GOOD: A 6%, B 6%.

1) WHY ALERTS FAIL. Median feature value of GOOD vs BAD alerts (so you can see what real ones look like). lift = good% when the rule is true minus base; rule picked on A, checked on B.
feature                          | median GOOD  BAD (A) | median GOOD  BAD (B) | rule(A)       A: n  good%  lift | B: n  good%  lift | holds
already up from 24h low %        |       10.9     6.04 |       8.78     5.85 | >=7.929      420    14%   +8 |  382    11%   +6 | YES
5-min rank among coins (1=top)   |          1        5 |          2        5 | <=2          457    14%   +7 |  492    10%   +5 | YES
alert candle body %              |       1.98    0.971 |       1.85    0.989 | >=1.398      420    13%   +7 |  451    10%   +4 | YES
1h range %                       |       6.64     3.66 |       5.43     3.51 | >=4.559      420    13%   +7 |  431    11%   +6 | YES
24h rank among coins (1=top)     |         11       54 |         20       61 | <=27         434    13%   +6 |  423    10%   +4 | YES
24h change %                     |       4.99     1.95 |       2.61     1.79 | >=3.619      420    12%   +6 |  404     9%   +3 | YES
1h move %                        |       3.45     2.48 |       3.23      2.3 | >=3.113      420    11%   +5 |  401    10%   +4 | YES
6h move %                        |       4.89     2.68 |       3.99     2.43 | >=3.48       420    11%   +5 |  396    11%   +5 | YES
avg daily volume (liquidity)     |   1.74e+07 5.32e+06 |   9.14e+06 5.72e+06 | >=1.194e+07  420    10%   +4 |  430     8%   +2 | YES
candle range vs 24h avg          |       3.64     3.23 |       4.17     3.32 | >=3.957      420     9%   +3 |  482     8%   +3 | YES
close vs 24h high %              |      -1.39   -0.664 |      -1.04   -0.663 | <=-2.135     420     9%   +2 |  480     7%   +2 | YES
24h volume / 6-day avg           |      0.897    0.839 |      0.957    0.856 | >=1.078      420     9%   +2 |  486     7%   +1 | YES
alerts same coin last 7d         |          2        1 |          2        1 | >=2          607     8%   +2 |  664     8%   +2 | YES
alerts all coins last 1h         |          2        3 |          2        3 | <=3          764     8%   +1 |  756     8%   +3 | YES
volume spike (x avg)             |       5.19     5.12 |       5.91     5.39 | >=6.745      420     8%   +1 |  509     6%   +1 | YES
green candles of last 12         |          7        7 |          7        7 | <=7          656     7%   +1 |  720     6%   +1 | YES
upper wick share                 |      0.171    0.187 |      0.265    0.188 | <=0.1875     630     7%   +0 |  663     5%   -1 | no

Used for the filter (hold in both, best first): already up from 24h low % >=7.929 ; 5-min rank among coins (1=top) <=2 ; alert candle body % >=1.398 ; 1h range % >=4.559

2) HOW TO CUT THE ALERTS (funnel). up = best price in 24h after alert; captured = (peak - alert price) / (peak - 24h low) = share of the whole move still left at the alert; opp = worst price in 24h.
setup                          g |    n /day max/day days-with-alert | GOOD(+20) +10  +30 | avg up  med up  MAX up | captured | avg opp  MAX opp  fell>=10% | big(+30%) caught
base (no filter)               A | 1259  42.0  56   88% |    6%   15%    3% |   +6.7   +3.3   +213 |   37% |   -5.9    -40   16% | 76/143
+ 1 filter(s): already up from 24 A |  420  14.0  25   88% |   14%   25%    7% |  +10.5   +4.1   +213 |   33% |   -7.5    -38   25% | 63/143
+ 2 filter(s): 5-min rank among c A |  228   7.6   9   83% |   21%   32%   11% |  +13.1   +6.0   +129 |   37% |   -8.5    -38   32% | 51/143
+ 3 filter(s): alert candle body  A |  183   6.1   8   82% |   23%   36%   13% |  +14.6   +6.4   +129 |   38% |   -9.2    -38   35% | 47/143
+ 4 filter(s): 1h range %      A |  152   5.1   7   82% |   26%   38%   15% |  +15.8   +6.7   +129 |   39% |  -10.0    -38   41% | 45/143
base (no filter)               B | 1345  44.8  56   88% |    6%   15%    3% |   +6.4   +3.2   +400 |   37% |   -6.0    -61   15% | 64/135
+ 1 filter(s): already up from 24 B |  382  12.7  19   87% |   11%   24%    6% |   +9.7   +4.1   +400 |   31% |   -8.6    -61   27% | 40/135
+ 2 filter(s): 5-min rank among c B |  236   7.9  11   87% |   14%   31%    8% |  +12.5   +5.1   +400 |   34% |   -9.9    -61   33% | 32/135
+ 3 filter(s): alert candle body  B |  193   6.4   8   87% |   16%   34%    8% |  +13.8   +5.5   +400 |   35% |  -10.5    -61   35% | 29/135
+ 4 filter(s): 1h range %      B |  161   5.4   8   83% |   19%   39%    9% |  +15.1   +6.5   +400 |   37% |  -11.6    -61   40% | 28/135

3) 1-2 ALERTS A DAY: score of the filters; cut-off set on A so A gives the target per day, SAME cut-off on unseen B.
setup                          g |    n /day max/day days-with-alert | GOOD(+20) +10  +30 | avg up  med up  MAX up | captured | avg opp  MAX opp  fell>=10% | big(+30%) caught
~1/day (score >= 6.97)         A |   30   1.0   2   43% |   43%   47%   20% |  +21.8   +9.6   +108 |   40% |  -15.2    -40   63% | 14/143
~1/day (score >= 6.97)         B |   37   1.2   3   47% |   24%   57%   11% |  +26.4  +14.1   +400 |   37% |  -21.1    -61   68% | 8/135
~2/day (score >= 4.83)         A |   60   2.0   4   67% |   32%   40%   17% |  +21.0   +8.8   +213 |   38% |  -14.4    -40   63% | 22/143
~2/day (score >= 4.83)         B |   69   2.3   4   62% |   23%   51%    7% |  +19.4  +10.3   +400 |   37% |  -17.3    -61   61% | 14/135

4) WHY THE WRONG ONES WERE WRONG (share of alerts)
type                              | base A  base B | ~2/day A  ~2/day B
GOOD                              |     6%      6% |     32%      23%
small pump (+10..+20%)            |     9%      9% |      8%      28%
sideways (<+10%, <-10%)           |    71%     72% |     15%       9%
dumped (fell >=10%, never +10%)   |    14%     13% |     45%      41%

5) BLIND 10 (random from the ~2/day setup, last 21 days of A+B; time = IST when the 5-min candle CLOSED = when the alert reaches you). Answers are for Claude only until the user has looked at the charts.
  CYBERUSDT   10-Nov 17:10 IST  price 0.2803 | vol 23.9x, 1h +6.9%, 24h +6.8%, 24h-rank 5
  AKEUSDT     15-Nov 09:10 IST  price 0.009204 | vol 3.7x, 1h -18.6%, 24h -25.0%, 24h-rank 242
  SOPHUSDT    15-Nov 18:35 IST  price 0.001601 | vol 3.6x, 1h +22.7%, 24h -37.3%, 24h-rank 242
  SOPHUSDT    17-Nov 10:50 IST  price 0.001051 | vol 7.9x, 1h +9.0%, 24h +17.7%, 24h-rank 3
  BTWUSDT     17-Nov 12:05 IST  price 0.4357 | vol 4.9x, 1h +13.9%, 24h -2.9%, 24h-rank 223
  AKEUSDT     17-Nov 14:00 IST  price 0.010252 | vol 6.1x, 1h +7.1%, 24h -8.7%, 24h-rank 241
  PIPPINUSDT  20-Nov 14:20 IST  price 0.01647 | vol 3.2x, 1h -16.9%, 24h -1.1%, 24h-rank 36
  NAORISUSDT  20-Nov 16:00 IST  price 0.03385 | vol 3.3x, 1h +3.3%, 24h +3.6%, 24h-rank 12
  BTWUSDT     22-Nov 15:05 IST  price 0.7562 | vol 3.0x, 1h +5.6%, 24h +4.3%, 24h-rank 36
  BLESSUSDT   22-Nov 19:45 IST  price 0.016231 | vol 8.8x, 1h +17.0%, 24h +31.1%, 24h-rank 1
ANSWERS (best up / worst down / close after 24h, % vs alert price):
  CYBERUSDT   up +21%  down -7%  close24h -6%
  AKEUSDT     up +38%  down -7%  close24h +1%
  SOPHUSDT    up +3%  down -48%  close24h -40%
  SOPHUSDT    up +3%  down -18%  close24h -14%
  BTWUSDT     up +23%  down -10%  close24h +5%
  AKEUSDT     up +12%  down -6%  close24h -3%
  PIPPINUSDT  up +25%  down -0%  close24h +6%
  NAORISUSDT  up +5%  down -12%  close24h -3%
  BTWUSDT     up +1%  down -15%  close24h -14%
  BLESSUSDT   up +25%  down -11%  close24h +17%

NOTE: rules were learned on A, B is the unseen check (B only used to drop features whose direction flipped). C+D untouched = final test. Small samples at ~1-2/day: read as a direction, not a proof.
```
(took 516s; real data: CoinDCX candles for your coins, Binance Vision for the rest)