# 3. Poora backtest: har indicator, har setting

Triggers/indicators: 36 | candle time: 5m, 15m, 1h | trigger+time jodi: 104
Filters: volume (0, 3, 5, 10) x late [15, 30, 100]% x liquidity $0.1M/1M/5M
Signal setups: 3744 | exit tareeke (SL/target/trailing): 64
TOTAL combinations test hue: 239,616
Jinme kaafi signal the (40+): 3601 setups

## Har indicator ka sabse accha version (pehle 20 din se chuna, aakhri 10 din = asli imtihaan)

| Indicator | Setting | Exit | Trades | Jeet | Net Rs (30 din) | Pehle 20 din Rs/trade | Aakhri 10 din Rs/trade | Pump pakde |
|---|---|---|---|---|---|---|---|---|
| confluence_5plus | 1h, vol 10x, late 15%, liq $1M | SL 12%, target koi nahi, trailing off | 285 | 32% | +13,844 | +12.1 | +115.1 | 19/142 |
| sma9_cross | 1h, vol 10x, late 15%, liq $1M | SL 3%, target +10%, trailing +5% ke baad 5% peeche | 116 | 34% | -151 | -7.9 | +9.1 | 4/142 |
| green3_vol_up | 1h, vol 10x, late 15%, liq $0.1M | SL 12%, target +10%, trailing off | 55 | 51% | +1,823 | +42.1 | +4.3 | 5/142 |
| APP_pump_alert_3of4 | 5m, vol 3x, late 15%, liq $5M | SL 3%, target +10%, trailing +5% ke baad 5% peeche | 416 | 31% | -4,153 | -13.6 | +2.5 | 30/142 |
| funding_negative | 15m, vol 5x, late 15%, liq $5M | SL 12%, target +10%, trailing off | 131 | 55% | +2,148 | +25.6 | +0.4 | 7/142 |
| macd_hist_up | 1h, vol 5x, late 30%, liq $1M | SL 3%, target +10%, trailing +5% ke baad 5% peeche | 272 | 33% | -2,582 | -14.1 | -2.2 | 10/142 |
| APP_big_move_watch | 5m, vol 10x, late 15%, liq $1M | SL 3%, target +50%, trailing +20% ke baad 15% peeche | 531 | 13% | -5,441 | -10.7 | -9.4 | 40/142 |
| flow_takerbuy60 | 15m, vol 10x, late 15%, liq $5M | SL 3%, target koi nahi, trailing off | 52 | 19% | +1,034 | +35.9 | -10.4 | 2/142 |
| supertrend_flip | 1h, vol 5x, late 15%, liq $5M | SL 5%, target koi nahi, trailing off | 89 | 21% | +1,695 | +36.4 | -10.5 | 6/142 |
| rsi_cross70 | 15m, vol 10x, late 30%, liq $5M | SL 3%, target koi nahi, trailing off | 228 | 11% | +2,422 | +22.3 | -10.5 | 24/142 |
| candle_jump3pct | 1h, vol 0x, late 100%, liq $5M | SL 5%, target +10%, trailing +5% ke baad 5% peeche | 1675 | 45% | -3,988 | +1.9 | -11.8 | 107/142 |
| flow_takerbuy70 | 5m, vol 10x, late 15%, liq $1M | SL 3%, target koi nahi, trailing +5% ke baad 5% peeche | 436 | 26% | -7,594 | -19.5 | -13.0 | 9/142 |
| renko1pct_3up | 1h, vol 10x, late 15%, liq $1M | SL 12%, target +10%, trailing off | 119 | 49% | -148 | +6.1 | -14.7 | 4/142 |
| obv_48_high | 1h, vol 10x, late 100%, liq $5M | SL 3%, target +50%, trailing off | 288 | 9% | -2,273 | -3.8 | -14.7 | 51/142 |
| quiet_base_break | 5m, vol 3x, late 100%, liq $5M | SL 3%, target +10%, trailing +5% ke baad 5% peeche | 2752 | 28% | -44,529 | -16.9 | -14.8 | 69/142 |
| ema9_21_cross | 1h, vol 10x, late 15%, liq $1M | SL 3%, target koi nahi, trailing off | 73 | 15% | +1,932 | +46.8 | -15.0 | 2/142 |
| donchian48 | 1h, vol 10x, late 100%, liq $5M | SL 3%, target +50%, trailing off | 219 | 8% | -1,031 | +1.3 | -15.4 | 46/142 |
| donchian16 | 1h, vol 10x, late 100%, liq $5M | SL 3%, target +50%, trailing off | 251 | 8% | -1,629 | -1.5 | -16.0 | 48/142 |
| kagi2pct_yang | 1h, vol 10x, late 15%, liq $1M | SL 3%, target +10%, trailing +5% ke baad 5% peeche | 92 | 37% | -569 | +1.3 | -16.7 | 4/142 |
| heikin3 | 1h, vol 5x, late 100%, liq $5M | SL 5%, target +20%, trailing off | 122 | 26% | +2,360 | +41.3 | -16.9 | 33/142 |
| volume_spike_only | 1h, vol 10x, late 15%, liq $1M | SL 3%, target koi nahi, trailing off | 379 | 16% | -2,220 | +1.2 | -17.9 | 21/142 |
| confluence_3plus | 1h, vol 10x, late 15%, liq $1M | SL 3%, target koi nahi, trailing off | 352 | 14% | -2,973 | -3.0 | -18.2 | 21/142 |
| oi_build_flat_price | 1h, vol 10x, late 15%, liq $1M | SL 3%, target koi nahi, trailing off | 107 | 18% | +3,405 | +71.9 | -21.4 | 4/142 |
| linebreak_reversal_up | 1h, vol 10x, late 15%, liq $1M | SL 3%, target koi nahi, trailing off | 89 | 15% | +942 | +31.9 | -23.9 | 3/142 |
| bollinger_break | 1h, vol 10x, late 15%, liq $5M | SL 3%, target koi nahi, trailing off | 65 | 9% | +405 | +24.9 | -25.7 | 2/142 |
| vwap24h_cross | 1h, vol 5x, late 15%, liq $5M | SL 12%, target koi nahi, trailing off | 106 | 32% | +2,328 | +49.4 | -29.3 | 6/142 |
| confluence_7plus | 1h, vol 10x, late 100%, liq $5M | SL 3%, target +50%, trailing off | 222 | 8% | -1,596 | +6.4 | -31.2 | 41/142 |
| candle_jump10pct | 15m, vol 5x, late 30%, liq $5M | SL 12%, target koi nahi, trailing off | 58 | 26% | +7,006 | +220.8 | -31.4 | 15/142 |
| renko2pct_2up | 5m, vol 10x, late 30%, liq $5M | SL 12%, target koi nahi, trailing off | 220 | 28% | +5,678 | +59.9 | -31.5 | 29/142 |
| rsi_cross60 | 1h, vol 5x, late 15%, liq $5M | SL 5%, target koi nahi, trailing off | 144 | 16% | +49 | +20.5 | -34.3 | 9/142 |
| kagi4pct_yang | 15m, vol 10x, late 15%, liq $5M | SL 12%, target koi nahi, trailing off | 62 | 23% | +2,081 | +81.3 | -47.4 | 5/142 |
| sma20_cross | 1h, vol 5x, late 15%, liq $5M | SL 5%, target koi nahi, trailing off | 101 | 19% | +1,139 | +45.0 | -49.6 | 5/142 |
| renko2pct_3up | 1h, vol 5x, late 15%, liq $5M | SL 5%, target koi nahi, trailing off | 102 | 17% | +1,859 | +58.5 | -49.6 | 10/142 |
| renko1pct_2up | 1h, vol 5x, late 15%, liq $5M | SL 12%, target koi nahi, trailing off | 121 | 28% | -465 | +34.9 | -66.9 | 6/142 |
| linebreak_3up | 1h, vol 5x, late 100%, liq $5M | SL 5%, target koi nahi, trailing off | 101 | 15% | +2,377 | +74.1 | -90.7 | 25/142 |
| candle_jump6pct | 5m, vol 10x, late 30%, liq $5M | SL 12%, target koi nahi, trailing off | 119 | 24% | +4,184 | +141.9 | -97.8 | 23/142 |


