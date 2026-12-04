"""MEME COIN strategy search on REAL data (GitHub Actions only: lab32.yml). 90 days, 3 blocks of 30 days. A setup is CHOSEN on blocks 1+2 only (must earn in both),
then judged on block 3. Long and short, target 10%, SL 2-4%, Rs 400 margin, 5x. Extra filter: BTC 24h move. Writes lab_results/meme_strategy.md"""
import bisect, os, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np
import lab30 as L
S = L.S10

MEME = ("DOGE 1000SHIB 1000PEPE 1000BONK 1000FLOKI WIF BOME MEME POPCAT BRETT TURBO NEIRO MOODENG PNUT GOAT ACT MEW PENGU FARTCOIN SPX TRUMP 1MBABYDOGE GIGGLE JELLYJELLY "
        "PIPPIN GRIFFAIN ZEREBRO MUBARAK BROCCOLI714 TST BAN DOGS NOT HMSTR PEOPLE 1000CAT 1000CHEEMS DEGEN MYRO CHILLGUY USELESS 4 MARSCOIN SWARMS").split()
DAYS = 90
L.T0 = L.NOW - DAYS * L.DAY
L.LEV10 = 5.0
B1, B2 = L.T0 + 30 * L.DAY, L.T0 + 60 * L.DAY
BTCF = ("BTC koi bhi", "BTC 24h usi taraf", "BTC 24h ulti taraf")


def load(pair):
    try:
        rows = L.dcx_candles(pair)
        for r in rows:
            r.update(tb=r["v"] * 0.5, n=0, oi=None, fr=None, bn=False)
        return pair[2:-5], rows if len(rows) > 3000 else None
    except Exception as e:
        print("fail", pair, str(e)[:80])
        return pair[2:-5], None


