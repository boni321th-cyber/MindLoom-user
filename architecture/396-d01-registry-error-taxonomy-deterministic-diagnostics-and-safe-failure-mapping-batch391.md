# D-01 Contract Registry Validation Error Taxonomy, Deterministic Diagnostics and Safe Failure Mapping — Batch 391

**Document ID:** MINDLOOM-ARCH-396  
**Research batch:** 391  
**Status:** IN_RESEARCH / DRAFT — diagnostic contract and safe error mapping; no implementation/tests created  
**Parent:** Documents 389–395  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The registry needs stable machine-readable findings that distinguish:
- source integrity failures;
- extraction and identity failures;
- model/schema/reference failures;
- policy/resource/verification failures;
- request input errors;
- handler/output errors;
- stale snapshot and worker mismatch;
- display withholding.

Diagnostics must be deterministic for the same pinned source/snapshot. Public error responses must not expose source paths, stack traces, internal model symbols, raw exception messages, package internals, secrets or raw learner payloads.

The registry may remain inspectable when PARTIAL, but it must never become executable until all mandatory release gates pass.

## 2. Severity and status model

### 2.1 Severity

| Severity | Meaning | Registry effect |
|---|---|---|
| FATAL | source integrity/canonicalization corruption or impossible trusted state | snapshot FAILED; no activation |
| BLOCKER | required identity/model/handler/policy/verification/resource reference missing or inconsistent | record not executable; snapshot NOT_RELEASEABLE |
| ERROR | invalid request, schema mismatch or handler output violation | reject current request/output |
| WARNING | non-fatal limitation or deprecated behavior | retain with explicit warning and policy |
| INFO | traceable state transition or expected branch | no status downgrade |

### 2.2 Registry status

| Status | Meaning | May execute? |
|---|---|---:|
| COMPLETE | all 111 identity rows and source references reconcile | not necessarily |
| PARTIAL | findings surfaced; some records unresolved | no affected records |
| FAILED | silent omission, duplicate identity, corrupt source or digest inconsistency | no |
| NOT_RELEASEABLE | source inventory exists but mandatory models/policies/gates incomplete | no |
| RELEASE_ELIGIBLE | every required gate passed and owner approved | only after activation |
| ACTIVE | snapshot activated and worker/build digest matches | yes, subject to per-contract status |

A COMPLETE source inventory is not synonymous with RELEASE_ELIGIBLE or ACTIVE.

## 3. Finding record schema

Each internal finding contains:

| Field | Required | Purpose |
|---|---:|---|
| finding_id | yes | stable ID within one snapshot report |
| code | yes | stable machine-readable code |
| severity | yes | FATAL/BLOCKER/ERROR/WARNING/INFO |
| phase | yes | source, extraction, identity, model, policy, admission, execution, output, verification, display, snapshot |
| contract_id | when known | affected canonical identity |
| subject_id | when applicable | canonical subject |
| capability_id | when known | capability identifier |
| source_ref | internal only | source path/blob/span |
| model_ref | internal only | model symbol ref |
| field_path | when applicable | JSON Pointer-like path, no field value |
| expected | optional | expected type/state/constraint, never user value |
| actual_type | optional | observed type category only |
| root_cause_id | optional | groups cascading findings |
| related_findings | optional | stable related finding IDs |
| retryability | yes | NEVER, REPLAN, USER_CORRECTION, TRANSIENT_BOUNDED |
| remediation | internal | concrete source/contract correction |
| created_by_version | yes | extractor/validator version |

The same source/snapshot must produce the same finding codes, ordering and grouping. Volatile timestamps belong in report metadata, not finding identity.

## 4. Finding code namespaces

### 4.1 Source and extraction

| Code | Meaning | Severity |
|---|---|---|
| SRC001 | SOURCE_BLOB_MISSING | FATAL |
| SRC002 | SOURCE_HASH_MISMATCH | FATAL |
| SRC003 | SOURCE_PATH_OUTSIDE_MANIFEST | BLOCKER |
| SRC004 | SOURCE_PARSE_FAILED | FATAL |
| SRC005 | EXTRACTOR_GRAMMAR_UNSUPPORTED | BLOCKER |
| SRC006 | CANDIDATE_UNCLASSIFIED | FATAL |
| SRC007 | SOURCE_SCOPE_DRIFT | BLOCKER |
| SRC008 | SOURCE_SYNTAX_CHANGED | BLOCKER |
| SRC009 | HANDLER_BINDING_AMBIGUOUS | BLOCKER |
| SRC010 | SUBJECT_PROPAGATION_UNPROVEN | BLOCKER |

