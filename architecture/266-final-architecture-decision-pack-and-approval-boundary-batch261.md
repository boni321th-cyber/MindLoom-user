# Final Architecture Decision Pack, Owner Approval Checklist and Implementation Authorization Boundary — Batch 261

**Document ID:** MINDLOOM-ARCH-266  
**Research batch:** 261  
**Status:** READY FOR OWNER DECISION — NOT APPROVED / NOT FROZEN  
**Parent:** Document 238 (canonical owner approval record), Document 245 (executive freeze gate), Document 244 (PR0–PR11 roadmap)  
**Research branch:** docs/mindloom-architecture-plan

---

## 1. Executive summary

Batches 241–260 have extended the architecture research with source audits, CI evidence, oracle strategy, fixture licensing, snapshot lifecycle and supply-chain security.

The architecture remains **not frozen**. All 14 owner decisions remain PENDING. Permission to continue research/documentation does not approve these decisions and does not authorize implementation.

The only first implementation package after architecture approval remains PR0, a report-only Capability Coverage Manifest (CCM) generator and safety/determinism tests. PR0 does not change runtime behavior. PR1–PR11 remain separate packages with their own review/approval boundaries.

## 2. The 14 decisions — defaults, consequences and dependencies

| ID | Recommended default | Why this default | Main implementation dependency | Consequence of alternative |
|---|---|---|---|---|
| D-01 | CapabilitySpec plus referenced Pydantic v2 input/output models as canonical editable contract | One typed source for identity, fields, units, constraints and generated projections | PR0/PR1/PR4 | Separate schema files or another framework risk drift unless generated/validated as one source |
| D-02 | knowledge_search canonical; domain_query compatibility alias to same behavior | One retrieval identity; preserves existing callers while separating source evidence from computation | PR1/PR4/PR6 | Keep distinct only if semantics, handler, schema and tests are genuinely different |
| D-03 | subject-qualified subject:<subject_id>:<capability_id> and shared:shared:<capability_id>; exact final grammar follows Document 226 | Avoid bare-name collisions across 25 subjects and global tools | PR0/PR1/PR4/PR6 | Bare IDs require explicit subject binding on every request and all persisted records |
| D-04 | Versioned exact SubjectRegistry; exact aliases only; no fuzzy matching | One stable subject identity across GlobalCore, router, API, DB and frontend | PR1/PR3/PR4 | Locale aliases require explicit versioned mappings and collision policy |
| D-05 | JSON Schema Draft 2020-12 for standalone capability schemas; OpenAPI 3.1.2 for HTTP API | Clear dialect and compatibility with modern OpenAPI/JSON Schema | PR1/PR2 | Other dialect requires framework, validator and TypeScript compatibility proof |
| D-06 | RFC 8785 JCS then SHA-256; bind source/schema/policy digests separately | Cross-language deterministic digest; current json.dumps is not JCS | PR0/PR1/PR4 | Legacy Python hash may remain only as a compatibility field, not canonical cross-language identity |
| D-07 | Raw request byte cap before parse; duplicate-key/non-finite rejection; strict bounded parsing/schema validation | Prevent oversized/ambiguous payloads before expensive parsing/auth work | PR2 | Framework defaults only if equivalent pre-parse guarantees are demonstrated with tests |
| D-08 | Explicit subject constrains capability owner; preserve valid same-subject grounded capability; reject cross-subject ownership; otherwise subject-scoped retrieval/clarification | Prevent current behavior where a selected subject suppresses a valid direct capability | PR4 | Always forcing retrieval is simpler but loses deterministic tool use and should be explicitly justified |
| D-09 | Per-capability LLM_SELECTABLE / STRUCTURED_INPUT_ONLY / INTERNAL_ONLY / BLOCKED disposition | Registration is not proof that free-text model selection is safe | PR1/PR4 | Making every capability LLM-selectable increases hallucinated input and safety risk |
| D-10 | Contract-generated structural and semantic validator policy; fail closed | Removes manual router/validator list drift and makes release policy auditable | PR1/PR4/PR6 | A separately maintained validator list repeats current parity defects |
| D-11 | No execution without dependency readiness and measured/enforced resource budget | Avoids unbounded work, missing dependency and free-tier exhaustion | PR2/PR5/PR9/PR10 | Best-effort in-process execution with unmeasured limits has no reliable isolation or capacity guarantee |
| D-12 | First pilots: Physics linear_kinematics, then ICT base_conversion | Both have direct test evidence and manageable deterministic contracts; they still need independent oracle/resource evidence | PR5 after PR1/PR2/PR4 | Another pair needs written dependency, oracle and resource rationale |
| D-13 | Report-only → shadow schema → shadow routing → canary → parity → retire duplicate lists | Allows evidence comparison and rollback before changing learner-facing routes | PR0/PR4 | Direct switch-over removes comparison/rollback window |
| D-14 | Separate explicit approval for architecture, implementation scope, each merge and each deployment | Prevents research approval being interpreted as production authorization | Every package/release | Combined approval obscures the scope and risk of each action |

