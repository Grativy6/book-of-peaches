"""A signed judgment about a report is a different object from the report."""
import base64
import hashlib
import json
from pathlib import Path

from peaches_book.floor import strict_json_loads, verify_floor_stamp

HERE = Path(__file__).resolve().parents[1] / "vectors" / "seventeen"
VALID = "VALID_FLOOR_STRUCTURE_AND_SIGNATURE"


def test_seventeen_signatures_and_subject():
    raw = (HERE / "reports.json").read_bytes()
    cases = {row["id"]: row for row in strict_json_loads(raw)["cases"]}
    stamps = [(HERE / f"{side}.floor.json").read_bytes() for side in ("left", "right")]
    reports = [verify_floor_stamp(stamp) for stamp in stamps]
    assert all(report["status"] == VALID for report in reports)
    assert len({report["issuer_id"] for report in reports}) == 2

    left, right = (strict_json_loads(stamp) for stamp in stamps)
    assert left["declaration"] == right["declaration"]
    declaration = left["declaration"]
    assert declaration["media_type"] == "application/json"
    encoded = declaration["bytes"]
    terms = strict_json_loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
    assert terms["artifact"] == "sha256:" + hashlib.sha256(raw).hexdigest()
    assert terms["permissions"] == {}
    assert set(terms["decisions"]) == cases.keys()
    # Preserve the deliberate mistake. Floor has no rule for counting calculations.
    assert terms["decisions"]["copy"] == "yes"
    assert cases["copy"]["parents"]["B"] == ["ledger"]
    assert cases["copy"]["parents"]["ledger"] == ["A"]

    left["claimed_at"] = "2000-01-02T00:00:00Z"
    assert verify_floor_stamp(json.dumps(left).encode())["status"] != VALID
