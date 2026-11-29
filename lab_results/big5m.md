# big5m  (multi)
```
BIG-MOVE test (5-min charts, 60 days, 242 coins = half the market so 'per day' is x2). Big move = price reaches >= +100% within 3 days. Only SIGNALS, no auto trades.
universe coins with data: 242 (download 455s)
Catalog: +100%/3d episodes: A 17, B 12 (~0.97 per day on the whole market); +50%/3d: A 61, B 56.
Detector = green 5-min candle, volume >= X times the coin's own 7-day average, 1h move >= M%, already up <=30% from the 24h low, quiet base (48h range <= Q%), optional whale proxy (average trade size >= 2x normal). 1 alert per coin per 3 days.
SL5-first test: +20% reached BEFORE a -5% stop (your style, 10x).

1) SETTINGS ranked by the WORSE of A and B for 'reached +50% within 3 days' (precision). n alerts, /day (whole market), then % of alerts reaching +30 / +50 / +100% in 3 days, % +20% before -5% stop, caught +100% episodes (alert while >=+50% still left), average already-up when caught.
vol>=X 1h>=M quiet<=Q whale | g |   n  /day | +30%  +50% +100% | +20%b4SL | caught(+100%) left-late
   15x    6%    20%   yes | A |   62   2.1 |   13%    8%    5% |    15%  | 4/17   +10%
   15x    6%    20%   yes | B |   81   2.7 |   14%    7%    1% |    12%  | 3/12    +8%
    8x    6%    40%   yes | A |   91   3.0 |   14%    9%    4% |    12%  | 5/17   +11%
    8x    6%    40%   yes | B |  110   3.7 |   14%    7%    1% |    13%  | 3/12    +8%
   15x    6%    40%   yes | A |   77   2.6 |   17%   10%    5% |    14%  | 5/17   +11%
   15x    6%    40%   yes | B |   97   3.2 |   14%    7%    1% |    12%  | 3/12    +8%
    8x    6%   any%   yes | A |   94   3.1 |   16%   10%    4% |    13%  | 6/17   +15%
    8x    6%   any%   yes | B |  114   3.8 |   14%    7%    1% |    13%  | 3/12    +8%
   15x    6%   any%   yes | A |   78   2.6 |   18%   10%    5% |    14%  | 5/17   +11%
   15x    6%   any%   yes | B |  100   3.3 |   14%    7%    1% |    13%  | 3/12    +8%
    8x    6%    20%   yes | A |   72   2.4 |   11%    7%    4% |    12%  | 4/17   +10%
    8x    6%    20%   yes | B |   92   3.1 |   12%    8%    1% |    12%  | 3/12    +8%
    8x    6%   any%    no | A |  183   6.1 |   15%    9%    3% |    15%  | 9/17    +8%
    8x    6%   any%    no | B |  212   7.1 |   14%    7%    0% |    16%  | 6/12   +15%
   30x    6%   any%    no | A |   91   3.0 |   23%   11%    3% |    22%  | 6/17    +7%
   30x    6%   any%    no | B |  112   3.7 |   13%    6%    1% |    13%  | 2/12   +11%
   15x    6%    20%    no | A |  110   3.7 |   17%   11%    4% |    16%  | 7/17    +6%
   15x    6%    20%    no | B |  130   4.3 |   12%    6%    0% |    15%  | 2/12   +10%
   30x    6%    20%    no | A |   76   2.5 |   21%   12%    4% |    20%  | 6/17    +7%
   30x    6%    20%    no | B |   98   3.3 |   13%    6%    1% |    14%  | 2/12   +11%
   15x    6%   any%    no | A |  132   4.4 |   17%   11%    3% |    17%  | 7/17    +6%
   15x    6%   any%    no | B |  165   5.5 |   15%    6%    0% |    16%  | 3/12   +11%
   15x    6%    40%    no | A |  128   4.3 |   17%   10%    3% |    16%  | 7/17    +6%
   15x    6%    40%    no | B |  158   5.3 |   13%    6%    0% |    15%  | 3/12   +11%

2) YOUR OWN PUMP COINS (hindsight, real 5-min CoinDCX data): did the best setting (15x, 1h>=6%, quiet<=20%, whale=1) alert at the START of each +100%/3d move?
coin       move start IST   peak vs start | alert IST      alert price  already up  left to peak
O          25-Nov 20:40   +  100%      | MISSED
ONE        04-Nov 22:10   +  117%      | MISSED
INIT       07-Nov 20:10   +  106%      | MISSED
BULLA      20-Nov 15:55   +  103%      | MISSED
BULLA      23-Nov 17:15   +  102%      | MISSED
EVAA       25-Oct 05:10   +  124%      | MISSED
EVAA       12-Nov 14:10   +  114%      | MISSED
EVAA       15-Nov 14:40   +  102%      | MISSED
EVAA       18-Nov 06:45   +  105%      | MISSED
MMT        15-Nov 11:40   +  132%      | MISSED
PORTAL     24-Nov 17:10   +  110%      | MISSED
ICNT       14-Oct 22:40   +  145%      | MISSED
ICNT       16-Nov 17:25   +  101%      | MISSED

3) ALL alerts of the best setting in the last 21 days on the 242 coins (A+B), IST = when alert reaches you: 45 alerts. up3 = best price within 3 days, dn24 = worst within 24h.
  NAORISUSDT  08-Nov 20:25  0.02904    vol 125x 1h +10% quiet 11%  -> up3 +9%  dn24 -12%
  MUSDT       10-Nov 16:40  0.8031     vol 34x 1h +7% quiet 9%  -> up3 +7%  dn24 -4%
  MOCAUSDT    10-Nov 19:35  0.007687   vol 1017x 1h +6% quiet 7%  -> up3 +1%  dn24 -8%
  BLUAIUSDT   11-Nov 11:05  0.006986   vol 16x 1h +8% quiet 9%  -> up3 +14%  dn24 -4%
  OPGUSDT     11-Nov 20:35  0.1538     vol 87x 1h +7% quiet 19%  -> up3 +7%  dn24 -15%
  TAIKOUSDT   12-Nov 12:20  0.0735     vol 273x 1h +13% quiet 8%  -> up3 +6%  dn24 -16%
  DODOXUSDT   12-Nov 21:15  0.025358   vol 60x 1h +9% quiet 7%  -> up3 +41%  dn24 -3%
  BABYUSDT    13-Nov 18:30  0.01004    vol 40x 1h +9% quiet 12%  -> up3 +2%  dn24 -11%
  STOUSDT     13-Nov 23:30  0.02937    vol 147x 1h +12% quiet 11%  -> up3 +8%  dn24 -18%
  GUNUSDT     14-Nov 00:15  0.001811   vol 109x 1h +6% quiet 8%  -> up3 +13%  dn24 -16%
  JELLYJELLYUSDT 15-Nov 03:05  0.03931    vol 207x 1h +9% quiet 16%  -> up3 +19%  dn24 -3%
  SKYUSDT     15-Nov 11:55  0.05629    vol 53x 1h +7% quiet 17%  -> up3 +0%  dn24 -5%
  1000LUNCUSDT 17-Nov 14:10  0.04013    vol 58x 1h +6% quiet 12%  -> up3 +24%  dn24 -7%
  LUNA2USDT   17-Nov 14:15  0.03445    vol 99x 1h +6% quiet 5%  -> up3 +4%  dn24 -6%
  FHEUSDT     17-Nov 16:50  0.01526    vol 134x 1h +8% quiet 7%  -> up3 +30%  dn24 -6%
  PRLUSDT     17-Nov 19:50  0.07197    vol 15x 1h +6% quiet 9%  -> up3 +6%  dn24 -8%
  PHAUSDT     17-Nov 20:25  0.03659    vol 66x 1h +9% quiet 17%  -> up3 +1%  dn24 -16%
  TRUTHUSDT   18-Nov 14:05  0.014626   vol 46x 1h +6% quiet 16%  -> up3 +10%  dn24 -3%
  MOCAUSDT    18-Nov 17:40  0.006631   vol 192x 1h +8% quiet 6%  -> up3 +10%  dn24 -6%
  GTCUSDT     19-Nov 07:45  0.15271    vol 41x 1h +8% quiet 11%  -> up3 +1%  dn24 -10%
  NAORISUSDT  19-Nov 13:15  0.02523    vol 83x 1h +7% quiet 17%  -> up3 +56%  dn24 -8%
  GRVTUSDT    19-Nov 19:40  0.167      vol 22x 1h +6% quiet 14%  -> up3 +6%  dn24 -5%
  CYBERUSDT   20-Nov 13:40  0.242      vol 95x 1h +15% quiet 9%  -> up3 +22%  dn24 -14%
  CARVUSDT    20-Nov 17:15  0.02612    vol 75x 1h +7% quiet 13%  -> up3 +9%  dn24 -18%
  BANUSDT     20-Nov 21:25  0.04054    vol 244x 1h +6% quiet 8%  -> up3 +10%  dn24 -5%

4) REVERSAL SHORT alert (after a pump >= +50% from 24h low: red candle body>=2%, volume>=5x, new 6-candle low, 5-30% under 24h high). win = price falls 10% / 15% BEFORE a +5% stop (10x style).
g |  n  /day | fall>=10% before SL | fall>=15% before SL | stopped(+5%) first | avg best fall 24h | avg adverse rise 24h
A |  36   1.2 |           33%       |           33%       |         67%     |     -23.2%      |    +24.1%
B |  24   0.8 |           25%       |           25%       |         75%     |     -20.8%      |    +27.7%

NOTE: only ~17 big moves per group => very small samples; the A->B agreement is a direction, not proof. C+D untouched. Settings ranked on A and B together (mild leak).
```
(took 468s; real data: CoinDCX candles for your coins, Binance Vision for the rest)