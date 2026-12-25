# 135 — Architecture Consistency Audit, Namespaced Decision Register & Pre-Implementation Gate (Batch 132)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 132 — Cross-document consistency and approval readiness  
**Document ID:** MINDLOOM-ARCH-CONSISTENCY-DECISION-REGISTER-135  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — consistency audit and gate definition  
**Scope:** reconcile canonical source, typed schema, execution, numeric evidence, output, error, telemetry, CI and migration decisions across architecture documents 24–134; namespace decision IDs; define the exact evidence/approval gate before implementation.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The architecture is substantially more internally consistent after the latest corrections, but it is **not implementation-approved**.

### Canonical decisions now aligned

1. **Capability declaration:** CapabilitySpec remains the canonical capability identity/metadata declaration.
2. **Typed schema:** Pydantic v2 input/output model classes referenced by CapabilitySpec are the canonical typed schema source.
3. **Serialized CCM:** CapabilityCatalog serializes the manifest from CapabilitySpec + Pydantic models.
4. **JSON Schema:** JSON Schema 2020-12 is a generated language-neutral projection, not a second editable source of truth.
5. **Numeric evidence:** document 40 QuantityEvidence and document 32 semantic/conversion rule catalogue remain canonical for Physics numeric provenance.
6. **Execution boundary:** GlobalCore and EngineRegistry are authoritative validation/admission boundaries; orchestrator-only validation is insufficient.
7. **Error/release:** document 04 ExecutionResult and document 40 LearnerReleaseEnvelope own status/retry/release semantics; new codes extend them, not replace them.
8. **Rollout:** per-capability report-only → shadow → enforce → canary → production admission; no global 58-capability switch.
9. **Dependency policy:** exact Python 3.12 lock is required; optional scientific groups remain separate and demand-loaded.
10. **No fail-open:** once enforcement is active, schema failure cannot fall back to an untyped handler.

### Important remaining blockers

- 0/58 central typed input schemas and 0/58 central typed output schemas exist in current source.
- Two pilot Pydantic models are not implemented.
- Independent oracle implementations are incomplete.
- CPU/RSS/latency/output/cancellation profiles are unmeasured.
- Exact FastAPI/Pydantic/Starlette dependency lock is absent.
- Raw body cap and strict JSON parser are absent.
- Explicit subject selection currently overrides direct capability proposals.
- Full API route integration tests are not established.
- Owner decisions D01 and multiple quantity/precision/verification decisions remain open.

---

## 1. Architecture source-of-truth map

| Concern | Canonical owner | Generated/derived consumers | Must not become |
|---|---|---|---|
| Capability identity and metadata | CapabilitySpec | CapabilityCatalog, TaskPlanner, GlobalCore, EngineRegistry | second JSON registry |
| Typed input/output schema | Pydantic v2 models referenced by CapabilitySpec | JSON Schema, runtime validators, API route metadata | FieldContract duplicate |
| Numeric source evidence | QuantityEvidence (document 40) | semantic resolver, unit normalizer, capability payload | second quantity receipt |
| Unit/semantic rules | document 32 rule catalogue + code-owned validators | Pydantic/semantic validation and receipts | LLM-generated rule logic |
| Formula/assumption IDs | document 40 | output validation, teaching renderer | free-form duplicate formula vocabulary |
| CCM manifest | CapabilityCatalog serialization | digest, route maps, audit artifact | editable source of field truth |
| Adapter binding | code-owned static adapter registry | GlobalCore/EngineRegistry | arbitrary dynamic import from manifest |
| Runtime admission | Runtime Admission/ExecutionContext | GlobalCore/EngineRegistry | client-supplied validated flag |
| Error/retry | ExecutionResult (document 04) | API-safe response and telemetry | parallel error state machine |
| Learner release | LearnerReleaseEnvelope (document 40) | lesson renderer/persistence | generic `ok=true` claim |
| Shadow telemetry | structured logs/aggregate metrics initially | rollout dashboard | learner progress table |
| Dependency lock | exact Python 3.12 lock | Vercel, Render, CI | unpinned lower-bound production install |

---

## 2. Cross-document correction ledger

