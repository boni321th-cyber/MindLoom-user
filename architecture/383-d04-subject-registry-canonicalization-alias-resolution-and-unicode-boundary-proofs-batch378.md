# D-04 SubjectRegistry Canonicalization, Alias Resolution and Unicode/Case Boundary Proofs — Batch 378

**Document ID:** MINDLOOM-ARCH-383  
**Research batch:** 378  
**Status:** IN_RESEARCH / DRAFT — subject identity and alias audit; no registry or UI changes  
**Application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 226, 238, 266, 306, 327 and 382

---

## 1. Executive result

D-04 remains PENDING. The current source has 25 canonical subject-engine IDs, two global-AI subject values and 19 exact aliases, but subject resolution is duplicated across GlobalCore, QuestionRouter, API validation and the frontend.

The current behavior is inconsistent:
- GlobalCore strips surrounding whitespace, lowercases and resolves all 19 aliases.
- QuestionRouter has a separate allowlist that includes only the math alias; its geo normalization branch is unreachable because geo is absent from that allowlist.
- API LessonRequest uses a case-sensitive Pydantic regex containing canonical subject IDs plus general/science, but not the 19 aliases. Its later strip/lower call occurs only after request validation.
- The frontend subject picker contains 14 of 25 canonical engine subjects plus general/science; 11 canonical subjects are not selectable in this UI.
- The persistence path stores a canonical subject value for recognized engine subjects and otherwise uses general, but the full remote SQL schema/data distribution is not verified here.

This is a real source-level parity gap. It does not prove a production user has submitted an unsupported alias or that a database row is corrupt.

## 2. Source evidence

| Source | Blob SHA | Relevant lines | Verified fact |
|---|---|---:|---|
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 8–56 | 25 engine IDs, general/science global values and 19 aliases |
| src/engines/global_core.py | same | 102–104, 129–131 | strips and lowercases input, then exact alias lookup |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | 58–62 | separate _ALLOWED_SUBJECTS set |
| src/engines/question_router.py | same | 131–143 | model-returned subject is stripped/lowercased and checked against its allowlist |
| src/engines/question_router.py | same | 190–195 | manually maps math and geo; geo cannot pass the preceding allowlist as currently written |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | 61–64 | LessonRequest.subject pattern accepts canonical IDs plus general/science, not aliases |
| api/index.py | same | 254–260 | selected subject is stripped/lowercased after Pydantic request validation |
| api/index.py | same | 315–338 | session subject is selected from the 25 canonical engine IDs; other values become general |
| app/page.tsx | f7d68ad56c91dab01ecaef646b1252cc7ca33fc1 | 538–555 | subject picker contains 14 engine options plus general/science |
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | 105–128 | catalogue accepts a subject string and relies on GlobalCore manifest resolution for aliases |

All line references are tied to the listed blob SHA. A changed main branch requires a fresh audit.

## 3. Canonical subject inventory

### 3.1 The 25 subject-engine IDs

| # | Canonical subject ID | Kind |
|---:|---|---|
| 1 | astronomy | subject_engine |
| 2 | bangla | subject_engine |
| 3 | biology | subject_engine |
| 4 | chemistry | subject_engine |
| 5 | economics | subject_engine |
| 6 | electronics | subject_engine |
| 7 | english | subject_engine |
| 8 | geography | subject_engine |
| 9 | ict | subject_engine |
| 10 | mathematics | subject_engine |
| 11 | music | subject_engine |
| 12 | physics | subject_engine |
| 13 | statistics | subject_engine |
| 14 | history | subject_engine |
| 15 | computer_science | subject_engine |
| 16 | business_management | subject_engine |
| 17 | accounting_finance | subject_engine |
| 18 | psychology | subject_engine |
| 19 | sociology_anthropology | subject_engine |
| 20 | political_science | subject_engine |
| 21 | philosophy_ethics | subject_engine |
| 22 | law | subject_engine |
| 23 | engineering | subject_engine |
| 24 | health_sports_science | subject_engine |
| 25 | arts_design | subject_engine |

### 3.2 Two global-AI subject values

- general
- science

These are not additional subject-engine factory IDs. They are accepted global-AI routing values and must remain a separate kind in any unified registry.

### 3.3 The 19 exact aliases in GlobalCore

