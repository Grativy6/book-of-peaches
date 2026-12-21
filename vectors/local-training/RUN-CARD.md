# Tanshell · Local model run card

[Worked example](README.md) · [Method](GUIDE.md) · [Book of PEACHES](../../README.md)

Copy this page into your private working area. Keep the original blank. Start with a question someone else could check. Use local references or opaque IDs for sensitive material. A small experiment may need only one sentence per line.

### Did you tanshell this model?

To **tanshell** a model is to train it from scratch with freshly initialized weights. The name comes from *tangent* and *shell*. The [radio writer](README.md) is one example.

Twenty fresh starts with different initialization seeds give you twenty tanshells. If you widen a trained model, add a new layer or keep teaching it from a checkpoint, record which weights it inherited. A new sampling seed gives the same model another draw.

## Before training

- Run ID and date —
- Who requested this, who operates it and who can stop it —
- The question in the requester’s own words —
- One thing allowed to change —
- Earlier behavior, saved example or boundary to preserve —
- What would count as a loss, even if the average improves —
- Work allowed now, any limits, and what requires a separate decision —

### Inputs

| Keep track of | Your entry |
| --- | --- |
| Starting point · fresh tanshell, expansion, continued training or resume | |
| Ancestry · initialization method and seed, or checkpoint ID and which weights were kept or added | |
| Source, authorship, permission, retention and withdrawal conditions | |
| Excluded people, material, quotations, secrets and test examples | |
| Normalization, data units, vocabulary and unsupported input | |
| Duplicate families and prior exposure of ancestors | |
| Code revision, environment, hardware, precision and seeds | |
| Fresh local destination, resource ceiling and stop control | |

| Split | Independent groups | Examples | Characters or targets | Fingerprint |
| --- | ---: | ---: | ---: | --- |
| Train, for weight updates | | | | |
| Development, for decisions | | | | |
| Final test, for the locked model | | | | |

### Keep the promise measurable

| Question | Prediction or criterion | How to check | Failure limit |
| --- | --- | --- | --- |
| What simple baseline must it beat? | | | |
| What must remain unchanged? | | | |
| What should it do when asked? | | | |
| When should it abstain or wait? | | | |
| What counterexample would expose a shortcut? | | | |

- Metric, denominator and reference system —
- Exact matches, permitted numerical differences and why —
- Selection rule, ties, budget and early stop —
- Who holds the final test and when it may be scored —
- Frozen plan, separate fingerprint and where to retrieve the comparison copy —

**Pause here.** Keep this version before fitting. A later correction should say what changed and which results were already visible.

## During the run

| Check | Observed result | Local evidence |
| --- | --- | --- |
| Original baseline and reference replay | | |
| Tiny learning test on disposable examples | | |
| Group separation, reset and label checks | | |
| Deliberate stop and explicit resume against an uninterrupted control | | |
| Development curve, checkpoint selection and reason for stopping | | |
| Best weights, last recoverable state and selection fingerprints | | |
| Elapsed time, peak memory, disk use and actual cost | | |

## After selection

- Final test result and number of independent cases —
- Baselines on exactly the same cases —
- Useful answers lost, unwelcome answers added and worst subgroup —
- Replay of earlier behavior, first difference and what it changes —
- Raw output review, repeated passages, possible disclosures and withheld counts —
- Human judgment, with edits and source output kept separate —
- Any tests designed after seeing the result, labeled exploratory —
- Which checks share the same source, implementation or assumptions —

## Handoff

- Selected model, previous default and how to return to it —
- Local launch, check, stop and recovery instructions actually tried —
- What a reader can reproduce without the original operator —
- What the evidence supports and what remains unknown —
- What can leave this machine, if anything —
- Human decision to adopt, hold, compare further or retire —
- Smallest useful next question and the evidence that would settle it —

### Three optional PEACHES checks

- [CLEAN PEACHES](https://github.com/Grativy6/clean-peaches#did-anyone-check-17-twice) · Did two reports come from independent checks, or did one repeat the other?
- [Lean PEACHES](https://github.com/Grativy6/lean-peaches) · Try the [restart test](https://github.com/Grativy6/lean-peaches/blob/main/examples/resume/README.md#what-is-safe-to-forget). Could two states give the same saved reading, then disagree after the same next step?
- [Book of PEACHES](../../FLOOR.md) · Which exact declaration was signed? Compare your plan with the [signed radio example](README.md#check-the-book-connection).

A digest lets you compare bytes. A Floor stamp binds a declaration to a presented key. People still decide what was allowed, what the evidence means and what happens next.
