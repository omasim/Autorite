"""RP-007 evidence producer. Never invoked implicitly.

The verifier lives in verifier.py and imports none of this module. Candidate
inputs are read only when a caller explicitly invokes the later run wrapper.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
from pathlib import Path
from typing import Callable

_PROTOCOL = Path(__file__).with_name("PROTOCOL_V1.md")
_RP004 = Path(__file__).resolve().parents[1] / "RP004" / "lineage.py"
_spec = importlib.util.spec_from_file_location("rp007_producer_rp004", _RP004)
if _spec is None or _spec.loader is None:
    raise RuntimeError("RP004 producer semantics unavailable")
_lineage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_lineage)

KINDS = ("same_state", "ancestor", "shared_root", "parents", "birth_kind", "alive")
FAMILIES = {"FULL": KINDS, "TOPOLOGY_STATE": KINDS[:4]}
FIELDS = ("state", "parents", "birth_kind")
MASKS = tuple(f"{n:03b}" for n in range(8))
EXPECTED = {"F4": (17, 4), "F5": (38, 5)}


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def query_inventory(entities: tuple[str, ...]) -> list[dict]:
    result = []
    for kind in KINDS:
        arity = _lineage.QUERIES[kind]
        for args in itertools.product(entities, repeat=arity):
            result.append({"kind": kind, "args": list(args)})
    return result


def validate_domain(document: object, stratum: str) -> tuple[list[dict], tuple[str, ...]]:
    if stratum not in EXPECTED or type(document) is not dict or set(document) != {"version", "cases"}:
        raise ValueError("input document fields or stratum")
    cases = document["cases"]
    if document["version"] != "1.0" or type(cases) is not list or len(cases) != EXPECTED[stratum][0]:
        raise ValueError("input version or case count")
    if any(type(c) is not dict or set(c) != {"id", "events"} or type(c["id"]) is not str or not c["id"]
           for c in cases):
        raise ValueError("case fields")
    ids = [c["id"] for c in cases]
    if ids != sorted(ids) or len(set(ids)) != len(ids):
        raise ValueError("case IDs must be unique and lexically ordered")
    graphs = [_lineage.construct(c["events"]) for c in cases]
    entities = tuple(sorted(graphs[0]))
    if len(entities) != EXPECTED[stratum][1] or any(tuple(sorted(g)) != entities for g in graphs):
        raise ValueError("stratum entity universe")
    return cases, entities


def projection(nodes: dict, entities: tuple[str, ...], mask: str) -> dict:
    if mask not in MASKS:
        raise ValueError("mask")
    values = {
        "state": {e: nodes[e]["state"] for e in entities},
        "parents": {e: sorted(nodes[e]["parents"]) for e in entities},
        "birth_kind": {e: nodes[e]["kind"] for e in entities},
    }
    return {"entities": list(entities), "fields": {field: values[field]
            for field, bit in zip(FIELDS, mask) if bit == "1"}}


def proper_submasks(mask: str) -> list[str]:
    return [candidate for candidate in MASKS if candidate != mask and
            all(low == "0" or high == "1" for low, high in zip(candidate, mask))]


def produce_stratum(document: object, stratum: str,
                    emit: Callable[[str, dict], None]) -> dict:
    """Emit rows through `emit(file_name, row)` and return certificates/summary.

    The caller must provide a bounded, durable sink. Conflicts are streamed and
    never accumulated in this function. No output is written at import time.
    """
    cases, entities = validate_domain(document, stratum)
    names = [case["id"] for case in cases]
    graphs = {case["id"]: _lineage.construct(case["events"]) for case in cases}
    queries = query_inventory(entities)
    truths = {name: [_lineage.truth(graphs[name], query) for query in queries] for name in names}
    packed = {}
    for case_index, name in enumerate(names):
        for index, query in enumerate(queries):
            emit("truth.jsonl", {"ordinal": case_index * len(queries) + index, "case": name,
                 "query": query, "answer": truths[name][index]})
    for mask in MASKS:
        for name in names:
            value = projection(graphs[name], entities, mask)
            packed[mask, name] = value
            emit("projections.jsonl", {"ordinal": len(packed) - 1, "mask": mask, "case": name, "projection": value})

    family_conflicts = {(mask, family): {"count": 0, "first_ordinal": None} for mask in MASKS for family in FAMILIES}
    conflict_ordinal = 0
    pair_ordinal = 0
    for mask in MASKS:
        for left, right in itertools.combinations(names, 2):
            equal = canonical(packed[mask, left]) == canonical(packed[mask, right])
            results = {}
            for family, allowed in FAMILIES.items():
                checked = 0
                count = 0
                first = None
                if equal:
                    for index, query in enumerate(queries):
                        if query["kind"] not in allowed:
                            continue
                        checked += 1
                        a, b = truths[left][index], truths[right][index]
                        if canonical(a) != canonical(b):
                            row = {"ordinal": conflict_ordinal, "mask": mask, "family": family,
                                   "cases": [left, right], "query": query,
                                   "left_truth": a, "right_truth": b}
                            emit("conflicts.jsonl", row)
                            if first is None:
                                first = conflict_ordinal
                            conflict_ordinal += 1
                            count += 1
                family_conflicts[mask, family]["count"] += count
                if family_conflicts[mask, family]["first_ordinal"] is None and first is not None:
                    family_conflicts[mask, family]["first_ordinal"] = first
                results[family] = {"checked": equal, "checked_queries": checked,
                                   "conflict_count": count, "first_conflict_ordinal": first}
            emit("pairs.jsonl", {"ordinal": pair_ordinal, "mask": mask, "cases": [left, right],
                 "projections_equal": equal, "families": results})
            pair_ordinal += 1

    certificates = []
    sufficient = {(mask, family): family_conflicts[mask, family]["count"] == 0
                  for mask in MASKS for family in FAMILIES}
    for mask in MASKS:
        groups = {}
        for name in names:
            groups.setdefault(canonical(packed[mask, name]), []).append(name)
        for family, allowed in FAMILIES.items():
            partitions = []
            for encoded, members in sorted(groups.items()):
                vectors = [[truth for truth, query in zip(truths[name], queries)
                            if query["kind"] in allowed] for name in members]
                agrees = all(canonical(vector) == canonical(vectors[0]) for vector in vectors[1:])
                partitions.append({"projection": json.loads(encoded), "cases": members,
                                   "common_truth_vector": vectors[0] if agrees else None})
            submasks = [{"mask": sub, "sufficient": sufficient[sub, family],
                         "conflict_count": family_conflicts[sub, family]["count"],
                         "first_conflict_ordinal": family_conflicts[sub, family]["first_ordinal"]}
                        for sub in proper_submasks(mask)]
            certificates.append({"ordinal": len(certificates), "stratum": stratum, "mask": mask,
                "family": family, "sufficient": sufficient[mask, family],
                "inclusion_minimal": sufficient[mask, family] and not any(row["sufficient"] for row in submasks),
                "partitions": partitions, "proper_submasks": submasks})

    summary = {"stratum": stratum, "cases": len(names), "entities": len(entities),
               "truth_rows": len(names) * len(queries), "projections": len(names) * len(MASKS),
               "pair_mask_comparisons": pair_ordinal, "certificates": len(certificates),
               "families": {family: {"sufficient_masks": [mask for mask in MASKS if sufficient[mask, family]],
                   "minimal_masks": [row["mask"] for row in certificates
                                     if row["family"] == family and row["inclusion_minimal"]],
                   "conflict_rows": sum(family_conflicts[mask, family]["count"] for mask in MASKS),
                   "conflicts_by_mask": {mask: family_conflicts[mask, family] for mask in MASKS}}
                   for family in FAMILIES}}
    return {"certificates": certificates, "summary": summary}
