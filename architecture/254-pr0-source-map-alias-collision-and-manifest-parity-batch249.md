# PR0 Static Parser Source Map, Alias Collision and Manifest Parity Acceptance Matrix — Batch 249

**Document ID:** MINDLOOM-ARCH-254  
**Research batch:** 249  
**Status:** IN_RESEARCH / DRAFT — source map and acceptance design; no parser/report/tests executed  
**Parent:** Document 253  
**Source baseline last recorded:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Executive result

This batch pins the source map for all 25 subject engine modules and identifies alias-boundary inconsistencies that a PR0 report must expose.

Confirmed source inventory:
- 25 subject engine modules in GlobalCore;
- 14 direct-capability modules with 27 CapabilitySpec declarations;
- 11 discipline-shared modules that call register_discipline_capabilities(self);
- 31 shared discipline registration tuples in one common helper;
- two inherited retrieval declarations expanded to 50 subject-scoped raw rows;
- 19 GlobalCore aliases;
- 3 global shared callables;
- 22 custom router subject/capability pairs;
- 19 validator subject allowlist names;
- 55 direct test references.

**New source finding:** QuestionRouter checks the model-produced subject against _ALLOWED_SUBJECTS before normalizing aliases. The later geo → geography branch is unreachable because geo is not in _ALLOWED_SUBJECTS. The math alias is allowed and then normalized; the other 18 GlobalCore aliases are not accepted by the router.

**API boundary:** LessonRequest accepts 25 canonical engine IDs plus science and general (27 values), but none of the 19 GlobalCore aliases. Persisted lesson subject values are restricted to the 25 canonical engine IDs; general/science/unknown values are stored as general.

## 2. Canonical source map — 25 subject engine modules

Line ranges below identify the observed constructor/declaration/registration area. The future AST generator must compute exact start/end line spans from the pinned source bytes rather than hardcode these line ranges.

### 2.1 Direct-capability modules (14 modules, 27 declarations)

| Subject | Source file | Source SHA-256 | Registration source lines | Direct declarations |
|---|---|---|---:|---|
| astronomy | src/engines/astronomy_engine.py | f1b1b8790513eb5b6bbaa377e79547ca064c829b | 31–36 | 1 |
| bangla | src/engines/bangla_engine.py | 41193fcea8ee63c511a19688ff113d1fbbd75fc0 | 22–27 | 1 |
| biology | src/engines/biology_engine.py | adc6aa59fbb49af3367d29867ca3fa83155e0079 | 51–57 | 1 |
| chemistry | src/engines/chemistry_engine.py | 8afcae3d504298c1fec81ede450db8128a73f0b4 | 160–164 | 3 |
| economics | src/engines/economics_engine.py | c244114af66e44cfce0943791c7216c437ffbbfb | 55–58 | 2 |
| electronics | src/engines/electronics_engine.py | 35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1 | 34–39 | 1 |
| english | src/engines/english_engine.py | cf2879ed7835e134c40cc1efd4f0cb05bb800ce8 | 32–37 | 1 |
| geography | src/engines/geography_engine.py | 04b64cf1428fe8717abe48d4bff39229d14d6014 | 82–94 | 2 |
| ict | src/engines/ict_engine.py | 1beb39a7851f794cff321f6fb0410d99ac65f372 | 100–104 | 3 |
| mathematics | src/engines/mathematics_engine.py | 8db1df8394f735d7994bba70dbd30a19f9165dc5 | 39–45 | 1 |
| music | src/engines/music_engine.py | 2906f41fa5e44e53241b10306664c77aee50ecf3 | 31–36 | 1 |
| physics | src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 | 76–84 | 3 |
| statistics | src/engines/statistics_engine.py | 7525f6e4e1c2d0e57bd9becbf7346369449e2f5e | 470–494 | 6 |
| computer_science | src/engines/computer_science_engine.py | 0f57e1e9f1076fb70486955cc912edf1387b95b6 | 11–21 | 1 |
| **Total** | **14 modules** |  |  | **27** |

### 2.2 Discipline-shared modules (11 modules, 31 declarations)

All 11 modules use the same constructor and registration pattern:
- subject-specific super().__init__(subject_id, display_name, version="0.1.0");
- register_discipline_capabilities(self);
- create_engine() returns the subject engine.

The observed registration lines are 3–14 in each module (import, constructor, registration call and factory).

