# 44 — Linear Kinematics End-to-End Release State Machine & Failure Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** End-to-End State Transition and Failure Semantics  
**Document ID:** MINDLOOM-KINEMATICS-RELEASE-STATE-044  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed contract; not implemented or approved  
**Parent documents:** 00–34  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** one linear_kinematics request from natural-language route selection through quantity evidence, normalization, Runtime Admission, execution, output validation, independent verification, teaching generation, API response, UI display and persistence.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive recommendation

The vertical slice needs one explicit, monotonic state machine. Do not let independent components invent their own "success" booleans or infer correctness from execution.

The proposed request flow has ten ordered gates:

1. Subject/capability route selection.
2. Quantity grounding with source spans and field assignment.
3. Deterministic unit/sign normalization.
4. Typed input-schema validation.
5. Runtime Admission.
6. Handler execution.
7. Complete output-schema validation.
8. Numerical oracle verification.
9. Lesson claim/disclosure validation.
10. API/UI/persistence release.

Each gate emits a typed result with a stable status and evidence reference. A later stage cannot upgrade a failed or missing earlier stage by setting a generic ok=true.

Three learner-visible outcomes are allowed:
- **VERIFIED_WITHIN_SCOPE:** every required gate passed and the independent oracle is valid for the exact handler/schema version.
- **PROVISIONAL_COMPUTATION:** typed input, execution, complete output schema and deterministic internal checks passed, but independent oracle evidence is absent/stale/not run; mandatory disclosure shown.
- **AI_EXPLANATION_ONLY:** no deterministic capability was executed or selected; the lesson must not imply that a numerical engine computed or verified the answer.

A blocked numerical result is never included as a trusted calculation in the lesson. A separate conceptual explanation may still be generated if it does not reuse or restate the blocked result as fact.

---

## 1. Canonical state model

### 1.1 Request states

| State | Entry condition | Allowed next states | Learner-visible meaning |
|---|---|---|---|
| RECEIVED | Valid API request object | ROUTE_SELECTED, NEEDS_CLARIFICATION, AI_EXPLANATION_ONLY, BLOCKED | No claim yet |
| ROUTE_SELECTED | Subject and capability are compatible | QUANTITIES_GROUNDED, AI_EXPLANATION_ONLY, NEEDS_CLARIFICATION | No calculation yet |
| QUANTITIES_GROUNDED | All required values mapped to source spans/fields with compatible dimensions | NORMALIZED, NEEDS_CLARIFICATION, BLOCKED | Values are being interpreted |
| NORMALIZED | Exact approved unit/sign conversions completed | INPUT_VALIDATED, NEEDS_CLARIFICATION, BLOCKED | Inputs normalized; not computed |
| INPUT_VALIDATED | Pydantic input model accepts complete payload | ADMITTED, BLOCKED | Inputs passed schema checks |
| ADMITTED | Authorization, bounds, dependencies, capacity and execution policy pass | EXECUTED, BLOCKED, CANCELLED | Calculation accepted for execution |
| EXECUTED | Handler returned success | OUTPUT_VALIDATED, BLOCKED | Calculation ran; not yet verified |
| OUTPUT_VALIDATED | Entire output model and input/output consistency pass | INTERNAL_CHECKED, BLOCKED | Output shape and contract passed |
| INTERNAL_CHECKED | Runtime deterministic checks pass | ORACLE_VERIFIED, PROVISIONAL | Internal consistency only |
| ORACLE_VERIFIED | Independent oracle passes for exact request and evidence tuple | LESSON_VALIDATED, BLOCKED | Numerically verified within declared scope |
| PROVISIONAL | Oracle absent, stale or unavailable; all prior gates passed | LESSON_VALIDATED, BLOCKED | Calculation not independently verified |
| LESSON_VALIDATED | Generated lesson passes numeric-claim and disclosure checks | RELEASED_VERIFIED, RELEASED_PROVISIONAL, RELEASED_AI_ONLY | Ready for display |
| RELEASED_* | API envelope is complete and UI can render its state | PERSISTED or DISPLAYED_GUEST | Learner sees the exact release class |
| BLOCKED | Any required gate failed | TERMINAL for computation; optionally separate AI_EXPLANATION_ONLY flow | No trusted numerical result |
| NEEDS_CLARIFICATION | Ambiguous subject/quantity/unit/sign | TERMINAL until learner responds | Ask one targeted clarification |
| CANCELLED | User/system cancellation before completion | TERMINAL | No result |

No transition may skip a required gate. A route cannot directly become VERIFIED. A handler return cannot directly become RELEASED.

### 1.2 Separate execution and evidence dimensions

