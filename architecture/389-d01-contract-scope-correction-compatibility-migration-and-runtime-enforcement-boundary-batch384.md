# D-01 Contract Scope Correction, Legacy-Coercion Migration and Runtime Enforcement Boundary — Batch 384

**Document ID:** MINDLOOM-ARCH-389  
**Research batch:** 384  
**Status:** IN_RESEARCH / DRAFT — architecture and compatibility plan; no code/models/tests changed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 386–388  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result and mandatory scope correction

The 61-identity count in Batch 381–383 covered only:
- 58 custom subject-specific capabilities (27 direct declarations + 31 shared-handler registrations);
- three global EngineRegistry tools.

It omitted two capabilities inherited by every one of the 25 subject engines from SourceGroundedSubjectEngine:
- domain_query;
- knowledge_search.

SourceGroundedSubjectEngine.__init__ declares both capabilities with required_fields=("query",) and binds both to the same _search_knowledge handler. Each subject engine inherits these two declarations. Therefore the complete executable identity scope is:

| Scope | Count | Composition |
|---|---:|---|
| Inherited base subject contracts | 50 | 25 subjects × domain_query + knowledge_search |
| Custom subject contracts | 58 | 27 direct + 31 shared-handler registrations |
| Total subject-scoped contracts | 108 | 50 + 58 |
| Global tools | 3 | safe_arithmetic, symbolic_math, graph_engine |
| **Total contract identities** | **111** | 108 subject-scoped + 3 global |

The complete D-01 coverage target is **111 input model references + 111 output model references = 222 contract-to-model references**. This does not require 222 unique Python classes: the 50 inherited identities can reuse common query input/output model classes if their contracts are proven identical. The same model may be referenced by multiple subject-scoped identities, but each identity must still have its own versioned contract record, owner and verification policy.

The previous 61-count remains a useful subtotal for the 58 custom capabilities plus three global tools, but it is not the complete runtime contract universe. Documents 386 and 387 have been amended with this correction.

## 2. Inherited base contract — exact shared input/output behavior

Source: src/engines/source_grounded_subject_engine.py, current main blob SHA a6217f1daee10fbfa3767d2348fb65d12e329a9f.

### 2.1 Input

Both domain_query and knowledge_search:
- required field: query;
- query must be a string;
- query is stripped;
- empty query rejected;
- maximum length 4,096 characters;
- query must contain at least one searchable token longer than one character;
- additional payload keys are currently ignored by _search_knowledge, though the route contract should forbid undeclared keys.

The 50 identity records can reference one shared query input model if subject context is provided separately by the execution envelope. Query text must remain raw in the request record and normalized separately for matching/audit.

### 2.2 Output

Both capabilities use the same _search_knowledge handler and return:
- ok=true;
- status=evidence_found or no_approved_evidence;
- matches list, max 30 returned;
- citations list, max 30 returned;
- coverage string;
- approved_passage_count;
- matched_passage_count;
- shared_rag_status;
- warning (null when evidence found; explanatory string when no approved evidence);
- verification_scope.

Each match may have:
- id;
- text;
- source object;
- review object;
- retrieval object.

The in-memory retrieval path uses retrieval fields matched_terms, query_terms and coverage. The shared RAG path uses retrieval method and rank. A shared match source can include title, filename, locator, document_sha256 and optional provenance fields. Review data contains status/reviewer/rationale/reviewed_at in the in-memory path; shared RAG records have their own stored review shape.

### 2.3 Evidence semantics

A no_approved_evidence response is currently still ok=true. It must not be interpreted as an answer or proof that no authoritative source exists. It means only that the configured retrieval sources did not return an approved matching passage. The lesson generator must not fill the gap with invented subject facts.

The shared RAG retrieval may return shared_store_unavailable or shared_store_error. Those statuses are surfaced in shared_rag_status while the outer handler may still return ok=true. The output model must preserve this distinction.

### 2.4 Identity and model reuse

For each subject:
- subject_id: canonical subject ID;
- capability_id: domain_query or knowledge_search;
- contract_version: current inherited capability version 1.0;
- input_model_ref: common bounded query model;
- output_model_ref: common evidence retrieval result union;
- policy: subject-specific retrieval scope and evidence disclosure;
- verification: source integrity/reviewer provenance is not factual truth verification.

Although both capabilities currently share one handler and output structure, they remain distinct capability identities because their user-facing intent and router policy differ.

## 3. Runtime enforcement audit

### 3.1 Current execution path

