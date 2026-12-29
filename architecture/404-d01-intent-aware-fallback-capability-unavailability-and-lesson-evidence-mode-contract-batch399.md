# D-01 Per-Intent Fallback Policy, Capability Unavailability Semantics and Lesson Evidence Mode Contract — Batch 399

**Document ID:** MINDLOOM-ARCH-404  
**Research batch:** 399  
**Status:** IN_RESEARCH / DRAFT — intent/fallback/evidence policy; no prompts or code changed  
**Parent:** Documents 397–403  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The main lesson API currently falls back to general AI generation when no capability matches. That is acceptable for some conceptual teaching requests, but unsafe when the learner asked for a calculation, proof or high-risk domain result that requires an approved capability.

The lesson system must distinguish:
- independently verified computation;
- computed but not independently verified;
- approved source-backed material;
- local notes with unknown review status;
- user-supplied material;
- retrieval-only evidence;
- general model knowledge;
- no approved evidence;
- unavailable/blocked capability.

A boolean source_supported flag and a boolean grounded flag cannot represent these states. Current AIEngine sets source_supported=true whenever a local reference string exists, even though the prompt says teacher-review status is not guaranteed; it always sets grounded=false. The new evidence mode must preserve this distinction.

## 2. Intent classification and capability requirement

Current AIEngine intent vocabulary includes:
- explain;
- solve;
- calculate;
- prove;
- compare;
- analyze;
- summarize;
- translate;
- create;
- other.

The route policy must decide whether the intent requires an executable capability, source evidence, user-provided material or no external validation.

| Intent | Capability requirement | Evidence requirement | Safe fallback when unavailable |
|---|---|---|---|
| explain | optional for conceptual explanation; required for requested deterministic calculation | source evidence for specific/current/high-risk facts; otherwise label general model knowledge | general conceptual lesson with unverified label; ask for source when factual precision is required |
| solve | required when a declared deterministic/solver capability applies | independent verification for final numeric/formal result | explain method only or request missing structured input; do not invent final answer |
| calculate | required for supported numerical/domain calculation | A1 oracle for verified result; otherwise warning-level calculation only if policy permits | no final computed value when required capability is blocked/unavailable |
| prove | formal verifier/capability required for verified proof | proof checker or independent substitution/counterexample validation | present a proof strategy labelled unverified, not a proven result |
| compare | required only when comparison is computational/structured | sources for factual comparisons | conceptual comparison labelled unverified; factual claims require evidence |
| analyze | capability may be required for code/data/domain-specific analysis | supplied material or approved evidence; separate observation/inference | analyze only supplied material and label limitations |
| summarize | no subject calculator normally required | source/user material required | ask user to provide material; never summarize model memory as if it were a supplied source |
| translate | no subject capability required | user-provided source text required | translate only the supplied text; do not add facts |
| create | capability optional unless the artifact requires deterministic computation | factual claims within artifact need evidence | generate creative artifact; label illustrative facts and assumptions |
| other | depends on task classification | depends on task | ask a concise clarification when intent/capability is ambiguous |

The intent classifier is not itself authorization. A route may select only a contract whose route_disposition and policy allow that intent.

## 3. Evidence mode taxonomy

Replace source_supported/grounded booleans with an explicit evidence_mode:

| Evidence mode | Meaning | Truth claim permitted? |
|---|---|---:|
| VERIFIED_COMPUTATION | typed input/output, semantic checks and required independent oracle passed | only within the verified contract scope |
| CALCULATION_UNVERIFIED | handler/schema checks passed but independent oracle not run or not approved | no independent-verification claim |
| APPROVED_SOURCE_GROUNDED | source provenance/reviewer status approved and claims aligned to source | only claims explicitly supported by the source; not all generated synthesis |
| LOCAL_REFERENCE_UNVERIFIED | local note text exists but reviewer/source authority metadata is not established | no authoritative-source claim |
| USER_MATERIAL_DERIVED | summary/analysis/translation is based on material supplied by the user | may claim derived from supplied material, not independently factual |
| RETRIEVAL_ONLY | source passages found but answer synthesis/claim alignment is not verified | no generated factual synthesis as verified |
| GENERAL_MODEL_UNVERIFIED | generated from model knowledge without approved evidence | no verification claim |
| NO_APPROVED_EVIDENCE | factual request has no approved matching source | no factual answer claim |
| CAPABILITY_UNAVAILABLE | required contract is missing, disabled, blocked or dependency unavailable | no result from that capability |
| BLOCKED | safety/security/policy blocker | no execution/result |

