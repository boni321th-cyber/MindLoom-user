# 42 — Linear Kinematics Owner Approval Brief & Controlled Implementation Gate

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Owner Decision and Implementation Authorization Package  
**Document ID:** MINDLOOM-KINEMATICS-APPROVAL-042  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — prepared for owner review; no decision or implementation authorization recorded  
**Parent documents:** 00–41  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Purpose:** present the smallest complete decision package required to move physics:linear_kinematics from architecture research into a controlled, reversible implementation.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Recommendation

Approve a **single-capability, documentation-frozen, implementation-only first slice** after the owner decisions below are resolved.

Do not:
- implement all 25 engines;
- change the generic Subject Engine contract for every capability;
- install a new unit library;
- create a worker fleet;
- alter lesson UI globally;
- change database schema unless the small evidence object cannot fit safely in the existing lesson_content JSONB;
- merge or deploy as part of implementation approval.

The first implementation should reuse the existing PhysicsEngine handler, existing Pydantic v2 dependency, current lesson pipeline and current persistence model where safe. All new behavior must be capability-scoped and feature-gated.

---

## 1. Owner decisions required

### D01 — Educational numeric scope

**Recommendation:** school-level first-slice profile with explicit maximum absolute velocity, acceleration and elapsed time; maximum significant digits/exponent; and a minimum positive time where numerical stability is supported.

**Why approval is required:** the accepted input domain changes both the educational meaning and numerical safety envelope.

**Must not happen:** choose arbitrary caps from convenience or infer production limits from one successful test.

**Evidence after decision:** exact boundary fixtures, just-outside-boundary rejection, overflow/underflow tests and target runtime measurements.

### D03 — Decimal input semantics

**Recommendation:** preserve the original decimal lexeme in QuantityEvidence; perform approved exact-rational normalization; convert to the handler's numeric type once.

**Why approval is required:** determines whether the system promises decimal-intent preservation or only correctness relative to parsed binary floats.

**Must not happen:** silently lose the original decimal token and later claim exact decimal semantics.

### D04 — Unit scope

**Recommendation:** approve the small rational table proposed in doc 32:
- velocity: m/s, km/h, cm/s;
- acceleration: m/s², cm/s²;
- time: seconds, minutes, hours.

Defer mph and uncommon units. Do not add Pint for this slice.

**Safe interim behavior:** if the conversion table is not approved, accept canonical SI only and ask for clarification on non-SI units.

### D05/D06 — Sign convention and semantic aliases

**Recommendation:**
- preserve explicit signed numeric values;
- only infer deceleration direction when the one-dimensional axis convention is established;
- never infer sign from "deceleration" alone;
- accept constant velocity as zero acceleration only when fixed direction is established;
- reject constant speed as a zero-acceleration shortcut;
- accept English "from rest" only after Physics review;
- accept Bangla semantic aliases only after Bangla reviewer approval.

**Safe interim behavior:** explicit numeric inputs only; ambiguous semantic phrases trigger clarification.

### D09 — Signed zero

**Recommendation:** preserve the original sign in evidence; normalize ordinary display to zero unless the sign is pedagogically meaningful.

### D10 — Independent oracle policy

**Recommendation:** always run the complete Fraction/Decimal fixed and metamorphic corpus in CI; add a per-request independent exact check if target runtime overhead is measured acceptable.

**Safe interim behavior:** no VERIFIED_WITHIN_SCOPE state until a current oracle tuple passes. Provisional display requires separate approval.

### D11 — Provisional display

**Recommendation:** permit provisional computation only when typed input, complete output schema and internal checks pass, with a server-enforced learner disclosure.

**Required disclosure:** the calculation passed internal checks but has not yet passed an independent oracle.

**Safe interim behavior:** block numerical result display until this policy is approved and the post-generation disclosure check exists.

### D12 — Guest evidence retention

**Recommendation:** do not persist raw guest questions, quantities or evidence by default. Use privacy-safe aggregate operational metrics only if approved.

### D13 — Persistence failure

**Recommendation:** for a provisional lesson, allow display only if the API explicitly returns saved=false and persistence_state=failed; never claim auditability. A lesson marked verified should require its evidence reference to be durably stored if the product adopts auditable verified history.

---

## 2. Engineering rules that do not require product preference

