# RENKO TEST (pichhle 30 din, asli CoinDCX candles)

- Coins: 503 (BTC/ETH nahi). Har trade = Rs 1000 margin x 5 = Rs 5000 position. Fee 0.059% + slippage 0.10% har taraf, funding shamil, nuksan margin se zyada nahi.
- Data safai: 255 kharab candle (5 minute me 25% se zyada range) seedhi kar di.
- SL = aakhri ulti brick ke neeche. News / narrative ka purana data nahi hai, isliye ye test sirf price + volume par hai.
- Rs ke aankde = us setup ke SAARE signals ka jod (hazaaron coins/trades), ek account ka nahi. Account ka hisaab neeche alag hai.

## 1. Kitna move pakda (har signal, koi filter nahi)

| Setup | Trades | Avg best move | Win | Avg net per trade |
|---|---|---|---|---|
| 15m reversal brick 1x | 28667 | 2.8% | 27% | -0.44% |
| 15m pullback brick 1x | 7538 | 3.6% | 35% | +0.23% |
| 15m reversal brick 2x | 9985 | 4.9% | 34% | -0.07% |
| 15m pullback brick 2x | 2619 | 5.6% | 35% | +0.53% |
| 1h reversal brick 1x | 5864 | 5.7% | 35% | +0.00% |
| 1h pullback brick 1x | 1323 | 6.8% | 39% | +0.99% |
| 1h reversal brick 2x | 677 | 5.8% | 29% | -0.58% |
| 1h pullback brick 2x | 218 | 8.6% | 50% | +2.49% |

Avg best move = trade me SL tak jaane se pehle price ne kitna favour me chala (average).

## 2. Kaun si setup chaaron hisson me chali

Total 72 setups jaanchi. Teen hisson me profit (A pehle 15 din, A baad ke 15 din, B naye coins baad ke 15 din): **9**. Chautha hissa B pehle 15 din (coins aur samay dono pehle kabhi nahi dekhe) asli imtihaan hai.

| # | Setup | A pehle 15 din | A baad 15 din | B baad 15 din | B pehle 15 din (nayi) |
|---|---|---|---|---|---|
| 1 | 15m · brick 2x · pullback · exit agli ulti brick | +16,821 (667) | +17,931 (641) | +20,244 (605) | +14,649 (706) |
| 2 | 1h · brick 1x · pullback · exit agli ulti brick · 1-din trend rule | +20,327 (236) | +21,238 (180) | +15,263 (166) | +26,296 (243) |
| 3 | 1h · brick 1x · pullback · exit agli ulti brick | +10,738 (362) | +25,503 (319) | +10,714 (279) | +18,760 (363) |
| 4 | 1h · brick 1x · pullback · exit 2x risk · 1-din trend rule | +25,244 (236) | +9,282 (180) | +4,123 (166) | +32,011 (243) |
| 5 | 1h · brick 1x · pullback · exit agli ulti brick · volume/pin filter · 1-din trend rule | +6,888 (98) | +7,904 (55) | +3,811 (48) | +9,391 (99) |
| 6 | 15m · brick 2x · pullback · exit agli ulti brick · volume/pin filter | +16,378 (388) | +3,789 (287) | +7,970 (282) | +12,728 (386) |
| 7 | 15m · brick 1x · pullback · exit 2x risk | +3,357 (2055) | +3,385 (1720) | +19,821 (1750) | -5,805 (2013) |
| 8 | 15m · brick 2x · reversal · exit 2x risk · volume/pin filter | +8,703 (1011) | +2,480 (1132) | +16,156 (1046) | +1,335 (1112) |

Cell = Rs (trades). Group A/B = coins ki aadhi-aadhi list.

## 3. Rs 1000 ka account (5x), pure 30 din, saare coins

| Setup | Trades | Sab Rs1000 ek trade me | Rs200 har trade me (max 5 saath) |
|---|---|---|---|
| 15m · brick 2x · pullback · exit agli ulti brick | 2619 | Rs 6 | Rs 181 (63 liye, 2556 chhute) |
| 1h · brick 1x · pullback · exit agli ulti brick · 1-din trend rule | 825 | Rs 59 | Rs 267 (63 liye, 762 chhute) |
| 1h · brick 1x · pullback · exit agli ulti brick | 1323 | Rs 28 | Rs 407 (53 liye, 1270 chhute) |

Dhyan: setup 30 din dekhkar chuni gayi hai, isliye ye aankde zyada achhe dikhte hain. Sach ki parakh table 2 ka aakhri column hai.
