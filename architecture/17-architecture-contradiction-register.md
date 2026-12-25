# 17 — Architecture Contradiction Register & Cross-Document Reconciliation

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Architecture Consistency Review  
**Document ID:** MINDLOOM-ARCH-CONSISTENCY-017  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — cross-document review; not owner-approved  
**Parent documents:** 00–16 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** reconcile component ownership, subject/capability counts, optional dependency group counts, test evidence, resource readiness, runtime health claims, deployment topology and document status/history across the architecture package and inspected source.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

---

## 0. Executive conclusion

The architecture package is substantially consistent on its central design:
- six primary components and four cross-cutting responsibilities;
- 25 topic-independent Subject Engines;
- 58 domain capability IDs (27 direct + 31 shared-helper);
- 50 inherited subject-scoped retrieval declarations;
- three callable shared registry tools;
- one capability execution plane as the target runtime boundary;
- independent correctness evidence and measured resource profiles required before production;
- no unapproved merge/deployment or numeric resource budgets.

The review found documentation/status defects and evidence-classification ambiguity, which were corrected in this batch. A later API call-graph audit identified an additional high-severity production integration gap (C17), recorded below. Several source-level mismatches remain real architecture blockers, but they are now described consistently rather than being hidden as document contradictions.

No application/runtime change is authorized by this register.

---

## 1. Contradiction register

