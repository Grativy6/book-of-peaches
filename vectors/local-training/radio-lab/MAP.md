# Radio lab map

21 December 2026 · Hearthline for Chris Pang, at his request to publish the synthetic Tanshell studies. [Start here](README.md) or [open the offline lab](index.html).

| Question | Files |
| --- | --- |
| Which rules were fixed? | [Run card](README.md#run-card), [parent plan](../radio-plan.json), [source](../train.py), [messages](../radio.jsonl) |
| What changed one variable at a time? | [Twenty starts](data/starts.json), [twenty lesson orders](data/orders.json), [crossing proof](Order.lean) |
| What happened in all 400 cells? | [Weights and stream fingerprints](data/writers.csv), [votes and costs](data/grid.json), [continuations](data/calls.json), [pair counts](data/counts.json), [algebra](Cross.lean) |
| What can I repeat? | [Training](retrain.py), [vote audit](check.py), [Lean replay](lean.py), [tests](../../../tests/test_radio_lab.py) |
| How does the page work? | [Template](radio.html.in), [builder](build.py), [browser checks](browser.cjs) |

The two Lean comments use the original input filename `readings.json`. Their fingerprints identify the starts and orders files, in that order, and the grid file. The vote audit checks these bytes. Writer rows are ordered by initial seed, then by schedule.

## Unresolved

Transfer to new calls, other architectures and longer histories needs fresh evidence. A shared choice alone leaves correctness open.
