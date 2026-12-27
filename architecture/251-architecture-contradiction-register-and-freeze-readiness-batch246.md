# Architecture Contradiction Register, Owner Decision Dependencies and Freeze Readiness — Batch 246

**Document ID:** MINDLOOM-ARCH-251  
**Research batch:** 246  
**Status:** IN_RESEARCH / DRAFT — owner decisions pending; architecture not frozen  
**Parent decision record:** Document 238  
**Executive freeze gate:** Document 245  
**Current source baseline last recorded in Document 245:** `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443` (must be refreshed before implementation)  
**Documentation branch:** `docs/mindloom-architecture-plan`

---

## 1. Executive decision

The research batches 241–245 have materially extended the source evidence. The architecture is **not ready to be marked frozen** because new source-level contradictions affect routing, validation, retrieval semantics, learner-facing assurance and capability reachability.

All 14 owner decisions D-01 through D-14 remain **PENDING**. The user's permission to continue research and update documentation is not an approval of those decisions and does not authorize source changes.

The existing implementation roadmap remains valid at the package level:
- PR0 report-only Capability Coverage Manifest (CCM), import guard and deterministic digest;
- PR1 canonical subject/capability contracts;
- PR2 strict API ingress and admission;
- PR3 subject/database compatibility;
- PR4 router/planner/orchestrator/validator parity;
- PR5 pilot capability oracle and resource admission;
- PR6 lesson assurance envelope and frontend release state;
- PR7 assessment integrity;
- PR8 25-subject skill/concept graph;
- PR9 knowledge lifecycle/rights/parser isolation;
- PR10 voice/board/provider budgets;
- PR11 learner outcome, security, migration and scale validation.

PR0 is still the first package **after explicit architecture approval**. It remains unimplemented and is not authorized by the current research instruction.

## 2. Consolidated contradiction register

| ID | Contradiction / observed state | Required resolution | Owner decision / package |
|---|---|---|---|
| C-01 | CapabilitySpec has field-name tuples only; router, catalogue, validator and engine registry maintain separate partial contracts | One canonical typed contract with input/output models, units, constraints, risk, resource and release metadata | D-01; PR0/PR1/PR4 |
| C-02 | `domain_query` and `knowledge_search` are separately declared names pointing to the same handler; router/API use `domain_query`, validator omits `knowledge_search`; AI lesson prompt misclassifies RAG output as non-citation computation | `knowledge_search` canonical, `domain_query` compatibility alias; typed source-evidence context distinct from computation | D-02; PR1/PR4/PR6 |
| C-03 | Catalogue IDs currently use `subject:capability` and `shared:name`; architecture proposal specifies scope-qualified canonical IDs | Freeze one exact ID grammar and apply it to Python, API, tests, TypeScript, evidence receipts and digests | D-03; PR0/PR1/PR4 |
| C-04 | GlobalCore uses a static alias dictionary; API subject regex and router subject contracts are separate allowlists; no versioned SubjectRegistry | One versioned registry with exact aliases and generated projections | D-04; PR1/PR3/PR4 |
| C-05 | Architecture selects JSON Schema 2020-12/OpenAPI 3.1.2, but catalogue says field types and output schemas are not declared | Define schemas and prove framework/dialect compatibility; project API schemas from canonical contracts | D-05; PR1/PR2 |
| C-06 | Catalogue digest uses Python `json.dumps(sort_keys=True)`; architecture specifies RFC 8785 JCS + SHA-256 | Implement JCS-compatible canonicalization and Python/TypeScript golden vectors only after approval | D-06; PR0/PR1 |
| C-07 | FastAPI/Pydantic parses request body before endpoint-level rate limiting; no application-level raw-byte cap or duplicate-key/non-finite strict parser was found in Batch 234 | Bound raw request bytes before parse; reject duplicate keys and non-finite numbers; apply pre-auth IP admission | D-07; PR2 |
| C-08 | Explicit subject selection in `_create_lesson` overwrites a valid deterministic capability with `domain_query` | Selected subject constrains owner; preserve a valid same-subject grounded operation; reject cross-subject capability | D-08; PR4 |
| C-09 | 58 declarations exist, but router omits five direct capabilities and all 31 shared discipline handlers; Ohm's-law contract is impossible | Per-capability routing disposition and generated route contract; repair nullable/optional semantics | D-09; PR4 |
| C-10 | Hand-maintained validator allowlist has 19 IDs; six router-exposed subject/capability pairs are missing; shared tools have no validator policy | Generate structural/semantic validation and release policy from canonical contract; fail closed | D-10; PR4/PR6 |
| C-11 | Catalogue explicitly marks resource profiles unmeasured and timeouts unenforced; no durable isolated worker is available for B2/B3 | No execution without dependency readiness, measured budgets and enforceable admission; defer heavy tools | D-11; PR2/PR5/PR9/PR10 |
| C-12 | Proposed pilots Physics linear_kinematics → ICT base_conversion are route/validator supported and directly tested, but no independent oracle receipt or resource measurements exist | Keep pilot order, but require independent oracle, boundary tests, CPU/RSS/latency/concurrency and rollback evidence | D-12; PR5 |
| C-13 | Shadow/report-only rollout is designed but no CCM generator, import guard, JCS vectors, shadow router or canary evidence exists | Report-only → shadow schema → shadow routing → canary → parity → retire lists; no direct switch | D-13; PR0/PR4 |
| C-14 | Architecture branch is documentation-only; no owner approval, merge approval or deployment approval exists | Keep architecture, implementation, merge and deployment permissions separate | D-14; every package/release |

