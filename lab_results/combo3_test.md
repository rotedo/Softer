# COMBO v3: Renko setup + RSI / S-R / FVG / EMA (pichhle 30 din, asli CoinDCX candles)

- Coins: 503 (BTC/ETH nahi). Kharcha: brokerage 0.07% + slippage 0.08% har taraf. Funding nahi joda. Result R me: 1R = us trade ka SL wala risk. +2R = risk ka 2 guna kamaya.
- Trend rule: 5m/15m trade 1h Renko ke rang ke saath, 1h trade din ke trend (SMA20) ke saath. SL = aakhri ulti brick ka door wala sira.
- Data safai: 261 kharab candle. 5m me bricks chhote hote hain: SL 0.6%-6% wala filter bahut trades hata deta hai.
- Sirf price par test: news/narrative ka purana data nahi. Order block abhi nahi (LuxAlgo code aane ke baad).
- AGAH: 3 timeframe x 4 setup x 3 exit x 10 filter = 360 mel. Itne mel me upar wale kuch sirf kismat se dikhte hain, isliye '4 hisso me profit' wali shart zaroori hai.

## 1. Sabse achhe (kam se kam 150 trades, 4 me se 3+ hisso me profit), avg R ke hisaab se

| TF | Setup | Filter | Exit | Trades | Win | Avg R | Profit factor | Kul R | Hisse | Avg hold |
|---|---|---|---|---|---|---|---|---|---|---|
| 1h | pullback | 7 din me <20% chala | 3R | 642 | 51% | +0.74 | 2.49 | +477 | 4/4 | 25.4 ghanta |
| 1h | pullback | 7 din me <20% chala | agli ulti brick | 642 | 52% | +0.66 | 2.54 | +423 | 4/4 | 24.9 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | 3R | 709 | 48% | +0.66 | 2.25 | +465 | 4/4 | 24.2 ghanta |
| 1h | pullback | 7 din me <40% chala | 3R | 750 | 47% | +0.61 | 2.14 | +459 | 4/4 | 24.7 ghanta |
| 1h | pullback | RSI candle trend ke saath | 3R | 767 | 46% | +0.59 | 2.08 | +452 | 4/4 | 24.3 ghanta |
| 1h | pullback | RSI renko trend ke saath | 3R | 751 | 46% | +0.59 | 2.08 | +442 | 4/4 | 24.4 ghanta |
| 1h | pullback | EMA50 trend ke saath | 3R | 762 | 46% | +0.59 | 2.08 | +447 | 4/4 | 24.3 ghanta |
| 1h | pullback | koi nahi | 3R | 773 | 46% | +0.59 | 2.08 | +453 | 4/4 | 24.2 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | agli ulti brick | 709 | 48% | +0.55 | 2.18 | +389 | 4/4 | 24.1 ghanta |
| 1h | pullback | 7 din me <40% chala | agli ulti brick | 750 | 48% | +0.55 | 2.19 | +411 | 4/4 | 24.1 ghanta |
| 1h | pullback | koi nahi | agli ulti brick | 773 | 47% | +0.51 | 2.07 | +392 | 4/4 | 23.5 ghanta |
| 1h | pullback | RSI candle trend ke saath | agli ulti brick | 767 | 47% | +0.51 | 2.07 | +389 | 4/4 | 23.6 ghanta |
| 1h | pullback | RSI renko trend ke saath | agli ulti brick | 751 | 47% | +0.50 | 2.06 | +376 | 4/4 | 23.7 ghanta |
| 1h | pullback + 6EMA cross (live PB) | 7 din me <20% chala | 3R | 1080 | 44% | +0.50 | 1.88 | +536 | 4/4 | 30.3 ghanta |
| 1h | pullback | EMA50 trend ke saath | agli ulti brick | 762 | 47% | +0.49 | 2.05 | +377 | 4/4 | 23.6 ghanta |
| 1h | pullback | 7 din me <20% chala | 2R | 642 | 52% | +0.46 | 1.96 | +298 | 4/4 | 19.6 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI renko trend ke saath | 3R | 1166 | 42% | +0.45 | 1.78 | +524 | 4/4 | 29.2 ghanta |
| 1h | pullback + 6EMA cross (live PB) | 7 din me <40% chala | 3R | 1174 | 42% | +0.44 | 1.77 | +522 | 4/4 | 29.5 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI ovrbought/oversold nahi | 3R | 1148 | 42% | +0.44 | 1.75 | +506 | 4/4 | 27.8 ghanta |
| 1h | pullback + 6EMA cross (live PB) | Support/Resistance ke paas | 3R | 686 | 43% | +0.43 | 1.77 | +295 | 4/4 | 34.9 ghanta |

