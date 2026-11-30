# early5m  (multi)
```
EARLY-START test. V0 = what BIG-MOVE WATCH uses now. V0: loose now (candle vol>=8x, 1h>=6%) | V1: hour volume>=6x usual hour, 1h>=3% | V2: breaks a quiet 48h base (+1%), hour vol>=3x | V3: slow creep: +3% in 3h from a quiet base, 3h vol>=3x
alert = a detector fires; one per coin per 3 days. 'per day' = whole market (x2 of the 242 loaded coins). Numbers are on 5-min real CoinDCX/Binance data, 60 days. Signals only, no trades.

PART 1: THE CASES (your coins). Candle every 15 min around the start of the biggest move.
EVAA: biggest move starts 25-Oct 05:00 IST at 0.5221, peak +121% (72h after start)
IST time        price        %up  hour-vol-x  1h%   from24hLow  quiet48h | V0 V1 V2 V3 | old live scanner says
25-Oct 04:00  0.5198          -0%       0.6x   -0.4%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 04:15  0.5192          -1%       0.7x   -0.6%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 04:30  0.5185          -1%       0.6x   -0.6%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 04:45  0.5187          -1%       0.7x   -0.3%         6%        8% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
25-Oct 05:00  0.5221          +0%       0.8x   +0.4%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 05:15  0.5217          -0%       0.7x   +0.5%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 05:30  0.5195          -0%       0.7x   +0.2%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 05:45  0.5186          -1%       0.8x   -0.0%         6%        8% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
25-Oct 06:00  0.5181          -1%       0.9x   -0.8%         5%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 06:15  0.5193          -1%       0.9x   -0.5%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 06:30  0.5191          -1%       0.8x   -0.1%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 06:45  0.52            -0%       0.9x   +0.3%         6%        8% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
25-Oct 07:00  0.5192          -1%       0.7x   +0.2%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 07:15  0.5187          -1%       0.6x   -0.1%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 07:30  0.5206          -0%       0.7x   +0.3%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 07:45  0.5195          -0%       0.6x   -0.1%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 08:00  0.5195          -0%       0.6x   +0.1%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 08:15  0.518           -1%       0.6x   -0.1%         5%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 08:30  0.5187          -1%       0.5x   -0.4%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 08:45  0.5211          -0%       0.6x   +0.3%         6%        8% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
25-Oct 09:00  0.5201          -0%       0.7x   +0.1%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 09:15  0.5228          +0%       0.6x   +0.9%         6%        8% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
25-Oct 09:30  0.5226          +0%       1.0x   +0.8%         6%        8% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
25-Oct 09:45  0.5251          +1%       1.1x   +0.8%         7%        8% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
first alert per detector: V0 never; V1 never; V2 never; V3 never

FIGHT: biggest move starts 26-Nov 22:05 IST at 0.003104, peak +101% (72h after start)
IST time        price        %up  hour-vol-x  1h%   from24hLow  quiet48h | V0 V1 V2 V3 | old live scanner says
26-Nov 21:05  0.003104        +0%       1.2x   -2.3%         2%       17% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
26-Nov 21:20  0.003113        +0%       1.1x   -1.4%         3%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 21:35  0.003108        +0%       0.7x   +0.0%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 21:50  0.003105        +0%       0.7x   -0.4%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 22:05  0.003104        +0%       0.5x   +0.0%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 22:20  0.003109        +0%       0.4x   -0.1%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 22:35  0.003107        +0%       0.4x   -0.0%         0%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 22:50  0.003111        +0%       0.3x   +0.2%         0%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 23:05  0.003107        +0%       0.2x   +0.1%         0%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 23:20  0.003106        +0%       0.2x   -0.1%         0%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 23:35  0.003124        +1%       0.3x   +0.5%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
26-Nov 23:50  0.00314         +1%       0.7x   +0.9%         1%       17% |  .   .   .   .  | no alert sensors on: volume_spike (1/4, need >=3)
27-Nov 00:05  0.003136        +1%       0.9x   +0.9%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 00:20  0.003135        +1%       0.9x   +0.9%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 00:35  0.003136        +1%       0.8x   +0.4%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 00:50  0.003145        +1%       0.4x   +0.2%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 01:05  0.003143        +1%       0.4x   +0.2%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 01:20  0.003146        +1%       0.4x   +0.4%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 01:35  0.003142        +1%       0.4x   +0.2%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 01:50  0.003139        +1%       0.3x   -0.2%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 02:05  0.003135        +1%       0.2x   -0.3%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 02:20  0.003141        +1%       0.2x   -0.2%         1%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 02:35  0.003145        +1%       0.1x   +0.1%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
27-Nov 02:50  0.003145        +1%       0.2x   +0.2%         2%       17% |  .   .   .   .  | REJECT: thin coin (little money traded per candle)
first alert per detector: V0 never; V1 never; V2 never; V3 never

LYN: biggest move starts 04-Nov 16:05 IST at 0.01483, peak +111% (64h after start)
IST time        price        %up  hour-vol-x  1h%   from24hLow  quiet48h | V0 V1 V2 V3 | old live scanner says
04-Nov 15:05  0.01602         +8%       2.7x   +0.1%         1%       48% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
04-Nov 15:20  0.01602         +8%       2.6x   +0.7%         1%       48% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
04-Nov 15:35  0.01609         +8%       2.7x   +0.8%         2%       48% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 15:50  0.01481         -0%      11.6x   -8.1%         4%       48% |  .   .   .   .  | no alert sensors on: volume_spike (1/4, need >=3)
04-Nov 16:05  0.01483         +0%      12.8x   -7.4%         4%       48% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 16:20  0.01484         +0%      13.1x   -7.4%         4%       48% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 16:35  0.0148          -0%      13.2x   -8.0%         4%       48% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 16:50  0.01483         +0%       4.1x   +0.1%         4%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 17:05  0.01587         +7%       8.6x   +7.0%        12%       64% |  .   Y   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 17:20  0.0165         +11%      11.4x  +11.2%        16%       64% |  .   Y   .   .  | REJECT: late: already +16% from the recent low
04-Nov 17:35  0.015           +1%      18.6x   +1.4%         5%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 17:50  0.01505         +1%      19.2x   +1.5%         6%       64% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
04-Nov 18:05  0.01498         +1%      14.3x   -5.6%         5%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 18:20  0.01539         +4%      17.1x   -6.7%         8%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 18:35  0.01546         +4%      10.9x   +3.1%         9%       64% |  .   Y   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 18:50  0.01557         +5%      10.5x   +3.5%         9%       64% |  .   Y   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 19:05  0.01553         +5%       9.4x   +3.7%         9%       64% |  .   Y   .   .  | REJECT: candle closed far below its high (spike)
04-Nov 19:20  0.01554         +5%       3.7x   +1.0%         9%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 19:35  0.01588         +7%       3.6x   +2.7%        12%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 19:50  0.01599         +8%       3.7x   +2.7%        12%       64% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
04-Nov 20:05  0.01617         +9%       5.3x   +4.1%        14%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 20:20  0.01625        +10%       5.9x   +4.6%        14%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 20:35  0.01642        +11%       6.3x   +3.4%        15%       64% |  .   Y   .   .  | no alert sensors on: none (0/4, need >=3)
04-Nov 20:50  0.01644        +11%       6.8x   +2.8%        16%       64% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
first alert per detector: V0 never; V1 04-Nov 17:10 at 0.01587 (already +7% from move start); V2 never; V3 never

ARIA: biggest move starts 08-Nov 16:05 IST at 0.16028, peak +102% (71h after start)
IST time        price        %up  hour-vol-x  1h%   from24hLow  quiet48h | V0 V1 V2 V3 | old live scanner says
08-Nov 15:05  0.15888         -1%       0.9x   -3.1%         6%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 15:20  0.15737         -2%       1.0x   -3.9%         5%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 15:35  0.15733         -2%       1.0x   -2.2%         5%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 15:50  0.15966         -0%       1.0x   -0.5%         6%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 16:05  0.16028         +0%       0.8x   +0.9%         7%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 16:20  0.15932         -1%       0.7x   +1.2%         6%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 16:35  0.16198         +1%       0.7x   +3.0%         8%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 16:50  0.16013         -0%       0.5x   +0.3%         7%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 17:05  0.15912         -1%       0.5x   -0.7%         6%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 17:20  0.16195         +1%       0.8x   +1.7%         8%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 17:35  0.16133         +1%       0.8x   -0.4%         7%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 17:50  0.16125         +1%       0.8x   +0.7%         7%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 18:05  0.15841         -1%       0.9x   -0.4%         5%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 18:20  0.15918         -1%       0.7x   -1.7%         6%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 18:35  0.15992         -0%       0.6x   -0.9%         6%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 18:50  0.16015         -0%       0.6x   -0.7%         7%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 19:05  0.1592          -1%       0.5x   +0.5%         6%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 19:20  0.1599          -0%       0.4x   +0.5%         5%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 19:35  0.15907         -1%       0.4x   -0.5%         5%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 19:50  0.16014         -0%       0.4x   -0.0%         6%       24% |  .   .   .   .  | REJECT: candle closed far below its high (spike)
08-Nov 20:05  0.16            -0%       0.3x   +0.5%         5%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 20:20  0.1617          +1%       0.3x   +1.1%         7%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 20:35  0.16135         +1%       0.3x   +1.4%         6%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
08-Nov 20:50  0.16165         +1%       0.3x   +0.9%         6%       24% |  .   .   .   .  | no alert sensors on: none (0/4, need >=3)
first alert per detector: V0 never; V1 never; V2 never; V3 never

PART 2: ALL COINS, detectors compared (unseen B is the honest column).
det | fold | alerts  /day | reach+50%  +100% | +20%before-5%SL | +100% moves caught  of  total | caught already-up% (avg)
V0  |  A  |   172   5.9 |      8%     2% |         14% |      6/14     |        6%
V0  |  B  |   196   6.8 |      9%     1% |         19% |      8/13     |       13%
V1  |  A  |   500  17.2 |      4%     1% |          8% |      9/14     |        7%
V1  |  B  |   529  18.2 |      4%     1% |         11% |      9/13     |        6%
V2  |  A  |   489  16.9 |      3%     1% |          7% |      6/14     |        4%
V2  |  B  |   525  18.1 |      3%     0% |          6% |      2/13     |        6%
V3  |  A  |   485  16.7 |      2%     1% |          8% |      6/14     |        3%
V3  |  B  |   508  17.5 |      2%     0% |          7% |      3/13     |        5%

PART 3: your own pump coins (hindsight): first alert of each detector vs the start of each +100% move
ONE        start 04-Nov 22:30 peak + 118% | V0 +7%  V1 +2%  V2 +4%  V3 +1%   (+N% = how much it had already risen when the alert came)
INIT       start 07-Nov 20:00 peak +  95% | V0 +7%  V1 +7%  V2 +3%  V3 +7%   (+N% = how much it had already risen when the alert came)
BULLA      start 20-Nov 15:55 peak + 103% | V0 +30%  V1 +24%  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
BULLA      start 23-Nov 17:15 peak + 102% | V0 MISS  V1 MISS  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
BULLA      start 26-Nov 23:55 peak + 160% | V0 MISS  V1 +7%  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
EVAA       start 25-Oct 05:00 peak + 121% | V0 +10%  V1 +7%  V2 +3%  V3 +7%   (+N% = how much it had already risen when the alert came)
EVAA       start 12-Nov 14:05 peak + 112% | V0 +17%  V1 +17%  V2 +5%  V3 +5%   (+N% = how much it had already risen when the alert came)
EVAA       start 15-Nov 14:40 peak + 102% | V0 MISS  V1 MISS  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
EVAA       start 18-Nov 06:45 peak + 105% | V0 MISS  V1 MISS  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
EVAA       start 26-Nov 21:50 peak + 109% | V0 MISS  V1 MISS  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
MMT        start 15-Nov 11:30 peak + 126% | V0 +10%  V1 +44%  V2 +9%  V3 +4%   (+N% = how much it had already risen when the alert came)
PORTAL     start 24-Nov 17:05 peak +  99% | V0 MISS  V1 +10%  V2 +10%  V3 +10%   (+N% = how much it had already risen when the alert came)
ICNT       start 15-Oct 17:05 peak + 133% | V0 MISS  V1 MISS  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
ICNT       start 16-Nov 17:25 peak + 101% | V0 +5%  V1 +21%  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
FIGHT      start 26-Nov 22:05 peak + 101% | V0 +4%  V1 +2%  V2 +8%  V3 +2%   (+N% = how much it had already risen when the alert came)
LYN        start 04-Nov 16:05 peak + 111% | V0 +6%  V1 +6%  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
ARIA       start 08-Nov 16:05 peak + 102% | V0 MISS  V1 MISS  V2 MISS  V3 MISS   (+N% = how much it had already risen when the alert came)
```
(took 478s; real data: CoinDCX candles for your coins, Binance Vision for the rest)