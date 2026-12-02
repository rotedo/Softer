# Pattern mining (real CoinDCX futures candles)

Coins checked: 506. Pumped >= 10% (and <= 200%) low->high within the last 2 days: **162**. Control group (moved < 5%): 49 coins.
Biggest 2-day pumps: EVAA +177%, RIVER +167%, EUL +102%, AGT +85%, BTW +79%, VANA +70%, HANA +62%, TRUMP +62%, SWARMS +62%, RE +53%, JCT +50%, COAI +49%, BLESS +45%, LIGHT +43%, MANTRA +43%, IDOL +40%, BERA +39%, BULLA +39%, WLFI +38%, USELESS +36%, SPACE +35%, MYX +35%, O +34%, GRVT +34%, AKE +31%

- 5m: resolution code accepted by CoinDCX = 5; pumped coins with data 162, control 49
- 15m: resolution code accepted by CoinDCX = 15; pumped coins with data 162, control 49
- 4h: resolution code accepted by CoinDCX = 240; pumped coins with data 161, control 49
- 1d: resolution code accepted by CoinDCX = 1D; pumped coins with data 157, control 49

## 5m candles  (pumped coins: 162, candles checked: 319664; chance of a big move after ANY candle: 11.4%; control: 9.9%)

Trade test = +1.5 ATR target vs -1.0 ATR stop within 12 candles; random entry would win about 40%.

| pattern | dir | signals | win % | expectancy R | big-move lift | control win % | control lift |
|---|---|---|---|---|---|---|---|
| tweezer_bottom | bull | 4493 | 39 | +0.06 | 1.0x | 35 (n=706) | 0.9x |
| squeeze_break | bull | 6120 | 40 | +0.04 | 1.3x | 35 (n=1818) | 1.2x |
| breakdown20 | bear | 14454 | 39 | +0.04 | 0.9x | 39 (n=4325) | 1.2x |
| rsi_over70 | neutral | 4601 | 40 | +0.04 | 1.5x | 38 (n=1159) | 1.0x |
| higher_lows3 | bull | 417 | 38 | +0.03 | 1.1x | 34 (n=83) | 0.7x |
| bull_engulf | bull | 21865 | 38 | +0.02 | 1.1x | 35 (n=5932) | 1.1x |
| three_white | bull | 11189 | 39 | +0.02 | 1.3x | 37 (n=2811) | 1.0x |
| breakout20 | bull | 15297 | 39 | +0.02 | 1.5x | 37 (n=3944) | 1.3x |
| three_black | bear | 10014 | 38 | +0.01 | 0.9x | 37 (n=2616) | 1.0x |
| outside_bar | neutral | 26207 | 37 | +0.00 | 1.1x | 35 (n=6846) | 1.0x |
| inside_bar | neutral | 39572 | 37 | +0.00 | 0.9x | 35 (n=10539) | 0.9x |
| macd_up | bull | 12790 | 38 | +0.00 | 1.1x | 35 (n=3954) | 1.1x |
| doji | neutral | 37614 | 37 | -0.00 | 1.0x | 34 (n=14079) | 1.0x |
| ema_cross_dn | bear | 7027 | 36 | -0.01 | 0.8x | 37 (n=2214) | 0.8x |

Most common signals right BEFORE a big move (lift, min 40 signals):

| pattern | signals | big-move lift | win % |
|---|---|---|---|
| vol_spike | 7393 | 1.6x | 38 |
| breakout20 | 15297 | 1.5x | 39 |
| rsi_over70 | 4601 | 1.5x | 40 |
| three_white | 11189 | 1.3x | 39 |
| squeeze_break | 6120 | 1.3x | 40 |
| shooting_star | 2831 | 1.3x | 32 |
| rsi_dn70 | 4601 | 1.2x | 32 |
| marubozu_bull | 12245 | 1.2x | 37 |

## 15m candles  (pumped coins: 162, candles checked: 458437; chance of a big move after ANY candle: 10.1%; control: 9.1%)

Trade test = +1.5 ATR target vs -1.0 ATR stop within 12 candles; random entry would win about 40%.

