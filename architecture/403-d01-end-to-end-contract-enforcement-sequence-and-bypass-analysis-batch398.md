# D-01 End-to-End Contract Enforcement Placement, Request/Response Sequence and Bypass Analysis — Batch 398

**Document ID:** MINDLOOM-ARCH-403  
**Research batch:** 398  
**Status:** IN_RESEARCH / DRAFT — end-to-end enforcement and bypass audit; no middleware/models changed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 389–402  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The main lesson API does use QuestionRouter → TaskPlanner → ExecutionOrchestrator → GlobalCore/EngineRegistry → OutputValidator. However, the current gates validate route grounding, plan membership, required-key presence and selected output structures. They do not enforce typed input/output contracts for all 111 identities.

Additional findings:
- explicit UI subject selection overwrites the automatically selected custom capability with domain_query and a query-only payload;
- when no matching capability is planned, the API deliberately replaces the execution result with handled_by_global_ai_engine and still generates a lesson;
- format_engine_context passes results when validation.display_allowed is true; it does not independently require a verification receipt or assurance level;
- the main lesson path uses local notes and lexical quote/number/word checks, not the ClaimEvidenceAuditor, EvidenceVerifier or TrustedSourceRetriever modules;
- _NOTES_REQUIRED is declared in AIEngine but appears only at its declaration; it is not enforced by generate_lesson;
- AIEngine.generate_lesson can generate factual lessons without a local reference and marks the output _grounded=false;
- API import of AIEngine causes a top-level import of graph_spec, which imports NumPy and SymPy. This corrects Batch 388's earlier statement that graph_spec remained behind handler execution.

## 2. Confirmed /api/lesson request sequence

| Step | Source | Current behavior | Contract gap |
|---|---|---|---|
| 1 | FastAPI LessonRequest | question 1..6,000 chars; subject pattern; optional level | only outer request model; no capability payload model |
| 2 | create_lesson | guest or authenticated session; invalid supplied token does not silently become guest | authentication is separate from capability authorization |
| 3 | rate limiter | guest IP or user bucket; Supabase-backed counter | rate limit does not replace per-capability admission budget |
| 4 | _create_lesson | constructs AIEngine and calls QuestionRouter.understand(question) | route output is model-produced dict, not a typed registry contract |
| 5 | UI subject override | if subject != general, sets route subject and overwrites engine_capability=domain_query with payload {query: question} | custom capability selected by QuestionRouter is discarded for explicitly selected subjects |
| 6 | TaskPlanner.plan | builds plan against capability catalogue/manifest hash | no typed input model or semantic validator |
| 7 | ExecutionOrchestrator.execute | validates plan binding and executes planned candidates | same manifest hash is not a typed schema/verification receipt |
| 8 | GlobalCore.route | resolves subject engine and calls engine.execute | direct route method has no independent typed schema/policy gate |
| 9 | DemandDrivenSubjectEngine.execute | dict, disabled, declared capability and required key presence checks; lazy handler load | no strict field types, units, nullability, unknown-field, bounds or cross-field schema |
| 10 | EngineRegistry.execute | global handler required-key check and dict/ok presence | bool(result.ok) coercion can reinterpret non-boolean values |
| 11 | OutputValidator | validates successful outputs only; separate handwritten allowlist; structural checks and selected recomputations | no complete typed output model; error outputs bypass this validation stage |
| 12 | format_engine_context | accepts execution items with ok=true and validation.display_allowed=true; serializes up to three executions and 6,000 characters | does not require independent verification, evidence provenance or a typed display decision |
| 13 | AIEngine.generate_lesson | LLM generates teacher-style lesson; optional local reference notes; computation context included as structured data | no contract-bound evidence receipt or universal claim-level verification |
| 14 | AIEngine._normalize | custom step/sequence validation, graph expression sanitizer, board-write sequence equality | no Pydantic lesson output model; say/title/source lengths not uniformly bounded |
| 15 | AIEngine._verify_grounded | only when local reference exists; exact quote substring, 4+ digit number check and board-word overlap | lexical support only, not semantic entailment or factual truth |
| 16 | API response/persistence | returns route, plan, engine_execution and lesson; signed-in path persists lesson | output/display provenance not fully bound to registry/verification receipt |

The main API route is the only inspected HTTP path that executes subject/global capabilities. Voice, progress, assessment and admin endpoints are separate workflows.

## 3. Explicit subject-selection behavior

In _create_lesson:
- QuestionRouter first selects a subject/capability from the question.
- If the caller supplied a non-general subject, the API overwrites the selected subject.
- For any supported subject, the API sets capability to domain_query and payload to {query: question}.
- It does not preserve the custom capability or structured payload chosen by QuestionRouter.

