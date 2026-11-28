# wf1  (wf)
```
diag: days 2026-09-28 to 2026-11-26
coins with data: 499 (download 379s)

WALK-FORWARD by coin groups, stage=discover. 499 coins -> A:125, B:125, C:125, D:124; 60 days; 29863 candidate candles (volume>=5x, green, not thin)
rule parts: V = volume of this 5-min candle >= V x average of previous 4h; T = number of trades >= T x average (0 = off); R = price rise in last 1h >= R %; RUN = not late: price at most RUN % above the 3h low; OI = open interest in 1h: any / fall (<=0) / rise (>=2%); BRK = close above the highest high of last 2h (1 = required); EXIT = how the trade is closed (stop %, trailing)

STEP 1: 1458 rule settings tried on group A only; 1260 had at least 25 trades.
STEP 2: smoothed score = average of the setting and its one-step neighbours (a plateau, not a lucky spike). 19 settings have a positive score on A and enough working neighbours.

STEP 3: the best 5 on A, then the SAME settings on B (never changed after seeing B). Good = B also positive with decent win% and reward/risk.
  #1 smoothed score -0.15: V=20 T=3 R=6 RUN=15 OI=rise BRK=0 EXIT=stop3 trail3@3
    group A: n= 69 win= 41% avg= +0.51% PF=1.27 reward/risk= 1.9 (win needed  35%) worst-lose-streak=6
        first half of period: n= 43 win= 44% avg= +0.33% PF=1.19 reward/risk= 1.5 (win needed  40%) worst-lose-streak=6
        second half         : n= 26 win= 35% avg= +0.79% PF=1.39 reward/risk= 2.6 (win needed  28%) worst-lose-streak=6
        pumps(+30.0%) in these coins 117, caught 27 (early<=10% up: 2); big +100% pumps 20, caught 5
    group B: n= 78 win= 37% avg= -0.59% PF=0.71 reward/risk= 1.2 (win needed  45%) worst-lose-streak=9
        first half of period: n= 44 win= 39% avg= -0.64% PF=0.66 reward/risk= 1.1 (win needed  49%) worst-lose-streak=7
        second half         : n= 34 win= 35% avg= -0.53% PF=0.77 reward/risk= 1.4 (win needed  42%) worst-lose-streak=4
        pumps(+30.0%) in these coins 123, caught 22 (early<=10% up: 4); big +100% pumps 12, caught 2
  #2 smoothed score -0.19: V=20 T=3 R=6 RUN=15 OI=any BRK=0 EXIT=stop3 trail3@3
    group A: n= 75 win= 41% avg= +0.45% PF=1.25 reward/risk= 1.8 (win needed  36%) worst-lose-streak=6
        first half of period: n= 43 win= 44% avg= +0.33% PF=1.19 reward/risk= 1.5 (win needed  40%) worst-lose-streak=6
        second half         : n= 32 win= 38% avg= +0.60% PF=1.32 reward/risk= 2.2 (win needed  31%) worst-lose-streak=5
        pumps(+30.0%) in these coins 117, caught 27 (early<=10% up: 2); big +100% pumps 20, caught 5
    group B: n= 80 win= 38% avg= -0.59% PF=0.71 reward/risk= 1.2 (win needed  46%) worst-lose-streak=9
        first half of period: n= 44 win= 39% avg= -0.64% PF=0.66 reward/risk= 1.1 (win needed  49%) worst-lose-streak=7
        second half         : n= 36 win= 36% avg= -0.53% PF=0.76 reward/risk= 1.4 (win needed  43%) worst-lose-streak=4
        pumps(+30.0%) in these coins 123, caught 23 (early<=10% up: 4); big +100% pumps 12, caught 2
  #3 smoothed score -0.19: V=20 T=5 R=6 RUN=15 OI=rise BRK=0 EXIT=stop3 trail3@3
    group A: n= 69 win= 41% avg= +0.51% PF=1.27 reward/risk= 1.9 (win needed  35%) worst-lose-streak=6
        first half of period: n= 43 win= 44% avg= +0.33% PF=1.19 reward/risk= 1.5 (win needed  40%) worst-lose-streak=6
        second half         : n= 26 win= 35% avg= +0.79% PF=1.39 reward/risk= 2.6 (win needed  28%) worst-lose-streak=6
        pumps(+30.0%) in these coins 117, caught 27 (early<=10% up: 2); big +100% pumps 20, caught 5
    group B: n= 78 win= 37% avg= -0.59% PF=0.71 reward/risk= 1.2 (win needed  45%) worst-lose-streak=9
        first half of period: n= 44 win= 39% avg= -0.64% PF=0.66 reward/risk= 1.1 (win needed  49%) worst-lose-streak=7
        second half         : n= 34 win= 35% avg= -0.53% PF=0.77 reward/risk= 1.4 (win needed  42%) worst-lose-streak=4
        pumps(+30.0%) in these coins 123, caught 22 (early<=10% up: 4); big +100% pumps 12, caught 2
  #4 smoothed score -0.19: V=20 T=0 R=6 RUN=15 OI=rise BRK=0 EXIT=stop3 trail3@3
    group A: n= 69 win= 41% avg= +0.51% PF=1.27 reward/risk= 1.9 (win needed  35%) worst-lose-streak=6
        first half of period: n= 43 win= 44% avg= +0.33% PF=1.19 reward/risk= 1.5 (win needed  40%) worst-lose-streak=6
        second half         : n= 26 win= 35% avg= +0.79% PF=1.39 reward/risk= 2.6 (win needed  28%) worst-lose-streak=6
        pumps(+30.0%) in these coins 117, caught 27 (early<=10% up: 2); big +100% pumps 20, caught 5
    group B: n= 78 win= 37% avg= -0.59% PF=0.71 reward/risk= 1.2 (win needed  45%) worst-lose-streak=9
        first half of period: n= 44 win= 39% avg= -0.64% PF=0.66 reward/risk= 1.1 (win needed  49%) worst-lose-streak=7
        second half         : n= 34 win= 35% avg= -0.53% PF=0.77 reward/risk= 1.4 (win needed  42%) worst-lose-streak=4
        pumps(+30.0%) in these coins 123, caught 22 (early<=10% up: 4); big +100% pumps 12, caught 2
  #5 smoothed score -0.22: V=20 T=3 R=6 RUN=30 OI=rise BRK=0 EXIT=stop3 trail3@3
    group A: n= 86 win= 42% avg= +0.32% PF=1.17 reward/risk= 1.6 (win needed  38%) worst-lose-streak=7
        first half of period: n= 54 win= 48% avg= +0.37% PF=1.23 reward/risk= 1.3 (win needed  43%) worst-lose-streak=7
        second half         : n= 32 win= 31% avg= +0.22% PF=1.10 reward/risk= 2.4 (win needed  29%) worst-lose-streak=7
        pumps(+30.0%) in these coins 117, caught 38 (early<=10% up: 2); big +100% pumps 20, caught 6
    group B: n=103 win= 35% avg= -0.87% PF=0.60 reward/risk= 1.1 (win needed  47%) worst-lose-streak=10
        first half of period: n= 59 win= 36% avg= -0.98% PF=0.53 reward/risk= 1.0 (win needed  51%) worst-lose-streak=8
        second half         : n= 44 win= 34% avg= -0.72% PF=0.69 reward/risk= 1.3 (win needed  43%) worst-lose-streak=6
        pumps(+30.0%) in these coins 123, caught 37 (early<=10% up: 4); big +100% pumps 12, caught 2

Rs400 on group B with rule #1 (73 trades, one at a time; group B is only 25% of coins so a real run has more chances):
      risk/trade  lev | trades win% | end Rs  return%  max-drawdown%  worst-lose-streak
           5%      1x |    73   39 |    282     -30         38      8
           5%      2x |    73   39 |    209     -48         57      8
           5%      3x |    73   39 |    209     -48         57      8
           5%      5x |    73   39 |    209     -48         57      8
           5%     10x |    73   39 |    209     -48         57      8
          10%      1x |    73   39 |    282     -30         38      8
          10%      2x |    73   39 |    176     -56         65      8
          10%      3x |    73   39 |     98     -75         82      8
          10%      5x |    73   39 |     79     -80         86      8
          10%     10x |    73   39 |     79     -80         86      8
          25%      1x |    73   39 |    282     -30         38      8
          25%      2x |    73   39 |    176     -56         65      8
          25%      3x |    73   39 |     98     -75         82      8
          25%      5x |    73   39 |     22     -95         96      8
          25%     10x |    73   35 |      0    -100        100      8
         100%      1x |    73   39 |    282     -30         38      8
         100%      2x |    73   39 |    176     -56         65      8
         100%      3x |    73   39 |     98     -75         82      8
         100%      5x |    73   39 |     22     -95         96      8
         100%     10x |    73   24 |      0    -100        100      8
```
(took 550s; real Binance Vision data)