Evidence mode and display decision are separate. For example, LOCAL_REFERENCE_UNVERIFIED may permit a clearly labelled teaching draft, while NO_APPROVED_EVIDENCE may require a source request for history/current facts.

## 4. Typed lesson evidence context

The AIEngine should receive one immutable evidence context:

| Field | Meaning |
|---|---|
| evidence_mode | one of the modes in Section 3 |
| intent | approved intent enum |
| capability_required | boolean policy result |
| capability_status | matched, executed, unavailable, blocked, not_required |
| contract_id/version | exact contract when execution occurred |
| registry_snapshot_digest | pinned registry |
| verification_status | NOT_RUN/PASS/FAIL/INDETERMINATE/REVIEW_REQUIRED |
| display_decision | DISPLAY_VERIFIED/DISPLAY_WITH_WARNING/DISPLAY_RETRIEVAL_ONLY/HUMAN_REVIEW/WITHHOLD |
| source_refs | approved source IDs and provenance metadata |
| user_material_ref | opaque reference to supplied material if applicable |
| assumptions | explicit calculation/lesson assumptions |
| output_completeness | complete, partial, preview, truncated |
| independent_truth_verification | strict boolean from receipt, never inferred |
| warnings | stable warning codes/messages |

The context must be generated by the orchestrator, not by the LLM. The LLM cannot upgrade evidence_mode, verification_status or display_decision.

## 5. Capability unavailability semantics

A contract can be:
- not declared;
- declared but missing model/policy refs;
- STRUCTURED_INPUT_ONLY with no payload;
- INTERNAL_ONLY;
- BLOCKED;
- disabled;
- dependency unavailable;
- rejected due to resource budget;
- stale because the plan references another registry snapshot.

These states must not all collapse into no_matching_capability.

Proposed result codes:
- NO_MATCHING_CAPABILITY;
- CAPABILITY_NOT_DECLARED;
- CAPABILITY_NOT_ROUTABLE;
- STRUCTURED_INPUT_REQUIRED;
- CAPABILITY_BLOCKED;
- CAPABILITY_DISABLED;
- CAPABILITY_DEPENDENCY_UNAVAILABLE;
- CAPABILITY_RESOURCE_LIMIT;
- STALE_CONTRACT_SNAPSHOT;
- INVALID_CAPABILITY_INPUT.

The API must preserve the state through ExecutionOrchestrator and lesson generation.

## 6. Safe no-capability fallback

### 6.1 Required-capability tasks

When capability_required=true:
- do not ask the general LLM to compute the final numeric/formal result if the approved contract is unavailable;
- do not silently switch to a different capability with a different semantic contract;
- do not convert a blocked capability into a general AI calculation;
- explain which input is missing or that the calculation service is unavailable;
- optionally teach the method without claiming the result was computed;
- request a structured payload only when necessary.

Examples:
- if ohms_law is blocked/unroutable, explain V=IR but do not invent the missing voltage/current/resistance;
- if chemistry equilibrium is blocked, explain the concept and state that no solver result was produced;
- if graph_engine is blocked, teach the graph concept without presenting an executable plot as validated;
- if Python static analysis is unavailable, explain the likely issue but do not claim code was analyzed.

### 6.2 General teaching tasks

When capability_required=false:
- general AI lesson generation may proceed;
- factual claims are labelled GENERAL_MODEL_UNVERIFIED unless an approved source mode exists;
- source-sensitive subjects may require user-provided or approved source material;
- no citations may be invented;
- the final lesson must preserve the evidence mode.

### 6.3 User-selected subject

Subject selection must not force domain_query for every task.

