# renko5m  (multi)
```
RENKO-EXIT test (5-min). No stop-loss, no take-profit. Entry = close of the alert candle. Exit = 2 Renko bricks against us (closes of 5-min candles), max hold 3 days.
universe coins with data: 242 (download 467s)
alerts = renko2pct_3up vol>=10 late<=50: A 150, B 173 alerts in 60 days (~10.8/day over all coins)

Result per alert, margin Rs1000 each (all alerts traded, no concurrency limit). pnl% = % of margin. LIQ = hit liquidation (-100%) because there is no stop.
plan                         grp lev |   n  win%  avg pnl%  avgWin%  avgLoss%  LIQ  | Rs total  avg hold | worst%
Renko 2% brick only          A    1x |  150   25     -2.5     +7.0     -5.7    0 |    -3794  16.6h |    -15
Renko 2% brick only          A    3x |  150   25     -7.6    +21.0    -17.0    0 |   -11382  16.6h |    -46
Renko 2% brick only          A    5x |  150   25    -12.6    +35.1    -28.3    0 |   -18970  16.6h |    -77
Renko 2% brick only          A   10x |  150   25    -25.4    +70.1    -56.7    6 |   -38166  16.6h |   -100
Renko 2% brick only          B    1x |  173   25     -2.2     +7.4     -5.4    0 |    -3779  18.3h |    -20
Renko 2% brick only          B    3x |  173   25     -6.6    +22.3    -16.1    0 |   -11338  18.3h |    -61
Renko 2% brick only          B    5x |  173   25    -10.9    +37.1    -26.8    1 |   -18884  18.3h |   -100
Renko 2% brick only          B   10x |  173   25    -21.7    +74.3    -53.4   10 |   -37542  18.3h |   -100
Renko 1% brick only          A    3x |  150   24     -3.8    +14.9     -9.6    0 |    -5631   4.0h |    -25
Renko 1% brick only          A    5x |  150   24     -6.3    +24.8    -16.1    0 |    -9384   4.0h |    -42
Renko 1% brick only          B    3x |  173   24     -3.7    +12.9     -9.0    0 |    -6370   4.1h |    -33
Renko 1% brick only          B    5x |  173   24     -6.1    +21.5    -15.0    0 |   -10616   4.1h |    -55
2% + high-funding alert      A    3x |  150   23     -7.9    +20.4    -16.5    0 |   -11873  16.3h |    -46
2% + high-funding alert      A    5x |  150   23    -13.2    +34.0    -27.5    0 |   -19788  16.3h |    -77
2% + high-funding alert      B    3x |  173   25     -6.4    +22.5    -16.0    0 |   -11073  17.5h |    -61
2% + high-funding alert      B    5x |  173   25    -10.7    +37.6    -26.6    1 |   -18442  17.5h |   -100
2% + OI-falling alert        A    3x |  150   25     -4.4    +14.8    -10.7    0 |    -6608   5.3h |    -26
2% + OI-falling alert        A    5x |  150   25     -7.3    +24.6    -17.8    0 |   -11014   5.3h |    -43
2% + OI-falling alert        B    3x |  173   28     -3.4    +15.0    -10.5    0 |    -5910   5.2h |    -33
2% + OI-falling alert        B    5x |  173   28     -5.7    +25.0    -17.5    0 |    -9851   5.2h |    -55
2% + sellers-dominate alert  A    3x |  150   23     -6.1    +20.6    -14.2    0 |    -9092   8.3h |    -46
2% + sellers-dominate alert  A    5x |  150   23    -10.1    +34.3    -23.6    0 |   -15153   8.3h |    -77
2% + sellers-dominate alert  B    3x |  173   26     -4.6    +20.3    -13.4    0 |    -7966   8.9h |    -46
2% + sellers-dominate alert  B    5x |  173   26     -7.7    +33.9    -22.3    0 |   -13277   8.9h |    -77
2% + all 3 alerts            A    3x |  150   23     -4.3    +14.6    -10.0    0 |    -6416   4.1h |    -26
2% + all 3 alerts            A    5x |  150   23     -7.1    +24.3    -16.7    0 |   -10694   4.1h |    -43
2% + all 3 alerts            B    3x |  173   27     -3.3    +13.9     -9.6    0 |    -5789   3.6h |    -33
2% + all 3 alerts            B    5x |  173   27     -5.6    +23.2    -16.0    0 |    -9649   3.6h |    -55

WHY EXITS HAPPENED (2% + all 3 alerts, counts):
  A: {'renko': 18, 'OI': 106, 'sellers': 23, 'funding': 3}
  B: {'OI': 121, 'sellers': 32, 'renko': 17, 'funding': 3}
funding data known at alert time for 323 of 323 alerts (Binance publishes the month's funding only after the month ends, so late-Nov trades have no funding alert).

ONE TRADE AT A TIME (capital Rs1000, whole capital as margin, compounding; alerts during an open trade skipped; plan = Renko 2% only). Both groups pooled by time.
  1x: 64 trades, win 33%, liquidations 0, Rs1000 -> Rs574, worst drawdown 67%
  3x: 64 trades, win 33%, liquidations 0, Rs1000 -> Rs61, worst drawdown 98%
  5x: 64 trades, win 33%, liquidations 0, Rs1000 -> Rs2, worst drawdown 100%
```
(took 566s; real data: CoinDCX candles for your coins, Binance Vision for the rest)