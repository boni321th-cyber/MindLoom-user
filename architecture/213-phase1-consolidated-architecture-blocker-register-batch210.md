# Phase 1 Consolidated Architecture Blocker Register

**Document ID:** MINDLOOM-ARCH-BLOCKERS-213  
**Research batch:** 210  
**Status:** IN_RESEARCH / DRAFT — evidence-based blocker register; no owner assignment or approval inferred  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Research documents:** 205–212

## 1. Purpose and severity model

This register consolidates architecture blockers discovered across capability declarations, routing, validation, API reachability, evidence, security and runtime resource control.

Severity:
- **S0 — Release blocker:** must be resolved before any affected capability can be declared production-safe or correctness-assured.
- **S1 — High:** must be resolved before broad rollout; can be handled in an isolated low-risk canary only if the risk is explicitly bounded.
- **S2 — Medium:** required for completeness, maintainability or quality gates before Phase 1 is declared complete.
- **S3 — Follow-up:** not a Phase 1 execution blocker but must remain tracked.

These severities apply to capability/architecture rollout, not to a claim that the entire MindLoom product is currently unusable or compromised.

## 2. Consolidated blocker register

| ID | Severity | Blocker | Source evidence | Provisional owner role | Depends on | Exit/acceptance criteria |
|---|---|---|---|---|---|---|
| B-01 | S0 | Canonical capability identity is lost before validator | Catalogue emits subject:capability/shared:name; planner/orchestrator split IDs to bare names; validator receives no subject | Architecture + backend | Canonical CapabilityRef contract | Full qualified ID preserved from manifest through plan, dispatch, validation, trace and UI; wrong subject/scope rejected |
| B-02 | S0 | No-evidence and failed-tool lesson fallback is permissive | API generates lesson after invalid_plan/execution_failed; no_approved_evidence can pass as needs_review/display_allowed | API + AI safety | Evidence policy, required/optional capability classification | Required tool failure blocks solved claim; no-evidence behavior explicit; fallback is visibly ungrounded or abstains; tests cover all branches |
| B-03 | S0 | Validator policy is incomplete and partly duplicated | 18 custom validator IDs; six router-exposed custom IDs absent; knowledge_search absent; 40 custom declarations unlisted | Backend + domain owners | Canonical contracts + output schemas | Every executable ID has explicit structural policy and assurance profile; no unknown/generic permissive fallback |
| B-04 | S0 | Semantic input grounding does not bind values to fields | Router uses global numeric multiset and substring presence, not field-specific source spans/units/meaning | AI routing + backend | Input schemas, extraction provenance | Every value binds to exact source span and field meaning; ambiguous mappings request clarification; structured inputs use typed schemas |
| B-05 | S0 | Retrieved/tool content lacks an enforced prompt trust boundary | Source text and engine result are inserted into lesson prompt; labels do not prevent indirect prompt injection | AI safety + knowledge | Data provenance/trust labels | Adversarial source/tool instructions cannot change tool selection, permissions or system policy; output screening and evidence provenance tests pass |
| B-06 | S1 | Router exposes knowledge_search although validator blocks it | Router lists knowledge_search for 22 subjects; validator allowlist omits it | Backend | B-03 | Either explicit schema/validator policy is implemented and tested or knowledge_search is removed from selectable routes until ready |
| B-07 | S1 | 36 of 58 domain capabilities are not selectable | Router has 22 custom entries; missing 36 including all 31 from 11 shared-registration engines | Subject engine owners + routing | Per-capability disposition and schemas | Each of 58 custom IDs has explicit prompt/structured/internal/blocked disposition; all learner-selectable IDs have integrated tests and form/payload adapters |
| B-08 | S1 | Eleven subject engines absent from learner picker | UI lists 14 of 25; API accepts 25 canonical subjects | Frontend + taxonomy owner | Approved subject taxonomy/browser design | All approved 25 subjects discoverable/selectable or explicitly hidden with owner-approved reason; tests verify canonical values |
| B-09 | S1 | No whole-request body cap visible at API app construction | FastAPI constructed without explicit max_body_size; rate limit runs after Pydantic body parse | Platform + API | Pinned FastAPI/Starlette version and proxy topology | Whole-body cap at ASGI or trusted edge; chunked/oversized requests rejected before expensive processing |
| B-10 | S1 | Runtime resource budgets are descriptive, not enforced | Catalogue says resource_profile=unmeasured, timeout_policy=not_enforced; free-tier runtime is constrained | Platform + engine owners | Per-capability resource profiles | Every active handler has measured CPU/RAM/latency bounds and enforced deadline/admission; otherwise runtime_blocked |
| B-11 | S1 | Optional dependency readiness is not a capability contract | RDKit, Cantera, SciPy, spaCy, SymPy paths are lazy/optional; target-runtime availability not proven for every capability | Platform + domain owners | Dependency matrix and target deployment image | Pinned dependencies; import/readiness tests; dependency missing path returns explicit blocked state; no request-time model downloads |
| B-12 | S1 | Direct test matrix is not integrated coverage | 55 direct cases bypass router/planner/orchestrator/validator; 3 custom declarations lack direct cases | QA + domain owners | B-01 to B-03, schemas | 58/58 direct tests; integrated tests for every selectable capability; independent oracle tests reported separately |
| B-13 | S1 | Output schemas and common envelope are missing | Catalogue output_schema=not_declared; Chemistry/English branches vary response shape | Backend + UI | Canonical contract | Immutable output schema for each active ID; stable status/result/warnings/assurance/provenance envelope; UI preserves it |
| B-14 | S1 | Evidence provenance/assurance is not visible end-to-end | Engine result can contain citations/review status; format_engine_context forwards warning; frontend type does not model source/assurance fields | AI + frontend + knowledge | B-02, B-05, B-13 | Learner can distinguish source-supported, computed, needs_review and ungrounded content; citation IDs and review status remain intact |
| B-15 | S1 | Lesson generation provider budget is not request-wide | Router may try multiple models; lesson generator may retry correction and multiple models; API rate limit counts requests | Platform + AI provider | Runtime budget policy | Per-request wall-clock/token/provider-attempt cap and user/day budget; cancellation and provider timeout tests |
| B-16 | S1 | Alias registry is inconsistent across GlobalCore and router | 19 GlobalCore aliases; router allowlist includes only math; geo normalization branch unreachable | Backend | Canonical SubjectRegistry | One alias resolver used everywhere; all aliases tested; unknown/ambiguous aliases fail closed |
| B-17 | S2 | Shared health list overstates registry callables | GlobalCore.health lists eight shared names; EngineRegistry has three callable entries | Architecture + owners of voice/diagram/OCR/docs | Shared capability inventory | Every health name maps to an owner, contract and execution path; only actual callables labeled registry-executable |
| B-18 | S2 | Capability ID versions are not semantic compatibility policy | CapabilitySpec version exists but no compatibility window or schema compatibility rules | Architecture + release engineering | Canonical contract | Contract/schema/implementation versions separated; compatibility and deprecation rules tested |
| B-19 | S2 | Router output is not schema-validated as a discriminated payload | JSON mode + custom field/grounding checks; dynamic Statistics variants and nested structures lack schema validation | AI routing + backend | Typed schemas | Server validates exact JSON Schema and semantic constraints before planning; model cannot define schema |
| B-20 | S2 | Selected subject, persisted subject and generated lesson subject may diverge on aliases | API pattern is canonical but internal route paths can accept aliases; persistence maps unknown values to general | API + data owner | Canonical SubjectRegistry | Canonical subject stored and returned for every path; alias inputs either rejected at API or normalized before use |

