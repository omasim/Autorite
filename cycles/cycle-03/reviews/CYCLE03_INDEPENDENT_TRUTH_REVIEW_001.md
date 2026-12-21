# Cycle 03 independent truth-path review 001

Date 2026-12-21. Status: source-structure and evidence-provenance review. No candidate input or answer-bearing stress artifact was opened or executed.

## Reviewed bytes

The supplemental engineering archive `research/preparation/FINITE_LINEAGE_SUPPLEMENTAL_REVIEW_BUNDLE_2026-10-21.zip` has SHA-256 `697553eaa9331a93b059f88b342dea106b21de8d969d7dbacd64c3563a7378a9`. Its checksum matches the recorded bundle value. Code-only extraction reproduced these source hashes:

| Component | Source | SHA-256 |
| --- | --- | --- |
| Producer | `research/RP006/producer.py` | `899d6b3b0e70c6b4af420fdd19b9043e790547b92caac2376586da0e27ce8868` |
| Independent replay verifier | `research/RP006/verifier.py` | `a571f0b734056775c953b7ba8b158dabdf3e51ba9d7b1e7bbd8248f119979f59` |
| Bounded writer | `research/preparation/finite_lineage_writer.py` | `4ab37dd0eee7838d58b110164e18ecf164e01b7b1b572baddbdba5bea1553e56` |
| Producer event implementation | `research/RP004/lineage.py` | `76e3c61b4b5002f5abefeecf3a68b23d43dc8177dc0a1995c7e80d3053d76deb` |
| Verifier replay implementation | `research/RP004/replay.py` | `bf831ab08e536da5f7db7eb2f5a27016e343d592e49846c6a303609716867677` |

Only code and the existing review text were read. The archive’s answer-bearing stress JSON was not opened. The recorded 55-case cgroups run and its outcomes are accepted here only as the hash-bound, limited engineering evidence described by the supplemental AI assessment.

## Findings

- The producer imports the RP004 construction/truth implementation in `lineage.py`. It constructs each log, enumerates the six query kinds, produces projections, pairs, conflicts, certificates, and summary records.
- The verifier does not import the producer. It calls the separately implemented RP004 `replay.py`, rebuilds each event log, forms its query list independently, reconstructs truth and projections, recomputes pair classifications and certificates, then compares the evidence. Bounded mode compares conflict rows one at a time and checks for missing or extra rows.
- The code uses separate event-processing implementations and query-enumeration paths. Both implement the same RP004 domain contract and are maintained in the same repository. This supports implementation separation, not separate authorship or external independence.
- The generated truth inventory is `3n² + 3n` rows per case for the six query kinds. The family split is `FULL` with all six kinds and `TOPOLOGY_STATE` with the first four. Typed Boolean, null, string, and string-array answers are compared through canonical JSON.
- The writer’s byte, row, time, and resource checks are distinct from truth generation. Its receipts bind source hashes and output bytes. These checks do not establish a general memory bound outside the declared finite inventory.

## Requirements carried into RP-007

Protocol v1 requires separate RP-007 producer and verifier implementations, separate parsing and semantic reconstruction paths, a verifier that does not import producer code, and independent checks over all exact rows, hashes, witnesses, certificates, and denominators. Before any future source freeze, the RP-007 implementation must validate the protocol’s exact case-ID ordering, exact input schema, and all file/type/order rules. The current RP006 code is a reference implementation and does not by itself satisfy every RP-007 input-contract requirement.

The independent-truth review obligation is complete as a review of the recorded implementation and evidence boundaries. The RP-007 implementation and exact source/input freeze remain open. No claim of an external human verifier or separate implementation authorship is made.
