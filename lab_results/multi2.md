# multi2  (multi)
```
MULTI test (15-minute candles). Times below are IST. his coins: O:4415, VELVET:4415, ONE:4415, FET:4415, BIGTIME:4415, CFG:4415, INIT:4415, HAEDAL:4415, BLUR:4415, BULLA:3196, EVAA:4415, MMT:4415, PORTAL:4415, LISTA:4415, ICNT:4415
A: 121 coins (search), B: 121 coins (unseen test). C, D untouched.
universe coins (CoinDCX-listed, without your coins): 484; folds A/B/C/D by fixed order; only A and B loaded
O: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
VELVET: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
ONE: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
FET: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
BIGTIME: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
CFG: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
INIT: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
HAEDAL: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
BLUR: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
BULLA: 9591 five-min candles from CoinDCX, 3196 candles, last 11-28 15:00 UTC
EVAA: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
MMT: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
PORTAL: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
LISTA: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
ICNT: 13248 five-min candles from CoinDCX, 4415 candles, last 11-28 15:00 UTC
universe coins with data: 242 (download 441s)

528 settings tried (trigger x volume gate x late gate x stop/trail). Because so many are tried on A, the best ones on A are partly luck: only B tells the truth.
R = profit in units of the initial stop distance (+2R = won twice what was risked). RR = average win R / average loss R.

STEP 1: 520 settings had >=20 signals on A. Best 10 on A (max 2 per trigger), then the SAME settings on B and on your coins:
label = trigger | volume gate x | late gate % | stop-candles L / trail-candles M
  renko2pct_2up | vol>=10x | late<=20% | L8/M8
      A: n= 87 win= 21% avgR=+0.07 avg%= -0.25 PF=1.15 RR=4.4 streak=15
      B: n= 98 win= 15% avgR=-0.32 avg%= -1.69 PF=0.33 RR=1.8 streak=23
      YOUR COINS: n=  9 win= 33% avgR=+1.30 avg%= +4.65 PF=5.30 RR=10.6 streak=5
  renko2pct_2up | vol>=10x | late<=50% | L8/M8
      A: n= 87 win= 21% avgR=+0.07 avg%= -0.25 PF=1.15 RR=4.4 streak=15
      B: n=100 win= 16% avgR=-0.24 avg%= -1.23 PF=0.48 RR=2.5 streak=23
      YOUR COINS: n=  9 win= 33% avgR=+1.30 avg%= +4.65 PF=5.30 RR=10.6 streak=5
  supertrend_flip | vol>=5x | late<=50% | L8/M8
      A: n=376 win= 26% avgR=-0.13 avg%= -0.41 PF=0.72 RR=2.1 streak=18
      B: n=396 win= 23% avgR=-0.27 avg%= -0.70 PF=0.43 RR=1.4 streak=14
      YOUR COINS: n= 37 win= 30% avgR=+0.44 avg%= +2.79 PF=2.12 RR=5.0 streak=9
  renko1pct_2up | vol>=3x | late<=50% | L8/M8
      A: n=878 win= 25% avgR=-0.17 avg%= -0.61 PF=0.61 RR=1.8 streak=29
      B: n=921 win= 26% avgR=-0.22 avg%= -0.72 PF=0.49 RR=1.4 streak=17
      YOUR COINS: n=105 win= 29% avgR=+0.07 avg%= +0.26 PF=1.18 RR=3.0 streak=15
  supertrend_flip | vol>=5x | late<=20% | L8/M8
      A: n=373 win= 25% avgR=-0.13 avg%= -0.44 PF=0.71 RR=2.1 streak=18
      B: n=394 win= 23% avgR=-0.27 avg%= -0.70 PF=0.43 RR=1.4 streak=17
      YOUR COINS: n= 36 win= 31% avgR=+0.48 avg%= +3.04 PF=2.29 RR=5.2 streak=8
  renko1pct_2up | vol>=5x | late<=50% | L8/M8
      A: n=443 win= 25% avgR=-0.16 avg%= -0.77 PF=0.64 RR=2.0 streak=20
      B: n=475 win= 24% avgR=-0.22 avg%= -0.87 PF=0.50 RR=1.5 streak=16
      YOUR COINS: n= 50 win= 26% avgR=+0.06 avg%= +0.11 PF=1.18 RR=3.4 streak=17
  linebreak_3up | vol>=10x | late<=20% | L8/M16
      A: n= 77 win= 21% avgR=-0.06 avg%= +0.21 PF=0.89 RR=3.4 streak=17
      B: n= 86 win= 14% avgR=-0.13 avg%= -1.51 PF=0.80 RR=4.9 streak=13
      YOUR COINS: n= 10 win= 20% avgR=+0.49 avg%= +2.31 PF=1.80 RR=7.2 streak=4
  renko2pct_3up | vol>=3x | late<=20% | L8/M8
      A: n=380 win= 19% avgR=-0.18 avg%= -0.74 PF=0.57 RR=2.4 streak=31
      B: n=404 win= 22% avgR=-0.22 avg%= -0.94 PF=0.48 RR=1.7 streak=20
      YOUR COINS: n= 50 win= 22% avgR=+0.13 avg%= +0.79 PF=1.29 RR=4.6 streak=11
  renko2pct_3up | vol>=5x | late<=20% | L4/M8
      A: n=240 win= 21% avgR=-0.17 avg%= -0.49 PF=0.62 RR=2.3 streak=21
      B: n=265 win= 21% avgR=-0.23 avg%= -1.03 PF=0.51 RR=1.9 streak=25
      YOUR COINS: n= 33 win= 18% avgR=+0.08 avg%= +0.15 PF=1.14 RR=5.1 streak=8
  macd_hist_up | vol>=10x | late<=20% | L4/M8
      A: n=150 win= 23% avgR=-0.17 avg%= -0.45 PF=0.59 RR=1.9 streak=12
      B: n=160 win= 20% avgR=-0.32 avg%= -1.09 PF=0.39 RR=1.6 streak=20
      YOUR COINS: n= 21 win= 19% avgR=+0.16 avg%= +0.91 PF=1.26 RR=5.3 streak=13

STEP 2: which CHART TYPE / INDICATOR family is best? (all its settings; median of avgR; only settings with >=15 signals in that group)
family          | settings with enough signals A / B | median avgR on A | median avgR on B | best on B
renko           |       96 / 96       |          -0.24 |          -0.24 |  -0.17
supertrend      |       24 / 24       |          -0.20 |          -0.27 |  -0.24
heikin_ashi     |       24 / 24       |          -0.35 |          -0.28 |  -0.11
kagi            |       48 / 48       |          -0.33 |          -0.28 |  -0.10
bollinger       |       24 / 24       |          -0.37 |          -0.33 |  -0.18
line_break      |       48 / 48       |          -0.32 |          -0.33 |  -0.13
rsi             |       48 / 48       |          -0.28 |          -0.34 |  -0.25
donchian        |       48 / 48       |          -0.32 |          -0.34 |  -0.27
macd            |       24 / 24       |          -0.30 |          -0.37 |  -0.25
order_flow      |       88 / 96       |          -0.36 |          -0.37 |  -0.25
sma_cross       |       48 / 48       |          -0.32 |          -0.39 |  -0.32

STEP 3: the most consistent setting (best of the worse of A and B): renko1pct_2up vol>=3x late<=50% L8/M8
  your coins: big moves (+50% within 7 days) found 21, with a signal before/during the move: 18

STEP 4: ALL signals of this setting: 1904; followed by +30% within 48h: 94; by +15%: 235; by less than +5%: 1132.
The 20 most recent signals that were followed by a real pump (check each on your chart at that IST time). group yours = your coins, A/B = other coins. SL = first stop price; 'top' = highest price within 48h after the signal.
coin      group  signal time IST   entry price      SL price (dist)      top within 48h  trade result (exit time IST)
CFG       yours  27-Nov 13:15    0.05345        0.0510179   (-4.6%)  +   33%            +7.2% = +1.6R (27-Nov 17:30)
INIT      yours  26-Nov 11:45    0.08675        0.0828242   (-4.5%)  +   73%           +46.9% = +10.4R (26-Nov 23:45)
HAEDAL    yours  25-Nov 22:30    0.01708        0.016477    (-3.5%)  +   70%            +4.2% = +1.2R (26-Nov 07:15)
MANTRA    B      25-Nov 12:45    0.002069       0.00192315  (-7.0%)  +   80%            -2.6% = -0.4R (25-Nov 15:15)
MOVE      B      25-Nov 10:30    0.004616       0.00446007  (-3.4%)  +   47%            +1.3% = +0.4R (25-Nov 15:45)
BIGTIME   yours  24-Nov 19:30    0.004193       0.00398103  (-5.1%)  +   73%            -4.2% = -0.8R (24-Nov 21:45)
EVAA      yours  24-Nov 17:15    1.9834         1.86217     (-6.1%)  +   61%           +14.6% = +2.4R (24-Nov 22:45)
MMT       yours  23-Nov 22:00    0.203          0.187724    (-7.5%)  +   43%            -7.8% = -1.0R (23-Nov 23:15)
OPG       B      23-Nov 19:45    0.1354         0.129042    (-4.7%)  +   36%            +2.3% = +0.5R (24-Nov 01:00)
BIGTIME   yours  23-Nov 19:15    0.004096       0.00392115  (-4.3%)  +   77%            -1.1% = -0.3R (23-Nov 22:00)
LISTA     yours  23-Nov 02:45    0.07605        0.070419    (-7.4%)  +   57%            -1.2% = -0.2R (23-Nov 07:45)
TA        A      22-Nov 15:30    0.09705        0.093413    (-3.7%)  +   30%            +2.9% = +0.8R (23-Nov 05:45)
BULLA     yours  20-Nov 23:15    0.0134         0.0126347   (-5.7%)  +   64%            +0.9% = +0.2R (21-Nov 08:45)
NAORIS    B      19-Nov 02:15    0.0226         0.0217065   (-4.0%)  +   74%            -2.1% = -0.5R (19-Nov 04:15)
VELVET    yours  18-Nov 20:15    0.05966        0.0566466   (-5.1%)  +   39%           +11.8% = +2.3R (19-Nov 06:00)
PIPPIN    A      18-Nov 12:45    0.01122        0.010988    (-2.1%)  +   99%           +65.8% = +31.8R (18-Nov 18:00)
ICNT      yours  18-Nov 08:00    0.2816         0.267365    (-5.1%)  +   60%            -2.6% = -0.5R (18-Nov 10:15)
FHE       A      17-Nov 16:30    0.01457        0.0139022   (-4.6%)  +   37%            +1.3% = +0.3R (17-Nov 21:00)
ICNT      yours  16-Nov 15:00    0.2225         0.211876    (-4.8%)  +   46%            -3.6% = -0.7R (16-Nov 19:45)
SPACE     B      16-Nov 00:30    0.002856       0.00274151  (-4.0%)  +   55%            +5.4% = +1.3R (16-Nov 07:00)

and the 12 most recent signals that did NOT pump (false), so you see what else the alert would have sent:
HAEDAL    yours  27-Nov 13:15    0.02635        top only +2%   trade -5.2% = -1.1R
LYN       A      27-Nov 01:15    0.01679        top only +1%   trade -0.6% = -0.2R
HANA      B      27-Nov 00:15    0.01202        top only +1%   trade +0.7% = +0.2R
ARX       A      26-Nov 23:30    0.1564         top only +2%   trade -2.2% = -0.4R
GRVT      B      26-Nov 22:45    0.126          top only +3%   trade +1.0% = +0.2R
ESPORTS   A      26-Nov 22:00    0.00963        top only +5%   trade +2.3% = +0.6R
RIF       B      26-Nov 20:00    0.04401        top only +1%   trade -4.5% = -1.0R
SEI       B      26-Nov 19:15    0.03744        top only +10%   trade +5.8% = +1.5R
PIPPIN    A      26-Nov 19:00    0.01845        top only +7%   trade +2.7% = +0.6R
GWEI      B      26-Nov 16:45    0.01005        top only +10%   trade -0.9% = -0.2R
POWER     A      26-Nov 16:45    0.05587        top only +2%   trade -2.3% = -0.8R
ACE       A      26-Nov 16:45    0.07501        top only +0%   trade -4.2% = -0.8R

STEP 5: Rs400 on group B, this setting (236 trades in 60 days, one at a time). position = min(lev x capital, risk x capital / stop distance); the stop distance is per trade (small), so leverage matters here.
      risk/trade  lev | trades win% | end Rs  return%  max-drawdown%  worst-lose-streak
           5%      1x |   236   26 |     59     -85         87      14
           5%      2x |   236   26 |     30     -92         93      14
           5%      3x |   236   26 |     27     -93         94      14
           5%      5x |   236   26 |     26     -93         94      14
           5%     10x |   236   26 |     26     -93         94      14
          10%      1x |   236   26 |     51     -87         88      14
          10%      2x |   236   26 |      7     -98         99      14
          10%      3x |   236   26 |      2     -99        100      14
          10%      5x |   236   26 |      1    -100        100      14
          10%     10x |   236   25 |      0    -100        100      14
          25%      1x |   236   26 |     51     -87         88      14
          25%      2x |   236   26 |      5     -99         99      14
          25%      3x |   236   19 |      0    -100        100      14
          25%      5x |   236   10 |      0    -100        100      14
          25%     10x |   236    6 |      0    -100        100      12
         100%      1x |   236   26 |     51     -87         88      14
         100%      2x |   236   26 |      5     -99         99      14
         100%      3x |   236   19 |      0    -100        100      14
         100%      5x |   236    8 |      0    -100        100      14
         100%     10x |   236    3 |      0    -100        100      12
```
(took 475s; real data: CoinDCX candles for your coins, Binance Vision for the rest)