| Layer | Current responsibility | Contract enforcement gap |
|---|---|---|
| FastAPI LessonRequest | validates question, subject and level | does not accept or validate capability payload fields |
| QuestionRouter | LLM proposes route/payload; static required/optional sets; verifies values are grounded in question | only 22 custom subject capability entries are explicitly mapped; no full typed model; no unit/domain validation |
| Capability catalogue | builds declaration manifest and hash | input field types are not declared; subject output schema is not declared; global field types are not declared |
| TaskPlanner | checks declaration manifest, plans only listed candidates | does not validate actual engine payload against a typed model |
| ExecutionOrchestrator plan check | verifies route/plan subject, question, manifest hash and exact capability set | validates plan membership, not payload type/schema |
| GlobalCore.route | validates payload is a dict, resolves subject and calls engine.execute | no typed input validation |
| DemandDrivenSubjectEngine.execute | checks dict, disabled state, declared capability and required key presence; loads handler lazily | no type, extra-field, nullability, unit, bounds or cross-field schema validation |
| EngineRegistry.execute | checks dict and required key presence; invokes shared handler | no typed input validation; only checks returned dict contains ok |
| EngineOutputValidator | checks output shape, finite structure and selected recomputations | separate handwritten capability list; no general output model; only selected domain recomputation |
| Lesson generation/display | consumes execution context and validator display decision | does not independently prove truth; validation receipt has independent_truth_verification=false |

### 3.2 Capability catalogue is a declaration report, not a schema validator

Current subject catalogues emit:
- input_schema.type = object;
- input_schema.required = required_fields;
- input_schema.field_types = not_declared;
- output_schema.type = not_declared;
- execution.resource_profile = unmeasured;
- execution.timeout_policy = not_enforced;
- verification.status = not_assessed_by_catalog.

Global tools emit field names from EngineCapability, not typed input/output models. The manifest hash binds this declaration-only data. It does not currently bind typed schemas, semantic validators, resource budgets or verification policies.

### 3.3 DemandDrivenSubjectEngine

CapabilitySpec currently contains capability_id, description, loader, required_fields and version. execute():
1. validates capability_id text;
2. checks payload is dict;
3. checks disabled/declared state;
4. verifies only that every required field name exists;
5. loads and caches the handler lazily;
6. invokes handler(payload);
7. requires result to be dict with boolean ok;
8. returns an execution envelope.

There is no check for unknown fields, wrong primitive types, non-finite values, units, array size, nested object depth or capability-specific cross-field invariants. A dict with every required key can reach the handler even when its values are malformed.

### 3.4 GlobalCore and EngineRegistry

GlobalCore.route validates that payload is a dict and then delegates to engine.execute. EngineRegistry.execute similarly checks required key presence and handler output has an ok key. Neither layer validates a typed contract.

The two execution systems must share one contract resolver/enforcement interface rather than develop separate input/output schema lists.

### 3.5 QuestionRouter contract map is incomplete

QuestionRouter._ENGINE_CONTRACTS explicitly maps 22 of the 58 custom subject capability identities. The remaining 36 custom identities cannot be selected through this static router contract map, even though their handlers are registered.

The map includes domain_query for all 25 subjects and knowledge_search for 22 subjects. It omits knowledge_search for mathematics, physics and chemistry despite the inherited base engine declaring it for all 25 subjects.

Router payload validation checks:
- required keys subset of payload keys;
- payload keys subset of required + optional keys;
- numeric values appear in the original question;
- text values appear as substrings in the question;
- list/dict values recursively contain grounded values.

This is grounding validation, not type/schema validation. It does not enforce domain-specific units, numerical bounds, cross-field constraints or output contracts.

Critical example — ohms_law:
- QuestionRouter requires all three keys voltage_v/current_a/resistance_ohm.
- Engine execution requires all three keys to be present.
- The handler requires exactly two of those values to be non-null.
- Router grounded() rejects None and bool values.
Therefore the current route cannot supply the required all-keys-present/two-non-null shape. It cannot successfully route this capability without an explicit adapter or versioned contract correction.

### 3.6 OutputValidator parity and enforcement

The output validator has a hand-maintained set of 19 capability IDs: domain_query plus 18 subject-specific IDs. It independently recomputes a narrow subset of deterministic outputs, performs structural checks for other allowlisted IDs, and blocks IDs absent from the set.

Important parity consequences:
- the 31 shared-handler custom capabilities are absent from the output-validator allowlist and would be blocked if they reach this orchestrator path;
- one_sample_t_test, midi_pitch_frequency, Bangla/English text_profile and ohms_law/kepler_orbital_period are among router-exposed IDs not present in the validator allowlist;
- frequency_table and pearson_correlation are validator-listed but not exposed by the router's static contract map;
- knowledge_search is routable for 22 subjects but absent from the output-validator allowlist, so successful results are blocked;
- the allowlist is not a complete output schema. It only gates a small subset and generic safe_structure check.