## 3. Evidence updates against the 14 pending decisions

### D-01 — Canonical schema source
**Recommended default remains:** CapabilitySpec plus referenced Pydantic v2 input/output models.

New evidence:
- 58 subject-specific declarations carry required field names, but not typed schemas.
- Catalogue `input_schema.field_types` is `not_declared`; output schema is `not_declared`.
- Shared EngineRegistry has input/output field-name tuples only.
- Router contracts are a separate required/optional tuple map.
- Validator has a separate 19-ID allowlist and per-capability branches.

Decision status: **PENDING**. PR0 must inventory current state; PR1 introduces canonical schemas only after approval.

### D-02 — Retrieval identity
**Recommended default remains:** `knowledge_search` canonical; `domain_query` compatibility alias to the same behavior.

New evidence:
- SourceGroundedSubjectEngine declares both IDs with the same `_search_knowledge` loader.
- API explicitly sets `domain_query` for selected subject.
- Validator permits `domain_query` but not `knowledge_search`.
- AIEngine computation prompt says engine context is not a source citation, even though domain_query can return approved passage/citation provenance.

Decision status: **PENDING**. PR1/PR4 must normalize identity; PR6 must separate source evidence from computation.

### D-03 — Capability identity
**Recommended default remains:** `subject:<subject_id>:<capability_id>` and `shared:shared:<capability_id>`, consistent with Document 226.

New evidence:
- Current catalogue emits `<subject>:<capability>` and `shared:<name>`.
- Plan hash binds current catalogue format, so changing IDs requires a schema/version transition and compatibility receipt.
- 31 discipline handlers are subject-scoped registrations even though they share one implementation function.

Decision status: **PENDING**. No ID migration before approval.

### D-04 — Subject normalization
**Recommended default remains:** versioned exact SubjectRegistry; exact aliases only, no fuzzy matching.

New evidence:
- GlobalCore `_ALIASES`, QuestionRouter subject contracts, API Pydantic subject regex and persisted subject allowlist are separate.
- Any one of these lists can drift without the others.
- Existing alias map has no explicit registry version included in catalogue digest.

Decision status: **PENDING**. PR1/PR3/PR4 must generate projections from one registry.

### D-05 — Schema dialect
**Recommended default remains:** JSON Schema Draft 2020-12 for standalone capability contracts and OpenAPI 3.1.2 for HTTP API.

New evidence:
- The code does not yet expose complete typed input/output schemas to project into either dialect.
- Compatibility must be proven against the pinned FastAPI/Pydantic version and TypeScript consumer, including union/null/format semantics.

Decision status: **PENDING**. Do not claim schema compliance until generated schemas and validators are tested.

### D-06 — Canonical digest
**Recommended default remains:** RFC 8785 JCS then SHA-256; source, schema and policy digests bound separately.

New evidence:
- Capability catalogue currently uses `json.dumps(sort_keys=True, separators=(",", ":"))`.
- This is not a complete JCS implementation and is not enough for Python/TypeScript digest parity.
- Current manifest hash is a declaration digest only, not route authorization or source authenticity.

Decision status: **PENDING**. PR0 must use report-only digest evidence with golden vectors, not runtime authorization.

