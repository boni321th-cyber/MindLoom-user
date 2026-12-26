# Owner Decision Reconciliation, Report-Only CCM Evidence Plan & Branch Hygiene

**Document ID:** MINDLOOM-ARCH-DECISION-230  
**Research batch:** 225  
**Status:** IN_RESEARCH / DRAFT — decision and branch audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Research branch:** docs/mindloom-architecture-plan  
**Parent:** Document 228 (Batch 223) and Document 229 (Batch 224).

## 1. Executive decision

The architecture remains **NOT READY FOR OWNER APPROVAL**. The 14 owner decisions in Document 228 remain pending; continued requests to research do not constitute approval. The report-only CCM generator has not been created or run.

The latest branch comparison against main shows:
- status: diverged;
- ahead_by: 1,010 commits;
- behind_by: 55 commits;
- changed file count: 250;
- merge base: 718a804fde8716289373b67d6e187ac02f135c3b;
- main HEAD: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

Changed paths are documentation-only:
- 245 files under architecture/;
- 4 files under docs/;
- root README.md.
No application source, test, workflow, dependency, API, migration or runtime configuration path appears in the compare file list.

This does not make the branch merge-ready. It is 55 commits behind main and has a large document-only diff. Do not merge this branch directly without a fresh three-way review and a curated documentation-only integration plan.

## 2. Owner decision status

All 14 decisions remain PENDING:

| ID | Decision | Recommended default | Dependency / impact |
|---|---|---|---|
| D-01 | Canonical source | CapabilitySpec + referenced Pydantic v2 input/output models | Blocks all schema/CCM generation |
| D-02 | Retrieval naming | knowledge_search canonical; domain_query alias unless distinct semantics are implemented | Blocks canonical route IDs and validator parity |
| D-03 | Capability identity | subject-qualified IDs and shared-qualified IDs | Blocks cross-layer route/validator safety |
| D-04 | Subject aliases | One exact SubjectRegistry, no fuzzy matching | Blocks subject normalization and picker parity |
| D-05 | Schema projection | Generated JSON Schema 2020-12; OpenAPI 3.1.2 for HTTP | Depends on D-01 |
| D-06 | Digest | RFC 8785 JCS plus cross-language golden vectors | Blocks stale-plan/receipt integrity |
| D-07 | Raw JSON boundary | ASGI byte cap, duplicate-key/non-finite rejection, bounded parser, strict model validation | Blocks untrusted payload admission |
| D-08 | Subject selection | Explicit subject constrains routing; does not force domain_query | Blocks learner-facing deterministic capability reachability |
| D-09 | Routing disposition | Owner-approved structured-input and LLM-selectable policies | Blocks safe router generation |
| D-10 | Validator | Generated from canonical validation profiles; fail closed | Blocks output release |
| D-11 | Runtime readiness | No execution without measured/enforced dependency and resource profile | Blocks production admission |
| D-12 | Pilot order | physics:linear_kinematics then ict:base_conversion | Blocks first schema pilot |
| D-13 | Rollout | report-only → shadow schema → shadow routing → canary → parity → duplicate-list retirement | Blocks runtime change |
| D-14 | Merge/deploy | Separate explicit approval | Blocks integration/release |

No decision has been marked approved. Any later change to a recommendation must be recorded as a new decision revision with rationale and impact analysis; do not silently rewrite the pending record.

## 3. Batch 224 findings added to decision dependencies

The retrieval and subject-routing audit makes D-02 and D-08 more concrete:

### D-02 — retrieval identity
- All 25 engines inherit domain_query and knowledge_search.
- Both names invoke the same _search_knowledge handler.
- Current catalog counts both as independent declarations.
- Current validator admits domain_query but not knowledge_search.
- Current router prompts choose domain_query; knowledge_search is listed in only 22 router contracts.
- Proposed active behavior count is 86 only if 25 alias pairs collapse; historical raw registration count remains 111.

### D-08 — explicit subject
- API overwrites a valid same-subject direct capability with domain_query when a learner selects a subject.
- Proposed policy preserves a grounded same-subject capability, rejects cross-subject ownership and uses canonical subject-scoped retrieval only when no valid direct capability is available.
- This behavior change needs deterministic API tests and owner approval.

