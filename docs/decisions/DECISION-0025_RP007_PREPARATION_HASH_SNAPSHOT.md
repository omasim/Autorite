# Decision D-0025 — Accept the RP-007 preparation hash snapshot

**Date:** 2026-12-21  
**Decision-maker:** Omer Asim Ozturk, project owner  
**Status:** ACCEPTED — preparation hash snapshot only

## Recorded acceptance

The project owner accepted the exact preparation hash package by replying “devam edelim” to the explicit acceptance question in this conversation on 2026-12-21. The accepted inventory is `research/RP007/SOURCE_INPUT_FREEZE_PROPOSAL_001.json`, SHA-256 `c2e3e01a07a0c8759d78b63dc2f01a29bddd1ec16d69672734722a19baff7e48`.

## Decision

Accept and fix, for preparation and later review, only the exact source and candidate-input bytes listed in that inventory. The candidate-input files are F4 (17 cases) SHA-256 `37ce4c35a563dbbe909b2639d77ea04c4f7ad9a5e98a617ce2019542bc52d291` and F5 (38 cases) SHA-256 `13bfdaee6d38f30377d4202b99375231821015bea98334ffad6c2e5baa5a8d63`.

This decision is a preparation hash snapshot. It does not complete the execution-source freeze. The inventory explicitly lacks RP-007 producer and verifier implementation sources. Those implementation sources must be independently reviewed and hash-bound before any execution gate can be considered.

## Limits

This decision does not authorize query evaluation, candidate-answer generation or inspection, producer/verifier runs, Test registration, resource allocation, an answer-bearing run, result creation, scientific claims, or Cycle closure. Any such step requires a separate owner decision after the applicable implementation sources and pre-execution conditions are reviewed.

Cycle 03 remains OPEN for preparation. The source/input preparation obligation is resolved at the hash-snapshot level only. The Test and pre-execution obligation remains open.
