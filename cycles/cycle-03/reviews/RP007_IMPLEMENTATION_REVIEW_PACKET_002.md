# RP-007 implementation review packet 002

**Review purpose:** follow-up source review after packet 001 findings  
**Status:** reviewed; superseded by packet 003 after recorded findings
**Candidate execution:** none

## Exact current bytes

Review exactly the following file bytes as recorded in the current PR #153 branch. The listed SHA-256 values identify each review target.

| File | SHA-256 | Review role |
| --- | --- | --- |
| `research/RP007/producer.py` | `23b5a61322defa6c48d7df986a9a2a6a797ce69b5a9b1b7150b9d747c837a1ae` | Independent deterministic evidence producer |
| `research/RP007/verifier.py` | `5fac99da0f4c4f89740baac5290d2043185596d7a9140f08af46d24d726ccd47` | Independent event replay and exact evidence-byte verifier |
| `research/RP007/IMPLEMENTATION_DESIGN_001.md` | `64c3b4a76796449e92e8d928b618a5ad1e6f4904b061deaedcca42414a4d7dc3` | Source boundary and review design |
| `research/RP007/PROTOCOL_V1.md` | `3ee7d4dcbe4bbcd5af577a9ee4258f8031980c5045c50f6ed24978e17a97d34f` | Data and evidence contract |
| `tests/test_rp007_source_parity.py` | `7ab3f3497bed240db71584b30baaad35e13df52ec754f9f70dd58ce4836a9f08` | Toy-only source controls |
| `research/RP007/candidate-inputs/F4.json` | `37ce4c35a563dbbe909b2639d77ea04c4f7ad9a5e98a617ce2019542bc52d291` | Frozen preparation input, F4 |
| `research/RP007/candidate-inputs/F5.json` | `13bfdaee6d38f30377d4202b99375231821015bea98334ffad6c2e5baa5a8d63` | Frozen preparation input, F5 |

## Follow-up questions

1. Confirm exact F4/F5 entity universes, case IDs, topology slots, operation arities, liveness, and copy/fork state preservation.
2. Confirm that producer and verifier have separate event reconstruction and answer logic, with no project-specific imports or shared executable code.
3. Confirm that both paths implement the same six query meanings and the required deterministic query, mask, pair, family, and conflict order.
4. Confirm every equal-projection comparison, typed witness, partition, proper-submask index, sufficient mask, and incomparable minimal mask is retained.
5. Confirm the verifier rejects noncanonical JSONL bytes, rows above 448 bytes, aggregate evidence above 640 MiB, and non-row evidence above 64 MiB.
6. Identify remaining gaps in exact input-byte checks, manifest and receipt validation, durable capped writing, interrupted attempts, runtime/memory supervision, and no-retry behavior.
7. Review only the listed bytes. Do not open or run on F4/F5 inputs. Keep defect findings separate from suggestions and do not infer empirical or scientific results.

## Status and limits

Packet 001's source review found the issues listed in `RP007_IMPLEMENTATION_AI_REVIEW_001.md`. The internal AI source-only review of this packet's hashes is recorded in `RP007_IMPLEMENTATION_AI_REVIEW_002.md`. It found that required pair-outcome counts were missing from `summary.json`, alongside acknowledged runner, manifest/receipt, interruption, and aggregation gaps. The summary defect was corrected in new source bytes listed by packet 003. This packet creates no source freeze, Test, or run authorization.