| Alias input | Canonical subject | Notes |
|---|---|---|
| math | mathematics | short alias |
| geo | geography | short alias |
| environment | geography | semantic alias |
| computer/ict | ict | slash preserved |
| song | music | singular |
| songs | music | plural |
| business | business_management | short alias |
| management | business_management | short alias |
| accounting | accounting_finance | short alias |
| finance | accounting_finance | short alias |
| sociology | sociology_anthropology | partial-domain alias |
| anthropology | sociology_anthropology | partial-domain alias |
| politics | political_science | short alias |
| philosophy | philosophy_ethics | partial-domain alias |
| ethics | philosophy_ethics | partial-domain alias |
| health | health_sports_science | short alias |
| sports science | health_sports_science | phrase alias |
| arts | arts_design | short alias |
| design | arts_design | short alias |

All 19 map directly to a canonical engine ID in one lookup. No alias-to-alias chain is present in the inspected map.

## 4. Cross-layer parity matrix

| Layer | Canonical engine IDs | Global values | Aliases | Normalization | Result |
|---|---:|---:|---:|---|---|
| GlobalCore factory map | 25 | separate global tuple | 19 | strip + lower + exact map | widest direct-call acceptance |
| QuestionRouter allowlist | 25 | general/science | math only | strip + lower; math/geo special-case | alias mismatch; geo branch unreachable |
| API LessonRequest | 25 | general/science | 0 | case-sensitive regex before strip/lower | rejects aliases and uppercase/outer whitespace |
| Frontend picker | 14 | general/science | 0 | fixed option values | 11 engine subjects unavailable in this picker |
| Capability catalogue | 25 on demand | general/science | delegates to GlobalCore | selected strip/lower then GlobalCore alias map | returns canonical subject after alias resolution |
| Persistence payload | 25 allowlisted | fallback general | no explicit alias record | canonical subject value selected in API | stored subject is canonical or general; remote schema not verified |

### 4.1 Eleven canonical engine subjects absent from the inspected picker

- computer_science
- business_management
- accounting_finance
- psychology
- sociology_anthropology
- political_science
- philosophy_ethics
- law
- engineering
- health_sports_science
- arts_design

This is a frontend selection coverage issue, not evidence that the backend has no engines for these subjects.

### 4.2 Alias mismatch details

- GlobalCore accepts all 19 exact aliases.
- QuestionRouter accepts math through _ALLOWED_SUBJECTS and later maps it to mathematics.
- QuestionRouter contains a geo → geography branch, but geo is not in _ALLOWED_SUBJECTS, so the branch cannot be reached after the allowlist check.
- Other GlobalCore aliases are not accepted by QuestionRouter's own allowlist.
- API LessonRequest rejects all aliases before _create_lesson can strip/lower or call GlobalCore.
- Frontend does not send aliases; it uses fixed canonical option values.

A single central resolver is needed if aliases are intended to be accepted consistently. Whether all aliases should be public inputs is an owner policy decision, not a parser inference.

## 5. Case, whitespace, Unicode and punctuation boundaries

### 5.1 Current observed behavior

- GlobalCore uses str(...).strip().lower(). This accepts uppercase ASCII canonical values and removes surrounding whitespace for direct calls.
- QuestionRouter strips and lowercases model-returned subject values before allowlist checking.
- API Pydantic pattern is case-sensitive and does not permit surrounding whitespace; its later strip/lower is not reached for values rejected by the pattern.
- No explicit NFC/NFKC normalization or Unicode confusable handling was found in the inspected resolver code.
- All canonical IDs are lowercase ASCII snake_case.
- Aliases are ASCII strings; two contain spaces or punctuation (sports science and computer/ict).

### 5.2 Recommended boundary for owner review

A safe SubjectRegistry should distinguish canonical IDs from alias tokens:

**Canonical ID candidate grammar**
- lowercase ASCII only;
- start with a letter;
- remaining characters limited to lowercase ASCII letters, digits and underscore;
- no leading/trailing whitespace;
- no slash, hyphen, colon or internal space;
- exact membership in the versioned 25-ID registry.

**Alias token policy**
- preserve the 19 explicit alias spellings exactly in registry data;
- allow only aliases explicitly marked accepted at the relevant ingress;
- do not remove punctuation, collapse spaces, transliterate or fuzzy-match;
- optionally accept ASCII case variants after a documented ASCII-only lowercase step;
- preserve the original input token for audit;
- never treat a display label or Bangla subject name as an identifier.

