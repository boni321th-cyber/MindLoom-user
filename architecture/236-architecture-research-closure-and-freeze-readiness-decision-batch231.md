# Architecture Research Closure Checklist & Freeze-Readiness Decision

**Document ID:** MINDLOOM-ARCH-CLOSURE-236  
**Research batch:** 231  
**Status:** RESEARCH CONSOLIDATED / OWNER APPROVAL PENDING  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Research branch:** docs/mindloom-architecture-plan  
**Parents:** Documents 202–235.

## 1. Final decision

The research record is sufficiently consolidated to request an owner decision on the proposed architecture defaults, but the architecture is **not frozen or approved**.

The next work is not another redesign. It is:
1. owner approval of the 14 explicit decisions;
2. a report-only CCM inventory implementation/verification on an isolated approved branch;
3. a curated source/documentation compatibility review;
4. then staged implementation under separate approvals.

A request to continue research is not approval to change runtime behavior, dependencies, databases, migrations, merge or deploy.

## 2. Architecture boundary now established

The following architectural boundaries are consistently represented across the research record:
- 25 topic-independent Subject Engines;
- GlobalCore for lazy subject dispatch and shared orchestration;
- one canonical typed CapabilityContract with scope-qualified identities;
- external versioned taxonomy/skill graph, not hardcoded in engines;
- router/planner/orchestrator/validator derived from the canonical contract;
- independent correctness/oracle evidence distinct from structural validation;
- claim/evidence/release state distinct from lesson generation success;
- voice alignment distinct from content correctness;
- authenticated learner evidence distinct from guest lesson use;
- optional knowledge ingestion with explicit source review, rights and parser security;
- zero-cost/resource-bounded runtime admission and honest free-tier limits;
- evidence-driven assessment and mastery, not one-answer 0/100 scores;
- benchmark structure, factuality, pedagogy, voice and learner outcomes reported separately.

## 3. Owner decisions required before architecture freeze

The following 14 decisions remain pending in Document 228. The recommended defaults are summarized here:

| ID | Recommended default | Freeze requirement |
|---|---|---|
| D-01 | CapabilitySpec plus referenced Pydantic v2 input/output models as canonical editable contract | Owner accepts canonical schema source |
| D-02 | knowledge_search canonical; domain_query compatibility alias unless distinct semantics are approved | Alias identity and migration window accepted |
| D-03 | Scope-qualified subject/shared capability IDs | Canonical ID syntax approved |
| D-04 | Exact versioned SubjectRegistry; no fuzzy subject matching | Alias ownership and canonicalization approved |
| D-05 | JSON Schema Draft 2020-12 for contract schemas; OpenAPI 3.1.2 for HTTP | Dialects and projection rules approved |
| D-06 | RFC 8785 JCS + SHA-256 for cross-language digests | Digest payload/exclusions approved |
| D-07 | Strict bounded raw JSON boundary; duplicate-key/non-finite rejection and byte limits | Parser/admission policy approved |
| D-08 | Explicit subject constrains capability ownership; preserve valid same-subject direct capability | Learner selection semantics approved |
| D-09 | Per-capability LLM-selectable vs structured-input vs blocked disposition | All 58 dispositions reviewed |
| D-10 | Validator policy generated from canonical validation profiles; fail closed | Structural/semantic assurance model approved |
| D-11 | No execution without dependency and resource admission evidence | R0–R3 policy and measurement gate approved |
| D-12 | Pilot order: Physics linear_kinematics, then ICT base_conversion | Pilot order and acceptance criteria approved |
| D-13 | Report-only → shadow schema → shadow routing → canary → parity → retire duplicate lists | Rollout and rollback policy approved |
| D-14 | Merge and deployment require separate explicit approval | Release authority remains separate |

If any default is rejected, record the replacement and rationale in a decision revision. Do not treat silence or "next" as approval.

## 4. Report-only CCM closure gate

The first technical artifact after approval is a read-only report, not a runtime contract migration.

Required report facts:
- 25 subject manifests;
- 19 GlobalCore aliases;
- 50 inherited retrieval-name registrations;
- 58 subject-specific declarations;
- 108 raw subject-scoped registrations;
- 3 shared callable declarations;
- 111 raw registrations total;
- 69 router entries;
- 28 allowed subject values;
- 19 validator subject allowlist entries plus three shared branches;
- 55 direct deterministic test references, with three declarations lacking a direct case;
- all schema/resource/oracle/CI/route gaps explicitly represented.

The 86 canonical behavior identity count remains a proposal pending D-02. It must not replace the raw 111 source registration count in the first report.

Acceptance:
- clean subprocess with import guard;
- no handler, optional dependency, DB, network, filesystem write or secret access;
- all 25 manifests enumerated;
- shared entries represented once;
- JCS digest matches Python/TypeScript golden vectors;
- exact source commit recorded;
- no pass labels without exact-commit CI evidence;
- report status cannot authorize execution.

