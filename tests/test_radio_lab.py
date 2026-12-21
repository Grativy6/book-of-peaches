"""Test the synthetic grid and its deliberate change of measurement."""
import importlib.util
import subprocess
from pathlib import Path
import sys


LAB = Path(__file__).resolve().parents[1] / "vectors" / "local-training" / "radio-lab"


def load(name):
    spec = importlib.util.spec_from_file_location("lab_" + name, LAB/(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_observed_agreement():
    check=load("check")
    total, starts, orders, terms = check.verify()
    assert 0 < starts < orders
    assert sum(terms) == total
    assert terms[1] > terms[2] > terms[0]
    assert check.pairs([2, 2, 0, 1, 1, 1], 2) == (4, 1, 3)


def test_fixed_schedule_and_tie():
    replay=load("retrain")
    trainer, splits, abc, rows, _ = replay.reference()
    for j in range(20):
        orders = replay.schedule(trainer, splits["train"], abc, j)
        assert len(orders) == 12
        assert sum(map(len, orders)) == 9660
        assert replay.pin(trainer.encode(orders)) == rows[j]["stream_hash"]
    assert 1111 * 342 == 981 * 342 + 684 * 65


def test_browser_table_rebuild():
    assert load("build").build() == (LAB/"index.html").read_bytes()


def test_one_fresh_fit():
    subprocess.run([sys.executable, "-B", str(LAB/"retrain.py"), "one"],
                   cwd=LAB, check=True, timeout=120)