## 4. Report-only CCM evidence plan

The first CCM deliverable remains a read-only inventory. It must derive facts from source; it must not hardcode expected counts as generator inputs.

### Inputs to inspect
- 25 GlobalCore subject factories and exact aliases;
- CapabilitySpec declarations and inherited registrations;
- EngineRegistry callable entries;
- QuestionRouter legacy contract/allowed-subject sets;
- TaskPlanner candidate derivation;
- ExecutionOrchestrator plan validation and dispatch;
- EngineOutputValidator allowlist and semantic branches;
- tests proving direct, integrated, oracle and resource evidence;
- pilot output consumers and dependency manifests.

### Required report sections
1. source commit and generator version;
2. canonical subject IDs and aliases;
3. raw registration IDs (subject and shared scope);
4. proposed canonical IDs and alias_of relationships, clearly marked pending;
5. duplicate bare names with fully qualified scope;
6. schema readiness per input/output;
7. handler/adapter binding readiness;
8. router-selectable state;
9. validator coverage state;
10. direct test evidence;
11. integrated route test evidence;
12. oracle/reference evidence;
13. dependency readiness;
14. resource measurement/admission state;
15. current runtime and release status.

### Prohibited generator behavior
- no handler execution;
- no optional scientific package imports;
- no AI/provider/network calls;
- no database or learner-storage access;
- no writes to runtime caches;
- no mutation of router, planner, validator or API behavior;
- no placeholder schemas or fabricated pass statuses.

The report must distinguish source declarations from executable readiness and from verified correctness. If CI evidence cannot be retrieved, status is unknown, not pass.

## 5. Branch hygiene and integration risk

The branch is a long-lived documentation branch with 1,010 commits ahead and 55 behind main, 250 changed files. The diff is documentation-only, but the size and divergence make direct merge unsafe.

Recommended integration path after owner approval:
1. Keep the current branch as the research archive; do not rebase it blindly.
2. Identify the exact architecture documents approved for publication.
3. Create a fresh docs-only branch from current main.
4. Copy/cherry-pick only approved canonical architecture files and required README/documentation updates.
5. Exclude obsolete/duplicate documents and any draft decisions not approved.
6. Run link/path checks and verify no source/test/config changes.
7. Open a draft documentation PR for review.
8. Merge only after separate approval.

Do not delete or rewrite the research archive to make the diff smaller. Preserve its evidence history and record superseded documents in the index.

## 6. Immediate next safe actions

Without owner approval, only these activities are allowed:
- complete static source/consumer inventory;
- verify current documentation links and duplicate IDs;
- update research notes with newly confirmed source facts;
- design report schema and deterministic acceptance tests;
- prepare a curated docs-only integration manifest.

Not allowed:
- Pydantic model creation;
- CapabilitySpec source modification;
- alias normalization in runtime;
- router or validator changes;
- API subject override changes;
- new dependency/lock file;
- database migration or live DB mutation;
- CI workflow changes;
- merge/deployment.

## 7. Readiness decision

| Gate | Status |
|---|---|
| Architecture components and boundaries | DESIGNED |
| Canonical capability identity decision | PENDING |
| Retrieval alias decision | PENDING |
| Subject-selection behavior decision | PENDING |
| Report-only CCM generator | NOT CREATED |
| 25-subject manifest report | NOT GENERATED |
| Two pilot schema models | NOT CREATED |
| Strict JSON boundary | NOT IMPLEMENTED |
| Router/validator generated parity | NOT IMPLEMENTED |
| Independent oracle/resource evidence | INCOMPLETE |
| Live database schema verification | NOT PERFORMED |
| Branch integration review | REQUIRED |
| Owner approval | NOT GRANTED |
| Production merge/deployment approval | NOT GRANTED |

**Conclusion: NOT READY FOR OWNER APPROVAL.** The next correct activity is static report-schema and source inventory refinement, not implementation.

## 8. Next batch

Batch 226 — finalize the report-only CCM artifact schema and deterministic inventory field definitions using the existing CapabilitySpec, Pydantic and EngineRegistry source surfaces. Include cross-language digest golden vectors and prove the report can be generated without importing optional handlers. No code generation or runtime change until owner approval.

**No source, test, dependency, API, database, migration, merge or deployment changed.**