## 3. Decision dependency map

| Decision | Source areas affected | Required evidence before implementation |
|---|---|---|
| D-01 | CapabilitySpec, EngineRegistry, capability_catalog, API schemas, TypeScript types | field/type inventory, schema migration map, contract tests |
| D-02 | SourceGroundedSubjectEngine, QuestionRouter, API route, validator, AIEngine | alias semantics, citation/evidence channel, integrated retrieval tests |
| D-03 | capability_catalog, GlobalCore, router, validator, API, persistence, TypeScript | exact ID grammar, collision audit, compatibility mapping |
| D-04 | GlobalCore aliases, router allowlist, API request model, persisted subject list | 25-subject registry, alias table, boundary test vectors |
| D-05 | Pydantic, JSON Schema, OpenAPI, frontend types | pinned validator/framework compatibility and generated-schema tests |
| D-06 | catalogue hash, plan hash, API and TypeScript digest | JCS golden vectors and cross-process determinism |
| D-07 | ASGI ingress, FastAPI body parser, authentication/rate limiting | raw byte cap, strict JSON parser, pre-parse tests |
| D-08 | api/index.py, QuestionRouter, TaskPlanner | same-subject/cross-subject end-to-end cases |
| D-09 | capability manifests, router contracts, LLM planner | all 58 dispositions and payload grounding rules |
| D-10 | EngineOutputValidator, orchestrator, API release envelope | generated policy and route/validator parity |
| D-11 | execution orchestrator, engine registry, rate limiter, workers | measured CPU/RSS/time/output/concurrency and enforceable budgets |
| D-12 | Physics and ICT handlers, oracle/test fixtures | independent oracle receipts and resource measurements |
| D-13 | GitHub Actions, CCM, shadow routing and canary controls | report-only baseline, comparison metrics and rollback procedure |
| D-14 | branch protection, PR review, release workflows | separate recorded approvals and exact commit identities |

## 4. Current evidence against the decision pack

- 25 subject factories, 19 GlobalCore aliases, 58 subject-specific declarations and 3 global shared callables are source-inspected.
- Router and validator are still separate handwritten contracts; parity gaps remain.
- Current catalogue does not contain typed input/output schemas or resource budgets.
- Current catalogue digest uses Python json.dumps, not RFC 8785 JCS.
- API body is parsed before endpoint-level rate limiting; strict raw-byte/duplicate-key boundary not established.
- Explicit subject selection can overwrite a valid direct capability with domain_query.
- Router does not expose all 58 declarations; per-capability dispositions must decide which omissions are intentional.
- Validator has 19 subject IDs and three shared branches; six router-exposed pairs lack validator policy.
- Exact-commit CI run passed 655 tests, but there is no independent oracle/resource receipt for the 58 capabilities.
- Chemistry optional success paths remain unproven in that CI environment.
- Lesson source/computation/failure provenance is not fully bound through the frontend.
- No PR0 generator/import guard/JCS artifact exists.
- No implementation, merge or deployment was performed in this research sequence.

## 5. Owner approval protocol

A decision becomes approved only when the owner explicitly accepts the recommended default or records a precise alternative.

For every decision, record:
- decision ID;
- approved default or exact alternative;
- rationale;
- affected documents/packages;
- owner status;
- recorded timestamp;
- approval evidence/reference.

“Allow”, “next”, “continue research” or permission to update documentation does not approve D-01–D-14.

### Canonical approval record

