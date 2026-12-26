# One rule, two signed choices

[Book of PEACHES](../../README.md) · [B44 · One line twice](https://github.com/Grativy6/lean-peaches/blob/16c6476bc9da068ba4a33b6ad6de3ee437c51947/examples/baskets/one-line-twice/README.md) · [Peachédex #213](https://github.com/Grativy6/lean-peaches/blob/main/peachedex/guide/213.md)

A buyer asks for **choice 29**. You receive an authentic test stamp saying that C or E has to go before the broad quote. Does the answer identify the requested choice?

| Signed example | Plate | Cut | Finish | Delivery | Names on the rule |
| --- | --- | --- | --- | --- | --- |
| [27](27.floor.json) | E | C | C | E | C or E |
| [29](29.floor.json) | E | C | E | E | C or E |

Both declarations name the same [review file](review.json) and reach the same rule. The choice for finish differs. Accepting 27 in place of 29 would lose a distinction the buyer explicitly requested.

## Replay the check

With the [reference checker](../../README.md#try-the-checker) installed, run from the repository root.

~~~sh
peaches-check stamp vectors/one-line-twice/27.floor.json
peaches-check stamp vectors/one-line-twice/29.floor.json
python -m pytest -q tests/test_one_line_twice.py
~~~

The first two commands return `VALID_FLOOR_STRUCTURE_AND_SIGNATURE`. The [test](../../tests/test_one_line_twice.py) separately compares the named artifact with its bytes, enumerates the 36 choices, checks both paths and rejects substitution in both directions. Choices are numbered from zero, with delivery changing fastest. The proof of the underlying count is in [Lean](https://github.com/Grativy6/lean-peaches/blob/16c6476bc9da068ba4a33b6ad6de3ee437c51947/examples/baskets/one-line-twice/lean/Overcount.lean) and [Rocq](https://github.com/Grativy6/lean-peaches/blob/16c6476bc9da068ba4a33b6ad6de3ee437c51947/examples/baskets/one-line-twice/rocq/Overcount.v).

## Scope

The local subject is a byte-identical copy of [the paired review](https://github.com/Grativy6/lean-peaches/blob/16c6476bc9da068ba4a33b6ad6de3ee437c51947/examples/baskets/one-line-twice/examples/demo/review.json). One synthetic issuer made both declarations using a disposable test key. The times are fixture values. The declarations grant no permissions. No private signing material is included. These examples use the optional [working terms convention](https://github.com/Grativy6/lean-peaches/tree/main/interop). They leave [Floor v1](../../FLOOR.md) and the founding records unchanged.
