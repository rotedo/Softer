# 1. SEEDHA JAWAB: 30 din ka real backtest

Period: 04-Nov 02:20 PM se 04-Dec 02:20 PM IST
CoinDCX futures coins: 504 (inme 506 ka Binance OI/funding/order data bhi mila)
Paisa: har signal par Rs 400 margin, 5x (position Rs 2000), isolated. Fee+GST, slippage 0.1% dono taraf, funding kata hai.
SL aur target ek hi candle me lage to SL maana gaya.

Test: 36 indicators/triggers, 3744 signal setups, 64 exit tareeke = 239,616 combinations, plus 24 order book filters.

## A. Aapke app ke abhi wale signal
Exit (fix, tune nahi kiya): SL 8% | target koi nahi | trailing +10% ke baad 8% peeche

### BIG MOVE WATCH
- Signals/trades: 1052 (lagbhag 35.1 roz)
- Jeete: 35%  | haare: 65%
- Kul profit wale trades: +Rs 63,470
- Kul loss wale trades: -Rs 100,814
- NET RESULT: -Rs 37,344 (har trade Rs -35.5)
- 3 sabse bade winner hata do to: Rs -40,802
- Sabse bada ek profit Rs +1,372, sabse bada ek loss Rs -166
- Lagataar haar (max): 37
- Beech me sabse badi girawat: Rs 39,079
- Ek saath khule trade (max): 197 = Rs 78,800 margin chahiye
- 50-100% wale pump: 93 me se 51 pakde (55%)
- 100-300% wale pump: 42 me se 28 pakde (67%)
- 300%+ wale pump: 7 me se 1 pakde (14%)
- TOTAL: 142 me se 80 pakde (56%)
- Signal aane tak coin low se median +18% chal chuka tha, upar median +53% bacha tha
- Hindsight me iske liye best exit: SL 3% | target +50% | trailing +20% ke baad 15% peeche => Rs -17,770 (ye baad me dekh ke chuna hai)

### PUMP ALERT (3 sensor)
- Signals/trades: 814 (lagbhag 27.1 roz)
- Jeete: 35%  | haare: 65%
- Kul profit wale trades: +Rs 45,992
- Kul loss wale trades: -Rs 79,391
- NET RESULT: -Rs 33,398 (har trade Rs -41.0)
- 3 sabse bade winner hata do to: Rs -36,712
- Sabse bada ek profit Rs +1,346, sabse bada ek loss Rs -166
- Lagataar haar (max): 46
- Beech me sabse badi girawat: Rs 35,085
- Ek saath khule trade (max): 118 = Rs 47,200 margin chahiye
- 50-100% wale pump: 93 me se 35 pakde (38%)
- 100-300% wale pump: 42 me se 13 pakde (31%)
- 300%+ wale pump: 7 me se 1 pakde (14%)
- TOTAL: 142 me se 49 pakde (35%)
- Signal aane tak coin low se median +13% chal chuka tha, upar median +53% bacha tha
- Hindsight me iske liye best exit: SL 3% | target +50% | trailing +20% ke baad 15% peeche => Rs -13,592 (ye baad me dekh ke chuna hai)

## B. Sabse accha setup jo mila
candle_jump10pct (15m candle) | volume >= 5x | 24h low se max +30% | 24h trade >= $5M
SL 12% | target koi nahi | trailing off

### Poore 30 din
- Signals/trades: 58 (lagbhag 1.9 roz)
- Jeete: 26%  | haare: 74%
- Kul profit wale trades: +Rs 16,191
- Kul loss wale trades: -Rs 9,186
- NET RESULT: +Rs 7,006 (har trade Rs +120.8)
- 3 sabse bade winner hata do to: Rs -5,779
- Sabse bada ek profit Rs +6,870, sabse bada ek loss Rs -246
- Lagataar haar (max): 9
- Beech me sabse badi girawat: Rs 2,880
- Ek saath khule trade (max): 8 = Rs 3,200 margin chahiye
- 50-100% wale pump: 93 me se 8 pakde (9%)
- 100-300% wale pump: 42 me se 5 pakde (12%)
- 300%+ wale pump: 7 me se 2 pakde (29%)
- TOTAL: 142 me se 15 pakde (11%)
- Signal aane tak coin low se median +24% chal chuka tha, upar median +40% bacha tha

