# 4. 10% target setup (Long aur Short), Rs 400 margin, 10x

Test: 240 trigger+time+side jodi | 4,320 filter setups x 6 SL/trail = 25,920 combinations | judge ho sake: 4164
Target hit par lagbhag +Rs 385, SL 3% par lagbhag -Rs 135 (fee + slippage ke saath). 10x isolated me liquidation ~9.5% ulta chalne par, SL usse pehle hai.

- Bina indicator random LONG (SL 3%): 10% target 9% baar, har trade Rs -61
- LONG: pehle 20 din me profit wale setups 145, unme se aakhri 10 din me bhi profit 12

## Top LONG setups

| Setup | Trades | 10% target laga | Net Rs | Pehle 20 din Rs/trade | Aakhri 10 din Rs/trade |
|---|---|---|---|---|---|
| candle_jump10pct 5m, vol 3x, 24h range 0%+, liq $5M, SL 4%, target 10%, trail nahi | 101 | 33% | +1,432 | +21 | +4 (39) |
| heikin3 4h, vol 3x, 24h range 15%+, liq $1M, SL 3%, target 10%, trail nahi | 89 | 29% | +2,289 | +18 | +44 (27) |
| ema9_21_cross 1h, vol 5x, 24h range 15%+, liq $5M, SL 3%, target 10%, trail nahi | 71 | 27% | +733 | +1 | +22 (31) |

- Bina indicator random SHORT (SL 3%): 10% target 23% baar, har trade Rs +40
- SHORT: pehle 20 din me profit wale setups 1018, unme se aakhri 10 din me bhi profit 276

## Top SHORT setups

| Setup | Trades | 10% target laga | Net Rs | Pehle 20 din Rs/trade | Aakhri 10 din Rs/trade |
|---|---|---|---|---|---|
| quiet_base_break 4h, vol 0x, 24h range 0%+, liq $1M, SL 3%, target 10%, trail nahi | 83 | 17% | +7,360 | +108 | +39 (23) |
| sma9_cross 4h, vol 0x, 24h range 0%+, liq $1M, SL 4%, target 10%, trail nahi | 5274 | 29% | +323,585 | +85 | +13 (1724) |
| ema9_21_cross 1h, vol 0x, 24h range 0%+, liq $1M, SL 4%, target 10%, trail nahi | 5012 | 29% | +323,086 | +84 | +24 (1624) |
| supertrend_flip 1h, vol 0x, 24h range 0%+, liq $1M, SL 4%, target 10%, trail nahi | 3223 | 27% | +196,872 | +84 | +19 (1149) |
| linebreak_reversal_up 5m, vol 0x, 24h range 0%+, liq $1M, SL 4%, target 10%, trail nahi | 11576 | 27% | +633,377 | +72 | +19 (3786) |
| macd_hist_up 5m, vol 0x, 24h range 0%+, liq $1M, SL 4%, target 10%, trail nahi | 12424 | 27% | +646,200 | +69 | +17 (4101) |

Note: 'pass' setups aakhri 10 din dekh kar chhante gaye hain, isliye aage ka result isse kamzor hone ki sambhavna hai.

## Run ke waqt ke setup (pichle 3 ghante, 04-Dec 02:20 PM IST tak)