## Top 15 setups (pehle 20 din ke hisaab se) aur aakhri 10 din me unka haal

1. candle_jump10pct (15m candle) | volume >= 5x | 24h low se max +30% | 24h trade >= $5M
   SL 12% | target koi nahi | trailing off
   pehle 20 din Rs +220.8/trade (35) -> aakhri 10 din Rs -31.4/trade (23)
2. candle_jump10pct (5m candle) | volume >= 10x | 24h low se max +100% | 24h trade >= $5M
   SL 8% | target +50% | trailing off
   pehle 20 din Rs +141.4/trade (35) -> aakhri 10 din Rs -102.5/trade (26)
3. candle_jump6pct (5m candle) | volume >= 10x | 24h low se max +30% | 24h trade >= $5M
   SL 12% | target koi nahi | trailing off
   pehle 20 din Rs +141.9/trade (66) -> aakhri 10 din Rs -97.8/trade (53)
4. candle_jump6pct (5m candle) | volume >= 5x | 24h low se max +30% | 24h trade >= $5M
   SL 12% | target koi nahi | trailing off
   pehle 20 din Rs +110.1/trade (91) -> aakhri 10 din Rs -109.8/trade (62)
5. candle_jump6pct (5m candle) | volume >= 3x | 24h low se max +30% | 24h trade >= $5M
   SL 12% | target koi nahi | trailing off
   pehle 20 din Rs +100.1/trade (105) -> aakhri 10 din Rs +135.8/trade (69)
