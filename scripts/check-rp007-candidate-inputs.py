#!/usr/bin/env python3
"""Independent structural-only validation of RP-007 input documents.

This path does not import the authoring script or any query/answer code. It
checks schema, deterministic state partitions, event legality, and exact input
inventory only.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "research/RP007/candidate-inputs"
TEMPLATES = {
    "F4-01": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("continue", ("b",), ("c",)), ("root", (), ("d",))],
    "F4-02": [("root", (), ("a",)), ("continue", ("a",), ("b",)), ("fork", ("b",), ("c", "d"))],
    "F4-03": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("root", (), ("c",)), ("merge", ("b", "c"), ("d",))],
    "F4-04": [("root", (), ("a",)), ("root", (), ("b",)), ("copy", ("b",), ("c",)), ("continue", ("a",), ("d",))],
    "F5-01": [("root", (), ("a",)), ("continue", ("a",), ("b",)), ("fork", ("b",), ("c", "d")), ("continue", ("c",), ("e",))],
    "F5-02": [("root", (), ("a",)), ("root", (), ("b",)), ("fork", ("a",), ("c", "d")), ("merge", ("b", "c"), ("e",))],
    "F5-03": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("root", (), ("c",)), ("continue", ("c",), ("d",)), ("merge", ("b", "d"), ("e",))],
    "F5-04": [("root", (), ("a",)), ("root", (), ("b",)), ("continue", ("b",), ("c",)), ("copy", ("c",), ("d",)), ("merge", ("a", "d"), ("e",))],
}
EXPECTED_SLOTS = {"F4": (5, 2, 5, 5), "F5": (5, 5, 14, 14)}


def restricted_growth_strings(length: int, max_blocks: int = 3):
    if length == 0:
        yield ()
        return
    values = [0] * length

    def visit(index: int, largest: int):
        if index == length:
            yield tuple(values)
            return
        for value in range(min(largest + 1, max_blocks - 1) + 1):
            values[index] = value
            yield from visit(index + 1, max(largest, value))

    values[0] = 0
    yield from visit(1, 0)


def entities(events):
    return tuple(entity for _, _, outputs in events for entity in outputs)


def expected_vectors(slot: str, universe: tuple[str, ...]):
    events = TEMPLATES[slot]
    forced = []
    for kind, parents, outputs in events:
        if kind in {"copy", "fork"}:
            forced.extend((parents[0], output) for output in outputs)
    expected = []
    for labels in restricted_growth_strings(len(universe), 3):
        assignment = dict(zip(universe, labels))
        if all(assignment[left] == assignment[right] for left, right in forced):
            canonical = "".join("ABC"[label] for label in labels)
            expected.append(canonical)
    return expected


def validate_case(case, slot, vector, universe):
    if type(case) is not dict or set(case) != {"id", "events"}:
        raise ValueError(f"Unexpected case fields in {slot}")
    expected_id = f"{slot}-V{expected_vectors(slot, universe).index(vector) + 1:02d}"
    if case["id"] != expected_id:
        raise ValueError(f"Case order/ID mismatch: expected {expected_id}, got {case['id']}")
    events = case["events"]
    if type(events) is not list or not events:
        raise ValueError(f"Invalid events list in {expected_id}")
    expected_template = TEMPLATES[slot]
    if len(events) != len(expected_template):
        raise ValueError(f"Event count mismatch in {expected_id}")
    states = {}
    live = set()
    seen = set()
    for index, (event, template) in enumerate(zip(events, expected_template)):
        if type(event) is not dict or set(event) != {"kind", "parents", "outputs"}:
            raise ValueError(f"Unexpected event fields in {expected_id}:{index}")
        kind, parents, output_ids = template
        if event["kind"] != kind or event["parents"] != list(parents):
            raise ValueError(f"Topology mismatch in {expected_id}:{index}")
        outputs = event["outputs"]
        if type(outputs) is not list or len(outputs) != len(output_ids):
            raise ValueError(f"Output arity mismatch in {expected_id}:{index}")
        if kind == "root" and len(parents) != 0:
            raise ValueError(f"Root parent arity error in {expected_id}:{index}")
        if kind in {"continue", "copy"} and (len(parents), len(output_ids)) != (1, 1):
            raise ValueError(f"Unary event arity error in {expected_id}:{index}")
        if kind == "fork" and (len(parents), len(output_ids)) != (1, 2):
            raise ValueError(f"Fork arity error in {expected_id}:{index}")
        if kind == "merge" and (len(parents), len(output_ids)) != (2, 1):
            raise ValueError(f"Merge arity error in {expected_id}:{index}")
        if len(set(parents)) != len(parents) or any(parent not in live for parent in parents):
            raise ValueError(f"Parent not live or duplicate in {expected_id}:{index}")
        if kind == "merge" and parents[0] == parents[1]:
            raise ValueError(f"Merge parents are not distinct in {expected_id}:{index}")
        for output, expected_entity in zip(outputs, output_ids):
            if type(output) is not dict or set(output) != {"id", "state"}:
                raise ValueError(f"Unexpected output fields in {expected_id}:{index}")
            if output["id"] != expected_entity or output["id"] in seen:
                raise ValueError(f"Output ID repeated or out of order in {expected_id}:{index}")
            if type(output["state"]) is not str or output["state"] not in {"A", "B", "C"}:
                raise ValueError(f"Invalid state payload in {expected_id}:{index}")
            states[output["id"]] = output["state"]
            seen.add(output["id"])
            live.add(output["id"])
        if kind == "copy" and states[output_ids[0]] != states[parents[0]]:
            raise ValueError(f"Copy changed state in {expected_id}:{index}")
        if kind == "fork" and any(states[entity] != states[parents[0]] for entity in output_ids):
            raise ValueError(f"Fork changed state in {expected_id}:{index}")
        if kind in {"continue", "fork", "merge"}:
            live.difference_update(parents)
    if set(states) != set(universe) or len(states) != len(universe):
        raise ValueError(f"Entity coverage mismatch in {expected_id}")
    actual_vector = "".join(states[entity] for entity in universe)
    if actual_vector != vector:
        raise ValueError(f"State partition order mismatch in {expected_id}")


def validate_stratum(name: str, universe: tuple[str, ...]):
    path = INPUTS / name
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf") or not raw.endswith(b"\n"):
        raise ValueError(f"BOM or missing final LF in {name}")
    document = json.loads(raw.decode("utf-8"))
    if type(document) is not dict or set(document) != {"version", "cases"} or document["version"] != "1.0":
        raise ValueError(f"Top-level schema mismatch in {name}")
    cases = document["cases"]
    if type(cases) is not list:
        raise ValueError(f"Cases must be a list in {name}")
    prefix = name[:2]
    slots = [slot for slot in TEMPLATES if slot.startswith(prefix + "-")]
    expected_count = 17 if prefix == "F4" else 38
    expected_vectors_by_slot = {slot: expected_vectors(slot, universe) for slot in slots}
    expected_total = sum(len(values) for values in expected_vectors_by_slot.values())
    if len(cases) != expected_count or expected_total != expected_count:
        raise ValueError(f"Case total mismatch in {name}")
    actual_ids = [case.get("id") if type(case) is dict else None for case in cases]
    expected_ids = [f"{slot}-V{ordinal:02d}" for slot in slots for ordinal in range(1, len(expected_vectors_by_slot[slot]) + 1)]
    if actual_ids != expected_ids or len(set(actual_ids)) != len(actual_ids):
        raise ValueError(f"Case IDs are incomplete, repeated, or out of deterministic order in {name}")
    cursor = 0
    for slot in slots:
        for vector in expected_vectors_by_slot[slot]:
            validate_case(cases[cursor], slot, vector, universe)
            cursor += 1
    return {"file": str(path.relative_to(ROOT)), "cases": len(cases), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "candidate_answers_generated": False}


def main():
    summaries = [validate_stratum("F4.json", ("a", "b", "c", "d")), validate_stratum("F5.json", ("a", "b", "c", "d", "e"))]
    counts = {slot: EXPECTED_SLOTS[slot[:2]][int(slot[-1]) - 1] for slot in TEMPLATES}
    if sum(counts.values()) != sum(row["cases"] for row in summaries):
        raise ValueError("Per-slot partition arithmetic mismatch")
    print(json.dumps({"status": "PASS", "strata": summaries, "case_count": sum(row["cases"] for row in summaries), "partition_counts": counts, "answers_computed": False, "producer_or_verifier_run": False}, sort_keys=True))


if __name__ == "__main__":
    main()