| ID | Severity | Documents/source | Conflict or ambiguity | Resolution | State |
|---|---|---|---|---|---|
| C01 | Medium | 00 master plan header vs its change log | At Batch 14 the header lagged the change log and active package | Resolved at Batch 14 to version 2.1; later research advanced the plan to version 5.5 in Batch 98. The original resolution is historical, not the current version number | RESOLVED HISTORICALLY; CURRENT HEADER UPDATED |
| C02 | Medium | 06 Subject Engine Integration vs 07/08/09 optional-library inventory | Doc 06 said “16 optional groups”; current library inventory and later audits consistently define 20 | Corrected doc 06 to 20 optional groups; no dependency installation implied | RESOLVED |
| C03 | Medium | 00 master plan structure | Batch 7 had been appended after the first change-log table and a duplicate version table was created | Normalized the master plan: Batch 7–13 are in the current batch record; one change-log heading/table remains | RESOLVED |
| C04 | Medium | README Batch 7 summary | Open-evidence line still said the 31 helper audit and subsystem call-site audit were pending after Batches 8 and 9 had completed | Updated Batch 7 open evidence and added Batch 8–13 summaries | RESOLVED |
| C05 | Low | 09/13/14 test evidence | 58 capabilities, 55 common matrix cases, 31 helper tests and separate one_sample_t_test can be misread as 58 correctness-proven capabilities | Explicitly classified 55-case matrix as smoke execution; one_sample_t_test is separately tested; molecule_analysis and chemical_equilibrium have no dedicated test references; reaction_balance is smoke-only | RESOLVED AS EVIDENCE CLARIFICATION |
| C06 | High | GlobalCore.health vs EngineRegistry source; documented in 06/07/12 | Health reports eight shared capability labels while EngineRegistry has three callable definitions | Treat health labels as declarations only; derive future health from actual registry/handler/dependency state. Do not call this eight deployed shared services | OPEN SOURCE/IMPLEMENTATION GAP |
| C07 | Medium | 25 Subject Engines vs 14 direct modules + 11 shared-helper modules | The module counts can be mistaken for a smaller engine count | Clarified: there are 25 Subject Engine identities; 14 declare direct capabilities; 11 delegate to the shared helper. Module ownership is not engine count | RESOLVED |
| C08 | Medium | 58 domain capabilities vs 50 retrieval declarations + 3 shared registry tools | Different inventory layers can be added together incorrectly | Keep separate: 58 domain capabilities, 50 inherited subject-scoped retrieval declarations, and 3 callable shared registry tools | RESOLVED |
| C09 | High | Source modules vs API routes and Render deployment | PDF/OCR/RAG modules exist, but the inspected API route surface has no document-upload endpoint and Render declares no OCR worker | Record as source modules without proven public ingestion service; do not claim OCR or document ingestion is production-deployed | OPEN IMPLEMENTATION/DEPLOYMENT GAP |
| C10 | High | VoiceEngine vs runtime timeout/worker design | Request timeout can return while inner daemon thread continues; voice jobs run through BackgroundTasks in the API process | Require killable worker, bounded concurrency, cache eviction, durable queue and hard termination evidence before production | OPEN RUNTIME GAP |
| C11 | High | Render blueprint vs local RAG storage | RAGKnowledgeBase defaults to local SQLite; Render blueprint declares no persistent disk/shared DB | Treat persistence and multi-instance sharing as unproven; select durable shared storage only after owner-approved deployment design | OPEN DEPLOYMENT GAP |
| C12 | Medium | lesson_player legacy template vs current Next.js path | Legacy HTML template has innerHTML sink and CDN script; Next.js page uses KaTeX trust=False | Keep legacy template marked reachability-unresolved; fix/retire only after exact consumer callsite is proven | OPEN SECURITY/OWNERSHIP GAP |
| C13 | Medium | Oracle strategy vs oracle evidence | 58 rows have written oracle strategies, but no oracle run is established | Preserve STRATEGY_DEFINED; do not promote to IMPLEMENTED_NOT_RUN or RUN_PASSED without artifacts | RESOLVED STATUS RULE |
| C14 | Medium | CI vs Render runtime | CI installs science-core and pypdf; Render base build installs requirements.txt only | Keep CI and target-image readiness separate; add target-image probes before production claims | OPEN CI/DEPLOYMENT GAP |
| C15 | Medium | Live topic benchmark vs Subject Engine evaluation | Topic benchmark calls AIEngine.generate_lesson, records subject_engine_executed_for_lesson=false and runs at concurrency 1 | Label it lesson-structure generation benchmark only; it is not a Subject Engine capability, oracle, voice or capacity benchmark | RESOLVED EVIDENCE CLARIFICATION |
| C16 | Medium | Vercel deployment guide vs Render blueprint | Vercel Hobby deployment instructions and Render API service exist, but authoritative frontend/backend ownership is not stated in one topology record | Add one deployment topology decision after owner confirms production traffic, API base URL, secrets and service ownership | OPEN ARCHITECTURE DECISION |
| C17 | High | /api/lesson route, QuestionRouter, TaskPlanner and EngineOutputValidator; documented in 19/20 | 58 domain capabilities are declared, but only 16 direct IDs are both routeable and allowlisted; six routeable direct IDs are blocked, five direct IDs and all 31 shared helpers are not routeable; 22 knowledge_search contracts are not allowlisted | Generate one versioned route/input/output contract from the canonical catalogue; integrate full Runtime Admission and test the actual API path before claiming learner-facing capability coverage | OPEN PRODUCTION INTEGRATION GAP |
| C18 | High | AIEngine.generate_lesson, format_engine_context, api/index.py and app/page.tsx; documented in 21 | needs_review warning reaches the prompt but is not enforced in final lesson text or separately rendered; ready_with_checks does not trigger the explicit needs_review disclosure instruction despite independent_truth_verification=false; engine_execution is not persisted with lesson_content; ClaimEvidenceAuditor is not called; _model remains in the lesson despite API comment | Add server-computed release metadata, post-generation disclosure validation, learner-visible status and privacy-minimized evidence persistence; do not treat lexical overlap as truth | OPEN FINAL-RELEASE GAP |
| C19 | Medium | QuestionRouter prompt and EngineRegistry; documented in 29 | Router prompt describes diagram/OCR/document as callable global tools, but EngineRegistry exposes only safe_arithmetic, symbolic_math and graph_engine; OCR/document modules are not registered callable tools | Prompt only for actually registered/admitted tools; describe OCR/document as unavailable until their adapters, schemas, dependencies and worker boundary exist | OPEN PROMPT/REGISTRY CONSISTENCY GAP |
| C20 | High | 01 X1/X4; 03; 05; 16 G01–G19; docs 95–100 | Source licensing is mentioned, but no explicit dashboard gate verifies operation-specific legal permission; user authorization and factual provenance are not copyright permission | Add proposed G20 source_rights_and_operation_permission under existing X1/X4; keep separate from G14 and G15 | RESOLVED IN DOCUMENTATION DRAFT; OWNER/COUNSEL APPROVAL PENDING |
| C21 | Medium | 00 header; README; batch history 89–97 | Current status still said “through Batch 88” after Batches 89–97 were indexed | Update plan version/status and README to Batch 97; retain IN_RESEARCH / DRAFT | RESOLVED IN BATCH 98 |
| C22 | High | 00 section 7 vs actual batch history and files 09–16 | Architecture phases were labelled “Batches 0–12” while actual research batches use the same numbers; planned filenames collide with existing capability documents | Rename to architecture workstream roadmap, use Phase/Workstream, correct current paths and mark future documents as not yet authored | RESOLVED IN BATCH 98 |
| C23 | Medium | 16 section 12 vs 17 and 00 Batch 14 | Doc 16 still requested the contradiction audit that doc 17 already completed as Batch 14 | Mark doc16 pointer as historical/superseded and link the Batch 98 follow-up | RESOLVED IN BATCH 98 |
| C24 | Medium | 17 C01 vs current 00 plan version | C01 records the Batch 14 version 2.1 correction but current plan has advanced to 5.5 | Clarify C01 is a historical resolution; update current master header to 5.5 | RESOLVED IN BATCH 98 |
| C25 | High | docs 95–100; NCTB 2026 Physics rights statement; Copyright Act 2023 | NCTB files are free to download but marked all rights reserved; actual 2026 rightsholder/author/illustrator chain and section 70/Rules mapping remain unresolved | Keep full OCR, page-image persistence, embeddings/RAG, translation/adaptation, public display and model training blocked absent operation-specific permission/legal approval; add D14 | OPEN EXTERNAL EVIDENCE / OWNER DECISION |
| C26 | Medium | 03 policy authorization; 05 claim verification; 16 G14/G15/G20 | User/tenant authorization, factual correctness/provenance and legal source-use permission could be conflated | Define G14 authorization, G15 factual provenance/claim semantics and G20 legal permission as separate gates | RESOLVED IN DOCUMENTATION DRAFT |
| C27 | Medium | docs 95–100 vs 01/03/05/16 | Rights research was not integrated into canonical source-ingestion and lesson-release contracts | Extend X1/X4 and docs 03/05/16; keep one rights ledger and no duplicate knowledge registry | RESOLVED IN DOCUMENTATION DRAFT |
| C28 | Low | 02 lifecycle vs 04/07 runtime admission | Doc 02 has 13 end-to-end lifecycle stages while doc 04/07 describes a 15-step Runtime Admission protocol | Keep both; they describe different scopes. Label request/lesson lifecycle separately from per-capability admission | RESOLVED AS SCOPE CLARIFICATION |
| C29 | Medium | 00 initial baseline vs current main/docs branch heads | Initial source baseline is historical; main has advanced and its full source delta has not been re-audited | Preserve baseline SHA as historical; record current heads and refresh source call graphs/migrations/config before implementation | OPEN SOURCE-DELTA REVIEW |
| C30 | Medium | 00 Batch 31–34 records; README Batch 31–34 links | Kinematics document links pointed to 34–37 filenames, but the actual renamed documents are 43–46; the referenced 34–37 paths do not exist | Correct master plan and README links to the actual 43–46 paths; verify every local Markdown link against the repository tree | RESOLVED IN BATCH 98 |

