# Two keys signed the same mistake

[Try the experiment in CLEAN PEACHES](https://github.com/Grativy6/clean-peaches#did-anyone-check-17-twice) · [Follow the proof in Lean](https://github.com/Grativy6/lean-peaches/tree/main/examples/two-readings) · [Book of PEACHES](../../README.md)

Two desks report whether 17 is prime. Two **reviewers** then judge whether the desks documented a second matching check. The reviewers sign one answer sheet covering [four histories](reports.json). They make the same mistake on purpose.

| History | Reviewers both signed | Follow the reports |
| --- | --- | --- |
| fresh | yes | Separate calculations agree. |
| dissent | no | The two answers differ. |
| copy | yes | B quotes a ledger that quotes A. Count one calculation. |
| missing | open | B's source is unknown. |

## Reproduce the surprise

With the [reference checker](../../README.md#try-the-checker) installed, run from the Book root.

```sh
peaches-check stamp vectors/seventeen/left.floor.json
peaches-check stamp vectors/seventeen/right.floor.json
```

Both return `VALID_FLOOR_STRUCTURE_AND_SIGNATURE`. Compare the [left](left.floor.json) and [right](right.floor.json) envelopes. Their issuer keys differ. The declaration bytes are identical. They name the SHA-256 of the **exact bytes** of `reports.json` in this directory. The signed decisions concern a second matching check. Neither reviewer was asked to decide whether 17 is prime.

The stamps use the optional [working terms profile](https://github.com/Grativy6/lean-peaches/tree/main/interop). The [test](../../tests/test_seventeen.py) checks both signatures, the file digest and the deliberate error in this fixture. The [three-repo replay](https://github.com/Grativy6/lean-peaches/blob/main/interop/seventeen.py) compares those decisions with the evidence. A change to the subject file can break the digest match without changing either signature.

## Scope

These are synthetic examples made with two disposable Ed25519 keys. The claimed time is a fixture value. Neither key represents a person, organization, or founding record. No private keys are included. The permission fields are empty. The file preserves a teaching copy of CLEAN's [four original cases](https://github.com/Grativy6/clean-peaches/blob/bd134aca92a3688b6ffb92d00bb3fa4daac3e0c4/pilots/disclosure/reports.json). No change to [Floor v1](../../FLOOR.md) is required.
