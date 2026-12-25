# 39 — Pre-Implementation Contract Consistency & Threat-Model Review

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Cross-Document Consistency, Abuse Cases and Compatibility Review  
**Document ID:** MINDLOOM-KINEMATICS-THREAT-039  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — review only; no code/tests changed or run  
**Parent documents:** 00–38  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** cross-check contracts, enums, field names, versioning and failure behavior across the first linear-kinematics slice; identify untrusted-input, stale-evidence, replay, data-exposure and resource-amplification risks.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive findings

The first-slice architecture is now detailed enough for a formal consistency review, but it is not ready to implement as a single package. This review found several contract alignment issues that must be corrected first.

Critical:
1. QuantityEvidence field names drift between docs 30 and 38: start_char/end_char vs start_offset/end_offset; raw_number_text/normalized_number_text vs numeric_lexeme/parsed_decimal; FieldAssignment fields are incomplete in doc 38.
2. Release state vocabulary differs between docs 34/35/38; one canonical enum set must be selected before API implementation.
3. QuestionRouter's current numeric grounding checks whether numbers occur in the question but does not prove correct field association, unit/dimension meaning or semantic sign. The selected-subject API override can also erase a valid deterministic capability.
4. The current kinematics validator's successful numeric branch bypasses generic output structure checks; output amplification can reach format_engine_context serialization.
5. The proposed request_id is only a correlation ID; the current lesson request has no idempotency key, so retrying a POST may generate duplicate lessons/sessions.
6. Existing source/route/model/persistence metadata includes a known _model leakage path; the release envelope must not reintroduce provider internals.
7. Schema/handler/oracle freshness must bind every version that changes meaning, including quantity parser, unit registry and semantic rules.

The implementation should remain blocked until the canonical names, enums and digest dependencies are frozen.

---

## 1. Cross-document consistency matrix

| Concern | Earlier definition | Later definition | Conflict/gap | Required canonical rule |
|---|---|---|---|---|
| Quantity source offsets | Doc 30: start_char/end_char | Doc 38: start_offset/end_offset | Duplicate names, unclear units | Use start_codepoint/end_codepoint; exclusive end; map back to original Unicode string |
| Numeric token | Doc 30: raw_number_text + normalized_number_text | Doc 38: numeric_lexeme + parsed_decimal | Redundant/different representations | Keep raw_number_text and normalized_number_text; canonical_value_text belongs to FieldAssignment |
| Raw unit | Doc 30: raw_unit_text + unit_id | Doc 38: unit_id only | Loses exact source unit evidence | Keep raw_unit_text and canonical unit_id |
| Field assignment | Doc 30: canonical_value_text, canonical_unit_id, conversion_rule_id, grounding_state | Doc 38: assignment_method/status only | Missing normalized value and conversion provenance | Merge doc 30 fields with a deterministic verification status |
| Sign | Doc 30: sign enum | Doc 38: sign_evidence enum incl. inferred | Ambiguous inference semantics | Preserve explicit sign and semantic rule separately; no free-form inferred sign |
| Display state | Doc 35: RELEASED_VERIFIED / RELEASED_PROVISIONAL / RELEASED_AI_ONLY | Doc 38: verified_within_scope / provisional_computation / ai_explanation_only / blocked | Names are not identical | Use doc 38 display_state enum; state-machine events remain separate |
| Oracle state | Docs 35/38 use passed/failed/not_run/stale/unavailable | Some earlier text uses ORACLE_VERIFIED | Event vs state conflated | Use oracle_state enum; derive release state server-side |
| Persistence | Doc 35 uses saved/not_saved/failed/not_applicable | Doc 38 same | Consistent | Keep one persistence_state enum |
| Correlation | Doc 38 request_id | Current API has no lesson request ID field | No idempotency guarantee | Generate server request_id; separately define client idempotency key and TTL |
| Formula representation | Doc 27 equations strings | Doc 38 stable formula IDs | String/ID duality | Machine IDs are canonical; localized formula text is a renderer projection |
| Error count | Doc 38 README says 37 error codes | Actual enumerated list contains 37 | Count consistent | Freeze the 37 codes; no free-form error strings |
| Numeric precision | Docs 27/28/37 | No approved magnitude/decimal limits | Parameters unresolved | Keep UNKNOWN until owner/domain approval and oracle evidence |

### 1.1 Canonical QuantityEvidence naming proposal

Use these exact names in future contracts:

**QuantityMention**
- mention_id
- start_codepoint
- end_codepoint
- raw_text
- raw_number_text
- normalized_number_text
- raw_unit_text
- unit_id
- dimension
- sign
- parse_status

**FieldAssignment**
- field_id
- mention_id
- semantic_rule_id
- canonical_value_text
- canonical_unit_id
- conversion_rule_id
- assignment_method
- grounding_state

**QuantityEvidenceReceipt**
- original_question_digest
- parser_version
- mention list
- field assignments
- unit_registry_version
- semantic_rule_version
- normalized_payload_digest
- schema_manifest_hash
- evidence_digest