| pattern | dir | signals | win % | expectancy R | big-move lift | control win % | control lift |
|---|---|---|---|---|---|---|---|
| macd_dn | bear | 17990 | 40 | +0.09 | 0.9x | 41 (n=5507) | 0.9x |
| ema_cross_dn | bear | 10268 | 38 | +0.05 | 0.9x | 40 (n=3245) | 1.0x |
| breakdown20 | bear | 24826 | 40 | +0.05 | 1.1x | 39 (n=7587) | 1.3x |
| marubozu_bear | bear | 13505 | 38 | +0.03 | 0.9x | 39 (n=5060) | 1.2x |
| three_black | bear | 17414 | 38 | +0.03 | 1.0x | 38 (n=4993) | 1.2x |
| bear_engulf | bear | 34282 | 37 | +0.03 | 0.9x | 39 (n=9614) | 0.9x |
| evening_star | bear | 9672 | 37 | +0.03 | 1.0x | 39 (n=2935) | 0.9x |
| bear_harami | bear | 8055 | 37 | +0.01 | 1.1x | 38 (n=2354) | 1.0x |
| tweezer_top | bear | 6831 | 37 | +0.01 | 1.0x | 38 (n=1963) | 0.8x |
| dark_cloud | bear | 2727 | 37 | +0.01 | 1.0x | 39 (n=685) | 0.9x |
| ema_cross_up | bull | 10308 | 36 | -0.01 | 1.2x | 35 (n=3243) | 1.1x |
| breakout20 | bull | 18970 | 37 | -0.02 | 1.6x | 35 (n=5422) | 1.3x |
| rsi_dn70 | bear | 5475 | 36 | -0.03 | 1.3x | 42 (n=1436) | 0.9x |
| squeeze_break | bull | 7471 | 36 | -0.03 | 1.3x | 33 (n=2220) | 1.1x |

Most common signals right BEFORE a big move (lift, min 40 signals):

| pattern | signals | big-move lift | win % |
|---|---|---|---|
| vol_spike | 8992 | 1.9x | 36 |
| rsi_over70 | 5475 | 1.8x | 37 |
| breakout20 | 18970 | 1.6x | 37 |
| three_white | 15359 | 1.5x | 36 |
| squeeze_break | 7471 | 1.3x | 36 |
| rsi_dn70 | 5475 | 1.3x | 36 |
| marubozu_bull | 12642 | 1.2x | 36 |
| ema_cross_up | 10308 | 1.2x | 36 |

## 4h candles  (pumped coins: 161, candles checked: 132451; chance of a big move after ANY candle: 12.0%; control: 11.3%)

Trade test = +1.5 ATR target vs -1.0 ATR stop within 12 candles; random entry would win about 40%.

| pattern | dir | signals | win % | expectancy R | big-move lift | control win % | control lift |
|---|---|---|---|---|---|---|---|
| rsi_up30 | bull | 1973 | 37 | +0.06 | 0.9x | 37 (n=678) | 0.8x |
| macd_dn | bear | 5319 | 38 | +0.05 | 0.8x | 42 (n=1662) | 0.9x |
| three_black | bear | 4599 | 38 | +0.04 | 0.8x | 37 (n=1417) | 0.8x |
| marubozu_bear | bear | 2414 | 36 | +0.01 | 0.8x | 42 (n=894) | 1.2x |
| higher_lows3 | bull | 256 | 37 | +0.01 | 1.0x | 46 (n=72) | 1.5x |
| ema_cross_dn | bear | 2964 | 35 | +0.01 | 0.8x | 37 (n=982) | 0.7x |
| three_white | bull | 3658 | 38 | -0.01 | 2.0x | 38 (n=1061) | 2.0x |
| evening_star | bear | 2573 | 35 | -0.01 | 0.9x | 40 (n=790) | 0.8x |
| dark_cloud | bear | 1115 | 35 | -0.02 | 1.2x | 37 (n=355) | 1.0x |
| rsi_over70 | neutral | 1544 | 39 | -0.02 | 2.6x | 38 (n=459) | 2.5x |
| outside_bar | neutral | 14748 | 35 | -0.03 | 1.0x | 33 (n=4750) | 1.0x |
| bull_engulf | bull | 10671 | 35 | -0.03 | 1.1x | 33 (n=3497) | 1.1x |
| bear_harami | bear | 2012 | 35 | -0.03 | 1.0x | 34 (n=642) | 1.2x |
| inside_bar | neutral | 24135 | 34 | -0.04 | 0.9x | 33 (n=7533) | 0.9x |

