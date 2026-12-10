"""Telegram group trades check (GitHub Actions: lab44.yml). Input tg_trades.json (made by parse_tg.py from the forwarded messages).
OWNER'S RULE: NO stop loss. Liquidation IS the stop. Account Rs 1000, Rs 200 margin per trade (up to 5 open at once, cash must cover margin).
Leverage per trade = the one whose liquidation price sits where the group's stop loss was (liq distance ~ 1/lev - 0.5%); no SL posted -> 10x. Capped 1x-50x.
On real CoinDCX 5m candles: filled? (CMP = close of the post candle), which comes first: target or liquidation, minutes/candles to it.
Fee 0.08% + slippage 0.10% per side. Funding ignored. Max hold 14 days. -> lab_results/tg_check.md"""
import json, os, statistics as S, math, datetime
import numpy as np
import lab30 as L

FEE, SLIP, MM = 0.0008, 0.001, 0.005
HOLD = 14 * 288
START, MARGIN, CAP = 1000.0, 200.0, 5
FAKE = os.environ.get("FAKE") == "1"


def pair(sym):
    sym = sym.upper().replace("USDT", "").replace("/", "")
    for p in (f"B-{sym}_USDT", f"B-1000{sym}_USDT"):
        if p in PAIRS: return p
    return None


def lev_for(tr, ent):
    if tr.get("sl"):
        s = abs(ent - tr["sl"]) / ent
        return int(min(50, max(1, math.floor(1 / (s + MM)))))
    return 10


def run1(rows, tr):
    t0 = tr["t"] * 1000
    i = next((k for k, r in enumerate(rows) if r["t"] >= t0), None)
    if i is None or i + 2 >= len(rows): return None
    lg = tr["side"] == "LONG"; d = 1 if lg else -1
    e = tr.get("entry")
    if e:
        for k in range(i, min(len(rows), i + 288)):
            if rows[k]["l"] <= e <= rows[k]["h"]: i = k; break
        else: return {"fill": False, "sym": tr["sym"], "side": tr["side"], "tsig": tr["t"] * 1000, "zone": e}
    else:
        e = rows[i]["c"]
    ent = e * (1 + d * SLIP)
    lev = lev_for(tr, ent)
    liq = ent * (1 - d * (1 / lev - MM))
    tps = sorted(tr["tp"], key=lambda x: d * x)
    if d * (tps[0] - ent) <= 0: return None     # target on the wrong side of the entry price: bad levels
    out = {"fill": True, "sym": tr["sym"], "side": tr["side"], "t": rows[i]["t"], "lev": lev, "liqd": (1 / lev - MM) * 100, "ch": tr.get("ch", ""), "tsig": tr["t"] * 1000, "ent": ent, "sl": tr.get("sl"), "tps": tr["tp"], "liq": liq, "zone": tr.get("entry"), "best": {}}
    for name, tp in (("tp1", tps[0]), ("tpL", tps[-1])):
        res = None
        for k in range(i + 1, min(len(rows), i + 1 + HOLD)):
            r = rows[k]
            lq = r["l"] <= liq if lg else r["h"] >= liq
            hit = r["h"] >= tp if lg else r["l"] <= tp
            if lq: res = ("liq", liq, k - i); break          # liquidation first when both in one candle
            if hit: res = ("tp", tp, k - i); break
        if res is None:
            k = min(len(rows) - 1, i + HOLD); res = ("open", rows[k]["c"], k - i)
        if res[0] == "liq": pnl = -MARGIN
        else:
            x = res[1] * (1 - d * SLIP)
            pnl = max(MARGIN * lev * (d * (x / ent - 1) - 2 * FEE), -MARGIN)
        out["best"][name] = {"how": res[0], "candles": res[2], "mins": res[2] * 5, "pnl": pnl, "tp": tp, "tx": rows[i + res[2]]["t"], "px": res[1]}
    return out


def account(ok, tp):
    cash, openl, taken, skip, low = START, [], 0, 0, START
    for r in sorted(ok, key=lambda x: x["t"]):
        t = r["t"]
        for x in [x for x in openl if x[0] <= t]:
            cash += x[1]; openl.remove(x)
        if cash - MARGIN * len(openl) < MARGIN or len(openl) >= CAP: skip += 1; r.setdefault("acct", {})[tp] = "nahi (paise/5 ki limit)"; continue
        b = r["best"][tp]
        openl.append((t + b["mins"] * 60000, MARGIN + b["pnl"])); cash -= MARGIN; taken += 1; r.setdefault("acct", {})[tp] = "haan"
        low = min(low, cash + MARGIN * len(openl))
    return cash + sum(x[1] for x in openl), taken, skip, low


