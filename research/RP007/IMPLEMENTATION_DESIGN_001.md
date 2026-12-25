# RP-007 implementation design 001

**Status:** preparation design only  
**Date:** 2026-12-21  
**Authorization basis:** D-0023, D-0024, and D-0025  
**Execution status:** no implementation has been run on the candidate inputs

## Purpose

This note specifies the source work needed before an RP-007 execution-source freeze can be reviewed. D-0025 accepts the exact preparation hash inventory at `research/RP007/SOURCE_INPUT_FREEZE_PROPOSAL_001.json`, SHA-256 `c2e3e01a07a0c8759d78b63dc2f01a29bddd1ec16d69672734722a19baff7e48`. That inventory omits producer and verifier implementation sources, so it is not an execution-source freeze.

## Source boundaries

The producer and verifier must be separate programs with distinct source files and independent event reconstruction. They may implement the same public RP-004 semantics. The verifier must not import producer modules or reuse producer-produced in-memory facts. Shared code is limited to the standard library and immutable protocol constants copied and reviewed independently. Any shared non-standard dependency requires explicit review and hashing.

The producer owns input loading, exact-byte recording, event validation, event interpretation, query enumeration, projection, comparison, certificate construction, summary construction, and bounded output writing. It writes no valid-result receipt. It records an incomplete manifest before producing rows and finalizes a complete manifest only after all bounded files are closed and hashed.

The verifier reads only the two inputs and the saved evidence files. It parses the event logs through its own code path, reconstructs state, direct parents, birth kinds, liveness, ancestry and roots independently, and streams through every saved evidence row. It checks exact order, native answer types, all witnesses, class certificates, summary arithmetic, file caps, and exact byte hashes. It writes a verification receipt only after every check succeeds. Any mismatch produces a failure receipt and leaves the attempt incomplete.

## Deterministic work order

Within each stratum, case IDs are sorted lexicographically. Query order follows `same_state`, `ancestor`, `shared_root`, `parents`, `birth_kind`, and `alive`, then lexicographic argument tuples. Masks run from `000` through `111`. For each mask, projections follow case order. Pair endpoints are lexicographically ordered and every unordered pair is retained. Conflict rows follow mask, pair, family, then query order. Global ordinals follow the corresponding row order and begin at zero.

Each stratum is handled independently. F4 and F5 share no pair, projection class, or certificate. A stratum runner must reject a mismatched input file name, entity universe, case count, or ID inventory before any output-bearing computation.

## Output safety and resource checks

The writer must enforce the protocol ceilings while writing, not after completion. JSONL rows are compact, key-sorted UTF-8 with LF endings, and each row is at most 448 bytes. The combined conflict files are capped at 640 MiB. All evidence is capped at 640 MiB. Non-row files reserve at most 64 MiB. A preflight requires 2 GiB free space. Each append checks the row and aggregate limits before writing. A failed append leaves the partial file and first failure metadata. The program does not retry automatically or replace an earlier attempt.

The supervisor must create a unique attempt directory, write an `INCOMPLETE` manifest first, keep the exact source commit and input hashes, and record the first stop code. It must preserve partial-file hashes, enforce wall-clock and memory limits, check free space before and during execution, and require an independent supervisor process for a later authorized attempt. This design note does not select a runtime limit or allocate resources.

## Independent review checklist

Before a later freeze proposal is submitted, a reviewer should inspect the complete producer, verifier, runner, tests, dependency lock, and invocation scripts at exact hashes. Review should confirm that the verifier has no producer imports, has a different event-reconstruction method, and checks every output row rather than only totals. It should inspect type strictness, Unicode and JSON canonicalization, tie ordering, witness completeness, monotonicity controls, cap checks, interrupted writes, stale-output handling, and no-retry behavior.

Software controls may use separate toy fixtures that are not the F4/F5 candidate inputs. The candidate inputs must not be loaded by producer/verifier code until a later owner decision accepts a complete source freeze and authorizes the next gate. Test registration and the actual pre-execution checkpoint require separate authorization.

## Initial source files

Initial producer and independent replay sources exist at `research/RP007/producer.py` and `research/RP007/verifier.py`. They now implement separate event paths without importing project-specific modules. The toy-only source parity controls pass and no candidate input was opened. The revised sources have not received a second independent review. They are not a complete execution package because the durable capped runner, full manifest/hash receipt verifier, and failure recovery remain outstanding.

## Required next source inventory

A future execution-source inventory must bind the producer, independent verifier, supervisor/runner, control fixtures, control tests, environment and dependency lock, protocol, candidate inputs, exact invocation, and the source revision. It must also state the expected directories, output caps, memory and time limits, monitoring method, stop conditions, and recovery behavior. A reviewer must inspect this complete inventory before a separate owner decision can consider Test registration or execution.

## Current decision state

D-0025 accepts the preparation hash snapshot only. No query answers have been calculated, producer/verifier code has not run on candidate inputs, no Test is registered, and no research result or Cycle closure is authorized.
