# Two questions, one answer

[Book of PEACHES](../../README.md) · [Try the handoff in CLEAN](https://github.com/Grativy6/clean-peaches#which-question-was-asked) · [Proofs in Lean](https://github.com/Grativy6/lean-peaches/tree/main/examples/handoff)

Suppose a reader receives the [eight squares](packet.json) **24, 62, 17, 52, 7, 45, 69, 765**. Two different experiments give those exact numbers. Which one was recorded?

Both [Porch](porch.floor.json) and [Dust](dust.floor.json) use the same synthetic issuer, the same claim, the same claimed time and the same digest of the measurement file. They sign different allocation pairs for the eighth comparison. Each allocation lists the numbers of cancelling pairs on A, B, C and D. Each side uses eight pairs, plus one unmatched positive mark on A.

| Record | First allocation | Second allocation | Difference | Eighth square |
| --- | --- | --- | --- | ---: |
| Porch | 5, 2, 0, 1 | 4, 0, 4, 0 | 1, 2, −4, 1 | 765 |
| Dust | 1, 7, 0, 0 | 0, 0, 3, 5 | 1, 7, −3, −5 | 765 |

The coordinate axes are perpendicular, with squared lengths 17, 7 and 45. D is the origin. The calculations are **17 + 4 × 7 + 16 × 45** and **17 + 49 × 7 + 9 × 45**.

## Verify the experiment

From the checkout with the reference checker installed, run

```sh
peaches-check stamp vectors/which-question/porch.floor.json
peaches-check stamp vectors/which-question/dust.floor.json
python -m pytest -q tests/test_which_question.py
```

Both stamps should give `VALID_FLOOR_STRUCTURE_AND_SIGNATURE`. The [test](../../tests/test_which_question.py) checks the exact artifact digest, reconstructs both questions from the signed working terms and swaps the declarations. The swap fails verification.

The public test key represents no person. Its private counterpart was created for this fixture and discarded. Both times are fictional and permissions are empty. The decision fields contain text, including two JSON arrays written as strings. They use the [working terms example](https://github.com/Grativy6/lean-peaches/tree/main/interop). The Book verifies the declaration. Identifying what was actually measured at the source requires separate evidence. Floor v1 is unchanged.
