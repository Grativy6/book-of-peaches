# 400 on the air

[Book](../../../README.md) · [One writer](../README.md) · [Offline lab](index.html) · [File guide](MAP.md)

Give twenty tiny radio writers the same lessons in the same order. Change their initial weights. Then turn the experiment around. Give twenty writers identical weights and shuffle only the order of their lessons.

**Which group agrees more often?** Save [index.html](index.html) and open it locally. Pick a square and try `north to `. Switch between every position and each context once. Every writer keeps the same answers. The ranking changes.

## Two controls, one shared writer

In the first column we vary the initial seed from 1 through 20. In row 19 we vary the lesson schedule from 1 through 20. Start 19 on schedule 1 belongs to both experiments and reproduces the [original recipe](../radio-plan.json). There are 39 different fits across the controls. All 39 also appear in the larger grid.

We show each writer the actual preceding five symbols, padding at the beginning of a call. We count its most likely next symbol, including the end marker. A match means that two writers made the same choice. They may both be wrong.

| At the end of pass 12 | Different starts | Different schedules |
| --- | ---: | ---: |
| All 126 decisions, 190 pairs each | 22,829 / 23,940 (95.36%) | 22,275 / 23,940 (93.05%) |
| Each of 86 contexts once | 15,229 / 16,340 (93.20%) | 15,359 / 16,340 (94.00%) |

The repeated contexts contribute zero extra disagreements in column 1 and 684 in row 19. Give each first occurrence weight 1 and each repetition weight *r*. The two disagreement counts become 1,111 and 981 + 684*r*. They meet at **65/342**. [Order.lean](Order.lean) checks the table of vote multiplicities and both sides of this crossover for nonnegative rational weights.

## Cross every start with every schedule

Across the grid the writers agree unanimously at 97 of 126 positions. All 400 are wrong together at three. Select **Unseen contexts**. Over those 23 positions, changing the schedule with the start fixed gives 3,973 more pair matches than changing the start with the schedule fixed. Of that net gain, 697 are shared hits and **3,276 are shared misses**. Each comparison includes 20 groups of 190 pairs per position.

There is also a question that requires the full grid. How much variation in the top choice belongs to the starting weights, the lesson order, or the way the two work together?

| Component | Integer units | Share |
| --- | ---: | ---: |
| Start | 186,737 | 19.68% |
| Order | 437,797 | 46.14% |
| Interaction | 324,383 | 34.18% |

### How to check the arithmetic

At each position represent a vote by a vector with a single one in its chosen slot. Two different votes have squared distance 2. For a group of *n* vectors, the sum of squared distances from the group mean equals the sum over unordered pairs divided by *n*. Expanding both sums gives the same expression, the sum of squared lengths minus *n* times the squared length of the mean.

In this balanced grid, subtract the grand mean. Each remaining vector is the sum of a row effect (row mean minus grand mean), a column effect, and a residual. The effects sum to zero along their own axes and the residual sums to zero in every row and column. All cross terms vanish when summed over the grid. The residual is the interaction.

Multiply the sums of squares by 200. Pooling all positions, write *T* for disagreements across all 400 writers, *X* for disagreements within columns and *Y* for disagreements within rows. The common scale gives 200 × 2 / 400 = 1 for the full grid and 200 × 2 / 20 = 20 within groups.

- Start + order + interaction = *T* = 948,917.
- Start + interaction = 20*X*, with *X* = 25,556.
- Order + interaction = 20*Y*, with *Y* = 38,109.

[Cross.lean](Cross.lean) proves that these equations and the three component formulas imply one another and checks the measured solution. The vector argument above, training, vote extraction and pairing are outside Lean. Both proof readers consume the same export per file.

## Run card

The [32 invented calls](../radio.jsonl) give 24 training calls, 4 development calls and 4 test calls. We use the same [trainer](../train.py), five-symbol window, 22 symbols, 24 hidden units and step size 0.04 throughout. All fits start from fresh weights. For schedule *j*, pass *e* shuffles the training calls with seed 19 + 12(*j* − 1) + *e*, starting from the original order each time. Both indices start at 1. Character order within each call is fixed. Every fit makes 9,660 updates.

The primary comparison uses pass 12. A second view uses each writer’s earliest minimum development cost. Test cost includes all 126 targets divided by 122 text characters, in bits per character. A lower value is better. The selected checkpoint has lower test cost in 396 of 400 cells. In the fixed-pass view 94 of 190 pairs of schedules change their cost ordering across starts. These are descriptive results for these calls, seeds and rules. Reusing the test calls for exploration makes them familiar to the investigators.

The four free continuations feed the chosen outputs back into the writer. Greedy decoding takes the highest probability. Matched sampling restarts the same random stream at seed 19 for each opening, up to 120 draws or the first end marker. Neither mode changes the held-out votes.

## Reproduce it

From this directory with Python 3.11 or newer and the standard library, run any of the following.

```sh
python -B check.py
python -B build.py --check
python -B retrain.py one --seed 19 --schedule 1
python -B retrain.py starts
python -B retrain.py orders
python -B retrain.py controls --workers 2
python -B retrain.py all --workers 4
```

The first command recomputes the pair counts from saved votes and checks their connection to both Lean files. The second rebuilds the offline lab in memory. The others train fresh writers and compare the initial weights, lesson streams, selected passes, votes, test costs (absolute tolerance 10⁻¹²) and continuations. Place a file named `STOP` beside the script to interrupt training. A new run starts fresh.

For a byte-level test add `--strict`. On Windows with CPython 3.12.14 the full replay matched 800 of 800 weight snapshots, 100,800 votes and 6,400 continuations. A Linux control reproduced all 252 votes and 16 continuations for the reference writer with different serialized weight bytes. The tool reports this distinction. Floating-point implementations can also affect predictions.

Optional checks use Lean 4.37.0-rc1 with `leanexport`, `leanchecker` and `lean4lean` on the path, or Node with Playwright and Chrome.

```sh
python -B lean.py
node browser.cjs
```

The [signed example](../radio-plan.floor.json) covers the original single-writer plan. The three studies here are unsigned. Their evidence lets a reader rerun the measurements and decide whether the same question matters on another set of calls.