### 4.2 Identity and registry structure

| Code | Meaning | Severity |
|---|---|---|
| IDN001 | CONTRACT_ID_DUPLICATE | FATAL |
| IDN002 | CONTRACT_ID_MISSING | FATAL |
| IDN003 | SUBJECT_SCOPE_INVALID | FATAL |
| IDN004 | SUBJECT_ID_UNKNOWN | BLOCKER |
| IDN005 | CONTRACT_VERSION_INVALID | BLOCKER |
| IDN006 | INHERITED_BASE_COUNT_MISMATCH | FATAL |
| IDN007 | CUSTOM_CAPABILITY_COUNT_MISMATCH | FATAL |
| IDN008 | GLOBAL_TOOL_COUNT_MISMATCH | FATAL |
| IDN009 | HANDLER_OWNER_MISMATCH | BLOCKER |
| IDN010 | SUPERSEDES_CYCLE | BLOCKER |

### 4.3 Model/schema/reference integrity

| Code | Meaning | Severity |
|---|---|---|
| MOD001 | INPUT_MODEL_REF_MISSING | BLOCKER |
| MOD002 | OUTPUT_MODEL_REF_MISSING | BLOCKER |
| MOD003 | MODEL_SYMBOL_UNRESOLVED | BLOCKER |
| MOD004 | MODEL_SCHEMA_DIGEST_MISMATCH | FATAL |
| MOD005 | VALIDATION_SCHEMA_INVALID | BLOCKER |
| MOD006 | SERIALIZATION_SCHEMA_INVALID | BLOCKER |
| MOD007 | MODEL_DIALECT_UNSUPPORTED | BLOCKER |
| MOD008 | MODEL_EQUIVALENCE_UNPROVEN | BLOCKER |
| MOD009 | MODEL_SEMANTICS_MISMATCH | BLOCKER |
| MOD010 | MODEL_RUNTIME_VERSION_MISMATCH | BLOCKER |
| MOD011 | MODEL_FORBIDDEN_IMPORT | BLOCKER |
| MOD012 | MODEL_UNKNOWN_PROPERTY_POLICY | BLOCKER |

### 4.4 Policy and dependency integrity

| Code | Meaning | Severity |
|---|---|---|
| POL001 | ROUTE_POLICY_MISSING | BLOCKER |
| POL002 | AUTH_POLICY_MISSING | BLOCKER |
| POL003 | ADMISSION_POLICY_MISSING | BLOCKER |
| POL004 | VERIFICATION_POLICY_MISSING | BLOCKER |
| POL005 | DISPLAY_POLICY_MISSING | BLOCKER |
| POL006 | BLOCKED_CONTRACT_ENABLED | FATAL |
| POL007 | INTERNAL_CONTRACT_PUBLICLY_ROUTED | BLOCKER |
| POL008 | LLM_ROUTE_REQUIRES_STRUCTURED_INPUT | BLOCKER |
| POL009 | RESOURCE_PROFILE_UNMEASURED | BLOCKER for activation |
| POL010 | DEPENDENCY_PROFILE_UNAVAILABLE | BLOCKER |
| POL011 | DEPENDENCY_LOCK_MISMATCH | BLOCKER |
| POL012 | POLICY_SCOPE_MISMATCH | BLOCKER |

### 4.5 Request, execution and output