| Subject | Source file | Source SHA-256 | Registration source lines | Shared declarations |
|---|---|---|---:|---:|
| history | src/engines/history_engine.py | af35bcd4e80887f29f975afae1d15c7823c98b45 | 3–14 | 2 |
| business_management | src/engines/business_management_engine.py | b44b86f5779aed4346a517fb4478320f84f6755c | 3–14 | 4 |
| accounting_finance | src/engines/accounting_finance_engine.py | a7eb75dbc40e4558dbf7a2c30b56e6ad50a82082 | 3–14 | 3 |
| psychology | src/engines/psychology_engine.py | ac2f7ac60c68b7ea81acfa517d1c8892df2ce80d | 3–14 | 3 |
| sociology_anthropology | src/engines/sociology_anthropology_engine.py | ef2135ee57de865a9a07baa873d76e0b6534415e | 3–14 | 3 |
| political_science | src/engines/political_science_engine.py | 73f5ceb2a338baa66e3e790b879d17ebc3fd5ec4 | 3–14 | 3 |
| philosophy_ethics | src/engines/philosophy_ethics_engine.py | 8afee32b3e01c76a590a92239f3a5f0d2e83482b | 3–14 | 3 |
| law | src/engines/law_engine.py | 9aa4c2616bafc59712a38daf4e465b9284099a3b | 3–14 | 2 |
| engineering | src/engines/engineering_engine.py | c4e6e7fd5a42eb9a59323446aabd216465ef8cfd | 3–14 | 3 |
| health_sports_science | src/engines/health_sports_science_engine.py | 1a5395f1c2b208769e1f4988f7dd5c65ca03af1e | 3–14 | 2 |
| arts_design | src/engines/arts_design_engine.py | cce08edf6cb8d9f2338d4f57befc0dbf6972ffcd | 3–14 | 3 |
| **Total** | **11 modules** |  |  | **31** |

Shared registration helper:
- File: src/engines/cross_discipline_capabilities.py
- SHA-256: b48e71213a02528628e29872dcb9fe585bd0d0ca
- register_discipline_capabilities starts at line 390;
- literal capabilities dictionary begins at line 394;
- registration loop/CapabilitySpec construction ends around line 479;
- 11 literal subject keys and 31 registration tuples.

### 2.3 Inherited and global shared source map

| Source | SHA-256 | Line range | Count |
|---|---|---:|---:|
| src/engines/source_grounded_subject_engine.py | a6217f1daee10fbfa3767d2348fb65d12e329a9f | 35–49 | 2 declarations × 25 subjects = 50 raw rows |
| src/engines/engine_registry.py | 92ffa773d1ffc447bb87d98f334a791b5337991c | 114–116 | 3 global shared callables |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 8–34 | 25 subject factory entries |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 36–56 | 19 aliases |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | 5–55 | 69 router entries |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | 58–63 | 28 allowed subject values |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | 11–? | 19 subject allowlist entries; branch spans parsed separately |
| api/index.py | c288ab37654eb93cd88c575644b135dcce62fdee | 61–63 | LessonRequest subject schema |
| api/index.py | c288ab37654eb93cd88c575644b135dcce62fdee | 324–330 | persisted subject allowlist |
| tests/test_subject_engine_capability_matrix.py | cb4f2c9dfeade61b1159cb5dc80d9a144aadb279 | 25 onward | 55 direct test case tuples |

The output validator's exact branch end line and the test case list's final line must be extracted from AST in the report; do not hardcode guessed end lines.

## 3. Alias and subject-boundary reconciliation

### 3.1 Four different normalization boundaries

| Boundary | Accepted values | Alias behavior |
|---|---|---|
| GlobalCore | 25 canonical engine IDs + 19 alias keys; global AI subjects general/science | all 19 aliases normalize to canonical IDs |
| QuestionRouter | 28 allowed values: 25 canonical + math + science + general | math is accepted; geo is not; later geo branch is unreachable |
| API LessonRequest | 27 values: 25 canonical + science + general | no GlobalCore aliases accepted |
| Persisted learning_sessions subject | 25 canonical engine IDs; all other values map to general | aliases and science do not persist as alias/global ID |

The same learner intent can therefore be accepted, normalized or rejected differently depending on the entry point. This is a contract drift, not a safe universal alias policy.

### 3.2 Confirmed unreachable geo normalization

QuestionRouter performs:
1. subject = normalized model output;
2. if subject not in _ALLOWED_SUBJECTS, subject = general;
3. later, if subject == math: mathematics; elif subject == geo: geography.

