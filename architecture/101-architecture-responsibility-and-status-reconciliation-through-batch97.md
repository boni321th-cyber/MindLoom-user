
# 101 — Architecture Responsibility & Status Reconciliation Update Through Batch 97

**Batch:** 98 — architecture consistency follow-up and rights-governance integration  
**Status:** IN_RESEARCH / DRAFT — cross-document audit; owner approval pending  
**Document ID:** MINDLOOM-ARCH-CONSISTENCY-UPDATE-101  
**Parent:** Batch 14 contradiction register (doc 17), owner decision brief (doc 18), capability evidence gates (doc 16)  
**Scope:** reconcile architecture documents 00–100, the new NCTB rights research, current source/readiness vocabulary, batch/phase numbering, evidence gates, and ownership boundaries.  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The original architecture contradiction audit was already completed as Batch 14 in doc 17. Doc 16's “Next batch” instruction to perform that audit was therefore a historical pointer, not an uncompleted task. This batch does not duplicate Batch 14; it extends the reconciliation to the later documents and findings through Batch 97, including a second pass on local Markdown link integrity.

The six primary components and four cross-cutting responsibilities remain coherent. No new top-level architecture layer is needed.

The current audit identifies five important documentation/control issues:

1. **Master status drift:** the master plan and README still say the detailed research history is updated through Batch 88, while the current indexed research history reaches Batch 97.
2. **Roadmap numbering collision:** the original “Sequential work programme” labels architecture workstreams as Batches 0–12, but the actual evidence/research batch history uses the same numbers for different work. Several planned filenames such as 09-autonomous-intelligence.md and 10-learner-intelligence-and-pedagogy.md now collide with existing capability evidence documents.
3. **Stale next-batch pointer:** doc 16 still asks for the contradiction audit that doc 17 already completed as Batch 14.
4. **Missing explicit source-rights release gate:** Shared Knowledge already owns licensing and provenance, but dashboard gates G01–G19 do not separately require operation-specific legal permission for OCR, storage, embeddings, retrieval, prompt/provider processing, translation, public display or model training.
5. **Owner-decision register is incomplete:** doc 18 lists D01–D13 but does not include the newly discovered NCTB rights chain, Copyright Act section 70/Rules ambiguity, or the required operation-specific source licence decision.

The 58-capability inventory, 25 Subject Engine identities, 27 direct + 31 shared-helper split, 50 inherited retrieval declarations, three callable shared tools, 20 optional dependency groups, and A–E execution classes remain internally consistent in the inspected architecture documents.

## 1. Canonical architecture — no new top-level component

The current canonical structure remains:

### Six primary components
1. Universal Learning Interface
2. Global Core
3. Subject Engine Registry — 25 topic-independent Subject Engines
4. Demand-driven Capability Runtime
5. Domain Verification
6. Teaching Delivery

### Four cross-cutting responsibilities
1. Shared Knowledge
2. Learner Intelligence
3. Independent Evaluation
4. Governance Control Plane

**Decision:** content-rights/source-use governance belongs inside existing Shared Knowledge (source identity, licensing and permitted operations) and Governance Control Plane (legal-policy gate, approval, audit and revocation). It is not a fifth cross-cutting responsibility or a seventh primary component.

## 2. Updated contradiction and responsibility register