| Code | Meaning | Public mapping | Retryability |
|---|---|---|---|
| INP001 | INPUT_MISSING_FIELD | invalid_input | USER_CORRECTION |
| INP002 | INPUT_UNKNOWN_FIELD | invalid_input | USER_CORRECTION |
| INP003 | INPUT_TYPE_MISMATCH | invalid_input | USER_CORRECTION |
| INP004 | INPUT_NULL_NOT_ALLOWED | invalid_input | USER_CORRECTION |
| INP005 | INPUT_BOUND_VIOLATION | invalid_input | USER_CORRECTION |
| INP006 | INPUT_NONFINITE_NUMBER | invalid_input | USER_CORRECTION |
| INP007 | INPUT_BRANCH_FIELD_MISSING | invalid_input | USER_CORRECTION |
| INP008 | INPUT_CROSS_FIELD_CONFLICT | invalid_input | USER_CORRECTION |
| INP009 | INPUT_COERCION_REJECTED | invalid_input | USER_CORRECTION |
| INP010 | INPUT_DUPLICATE_JSON_KEY | invalid_input | NEVER |
| SEM001 | SEMANTIC_UNIT_INVALID | invalid_input | USER_CORRECTION |
| SEM002 | SEMANTIC_DOMAIN_INVALID | invalid_input | USER_CORRECTION |
| SEM003 | SEMANTIC_GRAMMAR_REJECTED | invalid_input | USER_CORRECTION |
| SEM004 | SEMANTIC_ASSUMPTION_UNMET | review_required | NEVER |
| ADM001 | RESOURCE_BUDGET_EXCEEDED | capability_limit_exceeded | USER_CORRECTION |
| ADM002 | EXECUTION_TIMEOUT | execution_unavailable | TRANSIENT_BOUNDED only if idempotent |
| ADM003 | DEPENDENCY_UNAVAILABLE | capability_unavailable | TRANSIENT_BOUNDED |
| ADM004 | EXECUTION_CANCELLED | execution_cancelled | NEVER |
| EXE001 | HANDLER_FAILED | execution_failed | NEVER unless explicitly idempotent/transient |
| EXE002 | HANDLER_OUTPUT_INVALID | output_contract_violation | NEVER |
| OUT001 | OUTPUT_MODEL_VALIDATION_FAILED | output_unavailable | NEVER |
| OUT002 | OUTPUT_NONFINITE_VALUE | output_unavailable | NEVER |
| OUT003 | OUTPUT_SIZE_LIMIT_EXCEEDED | output_unavailable | NEVER |
| VER001 | ORACLE_MISMATCH | verification_failed | NEVER |
| VER002 | EVIDENCE_UNAVAILABLE | evidence_unavailable | REPLAN only if source policy permits |
| VER003 | REVIEW_REQUIRED | review_required | NEVER |
| DSP001 | OUTPUT_WITHHELD | output_unavailable | NEVER |
| SNP001 | STALE_REGISTRY_SNAPSHOT | stale_contract_snapshot | REPLAN |
| SNP002 | WORKER_REGISTRY_DIGEST_MISMATCH | service_unavailable | TRANSIENT_BOUNDED after worker recovery |
| SNP003 | RUNTIME_BUILD_FINGERPRINT_MISMATCH | service_unavailable | NEVER until compatible deployment |

The codes are proposed stable identifiers. Final naming must be approved once and must not be changed casually after clients depend on them.

## 5. Deterministic diagnostic ordering

Sort findings using:
1. phase order: source → extraction → identity → model → policy → parity → digest → request → semantic → admission → execution → output → verification → display → snapshot;
2. contract_id (empty/global-safe sentinel when unavailable);
3. source path;
4. start byte offset;
5. code;
6. field_path;
7. root_cause_id.

Do not sort by localized message text or runtime exception string.

### 5.1 Deduplication

- Same code + same contract + same source span + same field path = one finding.
- Different contracts referencing one missing shared model produce one root cause with all affected contract IDs listed.
- Different fields in one payload remain separate field findings.
- A source parse failure suppresses dependent downstream extraction findings for that file and marks them NOT_EVALUATED.
- A stale source hash suppresses all extraction claims from that blob.
- A duplicate contract identity blocks dependent router/validator parity comparisons until the duplicate is adjudicated.
- A missing model ref suppresses schema digest mismatch for that same missing ref.
- Root-cause suppression must never hide an independently actionable finding.

## 6. Causal error graph

Every finding may reference one root cause. Example:
- root cause: input model symbol missing;
- dependent findings: 14 contracts cannot generate schema digest;
- registry status: PARTIAL/NOT_RELEASEABLE;
- execution state: those 14 contracts remain unavailable;
- public error: capability_unavailable.

The public response must not reveal the internal module name or the number of unrelated contracts affected unless that information is intentionally published.

## 7. Public error envelope

Proposed public shape:

| Field | Meaning |
|---|---|
| ok | always false for error response |
| status | stable broad status |
| error_code | stable public code |
| message | short safe localized message |
| field_path | optional safe field path |
| retryable | boolean derived from retryability class |
| correlation_id | opaque request/receipt identifier |