### D-07 — Raw JSON boundary
**Recommended default remains:** byte cap before parse, duplicate-key/non-finite rejection and strict bounded parsing.

New evidence from Batch 234:
- FastAPI parses the Pydantic body before endpoint-level rate-limit execution.
- No application-level raw body byte cap or duplicate-key rejecting parser was found.
- A hosting platform request limit is not an application-level admission policy.

Decision status: **PENDING**. PR2 remains blocked pending framework/runtime compatibility and pre-parse boundary tests.

### D-08 — Explicit subject behavior
**Recommended default remains:** explicit subject constrains capability owner; preserve compatible same-subject grounded operation; reject cross-subject tool ownership; otherwise subject-scoped retrieval/clarification.

New evidence:
- `_create_lesson` overwrites a valid route capability with `domain_query` whenever a non-general subject is selected.
- This makes explicit subject selection suppress a direct deterministic operation.
- A second contradiction exists in Ohm's-law contract semantics (D-09).

Decision status: **PENDING**. Current behavior is documented; do not change until owner decision and integration tests.

### D-09 — Routing dispositions
**Recommended default remains:** per-capability `LLM_SELECTABLE`, `STRUCTURED_INPUT_ONLY`, `INTERNAL_ONLY`, or `BLOCKED`.

New evidence:
- Router has 22 subject/capability pairs (21 unique IDs), while 58 subject-specific declarations exist.
- Five direct capabilities are absent from router; all 31 shared tools are absent.
- Ohm's law has no payload that can pass both router and handler rules.
- Registration does not imply learner-facing free-text selection is safe.

Decision status: **PENDING**. Use Document 207 dispositions as the conservative baseline until owner approval.

### D-10 — Validator policy
**Recommended default remains:** generated contract-driven structural and semantic validation; fail closed.

New evidence:
- Validator allowlist has 19 IDs; six router-exposed subject/capability pairs are missing.
- Two IDs are validator-listed but not router-selectable.
- All 31 shared discipline handlers lack validator policy.
- Seven inline recomputations are a second code path, not independent oracle proof.
- Most remaining allowlisted outputs are structural-only `needs_review`.

Decision status: **PENDING**. No new capability should be routed into learner output without an explicit policy.

### D-11 — Runtime admission
**Recommended default remains:** no execution without dependency readiness and measured/enforced resource budget.

New evidence:
- Capability catalogue reports `resource_profile=unmeasured` and `timeout_policy=not_enforced`.
- Batch 241–242 found aggregate memory/output, recursion and numerical risks in handlers.
- B2/B3 remain deferred without a durable isolated worker.

Decision status: **PENDING**. No resource tier is considered measured by this research.

### D-12 — First pilots
**Recommended default remains:** Physics `linear_kinematics`, then ICT `base_conversion`.

New evidence:
- Both appear in router contracts, validator allowlist and the 55-case direct test matrix.
- Validator recomputes both only in bounded ways; this is not independent truth evidence.
- Neither has a measured CPU/RSS/latency/concurrency receipt in this research.

Decision status: **PENDING**. They remain candidates, not approved pilots.

### D-13 — Rollout
**Recommended default remains:** report-only → shadow schema → shadow routing → canary → parity → retire duplicate lists.

New evidence:
- No report-only CCM generator or import guard has been implemented/run.
- No JCS cross-language golden vector receipt exists.
- Router/validator mismatches and source/lesson assurance gaps remain.

Decision status: **PENDING**. Do not switch over or retire existing lists.

### D-14 — Merge/deploy
**Recommended default remains:** separate explicit approval for every integration/release step.

New evidence:
- All work in this sequence is documentation-only on `docs/mindloom-architecture-plan`.
- No source or tests changed; no test run; no PR merge or deployment occurred.
- The recorded main baseline must be refreshed before any future implementation branch is created.

Decision status: **PENDING**. No merge or deployment authorization exists.

## 4. New cross-package blockers discovered in Batches 241–245

