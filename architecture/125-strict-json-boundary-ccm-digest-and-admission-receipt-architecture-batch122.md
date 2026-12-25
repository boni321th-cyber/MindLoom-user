# 125 — Strict JSON Boundary, CCM Digest Envelope & Admission Receipt Architecture (Batch 122)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 122 — Strict parsing and immutable execution identity  
**Document ID:** MINDLOOM-STRICT-JSON-CCM-RECEIPT-125  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — protocol specification only  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 118–124  
**Scope:** specify the safe raw-body/JSON parsing state machine and the immutable identity/receipt envelope from capability proposal through handler execution and learner release.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive design decision

Adopt a two-part boundary:

1. **Transport/parser boundary:** a pure-ASGI byte-counting limiter before FastAPI consumes the request, followed by one strict JSON policy that rejects duplicate keys and non-standard numeric constants. Pydantic validates the parsed API model afterward.
2. **Execution identity boundary:** a versioned CCM digest and server-owned execution receipt bind the exact capability, schema, adapter, normalized payload, dependency, resource and validation policies through the full execution lifecycle.

The first version should avoid signed/HMAC validation tokens and avoid trusting caller-supplied `schema_validated` flags. Revalidate at the authoritative lower-level execution boundary. A signed receipt can be considered only if cross-process trust boundaries later require it.

No numeric body-size or resource budget is selected here. The API contract and target platform must be measured and tested before values are approved.

---

## 1. Strict transport state machine

### 1.1 Required order

```text
HTTP request arrives
  ↓
route/method policy lookup
  ↓
early Content-Length check (optimization only)
  ↓
count actual ASGI body bytes while receiving chunks
  ↓
reject over-limit body with 413
  ↓
strict UTF-8 decode
  ↓
strict JSON parse (duplicate keys / NaN / Infinity / numeric token caps)
  ↓
JSON structural budget (depth / node count / top-level object)
  ↓
Pydantic API model validation
  ↓
QuestionRouter proposal
  ↓
CCM input schema + semantic validation
  ↓
TaskPlanner / Runtime Admission
```

The body limiter must be before any component that reads or materializes the request body. A field `max_length` in Pydantic is too late to protect parsing memory.

### 1.2 Pure-ASGI limiter requirements

The middleware must:
- operate on HTTP scopes only;
- use route/method policy selected from a server-owned table;
- reject oversized Content-Length early when present;
- count actual bytes in every `http.request` chunk;
- not trust Content-Length as the enforcement source;
- never concatenate an unbounded body;
- ensure a rejected body never reaches FastAPI JSON parsing;
- return one consistent 413 response with a safe error code;
- handle disconnects and partial request bodies;
- avoid logging raw request body or authorization headers;
- expose bounded metrics: route class, accepted/rejected, byte bucket, correlation ID.

A middleware that reads and buffers the whole request body before checking size is not acceptable. A middleware that counts chunks but lets the application continue parsing after the cap is exceeded is also not acceptable.

### 1.3 Route policy

Use a server-owned policy table, not client-provided request fields.

Initial route classes:
- `lesson_json`: `POST /api/lesson`;
- `voice_json`: `POST /api/lesson/voice`;
- `voice_job_json`: `POST /api/lesson/voice/jobs`;
- `assessment_json`: assessment generate/submit;
- `small_default_json`: any future small JSON endpoint;
- `document_upload`: not currently exposed by this API; future upload route must use separate streaming/object-storage design.

Each class receives an approved byte cap only after calculating maximum serialized payload and testing UTF-8, JSON escaping and boundary behavior. Do not copy Vercel's 4.5 MB platform ceiling into every route.

### 1.4 Platform defense in depth

- Vercel default request and non-streamed response ceiling is 4.5 MB; this is not the app policy.
- Render's exact ingress body limit was not verified; the application cap must protect the service independently.
- Reverse proxies/platforms may reject earlier, but app tests must still verify the ASGI limit.
- Response bytes require a separate cap; request limiting does not constrain response amplification.

Large document/audio bytes should bypass the lesson API and use an authorized direct-to-object-storage upload, then pass a small server-validated object reference.

---

## 2. Strict JSON parser policy

### 2.1 Duplicate keys

Reject duplicates at every nesting level. Example:
- `{"time_s": 2, "time_s": 20}` must not silently resolve to either value.

Use an object-pairs hook or an equivalent parser feature that sees every object's original key/value pairs before dictionary collapse. Return `DUPLICATE_JSON_KEY` with a bounded field path if available.

Do not silently choose first-wins or last-wins. Different parsers/languages may choose different values, creating cross-service disagreement.

### 2.2 Non-standard numeric constants

Reject:
- NaN;
- Infinity;
- -Infinity.