Because geo is absent from _ALLOWED_SUBJECTS, the geo branch cannot be reached for model output "geo". The branch is dead under the current allowlist. This is source-proven control-flow behavior.

### 3.3 Alias acceptance counts

- GlobalCore aliases: 19.
- Router accepts one alias key: math.
- Router does not accept 18 alias keys; geo is one of those 18 and its normalization branch is unreachable.
- API accepts zero of the 19 aliases.
- Persisted subject values accept zero alias keys.
- Router accepts science and general as global subjects; API accepts both; persisted subject maps them to general.

### 3.4 Alias collision and normalization invariants

The parser/report must check:
- alias key does not equal a canonical subject ID after trim/lower normalization;
- alias targets exactly one canonical subject;
- alias target is not another alias (no chains);
- normalized alias keys are unique;
- canonical IDs are unique;
- alias normalization is deterministic and case policy explicit;
- every accepted boundary value maps to one canonical subject or one global AI subject;
- router and API allowlists are projections of the approved registry, not separate handwritten definitions;
- persisted subject values are canonical IDs only, with explicit mapping for general/science;
- unknown subject never silently maps to a different academic discipline.

Semantic review is required for ambiguous aliases such as environment → geography. This is not a parser error; it is an owner registry decision.

## 4. Manifest-to-AST parity matrix

The report must compare two independent inventory views.

| Source category | AST extraction | Manifest-only runtime view | Parity rule |
|---|---|---|---|
| 25 subject factories | literal _ENGINE_MODULES keys | GlobalCore.subjects | exact set equality |
| 19 aliases | literal _ALIASES map | GlobalCore alias normalization calls | exact mapping equality |
| 50 inherited retrieval rows | base class templates × 25 subjects | capability_manifest per subject | two exact raw IDs per subject |
| 27 direct declarations | CapabilitySpec AST calls | capability_manifest rows | exact subject/capability/version/required fields |
| 31 shared declarations | literal helper map + 11 constructor bindings | capability_manifest rows | exact subject/capability/version/required fields |
| 3 global shared tools | EngineCapability registry definitions | EngineRegistry list | exact shared IDs/version/input/output field names |
| 69 router entries | literal nested dict | not required; parser snapshot is source truth | exact count and key/field parity |
| 28 router subjects | literal set | not required | exact set |
| 19 validator allowlist IDs | literal set | not required | exact set |
| 3 shared validator branches | explicit AST branch map | not required | exact branch IDs and line spans |
| 55 direct test references | literal cases list | CI artifact only if available | exact unique pair set; status unknown without CI |

### 4.1 Fields that can be compared exactly

- canonical subject ID;
- capability ID;
- capability version;
- required field names;
- subject-specific registration count;
- inherited registration count;
- global shared ID/version/field names.

### 4.2 Fields that require qualified comparison

- descriptions: direct declarations may use f-strings; preserve source expression and compare runtime string only if constructor binding is statically resolved.
- adapter_binding: runtime introspection output is not directly derivable from static AST; record runtime-only metadata and do not treat mismatch as missing capability.
- loader callable identity: AST can identify expression/name but cannot prove callable behavior without importing/executing; report static binding confidence separately.
- state: constructor defaults and runtime disable state may differ; report declaration state vs observed runtime state.
- resource profile and timeout: absent/unmeasured values must remain unknown, not inferred from function shape.

### 4.3 Parity failure semantics

- Missing in AST and runtime manifest: absent declaration finding.
- Present in AST, missing in manifest: registration/constructor path discrepancy.
- Present in manifest, missing in AST: dynamic/unresolved declaration; fail report completeness.
- Same subject/capability with different version or required fields: contract drift P0.
- Same bare capability across subjects: valid only as separate qualified identities unless explicit alias identity approved.
- Inherited rows: must be attributed to base class plus subject factory; not counted as local direct declaration.
- Shared handler function reused for multiple subject registrations: each subject-qualified registration remains distinct.
- Global shared callable repeated in per-subject catalogue projection: de-duplicate to one raw global record.

## 5. Cross-boundary subject test vectors

These are acceptance requirements for the future registry/parser tests, not executed tests.

