# RENKO TEST (last 30 days, real CoinDCX 5m candles)

Coins 503 (BTC/ETH excluded). Rs 1000 margin at 5x = Rs 5000 per trade, fee 0.059% + slippage 0.10% per side, funding included, loss capped at margin. SL = bottom of last opposite brick, risk 0.6-6%, max hold 72h.
News / narrative reasons cannot be tested for the past (no news history is stored): this test is price + volume only.

## 1. Kitna move pakda (every signal, no filter, exit = next opposite brick)

| Time frame | Brick | Setup | Trades | Avg best move (MFE) | Avg risk | Win | Avg net | Rs (1 trade = Rs1000 5x) |
|---|---|---|---|---|---|---|---|---|
| 15m | 1.0x | rev | 28585 | 2.82% | 2.14% | 28% | -0.37% | -531055 |
| 15m | 1.0x | pull | 7521 | 3.62% | 2.16% | 35% | +0.22% | +84196 |
| 15m | 2.0x | rev | 9954 | 4.95% | 3.52% | 34% | +0.01% | +7351 |
| 15m | 2.0x | pull | 2587 | 5.24% | 3.54% | 33% | +0.17% | +22067 |
| 1h | 1.0x | rev | 5945 | 5.61% | 3.79% | 35% | -0.04% | -12651 |
| 1h | 1.0x | pull | 1322 | 6.68% | 3.83% | 39% | +0.98% | +64888 |
| 1h | 2.0x | rev | 704 | 5.52% | 4.55% | 28% | -0.89% | -31475 |
| 1h | 2.0x | pull | 201 | 7.94% | 4.79% | 49% | +1.79% | +17991 |

## 2. Honest test: choose on group A days 1-15, then judge

| Rank | tf | brick | setup | conf | 1d rule | exit | A d1-15 (n/win/avg/Rs) | A d16-30 (n/win/avg/Rs) | B d16-30 (n/win/avg/Rs) | B all 30d Rs | Reverse side (control) A+B d16-30 Rs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1h | 1.0x | rev | no | on | 2R | 726/49%/+1.19%/+43151 | 653/33%/-0.40%/-12991 | 634/35%/-0.11%/-3623 | +63412 | -32916 |
| 2 | 1h | 1.0x | rev | no | on | flip | 726/47%/+0.92%/+33546 | 653/30%/-0.36%/-11790 | 634/30%/-0.15%/-4909 | +33718 | - |
| 3 | 1h | 1.0x | pull | no | on | 2R | 233/60%/+2.29%/+26711 | 160/41%/+0.79%/+6350 | 158/30%/-0.31%/-2456 | +59933 | -24812 |
| 4 | 1h | 1.0x | pull | no | on | flip | 233/56%/+1.78%/+20735 | 160/39%/+2.37%/+18964 | 158/32%/+1.22%/+9609 | +77355 | - |
| 5 | 15m | 2.0x | rev | no | off | 2R | 2296/39%/+0.18%/+20629 | 2616/35%/-0.23%/-30488 | 2525/36%/-0.06%/-7445 | -11173 | -155543 |
| 6 | 15m | 2.0x | rev | no | on | 2R | 2296/39%/+0.18%/+20629 | 2616/35%/-0.23%/-30488 | 2525/36%/-0.06%/-7445 | -11173 | -155543 |
| 7 | 1h | 1.0x | rev | yes | on | 2R | 260/54%/+1.44%/+18736 | 246/38%/+0.06%/+685 | 241/34%/-0.46%/-5566 | +26775 | -16606 |
| 8 | 15m | 2.0x | pull | no | off | 2R | 669/42%/+0.51%/+17027 | 620/31%/-0.63%/-19638 | 576/31%/-0.48%/-13724 | -17135 | +2070 |
| 9 | 15m | 2.0x | pull | no | on | 2R | 669/42%/+0.51%/+17027 | 620/31%/-0.63%/-19638 | 576/31%/-0.48%/-13724 | -17135 | +2070 |
| 10 | 1h | 1.0x | rev | yes | on | flip | 260/50%/+1.28%/+16623 | 246/33%/-0.60%/-7395 | 241/27%/-0.76%/-9190 | +5250 | - |

Configs tested: 96. Profitable BOTH on group A d16-30 and group B d16-30 (min 10 trades each): **20**. By luck alone about a quarter would pass, so judge by the table, not by one row.

## 3. Rs 1000 at 5x, one account, one trade at a time, all coins, full 30 days (top 3 configs from table 2)

| Rank | tf | brick | setup | exit | Trades taken | Rs 1000 became |
|---|---|---|---|---|---|---|
| 1 | 1h | 1.0x | rev | 2R | 80 | 0 |
| 2 | 1h | 1.0x | rev | flip | 82 | 0 |
| 3 | 1h | 1.0x | pull | 2R | 38 | 128 |

Caution: a 30-day path is one sample. Picking the config AFTER seeing 30 days flatters it, which is why table 2 judges on unseen coins and days.
