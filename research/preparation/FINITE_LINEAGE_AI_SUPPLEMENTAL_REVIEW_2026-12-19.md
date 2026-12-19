# Cycle 03 supplemental AI technical assessment — 2026-12-19

**Reviewer class:** AI-assisted internal technical assessment by Codex. This is not an external human review, does not verify the identity or credentials of the original reviewer, and does not satisfy the external-review provenance gate by itself.

**Disposition:** Accept the supplemental engineering evidence for the narrowly stated technical questions, with the conditions and limits below. This disposition does not open Cycle 03, authorize candidate generation, or approve a research run.

## Review basis

The assessment was made against the following exact bytes at evidence cutoff commit `d3cc1939d6681e802f790c29b050003802b18fca`:

| Artifact | SHA-256 |
| --- | --- |
| Supplemental review request | `7a35f33fd4d74649f90dbbb33155cafdc30cc0958d6e8e5173ade24621906132` |
| Row-bound clarification | `b1407596a0af9b666f7e20be4144e6991f0f1a80c81be7164cf67332e7f39895` |
| Review bundle ZIP | `697553eaa9331a93b059f88b342dea106b21de8d969d7dbacd64c3563a7378a9` |
| 55-case synthetic stress evidence | `4b405b57ebd76ce20c058005f904f84e2af9080804ad56bceb84b2c38d9eea72` |
| Producer | `899d6b3b0e70c6b4af420fdd19b9043e790547b92caac2376586da0e27ce8868` |
| Independent verifier | `a571f0b734056775c953b7ba8b158dabdf3e51ba9d7b1e7bbd8248f119979f59` |
| Resource controls | `4cc85bf4a1021d20526ef9b87d323205c4e7e0ffe9eacd47f6c73396ccc00f17` |
| Capped writer | `4ab37dd0eee7838d58b110164e18ecf164e01b7b1b572baddbdba5bea1553e56` |
| Synthetic stress runner | `3d7532e855fbd4a6a184318bf5c014fff283217caefd9318cae9e039c7c29390` |
| Execution guard | `08020b30a22999c83196278c35c5d55d196c02dfbcfc2e898b07dbc9eb2fdc85` |
| Resource-shape and row-cap check | `7ca9c957ac9c069a24f76de52b83675d7b31abd47f36677a728f9897d3adc7d9` |
| Linux cgroups v2 workflow | `dc371ca599436541d959f063b4efb0c979aa4c96f12a9ff461426cd78c61f084` |
| Original external review record | `f41117d9fa3725e9a8bb5a8b61a96fdeab68b581d8466d1b0ae45a3da4db13eb` |

The archive's SHA-256 matches its published checksum. The archive's member manifest agrees with the listed code and evidence hashes. The 2026-10-18 revalidation response records the full 55-case answer-free run and links to Linux cgroups v2 workflow evidence. The new row-bound arithmetic was independently recalculated from its stated formula and matches F4 `62,016`, F5 `485,070`, total `547,086`.

## Findings

### 1. Full process-tree and semantic pipeline evidence

The recorded end-to-end synthetic run addresses the original reviewer’s stated gap. It exercises 17 F4 and 38 F5 cases through producer, bounded writer, and verifier, with Linux cgroups v2 setting `memory.max=536,870,912` and `memory.swap.max=0`. The reported cgroup peak is `62,435,328` bytes, with no OOM event or kill. The semantic pipeline emits `22,143` conflict rows. Process-group RSS sampling and cgroup peak accounting provide complementary measurements.

This supports entry-level feasibility for the exact finite stress inventory. It does not guarantee behavior under host suspension, persistent storage failure, metadata exhaustion, or workloads outside the tested inventory. The reported cgroup peak is an aggregate cgroup observation, so it should not be described as a per-process measurement.

### 2. Configured row cap versus semantic row count

**Decision: accept the separate placeholder row-cap test.** The configured `1,077,936` ceiling is a defensive writer limit. The placeholder stream tests that configured maximum independently. The semantic pipeline need not produce a result the query/projection semantics rule out.

The row-bound note subtracts only necessary exclusions caused by retained projection fields. Its arithmetic reproduces exactly. `547,086` is a conservative upper bound, not a demonstrated attainable count. No outcome-directed semantic stress workload should be designed to approach it solely for cap testing. The acceptance here relies on keeping the placeholder cap test and the semantic result clearly distinguished in reports.

### 3. Verifier memory retention

The bounded verifier compares conflict witnesses one row at a time and does not accumulate the conflict stream. It retains per-pair/per-mask conflict counts and first ordinals, plus query answers/truth, projections, pairs, and certificates for the finite domain. Consequently, witness-row memory does not grow with the number of emitted conflict rows, while other verifier state does grow with the fixed case/query inventory and pair-comparison count.

The 55-case cgroup evidence demonstrates acceptable resource use for this specified inventory under the tested ceiling. It does not establish a general asymptotic or cross-inventory memory bound. Preserve the finite-inventory qualification and retain the recorded row-stream comparison and cgroup measurements.

### 4. Remaining conditions and provenance

- The evidence supports the engineering revisions requested by the original review for the tested finite inventory.
- The original anonymous reviewer's identity, role, institution, and independence remain unverified. This AI assessment cannot replace the requested confidential human provenance attestation or be represented as an independent human review.
- Prior-art support remains selective and supports only the narrow contribution language already recorded. It does not establish novelty clearance.
- Host suspension and real persistent-filesystem or metadata exhaustion remain untested environmental limitations.
- No Cycle 03 obligation denominator, entry decision, Test registration, source/input freeze, resource commitment, or separate run authorization exists in the reviewed repository state.

## Recommendation

Record the engineering questions above as technically assessed, with the row-cap separation accepted and the environmental and scale limits preserved. Keep the external-review/provenance gate open until the decision-maker records the required human attestation or explicitly changes that requirement through a separate, documented governance decision. Complete a separate Cycle 03 entry decision setting the question, obligation denominator, package status, and preparation scope before opening the cycle. Candidate data or answers must remain untouched until the subsequent Test, source/input freeze, resource preflight, pre-execution checkpoint, and separate run authorization are recorded.
