# swing1  (swing)
```
SWING test: 1h candles. TRAIN = your coins (VELVET:1103h, ONE:1103h, FET:1103h, BIGTIME:1103h, CFG:1103h, INIT:1103h, HAEDAL:1103h, BLUR:1103h, BULLA:797h, EVAA:1103h, MMT:1103h, PORTAL:1103h, LISTA:1103h, ICNT:1103h)
VALIDATION = other CoinDCX coins: groups A and B only (122 + 121 coins). C and D NOT used.
universe coins (CoinDCX-listed, without your coins): 485; folds A/B/C/D by fixed order; only A and B loaded
VELVET: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
ONE: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
FET: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
BIGTIME: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
CFG: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
INIT: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
HAEDAL: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
BLUR: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
BULLA: 9585 five-min candles from CoinDCX, 797 hours, last 11-28 13:00
EVAA: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
MMT: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
PORTAL: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
LISTA: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
ICNT: 13248 five-min candles from CoinDCX, 1103 hours, last 11-28 13:00
universe coins with data: 243 (download 435s)

rule parts: VOL = this hour's volume >= VOL x average of previous 3 days; RISE = price up >= RISE% in 24h; LATE = price at most LATE% above the 7-day low; always: close above the 2-day high.
exit TRAIL = sell when price falls TRAIL (12% or 20%) from the highest point since entry (and the same distance below entry at the start). Max hold 14 days.

STEP 1: all 16 settings (no hiding). train = your coins; A and B = untouched coins. avg% is per trade after costs; RR = average win / average loss; trades/month are for the whole group.
setting                          | YOUR COINS: moves caught  trades win%  avg%   RR | group A: trades win%  avg%   PF   RR | group B: trades win%  avg%   PF   RR
VOL  5 RISE 10 LATE 30 TRAIL 12% |        8/20         14   50%  +5.45  2.3 |     97   24%  -2.98  0.52  1.6 |     85   25%  -3.27  0.43  1.2
VOL  5 RISE 10 LATE 30 TRAIL 20% |        8/20         14   64% +10.61  1.5 |     97   20%  -5.15  0.52  2.0 |     85   27%  -4.17  0.52  1.4
VOL  5 RISE 10 LATE 60 TRAIL 12% |       17/20         24   45%  +5.05  2.6 |    119   21%  -3.52  0.43  1.5 |    110   27%  -2.39  0.60  1.6
VOL  5 RISE 10 LATE 60 TRAIL 20% |       17/20         24   62% +14.62  2.4 |    119   21%  -5.18  0.52  1.9 |    110   28%  -4.35  0.52  1.3
VOL  5 RISE 20 LATE 30 TRAIL 12% |        3/20          4   50%  +1.87  1.4 |     13   30%  -1.59  0.76  1.7 |     10   30%  -3.03  0.32  0.7
VOL  5 RISE 20 LATE 30 TRAIL 20% |        3/20          4   25%  -2.04  1.9 |     13   23%  -0.14  0.99  3.3 |     10   50%  -0.87  0.87  0.9
VOL  5 RISE 20 LATE 60 TRAIL 12% |       14/20         15   66%  +7.47  1.9 |     45   24%  -1.75  0.69  2.1 |     49   34%  -0.51  0.91  1.7
VOL  5 RISE 20 LATE 60 TRAIL 20% |       14/20         15   60% +18.32  8.0 |     45   31%  -0.35  0.96  2.1 |     49   34%  -5.01  0.48  0.9
VOL 10 RISE 10 LATE 30 TRAIL 12% |        7/20         12   50%  +4.76  1.9 |     57   31%  -1.55  0.72  1.6 |     61   29%  -2.93  0.48  1.2
VOL 10 RISE 10 LATE 30 TRAIL 20% |        7/20         12   58% +10.78  2.1 |     57   24%  -1.95  0.81  2.5 |     61   31%  -3.50  0.61  1.3
VOL 10 RISE 10 LATE 60 TRAIL 12% |       14/20         19   52%  +6.00  2.1 |     79   26%  -1.99  0.65  1.8 |     85   31%  -1.79  0.68  1.5
VOL 10 RISE 10 LATE 60 TRAIL 20% |       14/20         19   68% +18.59  2.7 |     79   25%  -2.69  0.74  2.2 |     85   30%  -3.74  0.59  1.3
VOL 10 RISE 20 LATE 30 TRAIL 12% |        3/20          3   66%  +5.12  1.2 |     11   36%  -0.29  0.95  1.7 |      9   22%  -3.38  0.32  1.1
VOL 10 RISE 20 LATE 30 TRAIL 20% |        3/20          3   33%  +2.71  5.0 |     11   27%  +3.00  1.32  3.5 |      9   44%  -0.98  0.87  1.1
VOL 10 RISE 20 LATE 60 TRAIL 12% |       12/20         12   66%  +8.69  2.2 |     38   28%  -0.80  0.85  2.1 |     41   36%  -0.06  0.99  1.7
VOL 10 RISE 20 LATE 60 TRAIL 20% |       12/20         12   58% +21.77 14.2 |     38   31%  +0.92  1.10  2.4 |     41   31%  -4.45  0.54  1.2

STEP 2: details for the setting with the best result on YOUR coins: {'VOL': 10, 'RISE': 20, 'LATE': 60, 'TRAIL': 0.2}
your big moves found by the label (+50% within 7 days) and what the rule did:
  VELVET  11-14 21:00 -> 11-27 18:00 +163%: CAUGHT at 11-18 22:00 (already +58%), trade result -5.7%, price went up to +18% after entry
  ONE     11-05 15:00 -> 11-07 16:00 +142%: CAUGHT at 11-06 11:00 (already +39%), trade result +38.8%, price went up to +74% after entry
  BIGTIME 11-21 06:00 -> 11-27 02:00 +100%: CAUGHT at 11-25 04:00 (already +52%), trade result -0.2%, price went up to +25% after entry
  CFG     11-25 01:00 -> 11-28 04:00 +62%: CAUGHT at 11-25 20:00 (already +30%), trade result -0.5%, price went up to +25% after entry
  INIT    10-23 15:00 -> 10-28 13:00 +128%: MISSED
  INIT    11-08 04:00 -> 11-10 18:00 +159%: CAUGHT at 11-09 18:00 (already +26%), trade result +13.5%, price went up to +42% after entry
  INIT    11-24 03:00 -> 11-26 21:00 +93%: MISSED
  HAEDAL  10-22 19:00 -> 10-27 15:00 +93%: CAUGHT at 10-27 12:00 (already +44%), trade result +6.7%, price went up to +34% after entry
  HAEDAL  11-25 14:00 -> 11-27 03:00 +78%: CAUGHT at 11-27 03:00 (already +44%), trade result -2.6%, price went up to +22% after entry
  BLUR    10-29 20:00 -> 10-30 20:00 +55%: MISSED
  BLUR    11-18 10:00 -> 11-27 03:00 +88%: MISSED
  BULLA   11-14 05:00 -> 11-14 11:00 +53%: MISSED
  BULLA   11-22 03:00 -> 11-27 02:00 +536%: CAUGHT at 11-22 10:00 (already +29%), trade result +13.3%, price went up to +42% after entry
  EVAA    10-24 16:00 -> 11-01 07:00 +254%: CAUGHT at 10-27 13:00 (already +40%), trade result +34.9%, price went up to +69% after entry
  EVAA    11-08 21:00 -> 11-21 08:00 +553%: MISSED
  MMT     11-14 21:00 -> 11-25 20:00 +248%: CAUGHT at 11-17 11:00 (already +43%), trade result +67.7%, price went up to +110% after entry
  PORTAL  11-23 02:00 -> 11-28 02:00 +408%: CAUGHT at 11-27 09:00 (already +57%), trade result +100.2%, price went up to +151% after entry
  LISTA   11-21 04:00 -> 11-25 16:00 +102%: MISSED
  ICNT    11-02 12:00 -> 11-08 09:00 +142%: CAUGHT at 11-03 10:00 (already +29%), trade result -4.8%, price went up to +19% after entry
  ICNT    11-16 15:00 -> 11-20 07:00 +128%: MISSED
  alerts on your coins that were NOT inside a big move (false): 0 of 12

STEP 3: Rs400 on groups A+B (60 days, 14 trades, one at a time, strongest volume if several fire together). Swing stop is wide (20%), so 5x+ leverage is not possible without liquidation; position = min(lev x capital, risk x capital / stop).
      risk/trade  lev | trades win% | end Rs  return%  max-drawdown%  worst-lose-streak
           5%      1x |    14   42 |    428       7         16      4
           5%      2x |    14   42 |    428       7         16      4
           5%      3x |    14   42 |    428       7         16      4
           5%      5x |    14   42 |    428       7         16      4
           5%     10x |    14   42 |    428       7         16      4
          10%      1x |    14   42 |    432       8         31      4
          10%      2x |    14   42 |    432       8         31      4
          10%      3x |    14   42 |    432       8         31      4
          10%      5x |    14   42 |    432       8         31      4
          10%     10x |    14   42 |    432       8         31      4
          25%      1x |    14   42 |    381      -5         54      4
          25%      2x |    14   42 |    336     -16         63      4
          25%      3x |    14   42 |    336     -16         63      4
          25%      5x |    14   42 |    336     -16         63      4
          25%     10x |    14   42 |    336     -16         63      4
         100%      1x |    14   42 |    381      -5         54      4
         100%      2x |    14   42 |    182     -55         84      4
         100%      3x |    14   42 |     43     -89         97      4
         100%      5x |    14   21 |      0    -100        100      3
         100%     10x |    14   21 |      0    -100        100      3
```
(took 436s; real data: CoinDCX candles for your coins, Binance Vision for the rest)