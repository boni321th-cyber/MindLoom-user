# 40 — Canonical Linear Kinematics Contract Baseline & Pre-Coding Approval Package

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Canonical Contract Consolidation  
**Document ID:** MINDLOOM-KINEMATICS-CANONICAL-BASELINE-040  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — consolidated proposal; not approved for implementation  
**Parent documents:** 00–39  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Purpose:** provide one canonical naming/state/decision baseline for the linear_kinematics first slice, superseding conflicting draft terminology in earlier documents without deleting the research history.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive decision

Documents 27–39 contain a detailed first-slice design, but several draft iterations use different field names and state labels. This document consolidates the canonical proposal.

**This document is the single reference for future implementation planning.** Earlier documents remain historical research; where their field names or status labels conflict with this baseline, use this document as the latest proposed contract.

No implementation is authorized. Owner/domain decisions and numeric evidence gates remain open.

The first slice must be capability-scoped: physics:linear_kinematics only. No broad refactor of all 25 Subject Engines, no new unit package, no new worker fleet and no unrelated engine migration.

---

## 1. Canonical architecture boundaries

| Concern | Canonical owner | Responsibility |
|---|---|---|
| Natural-language route | QuestionRouter | Propose subject/capability; no unverified numeric defaults |
| Quantity grounding | QuantityEvidence | Preserve source spans, numeric lexemes, units, sign and field assignments |
| Unit normalization | Deterministic UnitNormalizer | Apply only approved exact-rational conversions |
| Typed input/output | Pydantic v2 models referenced by CapabilitySpec | Enforce full input/output contract |
| Capability declaration | CapabilitySpec | Canonical capability metadata; append-only compatibility |
| Manifest/hash | CapabilityCatalog | Deterministic schema/route/verification projection and digest |
| Admission | Runtime Admission in ExecutionOrchestrator path | Authorization, schema, bounds, dependency, capacity and cancellation |
| Handler | PhysicsEngine._kinematics | Execute normalized deterministic formula |
| Independent oracle | Separate Fraction/Decimal module | Exact reference and implementation conformance |
| Lesson validation | AIEngine post-generation release validator | Verify numerical claims and mandatory disclosure |
| Release policy | Server-side release policy | Derive learner-visible state from evidence dimensions |
| UI | app/page.tsx | Render server-selected release state; never infer correctness |
| Persistence | API + existing learning_sessions lesson_content | Store minimal allowlisted evidence envelope if approved |

---

## 2. Canonical QuantityEvidence field registry

### 2.1 QuantityMention

| Field | Type | Required | Canonical meaning |
|---|---|---:|---|
| mention_id | request-local stable ID | Yes | Unique quantity mention |
| start_codepoint | integer >= 0 | Yes | Start offset in original Unicode question |
| end_codepoint | integer > start_codepoint | Yes | Exclusive end offset |
| raw_text | bounded string | Yes | Exact original substring |
| raw_number_text | bounded string or null | Yes | Exact numeric token before normalization |
| normalized_number_text | bounded string or null | Yes | Digit/decimal normalized token |
| raw_unit_text | bounded string or null | Yes | Exact source unit substring |
| unit_id | allowlisted enum or UNKNOWN | Yes | Canonical source unit identity |
| dimension | velocity / acceleration / time / unsupported | Yes | Physical dimension |
| sign | positive / negative / explicit_zero / unsigned | Yes | Explicit source sign, not guessed sign |
| parse_status | parsed / ambiguous / unsupported_unit / invalid | Yes | Parser result |

Do not use start_char/end_char or start_offset/end_offset in new contracts. Use start_codepoint/end_codepoint. end is exclusive. Browser UTF-16 offsets are a derived presentation format only.

### 2.2 FieldAssignment

| Field | Type | Required | Canonical meaning |
|---|---|---:|---|
| field_id | enum | Yes | initial_velocity_m_s / acceleration_m_s2 / time_s |
| mention_id | ID or null | Yes | Source mention used; null only for approved semantic rule |
| semantic_rule_id | versioned ID or null | Yes | Reviewed semantic inference |
| canonical_value_text | exact decimal/rational string | Yes | Normalized exact value before float conversion |
| canonical_unit_id | enum | Yes | SI target unit |
| conversion_rule_id | versioned ID or NONE | Yes | Exact conversion provenance |
| assignment_method | enum | Yes | explicit_source_phrase / numeric_unit_dimension / semantic_rule / model_candidate |
| grounding_state | enum | Yes | accepted / ambiguous / missing / rejected |

A model_candidate can never set grounding_state=accepted by itself. Deterministic source-span, dimension, unit and semantic precondition checks must accept it.

### 2.3 QuantityEvidenceReceipt