## 2. Filter ka asar (har setup, exit = agli ulti brick, 15m aur 1h): Avg R

| Setup | TF | koi nahi | RSI candle trend ke saath | RSI renko trend ke saath | RSI ovrbought/oversold nahi | RSI ulta zone (long<45, short>55) | EMA50 trend ke saath | Support/Resistance ke paas | FVG touch | S/R ya FVG | 7 din me <40% chala | 7 din me <20% chala | RSI 1h aur 1d dono 65 se kam (long) / 35 se zyada (short) | S/R + RSI nahi-extreme |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ulta (red,red,GREEN) | 15m | -0.14 (9229) | -0.14 (8736) | -0.13 (7770) | -0.13 (8764) | -0.17 (104) | -0.14 (8548) | -0.13 (5768) | -0.27 (1295) | -0.14 (6390) | -0.14 (8981) | -0.10 (7818) | -0.16 (5196) | -0.12 (5497) |
| ulta (red,red,GREEN) | 1h | +0.06 (2647) | +0.09 (2091) | +0.14 (1936) | +0.07 (2562) | +0.01 (261) | +0.11 (1979) | +0.09 (1953) | +0.06 (247) | +0.08 (2055) | +0.09 (2517) | +0.12 (2296) | +0.01 (1296) | +0.10 (1891) |
| pullback | 15m | +0.17 (5293) | +0.17 (5277) | +0.18 (5032) | +0.20 (4735) | - | +0.17 (5223) | -0.01 (1974) | +0.19 (607) | +0.06 (2377) | +0.18 (5196) | +0.24 (4539) | +0.13 (2173) | -0.01 (1803) |
| pullback | 1h | +0.51 (773) | +0.51 (767) | +0.50 (751) | +0.55 (709) | - | +0.49 (762) | +0.29 (249) | - | +0.24 (288) | +0.55 (750) | +0.66 (642) | +0.43 (261) | +0.27 (237) |
| pullback + 6EMA cross (live PB) | 15m | -0.06 (7094) | -0.06 (7001) | -0.04 (6278) | -0.04 (6632) | - | -0.06 (6881) | -0.06 (3908) | -0.19 (877) | -0.07 (4373) | -0.05 (6955) | -0.00 (6136) | -0.07 (3756) | -0.06 (3649) |
| pullback + 6EMA cross (live PB) | 1h | +0.24 (1215) | +0.24 (1193) | +0.26 (1166) | +0.25 (1148) | - | +0.25 (1182) | +0.16 (686) | -0.07 (107) | +0.15 (741) | +0.26 (1174) | +0.30 (1080) | +0.24 (499) | +0.16 (641) |
| pehli ulti brick (live REV) | 15m | -0.18 (4827) | -0.18 (4370) | -0.17 (3823) | -0.19 (4647) | -0.29 (97) | -0.18 (4238) | -0.17 (3107) | -0.32 (722) | -0.18 (3468) | -0.18 (4670) | -0.15 (4056) | -0.20 (2847) | -0.17 (3004) |
| pehli ulti brick (live REV) | 1h | -0.03 (1874) | -0.03 (1341) | +0.02 (1227) | -0.02 (1832) | +0.03 (255) | -0.01 (1243) | +0.02 (1466) | -0.01 (183) | +0.01 (1541) | -0.00 (1768) | +0.04 (1596) | -0.08 (956) | +0.02 (1434) |