Do not expose:
- Python traceback or exception class/message;
- absolute filesystem path or source line;
- model_ref/module import path;
- dependency stack or package installation paths;
- database/connection string;
- provider/API token;
- secret or environment variable;
- raw learner input or output;
- internal oracle/reference path;
- registry artifact storage location.

The internal diagnostic record may contain source/model references under restricted access, but never raw secret values or unredacted learner payloads by default.

## 8. Safe failure mapping

| Internal failure | Public response | Execution/display action |
|---|---|---|
| source/model/policy registry invalid | capability_unavailable | do not execute |
| blocked contract | capability_unavailable | do not expose internal block details |
| invalid input field | invalid_input | return safe field path and expected category |
| semantic domain failure | invalid_input or review_required | do not call handler if detected pre-execution |
| resource budget exceeded | capability_limit_exceeded | do not execute or terminate safely |
| dependency unavailable | capability_unavailable | do not silently substitute a different backend |
| handler exception | execution_failed | redact raw exception; do not return partial result |
| output schema failure | output_unavailable | discard malformed output |
| oracle mismatch | verification_failed | withhold result; no retry to hide mismatch |
| no approved retrieval evidence | evidence_unavailable | explain no approved source matched; do not fabricate answer |
| stale plan/snapshot | stale_contract_snapshot | re-plan against new snapshot; never execute stale plan |
| display restriction | output_unavailable or review_required | withhold or route to qualified review |

### 8.1 Retry rules

- Structural/schema/semantic errors: never auto-retry.
- Stale plan: create a new plan only against the current immutable snapshot.
- Dependency outage: retry only if the operation is idempotent, within a bounded attempt budget and same pinned contract.
- Timeout: do not retry non-idempotent or partially completed work.
- Oracle mismatch: never retry until a different result happens to pass.
- User correction: require new user input; do not ask the LLM to silently invent missing values.
- Output validation failure: do not regenerate/repair result automatically unless a separate, audited repair policy exists.

## 9. Redaction and log safety

- Structured logs contain code, phase, severity, contract ID, field path, duration and opaque correlation ID.
- Never log raw payload values by default.
- Do not log full question text or generated engine payload.
- Do not hash low-entropy learner values with plain SHA-256 for pseudonymization; such hashes are guessable.
- If payload correlation is genuinely necessary, use a privacy-reviewed keyed digest and rotate the key under the platform's secret-management policy.
- Sanitize control characters and cap every diagnostic string to prevent log injection.
- Internal source paths and stack traces belong in restricted build artifacts, not public responses.
- Use separate retention rules for build-time registry reports and runtime execution receipts.
- Do not expose whether a blocked contract exists internally if that would reveal restricted capability availability.

## 10. Partial inventory inspection

A PARTIAL registry report remains useful if it:
- lists all source candidates and terminal classifications;
- includes unresolved/missing model and policy refs;
- identifies root causes and affected identities;
- records exact source snapshot and extractor version;
- marks affected records non-executable;
- never substitutes guessed model refs;
- never silently omits unsupported source patterns.

A PARTIAL report may be displayed to maintainers, but it cannot be published as a complete public capability catalogue or used to execute unresolved records.

## 11. Acceptance gates

- [ ] Every internal finding uses a stable code and severity.
- [ ] Same pinned source/snapshot yields identical finding order and IDs.
- [ ] Cascading findings are grouped without hiding root causes.
- [ ] Public error envelope excludes source paths, traces, raw values and secrets.
- [ ] Field paths are safe and values are not echoed.
- [ ] Retryability is explicit and idempotency-aware.
- [ ] Output validation/oracle failure always withholds result.
- [ ] No-evidence retrieval is not shown as factual success.
- [ ] Stale plans are re-planned, never executed.
- [ ] PARTIAL reports remain inspectable but non-executable.
- [ ] Internal and public diagnostics use separate schemas and retention controls.

## 12. Status and next batch

D-01 remains PENDING. Stable registry/runtime error taxonomy, deterministic ordering, root-cause grouping, safe public mapping and partial inventory semantics are defined. No error-handling implementation or tests were created.

**Next Batch 392 — D-01 Contract-Specific Semantic Validator Interface, Pure Validation Rules and Error-Path Contract.**

- Define the validator callable contract for all 111 identities.
- Separate structural Pydantic validation from semantic/domain validation and independent verification.
- Define deterministic validator output and field-path conventions.
- Specify pure bounded validators and explicitly isolated external-oracle validators.
- Documentation-only; no validator code or tests created.