Do not compress the state machine into one status alone. Each request should carry:
- route_state;
- quantity_grounding_state;
- normalization_state;
- input_schema_state;
- admission_state;
- execution_state;
- output_schema_state;
- internal_check_state;
- independent_oracle_state;
- lesson_validation_state;
- display_state;
- persistence_state.

The aggregate release state is computed by a single server-side policy function from these fields. It is not model-generated and is not client-derived.

---

## 2. Gate contracts

### Gate 1 — Subject and capability routing

**Input:** learner question, explicit UI subject, locale, router result.  
**Output:** canonical subject, capability ID, route evidence, clarification status.

Rules:
- An explicit UI subject constrains subject identity but must not blindly overwrite a compatible deterministic capability with domain_query.
- If the chosen capability belongs to another subject, ask for clarification or use a documented safe fallback.
- A deterministic calculation request must not be silently downgraded to generic AI explanation while retaining the appearance of a computed result.
- A global-AI fallback is explicitly AI_EXPLANATION_ONLY.

Failure: NEEDS_CLARIFICATION or AI_EXPLANATION_ONLY; never claim computation.

### Gate 2 — Quantity grounding

**Input:** question text and QuantityEvidence candidates.  
**Output:** one grounded mention per required field with exact source span, parsed numeric lexeme, unit, sign/direction semantics and assignment rationale.

Rules:
- All three required values must be grounded: initial velocity, acceleration and time.
- "From rest" may supply zero only under the approved semantic rule and must preserve the phrase as evidence.
- "Slows down/decelerates" does not automatically mean negative acceleration unless the axis/direction convention is known.
- Numbers must not be assigned by position or mere numeric multiset membership.
- Ambiguous field mapping or missing unit evidence triggers clarification.
- The LLM may propose candidates; deterministic validators own final acceptance.

Failure: NEEDS_CLARIFICATION. Do not call the handler with guessed values.

### Gate 3 — Unit and sign normalization

**Input:** grounded QuantityEvidence.  
**Output:** canonical SI values plus source-to-target conversion record.

Rules:
- Use only the approved exact-rational conversion table.
- Preserve original lexeme, source unit, target unit, rational factor and normalized value.
- Do not silently assume a unit where the question is ambiguous.
- Apply sign semantics only when the axis convention is supported.
- Do not add a general-purpose unit package for this small first slice without evidence that it is needed.

Failure: NEEDS_CLARIFICATION or BLOCKED for unsupported/invalid units.

### Gate 4 — Typed input validation

**Input:** normalized values.  
**Output:** validated LinearKinematicsInput model and schema digest.

Rules:
- Strict numeric JSON semantics; reject bool, strings, null and non-finite values.
- Reject extra keys.
- Enforce t >= 0.
- Enforce approved magnitude, exponent and significant-digit bounds once owner/domain review approves them.
- Do not treat required_fields presence as a typed schema.

Failure: BLOCKED or field-specific clarification.

### Gate 5 — Runtime Admission

**Input:** validated payload, Principal, authorization receipt, ResourceBudget, dependency evidence, capability manifest.

Required checks:
- principal and capability authorization;
- capability declaration/version and manifest hash;
- schema version and route contract;
- approved input bounds;
- dependency readiness;
- CPU/time/memory budget and concurrency capacity;
- cancellation/deadline state;
- idempotency/request identity;
- execution target and output-size policy.

For this tiny deterministic calculation, a bounded in-process path may be appropriate after measurement. Do not create a worker fleet solely for this capability. However, do not claim hard cancellation or resource isolation until it is measured/proven.

Failure: BLOCKED with a stable reason code. No handler invocation.

### Gate 6 — Handler execution

**Input:** admitted typed payload.  
**Output:** raw handler result plus handler version/digest and execution metadata.

Rules:
- The handler must receive only normalized canonical values.
- Exceptions, non-finite output, timeout or cancellation are explicit failures.
- A successful return means only HANDLER_EXECUTED.
- It does not imply output-schema validity, correctness or lesson release.

Failure: BLOCKED.

### Gate 7 — Complete output validation

**Input:** raw handler result and original validated input.  
**Output:** typed LinearKinematicsOutput plus output-schema digest.

Validate the complete result:
- literal ok=true;
- all three echoed inputs match normalized inputs;
- final velocity finite;
- displacement finite;
- average velocity nullable exactly at t=0 and finite otherwise;
- average velocity matches the approved identity/oracle;
- equation IDs/content are the approved formulas;
- assumption is the approved one-dimensional constant-acceleration model;
- no unknown keys;
- bounded strings, list lengths, nesting and serialized output bytes.

Output-schema validation must run before domain numerical checks. A numerical success branch may never bypass generic structure/size validation.

Failure: BLOCKED; raw output is not passed to the lesson model.