| Earlier inconsistency | Canonical resolution | Documents corrected |
|---|---|---|
| JSON Schema proposed as canonical typed source | Pydantic v2 models referenced by CapabilitySpec are canonical; JSON Schema is projection | 121, 132 |
| Hand-authored JSON CCM proposed as source | CapabilityCatalog generates CCM from CapabilitySpec/models | 132 |
| FieldContract/InputContract dataclass sketch | historical exploration; do not add duplicate contract class | 24, 121 |
| Free-form kinematics equations/assumption output | document 40 formula_ids + assumption_id; adapter maps current handler strings | 121, 130 |
| Route repair retry marked never while one bounded repair proposed | one constrained route-repair attempt may be SAFE; no handler retry | 133 |
| Architecture decision IDs collided with domain D01–D26 | new architecture decisions namespaced CCM-Dxx | 121–134 |
| z_score_standardization fields were unknown | source reconciled: values list 2–10,000 finite; fixed population SD; exact output keys | 128, 129 |
| Base conversion output ceiling was overestimated by one digit | exact upper bound corrected to 4,933 decimal digits / 16,384 binary digits | 130, 131 |

The superseded wording remains in the document history only where a correction note explicitly states that it is superseded. The canonical direction is the corrected version.

---

## 3. Capability inventory and reachability facts

### 3.1 Keep counts distinct

- 25 Subject Engines.
- 58 domain capability IDs = 27 direct + 31 shared-helper wrappers.
- 3 shared global tools: safe_arithmetic, symbolic_math, graph_engine.
- 50 inherited retrieval declarations across 25 subjects; these are route declarations, not 50 new deterministic algorithms.

Do not call the total "58 engines" or "108 capabilities".

### 3.2 Current route/validator parity

- Direct: 16 have both QuestionRouter and output-validator name coverage.
- Direct: 6 router-only.
- Direct: 2 validator-only.
- Direct: 3 neither.
- Shared helpers: 0/31 in QuestionRouter and 0/31 in output-validator allowlist.
- Direct handler test references: 55 distinct IDs in the common execution matrix; one_sample_t_test has separate direct test reference.
- Test references do not prove route reachability or independent correctness.

### 3.3 Current explicit-subject issue

Selecting a dedicated subject unconditionally replaces a proposed direct capability with domain_query. The desired policy:
- preserve only if CCM capability ownership matches selected subject and payload is grounded/schema-valid;
- reject cross-subject capability;
- incomplete calculations ask clarification;
- shared tools are independently resolved under their own contract;
- general mode preserves automatic routing.

No behavior change has been implemented.

---

## 4. Decision ID namespace

Two separate decision registers exist:

1. **Domain/quantity decisions:** existing D01–D26, owned by the numeric/kinematics decision register (e.g. D01 physical magnitude bounds, D23 precision/uncertainty semantics).
2. **Architecture/CCM decisions:** namespaced CCM-D23 onward, created in batches 118–131.

Do not reuse bare D23 for both registers.

### 4.1 Architecture decisions — current status

