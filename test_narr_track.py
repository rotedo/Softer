import tempfile, os, json, time, store
store.reset_for_tests(os.path.join(tempfile.mkdtemp(), "a.db"))
import narr_track as N
T = 1_000_000_000
N.record("ai", "AI", 5, [{"sym": "AAA", "px": 100.0, "c60": 1}, {"sym": "BBB", "px": 10.0, "c60": 0}, {"sym": "CCC", "px": 5.0}], now=T)
N.record("ai", "AI", 5, [{"sym": "AAA", "px": 101.0}], now=T + 900)  # same narrative within 24h: no second event
d = store.db()
assert d.execute("select count(*) from narr_events").fetchone()[0] == 1
def mk(f):  # candles every 15m from T-1d to T+3d; f(t)->price
    out = []
    for t in range(T - 86400, T + 3 * 86400 + 900, 900):
        p = f(t); out.append([t, p, p * 1.001, p * 0.999, p, 1000])
    return out
def fetch(pair, a, b, res):
    s = pair[2:-5]
    if s == "AAA": return mk(lambda t: 100 if t < T + 6 * 3600 else 100 + min(150, (t - T - 6 * 3600) / 3600 * 5))  # starts 6h AFTER entry -> early win
    if s == "BBB": return mk(lambda t: 10 * (1 + 0.5 * min(1, max(0, (t - (T - 86400)) / 80000))) if t < T else 10 * 1.5)  # ran before, flat after
    raise RuntimeError("x")
N.refresh(now=T + 4 * 86400, fetch=fetch)
r = N.winrate(days=10**5, start=False)
assert r["counts"]["early_win"] == 1 and r["win_rate"] == 100.0, r
ev = r["events"][0]; assert ev["best"]["sym"] == "AAA" and ev["best"]["lead_h"] > 5, ev
# late win / ran before / no pump via classify
assert N.classify({"gain_after": 250, "pre_move": 8}) == "late_win"
assert N.classify({"gain_after": 3, "pre_move": 40}) == "ran_before"
assert N.classify({"gain_after": 3, "pre_move": 1}) == "no_pump"
assert N.coin_days("AAA", 10**5)[0]["narrative"] == "ai"
r40 = N.winrate(days=10**5, start=False, win=200)  # AAA gained ~150% -> fails a 200% line
assert r40["counts"]["early_win"] == 0 and r40["win_rate"] == 0.0 and r40["win_line"] == 200, r40
assert N.winrate(days=10**5, start=False, win=40)["events"][0]["n_movers"] == 2
print("NARR TRACK OK")