Canonical fields:
- request_id;
- original_question_digest;
- parser_version;
- mention list;
- field assignments;
- unit_registry_version;
- semantic_rule_version;
- normalized_payload_digest;
- input_schema_version;
- manifest_hash;
- evidence_digest.

Avoid retaining the complete raw learner question by default. Privacy/retention policy decides whether exact source spans are retained or only a digest plus short-lived request data.

---

## 3. Canonical normalized input schema

Pydantic v2 model name: LinearKinematicsInputV1.

Fields:
- initial_velocity_m_s: finite JSON number, signed, unit m/s;
- acceleration_m_s2: finite JSON number, signed, unit m/s²;
- time_s: finite JSON number, minimum 0, unit s.

Rules:
- strict model;
- extra="forbid";
- allow_inf_nan=false;
- reject bool, string, null and non-number;
- accept ordinary JSON integer and decimal numeric tokens;
- preserve raw decimal lexeme in QuantityEvidence before conversion;
- no hidden defaults;
- no upper numeric bounds until D01 is approved;
- non-SI values must already be normalized by the deterministic unit layer;
- no Pydantic model is a numerical oracle.

Use the existing Pydantic v2 dependency. Do not add another validation package.

---

## 4. Canonical output schema

Pydantic v2 model name: LinearKinematicsOutputV1.

Fields:
- ok: Literal[true];
- initial_velocity_m_s: finite number;
- acceleration_m_s2: finite number;
- time_s: finite number;
- final_velocity_m_s: finite number;
- displacement_m: finite number;
- average_velocity_m_s: finite number | null;
- formula_ids: fixed ordered tuple of:
  - KINEMATICS_FINAL_VELOCITY_CONSTANT_ACCELERATION_V1;
  - KINEMATICS_DISPLACEMENT_CONSTANT_ACCELERATION_V1;
- assumption_id: KINEMATICS_ONE_DIMENSIONAL_CONSTANT_ACCELERATION_V1.

The display renderer maps formula/assumption IDs to localized text. The LLM does not author the canonical IDs.

Cross-field validation:
- echoed inputs equal the normalized input;
- t=0 -> displacement=0 and average_velocity=null;
- t>0 -> average_velocity finite and oracle-consistent;
- final velocity and displacement oracle-consistent;
- formula IDs and assumption ID exact;
- unknown fields rejected;
- bounded output bytes/string lengths/depth enforced before JSON serialization.

This replaces the draft idea of validating only the returned numeric subset. Complete structure validation must always precede domain verification.

---

## 5. Canonical numerical verification contract

### 5.1 Independent oracle

- Oracle implementation uses Fraction/Decimal, never calls the production handler.
- Binary implementation conformance uses exact rational values of actual binary inputs.
- Decimal-intent conformance uses preserved source lexemes.
- All three numeric outputs are checked: final velocity, displacement, average velocity.
- t=0 null semantics are explicit.
- Tolerance policy is derived from operation graph and term magnitudes, with separate subnormal/overflow/cancellation treatment.
- The current fixed 1e-9 relative/absolute comparison is not accepted as final policy without proof.

### 5.2 Oracle evidence tuple

Every oracle result binds:
- handler/build digest;
- input schema digest;
- output schema digest;
- capability version;
- tolerance policy version;
- oracle ID/version;
- fixture corpus digest;
- runtime environment digest;
- unit registry version;
- semantic rule version.

Any dependent change invalidates stale evidence.

### 5.3 Runtime vs CI

CI must run the complete fixed and metamorphic corpus. A per-request exact oracle may be run if target runtime overhead is measured and approved. Do not confuse one request-time comparison with complete corpus/deployment eligibility.

---

## 6. Canonical release envelope

Top-level API field: release.

Fields:
- release_version;
- request_id;
- execution_state;
- capability;
- schemas;
- verification;
- display;
- evidence_ref;
- persistence;
- failure_code.

### 6.1 Canonical enums

**execution_state**
- executed
- no_engine_executed
- failed
- cancelled

**schema_state**
- passed
- failed
- not_run

**internal_check_state**
- passed
- failed
- not_run

**oracle_state**
- passed
- failed
- not_run
- stale
- unavailable

**lesson_state**
- passed
- failed
- not_run

**display_state**
- verified_within_scope
- provisional_computation
- ai_explanation_only
- blocked

**persistence_state**
- saved
- not_saved
- failed
- not_applicable

**disclosure_code**
- CALCULATION_VERIFIED_WITHIN_SCOPE
- CALCULATION_NOT_INDEPENDENTLY_VERIFIED
- AI_EXPLANATION_ONLY
- CALCULATION_BLOCKED

Do not expose legacy ready_with_checks as the canonical public display state. For this capability, legacy ready_with_checks + independent_truth_verification=false maps at most to provisional_computation.

### 6.2 Derived release rules

