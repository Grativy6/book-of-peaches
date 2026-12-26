"""Both synthetic claims validate. Only one ordered choice matches each requested ID."""
import base64
import hashlib
from itertools import product
from pathlib import Path

from peaches_book.floor import strict_json_loads, verify_floor_stamp


ROOT = Path(__file__).resolve().parents[1] / "vectors" / "one-line-twice"
SUBJECT = "d51705c7cb2ddbc88066b153c449cb122e5d4ea03335e334dcfc4103e9fef2d5"


def read(choice_id):
    raw = (ROOT / f"{choice_id}.floor.json").read_bytes()
    report = verify_floor_stamp(raw)
    assert report["status"] == "VALID_FLOOR_STRUCTURE_AND_SIGNATURE"
    body = strict_json_loads(raw)
    text = body["declaration"]["bytes"]
    claim = strict_json_loads(base64.urlsafe_b64decode(text + "=" * (-len(text) % 4)))
    assert claim["profile"] == "clean-peaches.working-terms/1"
    assert claim["artifact"] == "sha256:" + SUBJECT
    assert claim["permissions"] == {}
    return body, claim


def choices():
    raw = (ROOT / "review.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SUBJECT
    record = strict_json_loads(raw)
    blocks = [[letter for i, letter in enumerate("ABCDE") if r & (1 << i)]
              for r in record["row_masks"]]
    assert blocks == [list(s) for s in ("ABE", "CD", "BCE", "DE")]
    return ["".join(row) for row in product(*blocks)]


def matches_request(claim, seq, expected_id):
    return claim["decisions"] == {
        "selection_id": str(expected_id),
        "ordered_choice": seq[expected_id],
        "rule": "C or E",
    }


def test_one_rule_two_ordered_choices():
    seq = choices()
    assert len(seq) == 36
    assert [(i, row) for i, row in enumerate(seq) if set(row) == {"C", "E"}] == [
        (27, "ECCE"), (29, "ECEE")
    ]
    (left, a), (right, b) = read(27), read(29)
    assert left["issuer"] == right["issuer"]
    assert left["stamp_id"] != right["stamp_id"]
    assert a["claim"] == b["claim"] and a["task"] == b["task"]
    assert left["declaration"] != right["declaration"]
    assert matches_request(a, seq, 27) and matches_request(b, seq, 29)


def test_same_group_is_insufficient_for_substitution():
    seq = choices()
    _, a = read(27)
    _, b = read(29)
    assert set(a["decisions"]["ordered_choice"]) == set(b["decisions"]["ordered_choice"])
    assert not matches_request(a, seq, 29)
    assert not matches_request(b, seq, 27)