Policy:
1. user-selected subject constrains subject_id;
2. router selects a capability within that subject;
3. if the route's subject conflicts with user selection, re-route within the selected subject or ask for clarification;
4. if the task needs structured input, request it;
5. if no approved capability exists, return CAPABILITY_UNAVAILABLE or a method-only lesson;
6. domain_query is selected only when the intent is retrieval/conceptual query, not as a generic substitute for all capabilities.

## 7. Source evidence modes and current implementation

### 7.1 Local notes

Current load_reference returns plain text from knowledge/<subject> or MINDLOOM_KNOWLEDGE_DIR. It does not return:
- source_id;
- content hash;
- publisher/authority;
- reviewer status;
- reviewed_at;
- version/edition;
- approved source scope.

AIEngine prompt explicitly says teacher-review status is not guaranteed. Therefore local note availability should map to LOCAL_REFERENCE_UNVERIFIED unless a future metadata layer establishes approval and provenance.

Current source_supported=bool(reference) is too strong a label. It means only that a local reference string was present and passed the lexical grounding checks.

### 7.2 Local lexical grounding

AIEngine._verify_grounded currently checks:
- required step source quote exists for most step kinds;
- quote is a substring of normalized local notes;
- 4+ digit numbers in speech/board also appear in notes;
- at least 60% of board words overlap note words using first-four-character stems.

This does not prove:
- paraphrase entailment;
- causal accuracy;
- missing qualifiers;
- context;
- source authority;
- source freshness;
- truth of the notes.

It may be retained as a conservative lexical filter, but cannot upgrade to APPROVED_SOURCE_GROUNDED or VERIFIED_COMPUTATION by itself.

### 7.3 Evidence modules

ClaimEvidenceAuditor and EvidenceVerifier check allowlisted Wikipedia host, content hash and lexical overlap. TrustedSourceRetriever retrieves up to three Wikipedia excerpts. These modules are not called by the inspected /api/lesson path.

If integrated later:
- source retrieval must create provenance records;
- source hash/revision/freshness must be checked;
- claims must be mapped to source passages;
- lexical overlap remains a retrieval signal, not semantic entailment;
- independent truth verification remains false unless an independent oracle/review passes.

## 8. Subject-specific evidence policy

| Subject family | No approved source behavior |
|---|---|
| Mathematics/ICT/Electronics | self-contained deterministic calculation may proceed only through an approved capability; general concept explanation may be unverified |
| Physics/Astronomy/Engineering | calculations require approved model/oracle; physical assumptions and units must be disclosed |
| Chemistry/Biology | source evidence and domain-specific safety/validity restrictions; blocked solvers/parsers cannot be replaced with model memory |
| Statistics/Economics/Accounting/Business | calculations may be performed under approved contract; assumptions, currency/period and uncertainty disclosed; no professional advice |
| English/Bangla/Music/Arts | generative/language explanation may be unverified; do not claim proficiency/quality measurement without defined evaluation |
| History/Geography | specific dates, places and historical/geographic facts require approved sources; no source means ask for source or provide clearly labelled general overview |
| Law/Health & Sports/Psychology | educational concepts only; individualized legal/medical/psychological diagnosis or prescription blocked; authoritative sources/review for claims |
| Political Science/Sociology/Philosophy | separate empirical facts from normative reasoning; source claims require evidence; logical truth-table calculations require their own verifier |

The _NOTES_REQUIRED constant in AIEngine currently lists history, geography and biology but is not enforced. Owner decision required: either enforce source-required behavior for those subjects or remove the unused constant and preserve explicit unverified output.

## 9. Learner-facing labels

Labels must be localized and concise. Proposed Bengali/English examples:

