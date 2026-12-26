# RP-007 implementation review packet 004

**Review purpose:** hash-bound re-review after a toy end-to-end verifier control found summary-format divergence  
**Status:** prepared for source-only review
**Candidate execution:** none

## Exact current bytes

| File | SHA-256 | Review role |
| --- | --- | --- |
| `research/RP007/producer.py` | `13ec7103debba244709c479d4cb63e56e60d9c346593ed3991eb88d0365e7c5e` | Deterministic evidence producer |
| `research/RP007/verifier.py` | `f6b7aa5d9f7f91dea1518c26e7f8ef5208122caf9b2e0d863d0f8f988fdbabff` | Independent replay and evidence verifier |
| `research/RP007/PROTOCOL_V1.md` | `0cd72c567989b5f3748cd47846657e98676c1eef3bde9c4e6c78f3048b667b8d` | Input and evidence contract |
| `research/RP007/IMPLEMENTATION_DESIGN_001.md` | `64c3b4a76796449e92e8d928b618a5ad1e6f4904b061deaedcca42414a4d7dc3` | Source boundary and review design |
| `tests/test_rp007_source_parity.py` | `79917db39c936ca1b69dc811ab1ca4e8cd68dd873b497c1c297148b48481f1f9` | Toy-only source and end-to-end controls |

## Review questions

1. Confirm the top-level summary conflict row count equals the conflict stream count and the per-mask `conflicts_by_mask` shape consistently uses `{count, first_ordinal}`.
2. Confirm producer and verifier agree on all new family/mask outcome counters and top-level summary fields. The toy-only end-to-end test now runs producer output through the independent verifier and checks the returned summary.
3. Recheck event reconstruction independence, domains and IDs, query/projection/pair/conflict order, typed witnesses, certificates, deterministic bytes, and caps.
4. Identify remaining aggregate runner, unified output, manifest/input hash, durable writer, receipt, interruption, resource-supervision, and verifier-control gaps.
5. Do not open or run on candidate inputs. Keep findings separate from suggestions.

## History and authorization limits

Packet 001 findings were corrected and recorded in AI review 001. Packet 002 review found omitted pair-outcome counts and documented implementation gaps in AI review 002. Packet 003 source inspection found the new counters consistent but identified that verifier summary reconciliation lacked end-to-end toy coverage, recorded in AI review 003. A subsequent toy-only test found and corrected a full-summary mismatch in the top-level conflict count and `first_ordinal` field. The current test suite passes locally on toy data only.

This packet creates no execution-source freeze, Test, candidate execution, or research-run authorization. The D-0025 preparation snapshot does not bind these implementation sources.