This is a subject-selection override, not a capability-selection control. It means a learner who explicitly selects Mathematics and asks for a specific calculation may be routed to domain_query instead of linear_equation or another calculator. The lesson model may still attempt to solve the calculation from general model knowledge, but no custom engine computation is supplied.

Required V1 behavior:
- subject selection constrains subject_id only;
- capability selection remains a separate policy decision;
- structured-input-only capabilities require an explicit payload/form;
- if the user selected a subject but the task requires a blocked/unavailable capability, do not silently replace it with domain_query and claim a calculation was performed;
- the UI and API must distinguish subject selection from capability selection.

## 4. No-matching-capability fallback

Current API behavior:
- if ExecutionOrchestrator returns no_matching_capability, _create_lesson replaces it with ok=true/status=handled_by_global_ai_engine and an empty executions list;
- it then calls AIEngine.generate_lesson with no computation context.

This is a legitimate general-teaching fallback for some explain/translate/summarize requests. It is unsafe as an implicit fallback for a request whose intent requires a deterministic calculation, proof, safety-critical check or structured capability.

Required fallback policy:

| Request intent | No matching/blocked capability behavior |
|---|---|
| explain/conceptual overview | general AI lesson may proceed, clearly labelled unverified if no approved source |
| translate | general AI may translate provided text; preserve source text and avoid factual additions |
| summarize | summarize only supplied material; no invented facts |
| calculate/solve | do not silently produce a final computed answer using general model memory when a required engine is unavailable; explain limitation or request structured data |
| prove | do not claim proof completion if the formal verifier/capability is unavailable; may explain proof strategy |
| engineering/chemistry/health/law high-risk task | fail closed or provide explicitly bounded general education; no professional decision/output |
| blocked security-sensitive capability | do not fall back to an alternate unsafe parser or generic model execution |

The API should retain a distinct no-capability result rather than replacing it with an indistinguishable successful engine execution object.

## 5. Existing evidence and response-validation modules

### 5.1 response_contract.py

This module validates general-purpose response blocks:
- 1..30 blocks;
- 12,000 characters per content block;
- 30,000 total characters;
- table up to 12 headers and 300 cells;
- list blocks up to 30 items;
- supported block types paragraph, heading, math, table, code, bullet_list, numbered_list and warning.

It returns the statement: AI-generated; no independent factual verification is claimed.

It is called by AIEngine.generate_response, not by the main generate_lesson step/sequence path. No corresponding /api/response endpoint was found in the inspected API routes. It is not the output model for the 111 capability identities.

### 5.2 ClaimEvidenceAuditor

The module:
- accepts generated claims and sources;
- allowlists en.wikipedia.org and bn.wikipedia.org;
- checks HTTPS host and SHA-256 of source content;
- calculates lexical token overlap and missing numeric values;
- labels text_overlap_candidate or not_sufficiently_supported_by_retrieved_text;
- explicitly sets independent_truth_verification=false.

It does not prove entailment, context, causality or factual truth. It is not imported by api/index.py or src/ai_engine.py in the inspected main lesson path.

### 5.3 EvidenceVerifier

The module:
- checks Wikipedia host allowlist, content hash and age_days;
- calculates lexical overlap for supplied claims;
- returns integrity_passed and freshness status;
- explicitly warns that lexical overlap and source integrity do not establish factual truth.

It is not imported by the inspected main lesson API path. Its current freshness check uses caller-supplied age_days; it does not independently retrieve a source revision.

### 5.4 TrustedSourceRetriever

The module:
- performs live Wikipedia API retrieval only;
- chooses bn/en host;
- limits query to 240 chars and extracts to 7,000 chars;
- fetches up to three sources;
- applies an 8-second timeout and 1 MB response cap;
- records revision timestamp, age, publisher/license and SHA-256.

It is not called by _create_lesson or AIEngine.generate_lesson in the inspected API path. Its presence in the repository is not evidence that lesson generation is source-grounded.

### 5.5 Actual lesson grounding

AIEngine.generate_lesson:
- loads local notes through load_reference when no reference is passed;
- local notes are read from knowledge/<subject> or MINDLOOM_KNOWLEDGE_DIR;
- prompt text explicitly says teacher-review status is not guaranteed;
- when reference exists, _verify_grounded checks quote substring, numbers of at least four digits and a board-word overlap threshold;
- this is lexical consistency, not semantic entailment;
- accepted lesson records _source_supported=bool(reference) and _grounded=false;
- when no reference exists, factual lesson generation continues.

_NOTES_REQUIRED contains history, geography and biology, but in the inspected ai_engine.py it appears only at its declaration and is not enforced in generate_lesson.