## 3. Live alert wale setup (PB / REV) ka sach, koi filter nahi

| TF | Setup | Exit | Trades | Win | Avg R | Profit factor | Hisse |
|---|---|---|---|---|---|---|---|
| 5m | pullback + 6EMA cross (live PB) | agli ulti brick | 16854 | 29% | -0.16 | 0.76 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 2R | 16854 | 33% | -0.19 | 0.76 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 3R | 16854 | 27% | -0.12 | 0.87 | 0/4 |
| 5m | pehli ulti brick (live REV) | agli ulti brick | 28486 | 29% | -0.21 | 0.68 | 0/4 |
| 5m | pehli ulti brick (live REV) | 2R | 28486 | 32% | -0.24 | 0.71 | 0/4 |
| 5m | pehli ulti brick (live REV) | 3R | 28486 | 25% | -0.21 | 0.77 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | agli ulti brick | 7094 | 31% | -0.06 | 0.91 | 1/4 |
| 15m | pullback + 6EMA cross (live PB) | 2R | 7094 | 34% | -0.09 | 0.87 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | 3R | 7094 | 27% | -0.05 | 0.94 | 0/4 |
| 15m | pehli ulti brick (live REV) | agli ulti brick | 4827 | 28% | -0.18 | 0.72 | 0/4 |
| 15m | pehli ulti brick (live REV) | 2R | 4827 | 31% | -0.19 | 0.75 | 0/4 |
| 15m | pehli ulti brick (live REV) | 3R | 4827 | 24% | -0.17 | 0.80 | 0/4 |
| 1h | pullback + 6EMA cross (live PB) | agli ulti brick | 1215 | 42% | +0.24 | 1.48 | 4/4 |
| 1h | pullback + 6EMA cross (live PB) | 2R | 1215 | 44% | +0.23 | 1.41 | 4/4 |
| 1h | pullback + 6EMA cross (live PB) | 3R | 1215 | 42% | +0.43 | 1.73 | 4/4 |
| 1h | pehli ulti brick (live REV) | agli ulti brick | 1874 | 37% | -0.03 | 0.95 | 1/4 |
| 1h | pehli ulti brick (live REV) | 2R | 1874 | 38% | +0.01 | 1.01 | 2/4 |
| 1h | pehli ulti brick (live REV) | 3R | 1874 | 33% | -0.01 | 0.99 | 2/4 |

## 4. Session ka asar: 1h · pullback · 7 din me <20% chala · exit 3R

| Session | Trades | Win | Avg R |
|---|---|---|---|
| Asia (00-08 UTC) | 252 | 54% | +0.87 |
| London (08-13 UTC) | 85 | 53% | +0.80 |
| NewYork (13-21 UTC) | 219 | 42% | +0.41 |
| Raat (21-24 UTC) | 86 | 62% | +1.17 |

## 5. Coin 7 din me trade ki disha me kitna chal chuka tha (1h pullback, exit 3R, koi filter nahi): avg R

| 7 din ka move | Trades | Win | Avg R | Profit factor |
|---|---|---|---|---|
| ulta (-ve) | 46 | 26% | -0.23 | 0.68 |
| 0 se 20% | 596 | 53% | +0.82 | 2.70 |
| 20 se 40% | 108 | 25% | -0.17 | 0.77 |
| 40 se 80% | 20 | 25% | -0.13 | 0.84 |

## 6. Rs1000 account, har trade me 20% kaptal, leverage = SL ke hisaab se (max 25x), ek saath max 5 trade, pure 30 din