Document 238 remains the single approval source. Its table must be updated only after an explicit owner decision. This batch does not alter any owner status.

| Decision | Current status | Approved choice | Owner notes |
|---|---|---|---|
| D-01 | PENDING | not recorded | — |
| D-02 | PENDING | not recorded | — |
| D-03 | PENDING | not recorded | — |
| D-04 | PENDING | not recorded | — |
| D-05 | PENDING | not recorded | — |
| D-06 | PENDING | not recorded | — |
| D-07 | PENDING | not recorded | — |
| D-08 | PENDING | not recorded | — |
| D-09 | PENDING | not recorded | — |
| D-10 | PENDING | not recorded | — |
| D-11 | PENDING | not recorded | — |
| D-12 | PENDING | not recorded | — |
| D-13 | PENDING | not recorded | — |
| D-14 | PENDING | not recorded | — |

Approver: not recorded  
Approval date: not recorded  
Architecture freeze commit: not recorded

## 6. What approval authorizes — and what it does not

### If all 14 decisions are approved
Architecture approval authorizes only:
- update the canonical decision record;
- freeze the approved architecture baseline;
- refresh current main SHA and source file hashes;
- create a fresh implementation branch from that exact main commit;
- prepare PR0 report-only CCM generator and its import/determinism tests;
- run offline/CI validation;
- present the report and evidence for a separate implementation review.

### It does not authorize
- changing learner-facing route selection;
- changing handler behavior;
- changing API response schema;
- adding runtime dependencies;
- changing Supabase schema or running migrations;
- changing provider budgets/secrets/configuration;
- implementing PR1–PR11;
- merging any PR;
- deploying to Render/Vercel;
- enabling B2/B3 capabilities;
- collecting new learner data.

Each requires a later, scoped approval.

## 7. Implementation package order after approval

| Package | Scope | Approval gate |
|---|---|---|
| PR0 | report-only CCM, import guard, JCS and determinism | architecture approval + separate PR0 implementation approval |
| PR1 | canonical typed contracts, IDs, SubjectRegistry, generated schemas | separate PR1 approval |
| PR2 | strict ingress, raw body cap, rate/admission boundary | separate PR2 approval |
| PR3 | subject taxonomy/database compatibility and staged migration | separate PR3 + database migration approval |
| PR4 | router/planner/orchestrator/validator generated parity | separate PR4 approval |
| PR5 | pilot oracle, resource measurement/admission and rollback | separate PR5 approval |
| PR6 | lesson evidence/computation/failure envelope and learner-visible release | separate PR6 approval |
| PR7 | assessment evidence and integrity | separate PR7 approval |
| PR8 | external 25-subject skill/concept graph | separate PR8 approval |
| PR9 | rights-controlled knowledge lifecycle/parser isolation | separate PR9 approval |
| PR10 | voice/board/provider budgets and reliability | separate PR10 approval |
| PR11 | learner outcomes, security, migration and scale validation | separate PR11 approval |

No package should be bundled merely to reduce the number of PRs.

## 8. Architecture freeze prerequisites

Before marking the architecture frozen:
- all 14 decisions are approved or explicitly revised;
- no unresolved contradiction is hidden;
- source baseline and main SHA are refreshed;
- all canonical document links are verified;
- PR0 scope/acceptance is fixed;
- current production and database state are re-audited before any migration/release plan;
- freeze commit is identified;
- implementation authorization is recorded separately.

## 9. Current conclusion

**Architecture: NOT FROZEN.**  
**D-01–D-14: PENDING.**  
**PR0: NOT AUTHORIZED.**  
**Source changes: none.**  
**Merge/deployment: not authorized.**

Research and documentation may continue. No runtime implementation should begin until the owner explicitly approves the architecture decisions and separately authorizes PR0.

## 10. Next batch

**Batch 262 — Final Research Closure Audit and Master Architecture Cross-Reference Integrity.**

- Verify all research batches 241–261 have matching documents, master-plan entries and README references.
- Check duplicate document IDs, broken relative links, stale “current batch/version” statements and contradictions between the master plan and newest decision/readiness docs.
- Confirm owner decision record remains pending and PR0 remains unauthorized.
- Prepare a final research index and remaining unresolved research questions.
- Documentation-only; no source or runtime implementation.