### Gate 8 — Independent numerical oracle

**Input:** validated input/output, exact handler/schema/oracle versions.  
**Output:** oracle state and reproducible evidence reference.

Required:
- exact Fraction/Decimal reference;
- reviewed numerical error/tolerance model;
- final velocity, displacement and average velocity checks;
- t=0 behavior;
- hand-reviewed fixed vectors and metamorphic suite;
- corpus digest and source SHAs;
- CI test result tied to the exact handler/schema tuple.

For request-time verification, the reference implementation may independently recompute the exact rational result from the admitted input. Deployment eligibility still requires the full corpus and metamorphic suite to have passed in CI.

If oracle evidence is not available:
- preserve independent_oracle_state=not_run/stale/unavailable;
- release only PROVISIONAL_COMPUTATION if all other gates pass;
- show mandatory learner disclosure;
- never set independent_truth_verification=true.

If the oracle fails: BLOCKED.

### Gate 9 — Lesson generation and post-generation validation

**Input:** approved computation result, release envelope, learner question and teaching constraints.  
**Output:** lesson content plus validated claim references.

Prompt rules are necessary but insufficient. The server must verify after generation:
- required disclosure is present when oracle is not passed;
- generated numerical values correspond to validated input/output fields;
- units and signs are unchanged;
- no invented calculation result appears;
- equations and assumptions match the approved capability;
- the lesson does not call a provisional result proven/verified;
- no-engine-executed state is disclosed if the lesson is AI-only.

Prefer structured computation references in generated steps, e.g. a claim refers to a stable result field ID and display format. Validate that reference against the server-side result before rendering. Do not rely only on regex over arbitrary prose for correctness.

Failure: reject/retry a bounded number of times; if still invalid, either display a safe error or generate a separate conceptual AI-only lesson with no computation claim.

### Gate 10 — API, UI and persistence release

API returns a typed release envelope separate from prose:
- execution_state;
- capability_id/version;
- input/output schema versions;
- manifest hash;
- input/output digest;
- internal check state;
- independent oracle state/version/corpus digest;
- display state;
- disclosure code;
- evidence reference.

UI:
- renders the server-selected state in Bangla/English;
- never infers verification from HTTP success or a polished lesson;
- displays provisional disclosure in a calm, accessible way;
- differentiates AI_EXPLANATION_ONLY from a computed answer;
- does not display blocked numeric output as accepted.

Persistence:
- store the minimum immutable evidence reference needed to audit the lesson;
- bind it to lesson content digest and schema/handler/oracle versions;
- do not persist raw provider diagnostics, API keys or unrestricted prompt context;
- define retention and guest-lesson policy separately.

If evidence persistence fails for an authenticated session, the API must not claim the lesson is fully auditable. Decide whether to return a provisional non-persisted lesson or a controlled error; do not silently claim saved=true.

---

## 3. Failure matrix

| Failure | Stop point | Handler called? | Numerical result display? | Allowed learner outcome |
|---|---|---:|---:|---|
| Subject/capability mismatch | Route | No | No | Clarification / AI-only |
| Missing quantity | Grounding | No | No | Clarification |
| Wrong field assignment | Grounding | No | No | Clarification |
| Unsupported unit | Normalization | No | No | Clarification / blocked |
| Ambiguous deceleration sign | Normalization | No | No | Clarification |
| Wrong JSON type/extra key | Input schema | No | No | Correct-input request |
| Magnitude outside approved range | Admission | No | No | Unsupported-range explanation |
| Authorization denied | Admission | No | No | Access error |
| Dependency unavailable | Admission | No | No | Temporary unavailable |
| Capacity/deadline exhausted | Admission | No | No | Retry later |
| Handler exception/overflow | Execution | Yes | No | Safe calculation failure |
| Output field missing/extra | Output schema | Yes | No | Blocked result |
| Average velocity mismatch | Output schema/oracle | Yes | No | Blocked result |
| Equation/assumption mismatch | Output schema/claim | Yes | No | Blocked result |
| Internal check mismatch | Internal check | Yes | No | Blocked result |
| Independent oracle mismatch | Oracle | Yes | No | Blocked result |
| Oracle unavailable/stale | Oracle | Yes | Provisional only | Mandatory disclosure |
| Lesson omits disclosure | Post-generation | Yes | No until repaired | Retry or safe fallback |
| Lesson changes numeric value/unit | Post-generation | Yes | No until repaired | Retry or safe fallback |
| UI fails to load release envelope | Client | Yes | No unlabelled result | Safe error/fallback |
| Evidence persistence fails | Persistence | Yes | Policy-dependent; never "saved" | Provisional non-persisted or error |

---

## 4. Release policy truth table