| TF | Setup | Filter | Exit | Signals | Liye | Chhute | Rs1000 se bana | Max girawat | Sabse bada ek haar |
|---|---|---|---|---|---|---|---|---|---|
| 1h | pullback | 7 din me <20% chala | 3R | 642 | 77 | 565 | Rs 6 | -100% | -19% |
| 1h | pullback | 7 din me <20% chala | agli ulti brick | 642 | 99 | 543 | Rs 202 | -98% | -19% |
| 1h | pullback | RSI ovrbought/oversold nahi | 3R | 709 | 94 | 615 | Rs 29 | -100% | -19% |
| 1h | pullback | 7 din me <40% chala | 3R | 750 | 86 | 664 | Rs 63 | -99% | -19% |
| 1h | pullback | RSI candle trend ke saath | 3R | 767 | 92 | 675 | Rs 71 | -99% | -19% |
| 1h | pullback | RSI renko trend ke saath | 3R | 751 | 91 | 660 | Rs 57 | -100% | -19% |
| 15m | pullback | koi nahi | agli ulti brick | 5293 | 118 | 5175 | Rs 5 | -100% | -19% |
| 1h | pullback + 6EMA cross (live PB) | koi nahi | 3R | 1215 | 81 | 1134 | Rs 3 | -100% | -19% |
| 1h | pullback + 6EMA cross (live PB) | 7 din me <40% chala | 3R | 1174 | 88 | 1086 | Rs 30 | -99% | -19% |

Leverage = min(25, 0.9 / SL%): liquidation SL se thoda door. SL ke baad slippage/gap me asli liquidation pehle ho sakta hai. Funding nahi joda. Signals bahut hain (~25 roz): pehle aaye hue liye gaye, baki chhute.

## 7. Kam size: Rs1000 account, leverage = min(max, 0.9/SL%), pure 30 din

| Setup | Margin har trade me | Ek saath max | Leverage max | Liye | Rs1000 se bana | Max girawat |
|---|---|---|---|---|---|---|
| 1h pullback · 7 din me <20% chala · 3R | 20% | 5 | 25x | 77 | Rs 6 | -100% |
| 1h pullback · 7 din me <20% chala · 3R | 10% | 5 | 25x | 112 | Rs 201 | -92% |
| 1h pullback · 7 din me <20% chala · 3R | 5% | 5 | 25x | 112 | Rs 649 | -64% |
| 1h pullback · 7 din me <20% chala · 3R | 5% | 3 | 25x | 67 | Rs 1,275 | -40% |
| 1h pullback · 7 din me <20% chala · 3R | 10% | 3 | 10x | 67 | Rs 1,179 | -39% |
| 1h pullback · 7 din me <20% chala · 3R | 5% | 5 | 10x | 112 | Rs 883 | -37% |
| 1h pullback · 7 din me <20% chala · 3R | 2% | 5 | 25x | 112 | Rs 920 | -32% |
| 1h pullback · koi nahi · 3R | 20% | 5 | 25x | 92 | Rs 71 | -99% |
| 1h pullback · koi nahi · 3R | 10% | 5 | 25x | 130 | Rs 167 | -97% |
| 1h pullback · koi nahi · 3R | 5% | 5 | 25x | 130 | Rs 619 | -77% |
| 1h pullback · koi nahi · 3R | 5% | 3 | 25x | 80 | Rs 1,449 | -58% |
| 1h pullback · koi nahi · 3R | 10% | 3 | 10x | 80 | Rs 1,402 | -54% |
| 1h pullback · koi nahi · 3R | 5% | 5 | 10x | 130 | Rs 849 | -51% |
| 1h pullback · koi nahi · 3R | 2% | 5 | 25x | 130 | Rs 918 | -43% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 20% | 5 | 25x | 37 | Rs 5 | -100% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 10% | 5 | 25x | 120 | Rs 385 | -87% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 5% | 5 | 25x | 120 | Rs 970 | -52% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 5% | 3 | 25x | 73 | Rs 1,844 | -35% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 10% | 3 | 10x | 73 | Rs 1,766 | -34% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 5% | 5 | 10x | 120 | Rs 1,133 | -28% |
| 1h pullback + 6EMA cross (live PB) · 7 din me <20% chala · 3R | 2% | 5 | 25x | 120 | Rs 1,115 | -25% |