## 3. Dependency order

Do not parallelize all blockers. The safe sequence is:

### Gate A — identity and contracts
B-01 → B-16 → B-13 → B-18 → B-19

Output: canonical SubjectRegistry, CapabilityRef, 108 subject declarations + 3 shared callable inventory, immutable schemas and policy projections.

### Gate B — safety and evidence
B-02 → B-04 → B-05 → B-14

Output: required/optional/advisory tool policy, field-level provenance, source/tool trust boundary, no-evidence and fallback policy, learner-visible assurance.

### Gate C — validator and reachability
B-03 → B-06 → B-07 → B-08 → B-20

Output: exact 25-subject routing policy, 58 custom dispositions, knowledge_search handling, all approved UI subjects and canonical persistence.

### Gate D — runtime and tests
B-09 → B-10 → B-11 → B-15 → B-12

Output: request/body limits, dependency readiness, enforced execution budgets, provider budget, 58 direct and integrated test suites.

### Gate E — cleanup and release
B-17 plus compatibility cleanup; then shadow comparison, canary, rollback drill and owner release approval.

## 4. Phase 1 milestone definition

Phase 1 is complete only when all of the following are true:
- 25 canonical subjects and 19 aliases resolve deterministically;
- 108 subject-scoped declarations and 3 shared callable IDs export deterministically;
- all 58 domain-specific capabilities have verified schemas, output contracts and routing dispositions;
- router and validator policies are generated from the canonical manifest;
- all active capability IDs are scope-qualified end-to-end;
- no-evidence and failed-required-tool paths cannot silently produce a verified answer;
- untrusted user/source/tool data cannot alter trusted instructions or execution permissions;
- all active capabilities have measured/enforced runtime budgets;
- dependency availability is proven in the actual target runtime;
- 58 direct tests and all selectable end-to-end tests pass with independent oracle evidence where required;
- all output warnings, citations, assumptions and assurance levels survive to the frontend;
- 25 subjects are discoverable in the approved learner UI;
- shadow mismatch count is zero or each remaining difference has an approved disposition;
- canary kill switch and rollback drill pass;
- no dummy code, fake data, placeholder implementation or superficial test is introduced.