## 5. Critical production blockers

### P0 — Data compatibility
Checked-in migrations restrict six learner tables to 13 subjects plus general, missing 12 newer engine IDs. Live Supabase state is unknown. Do not create a migration until live constraints, rows, RLS and migration history are read-only audited and a staging rehearsal succeeds.

### P0 — Capability contract and routing parity
Current catalog is declarations_only, schemas are not typed, resource profiles are unmeasured, router and validator policies are separate, and explicit subject selection overwrites valid same-subject direct capabilities. No production capability expansion before canonical identity and parity.

### P0 — Learner-facing verification state
Backend returns per-execution validation metadata, but the frontend does not retain/render it as structured assurance state. Lesson generation success can occur after execution failure/partial execution. Claim-level release state must be preserved.

### P0 — Assessment integrity
LLM-generated MCQ answer keys are structurally checked but not independently verified. Raw mastery_score becomes 100/0 after one answer. No calibrated mastery claim until item correctness, skill mapping and uncertainty model are validated.

### P1 — Taxonomy and pedagogy
No governed 25-subject skill graph was found in the inspected repository. Subject guides and benchmark prompts are not curriculum. External skill graph and expert-reviewed assessment blueprint required.

### P1 — Resource and evidence
55 direct test cases do not establish integrated correctness; three declarations lack a direct case; independent oracle/resource/voice/learner outcome evidence remains incomplete. Free-tier parser and worker limitations must be respected.

## 6. Dependency-ordered implementation sequence after approval

No implementation is started by this checklist. Once owner approval is recorded, the proposed sequence is:

1. PR0: report-only CCM and clean-subprocess safety evidence.
2. PR1: canonical identity/alias resolver and schema source; no behavior change.
3. PR2: strict JSON boundary and two pilot schema contracts; preserve legacy route.
4. PR3: shadow route/validator parity and explicit-subject preservation.
5. PR4: two low-risk pilot capabilities with independent oracles and measured limits.
6. PR5: generated router/validator policies and complete 25-subject disposition parity.
7. PR6: API response assurance envelope and frontend claim-level trust state.
8. PR7: subject persistence migration after live DB/RLS verification.
9. PR8: assessment answer-key verification and raw-accuracy/model separation.
10. PR9: external skill graph and reviewed assessment blueprints.
11. PR10: RAG/evidence lifecycle, rights and isolated parser/worker where feasible.
12. PR11: voice/board synchronization and learner evaluation gates.
13. PR12: production rollout only after test, resource, security, migration and rollback evidence.

Every PR has a separate scope, acceptance criteria, rollback plan and owner approval. Do not bundle all phases into one large change.

## 7. Branch and integration status

The research branch comparison against main at the last audit was:
- diverged;
- 1,010 commits ahead;
- 55 commits behind;
- 250 changed files;
- documentation-only paths (architecture/, docs/, root README.md);
- no source/test/workflow/dependency/API/database/migration paths changed.

This comparison must be refreshed before any integration decision. The current branch is a research archive, not a merge-ready implementation branch. After owner approval, create a fresh docs-only branch from current main and curate approved architecture files; do not merge the long-lived research branch directly.

## 8. What is complete vs not complete

| Workstream | State |
|---|---|
| Architecture boundary and system component design | Researched and documented |
| 25-engine/58-declaration inventory | Static source inventory |
| Canonical contract proposal | Designed; owner decision pending |
| Retrieval alias/explicit subject policy | Audited; owner decision pending |
| Report-only CCM schema | Designed; not implemented |
| Import guard and JCS protocol | Specified; not implemented/run |
| Router/validator end-to-end parity | Not implemented |
| 25-subject DB migration compatibility | Repository mismatch found; live state unknown |
| Assessment answer-key verification | Not implemented |
| Calibrated mastery/BKT | Designed; not implemented |
| 25-subject skill graph | Not implemented |
| Independent oracle coverage | Incomplete |
| Resource benchmarks/admission | Incomplete |
| Voice/learner outcome validation | Incomplete |
| Owner architecture approval | Pending |
| Merge/deployment approval | Not granted |

## 9. Freeze decision

**Architecture freeze status: NOT APPROVED.**

Research consolidation is complete enough to request owner approval of the 14 decisions. A formal freeze may be declared only after:
- all 14 decisions are explicitly approved or revised;
- the report-only CCM has passed its safety/determinism gates;
- no unresolved contradictory architecture document remains;
- the final master plan and README point to the approved canonical documents;
- an owner signs the freeze record.

Implementation and production deployment remain separate approvals.

## 10. Next batch

Batch 232 — perform a final contradiction/link/duplicate-ID audit across architecture/00, architecture/README and Documents 202–236; identify any missing cross-references and produce the owner approval record template. No implementation or merge before approval.

**No source, tests, dependency, CI, API, database, migration, merge or deployment changed.**