A model may propose assignment_method=reviewed_model_candidate, but that candidate is not accepted until deterministic checks validate the source span, field dimension, unit and semantic preconditions.

### 1.2 Unicode offset contract

- Python parser offsets are Unicode code-point indices.
- end offset is exclusive.
- raw_text must equal the original question slice at those offsets.
- Bengali digit normalization must not alter source offsets.
- If normalization changes code points, keep a reversible source map.
- Browser APIs commonly use UTF-16 code-unit offsets; convert only at the UI/audio boundary.
- Never compare code-point offsets directly with UTF-16 offsets.

The existing API has a helper converting code-point offsets to UTF-16 offsets for voice alignment; reuse the concept, not a duplicate offset convention.

---

## 2. Current QuestionRouter threat model

Audited source: src/engines/question_router.py, blob SHA 73ffaa5a51ca28481b00d205ad241b0b1187cf4b.

The current router:
- asks the model to select a registered capability and provide a payload;
- checks required and optional key sets;
- extracts numeric tokens from the question;
- consumes matching numeric values from a Counter;
- accepts string values if their normalized text appears as a substring of the normalized question;
- clears the capability if a value is not grounded.

This is safer than trusting arbitrary model output, but it is not semantic quantity grounding.

### Threat cases

**T1 — Numeric bag / wrong-field assignment**
- Question includes 4 m/s, 3 m/s² and 5 s.
- Model assigns 5 to initial velocity and 4 to time.
- All numeric values are present, so a multiset-presence check may pass.
- Mitigation: source-span-to-field assignment and dimension/unit compatibility; no numeric bag as final acceptance.

**T2 — Unit misinterpretation**
- 36 km/h is converted or passed as 36 m/s without deterministic conversion.
- Mitigation: raw unit span, canonical unit ID, exact rational conversion receipt.

**T3 — Scientific notation tokenization**
- Current numeric regex does not explicitly model exponent notation as one token.
- Inputs such as 1e3 may be tokenized as a partial numeric substring.
- Mitigation: grammar-backed decimal token parser with complete-token boundaries and tests.

**T4 — Locale/Unicode confusion**
- Bengali digits, Arabic-Indic digits, Unicode minus, decimal separators, superscript ² and visually similar characters may be normalized inconsistently.
- Mitigation: allowlisted Unicode normalization with original-span mapping; reject ambiguous separators.

**T5 — Model-selected optional field**
- Model can provide optional fields if the contract allows them, even if the user did not intend them.
- Mitigation: optional values require source evidence too; no model defaults without a deterministic semantic rule.

**T6 — Substring false grounding**
- A nonnumeric string is accepted if it is a substring of normalized question text.
- Mitigation: unit IDs, enums and semantic aliases must be exact allowlisted tokens/spans, not arbitrary substring inclusion.

**T7 — Subject override**
- API explicit subject selection currently forces domain_query for any core engine.
- Mitigation: subject selection constrains subject; it does not erase a compatible deterministic capability.

---

## 3. Output and serialization threat model

### T8 — Successful numeric branch bypasses structure limits

Current EngineOutputValidator returns after kinematics numerical checks and does not run generic safe_structure. A result with correct final velocity/displacement but huge or malformed equations/assumption/extra nested fields may pass display_allowed.

Mitigation:
- complete Pydantic output validation first;
- output bytes/strings/list/depth caps before any JSON serialization;
- reject unknown keys;
- only then perform numerical oracle checks.

### T9 — Serialization amplification

format_engine_context serializes accepted result data to JSON and checks max_chars after serialization. If upstream output validation does not cap the complete object, serialization itself can consume CPU/memory before the size check rejects it.

Mitigation:
- enforce bounded structure and output byte budget before JSON dumps;
- never rely only on post-serialization length;
- avoid passing unneeded result fields to the model.

### T10 — LLM output upgrades evidence

A generated lesson may say "verified" or repeat a number incorrectly. Prompt instructions do not prevent this.

Mitigation:
- release state is server-owned;
- structured computation references map claims to validated field IDs;
- post-generation validation checks numeric values/units/disclosure;
- model cannot set oracle state, evidence digest or display state.

### T11 — Provider metadata leakage

AIEngine adds _model to lesson; current API removes _generation_attempts but not _model. The lesson object is returned and persisted.

Mitigation:
- public lesson schema is an allowlist;
- strip private metadata before response and persistence;
- keep provider diagnostics only in protected server logs under an explicit retention policy.

---

## 4. Replay, idempotency and stale-evidence risks

### 4.1 Request correlation is not idempotency

Doc 38 proposes request_id. The current LessonRequest accepts question, subject and level, but no idempotency key. A network retry can trigger another model generation and another authenticated learning_session.

Required distinction:
- request_id: server-generated correlation ID for logs/evidence.
- idempotency_key: client-provided bounded opaque key used to deduplicate retried lesson-creation requests within an explicit scope/TTL.

Do not use question text or a raw user identifier as the idempotency key. Define privacy-safe storage, account/guest scope, TTL and replay response behavior.

