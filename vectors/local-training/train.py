"""A tiny next-character network. Python 3.11+, CPU only, no downloaded weights."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
import tempfile
import unicodedata
from collections import Counter

HERE = Path(__file__).resolve().parent
WINDOW, WIDTH, RATE = 5, 24, 0.04
SPLITS = ("train", "dev", "test")


class RunError(ValueError):
    """A diagnostic that never includes the user’s input text."""


def require(ok, message):
    if not ok:
        raise RunError(message)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, obj, *, replace=False):
    """Publish complete JSON only. The rolling epoch slot is the sole replaceable file."""
    raw = encode(obj)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(raw)
        tmp.flush()
        os.fsync(tmp.fileno())
    staging = Path(tmp.name)
    try:
        if replace:
            require(path.name == "last.json", "Only an epoch checkpoint may roll forward.")
            os.replace(staging, path)
        else:
            os.link(staging, path)
    finally:
        staging.unlink(missing_ok=True)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON field.")
    return obj


def corpus(raw):
    rows = {name: [] for name in SPLITS}
    groups, texts = {}, set()
    for line in raw.decode("utf-8").splitlines():
        entry = json.loads(line, object_pairs_hook=unique)
        require(isinstance(entry, dict) and set(entry) == {"split", "group", "text"},
                "Use exactly split, group and text.")
        require(all(isinstance(v, str) and v.strip() for v in entry.values()),
                "All fields must be nonempty strings.")
        label, group, text = entry["split"], entry["group"], entry["text"]
        require(label in rows, "Use train, dev or test.")
        group = unicodedata.normalize("NFKC", group).strip().casefold()
        require(groups.setdefault(group, label) == label, "A group crosses splits.")
        require(len(text) <= 2048, "Use at most 2048 characters per row.")
        key = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
        require(key not in texts, "Repeated normalized text. Review duplicates first.")
        texts.add(key)
        rows[label].append(text)
    require(all(rows.values()), "Every split needs at least one group.")
    letters = sorted(set("".join(rows["train"])))
    require(len(letters) <= 128, "This teaching model supports 128 training characters.")
    for label in ("dev", "test"):
        require(set("".join(rows[label])) <= set(letters),
                "Unseen characters. Reconsider coverage without editing test answers.")
    counts = {k: {"groups": list(groups.values()).count(k), "rows": len(v),
                  "characters": sum(map(len, v))} for k, v in rows.items()}
    return rows, [""] + letters, counts


def make_plan(raw, seed, epochs):
    require(1 <= epochs <= 200 and 0 <= seed < 2**32, "Invalid epoch count or seed.")
    rows, alphabet, counts = corpus(raw)
    spec = {
        "format": "local-character-experiment/1",
        "data_sha256": digest(raw),
        "trainer_sha256": digest(Path(__file__).read_bytes()),
        "seed": seed, "epochs": epochs, "window": WINDOW, "width": WIDTH,
        "learning_rate": "0.04", "symbols_including_boundary": len(alphabet),
        "splits": counts, "selection": "lowest development BPC, earliest tie",
        "question": "Does the selected network beat the add-one unigram on test BPC?",
        "metric": "total bits including end targets divided by text characters",
    }
    return spec, rows, alphabet


def start_model(size, seed):
    rand = random.Random(seed)

    def matrix(n, m):
        return [[rand.uniform(-0.2, 0.2) for _ in range(m)] for _ in range(n)]

    return {"input": matrix(WINDOW * size, WIDTH), "bias": [0.0] * WIDTH,
            "out": matrix(size, WIDTH), "offset": [0.0] * size}


def forward(net, context):
    size = len(net["out"])
    active = [net["input"][i * size + symbol] for i, symbol in enumerate(context)]
    hidden = [math.tanh(sum(col)) for col in zip(net["bias"], *active)]
    logits = [b + sum(w * h for w, h in zip(row, hidden))
              for row, b in zip(net["out"], net["offset"])]
    peak = max(logits)
    exponentials = [math.exp(x - peak) for x in logits]
    total = sum(exponentials)
    return [x / total for x in exponentials], hidden, active


def step(net, context, target):
    """One cross-entropy gradient. Compute the hidden gradient before changing outputs."""
    grad, hidden, active = forward(net, context)
    grad[target] -= 1
    back = [0.0] * WIDTH
    for i, (row, error) in enumerate(zip(net["out"], grad)):
        for j, h in enumerate(hidden):
            back[j] += error * row[j]
            row[j] -= RATE * error * h
        net["offset"][i] -= RATE * error
    for j, h in enumerate(hidden):
        update = RATE * (1 - h * h) * back[j]
        net["bias"][j] -= update
        for row in active:
            row[j] -= update


def examples(rows, symbols):
    ids = {s: i for i, s in enumerate(symbols)}
    for line in rows:
        context = [0] * WINDOW
        for char in [*line, ""]:
            yield context, ids[char]
            context = context[1:] + [ids[char]]


def baseline(train, symbols):
    counts = Counter(target for _, target in examples(train, symbols))
    total = sum(counts.values()) + len(symbols)
    return [(counts[t] + 1) / total for t in range(len(symbols))]


class StopRequested(Exception):
    pass


def stop_if_requested(run):
    if (run / "STOP").exists():
        raise StopRequested


def bpc(rows, symbols, predictor, run):
    total = 0.0
    for i, (context, target) in enumerate(examples(rows, symbols)):
        if i % 128 == 0:
            stop_if_requested(run)
        p = predictor(context)[target]
        require(math.isfinite(p) and p > 0, "Nonfinite or zero probability.")
        total -= math.log2(p)
    return total / sum(map(len, rows))


def checked_plan(args):
    raw = (args.run / "plan.json").read_bytes()
    pin = digest(raw)
    if args.pin:
        require(pin == args.pin, "Plan differs from your independent pin.")
    saved = json.loads(raw)
    spec, rows, symbols = make_plan(args.data.read_bytes(), saved["seed"], saved["epochs"])
    require(raw == encode(spec), "Plan, source or data changed. Use a new run.")
    return spec, rows, symbols, pin


def fit(args, plan, rows, symbols, pin):
    run = args.run
    slot, selected = run / "last.json", run / "selected.json"
    require(not selected.exists(), "This selection is closed.")
    if args.resume:
        state = json.loads(slot.read_bytes())
        require(state["plan"] == pin and state["runtime"] == sys.version.split()[0],
                "Resume requires the original plan and Python version.")
    else:
        require(not slot.exists(), "Existing checkpoint. Resume explicitly.")
        state = {"plan": pin, "runtime": sys.version.split()[0], "epoch": 0,
                 "model": start_model(len(symbols), plan["seed"]), "history": [],
                 "best": None}
        write(slot, state)
    model = state["model"]
    while state["epoch"] < plan["epochs"]:
        epoch = state["epoch"] + 1
        order = rows["train"].copy()
        random.Random(plan["seed"] + epoch).shuffle(order)
        for i, (context, target) in enumerate(examples(order, symbols)):
            if i % 128 == 0:
                stop_if_requested(run)
            step(model, context, target)
        loss = bpc(rows["dev"], symbols, lambda x: forward(model, x)[0], run)
        state["history"].append(loss)
        if state["best"] is None or loss < state["best"]["dev_bpc"]:
            state["best"] = {"epoch": epoch, "dev_bpc": loss, "model": json.loads(encode(model))}
        state["epoch"] = epoch
        stop_if_requested(run)
        write(slot, state, replace=True)
        print(f"Epoch {epoch}  dev {loss:.4f} bits/character", flush=True)
    stop_if_requested(run)
    chosen = {"plan": pin, "runtime": state["runtime"], "alphabet": symbols, **state["best"]}
    record = {"plan": pin, "epoch": chosen["epoch"], "model_sha256": digest(encode(chosen)),
              "development": state["history"]}
    model_file = run / "model.json"
    if not model_file.exists():
        write(model_file, chosen)
    require(model_file.read_bytes() == encode(chosen), "Existing model differs. Inspect it.")
    stop_if_requested(run)
    write(selected, record)
    print(f"Selection locked at epoch {chosen['epoch']}. Test score still unopened.")


def load_choice(run, pin, plan, symbols):
    selection = json.loads((run / "selected.json").read_bytes())
    raw = (run / "model.json").read_bytes()
    require(digest(raw) == selection["model_sha256"], "Checkpoint digest mismatch.")
    saved = json.loads(raw)
    curve = selection["development"]
    require(saved["plan"] == pin == selection["plan"] and saved["alphabet"] == symbols,
            "Wrong plan or alphabet.")
    require(len(curve) == plan["epochs"] and saved["dev_bpc"] == min(curve)
            and selection["epoch"] == saved["epoch"] == curve.index(min(curve)) + 1,
            "The recorded winner fails the selection rule.")
    return saved


def measure(run, plan, rows, symbols, pin):
    saved = load_choice(run, pin, plan, symbols)
    simple = baseline(rows["train"], symbols)

    def predict(context):
        return forward(saved["model"], context)[0]

    dev = bpc(rows["dev"], symbols, predict, run)
    require(math.isclose(dev, saved["dev_bpc"], rel_tol=1e-10),
            "Could not reproduce the development score.")
    reference = bpc(rows["test"], symbols, lambda _: simple, run)
    score = bpc(rows["test"], symbols, predict, run)
    return {"plan": pin, "selection": digest((run / "selected.json").read_bytes()),
            "model": digest((run / "model.json").read_bytes()), "runtime": saved["runtime"],
            "baseline_bpc": reference, "model_bpc": score, "beat_baseline": score < reference}


def sample(net, symbols, prompt, seed, run):
    require(set(prompt) <= set(symbols), "Opening contains an unseen character.")
    context = ([0] * WINDOW + [symbols.index(c) for c in prompt])[-WINDOW:]
    rng = random.Random(seed)
    out = []
    for _ in range(120):
        stop_if_requested(run)
        probs = forward(net, context)[0]
        symbol = rng.choices(range(len(symbols)), weights=probs)[0]
        if not symbol:
            break
        out.append(symbols[symbol])
        context = context[1:] + [symbol]
    # Escape non-printing characters when a local corpus contains control sequences.
    text = prompt + "".join(out)
    print("".join(c if c.isprintable() or c == "\n" else ascii(c)[1:-1] for c in text))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "fit", "score", "check", "sample"))
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--data", type=Path, default=HERE / "radio.jsonl")
    p.add_argument("--pin", help="Earlier plan SHA-256, stored separately")
    p.add_argument("--seed", type=int, help="Initialization or sample seed (default 19)")
    p.add_argument("--epochs", type=int, help="Planned passes (default 12)")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--prompt")
    args = p.parse_args()
    if args.resume and args.action != "fit":
        p.error("--resume is for fit")
    if args.action != "plan" and args.epochs is not None:
        p.error("Set --epochs at plan time.")
    if args.action not in {"plan", "sample"} and args.seed is not None:
        p.error("--seed is for plan or sample.")
    if args.action != "sample" and args.prompt is not None:
        p.error("--prompt is for sample.")
    if args.seed is None:
        args.seed = 19
    if args.action == "plan":
        if args.pin:
            p.error("Keep the printed pin after planning.")
        epochs = 12 if args.epochs is None else args.epochs
        plan, _, _ = make_plan(args.data.read_bytes(), args.seed, epochs)
        args.run.mkdir(parents=True, exist_ok=False)
        write(args.run / "plan.json", plan)
        print("Keep this plan SHA-256 separately:", digest(encode(plan)))
        return
    plan, rows, symbols, pin = checked_plan(args)
    if args.action == "fit":
        fit(args, plan, rows, symbols, pin)
    elif args.action == "sample":
        sample(load_choice(args.run, pin, plan, symbols)["model"], symbols,
               args.prompt or "", args.seed, args.run)
    else:
        result = args.run / "result.json"
        if args.action == "score":
            require(not result.exists(), "Test already scored. Use check for replay.")
        else:
            require(result.is_file(), "Score once before checking.")
        actual = measure(args.run, plan, rows, symbols, pin)
        if args.action == "score":
            write(result, actual)
        else:
            old = json.loads(result.read_bytes())
            for k in actual:
                if k.endswith("_bpc"):
                    require(math.isclose(old[k], actual[k], rel_tol=1e-10), "Score mismatch.")
                else:
                    require(old[k] == actual[k], "Result differs from replay.")
        print(f"Test BPC  unigram {actual['baseline_bpc']:.4f}  model {actual['model_bpc']:.4f}")
        print("Beat baseline:", actual["beat_baseline"])
        print("Plan:", pin, "external pin supplied:", bool(args.pin))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, StopRequested):
        sys.exit("Stopped. No automatic restart. Check the last complete epoch before resuming.")
    except RunError as error:
        sys.exit(str(error))
    except FileExistsError:
        sys.exit("Output exists. Choose a new folder or inspect the existing run.")
    except FileNotFoundError:
        sys.exit("Check the input location and complete the previous stage first.")
    except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
        sys.exit(f"Cannot continue ({type(error).__name__}). Check the file, pin and stage.")
