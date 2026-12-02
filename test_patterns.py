"""candle_patterns on hand-made candles. Run: python3 test_patterns.py"""
import candle_patterns as P
def C(rows):  # (o,h,l,c) -> [t,o,h,l,c,q]
    return [[i * 300, o, h, l, c, 1000.0] for i, (o, h, l, c) in enumerate(rows)]
down = [(10 - i * 0.3, 10.1 - i * 0.3, 9.6 - i * 0.3, 9.7 - i * 0.3) for i in range(6)]   # steady fall, red candles
up = [(10 + i * 0.3, 10.4 + i * 0.3, 9.95 + i * 0.3, 10.3 + i * 0.3) for i in range(6)]
# hammer after a fall
h = P.scan_all(C(down + [(8.1, 8.15, 7.2, 8.12)]))
assert 6 in h["hammer"] and 6 in h["bull_pin"], h["hammer"]
# same candle after a RISE is not a hammer
assert 6 not in P.scan_all(C(up + [(11.9, 11.95, 11.0, 11.92)]))["hammer"]
# shooting star after a rise
assert 6 in P.scan_all(C(up + [(11.8, 12.8, 11.78, 11.85)]))["shooting_star"]
# engulfing
b = P.scan_all(C(down + [(7.7, 8.7, 7.65, 8.6)]))
assert 6 in b["bull_engulf"], b["bull_engulf"]
r = P.scan_all(C(up + [(12.0, 12.05, 10.9, 11.0)]))
assert 6 in r["bear_engulf"]
# doji, inside bar, outside bar
assert 1 in P.scan_all(C([(10, 11, 9, 10.5), (10, 10.3, 9.7, 10.001)]))["doji"]
assert 1 in P.scan_all(C([(10, 11, 9, 10.5), (10.2, 10.8, 9.5, 10.4)]))["inside_bar"]
assert 1 in P.scan_all(C([(10, 11, 9, 10.5), (10.2, 11.5, 8.5, 10.4)]))["outside_bar"]
# three white soldiers
t = P.scan_all(C([(10, 10.2, 9.9, 10.1)] * 6 + [(10.1, 10.8, 10.05, 10.7), (10.6, 11.4, 10.55, 11.3), (11.2, 12.0, 11.15, 11.9)]))
assert 8 in t["three_white"], t["three_white"]
# breakout + volume spike
flat = [(10, 10.1, 9.9, 10.0)] * 25
cs = C(flat + [(10.0, 11.0, 10.0, 10.9)]); cs[-1][5] = 9000.0
s = P.scan_all(cs)
assert 25 in s["breakout20"] and 25 in s["vol_spike"], s["breakout20"]
# RSI back above 30 after a long fall, EMA cross up after a long fall then rise
fall = [(20 - i * 0.5, 20.1 - i * 0.5, 19.4 - i * 0.5, 19.5 - i * 0.5) for i in range(30)]
rise = [(5 + i * 0.8, 5.9 + i * 0.8, 4.95 + i * 0.8, 5.8 + i * 0.8) for i in range(20)]
s = P.scan_all(C(fall + rise))
assert s["rsi_up30"] and s["ema_cross_up"], {k: v for k, v in s.items() if v}
fall2 = [(30 - i * 0.3, 30.1 - i * 0.3, 29.7 - i * 0.3, 29.8 - i * 0.3) for i in range(50)]
rise2 = [(15 + i * 0.4, 15.5 + i * 0.4, 14.95 + i * 0.4, 15.4 + i * 0.4) for i in range(25)]
m = P.scan_all(C(fall2 + rise2))
assert m["macd_up"] and m["macd_up"][0] >= 50 - 1, m["macd_up"]
# no look-ahead: signals on the first N bars never change when more candles are appended
cs = C(fall + rise)
a = P.scan_all(cs[:40]); b = P.scan_all(cs)
for k in a:
    assert a[k] == [i for i in b[k] if i < 40], k
# metadata complete, tiny lists never raise
assert all(len(v) == 4 and v[3] for v in P.PATTERNS.values()) and set(P.scan_all(C(fall))) == set(P.PATTERNS)
assert P.last_hits([]) == [] and P.scan_all(C([(1, 2, 0.5, 1.5)]))["doji"] == []
print("CANDLE PATTERNS: ALL TESTS PASSED (hand-made candles)")