- verified_within_scope: input/output schema passed, handler executed, internal check passed, independent oracle passed for exact current evidence tuple, lesson_state passed.
- provisional_computation: input/output schema passed, handler executed, internal check passed, oracle not_run/stale/unavailable, lesson_state passed with mandatory disclosure.
- ai_explanation_only: no deterministic capability result used; lesson cannot claim an engine computed or verified the result.
- blocked: any required schema/oracle/result/lesson check failed.

The server computes display_state. The model and frontend cannot upgrade it.

---

## 7. Canonical failure codes

Use the 37 stable codes defined in document 38. The list is frozen by identifier only after review; localized text and retryable behavior are separate metadata.

Every error includes:
- code;
- stage;
- safe_message_key;
- retryable;
- request_id.

No Python exception strings, provider diagnostics or tracebacks in the public API.

---

## 8. Canonical request identity and replay protection

- request_id is generated by the server for correlation and evidence binding.
- idempotency_key is a separate optional client token; it is not the request_id.
- Idempotency scope, TTL, guest behavior and duplicate-response semantics require owner approval.
- Authenticated duplicate POSTs must not create duplicate persisted lessons once idempotency is implemented.
- Do not derive idempotency keys from raw question text or personal identifiers.
- Replay of a prior release envelope is allowed only if its handler/schema/oracle tuple is still current; otherwise mark stale and do not claim verified.

---

## 9. Safe interim policy while decisions remain open

Until D01/D03/D04/D05/D06/D09/D10/D11/D12/D13 are approved:

- do not accept unreviewed non-SI conversions;
- do not infer deceleration sign;
- do not infer constant speed means zero acceleration;
- do not accept unreviewed Bangla semantic aliases as automatic values;
- do not claim independent verification without a current oracle pass;
- if no oracle exists, either block numerical release or use provisional_computation only after owner approves the disclosure policy;
- do not retain raw guest question/evidence long-term;
- do not claim saved/auditable when persistence evidence is absent;
- do not invent numeric magnitude bounds;
- do not start code changes against a draft schema.

These defaults prevent silent semantic assumptions. They are not a substitute for owner decisions.

---

## 10. Requirements-to-evidence traceability

| Requirement | Canonical contract section | Evidence required | Status |
|---|---|---|---|
| Correct subject/capability route | 1 / 6 | API/router integration tests | Missing |
| Source-grounded field assignment | 2 | Labelled corpus + zero false-accept report | Spec only |
| Exact unit normalization | 2 | Rational conversion tests + reviewer approval | Draft |
| Typed input | 3 | Pydantic schema fixture + strict tests | Design only |
| Admission before handler | 1 / 6 | Orchestrator rejection/spy tests | Missing |
| Correct handler result | 5 | Fraction/Decimal oracle corpus | Proposed |
| Complete output shape | 4 | Tampering/extra/size tests | Missing |
| Honest learner disclosure | 6 | Post-generation/API/E2E tests | Missing |
| Correct UI status | 6 | Playwright state tests | Missing |
| Evidence persistence | 6 / 8 | Round-trip, size and RLS tests | Missing |
| Fresh evidence | 5 / 8 | Digest invalidation tests | Missing |
| Safe resource use | 3 / 5 | Target runtime benchmark | Unknown |

---

## 11. Approval package required before coding

Owner/domain approval:
- numeric educational range and exponent/significant-digit bounds;
- decimal-intent policy;
- approved unit table and Bangla aliases;
- sign/axis convention and semantic rules;
- signed-zero display;
- oracle run frequency;
- provisional display policy;
- guest evidence retention;
- persistence failure behavior.

Engineering review:
- canonical QuantityEvidence and schema field names;
- exact generated Pydantic JSON Schema;
- output validation ordering;
- independent oracle and tolerance derivation;
- Runtime Admission integration point;
- release enum and error code registry;
- idempotency behavior;
- compatibility and rollback plan.

Evidence:
- source SHAs refreshed against implementation branch;
- fixed oracle fixtures reviewed;
- metamorphic corpus reviewed;
- Pydantic schema fixtures generated in target environment;
- resource bounds and output limits measured;
- targeted CI plan and target deployment parity.

No implementation should begin until the package is reviewed and explicitly approved.

---

## 12. Next batch

Conduct an adversarial acceptance review of this consolidated baseline:
- simulate ambiguous English/Bangla quantity cases;
- test all state transitions and failure edges against the canonical enums;
- challenge the numeric and release claims with negative/near-zero/cancellation/overflow inputs;
- check privacy, replay, stale evidence and API compatibility;
- identify any requirement that still lacks a testable acceptance criterion.

Then present the final owner approval brief. No code change until explicit authorization.

**Conclusion:** the first slice now has one canonical proposed contract. The architecture is closer to implementation, but still not approved, and all numeric/domain/product decisions remain visibly open rather than hidden in code.
