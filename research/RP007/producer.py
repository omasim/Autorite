"""RP-007 evidence producer. Never invoked implicitly.

The verifier lives in verifier.py and imports none of this module. Candidate
inputs are read only when a caller explicitly invokes the later run wrapper.
"""
from __future__ import annotations

import itertools
import json
from typing import Callable

KINDS = ("same_state", "ancestor", "shared_root", "parents", "birth_kind", "alive")
ARITY = {"same_state": 2, "ancestor": 2, "shared_root": 2, "parents": 1, "birth_kind": 1, "alive": 1}
FAMILIES = {"FULL": KINDS, "TOPOLOGY_STATE": KINDS[:4]}
FIELDS = ("state", "parents", "birth_kind")
MASKS = tuple(f"{n:03b}" for n in range(8))
UNIVERSES = {"F4": (17, ("a", "b", "c", "d")), "F5": (38, ("a", "b", "c", "d", "e"))}
SLOT_COUNTS = {"F4": (5, 2, 5, 5), "F5": (5, 5, 14, 14)}
TOPOLOGIES = {
    "F4-01": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("continue", ("b",), ("c",)), ("root", (), ("d",))],
    "F4-02": [("root", (), ("a",)), ("continue", ("a",), ("b",)), ("fork", ("b",), ("c", "d"))],
    "F4-03": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("root", (), ("c",)), ("merge", ("b", "c"), ("d",))],
    "F4-04": [("root", (), ("a",)), ("root", (), ("b",)), ("copy", ("b",), ("c",)), ("continue", ("a",), ("d",))],
    "F5-01": [("root", (), ("a",)), ("continue", ("a",), ("b",)), ("fork", ("b",), ("c", "d")), ("continue", ("c",), ("e",))],
    "F5-02": [("root", (), ("a",)), ("root", (), ("b",)), ("fork", ("a",), ("c", "d")), ("merge", ("b", "c"), ("e",))],
    "F5-03": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("root", (), ("c",)), ("continue", ("c",), ("d",)), ("merge", ("b", "d"), ("e",))],
    "F5-04": [("root", (), ("a",)), ("root", (), ("b",)), ("continue", ("b",), ("c",)), ("copy", ("c",), ("d",)), ("merge", ("a", "d"), ("e",))],
}


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def load_json_bytes(raw: bytes) -> object:
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("BOM is not allowed")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("invalid UTF-8 JSON") from error


def query_inventory(entities: tuple[str, ...]) -> list[dict]:
    result = []
    for kind in KINDS:
        arity = ARITY[kind]
        for args in itertools.product(entities, repeat=arity):
            result.append({"kind": kind, "args": list(args)})
    return result


def _construct(events: object) -> dict:
    if type(events) is not list or not events:
        raise ValueError("event list")
    nodes: dict[str, dict] = {}
    live: set[str] = set()
    arities = {"root": (0, 1), "continue": (1, 1), "copy": (1, 1), "fork": (1, 2), "merge": (2, 1)}
    for event in events:
        if type(event) is not dict or set(event) != {"kind", "parents", "outputs"}:
            raise ValueError("event fields")
        kind, parents, outputs = event["kind"], event["parents"], event["outputs"]
        if type(kind) is not str or kind not in arities or type(parents) is not list or type(outputs) is not list:
            raise ValueError("event types")
        if (len(parents), len(outputs)) != arities[kind]:
            raise ValueError("event arity")
        if any(type(parent) is not str for parent in parents) or len(set(parents)) != len(parents):
            raise ValueError("parent types or duplicates")
        if any(parent not in live for parent in parents):
            raise ValueError("parent unavailable")
        prepared = []
        for output in outputs:
            if type(output) is not dict or set(output) != {"id", "state"}:
                raise ValueError("output fields")
            ident, state = output["id"], output["state"]
            if type(ident) is not str or not ident or ident in nodes or any(row[0] == ident for row in prepared):
                raise ValueError("output ID is not fresh")
            if type(state) is not str or not state:
                raise ValueError("state must be a nonempty string")
            if kind in {"copy", "fork"} and state != nodes[parents[0]]["state"]:
                raise ValueError("copy/fork changed state")
            prepared.append((ident, state))
        for ident, state in prepared:
            nodes[ident] = {"state": state, "parents": sorted(parents), "kind": kind, "alive": True}
            live.add(ident)
        if kind in {"continue", "fork", "merge"}:
            for parent in parents:
                nodes[parent]["alive"] = False
                live.remove(parent)
        if len(nodes) > 12:
            raise ValueError("entity ceiling")
    return nodes


