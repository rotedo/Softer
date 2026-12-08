"""Channel-trade checker (GitHub Actions: lab44.yml). Input: tg_trades.json = [{"sym":"BTC","side":"LONG","t":unix_seconds,"entry":..,"sl":..,"tp":[..],"lev":10,"ch":"name"}]
For each posted trade, on real CoinDCX 5m candles: did it fill (entry touched within 24h; no entry price = market at post time), did it hit SL or the first / last TP, how long it took.
Money (account Rs 10,000, cross margin, fee 0.08% + slippage 0.10% per side):
 A) Rs 200 margin per trade at 5x   B) Rs 200 margin at the leverage written in the post   C) risk Rs 200 per trade (position = 200 / stop distance, so the stop = Rs 200 loss)
-> lab_results/tg_check.md"""
import json, os, statistics as S
import lab30 as L

FEE, SLIP, HOLD = 0.0008, 0.001, 72 * 12
ACC = 10000.0


def pair(sym):
    sym = sym.upper().replace("USDT", "").replace("/", "")
    for p in (f"B-{sym}_USDT", f"B-1000{sym}_USDT"):
        if p in PAIRS: return p
    return None


def run1(rows, tr):
    t0 = tr["t"] * 1000
    i = next((k for k, r in enumerate(rows) if r["t"] >= t0), None)
    if i is None or i + 2 >= len(rows): return None
    lg = tr["side"] == "LONG"; d = 1 if lg else -1
    e = tr.get("entry")
    if e:
        for k in range(i, min(len(rows), i + 288)):
            if rows[k]["l"] <= e <= rows[k]["h"]: i = k; break
        else: return {"fill": False}
    else:
        e = rows[i]["c"]
    ent = e * (1 + d * SLIP); sl = tr["sl"]; tps = sorted(tr["tp"], key=lambda x: d * x)
    out = {"fill": True, "e": ent, "mins": None}
    risk = d * (ent - sl) / ent
    if risk <= 0.001: return None
    best = {}
    for name, tp in (("tp1", tps[0]), ("tpL", tps[-1])):
        res = None
        for k in range(i + 1, min(len(rows), i + 1 + HOLD)):
            r = rows[k]
            ws = r["l"] <= sl if lg else r["h"] >= sl
            wt = r["h"] >= tp if lg else r["l"] <= tp
            if ws and not wt or ws and wt: res = ("sl", sl, (k - i) * 5); break
            if wt: res = ("tp", tp, (k - i) * 5); break
        if res is None: res = ("time", rows[min(len(rows) - 1, i + HOLD)]["c"], HOLD * 5)
        x = res[1] * (1 - d * SLIP)
        ret = d * (x / ent - 1) - 2 * FEE
        best[name] = {"how": res[0], "mins": res[2], "ret": ret}
    out.update(risk=risk, best=best, lev=tr.get("lev") or 5, sym=tr["sym"], side=tr["side"], t=tr["t"], ch=tr.get("ch", ""))
    return out


def main():
    global PAIRS
    PAIRS = set(L.dcx_pairs())
    trades = json.load(open("tg_trades.json"))
    L.T0 = min(t["t"] for t in trades) * 1000 - 86400000; L.WARM = 0
    cache, res = {}, []
    for tr in trades:
        p = pair(tr["sym"])
        if not p: res.append({"sym": tr["sym"], "skip": "not on CoinDCX futures"}); continue
        if p not in cache:
            try: cache[p] = L.dcx_candles(p)
            except Exception: cache[p] = []
        r = run1(cache[p], tr) if cache[p] else None
        res.append(r or {"sym": tr["sym"], "skip": "no candle data / bad levels"})
    ok = [r for r in res if r.get("fill")]
    P = ["# CHANNEL TRADES CHECK (real CoinDCX 5m candles)", "", f"Posted trades: {len(trades)} | checked: {len(ok)} | not filled: {sum(1 for r in res if r.get('fill') is False)} | skipped: {sum(1 for r in res if 'skip' in r)}", ""]
    for tp in ("tp1", "tpL"):
        P += [f"## Target = {'first TP' if tp == 'tp1' else 'last TP'}", "", "| | Trades | Hit target | Hit stop | Time-out | Avg min to target | Min | Max |", "|---|---|---|---|---|---|---|---|"]
        w = [r for r in ok if r["best"][tp]["how"] == "tp"]; l = [r for r in ok if r["best"][tp]["how"] == "sl"]; o = [r for r in ok if r["best"][tp]["how"] == "time"]
        m = [r["best"][tp]["mins"] for r in w]
        P.append(f"| all | {len(ok)} | {len(w)} ({len(w)/max(1,len(ok))*100:.0f}%) | {len(l)} | {len(o)} | {S.mean(m) if m else 0:.0f} | {min(m) if m else 0} | {max(m) if m else 0} |")
        P.append("")
        P += ["| Money method (account Rs 10,000) | End balance | Total | Worst drawdown |", "|---|---|---|---|"]
        for name in ("A: Rs200 margin, 5x", "B: Rs200 margin, posted leverage", "C: risk Rs200, stop = Rs200 loss"):
            eq, pk, dd = ACC, ACC, 0
            for r in sorted(ok, key=lambda x: x["t"]):
                ret = r["best"][tp]["ret"]
                if name[0] == "A": pnl = 200 * 5 * ret
                elif name[0] == "B": pnl = 200 * r["lev"] * ret
                else: pnl = 200 / r["risk"] * ret
                pnl = max(pnl, -200 * (1.2 if name[0] == "C" else 1e9)) if name[0] == "C" else max(pnl, -200)   # margin trades cannot lose more than the Rs200 margin
                eq += pnl; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
            P.append(f"| {name} | Rs {eq:,.0f} | {eq-ACC:+,.0f} | {dd*100:.0f}% |")
        P.append("")
    P += ["## Per trade", "", "| Coin | Side | Channel | Result (first TP) | Minutes | Stop % | Lev |", "|---|---|---|---|---|---|---|"]
    P += [f"| {r['sym']} | {r['side']} | {r['ch']} | {r['best']['tp1']['how']} | {r['best']['tp1']['mins']} | {r['risk']*100:.1f}% | {r['lev']} |" for r in ok]
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/tg_check.md", "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("\n".join(P))


if __name__ == "__main__":
    main()
