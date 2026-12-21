# Train a tiny local writer from scratch

[Book of PEACHES](../../README.md) · [Blank run card](RUN-CARD.md) · [Guide for your own model](GUIDE.md) · [Source](train.py) · [Tests](../../tests/test_local_training.py)

Can a small network learn the pattern of a radio call better than a model that just counts characters?

Try it on a CPU with **Python 3.11 or newer**. The lesson needs only the standard library. All weights start locally from a seed and small random values or zero biases. No pretrained model, package installation, account or network connection is needed. The [32 messages](radio.jsonl) are invented.

This is an optional worked example for the Book. Its local files are ordinary unsigned JSON. The separate [signed example](radio-plan.floor.json) uses the existing Floor v1 format.

Once you have one writer, [compare twenty starts and twenty lesson schedules](radio-lab/README.md). The [offline radio lab](radio-lab/index.html) lets you choose any of 400 fits and see how often two writers agree on the wrong answer.

## Run it in a few minutes

From the repository root, use an unused output directory on a local filesystem that supports hard links. Replace `python` with `python3` or `py -3.12` if appropriate. The example puts the run beside the checkout.

### 1. Keep the question

```sh
python vectors/local-training/train.py plan --run ../radio-run
```

Read `../radio-run/plan.json`. It records the question, input and trainer fingerprints, split sizes, seed, architecture and rule for choosing a winner. Copy the printed SHA-256 to a place you control separately. This is the moment to object to an unfair test.

For the supplied files and default settings, the expected plan fingerprint is

```text
97239a7141e7a650f2914fbf811bc3012cbb609e404f660b32aea098b5c4f488
```

### 2. Teach and select

```sh
python vectors/local-training/train.py fit --run ../radio-run --pin 97239a7141e7a650f2914fbf811bc3012cbb609e404f660b32aea098b5c4f488
```

The training split changes the weights. The development split picks the lowest-cost epoch, with the earliest winning ties. At the end, `model.json` holds the selected weights, `last.json` holds the last completed epoch for interruption recovery, and `selected.json` binds the chosen file to the plan and development curve.

### 3. Score once and replay

```sh
python vectors/local-training/train.py score --run ../radio-run
python vectors/local-training/train.py check --run ../radio-run
python vectors/local-training/train.py sample --run ../radio-run --prompt "north to "
```

`score` writes `result.json` once. `check` reloads the chosen model, checks the recorded selection rule, recomputes both test scores and compares them with that result. `sample` writes a continuation to your terminal. Add `--pin` with the same independently kept value to any of these commands to check the plan against your copy. Without it, you are checking local consistency.

### What you might see

A reference run selected epoch **7 of 12**. On four held-out messages from two stations, it used **1.0479 bits per character** against **3.9635** for a smoothed character-frequency baseline. Lower is better. One unedited sample was

> north to towert to tower. tide lou. over.

The writer learned quite a lot about the shape of a radio message. It still invented “towert.” These highly repetitive examples demonstrate a procedure. They cannot measure general writing ability.

## Stop and come back

Press **Ctrl+C** during fitting or create an empty file called `STOP` inside the run directory. The trainer polls at most every 128 training or scoring positions and before publishing a selection. A file write or calculation in progress can finish. The last complete epoch remains on disk. Nothing restarts automatically.

When you want to continue, clear your own stop flag and run the following command with the same interpreter, source, data and pin. The partial epoch starts over.

```sh
python vectors/local-training/train.py fit --run ../radio-run --resume --pin 97239a7141e7a650f2914fbf811bc3012cbb609e404f660b32aea098b5c4f488
```

Use this only for an interrupted fit with `last.json` and no `selected.json`. Start a different experiment in a fresh folder. Keep one writer per folder.

## Use your own writing

Copy the [run card](RUN-CARD.md) somewhere private. Make a UTF-8 JSON Lines file outside the repository. Give each row one text and one family label. Keep each family within one split. For example, these three rows show the format.

```jsonl
{"group":"a","split":"train","text":"red boat at sea."}
{"group":"b","split":"dev","text":"boat at sea."}
{"group":"c","split":"test","text":"red boat."}
```

Save the three lines as `../my-text.jsonl` or replace them with your own eligible material. Each split needs at least one group. Keep related examples together. The trainer checks repeated normalized text, group overlap and character coverage. Review paraphrases and related sources yourself. The demonstration limits each row to 2,048 characters and the training alphabet to 128 distinct characters.

```sh
python vectors/local-training/train.py plan --data ../my-text.jsonl --run ../my-run
```

Then use the commands above with **both** `--data ../my-text.jsonl` and `--run ../my-run` each time. Use your own new pin. Set `--epochs` and the training `--seed` at plan time. A seed passed to `sample` changes only the draw. Avoid putting private prompts in shell history.

Data, model files, fingerprints and samples can all reveal information. Keep them local unless you have separately decided what is appropriate to share. [The guide](GUIDE.md) covers private sources, stronger controls and the limits of this starter.

## Check the Book connection

With the Book’s reference checker installed, run

```sh
peaches-check stamp vectors/local-training/radio-plan.floor.json
```

The expected status is `VALID_FLOOR_STRUCTURE_AND_SIGNATURE`. The exact declaration is the readable [radio plan](radio-plan.json), including its final line feed. The fixture uses a disposable synthetic key and a fictional claimed time. No private key is distributed. The checker and trainer have separate jobs.

Try a new folder with `--seed 23` at plan time. The plan fingerprint changes. The old stamp still checks its original declaration. It cannot certify the new question, the actual time of either run, a score, data rights or permission to proceed.

The [automated tests](../../tests/test_local_training.py) compare the signed bytes with a freshly produced plan, change the selection rule, interrupt training in the middle of an epoch and alter a saved result. Run them in the Book’s development environment with `python -m pytest -q tests/test_local_training.py`.
