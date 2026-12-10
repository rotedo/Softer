"""Turns forwarded Telegram messages (tg_inbox/messages.json from branch tg-inbox) into tg_trades.json for lab44.
Understands the 'ALPHA CRYPTO SIGNALS' style: SHORT/LONG, $COIN/USDT, ENTRY ZONE (CMP or price), LEVERAGE, TP1..TPn, STOP LOSS.
Messages that are only an image (or that it cannot read) are listed in lab_results/tg_unparsed.md so they can be read by eye."""
import json, os, re, sys

NUM = r"([0-9]*\.[0-9]+|[0-9]+)"


def parse(text):
    u = text.upper()
    m = re.search(r"\b(LONG|SHORT|BUY|SELL)\b", u)
    c = re.search(r"\$?\b([A-Z0-9]{1,15})\s*/\s*USDT", u) or re.search(r"#?\b([A-Z0-9]{2,15})USDT\b", u)
    if not (m and c): return None
    side = "LONG" if m.group(1) in ("LONG", "BUY") else "SHORT"
    tps = [float(x[1]) for x in re.findall(r"\bTP\s*(\d)\s*[:\-=]?\s*" + NUM, u)]
    if not tps: return None
    sl = re.search(r"(?:STOP\s*LOSS|\bSL\b)\s*[:\-=]?\s*" + NUM, u)
    ent = None
    em = re.search(r"ENTRY(.*?)(?:LEVERAGE|TAKE PROFIT|TARGET|\bTP\s*\d|STOP|\bSL\b|$)", u, re.S)
    if em and not re.search(r"CMP|MARKET|NOW", em.group(1)):
        seg = em.group(1)
        nums = [float(x) for x in re.findall(r"[:=\-\u2013]\s*" + NUM, seg)] or [float(x) for x in re.findall(r"[0-9]*\.[0-9]+", seg)]
        if nums: ent = sum(nums) / len(nums)      # two entry levels -> their average
    lv = re.search(r"(\d+)\s*X", u)
    return {"sym": c.group(1), "side": side, "entry": ent, "sl": float(sl.group(1)) if sl else None, "tp": tps, "lev": int(lv.group(1)) if lv else None}


def main(src="messages.json", out="tg_trades.json"):
    msgs = json.load(open(src, encoding="utf-8"))
    trades, bad, seen = [], [], set()
    for e in msgs:
        tr = parse(e.get("text") or "") if e.get("text") else None
        if not tr:
            bad.append(e); continue
        tr.update(t=int(e["t"]), ch=e.get("from", ""))
        k = (tr["sym"], tr["side"], tr["t"])
        if k in seen: continue
        seen.add(k); trades.append(tr)
    json.dump(trades, open(out, "w"), indent=1)
    os.makedirs("lab_results", exist_ok=True)
    L = ["# Telegram messages jo trade ki tarah nahi padhe gaye", "", f"Trades padhe gaye: {len(trades)} | nahi padhe: {len(bad)} (zyadatar sirf image)", "",
         "| Time (unix) | Image | Text shuru |", "|---|---|---|"]
    L += [f"| {e.get('t')} | {e.get('img') or ('haan' if e.get('photo') else '-')} | {(e.get('text') or '')[:60].replace('|', '/').replace(chr(10), ' ')} |" for e in bad[:60]]
    open("lab_results/tg_unparsed.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("trades", len(trades), "unparsed", len(bad))


if __name__ == "__main__":
    main(*sys.argv[1:])
