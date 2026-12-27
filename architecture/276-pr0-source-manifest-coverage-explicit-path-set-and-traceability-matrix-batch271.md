# PR0 Source Manifest Coverage, Explicit Path Set and Commit-to-Report Traceability Matrix — Batch 271

**Document ID:** MINDLOOM-ARCH-276  
**Research batch:** 271  
**Status:** IN_RESEARCH / DRAFT — manifest coverage specification; no manifest file or parser created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 252–275

---

## 1. Executive result

This batch defines the minimum fixed source set and the dynamic test-source set required for a complete PR0 static inventory.

**Fixed required application/source files: 33**
- 25 subject engine modules;
- 8 central source modules covering factories, aliases, inheritance, shared registrations, registry tools, routing, validation and API/persistence.

**Test-source set:** all Git-tree paths under tests/ whose basename matches test_*.py, discovered from the exact commit's Git tree. The report must enumerate the complete set, not rely on a guessed file count or a working-tree glob. The exact baseline path list/count must be materialized by the first approved CI source-tree preflight; until then it is UNKNOWN.

The static report must distinguish:
- source declarations;
- router-selectable declarations;
- validator-supported declarations;
- directly executed test cases;
- test name/string references;
- generated regression templates;
- CI pass evidence;
- oracle correctness evidence.

These are different evidence classes and must never be collapsed into one "tested" field.

## 2. Fixed required application source manifest

### 2.1 25 subject engine modules

All 25 modules are required because GlobalCore maps all subjects to engine factories, even though only 14 modules contain direct capability declarations and 11 register shared discipline handlers.

| Subject ID | Path | Declaration role | Required extractors |
|---|---|---|---|
| astronomy | src/engines/astronomy_engine.py | direct | EX03, EX13 test relation |
| bangla | src/engines/bangla_engine.py | direct | EX03, EX13 |
| biology | src/engines/biology_engine.py | direct | EX03, EX13 |
| chemistry | src/engines/chemistry_engine.py | direct | EX03, EX13 |
| economics | src/engines/economics_engine.py | direct | EX03, EX13 |
| electronics | src/engines/electronics_engine.py | direct | EX03, EX13 |
| english | src/engines/english_engine.py | direct | EX03, EX13 |
| geography | src/engines/geography_engine.py | direct | EX03, EX13 |
| ict | src/engines/ict_engine.py | direct | EX03, EX13 |
| mathematics | src/engines/mathematics_engine.py | direct | EX03, EX13 |
| music | src/engines/music_engine.py | direct | EX03, EX13 |
| physics | src/engines/physics_engine.py | direct | EX03, EX13 |
| statistics | src/engines/statistics_engine.py | direct | EX03, EX13 |
| computer_science | src/engines/computer_science_engine.py | direct | EX03, EX13 |
| history | src/engines/history_engine.py | shared registration | EX04, EX13 |
| business_management | src/engines/business_management_engine.py | shared registration | EX04, EX13 |
| accounting_finance | src/engines/accounting_finance_engine.py | shared registration | EX04, EX13 |
| psychology | src/engines/psychology_engine.py | shared registration | EX04, EX13 |
| sociology_anthropology | src/engines/sociology_anthropology_engine.py | shared registration | EX04, EX13 |
| political_science | src/engines/political_science_engine.py | shared registration | EX04, EX13 |
| philosophy_ethics | src/engines/philosophy_ethics_engine.py | shared registration | EX04, EX13 |
| law | src/engines/law_engine.py | shared registration | EX04, EX13 |
| engineering | src/engines/engineering_engine.py | shared registration | EX04, EX13 |
| health_sports_science | src/engines/health_sports_science_engine.py | shared registration | EX04, EX13 |
| arts_design | src/engines/arts_design_engine.py | shared registration | EX04, EX13 |

The direct/shared role split is source-derived from GlobalCore and registration patterns. It is not a new architecture rule and must be recalculated if the exact source commit changes.

### 2.2 Eight central modules