| Input schema | Output schema | Internal check | Independent oracle | Lesson check | Result |
|---|---|---|---|---|---|
| Fail | — | — | — | — | BLOCKED |
| Pass | Handler fail | — | — | — | BLOCKED |
| Pass | Fail | — | — | — | BLOCKED |
| Pass | Pass | Fail | — | — | BLOCKED |
| Pass | Pass | Pass | Not run/stale | Disclosure passes | RELEASED_PROVISIONAL |
| Pass | Pass | Pass | Pass | Lesson check passes | RELEASED_VERIFIED_WITHIN_SCOPE |
| Pass | Pass | Pass | Fail | — | BLOCKED |
| Pass | Pass | Pass | Pass | Lesson contradicts result | BLOCKED / bounded retry |
| Pass | Pass | Pass | Not run | Disclosure missing | BLOCKED / bounded retry |
| No engine executed | — | — | — | AI-only lesson valid | RELEASED_AI_ONLY |

Persistence is a separate auditability state and must be attached to every release decision.

---

## 5. Canonical release envelope

Illustrative shape, not an implementation schema:

~~~json
{
  "release_version": "1",
  "execution_state": "executed",
  "capability": {
    "id": "physics:linear_kinematics",
    "version": "0.2.0",
    "manifest_hash": "..."
  },
  "schemas": {
    "input": "linear-kinematics-input/v1",
    "output": "linear-kinematics-output/v1"
  },
  "verification": {
    "input_schema": "passed",
    "output_schema": "passed",
    "internal_check": "passed",
    "independent_oracle": "not_run",
    "oracle_corpus_digest": null
  },
  "display": {
    "state": "provisional_computation",
    "disclosure_code": "CALCULATION_NOT_INDEPENDENTLY_VERIFIED"
  },
  "evidence_ref": "..."
}
~~~

The real schema must use deterministic enums and typed fields; no arbitrary status strings.

---

## 6. Invariants

1. No capability result without a route to the exact capability ID.
2. No handler call before typed input validation and admission.
3. No result display before complete output validation.
4. No VERIFIED state without independent oracle evidence tied to exact code/schema/corpus digests.
5. No generated lesson can upgrade the server release state.
6. No UI can infer verification from lesson text or HTTP success.
7. No AI-only lesson can imply a deterministic engine ran.
8. No provisional result can omit the mandatory disclosure.
9. No persisted lesson can claim an evidence record that was not successfully stored.
10. No schema/handler/oracle digest change can silently reuse stale evidence.
11. A test reference is not a passing test; a passing test is not a target deployment measurement.
12. Each state transition is monotonic; only a new request/revision can restart from an earlier state.

---

## 7. Implementation sequence after owner approval

1. Resolve remaining domain decisions: magnitude/exponent limits, decimal semantics, signed zero, approved units and deceleration axis convention.
2. Implement typed QuantityEvidence and deterministic normalization.
3. Add Pydantic input/output models for linear_kinematics.
4. Wire admission at the actual orchestrator/GlobalCore boundary.
5. Validate complete output before numerical checks.
6. Implement exact independent oracle and reviewed tolerance.
7. Add post-generation disclosure/numeric claim checks.
8. Add typed API release envelope and frontend rendering.
9. Persist minimal evidence reference and digest.
10. Add route, schema, oracle, lesson, UI and persistence integration tests.
11. Run CI and target deployment evidence.
12. Conduct independent review before production eligibility.

No implementation is authorized by this document.

---

## 8. Open decisions

- Approved maximum magnitudes/exponents/significant digits for each physical input.
- Whether decimal source lexemes must be preserved beyond normalization.
- Signed-zero policy.
- Which conversion units and Bangla aliases are approved for first release.
- One-dimensional axis convention for deceleration.
- Whether oracle runs on every request, CI only, or both.
- Guest lesson evidence retention/consent policy.
- Whether authenticated persistence failure allows provisional display.
- Exact learner-facing disclosure wording and accessibility presentation.

Until these decisions are approved, the state machine is a design proposal, not an executable release policy.

---

## 9. Audit limitations and next batch

This document did not implement a state machine, schema, parser, oracle, API field, frontend badge, persistence column or test. It did not run CI or production benchmarks.

**Next batch:** build the capability-specific contract traceability matrix linking every requirement in this state machine to exact existing source functions, planned source locations, existing test functions, missing test cases, data/persistence impact and rollback boundary. Identify shared-code blast radius and a minimal implementation order. No code changes until owner approval.

**Conclusion:** a safe educational calculation is an end-to-end property, not a handler property. Routing, quantity meaning, typed admission, complete output validation, independent verification, lesson truthfulness, UI disclosure and evidence persistence must all agree before MindLoom can call a calculation verified.