| ID | Decision | Status |
|---|---|---|
| CCM-D23 | JSON Schema 2020-12 is generated projection; Pydantic models are canonical | RESOLVED |
| CCM-D24 | output schema uses explicit success/failure union and no generic Any | PROPOSED |
| CCM-D25 | cross-field invariants use code-owned Pydantic validators/rule IDs | PROPOSED |
| CCM-D26 | shared helper wrappers have per-subject model refs; shared implementation is not cloned | PROPOSED |
| CCM-D27 | error/output validation occurs before learner release | RESOLVED by existing contracts |
| CCM-D28 | report-only CCM is generated from CapabilitySpec/models | PROPOSED |
| CCM-D29 | direct capability proposals must bind to subject and schema | PROPOSED |
| CCM-D30 | same-subject direct capability is preserved after ownership/schema/grounding checks | PROPOSED |
| CCM-D31 | output validator must use schema + domain profile, not name-only allowlist | PROPOSED |
| CCM-D32 | base conversion v2 uses decimal_text string | OWNER APPROVAL REQUIRED |
| CCM-D33 | kinematics output uses formula_ids/assumption_id from document 40 | RESOLVED |
| CCM-D34 | authoritative schema check at GlobalCore and EngineRegistry | PROPOSED |
| CCM-D35 | CCM generated from CapabilitySpec/Pydantic models | RESOLVED |
| CCM-D36 | stale manifest/schema/payload binding is rejected | PROPOSED |
| CCM-D37 | one bounded route repair then clarification | PROPOSED |
| CCM-D38 | repeat authoritative validation rather than signed token for first slice | PROPOSED |
| CCM-D39 | exact FastAPI/Pydantic/Starlette lock | OPEN |
| CCM-D40 | raw body caps derived from API payload contract | OPEN |
| CCM-D41 | ASGI body limiter implementation | OPEN |
| CCM-D42 | one-pass strict JSON parser integration | OPEN |
| CCM-D43 | reject duplicate keys/non-finite numbers on every JSON endpoint | PROPOSED |
| CCM-D44 | unknown API request keys migration policy | OPEN |
| CCM-D45 | RFC 8785/JCS for manifest and payload digests | PROPOSED |
| CCM-D46 | mutable readiness excluded from immutable manifest | PROPOSED |
| CCM-D47 | deployment-immutable schema cache invalidation | PROPOSED |
| CCM-D48 | ASGI byte limiter after compatibility spike | OPEN |
| CCM-D49 | strict parser integration strategy | OPEN |
| CCM-D50 | depth/node/numeric-token limits | OPEN |
| CCM-D51 | canonical serialization implementation | OPEN |
| CCM-D52 | receipt persistence vs structured logs | OPEN |
| CCM-D53 | signed worker envelope only when a real worker boundary exists | DEFERRED |
| CCM-D54 | response byte cap and artifact handling | OPEN |
| CCM-D55 | explicit-subject capability ownership rule | PROPOSED |
| CCM-D56 | incomplete calculation asks clarification | PROPOSED |
| CCM-D57 | direct capability vs shared solver precedence | OPEN |
| CCM-D58 | backward-compatible API response fields | OPEN |
| CCM-D59 | deterministic test rate-limit isolation | OPEN |
| CCM-D60 | owner approval for subject-selection behavior change | REQUIRED |
| CCM-D61 | linear kinematics output v1 model | OWNER APPROVAL REQUIRED |
| CCM-D62 | base conversion output v2 migration | OWNER APPROVAL REQUIRED |
| CCM-D63 | base conversion output digit ceilings | MATHEMATICALLY DERIVED; TEST REQUIRED |
| CCM-D64 | kinematics physical magnitude bounds | OPEN / D01 DEPENDENT |
| CCM-D65 | stable formula/assumption IDs | RESOLVED by document 40 |
| CCM-D66 | adapter digest + manifest canonicalization | OPEN |
| CCM-D67 | owner approval before CCM generation/enforcement | REQUIRED |
| CCM-D68 | CapabilitySpec + Pydantic are canonical source | RESOLVED |
| CCM-D69 | static Pydantic models for first slice | RESOLVED |
| CCM-D70 | pip-tools exact lock strategy | PROPOSED |
| CCM-D71 | requirements.in → generated exact requirements.txt | PROPOSED |
| CCM-D72 | JCS Python/TypeScript implementation library | OPEN |
| CCM-D73 | generated artifact location/commit policy | OPEN |
| CCM-D74 | source and generated artifacts reviewed together | PROPOSED |
| CCM-D75 | optional dependency lock strategy | OPEN |
| CCM-D76 | reuse QuantityEvidence/rule/release vocabulary | RESOLVED |
| CCM-D77 | reuse Physics semantic/unit/formula IDs | RESOLVED |
| CCM-D78 | stable uppercase failure codes + JSON Pointer paths | PROPOSED |
| CCM-D79 | user correction distinct from automatic retry | PROPOSED |
| CCM-D80 | one bounded route-repair attempt, then clarification | PROPOSED |
| CCM-D81 | HTTP errors distinct from internal proposal errors | PROPOSED |
| CCM-D82 | shadow telemetry retention/access | OPEN |
| CCM-D83 | false-reject threshold/sample size | OPEN |
| CCM-D84 | canary cohort/duration | OPEN |
| CCM-D85 | report-only CCM artifact commit vs CI artifact | OPEN |
| CCM-D86 | legacy transition expiry | OPEN |
| CCM-D87 | kill switch for already-running in-process work | OPEN |
| CCM-D88 | base conversion v2 consumer migration window | OPEN |
| CCM-D89 | owner approval record format | OPEN |