**Unicode policy**
- recommended: reject non-ASCII identifier tokens at the subject-ID boundary rather than silently applying NFKC or transliteration;
- if internationalized aliases are later required, add explicit reviewed mappings with normalization version and confusable tests;
- do not use Unicode normalization to transform unknown text into a canonical subject.

These are recommendations, not approved D-04 behavior.

### 5.3 Why one generic normalizer is unsafe

Blindly applying lower(), casefold(), NFKC, punctuation removal and whitespace collapsing can merge inputs that should remain distinct or create unexpected aliases. A registry should perform a small, versioned sequence:
1. validate raw type and length;
2. reject control characters and forbidden code points;
3. apply only the approved outer-whitespace policy;
4. apply only the approved ASCII case policy;
5. exact-match canonical IDs;
6. exact-match approved alias tokens;
7. return one canonical identity or an explicit error.

No fuzzy matching.

## 6. SubjectRegistry design proposal (not approved)

One registry record per canonical identity:

| Field | Meaning |
|---|---|
| registry_version | Version of the complete subject/alias mapping |
| subject_id | Immutable canonical ASCII ID |
| subject_kind | SUBJECT_ENGINE or GLOBAL_AI |
| module_symbol | Code-owned module symbol for engine subjects; null for global AI |
| status | ACTIVE, DEPRECATED, BLOCKED or RESERVED |
| aliases | Exact alias records owned by this canonical subject |
| alias_policy | Accepted ingress scopes and case/whitespace policy |
| created_version | First registry version |
| deprecated_version | Optional deprecation marker |
| source_locator | Source file/symbol evidence |

Resolver result:
- input_raw;
- input_normalized (only if approved normalization occurred);
- canonical_subject_id;
- subject_kind;
- matched_by: CANONICAL or ALIAS;
- alias_used: nullable;
- registry_version;
- resolution_status;
- rejection_code.

Registry invariants:
- exactly 25 active SUBJECT_ENGINE records in the current source baseline;
- exactly two GLOBAL_AI records (general and science) unless an owner-approved change says otherwise;
- each accepted alias maps to exactly one canonical subject;
- no alias shadows a different canonical subject ID;
- no alias cycles or alias-to-alias chain;
- canonical IDs never change after release;
- aliases are not persisted as canonical subject IDs;
- registry generation is deterministic;
- no engine module is imported just to resolve a subject ID.

## 7. API, frontend and persistence compatibility

### 7.1 API ingress

- Keep the existing subject field during a compatibility period.
- Route it through one versioned SubjectRegistry resolver.
- Do not let the browser supply a handler/module/capability reference.
- Distinguish invalid subject, deprecated alias and global-AI subject in response policy.
- Do not silently convert an unknown explicit selection to general.
- API validation and GlobalCore must call the same resolver or consume its generated immutable projection.

The exact public behavior for aliases and invalid selections requires D-04 owner approval.

### 7.2 Frontend

- Generate subject options from the approved registry rather than a second hardcoded list.
- Include all 25 engine subjects only if product navigation approves exposing them.
- Keep general/science visibly separate from subject engines.
- Store canonical IDs as option values; localize only labels.
- If an alias is typed or imported from an older client, resolve it server-side and return the canonical ID.
- Never use Bangla display names as persistence keys.

The 11 missing options must not be added automatically in this research batch; UI availability is a product decision.

### 7.3 Persistence

The inspected API writes learning_sessions.subject and reads subject from sessions/mastery/weakness/recommendation records. It writes a canonical engine subject from an explicit allowlist or falls back to general.

Before migration:
- inspect exact SQL column types, constraints, RLS and distinct stored values;
- verify whether historical rows contain aliases, deprecated names or nulls;
- define canonicalization for existing rows;
- count unmappable/ambiguous values;
- use an additive versioned migration only after approval;
- retain the original raw value in an audit field if historical provenance is required;
- never rewrite all historical records based only on Python source aliases.

Live Supabase schema and historical row values remain NOT_VERIFIED in this batch.

## 8. Subject resolver test catalogue (design only)