6. candle_jump10pct (5m candle) | volume >= 10x | 24h low se max +100% | 24h trade >= $0.1M
   SL 8% | target +50% | trailing off
   pehle 20 din Rs +83.3/trade (46) -> aakhri 10 din Rs -115.6/trade (33)
7. candle_jump10pct (5m candle) | volume >= 10x | 24h low se max +100% | 24h trade >= $1M
   SL 8% | target +50% | trailing off
   pehle 20 din Rs +83.3/trade (46) -> aakhri 10 din Rs -115.6/trade (33)
8. candle_jump10pct (5m candle) | volume >= 0x | 24h low se max +30% | 24h trade >= $5M
   SL 5% | target koi nahi | trailing off
   pehle 20 din Rs +99.2/trade (37) -> aakhri 10 din Rs +123.6/trade (16)
9. candle_jump10pct (5m candle) | volume >= 3x | 24h low se max +30% | 24h trade >= $5M
   SL 5% | target koi nahi | trailing off
   pehle 20 din Rs +99.2/trade (37) -> aakhri 10 din Rs +72.7/trade (15)
10. oi_build_flat_price (1h candle) | volume >= 10x | 24h low se max +15% | 24h trade >= $1M
   SL 3% | target koi nahi | trailing off
   pehle 20 din Rs +71.9/trade (61) -> aakhri 10 din Rs -21.4/trade (46)
11. candle_jump6pct (5m candle) | volume >= 0x | 24h low se max +30% | 24h trade >= $5M
   SL 12% | target koi nahi | trailing off
   pehle 20 din Rs +84.5/trade (112) -> aakhri 10 din Rs +149.6/trade (72)
12. oi_build_flat_price (1h candle) | volume >= 10x | 24h low se max +30% | 24h trade >= $1M
   SL 3% | target koi nahi | trailing off
   pehle 20 din Rs +69.8/trade (62) -> aakhri 10 din Rs -24.0/trade (49)
13. oi_build_flat_price (1h candle) | volume >= 10x | 24h low se max +100% | 24h trade >= $1M
   SL 3% | target koi nahi | trailing off
   pehle 20 din Rs +69.8/trade (62) -> aakhri 10 din Rs -24.0/trade (49)
14. oi_build_flat_price (1h candle) | volume >= 10x | 24h low se max +15% | 24h trade >= $0.1M
   SL 3% | target koi nahi | trailing off
   pehle 20 din Rs +69.0/trade (63) -> aakhri 10 din Rs -22.3/trade (47)
