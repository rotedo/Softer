# COMBO v2: Renko setup + RSI / S-R / FVG / EMA (pichhle 30 din, asli CoinDCX candles)

- Coins: 503 (BTC/ETH nahi). Kharcha: brokerage 0.07% + slippage 0.08% har taraf. Funding nahi joda. Result R me: 1R = us trade ka SL wala risk. +2R = risk ka 2 guna kamaya.
- Trend rule: 5m/15m trade 1h Renko ke rang ke saath, 1h trade din ke trend (SMA20) ke saath. SL = aakhri ulti brick ka door wala sira.
- Data safai: 261 kharab candle. 5m me bricks chhote hote hain: SL 0.6%-6% wala filter bahut trades hata deta hai.
- Sirf price par test: news/narrative ka purana data nahi. Order block abhi nahi (LuxAlgo code aane ke baad).
- AGAH: 3 timeframe x 4 setup x 3 exit x 10 filter = 360 mel. Itne mel me upar wale kuch sirf kismat se dikhte hain, isliye '4 hisso me profit' wali shart zaroori hai.

## 1. Sabse achhe (kam se kam 150 trades, 4 me se 3+ hisso me profit), avg R ke hisaab se

| TF | Setup | Filter | Exit | Trades | Win | Avg R | Profit factor | Kul R | Hisse | Avg hold |
|---|---|---|---|---|---|---|---|---|---|---|
| 1h | pullback | 7 din me <20% chala | 3R | 646 | 48% | +0.65 | 2.24 | +419 | 4/4 | 24.3 ghanta |
| 1h | pullback | RSI renko trend ke saath | 3R | 750 | 45% | +0.57 | 2.03 | +429 | 4/4 | 23.4 ghanta |
| 1h | pullback | 7 din me <40% chala | 3R | 744 | 46% | +0.57 | 2.04 | +424 | 4/4 | 24.1 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | 3R | 714 | 45% | +0.57 | 2.03 | +406 | 4/4 | 23.4 ghanta |
| 1h | pullback | EMA50 trend ke saath | 3R | 762 | 45% | +0.55 | 1.99 | +422 | 4/4 | 23.5 ghanta |
| 1h | pullback | RSI candle trend ke saath | 3R | 769 | 45% | +0.55 | 1.99 | +425 | 4/4 | 23.5 ghanta |
| 1h | pullback | koi nahi | 3R | 774 | 45% | +0.55 | 1.99 | +428 | 4/4 | 23.4 ghanta |
| 1h | pullback | 7 din me <20% chala | agli ulti brick | 646 | 47% | +0.53 | 2.13 | +340 | 4/4 | 23.8 ghanta |
| 1h | pullback + 6EMA cross (live PB) | 7 din me <20% chala | 3R | 1082 | 43% | +0.47 | 1.82 | +510 | 4/4 | 29.0 ghanta |
| 1h | pullback | 7 din me <40% chala | agli ulti brick | 744 | 45% | +0.46 | 1.93 | +339 | 4/4 | 23.4 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | agli ulti brick | 714 | 45% | +0.45 | 1.89 | +319 | 4/4 | 22.9 ghanta |
| 1h | pullback | RSI renko trend ke saath | agli ulti brick | 750 | 45% | +0.45 | 1.90 | +334 | 4/4 | 22.9 ghanta |
| 1h | pullback | EMA50 trend ke saath | agli ulti brick | 762 | 44% | +0.43 | 1.87 | +329 | 4/4 | 22.9 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI renko trend ke saath | 3R | 1141 | 42% | +0.43 | 1.73 | +490 | 4/4 | 28.1 ghanta |
| 1h | pullback | RSI candle trend ke saath | agli ulti brick | 769 | 44% | +0.43 | 1.86 | +329 | 4/4 | 22.8 ghanta |
| 1h | pullback | koi nahi | agli ulti brick | 774 | 44% | +0.42 | 1.85 | +328 | 4/4 | 22.7 ghanta |
| 1h | pullback + 6EMA cross (live PB) | 7 din me <40% chala | 3R | 1162 | 41% | +0.42 | 1.70 | +485 | 4/4 | 28.3 ghanta |
| 1h | pullback + 6EMA cross (live PB) | EMA50 trend ke saath | 3R | 1163 | 41% | +0.41 | 1.70 | +482 | 4/4 | 28.1 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI candle trend ke saath | 3R | 1170 | 41% | +0.41 | 1.68 | +475 | 4/4 | 28.0 ghanta |
| 1h | pullback + 6EMA cross (live PB) | koi nahi | 3R | 1198 | 41% | +0.40 | 1.68 | +485 | 4/4 | 27.7 ghanta |

