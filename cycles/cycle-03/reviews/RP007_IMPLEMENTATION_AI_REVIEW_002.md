# RP-007 implementation AI review 002

**Review type:** Internal AI source-only follow-up review  
**Disposition:** Findings require correction; no source freeze  
**Candidate inputs opened:** No  
**Producer/verifier executed:** No

## Exact bytes reviewed

| File | SHA-256 |
| --- | --- |
| `research/RP007/producer.py` | `23b5a61322defa6c48d7df986a9a2a6a797ce69b5a9b1b7150b9d747c837a1ae` |
| `research/RP007/verifier.py` | `5fac99da0f4c4f89740baac5290d2043185596d7a9140f08af46d24d726ccd47` |
| `research/RP007/PROTOCOL_V1.md` | `3ee7d4dcbe4bbcd5af577a9ee4258f8031980c5045c50f6ed24978e17a97d34f` |
| `research/RP007/IMPLEMENTATION_DESIGN_001.md` | `64c3b4a76796449e92e8d928b618a5ad1e6f4904b061deaedcca42414a4d7dc3` |
| `cycles/cycle-03/reviews/RP007_IMPLEMENTATION_REVIEW_PACKET_002.md` | `71dba88d4d0423f93e279eef5d91c8a4e92d04e38185b05b09a6253bceba8828` |
| `tests/test_rp007_source_parity.py` | `7ab3f3497bed240db71584b30baaad35e13df52ec754f9f70dd58ce4836a9f08` |

## Findings

The producer and verifier summary builders omitted required per-stratum, family, and mask counts for unequal-projection pairs, equal-projection pairs, equal-projection pairs with no conflicts, and equal-projection pairs with conflicts. The protocol requires these outcome counts in `summary.json`. The pair stream contained enough information to derive them, but the summaries did not meet the contract.

Material integration gaps also remain. There is no durable runner/writer, complete manifest and exact input-byte hash/length validation, verification receipt writer/validator, failure receipt path, interrupted-attempt preservation/no-retry supervisor, or runtime/memory/free-space control. Producer and verifier operate one stratum at a time and lack an aggregate run-directory orchestrator.

The review found the fixed F4/F5 universes, case-ID and topology checks, duplicate-key rejection, separate event reconstruction, canonical evidence-row checks, and size limits represented in the reviewed sources. The query, projection, pair, conflict, certificate, and minimal-mask paths appeared consistent on source inspection. The toy controls were inspected. They were not run during this review and provide no full verifier evidence/cap/control suite.

## Correction status

The missing summary outcome fields were added to both source paths and specified in Protocol v1. A toy-only control was added to compare the producer's summary against its emitted toy pair records. These changes have new hashes recorded in review packet 003 and await another hash-bound source review. The integration gaps remain open.

This is an internal AI review, not a human or external review. No candidate input was opened and no candidate answer was computed. No Test, execution-source freeze, producer/verifier candidate run, or research run is authorized.
