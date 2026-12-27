# D-04 Subject Registry and Alias Normalization Audit: Canonical IDs, Collisions and API/Router Drift — Batch 304

**Document ID:** MINDLOOM-ARCH-309  
**Research batch:** 304  
**Status:** IN_RESEARCH / DRAFT — source and test-reference audit; no registry or API change  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 238, 266, 304, 305 and 226

---

## 1. Executive result

The current repository has 25 canonical subject engine IDs and 19 aliases in GlobalCore, but it does not have one shared SubjectRegistry consumed by every layer.

The current accepted-name sets differ:
- GlobalCore: 25 canonical engine IDs + 19 aliases; plus separate global AI subjects general and science.
- QuestionRouter: 28 values = 25 canonical engine IDs + math + general + science. It does not accept the other 18 GlobalCore aliases.
- API LessonRequest: 27 values = 25 canonical engine IDs + general + science. It rejects all 19 aliases, including math.
- Persistence subject allowlist: 25 canonical engine IDs only; unknown values become general.
- library_health query: canonical engine IDs only; aliases are rejected.

There is also an unreachable normalization branch: QuestionRouter checks the model-returned subject against _ALLOWED_SUBJECTS before it attempts to map geo to geography. Since geo is not in _ALLOWED_SUBJECTS, geo is converted to general and the later geo branch cannot run.

**D-04 conclusion:** the recorded recommendation (versioned exact SubjectRegistry, exact aliases only, no fuzzy matching) addresses a real cross-layer drift problem. The current code does not implement that single registry. D-04 remains PENDING.

## 2. Source snapshot and files

Main branch verified at commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443, tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- src/engines/global_core.py — blob SHA 9837baf2bacd2a62941dbc33e211a4149b9768c4;
- src/engines/question_router.py — blob SHA 73ffaa5a51ca28481b00d205ad241b0b1187cf4b;
- api/index.py — blob SHA c288ab37654eb93cd88c575644b135dcce62fdee;
- tests/test_global_core_manifest.py — blob SHA 9f719915ef06301b02635a7e9602065b0d8ec101;
- tests/test_question_router.py — blob SHA 758bf37f610225b7748d20e751b7f22721d224d1;
- tests/test_vercel_api.py — blob SHA b998a84850a28334ef4d3602b19860d061382d97.

No source module or test was imported/executed during this audit.

## 3. Canonical subject IDs

GlobalCore._ENGINE_MODULES contains 25 canonical subject IDs:

astronomy, bangla, biology, chemistry, economics, electronics, english, geography, ict, mathematics, music, physics, statistics, history, computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design.

GlobalCore._GLOBAL_AI_SUBJECTS is a separate tuple containing general and science. These are not dedicated subject-engine factory keys.

The 25 engine IDs and 2 global AI subject IDs should remain distinct concepts in a future registry, even if one public SubjectRef schema represents both with an explicit subject_kind.

## 4. GlobalCore alias table

GlobalCore._ALIASES contains 19 exact alias entries:

| Alias | Canonical subject |
|---|---|
| math | mathematics |
| geo | geography |
| environment | geography |
| computer/ict | ict |
| song | music |
| songs | music |
| business | business_management |
| management | business_management |
| accounting | accounting_finance |
| finance | accounting_finance |
| sociology | sociology_anthropology |
| anthropology | sociology_anthropology |
| politics | political_science |
| philosophy | philosophy_ethics |
| ethics | philosophy_ethics |
| health | health_sports_science |
| sports science | health_sports_science |
| arts | arts_design |
| design | arts_design |

GlobalCore.capability_manifest and GlobalCore.route apply:
1. str(subject or "");
2. strip();
3. lower();
4. exact lookup in _ALIASES;
5. exact factory lookup.

There is no fuzzy matching in this path. There is no Unicode normalization, repeated-internal-whitespace normalization or locale-aware resolution in this path. The exact alias "sports science" works only when the input matches after outer strip/lower; other whitespace variants are not normalized to it.

## 5. QuestionRouter accepted values and normalization

QuestionRouter._ALLOWED_SUBJECTS contains 28 values:
- all 25 canonical engine IDs;
- math;
- general;
- science.

