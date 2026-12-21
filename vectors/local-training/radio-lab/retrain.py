"""Recreate one writer, the two control groups, or the full 20 by 20 grid."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import csv
import hashlib
import importlib.util
import json
import math
import random
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
BOOK = HERE.parent
PLAN = "97239a7141e7a650f2914fbf811bc3012cbb609e404f660b32aea098b5c4f488"


def check(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def read(path):
    return json.loads(path.read_bytes())


def pin(data):
    return hashlib.sha256(data).hexdigest()


def reference():
    check(pin((BOOK / "radio-plan.json").read_bytes()) == PLAN, "The reference plan changed")
    plan = read(BOOK / "radio-plan.json")
    for path, field in [("train.py", "trainer_sha256"), ("radio.jsonl", "data_sha256")]:
        check(pin((BOOK / path).read_bytes()) == plan[field], path + " differs from the plan")
    spec = importlib.util.spec_from_file_location("radio_trainer", BOOK / "train.py")
    trainer = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = trainer
    spec.loader.exec_module(trainer)
    fresh, splits, alphabet = trainer.make_plan((BOOK / "radio.jsonl").read_bytes(), 19, 12)
    check(fresh == plan, "The single-writer recipe changed")
    with (DATA / "writers.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    grid = read(DATA / "grid.json")
    check(grid["abc"] == alphabet and grid["book"] == plan and len(rows) == 400, "Different grid")
    lessons = {}
    for ctx, symbol in trainer.examples(splits["train"], alphabet):
        lessons.setdefault(tuple(ctx), set()).add(symbol)
    test = list(trainer.examples(splits["test"], alphabet))
    check(test == list(zip(grid["inputs"], grid["targets"], strict=True)), "Held-out events")
    kinds = {0: "new", 1: "one"}
    labels = [kinds.get(len(lessons.get(tuple(ctx), ())), "many") for ctx, _ in test]
    check(labels == grid["labels"], "Context labels differ from the training messages")
    for k, row in enumerate(rows):
        i, j = divmod(k, 20)
        check(int(row["shuffle_base"]) == 19+12*j and int(row["updates"]) == 9660, "Updates")
        check(int(row["best_dev_epoch"]) == grid["epochs"][k], "Selection")
        for stage, field in [("final", "12"), ("selected", "selected")]:
            record = grid["stages"][stage]
            check(record["grid"][i][j] == float(row["bpc_"+field]), "Test cost")
            check(record["hits"][i][j] == int(row["correct_"+field+"_of_126"]), "Correct votes")
    return trainer, splits, alphabet, rows, grid


def schedule(trainer, messages, alphabet, column):
    rounds = []
    for epoch in range(1, 13):
        indices = list(range(len(messages)))
        random.Random(19 + 12 * column + epoch).shuffle(indices)
        rounds.append(list(trainer.examples([messages[j] for j in indices], alphabet)))
    return rounds


def initialize():
    global T, SPLITS, ABC, ROWS, GRID, CALLS
    T, SPLITS, ABC, ROWS, GRID = reference()
    CALLS = read(DATA / "calls.json")


def continuation(net, prompt, greedy):
    rng = random.Random(19)
    text = ""
    window = ([0] * 5 + [ABC.index(c) for c in prompt])[-5:]
    for _ in range(120):
        probs = T.forward(net, window)[0]
        if greedy:
            letter = max(range(len(ABC)), key=probs.__getitem__)
        else:
            letter = rng.choices(range(len(ABC)), weights=probs)[0]
        if letter == 0:
            break
        text += ABC[letter]
        window = window[1:] + [letter]
    return text


def fit(k):
    i, j = divmod(k, 20)
    row = ROWS[k]
    name = f"start {i+1}, schedule {j+1}"
    check((int(row["weight_seed"]), int(row["schedule"])) == (i + 1, j + 1), name)
    net = T.start_model(len(ABC), i + 1)
    check(pin(T.encode(net)) == row["initial_hash"], name + " initial state")
    stream = schedule(T, SPLITS["train"], ABC, j)
    check(pin(T.encode(stream)) == row["stream_hash"], name + " schedule")
    minimum = math.inf
    chosen = None
    epoch_chosen = 0
    for epoch, events in enumerate(stream, 1):
        for step, (context, truth) in enumerate(events):
            if step % 128 == 0:
                T.stop_if_requested(HERE)
            T.step(net, context, truth)
        loss = T.bpc(SPLITS["dev"], ABC, lambda w: T.forward(net, w)[0], HERE)
        if loss < minimum:
            chosen, minimum, epoch_chosen = T.encode(net), loss, epoch
    check(epoch_chosen == int(row["best_dev_epoch"]), name + " checkpoint")
    exact = [pin(T.encode(net)) == row["final_hash"], pin(chosen) == row["selected_hash"]]
    for stage, model in [("final", net), ("selected", json.loads(chosen))]:
        T.stop_if_requested(HERE)
        votes = []
        for context, target in T.examples(SPLITS["test"], ABC):
            probs = T.forward(model, context)[0]
            votes.append(max(range(len(ABC)), key=probs.__getitem__))
        study = GRID["stages"][stage]
        check(votes == study["votes"][k], name + " " + stage + " votes")
        score = T.bpc(SPLITS["test"], ABC, lambda w: T.forward(model, w)[0], HERE)
        check(math.isclose(score, study["grid"][i][j], abs_tol=1e-12, rel_tol=0),
              name + " " + stage + " test cost")
        for h, prompt in enumerate(GRID["prompts"]):
            for rule in ("greedy", "matched"):
                words = continuation(model, prompt, rule == "greedy")
                check(words == CALLS[stage][h][rule][k], name + " " + stage + " " + rule)
    return sum(exact)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=["one", "starts", "orders", "controls", "all"], nargs="?", default="one")
    parser.add_argument("--seed", type=int, choices=range(1, 21), default=19)
    parser.add_argument("--schedule", type=int, choices=range(1, 21), default=1)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=1)
    parser.add_argument("--strict", action="store_true", help="Require identical serialized final and selected weights")
    args = parser.parse_args()
    starts = list(range(0, 400, 20))
    orders = list(range(360, 380))
    cells = {"one": [(args.seed-1)*20 + args.schedule-1], "starts": starts,
             "orders": orders, "controls": sorted(set(starts + orders)), "all": range(400)}[args.scope]
    initialize()
    T.stop_if_requested(HERE)
    hits = 0
    with ProcessPoolExecutor(args.workers, initializer=initialize) as pool:
        for begin in range(0, len(cells), 20):
            T.stop_if_requested(HERE)
            batch = cells[begin:begin+20]
            hits += sum(pool.map(fit, batch))
            print(f"{begin + len(batch)} of {len(cells)} writers checked", flush=True)
    print(f"{len(cells)*9660:,} updates, {len(cells)*252:,} votes and {len(cells)*16:,} continuations reproduced.")
    print(f"Byte-identical weight snapshots: {hits}/{2*len(cells)}.")
    if args.strict:
        check(hits == 2*len(cells), "Weight bytes differ from the reference environment")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        if type(exc).__name__ == "StopRequested":
            sys.exit("Stopped by STOP file.")
        raise
