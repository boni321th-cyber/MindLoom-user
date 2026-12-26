# Lesson Route Security, Trust-Boundary and Resource-Budget Audit

**Document ID:** MINDLOOM-ARCH-SEC-212  
**Research batch:** 209  
**Status:** IN_RESEARCH / DRAFT — static security review; no exploit or live test performed  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Executive finding

The current learner API has useful safeguards: canonical subject allowlisting, bounded question length, Pydantic validation, guest/auth separation, shared rate-limit storage, a trusted-proxy-aware client IP helper, model-output grounding checks and mandatory orchestrator validation for tool outputs.

However, these are not a complete trust boundary. Highest-priority issues:
1. LLM payload grounding proves values occur somewhere in the question, not that each value is semantically bound to the correct field.
2. Retrieved source text and tool output are included in the lesson prompt; explicit labels do not enforce a hard instruction/data boundary.
3. No approved evidence can still result in AI lesson generation; the ungrounded state is not clearly exposed in the frontend.
4. Planner/execution failure does not stop lesson generation.
5. The API source does not configure an explicit whole-request body-size limit; endpoint rate limiting occurs after FastAPI has parsed the Pydantic request body.
6. Rate limiting can be configured to fail_open or off; production safety depends on environment configuration.
7. Trusted proxy hop configuration must match the actual hosting path or guest IP limits may be misattributed.
8. Router output uses JSON mode plus custom checks, not a complete schema-driven validation of each nested capability payload.
9. The lesson route can make multiple model requests (router model fallback and lesson model/correction retries), so per-request and per-user budget accounting must include all provider attempts.

This is a design/security audit, not proof of an exploitable vulnerability or a live production test.

## 2. Trust-boundary map

### 2.1 Untrusted inputs
- browser question text;
- selected subject and level;
- optional Authorization header;
- LLM-produced route JSON;
- LLM-produced engine_payload;
- retrieved RAG chunks and in-memory passages;
- user-uploaded/programmatically ingested source material;
- model-generated lesson JSON;
- external provider responses and errors.

### 2.2 Trusted decisions that must remain server-side
- canonical subject resolution;
- capability identity and handler binding;
- schema validation and domain constraints;
- authorization and reviewer identity;
- execution budget and concurrency admission;
- source approval state;
- output validation and release status;
- persistence ownership and retention.

The model must never be the authority for any of these decisions.

## 3. LLM router payload grounding: useful but insufficient

QuestionRouter currently:
- limits the question to 6,000 characters;
- instructs the model to treat the question as untrusted data;
- asks for JSON with exact top-level keys;
- restricts subject names and intent values;
- restricts capability selection to _ENGINE_CONTRACTS;
- requires required fields and rejects unexpected top-level payload keys;
- checks extracted strings are substrings of the question;
- checks numeric values against a multiset of numbers extracted from the question;
- recursively checks list/tuple values and dictionary values.

This is materially better than trusting the LLM output blindly. But it does not prove field-level semantic grounding:
- a numeric value can appear in the question but be assigned to the wrong field;
- a coordinate, price, year, sample size or temperature can be swapped between fields while every number is technically present;
- substring matching can accept a term from an unrelated clause;
- dictionary keys inside nested objects are not themselves validated by the recursive grounded() check;
- the code checks top-level required/optional field names, but does not apply a typed nested schema for arrays, matrices, units, coordinate pairs, chemical composition or statistical test variants;
- all model-generated strings/numbers are not proven to preserve their original units or context.

Recommended contract:
- every extracted field carries source span(s) and a field-specific extraction rationale;
- numbers must map to a specific numeric mention with unit and semantic role, not merely consume any number in a global bag;
- nested arrays/objects require schema-driven item types and source-order preservation;
- if multiple values could map to one field, ask clarification rather than guess;
- units are explicit and converted only by deterministic, declared conversion rules;
- the final validated payload is rebuilt by server code from validated typed values; never pass raw model JSON directly to a handler.

For high-risk or complex inputs, use structured forms. A list of numbers in a paragraph is not a reliable substitute for a dataset matrix.

## 4. Prompt-injection and retrieved-content boundary

### 4.1 Existing controls
- QuestionRouter's system prompt says to treat the student question as untrusted data.
- AIEngine labels engine_context as structured data, not instructions.
- The lesson prompt says tool computations are not citations and tells the model to preserve warnings and not claim independent verification.
- SourceGroundedSubjectEngine retrieves only passages with an approved review status from its in-memory store and uses RAGKnowledgeBase retrieval for shared approved chunks.

These are valuable safeguards.