| Path | Purpose | Extractors | Verified main SHA |
|---|---|---|---|
| src/engines/global_core.py | 25 subject factory map, 19 aliases, global subject identities | EX01, EX02 | 9837baf2bacd2a62941dbc33e211a4149b9768c4 |
| src/engines/source_grounded_subject_engine.py | inherited domain_query/knowledge_search declarations and source-grounded base behavior | EX05 | a6217f1daee10fbfa3767d2348fb65d12e329a9f |
| src/engines/demand_driven_subject_engine.py | demand-driven shared base/registration relationship context | EX05, EX18 import boundary | c7c86332a13e3eae19970c10f346ea555f179b51 |
| src/engines/cross_discipline_capabilities.py | 31 shared handler registrations and handler references | EX04 | b48e71213a02528628e29872dcb9fe585bd0d0ca |
| src/engines/engine_registry.py | three global shared callable tools | EX06 | 92ffa773d1ffc447bb87d98f334a791b5337991c |
| src/engines/question_router.py | router subject/capability map and allowed-subject values | EX07, EX08 | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b |
| src/engines/output_validator.py | validator allowlist and shared validator branches | EX09, EX10 | 8801dbb55406bb51b5f92f52933346db778960a6 |
| api/index.py | API request subject schema and persisted subject mapping | EX11, EX12 | c288ab37654eb93cd88c575644b135dcce62fdee |

Fixed application source manifest total: 25 + 8 = 33 files.

### 2.3 Runtime-backed modules explicitly excluded from static execution

The following modules must never be imported by the static parser:
- src/engines/capability_catalog.py;
- src/engines/library_readiness.py;
- scripts/audit_engine_dependencies.py;
- any subject engine module;
- api/index.py;
- any test module.

Some of these paths are read-only static source inputs because they are in the 33-file source set, but the parser reads them only as Git blob bytes and AST nodes. It must never import or execute them. The existing audit_engine_dependencies.py remains a separate runtime-backed audit tool and is not reused.

## 3. Test source manifest

### 3.1 Inclusion rule

The test-source manifest is derived from the exact Git tree:
- include every regular blob path under tests/ whose basename matches test_*.py;
- enumerate paths from the Git tree, not pathlib.glob over the working tree;
- include nested test directories if present;
- reject symlinks, submodules and unexpected object modes;
- sort by raw repository path bytes;
- record every path, Git blob SHA, raw SHA-256 and byte length;
- compare the resulting path set against the baseline test-source-set digest;
- if the set changes, report TEST_SOURCE_SET_DRIFT and require review.

This rule gives complete test-reference coverage while making new/deleted test modules visible. It is intentionally not a guessed hardcoded count. The exact baseline file count remains UNKNOWN until the approved Git-tree preflight enumerates the full tree.

### 3.2 Known critical test modules

These files were individually verified against main 58b2f5a... in prior source-map batches and must appear in the dynamic test-source set:

| Path | Main SHA | Primary extractor/use |
|---|---|---|
| tests/test_subject_engine_capability_matrix.py | cb4f2c9dfeade61b1159cb5dc80d9a144aadb279 | EX13 direct matrix; 55 literal cases |
| tests/test_engine_regression_200.py | 274753439b426dd227dc758f7b29ca58cb1c562c | EX14 eight templates, 200 generated cases |
| tests/test_cross_discipline_capabilities.py | 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98 | EX15 shared handler execution tests; 36 named tests |
| tests/test_engine_metamorphic_properties.py | 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa | EX16 metamorphic evidence; 8 named properties/tests |
| tests/test_chemistry_optional_adapters.py | 15ea9ae2bfd22a85d0596bc597076739f8a1408f | EX17 optional Chemistry adapter tests |
| tests/test_statistics_probability.py | b58480de444770135a6bdb62a794528ab9d13af5 | EX17 Statistics probability tests |
| tests/test_engine_edge_cases.py | 7fabf9c2abe20ea3f7beef9aa09314d70f868488 | EX13 edge-case execution references |
| tests/test_engine_input_contracts.py | 59bf7500421d4434290d91cb80926208cf1ce2ac | EX13 input contract references |
| tests/test_subject_engine_batch.py | 14be86edcba901e4d551e66210152cdebda64efa | EX13 subject batch references |
| tests/test_output_validator.py | 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44 | validator release policy references |
| tests/test_engine_lesson_context.py | 0435c309c9e894ab6a4b69d667394570959a4059 | lesson context/failure propagation references |
| tests/test_engine_dependency_audit.py | f9087852455aef59a09aaf5a5cc70d77eeddcc6e | runtime-backed negative-control test; parse only, never import |