These are mandatory:
- reject booleans, strings, null and non-finite values at typed input boundary;
- reject unknown fields;
- never invent missing values;
- preserve source spans and quantity/unit/field relationships;
- deterministic unit conversion only;
- no wrong-dimension or unapproved sign inference;
- full output validation before numerical checks;
- verify average velocity, echoed inputs, equations and assumption;
- independent oracle distinct from production handler;
- server owns release state;
- LLM cannot promote a result;
- frontend cannot infer verification from HTTP success;
- stale evidence cannot be reused;
- blocked output is not shown as an accepted calculation;
- saved=true only after successful persistence;
- compatible deterministic capability cannot be erased by explicit subject selection.

---

## 3. Implementation scope after approval

### Slice A — Route preservation and quantity evidence
Files:
- src/engines/question_router.py
- api/index.py
- new QuantityEvidence/normalization module
- tests/test_question_router.py
- tests/test_api_lesson_linear_kinematics.py

Acceptance:
- explicit Physics subject preserves a compatible linear_kinematics route;
- wrong subject/capability rejected;
- all fields link to source spans and units;
- ambiguous/wrong units/signs trigger clarification;
- no invented values.

### Slice B — Typed schemas and complete output validation
Files:
- src/engines/demand_driven_subject_engine.py (only if additive extension is required);
- src/engines/physics_engine.py;
- src/engines/capability_catalog.py;
- src/engines/output_validator.py;
- tests/test_output_validator.py;
- generated schema fixtures.

Acceptance:
- legacy constructors/manifests remain compatible;
- only Physics linear_kinematics receives the first typed models;
- entire output is validated before numeric checks;
- every returned field is checked;
- no generic safe-structure bypass.

### Slice C — Independent oracle and numerical tests
Files:
- new independent oracle module;
- tests/test_linear_kinematics_oracle.py;
- targeted test updates.

Acceptance:
- Fraction/Decimal oracle;
- reviewed error envelope;
- exact fixtures and metamorphic properties;
- boundary/underflow/overflow/cancellation cases;
- evidence bound to handler/schema/tolerance/corpus/runtime digests.

### Slice D — Lesson release and API/UI
Files:
- src/ai_engine.py;
- api/index.py;
- app/page.tsx;
- tests/test_engine_lesson_context.py;
- new lesson-release/API tests;
- app/tests/e2e/lesson-evidence-status.spec.ts.

Acceptance:
- neutral prompt header;
- disclosure depends on oracle state, not only legacy needs_review;
- post-generation numeric/disclosure validation;
- API returns canonical release envelope;
- UI visibly distinguishes verified/provisional/AI-only/blocked;
- no private _model/provider metadata leaks.

### Slice E — Persistence and idempotency
Files:
- api/index.py;
- optionally a Supabase migration after schema review;
- persistence/RLS tests.

Acceptance:
- compact evidence reference stored with lesson;
- JSONB size limit respected;
- old sessions remain readable;
- RLS ownership unchanged;
- duplicate authenticated retries do not create duplicate records after idempotency is implemented;
- guest retention matches approved privacy policy.

---

## 4. Shared-code risk controls

The first slice touches high-blast-radius files. Required controls:
- feature flag for Physics/linear_kinematics route;
- feature flag for release envelope display;
- optional evidence object for legacy sessions;
- backward-compatible API response;
- tests for all 24 other engines to ensure no behavior change;
- no changes to their capability declarations;
- no broad static-list cleanup in the same patch;
- no database migration bundled with core runtime logic unless explicitly required.

---

## 5. Test and evidence plan

Required test layers:
1. Unit: parser, rational conversion, Pydantic models, handler, oracle, output validator.
2. Contract: schema fixtures, manifest hash, legacy constructor/manifest compatibility.
3. Integration: router → planner → admission → handler → output validator → oracle.
4. API: subject selection, release envelope, no-engine fallback, persistence.
5. Frontend E2E: release status visibility, accessibility, playback/seek persistence.
6. Security/privacy: wrong user evidence access, output amplification, model metadata stripping, idempotency replay.
7. Runtime: target Python/Pydantic version, latency/CPU/RSS, output bytes and concurrency.

No test count alone constitutes acceptance. Every evidence report includes exact commit, environment, corpus and schema digests. No test is considered passed until executed.

---

## 6. Rollback plan

- Disable the Physics deterministic route flag.
- Restore existing domain_query/general explanation fallback.
- Keep old lesson response shape readable.
- Treat missing release envelope as legacy/unknown, never verified.
- Keep evidence object optional for old sessions.
- Do not delete lesson content during rollback.
- If a migration is later approved, rehearse rollback and data compatibility separately.
- Keep oracle and test artifacts for diagnosis.