The validator's safe_arithmetic check recomputes using the same SafeMathExecutor implementation, so it is not an independent implementation. The symbolic_math branch checks the presence of a verification string and solution structure but does not independently substitute each returned root. graph_engine receives structural checks only. Every validation receipt explicitly reports independent_truth_verification=false.

### 3.7 API request boundary

LessonRequest accepts question (1..6,000 chars), subject (enum-like regex), and level (optional enum). It has no direct capability payload model. The LLM-produced engine_payload is created inside QuestionRouter and is not a dedicated Pydantic model at the API boundary.

When the user explicitly selects a subject in the lesson UI, _create_lesson overrides automatic routing with domain_query and payload {query: question}. This path does not select one of the 58 custom calculator capabilities.

### 3.8 Dependency reproducibility

The only dependency manifest found in the repository tree is requirements.txt. It specifies pydantic>=2.9.0 without an exact Pydantic or pydantic-core lock. There is no uv.lock, poetry.lock, Pipfile.lock or pyproject.toml in the inspected tree. Schema generation and strict-validation behavior therefore cannot be considered reproducible until a tested dependency pair is locked.

## 4. Compatibility migration model

Typed schemas must not silently change current handler behavior. The existing source behavior is Contract V0 (legacy behavior). New typed schemas should be introduced as an explicit versioned contract, with a compatibility adapter where approved.

### 4.1 Per-field compatibility classification

| Class | Meaning | Example | Migration rule |
|---|---|---|---|
| C0_NATIVE_STRICT | handler already accepts only native expected type | shared _number int/float, bool rejected | use strict field validation |
| C1_NUMERIC_COERCION | handler calls float() and accepts numeric strings | several direct scientific handlers | preserve via explicit adapter or change only in new contract version |
| C2_STRING_COERCION | handler calls str() before parsing | chemistry reaction/equilibrium, ICT base conversion, safe arithmetic wrapper | define exactly which legacy types are retained; no arbitrary object coercion |
| C3_NORMALIZED_TEXT | handler strips/case-normalizes input | query, dates, color codes, test alternatives | retain raw value and store normalized value separately |
| C4_DEFAULTED | omitted field receives a code default | projectile gravity/height, work angle, MIDI tuning, finance period, Likert bounds, voter invalid count | preserve omitted-vs-explicit-null distinction; disclose effective default |
| C5_NULLABLE | explicit null has domain meaning | Ohm's law known-value slots, optional output fields | field must be typed nullable; required-key presence remains independent |
| C6_BRANCH_CONDITIONAL | field requirements depend on discriminator | probability_distribution, hypothesis_test | use discriminated union; validate before handler |
| C7_LEGACY_UNBOUNDED_EXTRA | handler currently ignores or tolerates unknown fields | _search_knowledge and some direct handlers | new public contract should forbid unknown fields; compatibility adapter must explicitly decide whether to drop or reject extras |
| C8_UNSAFE_OR_AMBIGUOUS | coercion/behavior cannot be safely preserved | parser/evaluator input, chemistry equilibrium composition | block until explicit safe contract exists |

A field cannot be classified merely from its annotation or name. Use the actual handler payload read and runtime branch. Bool must never be accepted as a measurement simply because Python bool subclasses int.

### 4.2 Versioning

Recommended contract identity:
(scope, subject_id|null, capability_id, contract_version).

- V0: existing handler semantics; frozen as source evidence, not promoted as a public schema.
- V1: typed model with explicit coercion/null/default semantics and semantic validator; rollout begins in shadow mode.
- V2: intentional breaking correction where V1 must remove unsafe coercion, normalize inconsistent output or change field names.
- Each version has a distinct schema digest and compatibility decision.
- Do not change an existing capability version string merely because a model class was added; version changes require a compatibility/release decision.

### 4.3 Rollout sequence

1. **Baseline freeze:** record current source commit, exact handler outputs and current router/client behavior.
2. **Model shadow validation:** validate copies of existing payloads without changing execution; record only safe aggregate error codes and field paths.
3. **Compatibility adapter:** where V0 behavior is intentionally retained, normalize only the exact approved legacy cases into V1 input; do not coerce arbitrary values.
4. **Mismatch report:** compare V0 handler acceptance with V1 model acceptance; every difference must have an owner decision.
5. **Canary enforcement:** enable V1 enforcement for a small allowlisted set with deterministic low-risk contracts; no blocked/high-risk chemistry or professional-domain outputs.
6. **Expand by capability:** each identity must pass input, semantic, output, resource and verification gates before activation.
7. **Deprecate V0:** only after measured client compatibility and a published deprecation window.
8. **Rollback:** per-contract enforcement switch returns to the last reviewed compatibility policy; it must not bypass authorization, resource admission or safety blockers.