This behavior is explicit in source comments: local-note support is not independent teacher verification. The D-01 display policy must preserve that distinction.

## 6. Additional import-boundary correction to Batch 388

Source evidence:
- api/index.py imports AIEngine at module load.
- src/ai_engine.py imports src.engines.graph_spec._clean at module load inside a try/except.
- src/engines/graph_spec.py imports NumPy and SymPy at module load.

Therefore importing the API may import NumPy and SymPy before a graph capability is invoked. The prior Batch 388 statement that graph_spec remains behind handler execution was incomplete.

Required correction:
- move graph expression sanitization into a lightweight, dependency-free parser module, or lazy-import the graph module only when a graph step is validated;
- do not import graph_spec merely to validate ordinary lesson JSON;
- verify cold API import with sys.modules and import-time profiling;
- retain the graph security blocker independently of import performance.

This correction is appended to Document 393.

## 7. Direct execution bypass surfaces

### 7.1 Confirmed main API path

The inspected /api/lesson path uses ExecutionOrchestrator. It does not directly call GlobalCore.route or EngineRegistry.execute from api/index.py.

### 7.2 Internal bypass surfaces

The following public/internal methods can execute without the complete API pipeline if called directly:
- GlobalCore.route;
- DemandDrivenSubjectEngine.execute;
- EngineRegistry.execute;
- direct handler loader invocation if an internal caller obtains the loader.

These are used by direct engine tests and may be useful internal interfaces. They must nevertheless have defense-in-depth contract validation or be explicitly marked internal/test-only. No unreviewed production caller should bypass the registry snapshot, input validation, admission and output validation.

### 7.3 Output-validator bypass/weakness

- ExecutionOrchestrator validates only successful handler outputs.
- Failure/error variants do not pass through a typed output union.
- GlobalCore.route itself does not run OutputValidator.
- EngineRegistry.execute coerces inner ok with bool().
- Direct callers of GlobalCore.route or EngineRegistry.execute can bypass OutputValidator entirely.
- format_engine_context trusts display_allowed, not a signed/immutable verification receipt.
- needs_review may still be display_allowed=true.
- The main lesson prompt warns about needs_review but cannot enforce a machine-verifiable policy.

## 8. Required enforcement placement

The single contract registry snapshot must be pinned at request entry and passed through every stage.

| Placement | Required gate |
|---|---|
| FastAPI request parsing | strict outer request schema, transport size/depth/duplicate-key policy |
| after QuestionRouter | typed route schema, canonical subject/capability identity, registry lookup |
| before TaskPlanner | typed input model, approved compatibility adapter, semantic validator, policy authorization |
| TaskPlanner | bind plan to registry_snapshot_digest, contract_id/version and payload binding digest |
| ExecutionOrchestrator | reject stale plan; verify same snapshot; apply admission and cancellation |
| GlobalCore.route | defense-in-depth contract lookup and typed input validation before subject engine |
| DemandDrivenSubjectEngine.execute | reject untyped or unapproved payload; validate contract identity and required version |
| EngineRegistry.execute | same registry gate for global tools; strict boolean ok; no direct bypass |
| immediately after handler | output union/model validation for both success and failure variants |
| OutputValidator | registry-resolved output budget, semantic checks and verification policy |
| Verification service | independent oracle/evidence/human review receipt bound to exact input/output/schema/source/build digests |
| format_engine_context | require an approved display decision, not a boolean alone; reject incomplete/withheld results |
| AIEngine.generate_lesson | receive only bounded, typed, display-approved computation context and explicit evidence provenance |
| after lesson generation | versioned LessonOutput schema; claim/evidence audit where policy requires; ungrounded state preserved |
| API response/persistence | serialize only approved display projection and receipt references; persist versioned provenance |

No handler is invoked before input schema, semantic, authorization and admission gates pass.

## 9. Required fallback and display contract

The orchestration response must distinguish:
- capability_executed_and_verified;
- capability_executed_with_warning;
- retrieval_only;
- no_matching_capability;
- capability_blocked;
- capability_unavailable;
- invalid_input;
- stale_contract_snapshot;
- execution_failed;
- verification_failed.

The general AI lesson fallback must not convert any of these states into a false claim that a subject engine executed. If no capability ran, the lesson response records engine_execution=false and the appropriate fallback policy.

The prompt context must include:
- contract_id/version;
- registry digest;
- output completeness;
- validation/verification status;
- display decision;
- assumptions/units;
- evidence provenance refs.

The prompt must not receive an output whose display decision is WITHHOLD or HUMAN_REVIEW. A general LLM cannot upgrade an unverified computation into a verified result.

