# Decision D-0024 — Author RP-007 candidate inputs for review

**Date:** 2026-12-21  
**Decision-maker:** Omer Asim Ozturk, project owner  
**Status:** ACCEPTED — preparation only

## Recorded acceptance

The project owner accepted the limited preparation scope in `docs/decisions/PROPOSED_DECISION_0024_RP007_CANDIDATE_INPUT_PREPARATION.md`, SHA-256 `0cc482bcb3f491a8a15efea0eb89704fcdddca6e665b475a58bc890bb4b7d2e7`, by replying “devam edelim” to the explicit approval question in this conversation on 2026-12-21. This records acceptance of the proposal’s scope and limits. It is not acceptance of any later exact input hash or source freeze.

## Decision

Authorize preparation of the two proposed RP-007 candidate-input JSON files described in `research/RP007/PROTOCOL_V1.md`: one 17-case F4 stratum over entities `a`–`d` and one 38-case F5 stratum over entities `a`–`e`.

Author only the reviewed eight topology slots and 55 state variants, in the deterministic topology-slot and restricted-growth-string order already specified. Structural validation may check the exact schema, event arity, prior/live inputs, fresh outputs, entity coverage, copy/fork state preservation, case IDs, and ordering. Structural validation must not invoke query evaluators or produce truth rows, mask classifications, conflicts, certificates, expected outcomes, or run verdicts.

The preparation package may record the exact source and input byte lengths and SHA-256 hashes, and prepare an exact source/input freeze proposal for review. Any correction to either input requires new hashes and review of the complete pair of strata.

## Prohibited actions

This decision does not authorize running the RP-007 producer or verifier over the candidate inputs, candidate-answer generation or inspection, query evaluation, a Test, research resource allocation, an answer-bearing run, result creation, scientific claims, or Cycle closure. The inputs must remain unused by outcome-producing code until a separate owner decision accepts the exact source/input freeze and authorizes the next gate.

The proposed corpus is a finite challenge fixture. It supports no population, universal, probabilistic, novelty, or bit-optimal claim. The RP-007 verifier must remain a separately implemented source path as required by protocol v1.

The D-0023 reviewer-provenance waiver remains limited to its recorded preparation-entry scope. Neither this decision nor any AI-assisted review is represented as external or human review.

## Cycle status

Cycle 03 remains OPEN for preparation. This decision alone does not resolve `source-input-freeze`. That obligation can be reviewed after the exact candidate inputs and source/inventory hashes are prepared. The exact freeze itself, Test registration, pre-execution checkpoint, and any run remain separate gates requiring further owner action.