This list is not asserted to be the complete tests/ tree. The Git-tree discovery rule remains authoritative.

## 4. Extractor registry and file-to-record mapping

| Extractor ID | Input file(s) | Output record kind(s) | Expected source-derived invariant |
|---|---|---|---|
| EX01 | global_core.py | SUBJECT_FACTORY | 25 unique factory subject keys |
| EX02 | global_core.py | SUBJECT_ALIAS | 19 unique literal aliases, no duplicate/cycle |
| EX03 | 25 subject modules | DIRECT_CAPABILITY | 27 direct declarations across 14 modules |
| EX04 | cross_discipline_capabilities.py + 11 shared subject modules | SHARED_REGISTRATION | 31 subject-qualified registrations across 11 subjects |
| EX05 | source_grounded_subject_engine.py + global_core.py + 25 modules + demand_driven_subject_engine.py | INHERITED_TEMPLATE, INHERITED_EXPANSION | two base declarations expanded to 50 subject-scoped rows |
| EX06 | engine_registry.py | GLOBAL_SHARED_TOOL | 3 global shared callable definitions |
| EX07 | question_router.py | ROUTER_ENTRY | 69 raw router entries as defined by the prior source audit |
| EX08 | question_router.py | ROUTER_ALLOWED_SUBJECT | 28 literal allowed subject values |
| EX09 | output_validator.py | VALIDATOR_ID | 19 explicit subject capability IDs |
| EX10 | output_validator.py | VALIDATOR_BRANCH | 3 explicit shared validator branches |
| EX11 | api/index.py | API_ALLOWED_SUBJECT | 27 request-schema subject values in the inspected source baseline |
| EX12 | api/index.py | PERSISTED_SUBJECT_MAPPING | 25 canonical subject IDs and general/science normalization rules |
| EX13 | all test modules | TEST_EXECUTION_REFERENCE | literal execute/route calls with subject/capability ownership |
| EX14 | test_engine_regression_200.py | REGRESSION_TEMPLATE | 8 literal templates; 200 generated test cases are not executed by parser |
| EX15 | test_cross_discipline_capabilities.py and any other discovered test module | SHARED_TEST_REFERENCE | 36 shared handler tests, with exact execution/reference classification |
| EX16 | test_engine_metamorphic_properties.py | METAMORPHIC_TEST_REFERENCE | 8 property/invariance references |
| EX17 | optional adapter and domain-specific tests | OPTIONAL_ADAPTER_TEST_REFERENCE | success-path vs dependency-unavailable status distinguished |
| EX18 | all included source/test modules | IMPORT_BOUNDARY_REFERENCE | static imports recorded as syntax only; no module imported |

Counts are regression assertions from prior source audits, not hardcoded parser output. If the source commit changes and counts differ, the parser must report the observed counts and a parity failure rather than force old values.

## 5. Cross-file ownership and traceability edges

Every record must be traceable across these relationships:

- GlobalCore factory → subject engine module.
- GlobalCore alias → canonical subject ID.
- Subject engine constructor → shared registration helper call.
- Shared registration tuple → subject-qualified capability record.
- Shared registration tuple → handler function definition.
- SourceGroundedSubjectEngine base declaration → GlobalCore subject factory → inherited subject expansion.
- EngineRegistry declaration → global shared tool record.
- Router subject/capability pair → subject-qualified declaration.
- Validator ID/branch → subject-qualified or shared record.
- API request subject → router/API canonical subject mapping.
- Persisted subject ID → canonical subject mapping.
- Test route/execute call → subject-qualified capability record.
- Regression template → generated test-case count metadata.
- Test source file → exact Git blob/raw hash and source span.

No relationship may be inferred from a matching string alone if the grammar requires a parent/owner relationship. A string literal in a test name is a TEST_NAME_REFERENCE, not an execution test.

## 6. Commit-to-report traceability chain