---

## 2. Canonical count and ownership reconciliation

| Concept | Canonical count | Meaning |
|---|---:|---|
| Subject Engines | 25 | Stable topic-independent domain boundaries |
| Direct-declaration modules | 14 | Modules declaring domain capabilities directly |
| Shared-helper delegating modules | 11 | Subject modules delegating to shared calculator/analysis functions |
| Direct domain capabilities | 27 | Domain-specific handlers declared in direct modules |
| Shared-helper domain capabilities | 31 | Domain-specific handlers registered from cross_discipline_capabilities.py |
| Total domain capability IDs | 58 | 27 + 31 |
| Inherited retrieval declarations | 50 | Two per Subject Engine; not included in the 58 domain capability count |
| Callable shared registry tools | 3 | safe_arithmetic, symbolic_math and graph_engine in the separate EngineRegistry |
| GlobalCore health labels | 8 | Static names; not equivalent to callable registry entries or deployed services |
| Optional dependency groups | 20 | Dependency inventory groups; not 20 deployed workers |

No count in this table is a production-readiness count.

---

## 3. Canonical evidence status reconciliation

| Evidence | Current canonical status |
|---|---|
| Source-level handler mapping | Documented for 58 domain capabilities |
| Full typed input/output schemas | Incomplete; required_fields remains presence-only metadata in current shared boundary |
| Handler-specific source bounds | Documented in docs 10 and 11; gaps remain |
| Test references | 55 common matrix IDs + separate one_sample_t_test; 31 shared helper dedicated test references |
| Test execution for this audit | Not run |
| Independent oracle implementation | Not established for any of the 58 |
| Oracle state in tracker | STRATEGY_DEFINED; no RUN_PASSED state |
| Dependency target readiness | Incomplete; CI dependency set differs from Render base |
| Resource profiles | Unmeasured for all 58 |
| Hard cancellation proof | Missing for in-process/native/provider work paths identified |
| Public document/OCR API path | Not established |
| Dedicated worker topology | Not declared in Render blueprint |
| Production eligibility | None certified |
| Formal architecture approval | Pending owner review |