## 10. Implementation ordering after approval

1. Close the import-boundary correction and confirm cold API import profile.
2. Introduce immutable registry snapshot and contract gate.
3. Add strict input model validation at API/route boundary.
4. Add defense-in-depth checks in GlobalCore and EngineRegistry.
5. Bind TaskPlanner and ExecutionOrchestrator to the same snapshot.
6. Add output models for success and error variants.
7. Add output budgets and verification receipts.
8. Replace boolean display_allowed with a typed display decision.
9. Add explicit no-capability fallback policy for calculation/proof/high-risk intents.
10. Integrate source/evidence retrieval only after provenance and claim-alignment policies are approved.
11. Add integration tests for every bypass surface.
12. Canary only approved low-risk contracts; keep all blocked contracts disabled.

No implementation is authorized by this document.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| E2E398-01 | BLOCKER | no typed capability input validation before TaskPlanner/handler |
| E2E398-02 | BLOCKER | GlobalCore/EngineRegistry direct execution methods can bypass orchestrator/OutputValidator |
| E2E398-03 | HIGH | explicit subject selection overwrites custom capability with domain_query |
| E2E398-04 | HIGH | no_matching_capability silently becomes successful global AI lesson generation |
| E2E398-05 | HIGH | format_engine_context relies on display_allowed boolean, not verification receipt |
| E2E398-06 | HIGH | main lesson path does not call ClaimEvidenceAuditor/EvidenceVerifier/TrustedSourceRetriever |
| E2E398-07 | HIGH | local-note grounding is lexical, not semantic; no-note factual generation remains allowed |
| E2E398-08 | HIGH | _NOTES_REQUIRED is declared but not enforced |
| E2E398-09 | HIGH | AIEngine imports graph_spec at module load, causing NumPy/SymPy import during API startup |
| E2E398-10 | HIGH | lesson step schema is custom normalization, not a versioned typed output model |
| E2E398-11 | HIGH | OutputValidator only checks successful handler results |
| E2E398-12 | HIGH | generate_assessment is a separate direct AI generation path with its own manual shape checks |
| E2E398-13 | MEDIUM | response_contract is used by generate_response, not main lesson generation; do not mistake it for the lesson schema |
| E2E398-14 | MEDIUM | source verification modules exist but are not integrated into the main lesson path |

## 12. Corrections to previous documentation

Append this correction to Document 393:
- AIEngine imports graph_spec._clean at module load.
- graph_spec imports NumPy and SymPy at module load.
- api/index.py imports AIEngine at module load.
- Therefore the API cold-start import path can load heavy packages before capability execution. Batch 388's lazy-import conclusion is narrowed to the subject engine/registry declaration path only, not the full API process.

Do not retract the earlier finding that the 25 subject engine modules and core registry declaration modules have lightweight top-level imports; the missing import edge was through AIEngine.

## 13. Acceptance gates

- [ ] Every API execution path is inventoried and routed through one registry snapshot.
- [ ] Direct internal execution methods have defense-in-depth contract gates.
- [ ] Explicit subject selection does not silently erase a required capability route.
- [ ] No-match fallback is intent-aware and cannot fake deterministic calculation.
- [ ] Main lesson path uses explicit evidence/display status.
- [ ] Local lexical grounding is never described as semantic truth verification.
- [ ] Evidence modules are either integrated with a reviewed contract or clearly marked unused.
- [ ] _NOTES_REQUIRED is enforced or removed under a reviewed decision.
- [ ] AIEngine cold import does not load NumPy/SymPy unless explicitly required.
- [ ] Both successful and failed handler outputs are validated against typed unions.
- [ ] Output context requires a typed display decision and immutable receipt.
- [ ] Lesson output has a versioned schema and bounded fields.
- [ ] Assessment generation remains separately versioned and does not bypass lesson contract semantics.

## 14. Status and next batch

D-01 remains PENDING. The exact main API sequence, subject-override behavior, no-match fallback, direct execution surfaces, evidence-module integration gaps and full enforcement placements are documented. The earlier lazy-import conclusion is corrected: API startup can import NumPy/SymPy through AIEngine → graph_spec.

No middleware, models, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 399 — D-01 Per-Intent Fallback Policy, Capability Unavailability Semantics and Lesson Evidence Mode Contract.**

- Define explain/solve/calculate/prove/translate/summarize/analyze/create behavior when no approved capability or evidence exists.
- Separate general model knowledge, local-note support, retrieved-source support and verified computation.
- Specify user-facing labels and no-answer/clarification paths.
- Ensure blocked capabilities cannot be silently replaced by LLM calculations.
- Documentation-only; no code or prompts changed.
