"""Independent RP-007 evidence replay. This module never imports producer.py."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

QUERY_KINDS = ("same_state", "ancestor", "shared_root", "parents", "birth_kind", "alive")
FAMILY_KINDS = {"FULL": frozenset(QUERY_KINDS), "TOPOLOGY_STATE": frozenset(QUERY_KINDS[:4])}
MASKS = tuple("000" if i == 0 else format(i, "03b") for i in range(8))
STRATUM_LIMITS = {"F4": (17, 4), "F5": (38, 5)}
QUERY_ARITY = {"same_state": 2, "ancestor": 2, "shared_root": 2, "parents": 1, "birth_kind": 1, "alive": 1}
EXPECTED_SLOT_COUNTS = {"F4": (5, 2, 5, 5), "F5": (5, 5, 14, 14)}
EVENT_TEMPLATES = {
    "F4-01": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("continue", ("b",), ("c",)), ("root", (), ("d",))],
    "F4-02": [("root", (), ("a",)), ("continue", ("a",), ("b",)), ("fork", ("b",), ("c", "d"))],
    "F4-03": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("root", (), ("c",)), ("merge", ("b", "c"), ("d",))],
    "F4-04": [("root", (), ("a",)), ("root", (), ("b",)), ("copy", ("b",), ("c",)), ("continue", ("a",), ("d",))],
    "F5-01": [("root", (), ("a",)), ("continue", ("a",), ("b",)), ("fork", ("b",), ("c", "d")), ("continue", ("c",), ("e",))],
    "F5-02": [("root", (), ("a",)), ("root", (), ("b",)), ("fork", ("a",), ("c", "d")), ("merge", ("b", "c"), ("e",))],
    "F5-03": [("root", (), ("a",)), ("copy", ("a",), ("b",)), ("root", (), ("c",)), ("continue", ("c",), ("d",)), ("merge", ("b", "d"), ("e",))],
    "F5-04": [("root", (), ("a",)), ("root", (), ("b",)), ("continue", ("b",), ("c",)), ("copy", ("c",), ("d",)), ("merge", ("a", "d"), ("e",))],
}
MAX_JSONL_ROW_BYTES = 448
MAX_EVIDENCE_BYTES = 640 * 1024 * 1024
MAX_NON_ROW_BYTES = 64 * 1024 * 1024


def _canonical(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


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


def _replay_events(events: object) -> dict:
    if type(events) is not list or not events:
        raise ValueError("verifier event list")
    state = {}
    direct = {}
    birth = {}
    spent = set()
    allowed_arity = {"root": (0, 1), "continue": (1, 1), "copy": (1, 1),
                     "fork": (1, 2), "merge": (2, 1)}
    for event in events:
        if type(event) is not dict or set(event) != {"kind", "parents", "outputs"}:
            raise ValueError("verifier event fields")
        kind, parents, outputs = event["kind"], event["parents"], event["outputs"]
        if type(kind) is not str or kind not in allowed_arity or type(parents) is not list or type(outputs) is not list:
            raise ValueError("verifier event types")
        if (len(parents), len(outputs)) != allowed_arity[kind]:
            raise ValueError("verifier event arity")
        if any(type(parent) is not str for parent in parents) or len(set(parents)) != len(parents):
            raise ValueError("verifier duplicate or malformed parent")
        if any(parent not in state or parent in spent for parent in parents):
            raise ValueError("verifier unavailable parent")
        new_rows = []
        for output in outputs:
            if type(output) is not dict or set(output) != {"id", "state"}:
                raise ValueError("verifier output fields")
            ident, value = output["id"], output["state"]
            if type(ident) is not str or not ident or ident in state or any(row[0] == ident for row in new_rows):
                raise ValueError("verifier nonfresh output")
            if type(value) is not str or not value:
                raise ValueError("verifier invalid state")
            if kind in {"copy", "fork"} and value != state[parents[0]]:
                raise ValueError("verifier copy/fork state mismatch")
            new_rows.append((ident, value))
        for ident, value in new_rows:
            state[ident] = value
            direct[ident] = set(parents)
            birth[ident] = kind
        if len(state) > 12:
            raise ValueError("verifier entity ceiling")
        if kind in {"continue", "fork", "merge"}:
            spent.update(parents)
    return {"state": state, "direct": direct, "birth": birth, "spent": spent}


def _closure(direct: dict) -> dict[tuple[str, str], bool]:
    names = sorted(direct)
    reachable = {(left, right): left in direct[right] for left in names for right in names}
    for middle in names:
        for left in names:
            for right in names:
                reachable[left, right] = reachable[left, right] or (reachable[left, middle] and reachable[middle, right])
    if any(reachable[name, name] for name in names):
        raise ValueError("verifier cycle")
    return reachable


def _evaluate(world: dict, query: dict) -> object:
    kind, args = query["kind"], query["args"]
    first = args[0]
    reach = _closure(world["direct"])
    if kind == "same_state":
        return world["state"][first] == world["state"][args[1]]
    if kind == "ancestor":
        return reach[first, args[1]]
    if kind == "shared_root":
        second = args[1]
        roots = [entity for entity in world["state"] if not world["direct"][entity]]
        return any((root == first or reach[root, first]) and (root == second or reach[root, second]) for root in roots)
    if kind == "parents":
        return sorted(world["direct"][first])
    if kind == "birth_kind":
        return world["birth"][first]
    if kind == "alive":
        return first not in world["spent"]
    raise ValueError("verifier unknown query")


def _check_input(doc: object, stratum: str) -> tuple[list[dict], list[str], dict[str, dict]]:
    if stratum not in STRATUM_LIMITS or type(doc) is not dict or set(doc) != {"version", "cases"}:
        raise ValueError("verifier input envelope")
    target_cases, target_entities = STRATUM_LIMITS[stratum]
    cases = doc["cases"]
    if doc["version"] != "1.0" or type(cases) is not list or len(cases) != target_cases:
        raise ValueError("verifier input version/count")
    ids = []
    worlds = {}
    for case in cases:
        if type(case) is not dict or set(case) != {"id", "events"}:
            raise ValueError("verifier case fields")
        name, events = case["id"], case["events"]
        if type(name) is not str or not name or name in worlds:
            raise ValueError("verifier duplicate/invalid ID")
        if type(events) is not list or not events:
            raise ValueError("verifier event list")
        slot = name.rsplit("-V", 1)[0]
        template = EVENT_TEMPLATES.get(slot)
        if template is None or len(events) != len(template):
            raise ValueError("verifier reviewed topology slot")
        for event, (kind, parents, outputs) in zip(events, template):
            if type(event) is not dict or event.get("kind") != kind or event.get("parents") != list(parents):
                raise ValueError("verifier event topology mismatch")
            if type(event.get("outputs")) is not list or [row.get("id") if type(row) is dict else None for row in event["outputs"]] != list(outputs):
                raise ValueError("verifier output topology mismatch")
        worlds[name] = _replay_events(events)
        ids.append(name)
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        raise ValueError("verifier case ordering")
    entities = ["a", "b", "c", "d"] if stratum == "F4" else ["a", "b", "c", "d", "e"]
    expected_ids = [f"{stratum}-{slot:02d}-V{index:02d}"
                    for slot, count in enumerate(EXPECTED_SLOT_COUNTS[stratum], 1)
                    for index in range(1, count + 1)]
    if ids != expected_ids:
        raise ValueError("verifier topology/partition ID inventory")
    if len(worlds[ids[0]]["state"]) != target_entities or any(sorted(worlds[case]["state"]) != entities for case in ids):
        raise ValueError("verifier aligned entities")
    return cases, entities, worlds


def _queries(entities: list[str]) -> list[dict]:
    rows = []
    # Explicit loops keep this enumeration distinct from the producer path.
    for kind in QUERY_KINDS:
        arity = QUERY_ARITY[kind]
        if arity == 2:
            for first in entities:
                for second in entities:
                    rows.append({"kind": kind, "args": [first, second]})
        elif arity == 1:
            for entity in entities:
                rows.append({"kind": kind, "args": [entity]})
        else:
            raise ValueError("protocol query arity")
    return rows


def _encode(world: dict, entities: list[str], mask: str) -> dict:
    fields = {}
    for position, field in enumerate(("state", "parents", "birth_kind")):
        if mask[position] != "1":
            continue
        if field == "state":
            fields[field] = {entity: world["state"][entity] for entity in entities}
        elif field == "parents":
            fields[field] = {entity: sorted(world["direct"][entity]) for entity in entities}
        else:
            fields[field] = {entity: world["birth"][entity] for entity in entities}
    return {"entities": entities, "fields": fields}


def _proper(mask: str) -> list[str]:
    value = int(mask, 2)
    return [candidate for candidate in MASKS if int(candidate, 2) != value and
            int(candidate, 2) & value == int(candidate, 2)]


def _line_rows(path: Path) -> Iterator[tuple[bytes, object]]:
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            if not raw.endswith(b"\n") or raw.startswith(b"\xef\xbb\xbf"):
                raise ValueError(f"bad JSONL framing {path.name}:{line_number}")
            if len(raw) > MAX_JSONL_ROW_BYTES:
                raise ValueError(f"oversized JSONL row {path.name}:{line_number}")
            try:
                yield raw, json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                raise ValueError(f"bad JSONL row {path.name}:{line_number}") from error


def _compare_file(path: Path, expected: Iterable[object]) -> int:
    observed = _line_rows(path)
    count = 0
    for count, row in enumerate(expected, 1):
        try:
            raw, actual = next(observed)
        except StopIteration:
            raise ValueError(f"missing evidence row in {path.name} at {count - 1}") from None
        expected_raw = (_canonical(row) + "\n").encode("utf-8")
        if len(expected_raw) > MAX_JSONL_ROW_BYTES:
            raise ValueError(f"expected row exceeds protocol cap in {path.name} at {count - 1}")
        if raw != expected_raw or _canonical(actual) != _canonical(row):
            raise ValueError(f"evidence mismatch in {path.name} at {count - 1}")
    if next(observed, None) is not None:
        raise ValueError(f"extra evidence rows in {path.name}")
    return count


def verify_stratum(doc: object, stratum: str, directory: Path) -> dict:
    """Replay and compare one stratum's four ordered streams.

    This is a source-level verifier entry point. The durable runner and
    manifest/receipt checks are added separately before a future source freeze.
    """
    output_names = ("truth.jsonl", "projections.jsonl", "pairs.jsonl", "conflicts.jsonl", "certificates.json", "summary.json")
    sizes = {name: (directory / name).stat().st_size for name in output_names}
    if sum(sizes.values()) > MAX_EVIDENCE_BYTES or sizes["conflicts.jsonl"] > MAX_EVIDENCE_BYTES:
        raise ValueError("evidence output exceeds protocol cap")
    if sizes["certificates.json"] + sizes["summary.json"] > MAX_NON_ROW_BYTES:
        raise ValueError("non-row evidence exceeds protocol reserve")
    case_rows, entities, worlds = _check_input(doc, stratum)
    ids = [case["id"] for case in case_rows]
    queries = _queries(entities)
    vectors = {name: [_evaluate(worlds[name], query) for query in queries] for name in ids}
    packed = {(mask, name): _encode(worlds[name], entities, mask) for mask in MASKS for name in ids}

    def truth_rows():
        for case_index, name in enumerate(ids):
            for query_index, query in enumerate(queries):
                yield {"ordinal": case_index * len(queries) + query_index, "case": name,
                       "query": query, "answer": vectors[name][query_index]}

    def projection_rows():
        ordinal = 0
        for mask in MASKS:
            for name in ids:
                yield {"ordinal": ordinal, "mask": mask, "case": name,
                       "projection": packed[mask, name]}
                ordinal += 1

    def _pair_and_conflict_rows():
        conflict_ordinal = 0
        pair_ordinal = 0
        for mask in MASKS:
            for left_index in range(len(ids)):
                for right_index in range(left_index + 1, len(ids)):
                    left, right = ids[left_index], ids[right_index]
                    same = _canonical(packed[mask, left]) == _canonical(packed[mask, right])
                    fam_results = {}
                    conflict_batch = []
                    for family, allowed in FAMILY_KINDS.items():
                        checks = 0
                        first = None
                        n_conflicts = 0
                        for query_index, query in enumerate(queries):
                            if not same or query["kind"] not in allowed:
                                continue
                            checks += 1
                            left_value, right_value = vectors[left][query_index], vectors[right][query_index]
                            if _canonical(left_value) != _canonical(right_value):
                                if first is None:
                                    first = conflict_ordinal
                                conflict_batch.append({"ordinal": conflict_ordinal, "mask": mask,
                                    "family": family, "cases": [left, right], "query": query,
                                    "left_truth": left_value, "right_truth": right_value})
                                conflict_ordinal += 1
                                n_conflicts += 1
                        fam_results[family] = {"checked": same, "checked_queries": checks,
                            "conflict_count": n_conflicts, "first_conflict_ordinal": first}
                    pair = {"ordinal": pair_ordinal, "mask": mask, "cases": [left, right],
                            "projections_equal": same, "families": fam_results}
                    yield pair, conflict_batch
                    pair_ordinal += 1

    def pair_rows():
        for pair, _ in _pair_and_conflict_rows():
            yield pair

    def conflict_rows():
        for _, batch in _pair_and_conflict_rows():
            yield from batch

    conflict_index = {(mask, family): {"count": 0, "first": None} for mask in MASKS for family in FAMILY_KINDS}
    pair_outcomes = {(mask, family): {"unequal_projection_pairs": 0,
                    "equal_projection_pairs": 0, "equal_projection_no_conflict_pairs": 0,
                    "equal_projection_conflict_pairs": 0}
                    for mask in MASKS for family in FAMILY_KINDS}
    pair_count = 0
    conflict_count = 0
    for pair, _ in _pair_and_conflict_rows():
        pair_count += 1
        for family, result in pair["families"].items():
            slot = conflict_index[pair["mask"], family]
            outcome = pair_outcomes[pair["mask"], family]
            if pair["projections_equal"]:
                outcome["equal_projection_pairs"] += 1
                outcome["equal_projection_conflict_pairs" if result["conflict_count"] else "equal_projection_no_conflict_pairs"] += 1
            else:
                outcome["unequal_projection_pairs"] += 1
            if slot["first"] is None and result["first_conflict_ordinal"] is not None:
                slot["first"] = result["first_conflict_ordinal"]
            slot["count"] += result["conflict_count"]
            conflict_count += result["conflict_count"]

    certificates = []
    sufficient = {(mask, family): conflict_index[mask, family]["count"] == 0
                  for mask in MASKS for family in FAMILY_KINDS}
    for mask in MASKS:
        pending = list(ids)
        classes = []
        while pending:
            pivot = pending[0]
            members = [name for name in pending if _canonical(packed[mask, name]) == _canonical(packed[mask, pivot])]
            pending = [name for name in pending if name not in members]
            for family, allowed in FAMILY_KINDS.items():
                aligned = [[value for value, query in zip(vectors[name], queries) if query["kind"] in allowed]
                           for name in members]
                common = aligned[0] if all(_canonical(aligned[0]) == _canonical(row) for row in aligned[1:]) else None
                classes.append((family, {"projection": packed[mask, pivot], "cases": members,
                                         "common_truth_vector": common}))
        for family in FAMILY_KINDS:
            partitions = [row for fam, row in classes if fam == family]
            partitions.sort(key=lambda row: _canonical(row["projection"]))
            smaller = [{"mask": lower, "sufficient": sufficient[lower, family],
                        "conflict_count": conflict_index[lower, family]["count"],
                        "first_conflict_ordinal": conflict_index[lower, family]["first"]}
                       for lower in _proper(mask)]
            certificates.append({"ordinal": len(certificates), "stratum": stratum, "mask": mask,
                "family": family, "sufficient": sufficient[mask, family],
                "inclusion_minimal": sufficient[mask, family] and not any(row["sufficient"] for row in smaller),
                "partitions": partitions, "proper_submasks": smaller})
    expected_counts = {
        "truth.jsonl": len(ids) * len(queries), "projections.jsonl": len(ids) * len(MASKS),
        "pairs.jsonl": len(ids) * (len(ids) - 1) // 2 * len(MASKS),
        "conflicts.jsonl": conflict_count,
    }
    streams = {"truth.jsonl": truth_rows(), "projections.jsonl": projection_rows(),
               "pairs.jsonl": pair_rows(), "conflicts.jsonl": conflict_rows()}
    for filename, stream in streams.items():
        actual_count = _compare_file(directory / filename, stream)
        if actual_count != expected_counts[filename]:
            raise ValueError(f"unexpected denominator in {filename}")
    summary = {"stratum": stratum, "cases": len(ids), "entities": len(entities),
        "truth_rows": expected_counts["truth.jsonl"], "projections": expected_counts["projections.jsonl"],
        "pair_mask_comparisons": expected_counts["pairs.jsonl"], "conflict_rows": conflict_count,
        "certificates": len(certificates),
        "families": {family: {"sufficient_masks": [mask for mask in MASKS if sufficient[mask, family]],
            "minimal_masks": [row["mask"] for row in certificates if row["family"] == family and row["inclusion_minimal"]],
            "conflict_rows": sum(conflict_index[mask, family]["count"] for mask in MASKS),
            "comparisons_by_mask": {mask: {**pair_outcomes[mask, family],
                "conflict_rows": conflict_index[mask, family]["count"]} for mask in MASKS},
            "conflicts_by_mask": {mask: {"count": conflict_index[mask, family]["count"],
                "first_ordinal": conflict_index[mask, family]["first"]} for mask in MASKS}}
            for family in FAMILY_KINDS}}
    cert_doc = {"stratum": stratum, "certificates": certificates}
    summary_path = directory / "summary.json"
    certificate_path = directory / "certificates.json"
    for path, expected in ((certificate_path, cert_doc), (summary_path, summary)):
        raw = path.read_bytes()
        if not raw.endswith(b"\n") or raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"bad JSON framing in {path.name}")
        try:
            actual = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValueError(f"bad JSON in {path.name}") from error
        expected_raw = (_canonical(expected) + "\n").encode("utf-8")
        if len(raw) > MAX_NON_ROW_BYTES or raw != expected_raw or _canonical(actual) != _canonical(expected):
            raise ValueError(f"evidence mismatch in {path.name}")
    return {"status": "PASS", "stratum": stratum, "cases": len(ids),
            "entities": len(entities), "truth_rows": expected_counts["truth.jsonl"],
            "projections": expected_counts["projections.jsonl"],
            "pair_mask_comparisons": expected_counts["pairs.jsonl"],
            "conflict_rows": expected_counts["conflicts.jsonl"],
            "certificates": len(certificates), "summary": summary}