| Input | GlobalCore expected | Router expected | API request expected | Persistence expected |
|---|---|---|---|---|
| mathematics | mathematics | mathematics | accept | mathematics |
| math | mathematics | normalize to mathematics | reject | never persisted as alias |
| geography | geography | geography | accept | geography |
| geo | geography | reject currently / fix by approved registry projection | reject | never persisted as alias |
| environment | geography currently | reject currently | reject | never persisted as alias |
| science | global AI subject | accept global subject | accept | map to general |
| general | global AI subject | accept global subject | accept | general |
| unknown string | unknown subject | normalize/fallback general | reject by schema | never persist as academic subject |
| uppercase MATHEMATICS | normalize to mathematics in GlobalCore | lower/normalize model output | reject by current lowercase regex | canonical only |

The future implementation should make each boundary consistent with D-04. Do not change current behavior during PR0.

## 6. Source-map completeness rules

A source-map record must include:
- source_commit;
- repository path;
- SHA-256 of exact source bytes;
- source role;
- subject ID if applicable;
- AST node type;
- start/end line and column;
- identifier;
- parent registration/function record;
- extraction method;
- static/dynamic status.

The 25 module map in Section 2 is a human-readable index only. The report generator must calculate all SHA and line ranges from pinned bytes.

The parser must detect:
- missing engine file;
- path points to a different module than GlobalCore factory;
- duplicate subject factory key;
- alias target absent;
- registration helper imported but not called;
- shared helper subject key with no engine module;
- engine constructor subject mismatch;
- capability declaration without subject owner;
- same subject/capability declared twice;
- AST/manifest mismatch;
- source SHA mismatch;
- stale baseline commit.

## 7. PR0 acceptance gate update

Add the following requirements to Document 252:
1. 25 source-map records match GlobalCore factory keys.
2. 14 direct modules and 11 shared modules are classified correctly.
3. Direct declarations sum to 27; shared helper tuples sum to 31.
4. 50 inherited rows are expanded from two base declarations across 25 subjects.
5. Total subject-scoped rows are 108; global shared rows are 3; total is 111.
6. Alias map contains 19 unique keys with canonical targets.
7. Router's geo normalization dead branch is reported.
8. API subject pattern contains 27 values and no GlobalCore aliases.
9. Persisted subject mapping has 25 canonical IDs and maps science/general to general.
10. AST and manifest inventory parity is exact for IDs, versions and required fields.
11. Dynamic or unsupported declarations are unresolved, never silently omitted.
12. All source hashes are bound to the exact source commit.

## 8. Owner decisions still pending

D-04 remains the owner decision for alias normalization and registry behavior. This batch does not authorize:
- adding geo or the other 18 aliases to the router;
- adding aliases to the API request schema;
- changing the persisted subject allowlist;
- changing environment → geography;
- adding a SubjectRegistry implementation;
- migrating subject IDs in stored sessions.

PR0 only reports the drift and proves inventory completeness.

## 9. Next batch

**Batch 250 — PR0 Static-vs-Runtime Manifest Parity Failure Model and Report Severity Matrix.**

- Define exact fail/warn/unknown severity for each parity mismatch.
- Separate source declaration errors, runtime manifest construction errors, policy drift, missing tests and unsupported dynamic registration.
- Define how a partial report is represented without implying full inventory completeness.
- Specify the source-commit refresh procedure before any future implementation branch.
- Documentation-only; no generator or tests until explicit owner approval.

## 10. Source evidence

- GlobalCore: SHA 9837baf2bacd2a62941dbc33e211a4149b9768c4; factories lines 8–34, aliases lines 36–56.
- QuestionRouter: SHA 73ffaa5a51ca28481b00d205ad241b0b1187cf4b; contracts lines 5–55, allowed subjects lines 58–63.
- API LessonRequest: SHA c288ab37654eb93cd88c575644b135dcce62fdee; request model lines 61–63, persisted subject mapping lines 324–330.
- Cross-discipline registry: SHA b48e71213a02528628e29872dcb9fe585bd0d0ca; helper lines 390–479.
- Inherited source engine: SHA a6217f1daee10fbfa3767d2348fb65d12e329a9f; base declarations lines 35–49.
- EngineRegistry: SHA 92ffa773d1ffc447bb87d98f334a791b5337991c; three shared entries lines 114–116.
- Output validator: SHA 8801dbb55406bb51b5f92f52933346db778960a6; allowlist starts line 11.
- Direct matrix test: SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279; direct cases start line 25.

No parser, report, tests or import guard were run. No source, dependency, CI, API, database, migration, merge or deployment changed.
