# Independent Architecture Consistency Audit & Readiness Decision — Batches 202–219

**Document ID:** MINDLOOM-ARCH-READINESS-225  
**Research batch:** 220  
**Status:** IN_RESEARCH / DRAFT — consistency audit complete; architecture is not ready for owner approval  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Research branch:** docs/mindloom-architecture-plan

## 1. Executive decision

The architecture research record is now reconciled through Batch 219, but the architecture is **not ready for owner sign-off**. The Batch 201 approval package is superseded.

The consistency audit confirms:
- 25 subject engines;
- 50 inherited subject-scoped declarations (25 domain_query + 25 knowledge_search);
- 58 subject-specific declarations;
- 108 effective subject-scoped declarations;
- 3 shared callable registry handlers;
- **111 canonical capability identities**;
- 55 direct deterministic capability test cases, not 58;
- 3 declared subject-specific capabilities still missing direct execution cases;
- 69 router entries and 39 subject-scoped routes missing from router;
- 19 validator bare names, with missing validator policy across most subject-specific declarations and all knowledge_search declarations;
- 11 subject engines absent from the learner subject picker;
- 12 subject IDs absent from lesson/assessment database constraints;
- explicit subject selection forces domain_query and bypasses custom subject capability selection;
- the API may continue to global AI lesson generation after no-match/failure/partial execution;
- frontend does not surface actual capability/assurance state;
- no final claim audit or immutable lesson provenance chain exists.

These are production architecture blockers, not documentation polish.

## 2. Canonical inventory and identity

| Inventory | Count | Meaning |
|---|---:|---|
| Subject engines | 25 | Dedicated sector-level engines |
| Inherited subject-scoped capabilities | 50 | 25 domain_query + 25 knowledge_search |
| Subject-specific capabilities | 58 | Engine-specific declarations |
| Effective subject-scoped declarations | 108 | Inherited + subject-specific |
| Shared callable registry handlers | 3 | safe_arithmetic, symbolic_math, graph_engine |
| Canonical capability identities | 111 | 108 subject-scoped + 3 shared |
| Historical candidate assignments | 19 | 18 unique IDs; not active |
| Direct deterministic tests | 55 | 3 of the 58 subject-specific declarations lack direct test cases |

Do not use "58 capabilities" as the total inventory. It refers only to subject-specific declarations.

## 3. Route/validator parity

The canonical identity audit (Document 209) reports:
- router has 25 domain_query, 22 knowledge_search and 22 custom subject-specific entries = 69 subject-scoped route entries;
- 39 subject-scoped declarations are missing from router (3 inherited knowledge_search + 36 subject-specific);
- validator has 19 bare names (domain_query + 18 subject-specific);
- 40 of 58 subject-specific IDs lack explicit validator entries;
- all 25 knowledge_search declarations lack a corresponding validator allowlist name;
- catalogue IDs are subject-qualified but planner/orchestrator reduce them to bare names.

The identity contract must preserve subject_id + canonical capability_id + version + manifest digest through every stage. Bare-name execution is not safe when multiple subjects declare the same name.

## 4. Learner-facing route blockers

### 4.1 Subject-selection override
The API calls QuestionRouter, but when a specific subject is selected it overwrites the selected capability with domain_query. Subject selection should constrain the subject, not erase the capability.

### 4.2 Subject picker coverage
The current learner picker contains 14 subject choices plus general/global contexts; 11 of the 25 engines are not directly selectable.

### 4.3 Authenticated persistence
The API accepts 25 subject IDs, while inspected lesson and assessment/mastery database constraints permit only 13 subject IDs plus general. Twelve subject IDs fail authenticated persistence after generation.

### 4.4 Fallback and assurance visibility
Execution no-match/failure can continue into AIEngine generation. The UI renders the lesson but does not surface capability identity, validation state or assurance. A general explanation must never look like an independently verified subject-engine result.

## 5. Evidence and lesson lifecycle blockers

- AIEngine structural/lexical checks do not establish semantic entailment.
- ClaimEvidenceAuditor is a non-integrated lexical prototype and does not authenticate source URLs.
- No final claim audit occurs after lesson generation.
- lesson_content is saved without immutable revision, claim/evidence/rights/release sidecars.
- Voice accepts raw text and is not bound to a revision digest or claim rights.
- Assessment items are not bound to validated claim IDs or immutable revisions.
- Source revocation does not propagate through lesson, voice, assessment and caches.
- Shared RAG SQLite and in-memory subject knowledge lack owner/visibility scope; upload API/UI is not present.

## 6. Assessment and learner-state blockers

