---
{
  "schema_version": "0.1",
  "created_at": "2026-12-20",
  "updated_at": "2026-12-25",
  "relations": [
    {
      "relation": "depends_on",
      "target": "D-0023"
    },
    {
      "relation": "derived_from",
      "target": "RP-006"
    }
  ],
  "id": "RP-007",
  "type": "ResearchPackage",
  "title": "Finite lineage transfer challenge",
  "source_refs": [
    "docs/decisions/DECISION-0023_CYCLE03_PREPARATION_ENTRY.md",
    "docs/decisions/PROPOSED_DECISION_0024_RP007_CANDIDATE_INPUT_PREPARATION.md",
    "docs/decisions/DECISION-0024_RP007_CANDIDATE_INPUT_PREPARATION.md",
    "research/preparation/FINITE_LINEAGE_CHALLENGE_DRAFT.md",
    "research/RP007/PROTOCOL_V1.md",
    "cycles/cycle-03/reviews/CYCLE03_INDEPENDENT_TRUTH_REVIEW_001.md",
    "cycles/cycle-03/reviews/CYCLE03_RESOURCE_REVIEW_001.md",
    "cycles/cycle-03/reviews/CYCLE03_SOURCE_INPUT_FREEZE_REVIEW_001.md",
    "research/RP007/SOURCE_INPUT_FREEZE_PROPOSAL_001.json",
    "research/RP007/candidate-inputs/F4.json",
    "research/RP007/candidate-inputs/F5.json",
    "scripts/build-rp007-candidate-inputs.py",
    "scripts/check-rp007-candidate-inputs.py",
    "research/preparation/CYCLE03_PRIOR_ART_ADDENDUM_2026-12-21.md",
    "research/preparation/FINITE_LINEAGE_AI_SUPPLEMENTAL_REVIEW_2026-12-19.md",
    "research/preparation/FINITE_LINEAGE_SUPPLEMENTAL_REVIEW_REQUEST_2026-10-21.md",
    "research/preparation/FINITE_LINEAGE_ROW_BOUND_2026-10-21.md",
    "cycles/cycle-02/close/CYCLE02_CLOSE_BUNDLE.md",
    "research/RP007/IMPLEMENTATION_DESIGN_001.md",
    "research/RP007/producer.py",
    "research/RP007/verifier.py",
    "tests/test_rp007_source_parity.py",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_AI_REVIEW_001.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_REVIEW_PACKET_001.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_REVIEW_PACKET_002.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_AI_REVIEW_002.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_REVIEW_PACKET_003.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_AI_REVIEW_003.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_REVIEW_PACKET_004.md",
    "cycles/cycle-03/reviews/RP007_IMPLEMENTATION_AI_REVIEW_004.md"
  ],
  "aliases": [
    "RP007"
  ],
  "status": "PLANNED",
  "question_refs": [
    "Q-3",
    "Q-4"
  ],
  "scope": "Preparation for a finite test of transfer of RP006 whole-field mask classifications across the two registered inquiry families to a proposed 55-variant set of newly authored four- and five-entity lineages. No population, universal, probabilistic, foundational-novelty, or bit-optimal claim is in scope.",
  "protocol_ref": "research/RP007/PROTOCOL_V1.md",
  "cycle_ref": "cycles/cycle-03/manifest.json"
}
---

RP-007 is PLANNED for Cycle 03 preparation only. It derives its transfer question from the finite RP-006 whole-field mask classifications while proposing new four- and five-entity constructions. It has no accepted execution-source freeze, Test, execution resource commitment, producer/verifier result, or research result. The Cycle 03 entry decision D-0023 authorizes protocol and answer-free engineering preparation only. The targeted prior-art addendum records recent adjacent work and preserves narrow, non-novelty-cleared contribution language. Protocol v1 fixes the input and evidence contracts. D-0024 authorizes answer-free input preparation. D-0025 accepts the exact preparation hash snapshot. The producer and verifier sources are prepared, but their current hashes remain under review and the execution-source freeze is incomplete. Packet 001 and 002 findings were addressed in subsequent source revisions. Packet 003 review found the pair-outcome counters consistent by inspection, while noting an end-to-end verifier coverage gap. A toy-only end-to-end control then exposed and helped correct a producer/verifier full-summary mismatch. The exact current source hashes are recorded in `cycles/cycle-03/reviews/RP007_IMPLEMENTATION_REVIEW_PACKET_004.md`. Internal AI source-only review found no defect in the summary corrections, as recorded in `RP007_IMPLEMENTATION_AI_REVIEW_004.md`. The toy-only suite, including verifier summary reconciliation, passes. These are internal AI/source-development checks, not human or external review. Neither source has been run on candidate inputs. Aggregate orchestration, durable bounded writing, full manifest/input-byte and receipt validation, interruption handling, and resource supervision remain unimplemented. Candidate-input execution, Test registration, and research execution remain unauthorized.