### Imaandari wala check
- Pehle 20 din (inhi se chuna): 35 trade, net Rs +7,727
- Aakhri 10 din (naya data): 23 trade, net Rs -721, jeet 17%
- Bina kisi indicator, random time par entry, same exit: har trade Rs -57.1, jeet 28%
- Pehle 20 din me profit wale setups: 341. Inme se aakhri 10 din me bhi profit: 80 (23%)
- Top 50 setups ka aakhri 10 din ausat: har trade Rs +8.2

## C. Top 10 setups ke signal milake kitne pump pakde
- 50-100% wale pump: 93 me se 25 pakde (27%)
- 100-300% wale pump: 42 me se 22 pakde (52%)
- 300%+ wale pump: 7 me se 7 pakde (100%)
- TOTAL: 142 me se 54 pakde (38%)
- Signal aane tak coin low se median +28% chal chuka tha, upar median +49% bacha tha
- Par iske liye trades lene padte: 935

## D. Best setup ne kaunse pump pakde / chhode

- chhoda EVAA +1535% (start 28-Nov 08:25 AM)
- chhoda FIGHT +783% (start 29-Nov 03:40 PM)
- chhoda JCT +750% (start 08-Nov 10:55 AM)
- PAKDA AKE +743%: signal 12-Nov 06:00 AM, tab tak +27%, trade Rs +6870
- chhoda PORTAL +386% (start 27-Nov 01:45 PM)
- PAKDA EVAA +323%: signal 14-Nov 07:45 PM, tab tak +25%, trade Rs +3364
- chhoda BULLA +311% (start 24-Nov 04:55 PM)
- PAKDA AGT +282%: signal 11-Nov 01:45 PM, tab tak +31%, trade Rs +874
- PAKDA AKE +252%: signal 06-Nov 12:15 AM, tab tak +24%, trade Rs -244
- chhoda UAI +242% (start 05-Nov 08:05 AM)
- chhoda MMT +238% (start 15-Nov 07:40 AM)
- chhoda RIVER +178% (start 30-Nov 08:00 AM)
- chhoda ACE +175% (start 23-Nov 12:00 AM)
- chhoda SHELL +172% (start 13-Nov 05:20 PM)
- chhoda MEME +169% (start 01-Dec 03:20 AM)
- chhoda IDOL +160% (start 05-Nov 04:20 PM)
- chhoda INIT +159% (start 09-Nov 06:55 PM)
- chhoda BTW +156% (start 23-Nov 05:15 PM)
- chhoda IDOL +152% (start 19-Nov 07:00 AM)
- chhoda BLESS +151% (start 15-Nov 02:50 AM)
- chhoda ARIA +148% (start 12-Nov 08:15 PM)
- PAKDA BREV +147%: signal 17-Nov 06:30 PM, tab tak +19%, trade Rs +131
- chhoda ONE +142% (start 06-Nov 06:55 AM)
- chhoda EVAA +136% (start 03-Dec 09:30 PM)
- chhoda EUL +129% (start 30-Nov 05:10 AM)
- chhoda ICNT +128% (start 16-Nov 10:55 PM)
- chhoda BLESS +128% (start 18-Nov 12:05 PM)
- chhoda MANTRA +127% (start 25-Nov 09:00 AM)
- chhoda RARE +121% (start 16-Nov 12:35 AM)
- chhoda LYN +120% (start 04-Nov 06:20 PM)
- chhoda SSV +119% (start 25-Nov 01:15 PM)
- chhoda BULLA +119% (start 20-Nov 11:15 PM)
- chhoda PIEVERSE +118% (start 20-Nov 11:30 PM)
- chhoda BARD +117% (start 12-Nov 06:40 PM)
- chhoda ARIA +116% (start 09-Nov 04:45 PM)
- chhoda SOPH +113% (start 13-Nov 05:40 AM)
- chhoda BTW +111% (start 17-Nov 10:20 AM)
- chhoda PIEVERSE +110% (start 17-Nov 04:10 PM)
- chhoda ELSA +109% (start 20-Nov 12:40 PM)
- PAKDA PIPPIN +108%: signal 18-Nov 01:15 PM, tab tak +26%, trade Rs +661
- chhoda O +108% (start 28-Nov 01:05 PM)
- chhoda EVAA +108% (start 18-Nov 06:50 PM)
- chhoda AKE +107% (start 20-Nov 02:45 PM)
- chhoda LISTA +102% (start 21-Nov 02:35 PM)
- chhoda AGT +102% (start 02-Dec 07:25 PM)
- PAKDA ICNT +102%: signal 07-Nov 05:00 PM, tab tak +63%, trade Rs -246
- chhoda AIOT +101% (start 06-Nov 10:45 AM)
- chhoda ON +101% (start 08-Nov 07:10 PM)
- chhoda TAG +100% (start 25-Nov 10:20 PM)
- chhoda KOMA +99% (start 06-Nov 04:05 AM)
- chhoda SPACE +97% (start 27-Nov 08:00 AM)
- chhoda BTW +95% (start 30-Nov 01:40 AM)
- chhoda INIT +93% (start 24-Nov 07:00 PM)
- chhoda CLANKER +91% (start 04-Nov 07:00 PM)
- chhoda RIVER +90% (start 02-Dec 05:35 PM)
- chhoda BIGTIME +90% (start 24-Nov 06:45 PM)
- chhoda IDOL +86% (start 27-Nov 09:35 PM)
- chhoda NAORIS +85% (start 19-Nov 04:30 AM)
- chhoda PROM +85% (start 22-Nov 10:05 PM)
- chhoda PLAY +84% (start 12-Nov 11:35 AM)
- chhoda AIN +84% (start 06-Nov 10:10 PM)
- chhoda HANA +83% (start 29-Nov 04:50 PM)
- chhoda ROBO +83% (start 28-Nov 05:50 PM)
- chhoda IRYS +83% (start 18-Nov 09:00 AM)
- PAKDA STRK +81%: signal 03-Dec 01:45 PM, tab tak +23%, trade Rs +52
- chhoda FIGHT +81% (start 01-Dec 11:55 PM)
- chhoda CYBER +80% (start 06-Nov 12:25 AM)
- chhoda THE +79% (start 25-Nov 10:35 PM)
- chhoda ARIA +78% (start 21-Nov 08:50 PM)
- chhoda HAEDAL +78% (start 25-Nov 10:55 PM)
- PAKDA VANA +76%: signal 30-Nov 06:15 PM, tab tak +28%, trade Rs -3
- chhoda MMT +76% (start 24-Nov 02:30 AM)
- chhoda CROSS +76% (start 16-Nov 03:45 AM)
- chhoda BULLA +75% (start 16-Nov 12:15 PM)
- chhoda SWARMS +74% (start 29-Nov 07:45 PM)
- chhoda VELVET +74% (start 16-Nov 07:25 PM)
- chhoda KGEN +74% (start 10-Nov 07:45 PM)
- chhoda EVAA +73% (start 25-Nov 11:45 AM)
- chhoda AIOT +73% (start 23-Nov 03:00 PM)
- chhoda TA +73% (start 06-Nov 04:45 AM)
- chhoda JCT +73% (start 11-Nov 07:30 AM)
- chhoda IDOL +72% (start 14-Nov 12:15 AM)
- chhoda JCT +71% (start 04-Nov 05:05 PM)
- chhoda ELSA +71% (start 04-Nov 08:30 PM)
- chhoda BULLA +71% (start 29-Nov 02:20 PM)
- chhoda SPACE +71% (start 15-Nov 08:10 PM)
- chhoda TAC +71% (start 13-Nov 03:15 PM)
- PAKDA SKYAI +70%: signal 21-Nov 02:45 PM, tab tak +21%, trade Rs +153
- chhoda AGT +70% (start 01-Dec 06:30 AM)
- chhoda PIEVERSE +69% (start 08-Nov 01:00 PM)
- chhoda AIN +68% (start 09-Nov 04:10 PM)
- chhoda IDOL +68% (start 12-Nov 04:05 AM)
- chhoda ELSA +68% (start 25-Nov 06:05 PM)
- chhoda BR +67% (start 21-Nov 09:25 AM)
- chhoda EVAA +67% (start 02-Dec 10:15 AM)
- chhoda HUMA +67% (start 16-Nov 05:40 PM)
- chhoda BLESS +66% (start 24-Nov 04:55 AM)
- chhoda COAI +66% (start 29-Nov 08:45 PM)
- chhoda PHAROS +65% (start 17-Nov 04:40 PM)
- chhoda TAC +65% (start 15-Nov 01:55 PM)
- chhoda YB +64% (start 18-Nov 11:05 AM)
- chhoda LIGHT +64% (start 29-Nov 05:35 PM)
- chhoda HANA +64% (start 06-Nov 02:25 PM)
- chhoda DODOX +64% (start 12-Nov 04:00 PM)
- chhoda KERNEL +63% (start 20-Nov 03:10 AM)
- chhoda CFG +62% (start 25-Nov 10:30 PM)
- chhoda TRUMP +62% (start 30-Nov 10:35 PM)
- chhoda AVAAI +61% (start 21-Nov 03:35 AM)
- PAKDA MAGMA +60%: signal 12-Nov 05:45 PM, tab tak +27%, trade Rs +80
- chhoda SKYAI +60% (start 06-Nov 04:50 AM)
- chhoda BILL +59% (start 01-Dec 03:30 AM)
- chhoda ON +59% (start 21-Nov 07:55 PM)
- chhoda RE +59% (start 30-Nov 09:20 AM)
- chhoda CYS +59% (start 23-Nov 10:40 AM)
- PAKDA ARIA +58%: signal 17-Nov 01:00 AM, tab tak +17%, trade Rs +400
- chhoda EVAA +58% (start 23-Nov 07:35 AM)
- chhoda BLUR +58% (start 23-Nov 08:45 AM)
- chhoda JCT +58% (start 14-Nov 10:55 PM)
- chhoda BLESS +55% (start 30-Nov 12:00 AM)
- chhoda KAVA +54% (start 15-Nov 07:55 AM)
- PAKDA CAP +54%: signal 04-Nov 06:00 PM, tab tak +19%, trade Rs +164
- chhoda ONE +54% (start 10-Nov 12:00 PM)
- chhoda MOVE +54% (start 25-Nov 05:50 PM)
- PAKDA BULLA +53%: signal 18-Nov 10:00 AM, tab tak +21%, trade Rs -32
- chhoda BULLA +53% (start 14-Nov 12:30 PM)
- PAKDA STABLE +53%: signal 04-Dec 10:00 AM, tab tak +22%, trade Rs -244
- chhoda ELSA +53% (start 28-Nov 02:30 AM)
- chhoda BIRB +53% (start 05-Nov 05:50 PM)
- chhoda HUMA +53% (start 18-Nov 08:40 PM)
- chhoda FHE +53% (start 17-Nov 08:45 AM)
- chhoda ACT +53% (start 05-Nov 11:35 PM)
- chhoda ARIA +53% (start 06-Nov 08:35 AM)
- chhoda INIT +53% (start 15-Nov 08:10 AM)
- chhoda VELVET +52% (start 25-Nov 07:30 PM)
- chhoda PIEVERSE +52% (start 25-Nov 04:35 PM)
- chhoda MARSCOIN +51% (start 29-Nov 06:50 PM)
- chhoda MYX +51% (start 29-Nov 06:50 PM)
- chhoda ACE +51% (start 28-Nov 03:25 AM)
- chhoda JCT +50% (start 30-Nov 06:15 PM)
- chhoda ICNT +50% (start 29-Nov 09:55 AM)
- chhoda AKE +50% (start 16-Nov 11:00 AM)
- chhoda AIO +50% (start 05-Nov 01:30 AM)