Use the decoder's parse-constant hook (or equivalent) to fail before the value reaches Pydantic/handler code.

### 2.3 Numeric token limits

Before constructing arbitrary-precision integers/decimals:
- bound integer digit count;
- bound fraction digit count;
- bound exponent digit count and absolute exponent;
- reject signed zero/leading zero forms according to JSON grammar, not a custom permissive grammar;
- do not turn numeric strings into numbers implicitly.

The exact token budgets depend on the API schema and are not assigned here.

### 2.4 UTF-8 and Unicode

- decode request JSON as UTF-8 according to the API contract;
- reject malformed byte sequences;
- do not silently replace invalid sequences with U+FFFD;
- preserve raw source text and numeric lexeme where learner evidence requires it;
- do not globally normalize all strings to NFKC;
- field-specific normalization (e.g. a numeric quantity parser) must be versioned and preserve source offsets/provenance.

### 2.5 Nesting and node count

Python's standard json decoder does not expose a simple max-depth argument. The implementation must either:
- use a bounded lexical pre-scan before parse; or
- use a parser with explicit depth/node limits; or
- constrain raw bytes tightly and then enforce post-parse node/depth limits while accepting that parse-time nesting work still needs a safe boundary.

The chosen implementation must be benchmarked on maximum-valid and deeply nested invalid JSON. Do not assume Pydantic field constraints prevent parse-time nesting cost.

### 2.6 One parse vs double parse

Avoid strict-preparse + FastAPI default parse if it causes duplicate work. Three viable designs require a version-specific spike:
1. bounded strict pre-parse middleware that replays the original body to FastAPI (simple, but parses twice; acceptable only if measured small-body overhead is negligible);
2. custom FastAPI route/request integration that hands one strict parsed object into model validation (less duplicate CPU, but must avoid unstable private internals);
3. manual request parsing at selected endpoints with explicit Pydantic validation and explicit OpenAPI schema generation (more control, more endpoint code).

**Preferred research direction:** first prototype option 2 behind a focused test harness, compare option 1's measured CPU/RSS overhead, and choose the least fragile supported integration. Do not patch Starlette internals or rely on undocumented request cache attributes without a compatibility test.

---

## 3. Pydantic model policy

After raw parsing, API request models should declare:
- strictness intentionally;
- extra-field policy intentionally;
- field constraints and enums;
- nested model limits;
- safe error response mapping.

Pydantic's default extra policy is `ignore`; therefore the current LessonRequest does not reject unknown keys. A future `extra="forbid"` change may be breaking for external clients even though the current frontend sends only question/subject.

Migration:
1. log only counts/error codes for unknown keys in a privacy-minimized shadow period;
2. identify any legitimate callers;
3. version/document the API contract;
4. enable reject-unknown policy;
5. keep public request models separate from capability payload schemas.

Do not expose arbitrary capability IDs or payloads through the public LessonRequest.

---

## 4. CCM identity model

### 4.1 Immutable contract identity

A CCM entry is immutable for one contract version and includes:
- manifest_schema_version;
- manifest_digest;
- capability_id (namespaced);
- subject_id;
- capability_version;
- contract_version;
- input_schema_id/version/digest;
- output_schema_id/version/digest;
- adapter_id/version/source_digest;
- normalization_rule_ids/versions;
- validation_profile_id/version;
- oracle_profile_id/version;
- dependency_profile_id/version;
- resource_profile_id/version;
- execution_class/policy_version;
- release_policy_version.

Mutable readiness state (dependency installed, queue healthy, current capacity) belongs in a per-run admission receipt, not the immutable CCM digest.

### 4.2 Plan action binding

Each TaskPlanner action should reference:
- capability_id;
- manifest_digest;
- capability_version;
- input_schema_id/version;
- output_schema_id/version;
- adapter_digest;
- expected execution class (server-resolved);
- normalized_payload_digest (created after schema/semantic normalization);
- validation/oracle/resource profile references.

The plan is not itself authorization. It is a declaration of intended work. Runtime Admission must verify the plan and caller permission.

### 4.3 Payload digest

The normalized payload digest must:
- be computed after canonical schema validation and unit/locale normalization;
- use a specified canonicalization algorithm;
- exclude volatile timestamps/run counters;
- bind exact strings/integers/arrays/maps;
- avoid binary floats for exact learner quantities when decimal/rational representation is required;
- preserve original raw lexeme/source evidence in a separate evidence record.

A digest is an integrity identifier, not proof that the learner supplied a value or that the calculation is correct.

---

## 5. Server-owned receipt lifecycle

Avoid one giant mutable status dictionary. Use linked, immutable receipts with stable IDs.

### 5.1 RouteProposalReceipt