| ID | Input class | Expected invariant |
|---|---|---|
| SUB001 | each of 25 canonical IDs | resolves to itself |
| SUB002 | each of 19 aliases | resolves to its exact declared target only where ingress policy allows |
| SUB003 | general/science | resolves as GLOBAL_AI, never SUBJECT_ENGINE |
| SUB004 | uppercase canonical ASCII | follows one approved case policy across all layers |
| SUB005 | outer whitespace | follows one approved whitespace policy across all layers |
| SUB006 | mixed internal whitespace | only exact alias token accepted; no collapsing |
| SUB007 | slash alias computer/ict | exact mapping only |
| SUB008 | unknown alias-like text | UNKNOWN_SUBJECT; no fuzzy fallback |
| SUB009 | empty/whitespace-only | INVALID_SUBJECT |
| SUB010 | non-string/null/object | INVALID_SUBJECT_TYPE |
| SUB011 | full-width/confusable Unicode | reject unless explicit reviewed alias exists |
| SUB012 | zero-width/control character | reject |
| SUB013 | alias that equals a canonical ID | registry build fails on collision |
| SUB014 | duplicate alias target ambiguity | registry build fails |
| SUB015 | alias cycle | registry build fails |
| SUB016 | unknown model-returned subject | explicit fallback/clarification policy; never accidental mismatch |
| SUB017 | API alias ingress | same resolver result as GlobalCore |
| SUB018 | frontend value | always canonical registry ID |
| SUB019 | persistence subject | canonical ID or approved GLOBAL_AI value only |
| SUB020 | registry version change | deterministic diff and compatibility review |

No test was created or executed.

## 9. D-04 decision questions

Owner approval must specify:
1. Are all 19 current aliases accepted at public API ingress, or are some internal compatibility aliases only?
2. Is ASCII case-insensitive matching accepted for aliases and canonical IDs?
3. Is outer whitespace trimmed or rejected at API boundaries?
4. Are non-ASCII identifiers rejected, with localized display labels kept separate?
5. Is general/science explicitly a GLOBAL_AI kind outside the 25 subject engines?
6. Should all 25 canonical subjects be exposed in the frontend picker now, or only after subject-specific product readiness?
7. Must legacy aliases be persisted for audit, or only canonical subject IDs plus an optional raw-input audit field?

No answer is inferred.

## 10. Findings and current status

- SUB001 — SUBJECT_RESOLUTION_DUPLICATED_ACROSS_LAYERS.
- SUB002 — GLOBALCORE_ALIAS_SET_EXCEEDS_ROUTER_ALLOWLIST.
- SUB003 — GEO_ALIAS_BRANCH_UNREACHABLE.
- SUB004 — API_REJECTS_GLOBALCORE_ALIASES.
- SUB005 — FRONTEND_SUBJECT_COVERAGE_14_OF_25.
- SUB006 — CASE_WHITESPACE_POLICY_INCONSISTENT.
- SUB007 — UNICODE_NORMALIZATION_POLICY_UNDEFINED.
- SUB008 — GLOBAL_AI_SUBJECT_KIND_NOT_SHARED_REGISTRY.
- SUB009 — SUBJECT_ALIAS_PERSISTENCE_POLICY_UNDEFINED.
- SUB010 — REMOTE_SUBJECT_DATA_NOT_VERIFIED.
- SUB011 — UNKNOWN_SUBJECT_FALLBACK_POLICY_INCONSISTENT.
- SUB012 — REGISTRY_VERSION_AND_DIGEST_NOT_DEFINED.

Current status:
- D-04: PENDING.
- D-01–D-14: PENDING.
- No SubjectRegistry, API validator, frontend picker, persistence schema or migration changed.
- No test, dependency, workflow, merge or deployment occurred.

## 11. References

- Document 226 — Canonical Capability Identity and Routeability Remediation.
- Document 238 — Owner Architecture Approval Record.
- Document 266 — Final Architecture Decision Pack.
- Document 327 — PR0 Source Manifest Handoff and Owner Decision Dependency Map.
- Source evidence table in this document binds exact main-branch blob identities.

## 12. Next batch

**Batch 379 — D-01 CapabilitySpec and Pydantic Input/Output Contract Coverage Audit.**

- Reconcile the 58 capability declarations and three shared tools against current CapabilitySpec, EngineCapability and EngineRegistry fields.
- Identify existing Pydantic v2 models, typed input/output coverage, model references and missing schema definitions.
- Separate declared required_fields from typed schema constraints and runtime validation.
- Define strict-model, schema projection and versioning acceptance gates without adding models or dependencies.
- Keep D-01 PENDING; documentation-only, no source, schema, test or dependency changes.
