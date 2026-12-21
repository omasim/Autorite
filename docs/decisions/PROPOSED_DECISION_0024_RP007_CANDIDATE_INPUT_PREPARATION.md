# Proposed Decision 0024 — Author RP-007 candidate inputs for review

**Status:** DRAFT — project-owner approval pending  
**Decision-maker:** Not recorded  
**Date:** Proposed 2026-12-21

This is a proposed authorization only. It does not take effect by publication, PR approval, or the word “continue.” Cycle 03 remains at 6/9 until the project owner explicitly accepts or replaces this proposal.

## Proposed decision

If accepted, authorize preparation of the two proposed RP-007 candidate-input JSON files described by `research/RP007/PROTOCOL_V1.md`: one 17-case F4 stratum over entities `a`–`d` and one 38-case F5 stratum over entities `a`–`e`.

The authoring work may instantiate only the reviewed eight topology slots and 55 state variants, in the deterministic ordering already specified in the protocol. It may perform structural checks for schema, event arity, live-input rules, entity coverage, copy/fork state preservation, ordering, and duplicate identifiers. These checks must not call query evaluators or produce truth rows, mask classifications, conflicts, certificates, expected outcomes, or run verdicts.

The preparation package may record exact source and input byte lengths and SHA-256 hashes, plus a source/input freeze proposal for review. It may be committed to a review branch. Any correction to the input bytes requires new hashes and a new review of the complete pair of strata.

## Boundaries

This proposal does not authorize candidate-answer generation or inspection, execution of the producer or verifier over the candidate inputs, a Test, resource allocation, an answer-bearing run, result creation, scientific claims, or Cycle closure. The candidate inputs must remain unused by both outcome-producing paths until a separate owner decision accepts the exact source and input freeze and authorizes the next gate.

The proposed corpus is a finite challenge fixture. It does not establish population, universal, probabilistic, novel, or bit-optimal claims. Any reuse of RP-004/RP-006 source code must be identified by exact hash and kept distinct from the independently implemented RP-007 verifier path required by protocol v1.

The preparation-only reviewer waiver in D-0023 remains limited to its recorded scope. This proposal does not describe an AI review as an external or human review.

## Acceptance record

To accept, the project owner must replace this draft with a dated decision naming the decision-maker, state the accepted scope and boundaries, and identify this proposal’s final file hash. Until then, the file is a discussion draft and no candidate inputs may be created under it.