def search(data, btc):
    """data: sym -> (events, cache); btc: 5m rows. -> report text"""
    bt = [r["t"] for r in btc]

    def bch(t):
        i = bisect.bisect_right(bt, t) - 1
        return btc[i]["c"] / btc[i - 288]["c"] - 1 if i >= 288 else 0.0
    keys = sorted({k for ev, _ in data.values() for k in ev if k[1] != "rnd"})
    found, tried = [], 0
    for key in keys:
        side = key[0]
        d = 1 if side == "LONG" else -1
        for vg in S.VOLG:
            for lq in S.LIQG:
                for rg in S.RNGG:
                    base = L.sel10(data, key, vg, lq, rg)
                    ch = [bch(t) * d for t, _, _ in base]
                    for bf in range(3):
                        tried += 1
                        sel = base if bf == 0 else [e for e, c in zip(base, ch) if (c > 0) == (bf == 1)]
                        if len(sel) < 30:
                            continue
                        t = np.array([e[0] for e in sel])
                        m1, m2, m3 = t < B1, (t >= B1) & (t < B2), t >= B2
                        if min(m1.sum(), m2.sum()) < 10 or m3.sum() < 5:
                            continue
                        M = np.stack([data[s][1][(side, j)][1] for _, s, j in sel])
                        R = np.stack([data[s][1][(side, j)][3] for _, s, j in sel])
                        score = np.minimum(M[m1].mean(0), M[m2].mean(0))
                        x = int(score.argmax())
                        if score[x] <= 0:
                            continue
                        p = M[:, x]
                        eq = np.cumsum(p)
                        found.append({"key": key, "g": (vg, lq, rg, bf), "x": x, "score": float(score[x]), "n": len(p), "win": 100 * float((p > 0).mean()),
                                      "tp": 100 * float((R[:, x] == 1).mean()), "net": float(p.sum()), "b": [float(p[m].mean()) for m in (m1, m2, m3)],
                                      "n3": int(m3.sum()), "dd": float(np.max(np.maximum.accumulate(np.maximum(eq, 0)) - eq)), "sel": sel})
    found.sort(key=lambda r: -r["score"])
    top, got = [], set()
    for r in found:  # one version per indicator+time+side
        if r["key"] not in got and len(top) < 20:
            got.add(r["key"])
            top.append(r)
    held = [r for r in found if r["b"][2] > 0]
    name = lambda r: "%s %s %s, volume %sx+, 24h range %d%%+, 24h trade $%gM+, %s, %s" % (r["key"][0], r["key"][2], r["key"][1], r["g"][0], r["g"][2] * 100, r["g"][1] / 1e6, BTCF[r["g"][3]], S.var_name(r["x"]))
    P = ["# MEME COIN STRATEGY: 90 din ka real test", "",
         f"{len(data)} meme coins | {tried:,} filter setups x {len(S.VAR10)} SL/trail = {tried*len(S.VAR10):,} combinations | Rs 400, 5x, fee + slippage kata hua",
         f"- Din 1-30 aur 31-60 dono me profit: {len(found)} setups", f"- Unme se din 61-90 (naya data) me bhi profit: {len(held)} ({100*len(held)/max(1,len(found)):.0f}%)",
         f"- Top 20 (din 1-60 se chune) ka din 61-90 ausat: har trade Rs {np.mean([r['b'][2] for r in top]) if top else 0:+.1f}"]
    for side in ("LONG", "SHORT"):
        rs = L.sel10(data, (side, "rnd", "RANDOM_entry"), 0, 1e6, 0.0)
        if rs:
            P.append(f"- Bina indicator random {side} (SL 3%): har trade Rs {np.mean([data[s][1][(side, j)][1][2] for _, s, j in rs]):+.1f}")
    P += ["", "## Top 20 setups", "", "| Setup | Trades | Jeet | Din 1-30 Rs/trade | Din 31-60 | Din 61-90 (naya) | Net Rs | Sabse badi girawat |", "|---|---|---|---|---|---|---|---|"]
    P += [f"| {name(r)} | {r['n']} | {r['win']:.0f}% | {r['b'][0]:+.0f} | {r['b'][1]:+.0f} | {r['b'][2]:+.0f} ({r['n3']}) | {r['net']:+,.0f} | {r['dd']:,.0f} |" for r in top]
    best = next((r for r in top if r["b"][2] > 0 and r["n3"] >= 10), None)
    if best:
        P += ["", "## Chuna hua setup", "", f"- {name(best)}", f"- 90 din me {best['n']} trade (hafte me ~{best['n']/13:.1f}), jeet {best['win']:.0f}%, 10% target {best['tp']:.0f}% baar",
              f"- Net Rs {best['net']:+,.0f}, beech me girawat Rs {best['dd']:,.0f}",
              "- Chetavni: ye top 20 me se din 61-90 dekh kar uthaya hai. Pehle 2-4 hafte bina paise ke check karo.", "", "## Iske aakhri 25 trade", "", "| Signal | Coin | Trade Rs |", "|---|---|---|"]
        P += [f"| {L.ist(t + L.STEP)} | {s} | {data[s][1][(best['key'][0], j)][1][best['x']]:+.0f} |" for t, s, j in best["sel"][-25:][::-1]]
    else:
        P += ["", "## Faisla", "", "- Top 20 me se koi setup naye data par bharose layak nahi nikla. Is par paisa mat lagao."]
    return "\n".join(P) + "\n"


def main():
    have = set(L.dcx_pairs())
    pairs = [p for p in (f"B-{s}_USDT" for s in MEME) if p in have]
    with ThreadPoolExecutor(4) as ex:
        raw = {s: r for s, r in ex.map(load, pairs + ["B-BTC_USDT"]) if r}
    btc = raw.pop("BTC")
    if len(raw) < int(os.environ.get("L32_MIN", 15)):
        raise RuntimeError(f"only {len(raw)} meme coins loaded")
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        data = {s: (ev, c) for s, ev, c in ex.map(L.work10, list(raw.items()))}
    txt = search(data, btc)
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/meme_strategy.md", "w", encoding="utf-8").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