Never log raw learner text, numeric payloads, health/psychology content or secrets as validation telemetry. Aggregate by contract/version/error_code and redact values.

## 5. Required enforcement pipeline

The target execution sequence is:

1. Transport byte and content-type gate.
2. Strict JSON parsing: reject duplicate object keys, NaN/Infinity constants, invalid encodings and excessive nesting/size.
3. Outer API request validation.
4. LLM route output parsing and JSON-shape validation.
5. Subject/capability identity resolution against one immutable catalogue snapshot.
6. Input model validation with explicit version and strictness/coercion mode.
7. Domain semantic validation (units, formulas, constraints, branch requirements).
8. Policy authorization and learner-data restrictions.
9. Runtime admission (CPU, memory, timeout, concurrency, cancellation and output budget).
10. Handler execution with only the validated normalized payload.
11. Output model validation against the same contract version.
12. Independent verification/oracle policy.
13. Display policy and safe error mapping.
14. Audit receipt with source/schema/policy digests and decision trace.

No handler may execute before steps 1–9 pass. Output is not displayable until steps 11–13 complete.

### 5.1 Duplicate JSON keys and non-finite constants

Python's standard json decoder accepts repeated names and keeps only the last value by default; it also accepts NaN/Infinity extensions by default. The JSON documentation describes object_pairs_hook and parse_constant as the controls for custom duplicate-key and non-finite handling. [1]

Pydantic receives already-decoded Python objects in many FastAPI paths; it cannot recover a duplicate key that the transport parser discarded. Therefore duplicate-key rejection and strict JSON-number parsing must happen before the payload becomes a dict. This is a transport requirement, not a Pydantic field validator.

### 5.2 Pydantic strict mode is not a complete migration policy

Pydantic strict mode reduces coercion, but strict behavior differs between Python and JSON validation paths for some types. Its documentation also warns that enabling strict mode on an existing application can cause previously coerced inputs to fail, and recommends observing failures during rollout. [2]

Therefore:
- decide whether route payloads are validated as Python objects or raw JSON;
- test both paths separately where both exist;
- do not enable global strict mode as a blind switch;
- explicitly define field-level coercion only where compatibility is approved;
- keep bool-vs-number rejection explicit for all measurements;
- test model validators and semantic validators separately.

### 5.3 Schema projection

Pydantic can generate JSON Schema Draft 2020-12 and supports separate validation and serialization modes. The generated schema is a projection of model behavior, not a replacement for domain semantic validators. [3]

Every contract release must freeze:
- Pydantic version and pydantic-core version;
- input/output model symbol and contract version;
- validation-mode schema digest;
- serialization-mode schema digest;
- dialect URI;
- external schema validator version;
- golden-vector result;
- compatibility adapter version.

## 6. Output normalization and versioned unions

Do not force inconsistent existing outputs into a false single shape. Use explicit unions in V1 or normalize in a later versioned handler change.

| Output family | Current variants | V1 contract treatment |
|---|---|---|
| Chemistry reaction_balance | ChemPy result vs internal SymPy fallback; key sets differ | backend-discriminated output union; normalize only after a separately approved version change |
| English text_profile | spaCy model result vs standard-library fallback | engine_mode discriminator and model/version provenance |
| Statistics probability_distribution | moments, interval, scalar result, vector result, failure | operation-discriminated output union; nullable non-finite numeric values explicit |
| Statistics hypothesis_test | 12 statistic names, optional df/CI | test-discriminated output union |
| Python static analysis | syntax-error result with ok=true vs parser/resource failure with ok=false | syntax_validity union distinct from execution status |
| Knowledge retrieval | evidence_found vs no_approved_evidence; shared store unavailable/error metadata | status-discriminated result; no_evidence never treated as factual answer |
| Graph lesson | successful staged steps vs empty steps on parser/graph failure | typed step/state model plus stable failure; security blocker remains independent |
| Shared cross-discipline handlers | common {ok:false,error} text truncated to 120 chars | stable error_code mapping and bounded safe message; do not expose raw exception text |

Output validation must happen for all 111 identities. A successful handler result with an unknown output key, wrong field type, missing required field, non-finite value or excessive structure must not be passed to lesson generation.

