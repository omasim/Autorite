#!/usr/bin/env python3
"""Materialize RP-007 input-only cases from the reviewed finite design.

This script imports no query, truth, projection, mask, conflict, or verifier
code. It refuses to overwrite an existing candidate-input file.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/RP007/candidate-inputs"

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


def rgs(length: int, max_blocks: int = 3):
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


def forced_components(events, universe):
    parent = {entity: entity for entity in universe}

    def find(entity):
        while parent[entity] != entity:
            parent[entity] = parent[parent[entity]]
            entity = parent[entity]
        return entity

    def union(left, right):
        left_root, right_root = find(left), find(right)
        if left_root != right_root:
            parent[right_root] = left_root

    for kind, parents, outputs in events:
        if kind in {"copy", "fork"}:
            for output in outputs:
                union(parents[0], output)
    groups = {}
    for entity in universe:
        groups.setdefault(find(entity), []).append(entity)
    return sorted(groups.values(), key=lambda group: universe.index(group[0]))


def encode_events(events, state_by_entity):
    return [
        {
            "kind": kind,
            "parents": list(parents),
            "outputs": [{"id": entity, "state": state_by_entity[entity]} for entity in outputs],
        }
        for kind, parents, outputs in events
    ]


def make_stratum(prefix: str, universe: tuple[str, ...]):
    cases = []
    for slot, events in TEMPLATES.items():
        if not slot.startswith(prefix + "-"):
            continue
        if set(entities(events)) != set(universe):
            raise ValueError(f"Template universe mismatch for {slot}")
        components = forced_components(events, universe)
        entity_component = {entity: index for index, component in enumerate(components) for entity in component}
        for ordinal, component_labels in enumerate(rgs(len(components)), start=1):
            state_by_entity = {entity: "ABC"[component_labels[entity_component[entity]]] for entity in universe}
            cases.append({"id": f"{slot}-V{ordinal:02d}", "events": encode_events(events, state_by_entity)})
    return {"version": "1.0", "cases": cases}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    outputs = {
        "F4.json": make_stratum("F4", ("a", "b", "c", "d")),
        "F5.json": make_stratum("F5", ("a", "b", "c", "d", "e")),
    }
    for name, document in outputs.items():
        destination = OUT / name
        if destination.exists():
            raise FileExistsError(f"Refusing to overwrite {destination}")
        payload = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        with destination.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(payload)
    print(json.dumps({"files": sorted(outputs), "cases": {name: len(doc["cases"]) for name, doc in outputs.items()}, "candidate_answers_generated": False}, sort_keys=True))


if __name__ == "__main__":
    main()
