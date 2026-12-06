# fake-data smoke test of lab33 (no network)
import random
import lab33 as T
L = T.L
def fake(seed):
    g, p, out = random.Random(seed), 1.0, []
    for i in range(98 * 288):
        o = p; p = max(1e-6, o * (1 + g.gauss(0, .006) + (0.05 if g.random() < .0005 else 0)))
        v = g.uniform(1e4, 2e5) * (8 if g.random() < .01 else 1)
        out.append({"t": L.NOW - (98 * 288 - i) * L.STEP, "o": o, "h": max(o, p) * 1.003, "l": min(o, p) * .997, "c": p, "v": v / p, "q": v, "tb": 0, "n": 0, "oi": None, "fr": None, "bn": False})
    return out
if __name__ == "__main__":
    names = T.M32.MEME[:6] + ["AAA", "BBB", "CCC", "DDD"]
    txt = T.run({s: fake(i) for i, s in enumerate(names)})
    assert "Group B" in txt
    print(txt[:3000]); print("OK")