| Blocker | Severity | Evidence | Required package |
|---|---|---|---|
| Shannon category normalization overwrites colliding trimmed keys | P0 correctness | Batch 242 source audit | PR1/PR5 |
| Crosstab dense output can amplify to large row×column structures | P0 resource | Batch 242 | PR1/PR5 |
| Ohm's-law route contract has no valid payload | P0 reachability | Batch 243 | PR1/PR4 |
| 5 direct declarations and all 31 shared handlers absent from router map | P1 reachability | Batch 243 | PR4 |
| 6 router-exposed pairs absent validator policy | P0 release parity | Batch 243 | PR4/PR6 |
| 3 missing direct test cases; no integrated route→validator test | P1 verification | Batch 243 | PR4 |
| Failed/blocked calculation omitted from lesson context while generation continues | P0 claim safety | Batch 244 | PR6 |
| Source RAG and computation conflated in prompt context | P0 evidence semantics | Batch 244–245 | PR2/PR6 |
| Spoken sequence fields not fully checked against local reference | P1 evidence integrity | Batch 245 | PR6 |
| Frontend does not render machine-readable release/citation metadata | P0 learner assurance | Batch 245 | PR6 |
| Explicit subject choice suppresses deterministic operation | P1 product/routing | Batch 244 | PR4 |
| Route provenance is an internal trust convention, not an attested object | P1 future-call-site safety | Batch 244 | PR4 |

## 5. Architecture freeze readiness

### Ready as design material
- 25 subject-independent engine topology and GlobalCore lazy dispatch.
- 58-capability inventory and conservative routing dispositions.
- layered verification/oracle protocol.
- 31 shared-handler source audit.
- request-route-planner-orchestrator-validator source trace.
- claim/evidence/computation receipt requirements.
- staged PR0–PR11 dependency roadmap.

### Not ready for freeze
- D-01..D-14 remain pending.
- 58 capability contracts are not typed.
- canonical IDs/registry/digest not implemented or approved.
- router/validator parity is incomplete.
- API raw-body boundary remains open.
- resource admission and provider budget are unmeasured/un-enforced.
- lesson claim/evidence binding and frontend release state are missing.
- no report-only CCM or clean-subprocess import-guard evidence exists.
- source baseline must be refreshed.

**Conclusion:** architecture research is substantially consolidated, but the architecture is not frozen and should not be described as implementation-ready. The next authorized activity remains research/documentation unless the owner explicitly approves the 14 decisions.

## 6. First safe implementation package after approval

The existing PR0 scope remains the only first implementation package:

**PR0 — Report-only Capability Coverage Manifest generator and safety tests.**

Deliverables from Document 245:
- all 25 subject manifests;
- 19 aliases;
- 111 raw registration rows;
- router and validator snapshots;
- 55 direct test references and three missing direct test cases;
- clean-subprocess import guard;
- no handler execution, database, network, optional dependency or secret access;
- JCS digest with Python/TypeScript golden vectors;
- exact source commit and test evidence binding.

PR0 is report-only. It must not modify runtime routing, capability behavior, API schema, database, dependencies, frontend or deployment. It may identify the newly discovered Batch 241–245 contradictions in the report, but it must not fix them in PR0.

**Current authorization:** PR0 is not yet authorized because all 14 owner decisions remain pending. Even after architecture approval, implementation review, merge and deployment remain separate approvals.

## 7. Next research batch

**Batch 247 — PR0 Report-Only CCM Static Inventory Completeness and Evidence-Binding Audit.**

- Reconcile the exact 25 manifests, 19 aliases, 111 raw registration rows, 58 subject-specific capabilities, inherited retrieval rows, three shared global tools, 22 router subject/capability pairs and 19 validator entries.
- Verify count semantics: raw registrations vs unique IDs vs subject-qualified pairs vs normalized behavior identities.
- Specify report fields for source commit, source file SHA, policy snapshot, missing/extra IDs, dispositions, test references and evidence status.
- Ensure report generation cannot import optional packages, call providers, access DB/network/secrets or execute handlers.
- Define static source extraction versus manifest enumeration and identify which count requires runtime-free AST inventory.
- Documentation-only; no generator or test implementation until explicit approval.

## 8. Source references

- Document 238 — Owner Architecture Approval Record and Revision Protocol (all 14 pending).
- Document 245 — Executive Architecture Freeze Summary and PR0 Gate.
- Document 231 — Report-only CCM schema and JCS digest protocol.
- Document 244 — Architecture blocker dependency graph and PR0–PR11 roadmap.
- Document 243 — 58-capability runtime admission matrix.
- Documents 246–250 — source audits from Batches 241–245.

No tests were executed. No source, test, dependency, database, migration, CI, merge or deployment changes were made.