---

## 4. Responsibility boundaries — canonical interpretation

1. **GlobalCore** owns subject/intent routing and composition. It must not bypass runtime admission in production.
2. **Subject Engine Registry / Capability Catalogue** owns canonical namespaced capability identity, declarations and versioned manifests.
3. **Capability Runtime** owns schema validation, authorization, dependency readiness, resource reservation, execution placement, output validation, cancellation and recovery.
4. **Domain Verification** owns claim-level correctness, independent oracles, authoritative sources and risk-tier review.
5. **Teaching Delivery** owns pedagogical sequencing and truthful rendering of verified/unverified status.
6. **Governance Control Plane** owns release policy, approval, kill switches and audit history.
7. **Evidence Dashboard** is a read model over immutable evidence; it is not a second registry or executor.
8. **Document/OCR and Voice** are separate runtime subsystems until their adapters, workers, storage and admission contracts are explicitly integrated.

---

## 5. Resolved documentation edits in this batch

- Master plan header aligned to version 2.1 and IN_RESEARCH / DRAFT.
- Optional dependency group count in doc 06 corrected from 16 to 20.
- Master plan batch history normalized; one change log table remains.
- README Batch 7 open evidence corrected and Batches 8–13 indexed.
- Oracle tracker reaction_balance test status clarified as common-matrix smoke-only.

These are documentation corrections only. No application behavior changed.

---

## 6. Remaining architecture decisions before implementation

The next architecture review should resolve, in order:
1. whether GlobalCore health becomes registry-derived and how the three existing registries/catalogues are unified without duplication;
2. authoritative production topology: Vercel frontend, Render API, storage, secrets and worker ownership;
3. canonical document-ingestion entry point, OCR worker, review authorization and durable shared store;
4. voice worker and hard-cancellation design under the actual free-tier constraints;
5. process-isolation policy for AST, SymPy, RDKit, Cantera and other parser/native workloads;
6. exact schema/evidence versioning and the point at which runtime admission becomes mandatory;
7. actual API reachability for all 58 capabilities and the route/validator contract intersection;
8. owner approval for implementation order and repository branch strategy.

Do not choose Redis, Celery, paid workers, additional microservices or new infrastructure before measuring the minimum required isolation and persistence needs.

---

## 7. Final consistency checks

The following checks were performed against the current architecture branch:
- all internal Markdown links in architecture/README.md resolve to files in the branch tree;
- all documents 00–16 have a status line;
- the master plan has one Change log heading and one version table;
- Batch 7–13 records appear once in the master plan;
- canonical counts reconcile to 25 / 27 / 31 / 58 / 50 / 3 / 20;
- no document claims that all 58 capabilities have passed independent oracles or resource benchmarks.

These are documentation-structure checks, not application tests.

---

## 8. Next batch

**Historical next step:** the owner decision brief was created as doc 18 with D01–D13. Batch 98 extends it with D14 for source-content rights. The current next action is owner review of D01–D14, external rights evidence acquisition where authorized, and a refreshed source-delta audit before any implementation. Do not begin application-code changes or deployment until explicitly authorized.

**Current conclusion:** the architecture documents now agree on core component ownership, subject/capability counts and evidence status. The remaining issues are source/runtime/deployment gaps or explicit owner decisions—not hidden document contradictions. All documents remain IN_RESEARCH / DRAFT; no implementation or production approval is implied.


### Supplemental update — Batch 98

This document's original C01–C19 register and final consistency checks are a historical Batch 14 snapshot. Batch 98 extends the register through C29 and audits the later documents 18–100. The original Batch 14 findings remain useful historical evidence; current branch consistency is governed by doc 101 and the updated README/master plan.
