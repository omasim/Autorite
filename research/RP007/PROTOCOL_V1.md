# RP-007 protocol v1

Status: preparation protocol contract, adopted 2026-12-21. This selects the data and evidence format for any later review. It creates no candidate inputs, query answers, Test, source freeze, or run authorization.

## Domain references

Use the event semantics and typed query definitions from `research/RP004/RP004_OPERATIONAL_PROTOCOL.md`, SHA-256 `d4280ecb66a3ae7bea0dc2ef3d2b8943dca040419bea4fb57e3a552edfdaeb00`. Use the RP-006 mask fields and two inquiry profiles from `research/RP006/RP006_OPERATIONAL_PROTOCOL.md`, SHA-256 `dd0a92915be54826a8f3b8b3266c265f7566baf4de1ac87d62642b6e9234b932`. The RP-006 verifier source at `research/RP006/verifier.py`, SHA-256 `a571f0b734056775c953b7ba8b158dabdf3e51ba9d7b1e7bbd8248f119979f59`, is a reference for the existing finite comparison vocabulary. The RP-007 verifier must be a separately implemented source path.

## Inputs and validation

Any later authorized inputs consist of exactly two UTF-8 JSON documents, one per stratum. Each document has exactly `version` and `cases`. `version` is the string `1.0`. Each case has exactly `id` and `events`. Each event has exactly `kind`, `parents`, and `outputs`. Each output has exactly `id` and `state`. The event grammar is `root`, `continue`, `copy`, `fork`, and `merge` with the arities and live-input rules in the RP-004 protocol.

The F4 document has 17 cases and the public entity universe `a`, `b`, `c`, `d`. The F5 document has 38 cases and the universe `a`, `b`, `c`, `d`, `e`. Every case in a document contains exactly the full stratum universe once. Case IDs are unique and assigned in the reviewed topology-slot and restricted-growth-string order. No expected answers, masks, conflict expectations, motif labels, explanatory prose, or run verdicts occur in input documents. Event order is significant and preserved byte-for-byte.

Reject unknown or missing fields, duplicate IDs, wrong scalar/list types, invalid arity, future or unavailable inputs, repeated outputs, duplicate merge parents, wrong entity coverage, and copy/fork state changes. Do not normalize malformed inputs. Controls for these errors live outside the two research inputs and do not affect denominators.

## Query inventory and retained fields

The six query kinds are `same_state`, `ancestor`, `shared_root`, `parents`, `birth_kind`, and `alive`, with exact arities, typed answers, and event-derived meanings from RP004. Pairwise queries use every ordered pair in the stratum universe, including self pairs. Unary queries use each entity once. `FULL` contains all six kinds. `TOPOLOGY_STATE` contains the first four kinds. Query order is family-independent canonical order by kind in the listed sequence, then argument arrays in lexicographic entity-ID order.

Masks are exactly `000` through `111`. The first bit retains state (`S`), the second retains the complete direct-parent set (`P`), and the third retains birth operation (`K`). A projection includes the entire stratum entity list and only the selected fields. Parent lists are lexicographically sorted. No masks or comparison pairs cross F4 and F5.

The structural inventory is fixed at 1,020 F4 and 3,420 F5 FULL truth rows, 136 and 304 projections, 1,088 and 5,624 pair/mask records, and 16 family/mask certificates per stratum. Totals are 4,440 truth rows, 440 projections, 6,712 pair/mask records, and 32 certificates. All unordered within-stratum case pairs are present for all masks.

## Evidence files and row contracts

The finalized run directory contains `manifest.json`, `truth.jsonl`, `projections.jsonl`, `pairs.jsonl`, `conflicts.jsonl`, `certificates.json`, `summary.json`, and `verification-receipt.json`. The four JSONL files use one complete JSON object per LF-terminated row. Empty conflict output is an empty file. JSON files are one object with a final LF. All documents are UTF-8 without BOM. Objects use sorted keys and compact separators. Floats, NaN, and Infinity are forbidden. Native JSON types are preserved, including Boolean values, null, strings, and string arrays.

