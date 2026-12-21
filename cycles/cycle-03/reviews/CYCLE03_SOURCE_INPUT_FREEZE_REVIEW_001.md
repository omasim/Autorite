# Cycle 03 source/input freeze-preparation review 001

Date: 2026-12-21. Status: exact preparation bytes reviewed; no freeze accepted. This review is internal and hash-focused. It is not represented as an external human review.

## Authorization boundary

D-0024 authorizes only candidate-input preparation and a freeze proposal. The accepted decision SHA-256 is recorded in the proposal. The two input files were authored under that boundary. They have not been used by an RP-007 producer or verifier. No query evaluator was invoked, and no query answers, projections, mask classifications, conflicts, certificates, Test, or research run were produced.

## Structural reproduction

The authoring script and a separate structural-only checker both use the eight fixed template slots and the predeclared copy/fork equality constraints. The checker independently enumerates restricted-growth partitions over entity positions, filters the required equalities, verifies the event structures and live-input transitions, checks exact input keys and entity coverage, and confirms the canonical case order. It imports neither the authoring script nor query/truth code.

The checker passed with 55 cases and these slot counts:

| Slot | Cases |
| --- | ---: |
| F4-01 | 5 |
| F4-02 | 2 |
| F4-03 | 5 |
| F4-04 | 5 |
| F5-01 | 5 |
| F5-02 | 5 |
| F5-03 | 14 |
| F5-04 | 14 |

## Exact input hashes

| Input | Cases | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `research/RP007/candidate-inputs/F4.json` | 17 | 14,671 | `37ce4c35a563dbbe909b2639d77ea04c4f7ad9a5e98a617ce2019542bc52d291` |
| `research/RP007/candidate-inputs/F5.json` | 38 | 40,593 | `13bfdaee6d38f30377d4202b99375231821015bea98334ffad6c2e5baa5a8d63` |

The separate `SOURCE_INPUT_FREEZE_PROPOSAL_001.json` records the exact byte length and SHA-256 for these inputs and the preparation source files. Its entries were rechecked by a second direct file-hash pass and by the system `shasum -a 256` utility. Every listed byte count and hash matched. The structural checker reported PASS.

The exact proposed-freeze record is 3,557 bytes with SHA-256 `c2e3e01a07a0c8759d78b63dc2f01a29bddd1ec16d69672734722a19baff7e48`. The accepted D-0024 authorization source is 2,868 bytes with SHA-256 `a4d533675c8c3fa740a01516c78a9b8247168a6e3209a473b89a9bae7cc1854a`.

## Disposition

The `source-input-freeze` preparation obligation is complete because the exact candidate inputs and relevant preparation-source hashes are now prepared and reviewed. `SOURCE_INPUT_FREEZE_PROPOSAL_001.json` remains `PROPOSED_NOT_FROZEN` and requires owner acceptance. It covers the input authoring and structural review path. RP-007 producer and verifier implementation sources do not yet exist in the reviewed set, so a complete execution-source freeze cannot be claimed.

The inputs must remain unused by outcome-producing paths until a separate owner decision accepts the exact source/input freeze and authorizes the next gate. Test registration, research resource allocation, the actual pre-execution checkpoint, any research run, scientific result, and Cycle closure remain unauthorized.
