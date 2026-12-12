# COMBO test: Renko setup + RSI / S-R / FVG / EMA (pichhle 30 din, asli CoinDCX candles)

- Coins: 503 (BTC/ETH nahi). Kharcha: brokerage 0.07% + slippage 0.08% har taraf. Funding nahi joda. Result R me: 1R = us trade ka SL wala risk. +2R = risk ka 2 guna kamaya.
- Trend rule: 5m/15m trade 1h Renko ke rang ke saath, 1h trade din ke trend (SMA20) ke saath. SL = aakhri ulti brick ka door wala sira.
- Data safai: 261 kharab candle. 5m me bricks chhote hote hain: SL 0.6%-6% wala filter bahut trades hata deta hai.
- Sirf price par test: news/narrative ka purana data nahi. Order block abhi nahi (LuxAlgo code aane ke baad).
- AGAH: 3 timeframe x 4 setup x 3 exit x 10 filter = 360 mel. Itne mel me upar wale kuch sirf kismat se dikhte hain, isliye '4 hisso me profit' wali shart zaroori hai.

## 1. Sabse achhe (kam se kam 150 trades, 4 me se 3+ hisso me profit), avg R ke hisaab se

| TF | Setup | Filter | Exit | Trades | Win | Avg R | Profit factor | Kul R | Hisse | Avg hold |
|---|---|---|---|---|---|---|---|---|---|---|
| 1h | pullback | RSI renko trend ke saath | 3R | 750 | 45% | +0.57 | 2.03 | +427 | 4/4 | 23.4 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | 3R | 714 | 45% | +0.57 | 2.02 | +404 | 4/4 | 23.4 ghanta |
| 1h | pullback | EMA50 trend ke saath | 3R | 762 | 45% | +0.55 | 1.99 | +420 | 4/4 | 23.5 ghanta |
| 1h | pullback | RSI candle trend ke saath | 3R | 769 | 45% | +0.55 | 1.99 | +423 | 4/4 | 23.5 ghanta |
| 1h | pullback | koi nahi | 3R | 774 | 45% | +0.55 | 1.99 | +426 | 4/4 | 23.4 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | agli ulti brick | 714 | 44% | +0.45 | 1.89 | +318 | 4/4 | 22.9 ghanta |
| 1h | pullback | RSI renko trend ke saath | agli ulti brick | 750 | 44% | +0.44 | 1.90 | +333 | 4/4 | 22.9 ghanta |
| 1h | pullback | EMA50 trend ke saath | agli ulti brick | 762 | 44% | +0.43 | 1.86 | +327 | 4/4 | 22.8 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI renko trend ke saath | 3R | 1141 | 42% | +0.43 | 1.73 | +490 | 4/4 | 28.1 ghanta |
| 1h | pullback | RSI candle trend ke saath | agli ulti brick | 769 | 44% | +0.43 | 1.85 | +328 | 4/4 | 22.8 ghanta |
| 1h | pullback | koi nahi | agli ulti brick | 774 | 44% | +0.42 | 1.85 | +327 | 4/4 | 22.7 ghanta |
| 1h | pullback + 6EMA cross (live PB) | EMA50 trend ke saath | 3R | 1163 | 41% | +0.41 | 1.70 | +482 | 4/4 | 28.1 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI candle trend ke saath | 3R | 1170 | 41% | +0.41 | 1.68 | +475 | 4/4 | 27.9 ghanta |
| 1h | pullback + 6EMA cross (live PB) | koi nahi | 3R | 1198 | 41% | +0.40 | 1.68 | +485 | 4/4 | 27.6 ghanta |
| 1h | pullback + 6EMA cross (live PB) | RSI ovrbought/oversold nahi | 3R | 1142 | 41% | +0.40 | 1.66 | +456 | 4/4 | 26.7 ghanta |
| 1h | pullback + 6EMA cross (live PB) | Support/Resistance ke paas | 3R | 672 | 42% | +0.39 | 1.68 | +263 | 4/4 | 33.3 ghanta |
| 1h | pullback + 6EMA cross (live PB) | S/R + RSI nahi-extreme | 3R | 629 | 41% | +0.38 | 1.65 | +239 | 4/4 | 32.0 ghanta |
| 1h | pullback + 6EMA cross (live PB) | S/R ya FVG | 3R | 724 | 40% | +0.35 | 1.59 | +255 | 4/4 | 31.9 ghanta |
| 1h | pullback | RSI ovrbought/oversold nahi | 2R | 714 | 47% | +0.33 | 1.62 | +236 | 4/4 | 18.8 ghanta |
| 1h | pullback | RSI renko trend ke saath | 2R | 750 | 47% | +0.33 | 1.62 | +247 | 4/4 | 18.9 ghanta |

## 2. Filter ka asar (har setup, exit = agli ulti brick, 15m aur 1h): Avg R

