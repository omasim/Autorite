"""Toy-fixture controls for separate RP-007 source paths; never reads candidates."""
import json
import tempfile
import unittest
from pathlib import Path

from research.RP007 import producer, verifier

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


def toy_events(slot):
    states = {}
    result = []
    for kind, parents, outputs in TOPOLOGIES[slot]:
        if kind == "root":
            values = ["A"]
        elif kind in {"copy", "fork"}:
            values = [states[parents[0]]] * len(outputs)
        else:
            values = ["B"] * len(outputs)
        result.append({"kind": kind, "parents": list(parents),
                       "outputs": [{"id": entity, "state": value} for entity, value in zip(outputs, values)]})
        for entity, value in zip(outputs, values):
            states[entity] = value
    return result


def toy_document(stratum):
    slot_counts = producer.SLOT_COUNTS[stratum]
    cases = []
    for slot_number, count in enumerate(slot_counts, 1):
        slot = f"{stratum}-{slot_number:02d}"
        for case_number in range(1, count + 1):
            cases.append({"id": f"{slot}-V{case_number:02d}", "events": toy_events(slot)})
    return {"version": "1.0", "cases": cases}


class RP007SourceParityTests(unittest.TestCase):
    def test_separate_event_paths_agree_on_toy_lineage(self):
        events = toy_events("F4-03")
        produced = producer._construct(events)
        replayed = verifier._replay_events(events)
        entities = ("a", "b", "c", "d")
        for query in producer.query_inventory(entities):
            self.assertEqual(producer._truth(produced, query), verifier._evaluate(replayed, query))
        for mask in producer.MASKS:
            self.assertEqual(producer.projection(produced, entities, mask),
                             verifier._encode(replayed, list(entities), mask))

    def test_fixed_topology_id_and_entity_universe_are_required(self):
        for stratum in ("F4", "F5"):
            doc = toy_document(stratum)
            producer.validate_domain(doc, stratum)
            verifier._check_input(doc, stratum)
            bad = {"version": doc["version"], "cases": [dict(case) for case in doc["cases"]]}
            bad["cases"][0] = dict(bad["cases"][0])
            bad["cases"][0]["events"] = toy_events("F4-02" if stratum == "F4" else "F5-02")
            with self.assertRaises(ValueError):
                producer.validate_domain(bad, stratum)
            with self.assertRaises(ValueError):
                verifier._check_input(bad, stratum)

    def test_duplicate_json_keys_are_rejected_independently(self):
        raw = b'{"version":"1.0","version":"1.0","cases":[]}'
        for module in (producer, verifier):
            with self.assertRaises(ValueError):
                module.load_json_bytes(raw)

    def test_summary_reports_each_pair_outcome_by_mask_and_family(self):
        emitted = {name: [] for name in ("truth.jsonl", "projections.jsonl", "pairs.jsonl", "conflicts.jsonl")}

        def capture(name, row):
            emitted[name].append(row)

        result = producer.produce_stratum(toy_document("F4"), "F4", capture)
        summary = result["summary"]
        for family in producer.FAMILIES:
            for mask in producer.MASKS:
                comparisons = summary["families"][family]["comparisons_by_mask"][mask]
                rows = [row for row in emitted["pairs.jsonl"] if row["mask"] == mask]
                equal = [row for row in rows if row["projections_equal"]]
                unequal = len(rows) - len(equal)
                with_conflict = sum(row["families"][family]["conflict_count"] > 0 for row in equal)
                no_conflict = len(equal) - with_conflict
                conflict_rows = sum(row["families"][family]["conflict_count"] for row in rows)
                self.assertEqual(comparisons, {
                    "unequal_projection_pairs": unequal,
                    "equal_projection_pairs": len(equal),
                    "equal_projection_no_conflict_pairs": no_conflict,
                    "equal_projection_conflict_pairs": with_conflict,
                    "conflict_rows": conflict_rows,
                })

    def test_verifier_reconstructs_toy_summary_outcome_counts(self):
        emitted = {name: [] for name in ("truth.jsonl", "projections.jsonl", "pairs.jsonl", "conflicts.jsonl")}

        def capture(name, row):
            emitted[name].append(row)

        result = producer.produce_stratum(toy_document("F4"), "F4", capture)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for name, rows in emitted.items():
                raw = "".join(producer.canonical(row) + "\n" for row in rows)
                (directory / name).write_text(raw, encoding="utf-8")
            (directory / "certificates.json").write_text(
                producer.canonical({"stratum": "F4", "certificates": result["certificates"]}) + "\n",
                encoding="utf-8")
            (directory / "summary.json").write_text(
                producer.canonical(result["summary"]) + "\n", encoding="utf-8")
            verified = verifier.verify_stratum(toy_document("F4"), "F4", directory)
        self.assertEqual(verified["status"], "PASS")
        self.assertEqual(verified["summary"], result["summary"])


if __name__ == "__main__":
    unittest.main()