## 2. Filter ka asar (har setup, exit = agli ulti brick, 15m aur 1h): Avg R

| Setup | TF | koi nahi | RSI candle trend ke saath | RSI renko trend ke saath | RSI ovrbought/oversold nahi | RSI ulta zone (long<45, short>55) | EMA50 trend ke saath | Support/Resistance ke paas | FVG touch | S/R ya FVG | 7 din me <40% chala | 7 din me <20% chala | RSI 1h aur 1d dono 65 se kam (long) / 35 se zyada (short) | S/R + RSI nahi-extreme |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ulta (red,red,GREEN) | 15m | -0.13 (9274) | -0.12 (8779) | -0.12 (7827) | -0.12 (8809) | -0.15 (101) | -0.13 (8573) | -0.13 (5762) | -0.26 (1288) | -0.14 (6390) | -0.13 (9033) | -0.09 (7886) | -0.14 (5250) | -0.13 (5496) |
| ulta (red,red,GREEN) | 1h | +0.08 (2651) | +0.10 (2123) | +0.16 (1951) | +0.09 (2574) | +0.05 (254) | +0.11 (1998) | +0.10 (1930) | +0.06 (231) | +0.09 (2027) | +0.10 (2524) | +0.13 (2304) | +0.05 (1293) | +0.11 (1871) |
| pullback | 15m | +0.19 (5345) | +0.19 (5324) | +0.20 (5032) | +0.21 (4762) | - | +0.19 (5279) | +0.04 (1941) | +0.23 (649) | +0.10 (2356) | +0.19 (5234) | +0.25 (4581) | +0.16 (2205) | +0.05 (1777) |
| pullback | 1h | +0.42 (774) | +0.43 (769) | +0.45 (750) | +0.45 (714) | - | +0.43 (762) | +0.08 (262) | +0.02 (67) | +0.08 (308) | +0.46 (744) | +0.53 (646) | +0.33 (248) | +0.08 (250) |
| pullback + 6EMA cross (live PB) | 15m | -0.02 (7138) | -0.01 (7043) | -0.02 (6321) | -0.01 (6682) | - | -0.01 (6919) | -0.02 (3931) | -0.09 (887) | -0.03 (4381) | -0.02 (7015) | +0.03 (6212) | -0.02 (3770) | -0.02 (3695) |
| pullback + 6EMA cross (live PB) | 1h | +0.22 (1198) | +0.22 (1170) | +0.25 (1141) | +0.23 (1142) | - | +0.23 (1163) | +0.14 (672) | -0.07 (102) | +0.13 (724) | +0.23 (1162) | +0.27 (1082) | +0.23 (488) | +0.15 (629) |
| pehli ulti brick (live REV) | 15m | -0.20 (4885) | -0.19 (4424) | -0.19 (3892) | -0.20 (4701) | -0.17 (97) | -0.20 (4274) | -0.20 (3129) | -0.30 (726) | -0.20 (3488) | -0.19 (4715) | -0.17 (4096) | -0.21 (2897) | -0.20 (3024) |
| pehli ulti brick (live REV) | 1h | -0.01 (1852) | -0.02 (1353) | +0.04 (1224) | -0.01 (1812) | +0.06 (248) | -0.01 (1241) | +0.03 (1449) | +0.10 (170) | +0.02 (1522) | +0.01 (1746) | +0.04 (1579) | -0.08 (939) | +0.03 (1417) |

## 3. Live alert wale setup (PB / REV) ka sach, koi filter nahi