The existing domain decisions D01–D26 are not replaced by this register. In particular, D01 physical magnitude bounds and D23 precision/uncertainty remain domain decisions.

---

## 5. Pre-implementation gates

### Gate A — architecture consistency

- [ ] CapabilitySpec + Pydantic models confirmed as canonical.
- [ ] CapabilityCatalog manifest is generated, not hand-authored.
- [ ] No duplicate FieldContract/JSON schema registry.
- [ ] Adapter IDs map through static allowlist.
- [ ] document 40 QuantityEvidence/release envelope reused.
- [ ] formula_ids/assumption_id reused for kinematics.
- [ ] decision IDs namespaced.

### Gate B — source and client compatibility

- [ ] exact current main commit and working branch reconciled;
- [ ] all CapabilitySpec constructor call sites inspected;
- [ ] current frontend request/response consumers inventoried;
- [ ] explicit subject-selection override behavior approved;
- [ ] route matrix covers same-subject, cross-subject, global/shared and general modes;
- [ ] base conversion v2 consumers identified.

### Gate C — typed pilot contracts

- [ ] Pydantic input/output models reviewed;
- [ ] kinematics null-at-zero semantics and formula IDs approved;
- [ ] D01 magnitude envelope resolved or pilot remains not production-admitted;
- [ ] base conversion radix/whitespace/sign policy approved;
- [ ] exact decimal_text migration approved;
- [ ] output ceilings independently checked;
- [ ] stable error codes integrated with existing ExecutionResult.

### Gate D — transport and digest

- [ ] exact dependency lock;
- [ ] ASGI raw body byte cap;
- [ ] strict JSON parser;
- [ ] duplicate key/NaN/Infinity rejection;
- [ ] Pydantic extra/strict policy;
- [ ] JCS cross-language golden vectors;
- [ ] digest propagated through plan, admission, execution and release.

### Gate E — correctness and resource

- [ ] independent oracle fixtures implemented and pass;
- [ ] output schemas validated;
- [ ] dependency target image ready;
- [ ] CPU/RSS/latency/output size measured;
- [ ] cancellation and worker termination proven where required;
- [ ] no test uses the production handler as its own oracle.

### Gate F — rollout and governance

- [ ] shadow telemetry privacy review;
- [ ] retention/access policy approved;
- [ ] per-capability kill switch;
- [ ] rollback bundle tested;
- [ ] no fail-open fallback;
- [ ] owner approval recorded;
- [ ] merge and deploy approvals handled separately.

**Implementation gate result today: BLOCKED.** Multiple required gates remain incomplete. This is not a recommendation to start implementation yet.

---

## 6. What is safe to do next without owner implementation approval

Continue documentation/research:
1. complete exact source/model field parity for pilot Pydantic models;
2. create deterministic expected output fixtures and independent oracle implementations as separate research artifacts (not runtime code);
3. resolve the remaining route/response consumer inventory;
4. inspect current branch diff and document status;
5. produce an implementation task breakdown with files and acceptance criteria;
6. ask for explicit approval before editing runtime code.

Do not:
- create Pydantic classes;
- add dependencies/lock files;
- alter route behavior;
- add telemetry DB tables;
- run production benchmarks;
- merge or deploy.

---

## 7. Exit state

| Area | Status |
|---|---|
| Cross-document canonical source | ALIGNED after corrections |
| Pydantic/JSON Schema direction | ALIGNED |
| Numeric evidence/release contract | ALIGNED |
| Output formula/assumption IDs | ALIGNED |
| Decision ID collision | RESOLVED by CCM namespace |
| 58 capability typed schemas | NOT IMPLEMENTED |
| Pilot models/validators | NOT IMPLEMENTED |
| Raw JSON/body enforcement | ABSENT |
| Dependency lock | ABSENT |
| Independent oracles | INCOMPLETE |
| Resource profiles | UNMEASURED |
| Subject route behavior fix | NOT IMPLEMENTED |
| Production admission | NONE |
| Implementation approval | NOT GRANTED |

**Final status:** IN_RESEARCH / DRAFT. The architecture is more internally consistent, and the pre-implementation gate is explicit. It is not yet approved for code changes or production release.