def _ancestors(nodes: dict, entity: str) -> set[str]:
    found: set[str] = set()
    pending = list(nodes[entity]["parents"])
    while pending:
        parent = pending.pop()
        if parent not in found:
            found.add(parent)
            pending.extend(nodes[parent]["parents"])
    return found


def _roots(nodes: dict, entity: str) -> set[str]:
    return {candidate for candidate in _ancestors(nodes, entity) | {entity}
            if not nodes[candidate]["parents"]}


def _truth(nodes: dict, query: dict) -> object:
    kind, args = query["kind"], query["args"]
    first = args[0]
    if kind == "same_state":
        return nodes[first]["state"] == nodes[args[1]]["state"]
    if kind == "ancestor":
        return first in _ancestors(nodes, args[1])
    if kind == "shared_root":
        return bool(_roots(nodes, first) & _roots(nodes, args[1]))
    if kind == "parents":
        return list(nodes[first]["parents"])
    if kind == "birth_kind":
        return nodes[first]["kind"]
    if kind == "alive":
        return nodes[first]["alive"]
    raise ValueError("unknown query")


def validate_domain(document: object, stratum: str) -> tuple[list[dict], tuple[str, ...]]:
    if stratum not in UNIVERSES or type(document) is not dict or set(document) != {"version", "cases"}:
        raise ValueError("input document fields or stratum")
    expected_count, expected_entities = UNIVERSES[stratum]
    cases = document["cases"]
    if document["version"] != "1.0" or type(cases) is not list or len(cases) != expected_count:
        raise ValueError("input version or case count")
    if any(type(c) is not dict or set(c) != {"id", "events"} or type(c["id"]) is not str or not c["id"]
           for c in cases):
        raise ValueError("case fields")
    ids = [case["id"] for case in cases]
    expected_ids = [f"{stratum}-{slot:02d}-V{index:02d}"
                    for slot, count in enumerate(SLOT_COUNTS[stratum], 1)
                    for index in range(1, count + 1)]
    if ids != expected_ids:
        raise ValueError("case IDs do not match the reviewed topology and partition order")
    for case in cases:
        slot = case["id"].rsplit("-V", 1)[0]
        template = TOPOLOGIES[slot]
        events = case["events"]
        if type(events) is not list or len(events) != len(template):
            raise ValueError("case does not match reviewed topology slot")
        for event, (kind, parents, outputs) in zip(events, template):
            if type(event) is not dict or event["kind"] != kind or event["parents"] != list(parents):
                raise ValueError("event does not match reviewed topology slot")
            if [output.get("id") for output in event.get("outputs", []) if type(output) is dict] != list(outputs):
                raise ValueError("output order does not match reviewed topology slot")
    graphs = [_construct(case["events"]) for case in cases]
    if any(tuple(sorted(graph)) != expected_entities for graph in graphs):
        raise ValueError("exact stratum entity universe")
    return cases, expected_entities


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
    graphs = {case["id"]: _construct(case["events"]) for case in cases}
    queries = query_inventory(entities)
    truths = {name: [_truth(graphs[name], query) for query in queries] for name in names}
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
    pair_outcomes = {(mask, family): {"unequal_projection_pairs": 0,
                    "equal_projection_pairs": 0, "equal_projection_no_conflict_pairs": 0,
                    "equal_projection_conflict_pairs": 0}
                    for mask in MASKS for family in FAMILIES}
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
                outcome = pair_outcomes[mask, family]
                if equal:
                    outcome["equal_projection_pairs"] += 1
                    outcome["equal_projection_conflict_pairs" if count else "equal_projection_no_conflict_pairs"] += 1
                else:
                    outcome["unequal_projection_pairs"] += 1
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
               "conflict_rows": sum(family_conflicts[mask, family]["count"]
                                    for mask in MASKS for family in FAMILIES),
               "families": {family: {"sufficient_masks": [mask for mask in MASKS if sufficient[mask, family]],
                   "minimal_masks": [row["mask"] for row in certificates
                                     if row["family"] == family and row["inclusion_minimal"]],
                   "conflict_rows": sum(family_conflicts[mask, family]["count"] for mask in MASKS),
                   "comparisons_by_mask": {mask: {**pair_outcomes[mask, family],
                       "conflict_rows": family_conflicts[mask, family]["count"]} for mask in MASKS},
                   "conflicts_by_mask": {mask: family_conflicts[mask, family] for mask in MASKS}}
                   for family in FAMILIES}}
    return {"certificates": certificates, "summary": summary}