Owner/product decision is required for guest retry scope and idempotency retention; preventing duplicate writes for authenticated requests is an engineering requirement once the API supports retries.

### 4.2 Stale evidence

A previous oracle pass becomes stale if any of the following change:
- handler source/build digest;
- input/output schema;
- route/quantity parser;
- unit registry;
- semantic rule set;
- tolerance policy;
- oracle implementation;
- test corpus;
- runtime environment where numerical behavior depends on it.

Mitigation:
- evidence tuple includes every relevant digest/version;
- release policy compares current tuple before using prior evidence;
- mismatch yields oracle_state=stale;
- stale evidence cannot release VERIFIED_WITHIN_SCOPE.

### 4.3 Manifest/cache invalidation

CapabilityCatalog caches declarations. A schema/manifest change must invalidate:
- catalogue hash;
- planner plan;
- execution admission receipt;
- oracle evidence;
- release envelope evidence reference.

Process restart may clear process-local cache, but stale plan/evidence artifacts must also be rejected by digest comparison.

---

## 5. Data privacy and authorization boundaries

- QuantityEvidence should preserve only the minimal source spans needed for verification.
- Avoid long-term raw-question retention by default.
- Guest lessons should not silently create persistent student profiles or evidence histories.
- Authenticated evidence must remain owned by the same student/session under RLS.
- If evidence is embedded in lesson_content, enforce the existing 262,144-byte cap with margin.
- If a separate evidence table/column is later selected, review grants and RLS explicitly.
- No provider API key, raw prompt, unrestricted model output or internal exception text belongs in the public release envelope.
- The frontend receives only stable public error/disclosure codes, not internal stack traces.

---

## 6. Compatibility and migration traps

1. Adding CapabilitySpec fields can affect all 25 engines; keep fields optional and append-only until migration is complete.
2. Legacy manifest rows must map to explicit NOT_DEFINED/NOT_ADMITTED, not guessed schema.
3. Catalogue schema version/hash changes invalidate old planner plans.
4. QuestionRouter and EngineOutputValidator must stop maintaining independent static capability lists only after generated projections are tested.
5. The three shared EngineRegistry tools remain a separate adapter in the first slice.
6. Old lesson records without release envelopes must render as legacy/unknown, never silently verified.
7. Frontend must tolerate old API responses while showing unknown evidence state.
8. Supabase evidence size and column grants must be tested before any migration.
9. No deployment should mix a new API with an old frontend that assumes a release envelope exists, or vice versa.

---

## 7. Severity-ranked blockers

| ID | Severity | Blocker | Why it blocks implementation |
|---|---|---|---|
| B1 | Critical | Canonical QuantityEvidence names/offset semantics unresolved | Parser, API and tests would disagree |
| B2 | Critical | Complete output validation order not implemented | Unsafe learner-visible output can pass |
| B3 | Critical | Independent oracle not implemented/version-bound | No verified release possible |
| B4 | Critical | Explicit subject override can erase deterministic route | Wrong execution path |
| B5 | High | Release state enum names not frozen | API/UI/persistence drift |
| B6 | High | Numeric magnitude/precision scope unresolved | No safe schema bounds or tolerance domain |
| B7 | High | Final lesson numeric/disclosure check absent | Model can contradict release state |
| B8 | High | Evidence persistence/privacy policy unresolved | Auditability and retention unclear |
| B9 | Medium | Request idempotency undefined | Duplicate cost/session writes on retry |
| B10 | Medium | Target Pydantic schema fixture not generated | Runtime schema compatibility unproven |
| B11 | Medium | Output pre-serialization bounds absent | CPU/memory amplification risk |
| B12 | Medium | UI legacy/unknown-state behavior undefined | Backward compatibility risk |

---

## 8. Pre-implementation exit criteria

Do not begin the first implementation batch until:
- [ ] canonical QuantityEvidence fields and offset units are frozen;
- [ ] release state enums are frozen;
- [ ] owner approves D01/D03/D04/D05/D09/D10/D11/D12/D13 or explicitly defers them with safe defaults;
- [ ] exact numeric bounds and decimal semantics are approved;
- [ ] output validation is ordered before numerical verification;
- [ ] independent oracle and evidence tuple are specified;
- [ ] route-selection behavior is specified;
- [ ] post-generation disclosure/numeric claim policy is specified;
- [ ] persistence and guest retention policy is specified;
- [ ] compatibility plan for legacy sessions/API responses is specified;
- [ ] exact source SHAs are refreshed against the implementation branch.

---

## 9. Next batch

Next, consolidate documents 27–39 into one reviewed decision/contract baseline:
- remove duplicate/contradictory terminology;
- establish canonical enum and field-name registry;
- create a single requirements-to-evidence traceability map;
- list every unresolved owner decision with safe interim behavior;
- define the exact approval package required before coding.

No application changes should begin during this consolidation.

**Conclusion:** the first vertical slice has a detailed design, but contract drift and route/output safety gaps remain. The highest priority is to freeze the names and transition semantics, then make the actual runtime enforce them in one narrow, testable path.