The report must preserve this exact chain:

1. full commit SHA;
2. commit tree SHA;
3. tree entry path/mode/type/blob SHA;
4. raw blob bytes and raw SHA-256;
5. parser config/extractor ID;
6. AST node type and exact line/column span;
7. extracted record ID and semantic key;
8. relationship edge IDs;
9. invariant/finding IDs;
10. canonical report-content digest;
11. execution receipt digest.

For every extracted record, a reviewer must be able to navigate from report record ID to exact file and line span, fetch the blob at the pinned commit, and reproduce the extraction decision without importing MindLoom.

## 7. Baseline invariants to assert

| Invariant | Expected value | Evidence source |
|---|---:|---|
| Subject factories | 25 | GlobalCore |
| Subject aliases | 19 | GlobalCore |
| Direct capability declarations | 27 | 14 direct engine modules |
| Shared registrations | 31 | shared registration helper + 11 subject modules |
| Inherited templates | 2 | SourceGroundedSubjectEngine |
| Inherited expansions | 50 | 2 × 25 subject factories |
| Global shared callable tools | 3 | EngineRegistry |
| Total subject-specific declarations | 58 | 27 + 31 |
| Raw registration rows | 111 | 58 + 50 inherited + 3 global shared |
| Router entries | 69 | QuestionRouter |
| Router allowed-subject values | 28 | QuestionRouter |
| Validator subject IDs | 19 | OutputValidator |
| Validator shared branches | 3 | OutputValidator |
| API request subject values | 27 | api/index.py |
| Persisted canonical subject IDs | 25 | api/index.py |
| Direct capability matrix cases | 55 | subject capability matrix |
| Declared direct capabilities absent from direct matrix | 3 | source vs direct matrix |
| Regression templates | 8 | regression test file |
| Generated regression cases | 200 | 8 × 25 |
| Shared handler tests | 36 | shared capability tests |
| Metamorphic tests | 8 | metamorphic test file |

The total 111 raw registration rows is a source-inventory convention. It must not be confused with 111 independent algorithms or 111 subject-specific declarations. Global shared tools and inherited knowledge operations are distinct record kinds.

The test-source-set count, total number of discovered test files and complete test-reference count remain UNKNOWN until the Git tree is enumerated.

## 8. Exclusions and evidence that must remain separate

- The 655-test CI result is an execution receipt, not a source record. Its raw log has 654 parsed named test lines; this discrepancy remains unresolved.
- The topic-benchmark job was skipped; this must be represented as SKIPPED, not PASS.
- The 55 direct matrix cases do not cover all 58 direct/shared declarations.
- The 200 regression cases are generated from eight templates; the parser records templates and expected expansion only.
- The 36 shared handler tests are execution test evidence, not independent oracle evidence.
- The 8 metamorphic tests prove selected invariants, not absolute correctness.
- No A1 independent oracle receipt or measured resource budget is established by the CI run.

## 9. Source-set drift rules

- A changed commit SHA always creates a new source snapshot.
- A changed blob SHA under the same path is source drift.
- A new/deleted test_*.py path changes the test-source-set digest and must produce TEST_SOURCE_SET_DRIFT.
- A new subject engine file without a matching GlobalCore factory is an orphan-module finding.
- A GlobalCore factory pointing to a missing module is a fatal source-map mismatch.
- A new direct capability changes declaration counts and requires review; do not auto-expand router/validator policy.
- A new shared registration changes 31-handler baseline and requires source review.
- A deleted or renamed test file changes test reference evidence; it does not imply capability removal.
- An unsupported syntax change marks the affected extractor PARTIAL; never silently omit a record.

## 10. Next batch

**Batch 272 — PR0 Static Parser Source-Span Semantics, Unicode Columns and Raw Blob Mapping.**

- Define Python AST UTF-8 byte-column vs Unicode character-column behavior.
- Specify exact source slicing from raw Git blob bytes to AST spans without CRLF/LF ambiguity.
- Define line-ending and Unicode/Bengali fixture coverage.
- Define inherited/shared record multi-span provenance and stable source locator IDs.
- Documentation-only; no parser, manifest, tests or source changes.
