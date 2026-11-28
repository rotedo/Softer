# multi1  FAILED
```
Traceback (most recent call last):
  File "/home/runner/work/Softer/Softer/pump_lab.py", line 471, in main
    text = f"# {name}  (multi)\n```\n{swing(job, multi=True)}\n```\n(took {time.time() - t0:.0f}s; real data: CoinDCX candles for your coins, Binance Vision for the rest)"
                                      ^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/Softer/Softer/pump_lab.py", line 358, in swing
    return (MU if multi else SW).run(his, uni, folds, notes)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/Softer/Softer/pump_multi.py", line 300, in run
    evG = {f: [e for s, c in uni.items() if folds[s] == f for e in build(s, c)] for f in "AB"}
                                                                   ^^^^^^^^^^^
  File "/home/runner/work/Softer/Softer/pump_multi.py", line 240, in build
    T = triggers(c)
        ^^^^^^^^^^^
  File "/home/runner/work/Softer/Softer/pump_multi.py", line 202, in triggers
    put("flow_oi_jump3pct", "order_flow", [has_oi and i > 5 and c[i - 4]["oi"] > 0 and c[i]["oi"] / c[i - 4]["oi"] >= 1.03 > c[i - 1]["oi"] / c[i - 5]["oi"] for i in range(n)])
                                                                                                                             ~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~
ZeroDivisionError: float division by zero

```