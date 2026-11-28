# diag1  (diag)
```
diag: days 2026-10-28 to 2026-11-26
coins with data: 499 (download 232s)

===== 3 sensors, current filters (days=30, last 10 days = 'last part'): 796 alerts (NO selector: every alert; 26.5/day) =====

1) WHY STOPS HIT: what price did in the first hours after the alert (entry at alert close)
   worst dip within 15 min: below -1%: 65%  -2%: 32%  -3%: 18%  -5%: 5%  (median -1.4%)
   worst dip within 1 h: below -1%: 82%  -2%: 57%  -3%: 39%  -5%: 16%  (median -2.4%)
   worst dip within 6 h: below -1%: 92%  -2%: 80%  -3%: 67%  -5%: 41%  (median -4.3%)
   best rise within 6h: >=3%: 50%  >=5%: 35%  >=10%: 18%  >=20%: 7%
   with stop 3% / tp 10%: 604 of 796 trades lose. Of those: never went +1% = 292 (48%, wrong from the start), went +1..5% then fell = 248, went +5% or more then fell back = 64

2) EXIT RULES x ENTRY (all alerts, % of traded amount, after 0.4% costs). Entry 'close' = buy at alert; 'pullback' = limit 2% lower, only if filled within 30 min
   close    stop3 tp10      ALL n= 796 win= 24% avg= -0.94% median= -3.50% PF=0.62 worst-lose-streak=35
                            first part: n= 561 win= 26% avg= -0.79% median= -3.50% PF=0.67 worst-lose-streak=27
                            last part : n= 235 win= 20% avg= -1.29% median= -3.50% PF=0.50 worst-lose-streak=35
   close    stop5 tp10      ALL n= 796 win= 30% avg= -1.03% median= -2.91% PF=0.64 worst-lose-streak=35
                            first part: n= 561 win= 32% avg= -0.80% median= -2.63% PF=0.71 worst-lose-streak=27
                            last part : n= 235 win= 25% avg= -1.58% median= -4.10% PF=0.51 worst-lose-streak=35
   close    stop5 none      ALL n= 796 win= 25% avg= -0.98% median= -3.45% PF=0.68 worst-lose-streak=35
                            first part: n= 561 win= 26% avg= -0.65% median= -2.93% PF=0.78 worst-lose-streak=27
                            last part : n= 235 win= 22% avg= -1.75% median= -4.47% PF=0.48 worst-lose-streak=35
   close    stop5 trail5@5  ALL n= 796 win= 35% avg= -0.96% median= -2.17% PF=0.62 worst-lose-streak=34
                            first part: n= 561 win= 36% avg= -0.73% median= -1.69% PF=0.70 worst-lose-streak=25
                            last part : n= 235 win= 32% avg= -1.53% median= -3.46% PF=0.47 worst-lose-streak=34
   close    stop3 trail3@3  ALL n= 796 win= 34% avg= -0.73% median= -3.50% PF=0.63 worst-lose-streak=34
                            first part: n= 561 win= 36% avg= -0.56% median= -3.50% PF=0.71 worst-lose-streak=12
                            last part : n= 235 win= 28% avg= -1.14% median= -3.50% PF=0.45 worst-lose-streak=34
   close    stop2 trail3@3  ALL n= 796 win= 28% avg= -0.60% median= -2.50% PF=0.63 worst-lose-streak=34
                            first part: n= 561 win= 30% avg= -0.45% median= -2.50% PF=0.72 worst-lose-streak=12
                            last part : n= 235 win= 22% avg= -0.95% median= -2.50% PF=0.45 worst-lose-streak=34
   pullback stop3 tp10      ALL n= 352 win= 29% avg= -0.64% median= -3.50% PF=0.71 worst-lose-streak=18
                            first part: n= 243 win= 30% avg= -0.57% median= -3.50% PF=0.73 worst-lose-streak=18
                            last part : n= 109 win= 27% avg= -0.79% median= -3.50% PF=0.67 worst-lose-streak=13
   pullback stop5 tp10      ALL n= 352 win= 34% avg= -0.99% median= -2.42% PF=0.64 worst-lose-streak=13
                            first part: n= 243 win= 34% avg= -0.98% median= -2.19% PF=0.64 worst-lose-streak=9
                            last part : n= 109 win= 33% avg= -1.01% median= -3.13% PF=0.65 worst-lose-streak=13
   pullback stop5 none      ALL n= 352 win= 31% avg= -0.47% median= -2.72% PF=0.84 worst-lose-streak=18
                            first part: n= 243 win= 30% avg= -0.30% median= -2.50% PF=0.89 worst-lose-streak=18
                            last part : n= 109 win= 31% avg= -0.85% median= -3.39% PF=0.71 worst-lose-streak=13
   pullback stop5 trail5@5  ALL n= 352 win= 38% avg= -1.07% median= -1.77% PF=0.57 worst-lose-streak=13
                            first part: n= 243 win= 38% avg= -1.04% median= -1.49% PF=0.56 worst-lose-streak=9
                            last part : n= 109 win= 37% avg= -1.14% median= -2.59% PF=0.58 worst-lose-streak=13
   pullback stop3 trail3@3  ALL n= 352 win= 39% avg= -0.58% median= -0.76% PF=0.66 worst-lose-streak=15
                            first part: n= 243 win= 41% avg= -0.44% median= -0.63% PF=0.73 worst-lose-streak=15
                            last part : n= 109 win= 34% avg= -0.89% median= -3.13% PF=0.52 worst-lose-streak=14
   pullback stop2 trail3@3  ALL n= 352 win= 31% avg= -0.57% median= -2.50% PF=0.63 worst-lose-streak=15
                            first part: n= 243 win= 32% avg= -0.53% median= -2.50% PF=0.65 worst-lose-streak=15
                            last part : n= 109 win= 28% avg= -0.66% median= -2.50% PF=0.57 worst-lose-streak=14

3) WHAT SEPARATES WINNERS FROM LOSERS (exit 'stop5 trail5@5', entry close). avg% per bucket, first part | last part. A feature is only believable if both parts agree.
   strength:
              <3: n= 48 avg= -1.99% win= 21% | n= 20 avg= -2.46% win= 25%
            3..5: n=219 avg= -0.94% win= 34% | n=116 avg= -1.44% win= 32%
            5..8: n=145 avg= -0.86% win= 40% | n= 64 avg= -1.80% win= 30%
           8..12: n= 62 avg= +1.71% win= 52% | n= 19 avg= -0.63% win= 42%
            >=12: n= 87 avg= -1.00% win= 31% | n= 16 avg= -1.10% win= 38%
   volx:
              <3: n= 16 avg= -1.85% win= 31% | n=  3 avg= +0.64% win= 67%
            3..5: n=198 avg= -0.96% win= 31% | n=108 avg= -1.74% win= 33%
           5..10: n=164 avg= -0.80% win= 41% | n= 73 avg= -1.66% win= 26%
          10..20: n= 95 avg= +0.21% win= 42% | n= 35 avg= -1.35% win= 31%
            >=20: n= 88 avg= -0.87% win= 30% | n= 16 avg= -0.41% win= 44%
   run36:
              <2: n=  1 avg= -0.34% win=  0% | n=  0
            2..5: n= 86 avg= -1.40% win= 27% | n= 26 avg= -0.19% win= 38%
            5..8: n=269 avg= -0.97% win= 32% | n=103 avg= -2.15% win= 23%
           8..12: n=155 avg= -0.00% win= 48% | n= 81 avg= -1.32% win= 35%
            >=12: n= 50 avg= -0.47% win= 34% | n= 25 avg= -1.11% win= 52%
   ret12:
              <1: n=  2 avg= -2.92% win=  0% | n=  1 avg= -5.50% win=  0%
            1..3: n= 52 avg= -0.83% win= 31% | n= 20 avg= -0.25% win= 40%
            3..6: n=347 avg= -1.09% win= 33% | n= 98 avg= -1.60% win= 30%
           6..10: n=139 avg= +0.29% win= 47% | n=103 avg= -1.50% win= 33%
            >=10: n= 21 avg= -0.95% win= 19% | n= 13 avg= -3.02% win= 31%
   ret48:
              <0: n= 12 avg= +1.27% win= 50% | n= 11 avg= -0.94% win= 45%
            0..3: n= 83 avg= -0.73% win= 33% | n= 20 avg= +1.10% win= 60%
            3..8: n=336 avg= -0.92% win= 36% | n=135 avg= -2.13% win= 22%
           8..15: n=123 avg= -0.17% win= 38% | n= 68 avg= -1.25% win= 40%
            >=15: n=  7 avg= -4.70% win= 14% | n=  1 avg= +0.25% win=100%
   below24hHigh:
              <2: n=378 avg= -1.13% win= 32% | n=171 avg= -1.71% win= 30%
            2..5: n= 68 avg= -0.21% win= 44% | n= 29 avg= -1.87% win= 34%
           5..10: n= 57 avg= +0.18% win= 39% | n= 23 avg= -0.12% win= 48%
          10..20: n= 37 avg= +1.19% win= 51% | n=  7 avg= -2.02% win= 14%
            >=20: n= 21 avg= -0.98% win= 38% | n=  5 avg= +0.55% win= 40%
   usd24h:
              <5: n=211 avg= -0.62% win= 33% | n= 87 avg= -2.17% win= 21%
           5..20: n=185 avg= -0.91% win= 35% | n= 93 avg= -0.80% win= 40%
          20..60: n= 88 avg= -0.62% win= 45% | n= 28 avg= -1.77% win= 39%
         60..200: n= 56 avg= -0.11% win= 41% | n= 19 avg= -1.21% win= 37%
           >=200: n= 21 avg= -2.25% win= 14% | n=  8 avg= -3.19% win= 25%
   wick:
            <0.1: n=146 avg= -0.75% win= 32% | n= 48 avg= -1.61% win= 38%
       0.1..0.25: n=210 avg= -0.61% win= 38% | n= 90 avg= -1.07% win= 32%
       0.25..0.4: n=129 avg= -0.62% win= 37% | n= 55 avg= -2.67% win= 22%
        0.4..0.5: n= 43 avg= -2.14% win= 26% | n= 25 avg= -1.20% win= 36%
           >=0.5: n= 33 avg= +0.05% win= 45% | n= 17 avg= -0.62% win= 41%
   hour:
              <6: n=119 avg= -0.62% win= 42% | n= 47 avg= -1.53% win= 38%
           6..12: n=167 avg= -0.45% win= 38% | n= 65 avg= -0.61% win= 42%
          12..18: n=196 avg= -1.22% win= 31% | n= 95 avg= -2.46% win= 20%
            >=18: n= 79 avg= -0.24% win= 34% | n= 28 avg= -0.55% win= 39%

4) ONE-FILTER RULES that keep the alert only if the feature is on the good side (stop5 trail5@5). Needs avg>0 in BOTH parts and n>=15 in each to count as 'HOLDS'
   (0 rules hold. If 0, no single feature makes these alerts profitable; with ~90 rules tried, 1-3 holding by luck is normal)

5) YOUR Rs400: bootstrap = draw 60 trades at random from the real results above (stop5 trail5@5), risk per trade = share of capital lost if stopped
   risk/trade  lev | median end | chance end<Rs200 | chance end<Rs400 | median worst lose streak
         2%     1x |       310 |             0% |            93% |     8
         2%     2x |       310 |             0% |            93% |     8
         2%     5x |       310 |             0% |            93% |     8
         5%     1x |       201 |            50% |            95% |     8
         5%     2x |       201 |            50% |            95% |     8
         5%     5x |       201 |            50% |            95% |     8
        10%     1x |       201 |            50% |            95% |     8
        10%     2x |        86 |            85% |            97% |     8
        10%     5x |        86 |            85% |            97% |     8
        25%     1x |       201 |            50% |            95% |     8
        25%     2x |        86 |            85% |            97% |     8
        25%     5x |         3 |            98% |            99% |     8
   (stop 5%: risk 5% => position = the whole capital at 1x; leverage only raises position if risk/stop > 1)
===== 3 sensors, confirm 2 candles, max_run 8 (days=30, last 10 days = 'last part'): 90 alerts (NO selector: every alert; 3.0/day) =====

1) WHY STOPS HIT: what price did in the first hours after the alert (entry at alert close)
   worst dip within 15 min: below -1%: 53%  -2%: 26%  -3%: 7%  -5%: 0%  (median -1.0%)
   worst dip within 1 h: below -1%: 79%  -2%: 51%  -3%: 31%  -5%: 10%  (median -2.1%)
   worst dip within 6 h: below -1%: 88%  -2%: 79%  -3%: 61%  -5%: 34%  (median -3.7%)
   best rise within 6h: >=3%: 42%  >=5%: 26%  >=10%: 11%  >=20%: 2%
   with stop 3% / tp 10%: 71 of 90 trades lose. Of those: never went +1% = 23 (32%, wrong from the start), went +1..5% then fell = 42, went +5% or more then fell back = 6

2) EXIT RULES x ENTRY (all alerts, % of traded amount, after 0.4% costs). Entry 'close' = buy at alert; 'pullback' = limit 2% lower, only if filled within 30 min
   close    stop3 tp10      ALL n=  90 win= 21% avg= -1.28% median= -3.50% PF=0.46 worst-lose-streak=11
                            first part: n=  73 win= 22% avg= -1.24% median= -3.50% PF=0.46 worst-lose-streak=11
                            last part : n=  17 win= 18% avg= -1.43% median= -3.50% PF=0.46 worst-lose-streak=10
   close    stop5 tp10      ALL n=  90 win= 26% avg= -1.41% median= -2.33% PF=0.48 worst-lose-streak=11
                            first part: n=  73 win= 27% avg= -1.24% median= -2.22% PF=0.51 worst-lose-streak=11
                            last part : n=  17 win= 18% avg= -2.16% median= -4.46% PF=0.36 worst-lose-streak=10
   close    stop5 none      ALL n=  90 win= 21% avg= -2.00% median= -2.60% PF=0.29 worst-lose-streak=11
                            first part: n=  73 win= 22% avg= -2.01% median= -2.26% PF=0.26 worst-lose-streak=11
                            last part : n=  17 win= 18% avg= -1.99% median= -4.46% PF=0.42 worst-lose-streak=10
   close    stop5 trail5@5  ALL n=  90 win= 29% avg= -1.42% median= -1.74% PF=0.42 worst-lose-streak=11
                            first part: n=  73 win= 30% avg= -1.18% median= -1.35% PF=0.49 worst-lose-streak=11
                            last part : n=  17 win= 24% avg= -2.45% median= -3.08% PF=0.20 worst-lose-streak=5
   close    stop3 trail3@3  ALL n=  90 win= 30% avg= -0.95% median= -2.04% PF=0.49 worst-lose-streak=10
                            first part: n=  73 win= 32% avg= -0.88% median= -1.78% PF=0.52 worst-lose-streak=10
                            last part : n=  17 win= 24% avg= -1.28% median= -3.50% PF=0.40 worst-lose-streak=5
   close    stop2 trail3@3  ALL n=  90 win= 23% avg= -0.94% median= -2.50% PF=0.44 worst-lose-streak=15
                            first part: n=  73 win= 23% avg= -1.00% median= -2.50% PF=0.42 worst-lose-streak=15
                            last part : n=  17 win= 24% avg= -0.69% median= -2.50% PF=0.55 worst-lose-streak=5
   pullback stop3 tp10      ALL n=  32 win= 31% avg= -0.50% median= -3.50% PF=0.76 worst-lose-streak=7
                            first part: n=  25 win= 40% avg= +0.23% median= -2.59% PF=1.12 worst-lose-streak=5
                            last part : n=   7 win=  0% avg= -3.09% median= -3.50% PF=0.00 worst-lose-streak=7
   pullback stop5 tp10      ALL n=  32 win= 31% avg= -0.72% median= -2.39% PF=0.69 worst-lose-streak=7
                            first part: n=  25 win= 40% avg= +0.02% median= -1.08% PF=1.01 worst-lose-streak=5
                            last part : n=   7 win=  0% avg= -3.37% median= -3.45% PF=0.00 worst-lose-streak=7
   pullback stop5 none      ALL n=  32 win= 25% avg= -1.88% median= -2.88% PF=0.26 worst-lose-streak=7
                            first part: n=  25 win= 32% avg= -1.46% median= -2.59% PF=0.36 worst-lose-streak=5
                            last part : n=   7 win=  0% avg= -3.37% median= -3.45% PF=0.00 worst-lose-streak=7
   pullback stop5 trail5@5  ALL n=  32 win= 34% avg= -0.84% median= -1.28% PF=0.59 worst-lose-streak=5
                            first part: n=  25 win= 40% avg= -0.33% median= -0.46% PF=0.82 worst-lose-streak=5
                            last part : n=   7 win= 14% avg= -2.67% median= -3.22% PF=0.02 worst-lose-streak=3
   pullback stop3 trail3@3  ALL n=  32 win= 44% avg= -0.32% median= -1.07% PF=0.81 worst-lose-streak=7
                            first part: n=  25 win= 56% avg= +0.32% median= +0.52% PF=1.23 worst-lose-streak=5
                            last part : n=   7 win=  0% avg= -2.63% median= -3.50% PF=0.00 worst-lose-streak=7
   pullback stop2 trail3@3  ALL n=  32 win= 41% avg= -0.06% median= -2.50% PF=0.96 worst-lose-streak=7
                            first part: n=  25 win= 52% avg= +0.47% median= +0.42% PF=1.39 worst-lose-streak=5
                            last part : n=   7 win=  0% avg= -1.92% median= -2.50% PF=0.00 worst-lose-streak=7

3) WHAT SEPARATES WINNERS FROM LOSERS (exit 'stop5 trail5@5', entry close). avg% per bucket, first part | last part. A feature is only believable if both parts agree.
   strength:
              <3: n=  9 avg= -1.94% win= 22% | n=  1 avg= -4.46% win=  0%
            3..5: n= 28 avg= -2.03% win= 36% | n= 10 avg= -2.64% win= 10%
            5..8: n= 23 avg= -0.92% win= 26% | n=  1 avg= +2.82% win=100%
           8..12: n=  9 avg= +0.35% win= 22% | n=  2 avg= -1.92% win= 50%
            >=12: n=  4 avg= +1.52% win= 50% | n=  3 avg= -3.26% win= 33%
   volx:
              <3: n=  2 avg= -5.49% win=  0% | n=  1 avg= -5.50% win=  0%
            3..5: n= 25 avg= -1.35% win= 36% | n=  3 avg= -3.87% win=  0%
           5..10: n= 20 avg= -1.45% win= 30% | n=  7 avg= -1.97% win= 14%
          10..20: n= 19 avg= -1.22% win= 21% | n=  3 avg= -0.34% win= 67%
            >=20: n=  7 avg= +1.53% win= 43% | n=  3 avg= -3.26% win= 33%
   run36:
              <2: n=  1 avg= -0.34% win=  0% | n=  0
            2..5: n=  9 avg= -0.99% win= 33% | n=  3 avg= -2.86% win=  0%
            5..8: n= 63 avg= -1.22% win= 30% | n= 14 avg= -2.36% win= 29%
           8..12: n=  0 | n=  0
            >=12: n=  0 | n=  0
   ret12:
              <1: n=  1 avg= -0.34% win=  0% | n=  0
            1..3: n=  6 avg= -0.85% win= 33% | n=  1 avg= -3.08% win=  0%
            3..6: n= 52 avg= -0.88% win= 35% | n=  9 avg= -1.26% win= 33%
           6..10: n= 14 avg= -2.48% win= 14% | n=  7 avg= -3.88% win= 14%
            >=10: n=  0 | n=  0
   ret48:
              <0: n=  2 avg=+10.26% win=100% | n=  1 avg= -2.40% win=  0%
            0..3: n= 13 avg= -2.12% win= 23% | n=  2 avg= -4.29% win=  0%
            3..8: n= 54 avg= -1.27% win= 30% | n= 13 avg= -1.94% win= 31%
           8..15: n=  4 avg= -2.59% win= 25% | n=  1 avg= -5.50% win=  0%
            >=15: n=  0 | n=  0
   below24hHigh:
              <2: n= 56 avg= -1.18% win= 32% | n= 13 avg= -2.81% win= 23%
            2..5: n= 12 avg= -2.48% win= 25% | n=  1 avg= +2.82% win=100%
           5..10: n=  4 avg= +3.82% win= 25% | n=  3 avg= -2.63% win=  0%
          10..20: n=  1 avg= -5.49% win=  0% | n=  0
            >=20: n=  0 | n=  0
   usd24h:
              <5: n= 26 avg= +0.16% win= 38% | n=  9 avg= -2.06% win= 33%
           5..20: n= 35 avg= -1.50% win= 29% | n=  6 avg= -2.65% win= 17%
          20..60: n=  8 avg= -3.60% win= 12% | n=  2 avg= -3.57% win=  0%
         60..200: n=  1 avg= +0.92% win=100% | n=  0
           >=200: n=  3 avg= -3.29% win=  0% | n=  0
   wick:
            <0.1: n= 12 avg= -1.75% win= 25% | n=  3 avg= -2.72% win= 33%
       0.1..0.25: n= 26 avg= -2.15% win= 23% | n=  5 avg= -0.79% win= 40%
       0.25..0.4: n= 15 avg= -1.45% win= 40% | n=  4 avg= -5.50% win=  0%
        0.4..0.5: n=  9 avg= -0.30% win= 33% | n=  3 avg= -1.96% win= 33%
           >=0.5: n= 11 avg= +1.38% win= 36% | n=  2 avg= -0.83% win=  0%
   hour:
              <6: n= 24 avg= -1.42% win= 29% | n=  5 avg= -1.66% win= 20%
           6..12: n= 24 avg= -1.34% win= 25% | n=  5 avg= -2.10% win= 40%
          12..18: n= 21 avg= -1.32% win= 33% | n=  5 avg= -4.81% win=  0%
            >=18: n=  4 avg= +1.91% win= 50% | n=  2 avg= +0.58% win= 50%

4) ONE-FILTER RULES that keep the alert only if the feature is on the good side (stop5 trail5@5). Needs avg>0 in BOTH parts and n>=15 in each to count as 'HOLDS'
   (0 rules hold. If 0, no single feature makes these alerts profitable; with ~90 rules tried, 1-3 holding by luck is normal)

5) YOUR Rs400: bootstrap = draw 60 trades at random from the real results above (stop5 trail5@5), risk per trade = share of capital lost if stopped
   risk/trade  lev | median end | chance end<Rs200 | chance end<Rs400 | median worst lose streak
         2%     1x |       280 |             0% |           100% |     9
         2%     2x |       280 |             0% |           100% |     9
         2%     5x |       280 |             0% |           100% |     9
         5%     1x |       158 |            75% |           100% |     9
         5%     2x |       158 |            75% |           100% |     9
         5%     5x |       158 |            75% |           100% |     9
        10%     1x |       158 |            75% |           100% |     9
        10%     2x |        56 |            97% |           100% |     9
        10%     5x |        56 |            97% |           100% |     9
        25%     1x |       158 |            75% |           100% |     9
        25%     2x |        56 |            97% |           100% |     9
        25%     5x |         1 |           100% |           100% |     9
   (stop 5%: risk 5% => position = the whole capital at 1x; leverage only raises position if risk/stop > 1)
```
(took 355s; real Binance Vision data)