15. candle_jump10pct (15m candle) | volume >= 3x | 24h low se max +30% | 24h trade >= $5M
   SL 12% | target koi nahi | trailing off
   pehle 20 din Rs +127.2/trade (44) -> aakhri 10 din Rs +598.0/trade (26)

## Kaunsa SL / target / trailing behtar (top 50 setups ka ausat, 30 din net Rs)

- SL 12% | target koi nahi | trailing off: har trade Rs +59.3
- SL 5% | target koi nahi | trailing off: har trade Rs +32.2
- SL 8% | target koi nahi | trailing off: har trade Rs +16.8
- SL 3% | target koi nahi | trailing off: har trade Rs +14.5
- SL 5% | target +50% | trailing +10% ke baad 8% peeche: har trade Rs -0.2
- SL 5% | target koi nahi | trailing +10% ke baad 8% peeche: har trade Rs -0.2
- SL 3% | target koi nahi | trailing +10% ke baad 8% peeche: har trade Rs -0.3
- SL 3% | target koi nahi | trailing +5% ke baad 5% peeche: har trade Rs -0.5
- SL 3% | target +50% | trailing +10% ke baad 8% peeche: har trade Rs -0.9
- SL 5% | target koi nahi | trailing +5% ke baad 5% peeche: har trade Rs -1.0
Sabse kharab 3:
- SL 8% | target koi nahi | trailing +20% ke baad 15% peeche: har trade Rs -25.3
- SL 12% | target koi nahi | trailing +20% ke baad 15% peeche: har trade Rs -22.9
- SL 12% | target +20% | trailing off: har trade Rs -21.9

## Order book filter (Binance depth data, signal se pehle ke 30 min)

### Best setup: 51 signals par order book mila
- bina filter: jeet 27%, har trade Rs +156.9
- bid zyada (1% ke andar): 20 trade, jeet 45%, har trade Rs +467.1
- bid bahut zyada (1%, +0.2): bahut kam signal
- ask zyada (1% ke andar): 31 trade, jeet 16%, har trade Rs -43.1
- bid zyada (5% ke andar): 30 trade, jeet 33%, har trade Rs +334.9
- bid bahut zyada (5%, +0.2): bahut kam signal
- ask bahut zyada (5%, -0.2): bahut kam signal
- bid wall badh rahi (+10% 30 min me): bahut kam signal
- bid wall ghat rahi (-10%): 33 trade, jeet 24%, har trade Rs +151.7

### App BIG MOVE signal: 458 signals par order book mila
- bina filter: jeet 37%, har trade Rs -31.8
- bid zyada (1% ke andar): 298 trade, jeet 38%, har trade Rs -28.1
- bid bahut zyada (1%, +0.2): 69 trade, jeet 48%, har trade Rs +12.1
- ask zyada (1% ke andar): 160 trade, jeet 34%, har trade Rs -38.6
- bid zyada (5% ke andar): 395 trade, jeet 36%, har trade Rs -32.6
- bid bahut zyada (5%, +0.2): 165 trade, jeet 36%, har trade Rs -33.8
- ask bahut zyada (5%, -0.2): 10 trade, jeet 30%, har trade Rs -67.7
- bid wall badh rahi (+10% 30 min me): 93 trade, jeet 38%, har trade Rs -23.5
- bid wall ghat rahi (-10%): 86 trade, jeet 40%, har trade Rs -35.0

### Top-2 setup: 57 signals par order book mila
- bina filter: jeet 23%, har trade Rs +51.6
- bid zyada (1% ke andar): 30 trade, jeet 20%, har trade Rs +53.2
- bid bahut zyada (1%, +0.2): bahut kam signal
- ask zyada (1% ke andar): 27 trade, jeet 26%, har trade Rs +49.9
- bid zyada (5% ke andar): 28 trade, jeet 18%, har trade Rs -14.0
- bid bahut zyada (5%, +0.2): bahut kam signal
- ask bahut zyada (5%, -0.2): bahut kam signal
- bid wall badh rahi (+10% 30 min me): bahut kam signal
- bid wall ghat rahi (-10%): 35 trade, jeet 20%, har trade Rs +1.0