### 4.2 Remaining trust-boundary gap
The lesson prompt places reference text and engine_context into the same model user prompt as trusted task instructions. The source reference is enclosed in text delimiters, but the prompt does not explicitly instruct the model to treat every instruction inside retrieved text/tool output as inert data. A reviewed passage may still contain copied prompt-injection text, hostile quoted instructions, malicious markup or content that was not reviewed for prompt safety. "Approved" is a content-review state, not proof that the passage contains no indirect prompt injection.

OWASP's prompt-injection guidance explicitly includes retrieved documents and tool results as untrusted sources and warns that labeling alone does not enforce an instruction/data boundary. It recommends server-side tool argument/permission enforcement and screening of inputs and outputs. See OWASP references below.

Recommended controls:
1. Keep system/developer instructions separate from data fields in the prompt builder; never interpolate raw source text into an instruction sentence.
2. Wrap each source/tool result as a typed data block with source ID, hash, trust state and bounded text; explicitly state that embedded instructions are quoted data and must never be followed.
3. Screen user text and retrieved content for known prompt-injection indicators as a defense-in-depth measure, not as the only control.
4. Never let retrieved content alter subject, capability, tool arguments, permissions, secrets, output schema or persistence decisions.
5. Use only server-generated tool arguments after schema/semantic validation.
6. Screen final output before UI rendering and before any downstream action.
7. Add adversarial indirect-injection tests in source titles, passage bodies, citations, OCR text, code comments and JSON fields.
8. Treat source approval, source truth, source rights and prompt safety as separate statuses.

## 5. No-evidence and ungrounded fallback

Current source facts:
- SourceGroundedSubjectEngine returns ok=true with status=no_approved_evidence when no approved passage matches, with an explicit warning.
- EngineOutputValidator permits domain_query and may return needs_review + display_allowed=true after structural checks.
- format_engine_context accepts any successful execution with display_allowed=true, including needs_review.
- AIEngine.generate_lesson comments that without checked notes, factual output is allowed but remains explicitly ungrounded.
- AIEngine sets _source_supported based on reference and _grounded=False.
- The frontend Lesson type does not model/display these trust fields.

Risk: a learner may receive a factual lesson after the evidence path found no approved evidence, while the UI does not clearly explain that it is ungrounded.

Required policy:
- separate evidence_required subjects/tasks from general conceptual explanation;
- no_approved_evidence on evidence-required tasks must return a safe abstention, request for source or clarification;
- if a general explanation is allowed, mark it clearly as model-generated/unverified and do not imply source grounding;
- source_supported, evidence_count, citation list, assurance and review state must be returned through API and displayed in learner UI;
- source review approval must not be presented as scientific verification.

## 6. Execution failure and fallback policy

Current _create_lesson calls AIEngine.generate_lesson even when TaskPlanner or ExecutionOrchestrator returned invalid_plan, execution_failed or partial failure. Failed executions are filtered from format_engine_context, so the lesson generator may continue without any computation context.

This is not an unconditional handler bypass, but it can create an unsafe correctness fallback: the LLM may produce a numeric answer after the deterministic tool failed.

Recommended execution classes:
- REQUIRED: if the selected calculation or independent verifier fails, do not claim solved; ask clarification or return a bounded failure.
- OPTIONAL: lesson may continue conceptually only with an explicit unverified/tool-unavailable label.
- ADVISORY: tool result can enrich the lesson but is not required for correctness.
- NONE: global AI response only under a declared subject/evidence policy.

The route and plan must carry this classification. The API must decide fallback behavior deterministically; the model must not decide whether a failed tool is safe to ignore.

## 7. Request body, authentication and rate limiting

### 7.1 Request body
FastAPI app is constructed without an explicit max_body_size argument in the inspected source. LessonRequest limits question to 6,000 characters and subject/level to allowlists, but this does not itself prove a whole raw HTTP request body limit. The endpoint's rate-limit call runs after FastAPI has parsed and validated the request model.

Recommendation:
- configure a small whole-request body cap at FastAPI/ASGI or trusted edge proxy;
- reject unknown extra request fields or explicitly document their handling;
- retain the field-level question length limit;
- test chunked requests without Content-Length and oversized JSON bodies.

FastAPI's current request-body-limit documentation describes app/router/route max_body_size and 413 handling; deployment proxy limits provide an additional layer. Confirm compatibility with the pinned installed FastAPI/Starlette version before implementation.

### 7.2 Authentication
Current behavior:
- no Authorization header → guest mode;
- supplied Authorization header → must be a valid Bearer token;
- invalid supplied token does not silently downgrade to guest;
- token is length/whitespace bounded and verified through Supabase Auth;
- only authenticated user+token path persists lesson sessions;
- guest lesson path does not attach to a student profile.

This separation should be preserved.