| ID | Severity | Documents / source | Issue | Resolution / required action | Status |
|---|---|---|---|---|---|
| C20 | High | 01 X1/X4; 03; 05; 16 G01–G19; docs 95–100 | Licensing is mentioned under Shared Knowledge, but no explicit evidence-dashboard gate checks whether each source-processing operation is legally permitted. G14 user authorization and G15 factual provenance do not prove copyright permission. | Add proposed G20 source_rights_and_operation_permission. Keep it separate from identity authorization and factual correctness. Bind it to source hash, licence/legal basis, exact operation, vendor, retention, territory and term. | RESOLVED IN DOCUMENTATION DRAFT; owner/counsel approval pending |
| C21 | Medium | 00 header; README current status; batch history 89–97 | Master plan and README still state “through Batch 88” after Batches 89–97 were added. | Update plan/README status to Batch 97 and increment plan version; keep all batches IN_RESEARCH / DRAFT. | RESOLVED BY THIS BATCH |
| C22 | High | 00 section 7 vs 00 batch history; actual files 09–16 | The “Sequential work programme” uses “Batch 0–12” for workstreams, but the actual research batch IDs use those same numbers for different deliverables. Several roadmap filenames are now occupied by different documents or do not exist. | Rename section to “Architecture workstream roadmap”; use Phase/Workstream, not Batch; correct existing document links; mark future deliverables as not yet created without reserving conflicting filenames. | RESOLVED BY THIS BATCH |
| C23 | Medium | 16 section 12 vs 17 section 8 and 00 Batch 14 | Doc 16 says the next batch is the 00–16 contradiction audit. Doc 17 already records that audit as Batch 14. | Mark the doc16 next-batch pointer as superseded by Batch 14; use this update as the follow-up audit through Batch 97. | RESOLVED BY THIS BATCH |
| C24 | Medium | 17 C01 vs current 00 plan version | Doc 17 records a historical correction to plan version 2.1, while the master plan later advanced to 5.4. The contradiction register is a snapshot and its old resolution text is not a current-version statement. | Clarify C01 as historical; current plan version is 5.5 after this batch. | RESOLVED BY THIS BATCH |
| C25 | High | docs 95–100; NCTB 2026 Physics rights statement; Copyright Act 2023 | NCTB source files are free to download but marked all rights reserved; actual 2026 rightsholder/author/illustrator chain and section 70 permission remain unresolved. | Keep full OCR/page-image persistence, embeddings/RAG, translation/adaptation, public display and model training blocked until operation-specific licence or counsel-approved legal basis exists. Add D14 owner decision. | OPEN EXTERNAL EVIDENCE / OWNER DECISION |
| C26 | Medium | 03 policy authorization; 05 claim verification; 16 G14/G15 | Three different questions can be confused: user/tenant authorization, factual correctness/provenance, and legal right to process/use a source. | Define three independent dimensions: G14 authorization, G15 factual provenance/claim semantics, G20 source-rights permission. | RESOLVED IN DOCUMENTATION DRAFT |
| C27 | Medium | 95–100 vs 01/03/05/16 | Rights research is documented in appendices but was not yet integrated into the canonical source-ingestion and release contracts. | Cross-reference docs 95–100 from X1, X4, claim-release and evidence dashboard; maintain one rights ledger, not a duplicate knowledge registry. | RESOLVED IN DOCUMENTATION DRAFT |
| C28 | Low | 02 lifecycle vs 04/07 runtime admission | Doc 02 has 13 end-to-end lifecycle stages (0–12); doc 04/07 describes a 15-step Runtime Admission protocol. Similar counts/names could be confused. | Keep both: request/lesson lifecycle and per-capability admission are different scopes. Label them explicitly; do not force counts to match. | RESOLVED AS SCOPE CLARIFICATION |
| C29 | Medium | 00 baseline commit vs current branch/main heads | The master header's initial source baseline is an older commit. Main and docs branch have since advanced; source claims are tied to file digests in detailed audits. | Preserve the initial baseline as historical; record current main/docs branch heads and state that later main source changes have not been re-audited. Refresh source evidence before implementation. | OPEN SOURCE-DELTA REVIEW |
| C30 | Medium | 00 Batch 31–34 records; README Batch 31–34 links | Kinematics document links pointed to 34–37 filenames, but actual renamed documents are 43–46 | Corrected both master plan and README; verify local Markdown links against repository tree | RESOLVED IN BATCH 98 |

## 3. Canonical inventory reconciliation

| Inventory layer | Canonical value | Meaning |
|---|---:|---|
| Subject Engine identities | 25 | Stable topic-independent domain boundaries |
| Direct-declaration modules | 14 | Modules declaring direct domain capabilities |
| Shared-helper delegating modules | 11 | Subject modules delegating to common helper functions |
| Direct domain capability IDs | 27 | Direct handlers |
| Shared-helper domain capability IDs | 31 | Shared helper handlers |
| Total domain capability IDs | 58 | 27 + 31 |
| Inherited retrieval declarations | 50 | Two per Subject Engine; not part of the 58 |
| Callable shared registry tools | 3 | safe_arithmetic, symbolic_math, graph_engine |
| Static GlobalCore health labels | 8 | Not equivalent to callable tools or deployed services |
| Optional dependency groups | 20 | Package group inventory, not deployed workers |
| Common matrix test references | 55 | Smoke/execution matrix, not 55 independent correctness passes |
| Separate one_sample_t_test reference | 1 | Separate direct-engine test |
| Dedicated capability test gaps in targeted audit | 2 | molecule_analysis and chemical_equilibrium |
| Independent oracle passes | 0 established | Strategy documents do not count as runs |
| Measured resource profiles | 0 established for all 58 | CPU/RSS/latency/concurrency remain unmeasured |
| Production-approved capabilities | 0 | No capability is production-approved by these audits |