| TF | Setup | Exit | Trades | Win | Avg R | Profit factor | Hisse |
|---|---|---|---|---|---|---|---|
| 5m | pullback + 6EMA cross (live PB) | agli ulti brick | 16688 | 29% | -0.15 | 0.78 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 2R | 16688 | 34% | -0.19 | 0.77 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 3R | 16688 | 27% | -0.12 | 0.86 | 0/4 |
| 5m | pehli ulti brick (live REV) | agli ulti brick | 28456 | 28% | -0.21 | 0.69 | 0/4 |
| 5m | pehli ulti brick (live REV) | 2R | 28456 | 32% | -0.23 | 0.72 | 0/4 |
| 5m | pehli ulti brick (live REV) | 3R | 28456 | 25% | -0.20 | 0.78 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | agli ulti brick | 7138 | 32% | -0.02 | 0.97 | 2/4 |
| 15m | pullback + 6EMA cross (live PB) | 2R | 7138 | 35% | -0.06 | 0.92 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | 3R | 7138 | 28% | -0.02 | 0.98 | 1/4 |
| 15m | pehli ulti brick (live REV) | agli ulti brick | 4885 | 27% | -0.20 | 0.70 | 0/4 |
| 15m | pehli ulti brick (live REV) | 2R | 4885 | 31% | -0.19 | 0.75 | 0/4 |
| 15m | pehli ulti brick (live REV) | 3R | 4885 | 24% | -0.17 | 0.79 | 0/4 |
| 1h | pullback + 6EMA cross (live PB) | agli ulti brick | 1198 | 42% | +0.22 | 1.45 | 4/4 |
| 1h | pullback + 6EMA cross (live PB) | 2R | 1198 | 44% | +0.22 | 1.39 | 4/4 |
| 1h | pullback + 6EMA cross (live PB) | 3R | 1198 | 41% | +0.40 | 1.68 | 4/4 |
| 1h | pehli ulti brick (live REV) | agli ulti brick | 1852 | 37% | -0.01 | 0.98 | 2/4 |
| 1h | pehli ulti brick (live REV) | 2R | 1852 | 37% | -0.00 | 1.00 | 2/4 |
| 1h | pehli ulti brick (live REV) | 3R | 1852 | 33% | +0.03 | 1.04 | 2/4 |

## 4. Session ka asar: 1h · pullback · 7 din me <20% chala · exit 3R

| Session | Trades | Win | Avg R |
|---|---|---|---|
| Asia (00-08 UTC) | 251 | 55% | +0.97 |
| London (08-13 UTC) | 94 | 45% | +0.53 |
| NewYork (13-21 UTC) | 218 | 39% | +0.29 |
| Raat (21-24 UTC) | 83 | 53% | +0.76 |

## 5. Coin 7 din me trade ki disha me kitna chal chuka tha (1h pullback, exit 3R, koi filter nahi): avg R

| 7 din ka move | Trades | Win | Avg R | Profit factor |
|---|---|---|---|---|
| ulta (-ve) | 41 | 27% | -0.29 | 0.63 |
| 0 se 20% | 605 | 49% | +0.71 | 2.40 |
| 20 se 40% | 98 | 31% | +0.05 | 1.07 |
| 40 se 80% | 27 | 33% | +0.26 | 1.36 |

## 6. Rs1000 account, har trade me 20% kaptal, leverage = SL ke hisaab se (max 25x), ek saath max 5 trade, pure 30 din

| TF | Setup | Filter | Exit | Signals | Liye | Chhute | Rs1000 se bana | Max girawat | Sabse bada ek haar |
|---|---|---|---|---|---|---|---|---|---|
| 1h | pullback | 7 din me <20% chala | 3R | 646 | 67 | 579 | Rs 4 | -100% | -19% |
| 1h | pullback | RSI renko trend ke saath | 3R | 750 | 87 | 663 | Rs 16 | -100% | -19% |
| 1h | pullback | 7 din me <40% chala | 3R | 744 | 84 | 660 | Rs 8 | -100% | -19% |
| 1h | pullback | RSI ovrbought/oversold nahi | 3R | 714 | 80 | 634 | Rs 99 | -99% | -19% |
| 1h | pullback | EMA50 trend ke saath | 3R | 762 | 86 | 676 | Rs 26 | -100% | -19% |
| 1h | pullback | RSI candle trend ke saath | 3R | 769 | 86 | 683 | Rs 27 | -100% | -19% |
| 15m | pullback | koi nahi | agli ulti brick | 5345 | 92 | 5253 | Rs 4 | -100% | -19% |
| 1h | pullback + 6EMA cross (live PB) | koi nahi | 3R | 1198 | 64 | 1134 | Rs 2 | -100% | -19% |
| 1h | pullback + 6EMA cross (live PB) | 7 din me <40% chala | 3R | 1162 | 49 | 1113 | Rs 3 | -100% | -19% |

Leverage = min(25, 0.9 / SL%): liquidation SL se thoda door. SL ke baad slippage/gap me asli liquidation pehle ho sakta hai. Funding nahi joda. Signals bahut hain (~25 roz): pehle aaye hue liye gaye, baki chhute.
