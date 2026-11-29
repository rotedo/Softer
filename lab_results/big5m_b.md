# big5m_b  (multi)
```
BIG-MOVE test (5-min charts, 60 days, 242 coins = half the market so 'per day' is x2). Big move = price reaches >= +100% within 3 days. Only SIGNALS, no auto trades.
universe coins with data: 242 (download 443s)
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

2) YOUR OWN PUMP COINS (hindsight, real 5-min CoinDCX data): does the detector alert at the START of each +100%/3d move? Two settings: LOOSE (vol>=8x, 1h>=6%, any base, no whale filter) and LOOSER (vol>=8x, 1h>=3%).
setting vol>=8x 1h>=6%: alerts on your 15 coins in 45 days: 46
coin       move start IST   peak vs start | alert IST      alert price  already up  left to peak
O          25-Nov 20:45   +  101%      | 28-Nov 16:40  0.7037      +  14%       +  76%
ONE        04-Nov 22:15   +  117%      | 06-Nov 13:45  0.0012186   +   7%       + 103%
INIT       07-Nov 20:20   +  129%      | 09-Nov 13:55  0.13541     +   8%       + 113%
BULLA      20-Nov 15:55   +  103%      | 22-Nov 15:55  0.01732     +  30%       +  56%
BULLA      23-Nov 17:15   +  102%      | MISSED
EVAA       25-Oct 04:50   +   99%      | 27-Oct 19:10  0.5738      +  10%       +  80%
EVAA       12-Nov 13:55   +  109%      | 14-Nov 19:45  1.284       +  18%       +  78%
EVAA       15-Nov 14:30   +  102%      | MISSED
EVAA       18-Nov 06:45   +  105%      | MISSED
MMT        15-Nov 11:20   +  100%      | 16-Nov 20:50  0.111       +   9%       +  83%
PORTAL     24-Nov 17:20   +  109%      | MISSED
ICNT       14-Oct 22:50   +  142%      | MISSED
ICNT       16-Nov 17:25   +  101%      | 16-Nov 23:10  0.2289      +   5%       +  90%
-> caught 8 of 13 (alert while >=+30% was still left)
setting vol>=8x 1h>=3%: alerts on your 15 coins in 45 days: 60
coin       move start IST   peak vs start | alert IST      alert price  already up  left to peak
O          25-Nov 20:45   +  101%      | 26-Nov 16:10  0.6633      +   7%       +  87%
ONE        04-Nov 22:15   +  117%      | 06-Nov 12:40  0.0011541   +   1%       + 115%
INIT       07-Nov 20:20   +  129%      | 09-Nov 13:50  0.13303     +   6%       + 116%
BULLA      20-Nov 15:55   +  103%      | 22-Nov 15:55  0.01732     +  30%       +  56%
BULLA      23-Nov 17:15   +  102%      | MISSED
EVAA       25-Oct 04:50   +   99%      | 27-Oct 18:50  0.5587      +   8%       +  85%
EVAA       12-Nov 13:55   +  109%      | 12-Nov 18:15  1.1195      +   2%       + 104%
EVAA       15-Nov 14:30   +  102%      | MISSED
EVAA       18-Nov 06:45   +  105%      | MISSED
MMT        15-Nov 11:20   +  100%      | MISSED
PORTAL     24-Nov 17:20   +  109%      | 27-Nov 15:25  0.01301     +   9%       +  91%
ICNT       14-Oct 22:50   +  142%      | MISSED
ICNT       16-Nov 17:25   +  101%      | 16-Nov 23:10  0.2289      +   5%       +  90%
-> caught 8 of 13 (alert while >=+30% was still left)

3) ALL alerts of the LOOSE setting (vol>=8x, 1h>=6%) in the last 21 days on the 242 coins (A+B), IST = when alert reaches you: 132 alerts. up3 = best price within 3 days, dn24 = worst within 24h.
  NAORISUSDT  08-Nov 20:25  0.02904    vol 125x 1h +10% quiet 11%  -> up3 +9%  dn24 -12%
  GTCUSDT     09-Nov 08:05  0.19005    vol 15x 1h +7% quiet 17%  -> up3 +1%  dn24 -14%
  1000RATSUSDT 09-Nov 20:25  0.01507    vol 13x 1h +6% quiet 16%  -> up3 +1%  dn24 -8%
  ONDOUSDT    09-Nov 21:10  0.3806     vol 10x 1h +6% quiet 7%  -> up3 +2%  dn24 -4%
  CYSUSDT     10-Nov 00:10  0.0913     vol 77x 1h +14% quiet 19%  -> up3 +4%  dn24 -12%
  TAGUSDT     10-Nov 00:30  0.0007256  vol 11x 1h +10% quiet 11%  -> up3 +6%  dn24 -13%
  SOPHUSDT    10-Nov 09:05  0.001272   vol 11x 1h +7% quiet 18%  -> up3 +19%  dn24 -2%
  MUSDT       10-Nov 16:40  0.8031     vol 34x 1h +7% quiet 9%  -> up3 +7%  dn24 -4%
  CYBERUSDT   10-Nov 17:15  0.3058     vol 16x 1h +16% quiet 16%  -> up3 +11%  dn24 -15%
  BTWUSDT     10-Nov 19:15  1.0474     vol 11x 1h +9% quiet 26%  -> up3 +29%  dn24 -5%
  MOCAUSDT    10-Nov 19:35  0.007687   vol 1017x 1h +6% quiet 7%  -> up3 +1%  dn24 -8%
  CAPUSDT     10-Nov 19:50  0.11566    vol 10x 1h +9% quiet 15%  -> up3 +11%  dn24 -16%
  BLUAIUSDT   11-Nov 10:35  0.006917   vol 18x 1h +6% quiet 9%  -> up3 +15%  dn24 -3%
  ARXUSDT     11-Nov 12:25  0.1964     vol 10x 1h +7% quiet 23%  -> up3 +19%  dn24 -13%
  HUSDT       11-Nov 13:45  0.03376    vol 13x 1h +6% quiet 58%  -> up3 +2%  dn24 -28%
  OPGUSDT     11-Nov 20:35  0.1538     vol 87x 1h +7% quiet 19%  -> up3 +7%  dn24 -15%
  KGENUSDT    11-Nov 21:10  0.07631    vol 20x 1h +9% quiet 12%  -> up3 +41%  dn24 -9%
  ARIAUSDT    11-Nov 22:35  0.25354    vol 8x 1h +6% quiet 90%  -> up3 +8%  dn24 -57%
  PRLUSDT     12-Nov 06:20  0.07397    vol 12x 1h +6% quiet 9%  -> up3 +17%  dn24 -5%
  CLOUSDT     12-Nov 09:05  0.03733    vol 13x 1h +6% quiet 37%  -> up3 +6%  dn24 -14%
  TAIKOUSDT   12-Nov 12:20  0.0735     vol 273x 1h +13% quiet 8%  -> up3 +6%  dn24 -16%
  ZESTUSDT    12-Nov 13:25  0.11776    vol 129x 1h +15% quiet 28%  -> up3 +9%  dn24 -11%
  HUMAUSDT    12-Nov 14:55  0.008518   vol 8x 1h +8% quiet 38%  -> up3 +3%  dn24 -11%
  DODOXUSDT   12-Nov 21:15  0.025358   vol 60x 1h +9% quiet 7%  -> up3 +41%  dn24 -3%
  CYSUSDT     13-Nov 00:25  0.0775     vol 19x 1h +8% quiet 16%  -> up3 +4%  dn24 -14%
  SOPHUSDT    13-Nov 12:00  0.00151    vol 10x 1h +8% quiet 16%  -> up3 +73%  dn24 -4%
  MARSCOINUSDT 13-Nov 13:30  0.04236    vol 11x 1h +7% quiet 12%  -> up3 +2%  dn24 -9%
  BABYUSDT    13-Nov 18:20  0.00999    vol 28x 1h +8% quiet 12%  -> up3 +3%  dn24 -11%
  TACUSDT     13-Nov 19:00  0.001011   vol 25x 1h +7% quiet 11%  -> up3 +62%  dn24 -3%
  STOUSDT     13-Nov 23:30  0.02937    vol 147x 1h +12% quiet 11%  -> up3 +8%  dn24 -18%
  GUNUSDT     14-Nov 00:15  0.001811   vol 109x 1h +6% quiet 8%  -> up3 +13%  dn24 -16%
  BTWUSDT     14-Nov 08:30  0.7932     vol 13x 1h +10% quiet 54%  -> up3 +0%  dn24 -23%
  NAORISUSDT  14-Nov 08:40  0.02591    vol 23x 1h +6% quiet 29%  -> up3 +15%  dn24 -9%
  SLXUSDT     14-Nov 12:00  0.03858    vol 25x 1h +7% quiet 16%  -> up3 +2%  dn24 -23%
  BLESSUSDT   14-Nov 15:30  0.009231   vol 53x 1h +10% quiet 8%  -> up3 +113%  dn24 -15%
  CAPUSDT     14-Nov 19:05  0.1196     vol 21x 1h +10% quiet 15%  -> up3 +9%  dn24 -14%
  JELLYJELLYUSDT 15-Nov 03:05  0.03931    vol 207x 1h +9% quiet 16%  -> up3 +19%  dn24 -3%
  XANUSDT     15-Nov 08:20  0.007526   vol 8x 1h +8% quiet 25%  -> up3 +8%  dn24 -0%
  HUSDT       15-Nov 09:10  0.01818    vol 10x 1h +11% quiet 64%  -> up3 +8%  dn24 -12%
  SKYUSDT     15-Nov 11:55  0.05629    vol 53x 1h +7% quiet 17%  -> up3 +0%  dn24 -5%

4) REVERSAL SHORT alert (after a pump >= +50% from 24h low: red candle body>=2%, volume>=5x, new 6-candle low, 5-30% under 24h high). win = price falls 10% / 15% BEFORE a +5% stop (10x style).
g |  n  /day | fall>=10% before SL | fall>=15% before SL | stopped(+5%) first | avg best fall 24h | avg adverse rise 24h
A |  36   1.2 |           33%       |           33%       |         67%     |     -23.2%      |    +24.1%
B |  24   0.8 |           25%       |           25%       |         75%     |     -20.8%      |    +27.7%

NOTE: only ~17 big moves per group => very small samples; the A->B agreement is a direction, not proof. C+D untouched. Settings ranked on A and B together (mild leak).
```
(took 459s; real data: CoinDCX candles for your coins, Binance Vision for the rest)