"""Check the published route records with Python's standard library."""

import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
XML_HASH = "f8da9842fd0857b019123fb42ec2bcdf41c291e015e76be070a2a099552188c6"


def successful(row):
    return row["status"] in ("Completed", "Perfect") and not any(
        entries
        for key, entries in row["infractions"].items()
        if key != "min_speed_infractions"
    )


def check(merged, verified, ids):
    records = merged["_checkpoint"]["records"]
    expected = {f"RouteScenario_{rid}_rep0" for rid in ids}
    if len(expected) != 220 or len(ids) != 220 or len(records) != 220:
        raise ValueError("Expected 220 unique routes")
    if {row["route_id"] for row in records} != expected:
        raise ValueError("Unexpected, missing or duplicate route")
    scores = [row["scores"]["score_composed"] for row in records]
    if not all(0 <= score <= 100 for score in scores):
        raise ValueError("Invalid route score")
    score = math.fsum(scores) / 220
    successes = sum(map(successful, records))
    for source in (merged, verified):
        if source["eval num"] != 220 or source["success rate"] != successes / 220:
            raise ValueError("Count or success rate mismatch")
        if not math.isclose(source["driving score"], score, rel_tol=0, abs_tol=1e-10):
            raise ValueError("Driving score mismatch")
    collisions = sum(
        len(events)
        for row in records
        for name, events in row["infractions"].items()
        if name.startswith("collisions_")
    )
    return score, successes, collisions


def main():
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if (
            Path(name).name != name
            or hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest
        ):
            raise ValueError(f"Checksum mismatch for {name}")
    ids = json.loads((HERE / "manifest.json").read_bytes())["routes"]
    if len(sys.argv) == 2:
        xml = Path(sys.argv[1]).read_bytes()
        if hashlib.sha256(xml).hexdigest() != XML_HASH:
            raise ValueError("Expected the pinned Bench2Drive route XML")
        if [node.attrib["id"] for node in ET.fromstring(xml).findall("route")] != ids:
            raise ValueError("Manifest and XML route IDs differ")
    elif len(sys.argv) != 1:
        raise SystemExit("Usage: python verify.py [bench2drive220.xml]")
    score, count, collisions = check(
        json.loads((HERE / "merged.json").read_bytes()),
        json.loads((HERE / "verified.json").read_bytes()),
        ids,
    )
    print(
        f"DS {score:.8f}, success {count}/220 ({count / 220:.4%}), collisions {collisions}"
    )


if __name__ == "__main__":
    main()