Most common signals right BEFORE a big move (lift, min 15 signals):

| pattern | signals | big-move lift | win % |
|---|---|---|---|
| rsi_over70 | 1544 | 2.6x | 39 |
| breakout20 | 4511 | 2.3x | 37 |
| vol_spike | 3479 | 2.3x | 35 |
| three_white | 3658 | 2.0x | 38 |
| rsi_dn70 | 1547 | 1.5x | 34 |
| marubozu_bull | 2611 | 1.4x | 34 |
| ema_cross_up | 2985 | 1.4x | 35 |
| squeeze_break | 2017 | 1.4x | 35 |

## 1d candles  (pumped coins: 157, candles checked: 42295; chance of a big move after ANY candle: 13.9%; control: 12.0%)

Trade test = +1.5 ATR target vs -1.0 ATR stop within 12 candles; random entry would win about 40%.

| pattern | dir | signals | win % | expectancy R | big-move lift | control win % | control lift |
|---|---|---|---|---|---|---|---|
| marubozu_bull | bull | 534 | 41 | +0.09 | 1.8x | 42 (n=236) | 1.9x |
| squeeze_break | bull | 574 | 42 | +0.08 | 1.6x | 45 (n=223) | 2.0x |
| piercing | bull | 228 | 38 | +0.06 | 1.1x | 40 (n=90) | 0.8x |
| tweezer_bottom | bull | 149 | 37 | +0.06 | 1.2x | 44 (n=85) | 1.4x |
| bear_engulf | bear | 3799 | 35 | +0.05 | 0.8x | 33 (n=1354) | 1.0x |
| ema_cross_dn | bear | 807 | 34 | +0.04 | 0.8x | 37 (n=293) | 0.9x |
| macd_up | bull | 1415 | 37 | +0.02 | 1.2x | 36 (n=535) | 1.3x |
| tweezer_top | bear | 117 | 35 | +0.02 | 0.6x | 33 (n=85) | 1.3x |
| breakdown20 | bear | 2720 | 32 | +0.02 | 0.7x | 34 (n=937) | 0.8x |
| bull_engulf | bull | 3332 | 35 | -0.02 | 1.2x | 32 (n=1232) | 1.1x |
| macd_dn | bear | 1447 | 33 | -0.02 | 1.0x | 35 (n=543) | 1.3x |
| outside_bar | neutral | 4277 | 35 | -0.02 | 1.1x | 32 (n=1596) | 1.1x |
| ema_cross_up | bull | 783 | 36 | -0.03 | 1.6x | 33 (n=281) | 1.2x |
| higher_lows3 | bull | 111 | 32 | -0.05 | 1.0x | 45 (n=29) | 1.2x |

Most common signals right BEFORE a big move (lift, min 15 signals):

| pattern | signals | big-move lift | win % |
|---|---|---|---|
| rsi_over70 | 543 | 2.5x | 34 |
| breakout20 | 1312 | 2.2x | 34 |
| marubozu_bull | 534 | 1.8x | 41 |
| three_white | 1106 | 1.8x | 35 |
| vol_spike | 1567 | 1.8x | 35 |
| rsi_dn70 | 543 | 1.8x | 31 |
| squeeze_break | 574 | 1.6x | 42 |
| ema_cross_up | 783 | 1.6x | 36 |

## Honest limits
- Coins were chosen BECAUSE they pumped (hindsight). The control group shows whether a pattern is special to pumping coins or just common everywhere.
- Only the last 7 days (5m), 30 days (15m), 150 days (4h), 400 days (1d) of each coin; 4h/1d numbers rest on few signals. Win % ignores fees and slippage.
- A pattern with expectancy below about +0.15R after many signals, or a lift close to 1.0x, is noise, not an edge.