- `truth.jsonl` contains one `{ordinal, case, query, answer}` record for each registered query on each case. `answer` has the exact RP004 answer type.
- `projections.jsonl` contains one `{ordinal, mask, case, projection}` record per case and mask. `projection` has the stratum entity list and selected fields.
- `pairs.jsonl` contains one record for each unordered pair and mask. It records the sorted case IDs, whether projections are equal, and a result for each family. Unequal projections use `checked=false`, `checked_queries=0`, `conflict_count=0`, and `first_conflict_ordinal=null`. Equal projections use `checked=true`, the exact family query count, and the number of differing answers plus the first global conflict ordinal or null.
- `conflicts.jsonl` contains every differing answer for an equal-projection comparison. Each row includes a global ordinal, mask, family, ordered case pair, query, and both typed truth values. It is ordered by mask, case pair, family, and query order. No witness is omitted after the first.
- `certificates.json` contains one certificate per stratum, family, and mask. It records the complete equivalence classes induced by projection equality, the common answer vector for each conflict-free class, an explicit conflict marker for a class with disagreement, mask sufficiency, and each proper submask’s sufficiency and conflict-count/first-ordinal index. Report all incomparable inclusion-minimal masks.
- `summary.json` is derived from the above records and reports counts by stratum, family, mask, and outcome. Its top-level `conflict_rows` equals the number of rows in `conflicts.jsonl`. For every family/mask it includes `unequal_projection_pairs`, `equal_projection_pairs`, `equal_projection_no_conflict_pairs`, `equal_projection_conflict_pairs`, and `conflict_rows`. Equal-projection outcomes partition the equal-projection count, and unequal plus equal counts equal the pair/mask denominator. `conflicts_by_mask` records each mask's total as `{count, first_ordinal}`.
- `verification-receipt.json` records pass/fail, source commit, protocol hash, exact input hashes and lengths, evidence paths/hashes/lengths, independent verifier source hash, inventory counts, and any failure code. It is written after the manifest and remains outside the manifest’s evidence inventory to avoid a hash cycle.

The manifest binds the protocol and schema versions, source commit, both input hashes and byte lengths, query/mask definitions, the exact file list, all expected denominators, limits, and deterministic ordering. Hashes use lowercase SHA-256 hex over exact file bytes. The manifest lists all inputs and evidence except itself and the later verification receipt. A failed or interrupted attempt preserves an `INCOMPLETE` manifest and a failure receipt with partial-file hashes. It never writes a valid result or retries automatically.

## Determinism and comparison rules

Case IDs are ordered lexicographically within each stratum. Masks are ordered `000` through `111`. Pair endpoints are lexically sorted and each pair occurs once per mask. Query family and query order follow the inventory above. Object keys are sorted. Arrays preserve the specified semantic order. These rules also control global conflict ordinals.

Compare answers only when complete canonical projections are byte-equal. For equal projections, compare all queries in the selected family and retain every differing typed answer. Record an equal-projection comparison with no differences explicitly as a no-conflict pair. Never infer a conflict or sufficiency result from topology labels. Certificates preserve all projection classes, conflicts, and incomparable minima.

## Limits and failure handling

The proposed maximum is 448 UTF-8 bytes per JSONL row, 640 MiB for conflict witnesses, 640 MiB for all evidence, a 64 MiB reserve for non-row files, and at least 2 GiB free space before execution. Stop before exceeding a cap. Preserve partial output and record the first failure. An independent preflight must check the exact proposed inputs and output structure after a separate input freeze. These are protocol ceilings, not a resource commitment or approval to run.

The separate verifier parses and reconstructs event facts independently. It must not import producer parsing, query enumeration, projection, conflict, or certificate logic. It independently verifies input legality, query coverage, truth types and values, projections, every pair/mask status, every witness, certificates, summary arithmetic, and all hashes. Any disagreement fails the attempt and preserves both outputs for diagnosis.

## Approval boundary

This protocol completes the preparation contract for input, truth, projection, conflict, certificate, and failure records. It does not freeze source or candidate inputs, register a Test, allocate execution resources, complete the actual pre-execution checkpoint, or authorize a run. Those remain separate Cycle 03 obligations and decisions.
