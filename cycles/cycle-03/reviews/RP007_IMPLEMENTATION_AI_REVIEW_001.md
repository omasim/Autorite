# RP-007 implementation AI review 001

**Date:** 2026-12-25  
**Review type:** internal AI source-only review  
**Human or external status:** not a human review and not externally independent  
**Candidate inputs opened:** no  
**Code run:** no

## Reviewed source hashes

The review inspected these earlier source versions from PR #153:

- `research/RP007/producer.py` SHA-256 `9b550e25f210c29b80f4ba9651e42b417463087e34c2eb22ab11728966dd56d9`
- `research/RP007/verifier.py` SHA-256 `22032a686f13392c09ba70e4358f0067243f127b07a4b136dede6295dbc70da7`
- `research/RP007/PROTOCOL_V1.md` SHA-256 `3ee7d4dcbe4bbcd5af577a9ee4258f8031980c5045c50f6ed24978e17a97d34f`
- `research/RP007/IMPLEMENTATION_DESIGN_001.md` SHA-256 `1e443de6bf8efc4779118a0b2c00e998edd8792799e6d4f3cced17485bf04ebd`

## Confirmed defects in the reviewed version

1. The source paths checked only the number and alignment of entities. They did not require F4 handles `a`–`d` or F5 handles `a`–`e`.
2. They required sorted unique IDs but did not require the reviewed topology-slot and state-partition ID inventory.
3. The verifier compared parsed JSON values. It accepted noncanonical serialized bytes despite the protocol's sorted-key, compact JSON rule.
4. Both programs imported separate RP-004 project modules, which conflicted with the design's standard-library-only shared-code boundary.

## Material gaps

The reviewed sources had no durable capped runner, complete manifest and hash verification, verification receipt, interrupted-write handling, or source-level control suite. Those gaps remain relevant to the later execution package.

## Follow-up disposition

The project owner corrected the reviewed universe, ID inventory, and canonical-byte defects, removed both project-module imports, and added explicit topology-slot event checks. A saved toy-only test suite compares the separate producer and verifier paths and checks malformed JSON and topology rejection. It uses no candidate input. The revised producer and verifier have not received a second independent review as of this record. The implementation review packet 002 supplies the revised hashes.
