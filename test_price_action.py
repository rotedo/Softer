import time, math, random, market_live as M, price_action as P
now = int(time.time()) // 900 * 900
def mk(closes):
    out, o = [], closes[0]
    for i, c in enumerate(closes):
        out.append([now - (len(closes) - i) * 900, o, max(o, c) * 1.002, min(o, c) * .998, c, 1000.0]); o = c
    return out
rng = [1.05 - .05 * math.cos(i / 20 * 2 * math.pi) for i in range(121)]   # swings 1.00 <-> 1.10, ends at 1.00
s = P.detect(mk(rng), "support")
assert s and abs(s["level"] - 1.0) < .01 and s["touches"] >= 3, s and s["level"]
r = P.detect(mk([2.1 - x for x in rng]), "resistance")
assert r and abs(r["level"] - 1.1) < .01, r and r["level"]
up = [1 + i * .004 + .03 * (1 - math.cos(i / 20 * 2 * math.pi)) for i in range(121)]
t = P.detect(mk(up), "trend_up"); assert t and t["line"][3] > t["line"][1], t
assert P.detect(mk(rng + [1.04, 1.08, 1.13]), "breakout")
ob = [1.0 + .001 * (i % 2) for i in range(60)] + [.995, 1.02, 1.04, 1.05, 1.03, 1.012, 1.008]
assert P.detect(mk(ob), "ob_bull")
random.seed(1)
for _ in range(30):
    w = [1.0]
    for i in range(150): w.append(w[-1] * (1 + random.gauss(0, .01)))
    for k in P.TYPES: P.detect(mk(w), k)
M.C.clear(); M.C["B-DOGE_USDT"] = [[now - (121 - i) * 900 + k * 300] + x[1:] for i, x in enumerate(mk(rng)) for k in range(3)]
res = P.scan([{"sym": "DOGE", "px": 1.0, "q24": 5e6, "c60": 0}], "support", 15)
assert res["scanned"] == 1 and res["total"] == 1, res
print("PRICE ACTION OK (fake data)")
