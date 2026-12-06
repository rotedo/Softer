"""Replay data v2: 5-minute candles around each of the 10 replay trades (3 days before the signal, 3.3 days after) so the app chart can show 5m/15m/1h/4h.
Keeps the same 10 trades (lab_results/replay_trades.json); only fetches the candles. Real CoinDCX data."""
import json
import lab30 as L, lab32 as M32

L.T0 = L.NOW - 40 * L.DAY
L.WARM = 0
D = json.load(open("lab_results/replay_trades.json"))
out = []
for t in D["trades"]:
    n = L.TFS[t["tf"]]
    sig = t["bars"][t["ei"]][0] + n * L.STEP          # close time of the signal bar
    _, rows = M32.load(f"B-{t['sym']}_USDT")
    if not rows: raise RuntimeError("no candles for " + t["sym"])
    m5 = [[r["t"], r["o"], r["h"], r["l"], r["c"]] for r in rows if sig - 3 * L.DAY <= r["t"] <= sig + 3.3 * L.DAY]
    t = dict(t, sig=sig, m5=m5)
    t.pop("bars", None)
    out.append(t)
    print(t["id"], t["sym"], len(m5))
json.dump({"made": D["made"], "v": 2, "trades": out}, open("lab_results/replay_trades.json", "w"), separators=(",", ":"))