## E. Best setup ke aakhri 30 trade

- 04-Dec 12:30 PM PORTAL @ 0.01354: Rs -244 (0.3 ghante)
- 04-Dec 10:00 AM STABLE @ 0.02595: Rs -244 (2.8 ghante)
- 03-Dec 07:00 PM ICNT @ 0.2377: Rs -143 (19.3 ghante)
- 03-Dec 04:45 PM LYN @ 0.01703: Rs -90 (21.6 ghante)
- 03-Dec 02:00 PM SWARMS @ 0.007385: Rs -85 (24.3 ghante)
- 03-Dec 01:45 PM STRK @ 0.02997: Rs +52 (24.6 ghante)
- 03-Dec 11:45 AM BR @ 0.3515: Rs -244 (10.5 ghante)
- 02-Dec 09:30 PM SAHARA @ 0.005614: Rs -244 (0.2 ghante)
- 02-Dec 02:45 PM BLESS @ 0.018209: Rs -244 (2.7 ghante)
- 02-Dec 09:15 AM ICNT @ 0.3025: Rs -245 (22.4 ghante)
- 02-Dec 12:00 AM BULLA @ 0.05554: Rs -244 (13.7 ghante)
- 01-Dec 09:00 PM AIOT @ 0.08198: Rs +224 (65.3 ghante)
- 01-Dec 08:15 PM AGT @ 0.01267: Rs +2550 (66.1 ghante)
- 30-Nov 06:15 PM VANA @ 0.6568: Rs -3 (72.0 ghante)
- 29-Nov 08:00 PM PORTAL @ 0.01547: Rs -244 (5.8 ghante)
- 29-Nov 01:45 AM WCT @ 0.03032: Rs -244 (9.3 ghante)
- 28-Nov 09:15 PM PARTI @ 0.04012: Rs +201 (72.0 ghante)
- 28-Nov 11:30 AM WLFI @ 0.01878: Rs -244 (11.8 ghante)
- 28-Nov 06:00 AM XPIN @ 0.0007364: Rs -7 (72.0 ghante)
- 27-Nov 12:15 PM BLUR @ 0.010524: Rs -244 (1.9 ghante)
- 27-Nov 11:00 AM ICNT @ 0.3065: Rs -245 (30.6 ghante)
- 27-Nov 08:15 AM IDOL @ 0.019201: Rs -244 (2.0 ghante)
- 26-Nov 03:30 PM JCT @ 0.001605: Rs -246 (70.4 ghante)
- 23-Nov 06:30 PM INX @ 0.003741: Rs +257 (72.0 ghante)
- 21-Nov 03:45 PM BLESS @ 0.014251: Rs -244 (1.2 ghante)
- 21-Nov 02:45 PM SKYAI @ 0.03201: Rs +153 (72.0 ghante)
- 20-Nov 01:45 PM CYBER @ 0.2505: Rs -244 (18.5 ghante)
- 20-Nov 12:30 PM AKE @ 0.008346: Rs -244 (1.5 ghante)
- 19-Nov 01:30 PM INIT @ 0.11525: Rs -244 (3.5 ghante)
- 18-Nov 01:15 PM PIPPIN @ 0.01356: Rs +661 (72.0 ghante)

## Seema (limit)
- Sirf 30 din. Itne combinations me best wala kismat se bhi accha dikhta hai.
- Coins wahi jo aaj CoinDCX par listed hain (delist hue coin nahi).
- Order book: sirf Binance ke depth bands; pending single orders ka purana data kahin free nahi.
- Real trade me slippage chhote coins par isse zyada ho sakta hai. 72 ghante baad trade band.
