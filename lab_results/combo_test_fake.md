# COMBO test - FAKE RANDOM DATA, code check only

- Coins: 24 (BTC/ETH nahi). Kharcha: brokerage 0.07% + slippage 0.08% har taraf. Funding nahi joda. Result R me: 1R = us trade ka SL wala risk. +2R = risk ka 2 guna kamaya.
- Trend rule: 5m/15m trade 1h Renko ke rang ke saath, 1h trade din ke trend (SMA20) ke saath. SL = aakhri ulti brick ka door wala sira.
- Data safai: 0 kharab candle. 5m me bricks chhote hote hain: SL 0.6%-6% wala filter bahut trades hata deta hai.
- Sirf price par test: news/narrative ka purana data nahi. Order block abhi nahi (LuxAlgo code aane ke baad).
- AGAH: 3 timeframe x 4 setup x 3 exit x 10 filter = 360 mel. Itne mel me upar wale kuch sirf kismat se dikhte hain, isliye '4 hisso me profit' wali shart zaroori hai.

## 1. Sabse achhe (kam se kam 150 trades, 4 me se 3+ hisso me profit), avg R ke hisaab se

| TF | Setup | Filter | Exit | Trades | Win | Avg R | Profit factor | Kul R | Hisse | Avg hold |
|---|---|---|---|---|---|---|---|---|---|---|
| 1h | ulta (red,red,GREEN) | koi nahi | 2R | 187 | 38% | +0.00 | 1.00 | +1 | 3/4 | 23.7 ghanta |
| 1h | ulta (red,red,GREEN) | RSI ovrbought/oversold nahi | 2R | 187 | 38% | +0.00 | 1.00 | +1 | 3/4 | 23.7 ghanta |

## 2. Filter ka asar (har setup, exit = agli ulti brick, 15m aur 1h): Avg R

| Setup | TF | koi nahi | RSI candle trend ke saath | RSI renko trend ke saath | RSI ovrbought/oversold nahi | RSI ulta zone (long<45, short>55) | EMA50 trend ke saath | Support/Resistance ke paas | FVG touch | S/R ya FVG | S/R + RSI nahi-extreme |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ulta (red,red,GREEN) | 15m | -0.18 (581) | -0.19 (564) | -0.21 (474) | -0.18 (581) | - | -0.17 (548) | -0.12 (367) | - | -0.13 (390) | -0.12 (367) |
| ulta (red,red,GREEN) | 1h | -0.09 (187) | -0.08 (164) | -0.13 (129) | -0.09 (187) | - | -0.11 (141) | -0.09 (129) | - | -0.07 (135) | -0.09 (129) |
| pullback | 15m | -0.26 (365) | -0.26 (365) | -0.25 (342) | -0.26 (364) | - | -0.26 (364) | -0.21 (122) | - | -0.26 (147) | -0.21 (122) |
| pullback | 1h | - | - | - | - | - | - | - | - | - | - |
| pullback + 6EMA cross (live PB) | 15m | -0.23 (526) | -0.23 (525) | -0.24 (456) | -0.23 (526) | - | -0.22 (519) | -0.18 (279) | - | -0.20 (311) | -0.18 (279) |
| pullback + 6EMA cross (live PB) | 1h | +0.02 (106) | +0.02 (106) | +0.00 (97) | +0.02 (106) | - | -0.01 (104) | - | - | - | - |
| pehli ulti brick (live REV) | 15m | -0.19 (287) | -0.22 (270) | -0.29 (216) | -0.19 (287) | - | -0.20 (256) | -0.15 (205) | - | -0.14 (211) | -0.15 (205) |
| pehli ulti brick (live REV) | 1h | -0.16 (129) | -0.16 (106) | -0.11 (80) | -0.16 (129) | - | -0.17 (88) | -0.16 (98) | - | -0.16 (101) | -0.16 (98) |

## 3. Live alert wale setup (PB / REV) ka sach, koi filter nahi

| TF | Setup | Exit | Trades | Win | Avg R | Profit factor | Hisse |
|---|---|---|---|---|---|---|---|
| 5m | pullback + 6EMA cross (live PB) | agli ulti brick | 1151 | 29% | -0.25 | 0.59 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 2R | 1151 | 30% | -0.27 | 0.67 | 0/4 |
| 5m | pullback + 6EMA cross (live PB) | 3R | 1151 | 21% | -0.32 | 0.65 | 0/4 |
| 5m | pehli ulti brick (live REV) | agli ulti brick | 1815 | 30% | -0.24 | 0.63 | 0/4 |
| 5m | pehli ulti brick (live REV) | 2R | 1815 | 31% | -0.24 | 0.70 | 0/4 |
| 5m | pehli ulti brick (live REV) | 3R | 1815 | 23% | -0.26 | 0.71 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | agli ulti brick | 526 | 29% | -0.23 | 0.61 | 0/4 |
| 15m | pullback + 6EMA cross (live PB) | 2R | 526 | 31% | -0.18 | 0.76 | 1/4 |
| 15m | pullback + 6EMA cross (live PB) | 3R | 526 | 23% | -0.22 | 0.74 | 0/4 |
| 15m | pehli ulti brick (live REV) | agli ulti brick | 287 | 31% | -0.19 | 0.66 | 1/4 |
| 15m | pehli ulti brick (live REV) | 2R | 287 | 30% | -0.20 | 0.74 | 0/4 |
| 15m | pehli ulti brick (live REV) | 3R | 287 | 23% | -0.23 | 0.73 | 0/4 |
| 1h | pullback + 6EMA cross (live PB) | agli ulti brick | 106 | 39% | +0.02 | 1.04 | 3/4 |
| 1h | pullback + 6EMA cross (live PB) | 2R | 106 | 43% | +0.16 | 1.27 | 3/4 |
| 1h | pullback + 6EMA cross (live PB) | 3R | 106 | 39% | +0.26 | 1.40 | 4/4 |
| 1h | pehli ulti brick (live REV) | agli ulti brick | 129 | 30% | -0.16 | 0.69 | 1/4 |
| 1h | pehli ulti brick (live REV) | 2R | 129 | 35% | -0.07 | 0.90 | 2/4 |
| 1h | pehli ulti brick (live REV) | 3R | 129 | 30% | -0.04 | 0.94 | 2/4 |

## 4. Session ka asar: 1h · ulta (red,red,GREEN) · koi nahi · exit 2R

| Session | Trades | Win | Avg R |
|---|---|---|---|
| Asia (00-08 UTC) | 52 | 48% | +0.31 |
| London (08-13 UTC) | 37 | 24% | -0.41 |
| NewYork (13-21 UTC) | 59 | 42% | +0.17 |
| Raat (21-24 UTC) | 39 | 31% | -0.28 |