| Signal time | Coin | Side | Entry | Stop loss | Target | Setup | Naya data |
|---|---|---|---|---|---|---|---|
| 04-Dec 11:30 AM | ACT | LONG | 0.007099 | 0.00688603 | 0.0078089 | ema9_21_cross 1h | pass |
| 04-Dec 12:30 PM | PORTAL | LONG | 0.01354 | 0.0131338 | 0.014894 | ema9_21_cross 1h | pass |
| 04-Dec 01:30 PM | COPPER | SHORT | 5.511 | 5.67633 | 4.9599 | quiet_base_break 4h | pass |
| 04-Dec 01:30 PM | AIO | SHORT | 0.02657 | 0.0276328 | 0.023913 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | APT | SHORT | 0.3702 | 0.385008 | 0.33318 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | ARB | SHORT | 0.11659 | 0.121254 | 0.104931 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | ARIA | SHORT | 0.20321 | 0.211338 | 0.182889 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | ARK | SHORT | 0.1162 | 0.120848 | 0.10458 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | BLUR | SHORT | 0.0038 | 0.003952 | 0.00342 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | CKB | SHORT | 0.0008703 | 0.000905112 | 0.00078327 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | CROSS | SHORT | 0.12893 | 0.134087 | 0.116037 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | FHE | SHORT | 0.01841 | 0.0191464 | 0.016569 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | GRIFFAIN | SHORT | 0.00941 | 0.0097864 | 0.008469 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | METIS | SHORT | 2.002 | 2.08208 | 1.8018 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | POPCAT | SHORT | 0.02757 | 0.0286728 | 0.024813 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | Q | SHORT | 0.02359 | 0.0245336 | 0.021231 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | SIGN | SHORT | 0.008595 | 0.0089388 | 0.0077355 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | SUI | SHORT | 0.6341 | 0.659464 | 0.57069 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | TAKE | SHORT | 0.05865 | 0.060996 | 0.052785 | sma9_cross 4h | pass |
| 04-Dec 01:30 PM | TRUTH | SHORT | 0.014209 | 0.0147774 | 0.0127881 | sma9_cross 4h | pass |
| 04-Dec 11:30 AM | ACU | SHORT | 0.1084 | 0.112736 | 0.09756 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | CETUS | SHORT | 0.01426 | 0.0148304 | 0.012834 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | DEEP | SHORT | 0.01131 | 0.0117624 | 0.010179 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | FIL | SHORT | 0.487 | 0.50648 | 0.4383 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | HYPE | SHORT | 61.974 | 64.453 | 55.7766 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | JCT | SHORT | 0.001461 | 0.00151944 | 0.0013149 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | NIL | SHORT | 0.04048 | 0.0420992 | 0.036432 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | OP | SHORT | 0.07163 | 0.0744952 | 0.064467 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | ZEN | SHORT | 3.615 | 3.7596 | 3.2535 | ema9_21_cross 1h | pass |
| 04-Dec 12:30 PM | QTUM | SHORT | 0.6379 | 0.663416 | 0.57411 | ema9_21_cross 1h | pass |
| 04-Dec 01:30 PM | PORTAL | SHORT | 0.01108 | 0.0115232 | 0.009972 | ema9_21_cross 1h | pass |
| 04-Dec 01:30 PM | XPIN | SHORT | 0.0006834 | 0.000710736 | 0.00061506 | ema9_21_cross 1h | pass |
| 04-Dec 11:30 AM | 0G | SHORT | 0.0921 | 0.095784 | 0.08289 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | 2Z | SHORT | 0.01457 | 0.0151528 | 0.013113 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | BRETT | SHORT | 0.002988 | 0.00310752 | 0.0026892 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | CHR | SHORT | 0.01226 | 0.0127504 | 0.011034 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | DYDX | SHORT | 0.06608 | 0.0687232 | 0.059472 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | GRASS | SHORT | 0.3049 | 0.317096 | 0.27441 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | HOLO | SHORT | 0.03669 | 0.0381576 | 0.033021 | supertrend_flip 1h | pass |
| 04-Dec 11:30 AM | TST | SHORT | 0.00999 | 0.0103896 | 0.008991 | supertrend_flip 1h | pass |
| 04-Dec 01:30 PM | COW | SHORT | 0.0918 | 0.095472 | 0.08262 | supertrend_flip 1h | pass |
| 04-Dec 01:30 PM | DOT | SHORT | 0.6006 | 0.624624 | 0.54054 | supertrend_flip 1h | pass |
| 04-Dec 01:30 PM | GAS | SHORT | 0.929 | 0.96616 | 0.8361 | supertrend_flip 1h | pass |
| 04-Dec 01:30 PM | QNT | SHORT | 132.23 | 137.519 | 119.007 | supertrend_flip 1h | pass |
| 04-Dec 01:30 PM | UNI | SHORT | 4.249 | 4.41896 | 3.8241 | supertrend_flip 1h | pass |
| 04-Dec 01:30 PM | VET | SHORT | 0.004266 | 0.00443664 | 0.0038394 | supertrend_flip 1h | pass |
| 04-Dec 11:20 AM | CAP | SHORT | 0.08956 | 0.0931424 | 0.080604 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:25 AM | 4 | SHORT | 0.00826 | 0.0085904 | 0.007434 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:25 AM | BANK | SHORT | 0.01331 | 0.0138424 | 0.011979 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:25 AM | GIGGLE | SHORT | 19.1 | 19.864 | 17.19 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:25 AM | NEWT | SHORT | 0.03212 | 0.0334048 | 0.028908 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | 1000FLOKI | SHORT | 0.01502 | 0.0156208 | 0.013518 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | 1MBABYDOGE | SHORT | 0.0002298 | 0.000238992 | 0.00020682 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | BERA | SHORT | 0.0727 | 0.075608 | 0.06543 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | BREV | SHORT | 0.05022 | 0.0522288 | 0.045198 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | COAI | SHORT | 0.1846 | 0.191984 | 0.16614 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | GALA | SHORT | 0.001305 | 0.0013572 | 0.0011745 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | MAV | SHORT | 0.006072 | 0.00631488 | 0.0054648 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | MUBARAK | SHORT | 0.02284 | 0.0237536 | 0.020556 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | ROBO | SHORT | 0.002649 | 0.00275496 | 0.0023841 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | SWARMS | SHORT | 0.006889 | 0.00716456 | 0.0062001 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:30 AM | WLD | SHORT | 0.2268 | 0.235872 | 0.20412 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:50 AM | PAXG | SHORT | 3630.41 | 3775.63 | 3267.37 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:20 PM | RARE | SHORT | 0.01063 | 0.0110552 | 0.009567 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:25 PM | JELLYJELLY | SHORT | 0.03728 | 0.0387712 | 0.033552 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:35 PM | SOPH | SHORT | 0.000775 | 0.000806 | 0.0006975 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:40 PM | AZTEC | SHORT | 0.00773 | 0.0080392 | 0.006957 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:40 PM | LISTA | SHORT | 0.07783 | 0.0809432 | 0.070047 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:45 PM | AIGENSYN | SHORT | 0.01317 | 0.0136968 | 0.011853 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:45 PM | CYBER | SHORT | 0.187 | 0.19448 | 0.1683 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:45 PM | HAEDAL | SHORT | 0.01493 | 0.0155272 | 0.013437 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:45 PM | SQD | SHORT | 0.01233 | 0.0128232 | 0.011097 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:45 PM | TREE | SHORT | 0.02373 | 0.0246792 | 0.021357 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:50 PM | UAI | SHORT | 0.02467 | 0.0256568 | 0.022203 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:55 PM | AERO | SHORT | 0.3585 | 0.37284 | 0.32265 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:55 PM | MAGMA | SHORT | 0.23377 | 0.243121 | 0.210393 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:55 PM | MET | SHORT | 0.1576 | 0.163904 | 0.14184 | linebreak_reversal_up 5m | pass |
| 04-Dec 12:55 PM | STRK | SHORT | 0.03105 | 0.032292 | 0.027945 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:00 PM | ESPORTS | SHORT | 0.00962 | 0.0100048 | 0.008658 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:10 PM | MOVE | SHORT | 0.004591 | 0.00477464 | 0.0041319 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | CC | SHORT | 0.07033 | 0.0731432 | 0.063297 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | HEI | SHORT | 0.06957 | 0.0723528 | 0.062613 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | IO | SHORT | 0.0834 | 0.086736 | 0.07506 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | MIRA | SHORT | 0.02803 | 0.0291512 | 0.025227 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | PONS | SHORT | 0.1032 | 0.107328 | 0.09288 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | SAND | SHORT | 0.03218 | 0.0334672 | 0.028962 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:15 PM | US | SHORT | 0.003129 | 0.00325416 | 0.0028161 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:20 PM | AR | SHORT | 2.052 | 2.13408 | 1.8468 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:20 PM | ENS | SHORT | 3.093 | 3.21672 | 2.7837 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:20 PM | GRT | SHORT | 0.01502 | 0.0156208 | 0.013518 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:20 PM | ONG | SHORT | 0.04793 | 0.0498472 | 0.043137 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | AIXBT | SHORT | 0.01182 | 0.0122928 | 0.010638 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | ARKM | SHORT | 0.06719 | 0.0698776 | 0.060471 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | ATOM | SHORT | 1.092 | 1.13568 | 0.9828 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | BROCCOLI714 | SHORT | 0.01125 | 0.0117 | 0.010125 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | DEXE | SHORT | 1.046 | 1.08784 | 0.9414 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | EUL | SHORT | 0.7374 | 0.766896 | 0.66366 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | FLUID | SHORT | 1.299 | 1.35096 | 1.1691 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | HYPER | SHORT | 0.03589 | 0.0373256 | 0.032301 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | ICP | SHORT | 1.819 | 1.89176 | 1.6371 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | LPT | SHORT | 0.99 | 1.0296 | 0.891 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | LUNA2 | SHORT | 0.02916 | 0.0303264 | 0.026244 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | MYX | SHORT | 0.03798 | 0.0394992 | 0.034182 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | ONDO | SHORT | 0.256 | 0.26624 | 0.2304 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | ONT | SHORT | 0.03258 | 0.0338832 | 0.029322 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | POL | SHORT | 0.06725 | 0.06994 | 0.060525 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | SKL | SHORT | 0.002421 | 0.00251784 | 0.0021789 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | SUSHI | SHORT | 0.15 | 0.156 | 0.135 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | SYRUP | SHORT | 0.06915 | 0.071916 | 0.062235 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | TIA | SHORT | 0.2926 | 0.304304 | 0.26334 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | WAL | SHORT | 0.02156 | 0.0224224 | 0.019404 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | WCT | SHORT | 0.02619 | 0.0272376 | 0.023571 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:25 PM | YGG | SHORT | 0.0207 | 0.021528 | 0.01863 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:40 PM | ZRO | SHORT | 0.8757 | 0.910728 | 0.78813 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:45 PM | USUAL | SHORT | 0.009877 | 0.0102721 | 0.0088893 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:50 PM | EDEN | SHORT | 0.03862 | 0.0401648 | 0.034758 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:50 PM | GTC | SHORT | 0.10997 | 0.114369 | 0.098973 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:50 PM | PROM | SHORT | 3.878 | 4.03312 | 3.4902 | linebreak_reversal_up 5m | pass |
| 04-Dec 01:50 PM | RLC | SHORT | 0.2867 | 0.298168 | 0.25803 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:00 PM | BIRB | SHORT | 0.05114 | 0.0531856 | 0.046026 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:00 PM | LINK | SHORT | 8.372 | 8.70688 | 7.5348 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:00 PM | RECALL | SHORT | 0.01953 | 0.0203112 | 0.017577 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:00 PM | THETA | SHORT | 0.1233 | 0.128232 | 0.11097 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:00 PM | WIF | SHORT | 0.1352 | 0.140608 | 0.12168 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:20 PM | ALCH | SHORT | 0.02577 | 0.0268008 | 0.023193 | linebreak_reversal_up 5m | pass |
| 04-Dec 02:20 PM | XAU | SHORT | 3647.11 | 3792.99 | 3282.4 | linebreak_reversal_up 5m | pass |
| 04-Dec 11:20 AM | O | SHORT | 0.592 | 0.61568 | 0.5328 | macd_hist_up 5m | pass |
| 04-Dec 11:25 AM | FLOCK | SHORT | 0.02608 | 0.0271232 | 0.023472 | macd_hist_up 5m | pass |
| 04-Dec 11:30 AM | JASMY | SHORT | 0.002893 | 0.00300872 | 0.0026037 | macd_hist_up 5m | pass |
| 04-Dec 11:30 AM | TRX | SHORT | 0.27902 | 0.290181 | 0.251118 | macd_hist_up 5m | pass |
| 04-Dec 11:45 AM | RESOLV | SHORT | 0.01166 | 0.0121264 | 0.010494 | macd_hist_up 5m | pass |
| 04-Dec 11:55 AM | AIOT | SHORT | 0.08983 | 0.0934232 | 0.080847 | macd_hist_up 5m | pass |
| 04-Dec 12:35 PM | POWER | SHORT | 0.0563 | 0.058552 | 0.05067 | macd_hist_up 5m | pass |
| 04-Dec 12:40 PM | NAORIS | SHORT | 0.03183 | 0.0331032 | 0.028647 | macd_hist_up 5m | pass |
| 04-Dec 12:45 PM | APR | SHORT | 0.02765 | 0.028756 | 0.024885 | macd_hist_up 5m | pass |
| 04-Dec 12:45 PM | SOON | SHORT | 0.2364 | 0.245856 | 0.21276 | macd_hist_up 5m | pass |
| 04-Dec 12:45 PM | ZEST | SHORT | 0.10414 | 0.108306 | 0.093726 | macd_hist_up 5m | pass |
| 04-Dec 12:50 PM | 1000BONK | SHORT | 0.002018 | 0.00209872 | 0.0018162 | macd_hist_up 5m | pass |
| 04-Dec 12:50 PM | BTW | SHORT | 2.3398 | 2.43339 | 2.10582 | macd_hist_up 5m | pass |
| 04-Dec 12:50 PM | DASH | SHORT | 31.51 | 32.7704 | 28.359 | macd_hist_up 5m | pass |
| 04-Dec 12:50 PM | HANA | SHORT | 0.01336 | 0.0138944 | 0.012024 | macd_hist_up 5m | pass |
| 04-Dec 12:50 PM | PIPPIN | SHORT | 0.0121 | 0.012584 | 0.01089 | macd_hist_up 5m | pass |
| 04-Dec 12:55 PM | BANANA | SHORT | 2.576 | 2.67904 | 2.3184 | macd_hist_up 5m | pass |
| 04-Dec 12:55 PM | CRV | SHORT | 0.1562 | 0.162448 | 0.14058 | macd_hist_up 5m | pass |
| 04-Dec 12:55 PM | DYM | SHORT | 0.01004 | 0.0104416 | 0.009036 | macd_hist_up 5m | pass |
| 04-Dec 12:55 PM | MOODENG | SHORT | 0.02689 | 0.0279656 | 0.024201 | macd_hist_up 5m | pass |
| 04-Dec 12:55 PM | NXPC | SHORT | 0.1161 | 0.120744 | 0.10449 | macd_hist_up 5m | pass |
| 04-Dec 01:00 PM | GWEI | SHORT | 0.00915 | 0.009516 | 0.008235 | macd_hist_up 5m | pass |
| 04-Dec 01:05 PM | PENDLE | SHORT | 1.1172 | 1.16189 | 1.00548 | macd_hist_up 5m | pass |
| 04-Dec 01:10 PM | AGLD | SHORT | 0.1233 | 0.128232 | 0.11097 | macd_hist_up 5m | pass |
| 04-Dec 01:10 PM | ANKR | SHORT | 0.002909 | 0.00302536 | 0.0026181 | macd_hist_up 5m | pass |
| 04-Dec 01:10 PM | DODOX | SHORT | 0.039044 | 0.0406058 | 0.0351396 | macd_hist_up 5m | pass |
| 04-Dec 01:10 PM | FIDA | SHORT | 0.01235 | 0.012844 | 0.011115 | macd_hist_up 5m | pass |
| 04-Dec 01:10 PM | RIF | SHORT | 0.0327 | 0.034008 | 0.02943 | macd_hist_up 5m | pass |
| 04-Dec 01:10 PM | YB | SHORT | 0.07166 | 0.0745264 | 0.064494 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | A | SHORT | 0.05724 | 0.0595296 | 0.051516 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | BSV | SHORT | 12.66 | 13.1664 | 11.394 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | CGPT | SHORT | 0.01146 | 0.0119184 | 0.010314 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | ERA | SHORT | 0.05095 | 0.052988 | 0.045855 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | GLM | SHORT | 0.08466 | 0.0880464 | 0.076194 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | MOVR | SHORT | 0.7744 | 0.805376 | 0.69696 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | RED | SHORT | 0.0888 | 0.092352 | 0.07992 | macd_hist_up 5m | pass |
| 04-Dec 01:15 PM | ZRX | SHORT | 0.0737 | 0.076648 | 0.06633 | macd_hist_up 5m | pass |
| 04-Dec 01:20 PM | C98 | SHORT | 0.00836 | 0.0086944 | 0.007524 | macd_hist_up 5m | pass |
| 04-Dec 01:20 PM | PROVE | SHORT | 0.1164 | 0.121056 | 0.10476 | macd_hist_up 5m | pass |
| 04-Dec 01:20 PM | SNX | SHORT | 0.1316 | 0.136864 | 0.11844 | macd_hist_up 5m | pass |
| 04-Dec 01:25 PM | BLUAI | SHORT | 0.005992 | 0.00623168 | 0.0053928 | macd_hist_up 5m | pass |
| 04-Dec 01:25 PM | LIGHT | SHORT | 0.2427 | 0.252408 | 0.21843 | macd_hist_up 5m | pass |
| 04-Dec 01:25 PM | OPEN | SHORT | 0.0734 | 0.076336 | 0.06606 | macd_hist_up 5m | pass |
| 04-Dec 01:25 PM | SAPIEN | SHORT | 0.03017 | 0.0313768 | 0.027153 | macd_hist_up 5m | pass |
| 04-Dec 01:25 PM | ZEREBRO | SHORT | 0.020363 | 0.0211775 | 0.0183267 | macd_hist_up 5m | pass |
| 04-Dec 01:45 PM | MANTRA | SHORT | 0.001913 | 0.00198952 | 0.0017217 | macd_hist_up 5m | pass |
| 04-Dec 02:00 PM | SPACE | SHORT | 0.006136 | 0.00638144 | 0.0055224 | macd_hist_up 5m | pass |
| 04-Dec 02:15 PM | SUPER | SHORT | 0.10334 | 0.107474 | 0.093006 | macd_hist_up 5m | pass |
| 04-Dec 02:20 PM | COOKIE | SHORT | 0.006676 | 0.00694304 | 0.0060084 | macd_hist_up 5m | pass |
| 04-Dec 02:20 PM | T | SHORT | 0.003466 | 0.00360464 | 0.0031194 | macd_hist_up 5m | pass |

Purana signal = purani entry. Price entry se 1% se zyada door ho to trade mat lo.