Rollback must not change the other 24 Subject Engines.

---

## 7. Three separate approvals

These approvals are independent and must not be bundled:

1. **Implementation approval:** permission to edit the scoped code/tests and create the feature-gated vertical slice.
2. **Merge approval:** permission to merge the reviewed implementation branch/PR.
3. **Deployment approval:** permission to deploy the exact approved commit to the target environment.

Approval for implementation does not imply approval to merge or deploy.

---

## 8. Current status

- Architecture research: extensive, but still DRAFT.
- Canonical contract proposal: documented in architecture/40.
- Adversarial acceptance plan: documented in architecture/41.
- Owner decisions: not recorded.
- Application code changes: none.
- Test changes or runs: none.
- Dependency changes: none.
- Database changes: none.
- Merge: none.
- Deployment: none.

**No implementation has been started.**

---

## 9. What remains before the first code change

The immediate blocker is not another large architecture redesign. It is owner/domain approval of the finite decisions in section 1, followed by a source-SHA refresh and an explicitly approved implementation batch.

Until then, further work should remain limited to research, consistency checks, test design and documentation. The architecture must not silently convert draft recommendations into implemented policy.

**Conclusion:** the first vertical slice is now scoped, traceable, adversarially testable and rollback-aware. It is ready for owner decision review, not yet ready for coding, merge or deployment.


## Supplemental persistence/RLS evidence

A separate source audit is available at [Session Schema, RLS & Idempotency Appendix](appendix-session-schema-rls-idempotency-audit.md). It confirms the repository's column-level grants and owner-scoped INSERT/UPDATE policies, but also establishes that the original table definitions and complete SELECT policy are absent from the committed migration set. Live Supabase schema/policy introspection is required before any idempotency migration.

Canonical identity correction: document 40 reserves request_id for server-generated correlation. Any retry deduplication must use a separate optional client idempotency_key with owner-approved scope/TTL and request fingerprint. Do not reuse request_id as the idempotency key.


### Live Supabase evidence required before persistence migration

The read-only query pack is in [Session Schema, RLS & Idempotency Appendix](appendix-session-schema-rls-idempotency-audit.md), sections 12–13. It captures columns, constraints, indexes, RLS state, policies, table/column grants, effective privileges, triggers and migration history. The PostgREST narrow-projection test must run in staging with a real authenticated test user's JWT.

No SQL migration should be authored against guessed table definitions or policies. The repository migration set does not contain the original learning_sessions/activity_events CREATE TABLE statements, and the live SELECT policy is not fully established by committed migrations.


## 10. Supplemental approval requirements — payload and persistence

The additional source audit in architecture/47 adds these requirements to any implementation approval:

- Raw request byte limits must be enforced before expensive JSON/Pydantic parsing; verify the resolved FastAPI/Starlette version and chunked-body behavior first.
- Candidate limits (64 KiB lesson body, 16 MiB voice body, 200 KiB persisted lesson, 8 KiB evidence summary) are proposals only; measure Bengali/English p50/p95/p99/max before freezing.
- Prompt and lesson normalizer sequence limits must share one canonical constant/schema.
- Every lesson output field must have explicit string/list/object/byte bounds.
- Exact serialized lesson_content bytes must be measured before Supabase insert; respect the 262,144-byte hard JSONB cap with margin.
- Activity-event telemetry failure must not turn a confirmed session save into a 5xx learner failure.
- Session persistence status and activity event status must be separate.
- Retry uses a client idempotency_key; server request_id remains a correlation identifier.
- Supabase insert response must be narrow and must not echo full lesson_content.
- Provider/model metadata must be removed from public and persisted lesson payloads.
- Guest response must explicitly say not_requested_guest and must not create student-linked persistence.

These are implementation acceptance requirements; no corresponding code/database change is authorized by this addendum.


### Supplemental framework version gate

FastAPI's official release notes identify native configurable request-body size limits as introduced in 0.164.0. MindLoom currently declares fastapi>=0.115.0, which does not guarantee this feature. Before implementation, capture exact CI/Render versions and verify actual app/route enforcement, including chunked requests. If the resolved version is below the feature version or enforcement fails, use a separately tested ASGI/ingress body counter. Do not assume a Starlette option is enforced by an older FastAPI wrapper.