| Setup | TF | koi nahi | RSI candle trend ke saath | RSI renko trend ke saath | RSI ovrbought/oversold nahi | RSI ulta zone (long<45, short>55) | EMA50 trend ke saath | Support/Resistance ke paas | FVG touch | S/R ya FVG | S/R + RSI nahi-extreme |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ulta (red,red,GREEN) | 15m | -0.15 (9199) | -0.14 (8688) | -0.15 (7713) | -0.14 (8731) | -0.09 (117) | -0.14 (8480) | -0.12 (5733) | -0.26 (1293) | -0.14 (6359) | -0.12 (5463) |
| ulta (red,red,GREEN) | 1h | +0.08 (2649) | +0.10 (2121) | +0.16 (1950) | +0.09 (2573) | +0.04 (254) | +0.11 (1996) | +0.10 (1929) | +0.05 (231) | +0.09 (2026) | +0.11 (1870) |
| pullback | 15m | +0.15 (5435) | +0.15 (5419) | +0.16 (5167) | +0.19 (4840) | - | +0.15 (5375) | +0.02 (2003) | +0.04 (623) | +0.04 (2411) | +0.03 (1821) |
| pullback | 1h | +0.42 (774) | +0.43 (769) | +0.44 (750) | +0.45 (714) | - | +0.43 (762) | +0.08 (262) | +0.02 (67) | +0.08 (308) | +0.07 (250) |
| pullback + 6EMA cross (live PB) | 15m | -0.05 (7065) | -0.05 (6971) | -0.06 (6270) | -0.04 (6600) | - | -0.05 (6852) | -0.02 (3874) | -0.17 (910) | -0.05 (4339) | -0.02 (3622) |
| pullback + 6EMA cross (live PB) | 1h | +0.22 (1198) | +0.22 (1170) | +0.25 (1141) | +0.23 (1142) | - | +0.23 (1163) | +0.14 (672) | -0.07 (102) | +0.13 (724) | +0.15 (629) |
| pehli ulti brick (live REV) | 15m | -0.18 (4782) | -0.18 (4315) | -0.20 (3765) | -0.18 (4610) | -0.06 (110) | -0.19 (4165) | -0.16 (3062) | -0.30 (697) | -0.18 (3414) | -0.16 (2962) |
| pehli ulti brick (live REV) | 1h | -0.01 (1850) | -0.02 (1351) | +0.04 (1223) | -0.01 (1811) | +0.05 (248) | -0.01 (1239) | +0.03 (1448) | +0.09 (170) | +0.02 (1521) | +0.03 (1416) |

## 3. Live alert wale setup (PB / REV) ka sach, koi filter nahi

| TF | Setup | Exit | Trades | Win | Avg R | Profit factor | Hisse |
|---|---|---|---|---|---|---|---|
| 5m | pullback + 6EMA cross (live PB) | agli ulti brick | 16706 | 28% | -0.15 | 0.77 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 2R | 16706 | 33% | -0.19 | 0.76 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 3R | 16706 | 27% | -0.12 | 0.87 | 0/4 |
| 5m | pehli ulti brick (live REV) | agli ulti brick | 28408 | 28% | -0.21 | 0.68 | 0/4 |
| 5m | pehli ulti brick (live REV) | 2R | 28408 | 32% | -0.24 | 0.71 | 0/4 |
| 5m | pehli ulti brick (live REV) | 3R | 28408 | 25% | -0.21 | 0.76 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | agli ulti brick | 7065 | 31% | -0.05 | 0.92 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | 2R | 7065 | 35% | -0.06 | 0.91 | 1/4 |
| 15m | pullback + 6EMA cross (live PB) | 3R | 7065 | 28% | -0.05 | 0.94 | 0/4 |
| 15m | pehli ulti brick (live REV) | agli ulti brick | 4782 | 27% | -0.18 | 0.72 | 0/4 |
| 15m | pehli ulti brick (live REV) | 2R | 4782 | 32% | -0.17 | 0.77 | 0/4 |
| 15m | pehli ulti brick (live REV) | 3R | 4782 | 24% | -0.18 | 0.78 | 0/4 |
| 1h | pullback + 6EMA cross (live PB) | agli ulti brick | 1198 | 42% | +0.22 | 1.44 | 4/4 |
| 1h | pullback + 6EMA cross (live PB) | 2R | 1198 | 44% | +0.22 | 1.38 | 4/4 |
| 1h | pullback + 6EMA cross (live PB) | 3R | 1198 | 41% | +0.40 | 1.68 | 4/4 |
| 1h | pehli ulti brick (live REV) | agli ulti brick | 1850 | 37% | -0.01 | 0.97 | 2/4 |
| 1h | pehli ulti brick (live REV) | 2R | 1850 | 37% | -0.00 | 1.00 | 2/4 |
| 1h | pehli ulti brick (live REV) | 3R | 1850 | 33% | +0.03 | 1.04 | 2/4 |

## 4. Session ka asar: 1h · pullback · RSI renko trend ke saath · exit 3R

| Session | Trades | Win | Avg R |
|---|---|---|---|
| Asia (00-08 UTC) | 275 | 53% | +0.89 |
| London (08-13 UTC) | 128 | 39% | +0.36 |
| NewYork (13-21 UTC) | 261 | 36% | +0.23 |
| Raat (21-24 UTC) | 86 | 56% | +0.89 |
