"""One synthetic issuer. Same payload. Two different signed questions."""
import base64
import hashlib
import itertools
import json
from pathlib import Path

from peaches_book.floor import strict_json_loads, verify_floor_stamp

ROOT = Path(__file__).resolve().parents[1] / "vectors" / "which-question"
VALID = "VALID_FLOOR_STRUCTURE_AND_SIGNATURE"


def read_stamps():
    for name in ("porch", "dust"):
        raw = (ROOT / f"{name}.floor.json").read_bytes()
        assert verify_floor_stamp(raw)["status"] == VALID
        stamp = strict_json_loads(raw)
        enc = stamp["declaration"]["bytes"]
        terms = strict_json_loads(base64.urlsafe_b64decode(enc + "=" * (-len(enc) % 4)))
        yield stamp, terms


def test_two_valid_questions_one_payload():
    blob = (ROOT / "packet.json").read_bytes()
    data = strict_json_loads(blob)
    stamps = list(read_stamps())
    assert stamps[0][0]["issuer"] == stamps[1][0]["issuer"]
    assert stamps[0][1]["decisions"] != stamps[1][1]["decisions"]
    assert data["squares"] == [24, 62, 17, 52, 7, 45, 69, 765]
    gram = data["pair_sums_gram"]

    def square(w):
        return sum(w[i] * w[j] * gram[i][j] for i,j in itertools.product(range(4), repeat=2))

    for (_,terms), delta in zip(stamps, [(1,2,-4,1),(1,7,-3,-5)]):
        assert terms["permissions"] == {}
        assert terms["artifact"] == "sha256:" + hashlib.sha256(blob).hexdigest()
        item = terms["decisions"]
        assert item["slot"] == "Q" and item["quantity"] == "squared_distance"
        a, b = (strict_json_loads(item[k + "_allocation"]) for k in ("first","second"))
        assert sum(a) == sum(b) == data["pair_count"] == 8
        assert tuple(x-y for x,y in zip(a,b)) == delta
        assert square(delta) == data["squares"][-1]


def test_replacing_signed_question_fails():
    (a,_),(b,_) = read_stamps()
    a["declaration"] = b["declaration"]
    assert verify_floor_stamp(json.dumps(a).encode())["status"] != VALID
