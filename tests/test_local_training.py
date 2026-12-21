"""End-to-end controls for the optional, unsigned local learner and its signed plan fixture."""
import base64
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from peaches_book.floor import verify_floor_stamp

KIT = Path(__file__).resolve().parents[1] / "vectors" / "local-training"
spec = importlib.util.spec_from_file_location("radio_learner", KIT / "train.py")
learner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(learner)


def run(folder, action, *args, ok=True):
    cmd = [sys.executable, "-I", "-B", str(KIT / "train.py"), action, "--run", str(folder), *args]
    proc = subprocess.run(cmd, capture_output=True, timeout=45)
    assert (proc.returncode == 0) == ok, proc.stderr
    return proc


def pin(folder):
    return hashlib.sha256((folder / "plan.json").read_bytes()).hexdigest()


def test_signed_plan_is_exactly_what_the_default_run_asks(tmp_path):
    folder = tmp_path / "run"
    run(folder, "plan")
    plan = (folder / "plan.json").read_bytes()
    stamp = json.loads((KIT / "radio-plan.floor.json").read_bytes())
    assert verify_floor_stamp(stamp)["status"] == "VALID_FLOOR_STRUCTURE_AND_SIGNATURE"
    field = stamp["declaration"]
    assert base64.urlsafe_b64decode(field["bytes"] + "==") == plan
    assert plan == (KIT / "radio-plan.json").read_bytes()
    assert field["sha256"] == "sha256:" + pin(folder)
    # Change an unsigned copy of the target. The old stamp still authenticates only its own bytes.
    changed = plan.replace(b"lowest development", b"lowest test")
    assert changed != plan
    field["bytes"] = base64.urlsafe_b64encode(changed).decode("ascii").rstrip("=")
    field["sha256"] = "sha256:" + hashlib.sha256(changed).hexdigest()
    assert verify_floor_stamp(stamp)["status"] != "VALID_FLOOR_STRUCTURE_AND_SIGNATURE"


def test_run_replay_and_tampering(tmp_path):
    folder = tmp_path / "run"
    run(folder, "plan")
    old = pin(folder)
    run(folder, "plan", ok=False)
    run(folder, "score", ok=False)
    run(folder, "fit", "--pin", "0" * 64, ok=False)
    assert not (folder / "last.json").exists()
    run(folder, "fit", "--pin", old)
    assert not (folder / "result.json").exists()
    run(folder, "fit", "--resume", ok=False)
    run(folder, "score", "--pin", old)
    run(folder, "score", ok=False)
    run(folder, "check", "--pin", old)
    out = run(folder, "sample", "--seed", "19", "--prompt", "north to ").stdout
    assert out.startswith(b"north to ")
    assert run(folder, "sample", "--seed", "19", "--prompt", "north to ").stdout == out
    result = folder / "result.json"
    original = result.read_bytes()
    report = json.loads(original)
    assert report["model_bpc"] < report["baseline_bpc"]
    result.write_text(json.dumps({**report, "model_bpc": 0}), encoding="utf-8")
    run(folder, "check", ok=False)
    result.write_bytes(original)
    with (folder / "model.json").open("ab") as model:
        model.write(b" ")
    run(folder, "check", ok=False)
    run(folder, "sample", ok=False)


def test_stop_and_resume_match_an_uninterrupted_run(tmp_path, monkeypatch):
    a, b = tmp_path / "a", tmp_path / "b"
    for folder in (a, b):
        run(folder, "plan", "--epochs", "3")
    run(a, "fit")
    # In the next epoch interrupt after some updates. Last completed epoch stays intact.
    args = SimpleNamespace(data=KIT / "radio.jsonl", run=b, pin=pin(b), resume=False)
    original = learner.step
    count = 0

    def interrupt(*values):
        nonlocal count
        original(*values)
        count += 1
        if count == 850:
            (b / "STOP").touch()

    monkeypatch.setattr(learner, "step", interrupt)
    with pytest.raises(learner.StopRequested):
        learner.fit(args, *learner.checked_plan(args))
    assert json.loads((b / "last.json").read_bytes())["epoch"] == 1
    assert not (b / "selected.json").exists()
    run(b, "fit", "--resume", ok=False)
    (b / "STOP").unlink()
    run(b, "fit", "--resume")
    for name in ["last.json", "model.json", "selected.json"]:
        assert (a / name).read_bytes() == (b / name).read_bytes()


def test_user_data_and_changed_bytes(tmp_path):
    src = tmp_path / "new.jsonl"
    folder = tmp_path / "new"
    texts = [("train", "one", "aba"), ("dev", "two", "abb"), ("test", "three", "baa")]
    src.write_bytes(b"".join(learner.encode(dict(split=k, group=g, text=t)) for k, g, t in texts))
    run(folder, "plan", "--data", str(src), "--epochs", "1")
    opts = ("--data", str(src), "--pin", pin(folder))
    original = src.read_bytes()
    src.write_bytes(original.replace(b"aba", b"bab"))
    run(folder, "fit", *opts, ok=False)
    src.write_bytes(original)
    for action in ("fit", "score", "check"):
        run(folder, action, *opts)


@pytest.mark.parametrize("group,text", [("ONE", "baa"), ("three", "ABA"), ("three", "abc")])
def test_split_faults(group, text):
    rows = [("train", "one", "aba"), ("dev", "two", "abb"), ("test", group, text)]
    with pytest.raises(ValueError):
        learner.corpus(b"".join(learner.encode(dict(split=k, group=g, text=t)) for k, g, t in rows))


def test_update_matches_a_numerical_loss_derivative():
    model = learner.start_model(4, 19)
    context = [0, 1, 2, 1, 3]
    target = 2

    def loss():
        return -math.log(learner.forward(model, context)[0][target])

    coordinates = [(model["input"][4 + 1], 7), (model["bias"], 2),
                   (model["out"][target], 4), (model["offset"], 0)]
    gradients = []
    for row, index in coordinates:
        value = row[index]
        row[index] = value + 1e-5
        plus = loss()
        row[index] = value - 1e-5
        minus = loss()
        row[index] = value
        gradients.append((value, (plus - minus) / 2e-5))
    before = loss()
    learner.step(model, context, target)
    assert loss() < before
    for (row, i), (old, slope) in zip(coordinates, gradients, strict=True):
        assert (old - row[i]) / learner.RATE == pytest.approx(slope, abs=1e-7)


def test_state_resets_and_data_stays_out_of_plan():
    raw = (KIT / "radio.jsonl").read_bytes()
    plan, data, symbols = learner.make_plan(raw, 19, 1)
    first, second = data["train"][:2]
    stream = list(learner.examples([first, second], symbols))
    assert stream[len(first)][1] == 0
    assert stream[len(first) + 1][0] == [0] * learner.WINDOW
    assert first not in json.dumps(plan)
    assert plan["splits"]["train"]["groups"] == 12
    assert plan["splits"]["test"]["groups"] == 2
