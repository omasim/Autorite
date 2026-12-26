# Cycle 03 targeted prior-art addendum

Date 2026-12-21. Scope: focused public-index and primary-publisher update for the preparation design. This is not a systematic review and does not establish novelty.

## New adjacent work

### Provenance-graph storage

Tang et al., [“SparseCalib: a reconstruction-free query-oriented storage framework for provenance graphs”](https://doi.org/10.1007/s44443-026-01439-2), published 19 November 2026, studies compact, lossless provenance-graph storage organized around point-of-interest filtering and forward/backward tracing. It evaluates five graphs from one CADETS stream/file family. This is a close adjacent systems contribution on provenance graphs, field-level redundancy reduction, and query-oriented access. Its stated target is storage and query execution for large security-audit graphs. The Cycle 03 proposal instead compares whole-field masks against registered query answers over a finite, aligned set of synthetic event lineages. This is a distinction in question and evaluation design, not a novelty claim.

### View determinacy for graph queries

Francis, [“View-Based Query Determinacy for Walk-Based Semantics”](https://doi.org/10.4230/LIPIcs.ICDT.2026.22), studies whether regular path-query views determine target queries over graph databases under all-walks, trail, and shortest-walk semantics. This is close to the project’s information-preservation vocabulary. Its universe is database-wide and its query/view language is formal regular path queries. Cycle 03 concerns a finite-corpus mask-sufficiency classification for a fixed answer inventory. The project should continue to avoid calling its finite corpus comparison “finite determinacy.”

### Views and explanations for relational models

Rissaki, Fountalis, Gatterbauer, and Kimelfeld, [“Database Views as Explanations for Relational Deep Learning”](https://doi.org/10.14778/3801059.3801075), PVLDB 19(7), 2026, uses database views and a statistical adaptation of determinacy to explain predictions of relational models. Its granularity includes columns and relationships and its objective is model explanation. It is relevant to view selection and masked information, while differing from the proposed exact query-answer conflict comparison over event lineages.

## Wording and decision

Keep the contribution language narrow. The most defensible description remains an auditable, finite-corpus benchmark that compares declared lineage-field projections with a fixed query-answer inventory and makes state-equality variation explicit. Do not claim a new determinacy theory, a new graph-compression method, broad novelty, or population-level sufficiency. These three works increase the importance of explaining the finite benchmark’s specific decision use. They do not by themselves show an exact match to the proposed topology, mask, and query-family combination.

The targeted update is complete for the Cycle 03 preparation obligation. The search and reading were selective. A systematic literature review and novelty clearance remain out of scope.
