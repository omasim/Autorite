# RP-007 implementation review packet 001

**Review purpose:** source-path and software-boundary review  
**Status:** prepared for independent review  
**Candidate execution:** none

## Exact bytes supplied for review

Review the source at GitHub branch `codex/record-sites-v74-v73-local-date`, head commit `2ee22fb63e9bf0731916977c78a40bf9f086cf79`.

| File | SHA-256 | Review role |
| --- | --- | --- |
| `research/RP007/producer.py` | `9b550e25f210c29b80f4ba9651e42b417463087e34c2eb22ab11728966dd56d9` | Initial deterministic evidence producer functions |
| `research/RP007/verifier.py` | `22032a686f13392c09ba70e4358f0067243f127b07a4b136dede6295dbc70da7` | Separate replay and evidence comparison functions |
| `research/RP007/IMPLEMENTATION_DESIGN_001.md` | `1e443de6bf8efc4779118a0b2c00e998edd8792799e6d4f3cced17485bf04ebd` | Source and execution boundary design |
| `research/RP007/PROTOCOL_V1.md` | `3ee7d4dcbe4bbcd5af577a9ee4258f8031980c5045c50f6ed24978e17a97d34f` | Data and evidence contract |
| `research/RP007/candidate-inputs/F4.json` | `37ce4c35a563dbbe909b2639d77ea04c4f7ad9a5e98a617ce2019542bc52d291` | Fixed 17-case F4 preparation input |
| `research/RP007/candidate-inputs/F5.json` | `13bfdaee6d38f30377d4202b99375231821015bea98334ffad6c2e5baa5a8d63` | Fixed 38-case F5 preparation input |

## Review questions

1. Confirm the producer and verifier have separate event reconstruction and answer paths. Identify any shared executable logic that weakens independence.
2. Check canonical query, mask, case-pair, conflict, and certificate ordering against protocol v1.
3. Check native JSON type comparisons, exact schema handling, and malformed-input rejection.
4. Check whether every equal-projection pair is compared across both families and every differing answer is retained.
5. Check certificate partition coverage, common truth vectors, proper-submask counts, and all incomparable inclusion-minimal masks.
6. Identify missing checks required before a complete execution source freeze, especially input-byte binding, manifest validation, output caps, interrupted writes, supervisor behavior, and durable receipts.
7. Keep feedback source-bound. Separate confirmed defects, review concerns, and proposed improvements. Do not infer empirical or scientific findings from source inspection.

## Scope and known omissions

These are initial pure source modules. Only syntax was checked. They were not run on F4 or F5. The durable capped runner, complete manifest and hash-receipt validation, failure recovery, and control suite are not yet implemented. The current verifier checks stratum evidence streams and certificates but does not independently validate a complete run manifest or receipt.

D-0025 accepted the earlier preparation hash snapshot. It did not include these later implementation sources. This packet prepares review of the implementation bytes and creates no execution-source freeze, Test, or run authorization.