| Mode | Bengali label | English label |
|---|---|---|
| VERIFIED_COMPUTATION | স্বাধীনভাবে যাচাইকৃত হিসাব | Independently verified calculation |
| CALCULATION_UNVERIFIED | হিসাব করা হয়েছে, তবে স্বাধীনভাবে যাচাই করা হয়নি | Calculated, not independently verified |
| APPROVED_SOURCE_GROUNDED | অনুমোদিত উৎসের ভিত্তিতে | Based on approved sources |
| LOCAL_REFERENCE_UNVERIFIED | স্থানীয় নোট পাওয়া গেছে; অনুমোদন যাচাই হয়নি | Local notes found; review status not verified |
| USER_MATERIAL_DERIVED | আপনার দেওয়া উপকরণের ভিত্তিতে | Based on material you provided |
| RETRIEVAL_ONLY | উৎস পাওয়া গেছে; উত্তর যাচাই হয়নি | Sources found; answer not verified |
| GENERAL_MODEL_UNVERIFIED | সাধারণ AI জ্ঞানের ভিত্তিতে; স্বাধীন যাচাই হয়নি | General AI knowledge; not independently verified |
| NO_APPROVED_EVIDENCE | অনুমোদিত উৎস পাওয়া যায়নি | No approved evidence found |
| CAPABILITY_UNAVAILABLE | প্রয়োজনীয় হিসাব/বিশ্লেষণ ব্যবস্থা এখন উপলভ্য নয় | Required capability is unavailable |
| BLOCKED | নিরাপত্তা/যাচাইয়ের কারণে ফল দেওয়া যাচ্ছে না | Result withheld for safety/verification |

A label must not be generated solely by the LLM. It is a deterministic projection of the evidence context.

## 10. Lesson output metadata

The lesson response should carry:
- evidence_mode;
- capability_status;
- verification_status;
- display_decision;
- source_refs;
- computation_refs;
- assumptions;
- output_completeness;
- warnings;
- registry snapshot digest when a capability ran.

The current _source_supported and _grounded booleans may remain as deprecated compatibility fields only during a migration window. They must not be the authoritative evidence contract.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| FB399-01 | BLOCKER | no-match fallback can generate final LLM calculation without approved capability |
| FB399-02 | HIGH | explicit subject selection forces domain_query and discards custom capability route |
| FB399-03 | HIGH | source_supported=true means only local reference exists, not approved source support |
| FB399-04 | HIGH | _grounded is always false; no structured evidence mode |
| FB399-05 | HIGH | _NOTES_REQUIRED is unused despite source-sensitive subjects |
| FB399-06 | HIGH | local-note lexical grounding cannot establish semantic entailment |
| FB399-07 | HIGH | evidence retrieval/audit modules are not integrated in main lesson path |
| FB399-08 | HIGH | general AI factual generation continues without local notes |
| FB399-09 | HIGH | no typed no-capability/blocked/unavailable result is preserved through lesson output |
| FB399-10 | MEDIUM | user-facing verification labels are not deterministically bound to receipts |

## 12. Acceptance gates

- [ ] Every request has an explicit intent and capability_required policy result.
- [ ] No-match behavior is intent-aware.
- [ ] Required calculations cannot silently fall back to general AI final answers.
- [ ] Subject selection does not erase capability selection.
- [ ] Evidence mode is a typed enum, not source_supported/grounded booleans.
- [ ] Local notes include provenance/review metadata before being called approved.
- [ ] Lexical overlap never upgrades to semantic truth verification.
- [ ] No approved evidence yields retrieval-only/no-evidence behavior for factual claims.
- [ ] Evidence modules are either integrated with a reviewed policy or explicitly marked unused.
- [ ] _NOTES_REQUIRED is enforced or removed after owner decision.
- [ ] AI model cannot upgrade evidence/verification/display status.
- [ ] Learner labels are generated from deterministic metadata.
- [ ] Blocked capability cannot be replaced by a different handler or general LLM computation.
- [ ] Lesson output carries source/computation refs and completeness status.

## 13. Status and next batch

D-01 remains PENDING. Intent-aware fallback, capability-unavailability semantics and lesson evidence modes are specified. The current lesson API may produce ungrounded general model lessons when no approved source or engine capability exists; that behavior must become explicit and task-sensitive before contract enforcement is released.

No prompts, code, models, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 400 — D-01 111-Identity Readiness Classification and Safe Enablement/Blocklist Matrix.**

- Assign per-identity route disposition, evidence mode, verification level, output budget and dependency profile.
- Identify which identities can enter initial shadow validation vs remain blocked.
- Define exact activation gates and kill-switch scope per contract.
- Keep all unapproved contracts non-executable.
- Documentation-only; no capability activation or code changes.