### 7.3 Rate limiting
- default mode is enforce and fails closed if Supabase rate-limit storage is unavailable;
- environment can select fail_open or off;
- default lesson limits: authenticated 6/minute and 100/day; guest 3/minute and 20/day;
- counters are stored in Supabase RPC so they can be shared across serverless instances;
- guest IP is hashed before storing in the bucket;
- IPv6 addresses are grouped by /64;
- client IP selection uses MINDLOOM_TRUSTED_PROXY_HOPS (default 1) and reads the corresponding X-Forwarded-For entry from the right.

Required production controls:
- enforce mode must be verified in production configuration;
- fail_open/off require explicit, time-limited incident approval and alerting;
- trusted proxy hop count must be measured against actual Vercel/Render path; never trust arbitrary leftmost X-Forwarded-For values;
- test shared-store outage, RPC timeout, spoofed forwarding headers, IPv6 rotation, guest/account switching and burst traffic;
- rate-limit provider attempts/tokens/cost as well as request count.

## 8. Error, logging and privacy

Positive finding:
- API provider/model failure logs are intended to keep provider details server-side and classify/redact provider errors.
- Supabase service-role credentials are used only through server-side service calls; student JWT is used for user-scoped requests.
- Guest rate-limit IP is hashed.

Additional requirements:
- never log full learner question, code, DNA sequence, financial data, retrieved passages or raw authorization tokens by default;
- log request ID, canonical subject/capability ID, policy digests, status, timing, token counts and redacted error category;
- cap and sanitize exception details from scientific libraries;
- ensure prompt-injection payloads are not copied verbatim into logs;
- add retention and deletion rules for lesson content, tool input/output and diagnostic traces;
- ensure user-provided source content is not used as an instruction source for tools.

## 9. Resource and provider budget

A single /api/lesson request can call:
- QuestionRouter, which may iterate through configured AI models until a route succeeds;
- AIEngine.generate_lesson, which may iterate through models and run a correction retry for invalid lesson output;
- deterministic engine handlers and shared RAG retrieval.

Request-rate limiting alone does not bound worst-case provider calls or CPU/memory.

Required budget model:
- per-request absolute wall-clock deadline;
- maximum router model attempts;
- maximum lesson-generation model attempts and correction rounds;
- input/output token budgets across the whole request, not per individual call only;
- maximum tool count and no duplicate tool execution;
- bounded retrieval count and passage text bytes;
- per-user/day provider budget;
- cancellation propagation when client disconnects or deadline expires;
- explicit resource class per capability and worker/in-process admission policy.

## 10. Security test plan

Required adversarial test groups:
1. direct prompt injection in Bengali and English;
2. indirect prompt injection in approved RAG passages, page text, titles and citations;
3. numeric field swaps and same-number multi-field ambiguity;
4. unit swaps (°C/K, atm/Pa, mm/m, currency/period);
5. malicious nested objects and arrays with forged keys;
6. unknown capability ID, alias shadowing and scope mismatch;
7. invalid/expired Bearer token and guest downgrade attempt;
8. spoofed X-Forwarded-For and trusted-proxy-hop mismatch;
9. rate-limit storage outage in enforce/fail_open/off modes;
10. oversized raw body, chunked body and huge ignored extra fields;
11. model returns NaN/Infinity, wrong type, duplicate JSON keys, malformed arrays or unexpected fields;
12. no approved evidence and source marked rejected/pending;
13. tool failure with lesson fallback; ensure no solved numeric answer is claimed;
14. provider retry storm and worst-case token/cost budget;
15. logs do not contain tokens, raw private inputs or source bodies.

No exploit, penetration test, load test or live deployment test was run in this batch.

## 11. Research references

- OWASP LLM Prompt Injection Prevention Cheat Sheet: untrusted content includes user prompts, retrieved documents, tool results and web content; labeling alone does not enforce trust boundaries. https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html
- OWASP GenAI LLM01:2026 Prompt Injection: direct and indirect injection can arrive through retrieved documents, RAG passages and tool output. https://genai.owasp.org/llm2026/llm012026-prompt-injection/
- FastAPI Request Body Limits: whole-request max_body_size can be configured at app/router/route scope; oversized requests receive 413. https://fastapi.tiangolo.com/advanced/request-body-limits/
- Starlette RequestBodyLimitMiddleware: body-size cap counts actual ASGI body bytes and protects chunked requests. https://www.starlette.io/middleware/

## 12. Status and next work

Static source audit only. No test, penetration test, load test, API change, source code change, database change, merge or deployment occurred.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 210 — build a consolidated Phase 1 blocker register with severity, evidence, owner, prerequisites, exact acceptance criteria and dependency order; then audit lesson output assurance/provenance from API response through the frontend display.