It does not include the remaining 18 GlobalCore aliases.

The response handling order is:
1. convert model output subject to string, strip and lowercase;
2. if not in _ALLOWED_SUBJECTS, replace with general;
3. later map math to mathematics;
4. later map geo to geography.

Because geo is absent from _ALLOWED_SUBJECTS, step 4 is unreachable for model output "geo". This is a real control-flow inconsistency.

The other 18 GlobalCore aliases also fail the allowed-subject check and are converted to general. This is not fuzzy rejection; it is a narrower allowlist.

## 6. API request schema and persistence

### 6.1 LessonRequest

api/index.py LessonRequest.subject uses a regular expression with 27 accepted values:
- 25 canonical subject IDs;
- general;
- science.

It does not accept any of the 19 GlobalCore aliases, including math and geo.

Therefore the later _create_lesson code that checks selected_subject == "math" is not reachable from a normal validated LessonRequest with subject="math". The same is true for other aliases: they are rejected by Pydantic before _create_lesson.

The API's strict canonical-only behavior may be intentional, but it is not declared as a shared registry policy.

### 6.2 Explicit subject selection

In _create_lesson:
- selected_subject comes from the validated request;
- if not general, it overwrites the router's detected subject;
- if selected_subject is one of GlobalCore.subjects, it forces domain_query with the complete original question;
- otherwise it clears engine_capability and engine_payload.

Because the request model only accepts canonical engine IDs or the two global subjects, GlobalCore aliases are not used by this explicit-selection branch.

### 6.3 Persistence allowlist

Before writing learning_sessions and activity_events, the API maps subject through a literal set of the 25 canonical engine IDs. Any other value becomes general.

This is a separate handwritten list. It is currently aligned to the 25 canonical engine keys but can drift independently from GlobalCore and the request regex.

### 6.4 library_health

The library health endpoint lowercases the optional subject query and checks it directly against GlobalCore.subjects. It does not call the GlobalCore alias resolver. Thus an alias accepted by GlobalCore.route, such as math or geo, is rejected by library_health.

## 7. Accepted-set parity matrix

| Layer | Canonical 25 | general/science | 19 aliases | Notes |
|---|---:|---:|---:|---|
| GlobalCore factory map | 25 | no | n/a | canonical engine IDs only |
| GlobalCore alias resolver | resolves to 25 | separate global subjects | 19 | exact alias map |
| QuestionRouter allowlist | 25 | 2 | 1 of 19 (math) | geo branch unreachable |
| LessonRequest regex | 25 | 2 | 0 | aliases rejected at API boundary |
| Persistence allowlist | 25 | maps others to general | 0 | literal 25-subject copy |
| library_health | 25 | no | 0 | direct factory-key membership |

The matrix describes accepted textual identifiers and resolution behavior, not all possible internal callers.

## 8. Test evidence and gaps

### Existing tests inspected

tests/test_global_core_manifest.py:
- verifies a manifest for mathematics;
- verifies the math alias maps to mathematics;
- verifies unknown subject fails closed;
- does not enumerate all 19 aliases or detect alias collisions.

tests/test_question_router.py:
- includes math subject responses and calculation routing;
- does not include a geo alias test;
- does not test the other 18 GlobalCore aliases;
- does not assert parity against GlobalCore or API subject values.

tests/test_vercel_api.py is a small entrypoint/API test file and does not provide an exhaustive 25-subject/19-alias contract matrix.

### Missing evidence
- no table-driven test over all 25 canonical IDs and 19 aliases;
- no shared canonicalization test across GlobalCore, QuestionRouter, LessonRequest, library_health and persistence;
- no explicit tests for Unicode/case/whitespace policy;
- no collision test for alias mapping to more than one subject;
- no test that invalid subject input fails closed rather than silently becoming general, where the user explicitly selected a subject;
- no test that persisted subject equals the exact canonical subject selected by the trusted registry.

## 9. Normalization and identity risks