No inventory count should be used as a quality, correctness or learner-reachability count.

## 4. Architecture responsibility mapping for content rights

### 4.1 Shared Knowledge (X1) owns
- source/work identity and edition;
- source file hash and acquisition provenance;
- rights statement, licence/legal-basis reference and rights-case ID;
- operation-specific permission matrix;
- source ingestion/extraction scope;
- permitted retention and vendor/subprocessor constraints;
- retrieval eligibility, freshness, revocation and deletion;
- source lineage and page locator.

### 4.2 Governance Control Plane (X4) owns
- legal-policy rules and approval authority;
- rights review and counsel approval records;
- deny/allow decision for each source operation;
- kill switch on expired/withdrawn permission;
- audit trail and revocation;
- owner approval for any exception or commercial use.

### 4.3 Independent Evaluation (X3) owns
- factual correctness/oracle results;
- source transcription and page-review quality;
- expert review of scientific interpretation;
- originality/similarity screening as a supplementary signal.

X3 does not grant copyright permission. X4 does not certify factual truth. X1 does not turn retrieved text into verified truth.

## 5. Proposed G20 — source rights and operation permission

Add one evidence gate to document 16:

**G20 — source_rights_and_operation_permission**

PASS requires:
- exact source/work/edition and file hash;
- identified rightsholder or documented legal basis;
- signed licence, applicable exception or counsel-approved permission evidence;
- exact allowed operation(s);
- source retention/deletion terms;
- territory and effective dates;
- AI provider/vendor/subprocessor permission where relevant;
- public-display/quotation/translation/adaptation permissions where used;
- model-training/fine-tuning permission explicitly recorded;
- reviewer and approval provenance.

Operation set should distinguish:
- download/access;
- OCR/extraction;
- temporary processing;
- persistent storage;
- chunking/indexing;
- embedding/vector storage;
- private retrieval;
- prompt/provider transmission;
- public display/quotation;
- translation/adaptation;
- audio/accessibility transformation;
- model training/fine-tuning/distillation;
- backups/retention/deletion.

G20 policy:
- **Required** for every source-backed ingestion or derived-content workflow that processes third-party or user-supplied copyrighted material.
- **NOT_APPLICABLE** only where no protected third-party source is used or a documented legal analysis establishes that the operation does not require permission; reason and reviewer are mandatory.
- **UNKNOWN/BLOCKED** blocks the affected operation.
- **EXPIRED/WITHDRAWN** invalidates prior PASS and disables affected operations.
- Internal risk acceptance must not waive a missing legal right. A legal exception requires evidence and qualified review, not a product-owner checkbox.

G20 is conditional for a purely original mathematical function with no external source material. It is mandatory for NCTB full-text OCR, persistent source storage, embeddings/RAG, prompt processing, translation, public reproduction or model training.

## 6. Proposed owner decision D14 — content rights and source ingestion

Add to doc 18:

**D14 — What is the permitted source-content strategy for NCTB and other third-party educational material?**

Current evidence:
- NCTB 2026 Physics metadata records an all-rights-reserved publisher statement.
- The 1983 Ordinance's express Board copyright clause was repealed; the 2018 Act's cover clause and savings transfer create a post-2018 chain-of-title question.
- Copyright Act 2023 section 70(1) depends on rules; the 2006 Rules text is tied to the 2000 Act and no explicit education/TDM rule was located.
- No NCTB permission, author contract, licence or copyright-register record has been obtained.
- RTI is a possible records route for an eligible Bangladeshi citizen, subject to exemptions.

Options:
- **A — conservative interim policy (recommended):** no full-text OCR/page-image persistence, full-text embeddings/RAG, translation/adaptation, public display or model training absent permission/legal approval; use original teaching content and minimal bibliographic locators after review.
- **B — obtain operation-specific NCTB/actual-rightsholder licence:** pursue chain-of-title, contracts and a written licence covering each intended operation.
- **C — rely on section 70(1):** only if Bangladesh IP counsel identifies the exact operative rule and confirms that the specific digital/commercial operation is covered. Do not rely on the educational purpose label alone.
- **D — use only independently authored or clearly licensed/open educational sources:** avoid NCTB-derived expressive content until permission is resolved.

Owner decision required:
- approve the interim block policy;
- decide whether to authorize a direct rights request/RTI route;
- approve which source categories may be ingested;
- separately authorize any future code implementation of G20.

No request should be sent and no ingestion enabled by this document.

## 7. Status and roadmap corrections