## 5. Recommended initial low-risk canary candidates

These are candidates only after Gate A–D; they are not approved for release merely by being simple:
- ICT base_conversion;
- Music midi_pitch_frequency;
- Bangla/English text_profile (lexical metrics only);
- Electronics ohms_law;
- Mathematics linear_equation only after exact parser contract and oracle checks;
- Statistics descriptive_statistics only after convention and independent-oracle tests.

Do not begin canary with chemistry equilibrium, arbitrary Python analysis, unbounded scientific data, or health/legal decision-like outputs.

## 6. Ownership model

The project owner approves architecture decisions and release gates. Suggested working roles:
- Architecture owner: contract identity, lifecycle, compatibility and policy projection.
- Backend owner: router, planner, orchestrator, validator and API behavior.
- Subject domain owner: exact formulas, assumptions, input/output schemas and oracle selection.
- AI safety owner: prompt/data trust boundaries, fallback policy and assurance wording.
- Platform owner: runtime, dependency, resource, rate-limit and provider budget.
- Frontend owner: subject discovery, structured forms and trust/provenance display.
- QA owner: direct, integrated, oracle, adversarial and rollback tests.

No owner is assigned by this document; these are role categories for later assignment.

## 7. Status and next work

This blocker register is a source-backed planning artifact. It does not authorize code changes, merge, deployment or production data migration.

No code, tests, dependencies, API, database, migration, merge or deployment changed.

**Next:** Batch 211 — trace lesson output provenance and assurance from engine handler to API JSON, frontend state, board/voice presentation and persistence; identify any loss or misleading trust label.


## Correction — 25-subject persistence parity blocker

**B-21 | S0 | API subject allowlist and database subject constraints disagree.**

The API accepts all 25 canonical subject IDs, but the inspected learning_sessions and assessment/mastery SQL constraints permit only 13 subject IDs plus general. The 12 missing IDs are accounting_finance, arts_design, business_management, computer_science, engineering, health_sports_science, history, law, philosophy_ethics, political_science, psychology and sociology_anthropology.

An authenticated lesson can be generated and then fail during learning_sessions persistence because of the database CHECK constraint. Guest lessons remain ephemeral and do not exercise this path. Assessment/mastery persistence is similarly incomplete.

**Exit criteria:** one canonical SubjectRegistry generates API and SQL constraints; all 25 subjects pass authenticated lesson save, progress read, assessment generation and submission integration tests; no subject maps silently to general.