def main():
    global PAIRS
    trades = json.load(open("tg_trades.json"))
    if FAKE:
        PAIRS = {"B-AAA_USDT", "B-BBB_USDT"}
        rng = np.random.default_rng(1)
        t0 = int(L.NOW // 1000) - 20 * 86400
        for tr in trades: tr["t"] = t0 + int(tr["t"] % 500000)
        def fake(p):
            n = 25 * 288; c = 1.0 * np.exp(np.cumsum(rng.normal(0, 0.003, n)))
            return [{"t": int((L.NOW - (n - i) * 300000) // 300000 * 300000), "o": c[i], "h": c[i] * 1.002, "l": c[i] * 0.998, "c": c[i], "v": 1, "q": 1} for i in range(n)]
        L.dcx_candles = fake
    else:
        PAIRS = set(L.dcx_pairs())
        L.T0 = min(t["t"] for t in trades) * 1000 - 86400000; L.WARM = 0
    cache, res = {}, []
    for tr in trades:
        p = pair(tr["sym"])
        if not p: res.append({"sym": tr["sym"], "side": tr["side"], "tsig": tr["t"] * 1000, "skip": "CoinDCX futures par nahi"}); continue
        if p not in cache:
            try: cache[p] = L.dcx_candles(p)
            except Exception: cache[p] = []
        r = run1(cache[p], tr) if cache[p] else None
        res.append(r or {"sym": tr["sym"], "side": tr["side"], "tsig": tr["t"] * 1000, "skip": "candle data nahi / galat level"})
    ok = [r for r in res if r.get("fill")]
    nf = sum(1 for r in res if r.get("fill") is False); sk = sum(1 for r in res if "skip" in r)
    P = ["# TELEGRAM GROUP TRADES (asli CoinDCX 5m candles)" if not FAKE else "# FAKE DATA - code check only", "",
         f"- Group ne trades diye: {len(trades)} | jaanche gaye: {len(ok)} | entry nahi mili: {nf} | CoinDCX par nahi / data nahi: {sk}",
         f"- Aapka niyam: Rs {START:.0f} account, har trade me Rs {MARGIN:.0f} margin, ek saath max {CAP}. SL nahi: liquidation hi stop hai.",
         "- Leverage har trade ka alag: jahan liquidation group ke SL ki jagah par aaye. SL na ho to 10x.",
         "- Fee 0.08% + slippage 0.10% har taraf. Funding nahi joda. Max 14 din ruka.", ""]
    for tp, nm in (("tp1", "Pehla TP"), ("tpL", "Aakhri TP")):
        w = [r for r in ok if r["best"][tp]["how"] == "tp"]; q = [r for r in ok if r["best"][tp]["how"] == "liq"]; o = [r for r in ok if r["best"][tp]["how"] == "open"]
        m = [r["best"][tp]["mins"] for r in w]; cd = [r["best"][tp]["candles"] for r in w]
        bal, taken, skip, low = account(ok, tp)
        P += [f"## Target = {nm}", "", "| Kya hua | Trades |", "|---|---|",
              f"| Target mila | {len(w)} ({len(w) / max(1, len(ok)) * 100:.0f}%) |", f"| Liquidation | {len(q)} |", f"| 14 din me kuch nahi | {len(o)} |",
              f"| Target tak avg time | {S.mean(m) / 60 if m else 0:.1f} ghante ({S.mean(cd) if cd else 0:.0f} candles of 5 min) |",
              f"| Sabse jaldi / sabse der | {min(m) if m else 0} min / {max(m) / 60 if m else 0:.1f} ghante |", "",
              f"**Rs {START:.0f} ban gaye Rs {bal:,.0f}** ({bal - START:+,.0f}). Liye {taken} trades, paise na hone/5 ki limit se chhute {skip}. Sabse neeche account Rs {low:,.0f}.", ""]
    IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    ft = lambda ms: datetime.datetime.fromtimestamp(ms / 1000, IST).strftime("%d %b %I:%M %p").lstrip("0")
    pf = lambda x: f"{x:.6g}"
    allr = sorted(res, key=lambda r: r.get("tsig", 0))
    for n, r in enumerate(allr, 1): r["n"] = n
    fl = [r for r in allr if r.get("fill")]
    P += ["## Har trade ka poora hisaab (samay India ke hisaab se)", "", "### Entry", "",
          "| # | Coin | Side | Signal ka samay | Entry (candle ka samay) | Lev | Liquidation bhaav |", "|---|---|---|---|---|---|---|"]
    P += [f"| {r['n']} | {r['sym']} | {r['side']} | {ft(r['tsig'])} | {pf(r['ent'])} ({ft(r['t'])}) | {r['lev']}x | {pf(r['liq'])} |" for r in fl]
    P += ["", "### Group ke SL aur TP", "", "| # | Coin | SL | TP1 | TP2 | TP3 | TP4 |", "|---|---|---|---|---|---|---|"]
    for r in fl:
        tp = [pf(x) for x in r["tps"]][:4] + ["-"] * 4
        P.append(f"| {r['n']} | {r['sym']} | {pf(r['sl']) if r['sl'] else '-'} | {tp[0]} | {tp[1]} | {tp[2]} | {tp[3]} |")
    HW = {"tp": "TP mila", "liq": "Liquidation", "open": "14 din band"}
    for tp, nm in (("tp1", "pehla TP"), ("tpL", "aakhri TP")):
        P += ["", f"### Exit ({nm})", "", "| # | Coin | Exit ka samay | Exit bhaav | Natija | Kitna time | Rs | Account me liya? |", "|---|---|---|---|---|---|---|---|"]
        for r in fl:
            b = r["best"][tp]
            P.append(f"| {r['n']} | {r['sym']} | {ft(b['tx'])} | {pf(b['px'])} | {HW[b['how']]} | {b['mins'] / 60:.1f} ghante | {b['pnl']:+.0f} | {r.get('acct', {}).get(tp, '-')} |")
    P += ["", "### Jo trade liye hi nahi gaye", "", "| # | Coin | Side | Signal ka samay | Wajah |", "|---|---|---|---|---|"]
    for r in allr:
        if r.get("fill"): continue
        why = f"entry bhaav {pf(r['zone'])} 24 ghante me chhua hi nahi" if r.get("fill") is False else r.get("skip", "-")
        P.append(f"| {r['n']} | {r['sym']} | {r['side']} | {ft(r['tsig'])} | {why} |")
    os.makedirs("lab_results", exist_ok=True)
    open("lab_results/" + ("tg_check_fake.md" if FAKE else "tg_check.md"), "w", encoding="utf-8").write("\n".join(P) + "\n")
    print("\n".join(P))


if __name__ == "__main__":
    main()