## 7. Release gates

| Gate | Required proof |
|---|---|
| CMP01 | 111/111 contract identities enumerated: 50 inherited + 58 custom + 3 global |
| CMP02 | 111/111 input model references resolved |
| CMP03 | 111/111 output model references resolved |
| CMP04 | model reuse is explicit and identical-schema proof exists for every shared model reference |
| CMP05 | V0 acceptance/coercion matrix exists for every input field |
| CMP06 | V1 strictness, nullability, optionality and defaults are explicit |
| CMP07 | duplicate JSON keys and non-finite constants rejected before model validation |
| CMP08 | route payload validated before TaskPlanner/ExecutionOrchestrator dispatch |
| CMP09 | handler execution cannot bypass input/semantic/policy/admission validation |
| CMP10 | output model validated before OutputValidator/display |
| CMP11 | output union covers every observed success/failure branch |
| CMP12 | router static map is derived from the same catalogue/model registry, not a separate handwritten list |
| CMP13 | output-validator parity covers all 111 identities or each excluded identity is explicitly blocked from execution |
| CMP14 | Pydantic and pydantic-core are locked and reproducible |
| CMP15 | shadow validation proves compatibility and records approved differences |
| CMP16 | no blocked capability is enabled merely because its schema validates |
| CMP17 | resource/timeout/output-byte policy is enforced independently of schema validity |
| CMP18 | rollback preserves authorization, safety and resource admission controls |

## 8. Immediate source-derived blockers

| ID | Severity | Finding | Decision required |
|---|---|---|---|
| D01-384-01 | BLOCKER | D-01 scope omitted 50 inherited base identities in prior 61-count | amend coverage to 111 identities |
| D01-384-02 | BLOCKER | no typed input/output validation before handler execution | approve one shared enforcement boundary |
| D01-384-03 | BLOCKER | 36 of 58 custom subject capability identities are absent from QuestionRouter's static map | replace static map with catalogue-bound contracts after audit |
| D01-384-04 | BLOCKER | 31 shared-handler capabilities are absent from OutputValidator allowlist | define output contracts or keep them non-executable through orchestrator |
| D01-384-05 | BLOCKER | inherited knowledge_search is declared for 25 subjects but router maps it for 22 and validator maps it for none | reconcile route and output policy |
| D01-384-06 | BLOCKER | ohms_law cannot satisfy all-key-presence plus exactly-two-non-null while router rejects None | explicit payload adapter/model policy |
| D01-384-07 | HIGH | output validator allowlist differs from router map | derive both from a single contract registry |
| D01-384-08 | HIGH | no exact dependency lock for Pydantic/pydantic-core | lock and test versions before schema freeze |
| D01-384-09 | HIGH | V0 coercion behavior differs substantially across handlers | compatibility decision per field |
| D01-384-10 | HIGH | output validation currently checks only successful handler outputs and is not a complete typed schema | validate both success/failure output unions |
| D01-384-11 | HIGH | knowledge retrieval no-evidence response is ok=true | display policy must inspect status, not ok alone |
| D01-384-12 | HIGH | model-generated route payload has no Pydantic contract at API boundary | validate route payload before plan/dispatch |

## 9. Research references

1. Python JSON documentation: duplicate object names keep only the last value by default; parse_constant and object_pairs_hook can customize non-finite and duplicate handling: https://docs.python.org/3/library/json.html
2. Pydantic strict mode: strictness reduces coercion but differs for Python vs JSON inputs; the documentation warns of breaking existing coercions and suggests observing failures during rollout: https://docs.pydantic.dev/latest/concepts/strict_mode/
3. Pydantic JSON Schema: Draft 2020-12 support, model_json_schema/TypeAdapter.json_schema and validation/serialization modes: https://docs.pydantic.dev/latest/concepts/json_schema/

## 10. Status and next batch

D-01 remains PENDING owner approval. The complete contract universe is corrected to 111 identities, not 61. Current execution validates required-key presence and selected output structure/recomputations, but does not enforce complete typed input/output models. The migration plan requires shadow validation and explicit compatibility policy before enforcement. No source code, models, schemas, fixtures, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 385 — D-01 Full 111-Identity Contract Inventory, Shared-Model Reuse Proof and Router/Validator Parity Closure Plan.**

- Build a source-backed 111-row contract identity register, including the 50 inherited base contracts.
- Define exact shared model reuse boundaries without conflating distinct subject policy.
- Reconcile all router and output-validator IDs against the complete registry.
- Define a single contract registry snapshot and digest to replace duplicate static lists.
- Documentation-only; no code, model or test changes.