Fields:
- request_id;
- selected_subject;
- proposed_capability_id;
- route_model/provider policy reference;
- route proposal schema version;
- proposal accepted/rejected/clarification state;
- safe validation errors.

This receipt must not store full raw learner text by default.

### 5.2 InputValidationReceipt

Fields:
- request_id;
- capability_id;
- manifest_digest;
- input_schema_id/version/digest;
- normalized_payload_digest;
- normalization rule versions;
- validation outcome;
- bounded field-path errors;
- validation timestamp.

### 5.3 AdmissionReceipt

Fields:
- execution_id;
- input_validation_receipt_id;
- caller/principal reference;
- authorization policy version/result;
- dependency target/profile/readiness result;
- reserved resource profile;
- execution class/worker target;
- queue/capacity reservation;
- cancellation/idempotency policy;
- admission state.

### 5.4 ExecutionReceipt

Fields:
- execution_id;
- manifest_digest;
- capability_id/version;
- adapter digest;
- input schema and output schema refs;
- normalized payload digest;
- execution start/end;
- worker/process identity;
- status/error code;
- CPU/wall/RSS/output bytes when measured;
- termination confirmation when cancelled.

### 5.5 OutputValidationReceipt

Fields:
- execution_id;
- output schema ID/version/digest;
- output digest;
- output schema status;
- domain validation profile status;
- independent oracle profile/status;
- dependency provenance;
- resource/cancellation status;
- release decision and warning IDs.

### 5.6 LessonReleaseReceipt

Fields:
- execution_id(s);
- claim evidence IDs;
- release policy version;
- display allowed / needs review / blocked;
- learner-visible limitations;
- content digest/version;
- audit correlation ID.

Receipts link by IDs/digests. Do not copy full inputs/outputs into every receipt.

---

## 6. Receipt trust and integrity

### 6.1 First version: server-owned revalidation

For a single-process deployment:
- create receipts inside the trusted server;
- pass a typed internal object, not a caller dictionary, between layers;
- revalidate at GlobalCore/EngineRegistry boundaries;
- recompute/verify normalized payload digest;
- do not accept a client-supplied receipt or `validated=true` flag.

This is simpler and safer than adding a custom signing key and token lifecycle before there is a cross-process requirement.

### 6.2 Future worker boundary

When a separate worker process/service is introduced:
- serialize a signed/otherwise authenticated admission envelope;
- bind run ID, capability, manifest digest, schema refs, payload digest, resource budget, expiry and idempotency key;
- verify envelope before deserializing/processing untrusted payload;
- use authenticated transport and least-privilege worker identity;
- reject expired/replayed or mismatched envelopes;
- never expose signing secrets to the browser.

Do not invent a signature format before the worker trust boundary exists.

### 6.3 Idempotency and replay

Idempotency key scope:
- principal + capability + normalized payload digest + explicit idempotency key;
- do not deduplicate two separate learner questions merely because their numeric payload is equal;
- distinguish repeated delivery of one request from a deliberate second execution;
- never replay a completed receipt across a different manifest/adapter version;
- cancellation and retries must be recorded as separate attempts linked to one logical operation.

---

## 7. Manifest digest and cache lifecycle

### 7.1 Canonical digest

Adopt a formally specified canonical JSON representation (RFC 8785 is the candidate) for the CCM and normalized payloads.

Before adoption:
- confirm exact string escaping, Unicode ordering and number representation across Python/TypeScript;
- represent exact decimals and arbitrary integers as canonical strings or structured rational data;
- add cross-language golden digest vectors;
- ensure no secret or personal data is embedded in the manifest.

### 7.2 Cache keys

Cache schemas by:
`(manifest_digest, capability_id, input_schema_version, output_schema_version)`

Cache handler readiness separately by:
`(adapter_digest, dependency_profile_id, target_image_digest)`

Do not cache a mutable `production_admitted` boolean forever. Admission must consult the current kill-switch/dependency/resource policy.

### 7.3 Invalidation rules

Invalidate:
- schema cache on input/output schema digest change;
- handler binding on adapter digest change;
- oracle result on handler, schema, oracle profile or dependency version change;
- resource profile on handler, dependency, target image or runtime plan change;
- release eligibility on any upstream evidence or release policy change.

A new CCM digest does not automatically make old oracle/resource evidence invalid in every case; the evidence dependency graph must state exactly which upstream digests it depends on.

---

## 8. Error semantics

The transport parser must return stable codes:
- TRANSPORT_BODY_TOO_LARGE → HTTP 413;
- INVALID_UTF8 → HTTP 400;
- INVALID_JSON → HTTP 400;
- DUPLICATE_JSON_KEY → HTTP 400;
- NONSTANDARD_JSON_NUMBER → HTTP 400;
- JSON_NUMERIC_TOKEN_TOO_LONG → HTTP 400;
- JSON_NESTING_LIMIT → HTTP 400;
- JSON_NODE_LIMIT → HTTP 400.