- MCQ answer keys are generated by the same LLM and are not independently validated.
- Current skill_mastery is raw accuracy; one correct response can produce 100% and next-topic.
- Twelve subjects are absent from assessment/mastery constraints.
- No BKT or FSRS implementation, item calibration or delayed-retention evidence exists.
- BKT and FSRS must remain separate: KC acquisition vs atomic-memory retrievability.

## 7. Taxonomy and subject coverage blockers

- No canonical taxonomy or concept/KC graph exists.
- Existing topic prompts are benchmark fixtures, not curriculum coverage.
- No versioned curriculum overlay, prerequisite graph, alias map or dynamic topic discovery exists.
- The frontend taxonomy browser must remain deferred until all 25 subject taxonomies are reviewed and published.
- Engine code must remain topic-independent.

## 8. Pedagogy and multimodal blockers

- Current lesson prompt has strong teacher-style guidance, but no stable TeachingBeat/objective/KC/claim IDs.
- Pronounce and explain are combined into one audio segment.
- Board writing is proportionally revealed across that combined segment; exact TTS word timestamps do not prove exact write-to-speech mapping.
- Bengali reveal uses UTF-16 code-unit slicing, not grapheme-cluster boundaries.
- No Bangladeshi native-speaker voice review or educator pedagogy review was found.
- No delayed retention/transfer study exists.

## 9. Research document reconciliation

Canonical numbered documents:
- Batches 202–210: Documents 205–213, including the pre-existing canonical route, identity, security and blocker audits.
- Batch 211: Document 224 — End-to-End Lesson Output Provenance and Assurance Audit.
- Batches 212–219: Documents 215–222 — revision lifecycle, migration, BKT/FSRS, taxonomy, pedagogy, voice and learner evaluation.

The duplicate files that reused Document IDs 207–214 have been removed or moved into supporting appendices. The earlier Batch 201 sign-off document (Document 204) is explicitly marked superseded.

Supporting appendices A–M preserve oracle, resource, resilience, persistence, privacy, prompt-injection, capability benchmark/handler/oracle inventory, chemistry, import-callsite, resource-amplification and session/RLS research.

## 10. Branch and change hygiene

At the time of this audit, GitHub compare reports:
- research branch status: diverged from main;
- 954 commits ahead and 55 behind;
- 244 changed files returned;
- no changed paths outside architecture/, docs/ and root README.md.

The high commit count reflects repeated documentation-only GitHub commits. Do not merge this branch directly. Before opening/merging a PR:
1. refresh main;
2. perform a three-way rebase/merge review;
3. confirm no source/config/migration changes are introduced;
4. rerun document links and branch diff;
5. request owner approval.

No source code, test, prompt, dependency, database, migration, API, storage bucket, worker, provider, merge or deployment changed in this research batch.

## 11. Readiness decision

<badge color="warning">NOT READY FOR OWNER APPROVAL</badge>

The research package is coherent enough to continue into detailed remediation specifications, but not yet to freeze Architecture 1.0. Owner approval should be requested only after:
- canonical 111-identity contract and parity are closed;
- API route and persistence coverage for all 25 subjects is defined;
- evidence/provenance/release contract is complete;
- assessment and learner model are specified;
- taxonomy governance is complete;
- voice/board synchronization contract is exact and testable;
- security, resource and deletion policies are reconciled.

**Next:** Batch 221 — canonical capability identity, router/validator parity and 25-subject routeability remediation specification, including exact contract schema, generated manifests, migration sequence and acceptance tests.


## 12. Post-audit source addenda reconciled before Batch 221

Two further source-level clarifications were merged into the canonical Batch 211/213 documents rather than retained as duplicate numbered artifacts:

- Document 224 now records that AIEngine._verify_grounded receives the separate local-note reference from load_reference; RAG evidence embedded in engine_context is not passed through that checker. Therefore the final claim audit must use a server-owned RAG evidence manifest and cannot infer grounding from _source_supported.
- Document 216 now records the repository migration-chain subject mismatch: lesson/assessment constraints cover 13 subject engines + general while the API accepts 25; 12 subjects are absent. This is conditional on the deployed schema matching committed migrations; no live Supabase schema was queried.
- Document 216 also records the current CI gap: migration-validation executes only the voice ownership migration against a minimal PostgreSQL fixture, not the full timestamped migration chain. A read-only live-schema inspection and full-chain CI protocol are specified.
- Temporary duplicate files with document numbers 214–216 were removed after their unique findings were merged into canonical Documents 224 and 216. The numbered research sequence remains Batches 202–220.

These addenda do not change the readiness verdict: NOT READY FOR OWNER APPROVAL.
