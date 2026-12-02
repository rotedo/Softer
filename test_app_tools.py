import app_tools as T, agents, market_assistant as MA
rows = [{"sym": "AAA", "px": 1.0, "c5": 1, "c15": 2, "c60": 5, "c240": 6, "c1440": 9, "vx": 6, "q24": 5e6, "f1": 90000, "f4": 100000, "f24": 120000, "up_lo": 10},
        {"sym": "BBB", "px": 2.0, "c5": 0, "c15": 0, "c60": -1, "c240": 1, "c1440": 2, "vx": 1, "q24": 4e6, "f1": -5000, "f4": -9000, "f24": -2000, "up_lo": 50}]
T._rows = lambda: rows
assert T.board(None, sort="vx")[0]["sym"] == "AAA"
assert T.coin(None, sym="bbbusdt")["sym"] == "BBB"
assert [r["sym"] for r in T.unusual(None)] == ["AAA"]
assert T.money_flow(None, kind="sudden")[0]["sym"] == "AAA" and T.money_flow(None, kind="out")[0]["sym"] == "BBB"
assert isinstance(T.pattern_list(None), list) and T.lab_list(None) is not None
assert T.lab_read(None, name="../x.md") == "file not found, call lab_list first"
for n in T.TOOLS: assert n in T.DOC, n
assert all(n in agents.TOOLS for n in T.TOOLS)
assert MA.wants_analyst("narrative win rate dikhao") and MA.wants_analyst("backtest chalao") and not MA.wants_analyst("suggest meme coins")
import market_live
market_live.view = lambda: {"rows": rows, "age_s": 5, "warming": False, "coins": 2}
u = T.unusual_page()
assert [x["sym"] for x in u["rows"]] == ["AAA"] and u["rows"][0]["tag"] == "EARLY" and len(u["rows"][0]["why"]) >= 2, u
print("APP TOOLS OK")