### 7.1 Research batch IDs versus architecture workstreams

Actual research batches are sequential evidence/review records. The original roadmap's order numbers are architecture workstream phases. They must not share the label “Batch”.

Use:
- **Batch N** for the dated research/evidence history;
- **Phase N / Workstream** for the conceptual architecture roadmap.

This prevents Phase 6 “Autonomous Intelligence” from being confused with actual Batch 6 “Capability Correctness, Dependency & Resource Evidence”.

### 7.2 Correct document paths

Existing workstreams must link to actual documents:
- Runtime: 07-capability-runtime-architecture.md;
- capability inventory/readiness: 08-capability-dependency-and-readiness-matrix.md;
- correctness/resource evidence: 09-capability-correctness-dependency-resource-evidence.md;
- direct/shared contracts: docs 10 and 11;
- subsystem audit: doc 12;
- oracle/benchmark: doc 13;
- test quality: doc 14;
- CI/deployment parity: doc 15;
- evidence dashboard: doc 16.

Future workstreams (autonomy, learner intelligence, teaching delivery, full governance/privacy, deployment topology and ADRs) must be marked “not yet authored” until their own reviewed documents exist. Do not reserve a filename that is already used by a different document.

### 7.3 Status vocabulary

All batches 0–97 remain IN_RESEARCH / DRAFT or DOCUMENTED with owner acceptance pending, as individually stated. No batch is formally owner-approved by this audit. Batches 89–97 were documentation-only. No tests, benchmarks, code changes, database changes, merge or deployment occurred.

## 8. Source freshness and branch boundary

At this audit:
- main branch HEAD: 56bb17cee4f6416a10aa33e1bd8664a921ac86aa (“revert accidental architecture file on main”);
- docs/mindloom-architecture-plan HEAD before this batch: 5d7d4a5a3fb646ca770bad1cfa2a1a7a6f5203f4;
- original master source baseline: main at 718a804fde8716289373b67d6e187ac02f135c3b.

The old baseline remains useful as a historical reference, but it is not the current main HEAD. The current main branch source delta has not been comprehensively re-audited in this batch. Detailed source claims should remain bound to exact file/blob digests. Before implementation, refresh the relevant source call graphs, migrations, deployment config and test files against the intended implementation branch.

## 9. Required document updates in this batch

1. Update 00 plan version/status and clarify initial baseline versus current branch heads.
2. Rename the old numbered “Sequential work programme” to a phase/workstream roadmap and correct all document paths.
3. Update README current status from Batch 88 to Batch 97.
4. Add G20 to doc 16 and make it part of eligibility for source-derived operations.
5. Add D14 to doc 18.
6. Clarify in docs 01 and 05 that source-rights permission is distinct from user authorization and factual verification.
7. Extend doc 17 with C20–C30 and mark the old doc16 next-batch pointer as superseded.
8. Preserve all existing IDs and status records; do not rewrite historical batches as approved.

## 10. Batch 98 exit gate

This batch:
- confirms Batch 14 already completed the original contradiction audit;
- performs a follow-up audit through Batch 97;
- preserves the six-component/four-cross-cutting architecture;
- reconciles all core inventory counts;
- identifies and resolves the workstream-vs-batch numbering collision;
- identifies stale status and roadmap paths;
- introduces a proposed G20 source-rights gate within existing X1/X4 responsibilities;
- adds a proposed D14 owner decision;
- distinguishes authorization, factual verification and legal permission;
- records current main/docs branch freshness limits.

It does not:
- approve G20 or D14;
- decide NCTB ownership or licence scope;
- authorize OCR/RAG/model training;
- implement any code, tests or database changes;
- merge or deploy.

**Final status:** IN_RESEARCH / DRAFT. The architecture is more internally consistent after the documentation corrections, but major owner decisions, external rights evidence, source freshness review and implementation authorization remain open.


### Supplemental update — C30: renamed document links

A repository-tree check found that the Batch 31–34 records in the master plan and README pointed to kinematics documents numbered 34–37, while the actual files are numbered 43–46. Both index files have been corrected. This was a real broken-link defect missed by the earlier Batch 14 audit. All local Markdown links in README are rechecked in the final verification.

## Supplemental verification — Batch 98 repository boundary

The GitHub comparison of main against docs/mindloom-architecture-plan returned 111 changed files, all under architecture/ or docs/. No application source, tests, dependency manifests, database migrations or deployment configuration were included in this branch comparison. This confirms the current research branch remains documentation-only; it does not prove that the main branch has no source changes after the original baseline.