Pydantic/model errors remain HTTP 422 with safe field paths.

Capability schema errors are execution-stage validation failures, not malformed HTTP JSON. They should not return 500 or expose raw handler exceptions.

The error response must be bounded, not echo attacker-supplied giant values, and must not reveal package versions, file paths or internal stack traces.

---

## 9. Acceptance test protocol

### 9.1 ASGI middleware proof

- assert middleware appears in the actual FastAPI ASGI stack;
- test body exactly at cap;
- test body cap + 1 byte;
- test missing Content-Length;
- test understated Content-Length;
- test multiple chunks;
- test body rejected before endpoint/dependency/JSON parser is called;
- test route-specific policy;
- test response is exactly one 413 response;
- test disconnect and no unbounded buffering.

### 9.2 Parser proof

- duplicate root key;
- duplicate nested key;
- NaN/Infinity/-Infinity;
- huge integer token;
- huge exponent;
- invalid UTF-8;
- deeply nested arrays;
- many tiny object keys;
- trailing bytes;
- Bengali UTF-8 question;
- ordinary frontend JSON.

### 9.3 Digest proof

- identical CCM across clean Python and TypeScript implementations;
- property order does not change digest;
- changed schema version changes digest;
- changed unit rule changes digest;
- changed adapter source digest changes digest;
- runtime readiness state does not change immutable digest;
- payload change after validation invalidates receipt;
- stale plan cannot execute;
- output validator cannot accept an output bound to a different schema digest.

### 9.4 Performance proof

Measure:
- middleware CPU and RSS at maximum approved body size;
- strict parser CPU/RSS and node/depth boundary;
- single vs double parse overhead;
- JSON parser throughput under bounded concurrency;
- rejected oversized-body cost;
- body rejection behavior under slow/chunked clients.

No performance budgets are assigned before measurements.

---

## 10. Implementation sequence (not approved)

1. Pin exact dependency versions and record Python 3.12 runtime.
2. Prototype ASGI byte limiter independently with ASGI test harness.
3. Prove middleware is installed in FastAPI and Vercel/Render entrypoints.
4. Prototype strict JSON parser integration; compare one-pass vs bounded double-parse.
5. Add parser regression tests.
6. Define CCM immutable schema and canonicalization golden vectors.
7. Add manifest/schema refs to TaskPlanner actions.
8. Add server-owned InputValidationReceipt and AdmissionReceipt.
9. Revalidate at GlobalCore and EngineRegistry.
10. Add ExecutionReceipt and OutputValidationReceipt.
11. Add shadow mode for the two approved pilots.
12. Owner review before any production enforcement or route behavior change.

---

## 11. Open decisions

- CCM-D48: choose ASGI body limiter integration after compatibility spike.
- CCM-D49: choose strict JSON integration (one-pass custom route vs bounded double-parse).
- CCM-D50: define exact depth/node/numeric-token limits.
- CCM-D51: approve canonical CCM/payload serialization (RFC 8785 or equivalent).
- CCM-D52: define receipt persistence vs structured logs; minimize sensitive payload retention.
- CCM-D53: define future worker envelope authentication only when a real process boundary exists.
- CCM-D54: define exact response-body cap and large artifact handling.
- CCM-D39–CCM-D47 remain open.

---

## 12. Exit state

| Area | Status |
|---|---|
| Transport state machine | PROPOSED |
| Pure-ASGI byte limiter | DESIGN ONLY |
| Strict JSON parser | DESIGN ONLY |
| One-pass parser integration | NOT PROVEN |
| Duplicate-key/non-finite tests | NOT IMPLEMENTED |
| CCM digest model | PROPOSED |
| Server-owned receipts | PROPOSED |
| Digest propagation implementation | ABSENT |
| Cache invalidation | PROPOSED |
| Performance benchmarks | NOT RUN |
| Tests run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The strict parser and immutable execution receipt architecture is documented; no implementation has been authorized or performed.

---

## References

1. Starlette Request.json implementation: https://github.com/Kludex/starlette/blob/main/starlette/requests.py
2. Python 3.12 JSON decoder: https://docs.python.org/3.12/library/json.html
3. Starlette RequestBodyLimitMiddleware: https://www.starlette.io/middleware/#requestbodylimitmiddleware
4. FastAPI request body limits: https://fastapi.tiangolo.com/advanced/request-body-limits/
5. FastAPI release notes: https://fastapi.tiangolo.com/release-notes/
6. Pydantic extra data policy: https://docs.pydantic.dev/latest/concepts/models/#extra-data
7. Vercel Functions limits: https://vercel.com/docs/functions/limitations
8. RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
