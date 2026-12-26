# Cycle 03 construction and overlap review 001

Date 2026-12-21. Status: preparation review. No candidate input file or query answer was generated.

## Reproduction

The answer-free checker `scripts/check-finite-lineage-design.py` was rerun against the payload-free RP004 structure export with SHA-256 `b448013d9f849f51af1bf026c9bf7b666bd5110a32aa28315c84c1e2819ff1ea`. It reproduced the forced-equality components and restricted-growth-string partitions for every proposed topology.

| Stratum | Per-topology partition counts | Cases |
| --- | --- | ---: |
| F4 | 5, 2, 5, 5 | 17 |
| F5 | 5, 5, 14, 14 | 38 |

The finite work inventory is 4,440 FULL truth rows, 440 projections, 6,712 within-stratum pair/mask records, and 32 family/mask/stratum certificates. The truth-row total follows the registered `3n² + 3n` query count per case. The pair/mask total is `(choose(17,2) + choose(38,2)) × 8`. No cross-stratum pairs are included.

## Overlap definitions and design determination

The checker reproduced the D/L/R/O classification recorded in the design draft.

- D marks a parent-closed three-entity parent-DAG match. It ignores operation labels and can omit a fork sibling.
- L also matches operation labels and includes the fork-sibling relation, while ignoring the order of independent events.
- R is an L match whose represented operations include every output, making the selected events replayable as a sublog.
- O is a strict ordered event subsequence after entity relabeling. A contiguous prefix is stricter than O.

Use D only as a broad graph-motif disclosure. Use L, R, and O to distinguish operation-labelled reuse, replayable sublogs, and ordered reuse. Report the full table with every case. Do not describe D overlaps as replayable sublogs.

The exclusion rule is fixed at the structural-design level. Exclude malformed event logs, violations of copy/fork state preservation, duplicate full event structures after canonical ID relabeling within a stratum, and an exact contiguous event-prefix replay of an RP004 fixture. Do not exclude a valid topology solely because it contains a D, L, R, or O motif. This keeps motif reuse visible and avoids outcome-directed removal of cases. The current table has no exact contiguous-prefix match. F4-04 and F5-02 have O matches with interposed events. Full candidate cases have four or five entities, so none is isomorphic as a complete construction to a three-entity RP004 fixture.

Keep all eight proposed topology slots. They are a purposive finite stress grid with stated contrasts, not a representative sample or a minimal cover. Structural reuse remains a limitation on how broadly a future result can be interpreted.

## Boundary and remaining work

This review settles the answer-free partition arithmetic and the proposed motif/exclusion rules for preparation. It does not generate candidate inputs, inspect answers, establish novelty, or authorize execution. The source/input freeze, Test, resource commitment, pre-execution checkpoint, and separate run decision remain outstanding.