1. **Silent fallback risk:** QuestionRouter converts unknown subject output to general. This is acceptable only for automatic model classification; it is not appropriate for an explicit learner-selected subject.
2. **Alias drift:** 19 aliases exist in GlobalCore, but only math is accepted by QuestionRouter and none are accepted by the LessonRequest schema.
3. **Dead code:** geo normalization occurs after an allowlist that excludes geo.
4. **Persistence drift:** the API has a separate 25-subject literal set.
5. **Endpoint inconsistency:** library_health rejects aliases that GlobalCore itself accepts.
6. **Whitespace ambiguity:** GlobalCore performs outer strip/lower but no canonical Unicode or internal whitespace policy.
7. **Global AI distinction:** general/science are not subject engine factories; a future registry must represent them distinctly.
8. **Historical persistence:** changing aliases or canonical IDs must not silently rewrite saved learning-session subject values.

## 10. Recommended SubjectRegistry contract

If D-04 is approved, one immutable/versioned registry should contain:
- canonical_subject_id;
- subject_kind = DEDICATED_ENGINE or GLOBAL_AI;
- module/factory reference (server-owned, never client-provided);
- exact alias list;
- alias lifecycle metadata;
- display labels and localization metadata kept separate from identity;
- registry_version;
- normalization_policy_version;
- collision/uniqueness validation.

Resolution contract:
1. require text input at external boundaries;
2. apply only explicitly approved Unicode normalization (recommend NFC) and outer whitespace trim;
3. apply case normalization only if approved for these ASCII identifiers;
4. do not collapse arbitrary internal whitespace or punctuation unless a specific alias maps it;
5. exact canonical ID match first;
6. exact alias match second;
7. require exactly one canonical target;
8. reject unknown/ambiguous values at explicit-selection boundaries;
9. automatic classifier fallback to general must be explicit and carry a reason code;
10. preserve raw input, resolved canonical ID, matched alias and registry version in the route receipt.

The registry must not use fuzzy string similarity, embeddings or LLM output to resolve identity after the model response has been validated.

## 11. Migration requirements

- preserve the current 25 canonical engine IDs;
- preserve the current 19 aliases as explicit compatibility entries until the owner approves removals;
- resolve geo consistently or remove the unreachable branch only under an approved change;
- decide whether public API should accept aliases or canonical IDs only; if canonical-only, return a clear validation error;
- generate request schema and persistence validation from the same registry;
- keep general/science separate from dedicated engine IDs;
- test all alias/canonical pairs and unknown values;
- audit historical database subject values before any migration;
- do not rewrite existing learning_sessions, skill_mastery, error_patterns or activity_events without a separate migration approval.

## 12. Findings

- SUBJ001 — no shared SubjectRegistry class is present in the inspected source paths; identities/allowlists are duplicated.
- SUBJ002 — GlobalCore defines 25 canonical engine IDs and 19 aliases.
- SUBJ003 — QuestionRouter accepts 28 values, only one of which is a GlobalCore alias (math).
- SUBJ004 — QuestionRouter's geo normalization branch is unreachable after allowlist rejection.
- SUBJ005 — LessonRequest accepts 27 values (25 canonical + general/science) and rejects all 19 aliases.
- SUBJ006 — persistence has a separate literal allowlist of 25 canonical engine IDs.
- SUBJ007 — library_health rejects GlobalCore aliases because it checks canonical factory keys directly.
- SUBJ008 — alias tests cover math only in the inspected test files; no full alias parity matrix exists.
- SUBJ009 — unknown automatic router subjects silently become general; explicit-selection behavior requires a distinct fail-closed policy.

## 13. Current status

- D-04: PENDING — technical drift confirmed; owner must decide exact registry/alias policy.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No SubjectRegistry, alias, API, persistence, test or source changes.

## 14. Next batch

**Batch 305 — D-05 Schema Dialect and Validation Compatibility Audit: Pydantic v2, JSON Schema 2020-12 and OpenAPI 3.1.2.**

- Verify current dependency and framework versions at the pinned source baseline.
- Separate Pydantic-generated JSON Schema compatibility from OpenAPI Schema Object compatibility.
- Identify validation/runtime support gaps, strictness, format assertions and code-generation constraints.
- Define an evidence-based compatibility matrix before D-05 approval.
- Documentation-only; no dependency, schema, code, tests or API changes.
