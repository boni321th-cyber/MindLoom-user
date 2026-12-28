# PR0 Gold Fixture Source-Span Register and Manual Review Protocol — Batch 330

**Document ID:** MINDLOOM-ARCH-335  
**Research batch:** 330  
**Status:** IN_RESEARCH / DRAFT — source-span register; no fixtures/tests created  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 274–283 and 329

---

## 1. Executive result

This batch fetched real source files from the pinned main commit and established line-bound source anchors for EX01–EX13, EX15 and EX17. Batch 331 subsequently recovered exact source locators for EX14 and EX16 (see Document 336). EX18 remains PARTIAL because the complete source/test tree is not yet available.

Confirmed:
- all 27 direct CapabilitySpec declarations across 14 engine files;
- the 31 shared registration tuples and 11 subject constructors;
- the 25 subject factory map, 19 aliases and global-AI subjects;
- the base engine/CapabilitySpec contract;
- the EngineRegistry definitions;
- router and validator policy maps;
- API subject schema and persistence mapping;
- direct capability matrix and shared-handler test helpers;
- optional chemistry adapter tests.

At the time of Batch 330, EX14 and EX16 were marked SOURCE_LOCATOR_PENDING. Batch 331 resolved both from exact-commit source evidence: EX14 is tests/test_engine_regression_200.py (8 top-level templates, 200 represented methods), and EX16 is tests/test_engine_metamorphic_properties.py (8 method definitions). See Document 336 for blob SHAs and exact line spans. These recoveries do not close EX18 or the full test-tree manifest.

All line ranges below are anchored to the exact blob SHA. They are evidence locators, not proof that the parser has passed those tests.

## 2. Gold fixture identity and minimization

### 2.1 Fixture record

Each gold fixture must record:
- fixture_id;
- extractor_id and detector_id(s);
- repository, commit SHA and root tree SHA;
- exact source path;
- Git blob SHA and raw SHA-256;
- source start/end line and UTF-8 byte offsets;
- AST node kind and parent/scope context;
- expected extracted record;
- expected binding/provenance edges;
- expected terminal classification;
- reviewer A/B identities and review states.

### 2.2 Minimization rules

- The canonical gold source is the complete pinned file bytes.
- A source-span excerpt is a derived artifact, not a replacement for the full source.
- For a unit fixture, include the smallest AST subtree plus the lexical scope/parent statements required to preserve the exact grammar.
- If an excerpt requires a synthetic wrapper (class/function/module), record the wrapper separately and mark the resulting fixture DERIVED_SYNTHETIC_CONTEXT.
- Never change a literal, identifier, indentation, tuple order, lambda default or control-flow ancestor while claiming the excerpt is source-exact.
- Keep original source offsets and excerpt-relative offsets separate.
- The parser's expected output must be independently authored from source review, not generated from parser output.

## 3. Extractor source-span register

### EX01 — GlobalCore factory map

| Field | Value |
|---|---|
| Source | src/engines/global_core.py |
| Blob SHA | 9837baf2bacd2a62941dbc33e211a4149b9768c4 |
| Source spans | lines 8–34 (_ENGINE_MODULES); lines 66–68 (_CORE_ENGINE_FACTORIES comprehension) |
| Gold content | 25 literal subject→module entries; exact one-generator dict comprehension |
| Positive fixture | EX01-GOLD-001 |
| Negative fixture | synthetic extra generator/filter/computed map |
| Status | LOCATED |

### EX02 — Aliases and global-AI subjects

| Field | Value |
|---|---|
| Source | src/engines/global_core.py |
| Blob SHA | 9837baf2bacd2a62941dbc33e211a4149b9768c4 |
| Source spans | line 35 (_GLOBAL_AI_SUBJECTS); lines 36–56 (_ALIASES) |
| Gold content | two global-AI subject strings and 19 alias→canonical entries |
| Positive fixture | EX02-GOLD-001 |
| Negative fixture | synthetic duplicate key/reassignment/alias mutation |
| Status | LOCATED |

### EX03 — Direct CapabilitySpec declarations

All 27 direct declarations are located in 14 engine files:

| Subject | Path | Blob SHA | CapabilitySpec line(s) |
|---|---|---|---|
| Astronomy | src/engines/astronomy_engine.py | f1b1b8790513eb5b6bbaa377e79547ca064c829b | 32 |
| Bangla | src/engines/bangla_engine.py | 41193fcea8ee63c511a19688ff113d1fbbd75fc0 | 23 |
| Biology | src/engines/biology_engine.py | adc6aa59fbb49af3367d29867ca3fa83155e0079 | 52 |
| Chemistry | src/engines/chemistry_engine.py | 8afcae3d504298c1fec81ede450db8128a73f0b4 | 161, 162, 163 |
| Economics | src/engines/economics_engine.py | c244114af66e44cfce0943791c7216c437ffbbfb | 56, 57 |
| Electronics | src/engines/electronics_engine.py | 35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1 | 35 |
| English | src/engines/english_engine.py | cf2879ed7835e134c40cc1efd4f0cb05bb800ce8 | 33 |
| Geography | src/engines/geography_engine.py | 04b64cf1428fe8717abe48d4bff39229d14d6014 | 86, 89 |
| ICT | src/engines/ict_engine.py | 1beb39a7851f794cff321f6fb0410d99ac65f372 | 101, 102, 103 |
| Mathematics | src/engines/mathematics_engine.py | 8db1df8394f735d7994bba70dbd30a19f9165dc5 | 40 |
| Music | src/engines/music_engine.py | 2906f41fa5e44e53241b10306664c77aee50ecf3 | 32 |
| Physics | src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 | 77, 78, 81 |
| Statistics | src/engines/statistics_engine.py | 7525f6e4e1c2d0e57bd9becbf7346369449e2f5e | 471, 474, 477, 480, 484, 488 |
| Computer Science | src/engines/computer_science_engine.py | 0f57e1e9f1076fb70486955cc912edf1387b95b6 | 12 |

Shared schema anchor:
- src/engines/demand_driven_subject_engine.py, SHA c7c86332a13e3eae19970c10f346ea555f179b51, lines 26–32 defines CapabilitySpec.
- Chemistry lines 158–164 are a compact positive constructor fixture with three direct declarations.

Fixture population: 27 source records; one per declaration, not one synthetic placeholder. Status: LOCATED.

### EX04 — Shared registration tuples, loop and default-bound lambda

| Field | Value |
|---|---|
| Source | src/engines/cross_discipline_capabilities.py |
| Blob SHA | b48e71213a02528628e29872dcb9fe585bd0d0ca |
| Source spans | lines 390–392 function/import; lines 394–477 literal capabilities dictionary; lines 478–482 loop and CapabilitySpec/lambda |
| Gold content | 31 tuple declarations, 11 subject keys, exact loop target and lambda default binding |
| Positive fixture | EX04-GOLD-001 |
| Negative fixture | A17/A18 default-bound lambda versus closure capture; A25–A35 loop mutations |
| Status | LOCATED |

Subject constructor call sites (each has class line 6, super call line 10, shared registration call line 11, factory line 14):

| Subject module | Blob SHA |
|---|---|
| src/engines/accounting_finance_engine.py | a7eb75dbc40e4558dbf7a2c30b56e6ad50a82082 |
| src/engines/arts_design_engine.py | cce08edf6cb8d9f2338d4f57befc0dbf6972ffcd |
| src/engines/business_management_engine.py | b44b86f5779aed4346a517fb4478320f84f6755c |
| src/engines/engineering_engine.py | c4e6e7fd5a42eb9a59323446aabd216465ef8cfd |
| src/engines/health_sports_science_engine.py | 1a5395f1c2b208769e1f4988f7dd5c65ca03af1e |
| src/engines/history_engine.py | af35bcd4e80887f29f975afae1d15c7823c98b45 |
| src/engines/law_engine.py | 9aa4c2616bafc59712a38daf4e465b9284099a3b |
| src/engines/philosophy_ethics_engine.py | 8afee32b3e01c76a590a92239f3a5f0d2e83482b |
| src/engines/political_science_engine.py | 73f5ceb2a338baa66e3e790b879d17ebc3fd5ec4 |
| src/engines/psychology_engine.py | ac2f7ac60c68b7ea81acfa517d1c8892df2ce80d |
| src/engines/sociology_anthropology_engine.py | ef2135ee57de865a9a07baa873d76e0b6534415e |

The 11 constructor sites plus the shared helper must be reviewed as one proof chain. The parser must not import or instantiate these classes.

### EX05 — Inheritance and subject ID propagation

| Source | Blob SHA | Relevant span |
|---|---|---|
| src/engines/demand_driven_subject_engine.py | c7c86332a13e3eae19970c10f346ea555f179b51 | lines 44–63 (class and constructor normalization/assignment) |
| src/engines/source_grounded_subject_engine.py | a6217f1daee10fbfa3767d2348fb65d12e329a9f | lines 19–40 (inheritance, super forwarding and base declarations) |
| src/engines/chemistry_engine.py | 8afcae3d504298c1fec81ede450db8128a73f0b4 | lines 158–164 (direct subclass constructor) |
| shared subject engine modules | SHAs in EX04 table | lines 6–14 each (shared registration subclass) |

Positive fixture: EX05-GOLD-001 combines the base chain and one direct subclass. EX05-GOLD-002 combines the base chain and one shared-registration subclass. Status: LOCATED.

### EX06 — EngineRegistry and EngineCapability

| Field | Value |
|---|---|
| Source | src/engines/engine_registry.py |
| Blob SHA | 92ffa773d1ffc447bb87d98f334a791b5337991c |
| Source spans | lines 15–23 EngineCapability; lines 93–117 local handlers and literal definitions; lines 118–120 register loop |
| Gold content | dataclass fields, three local handlers, three EngineCapability rows and exact registry.register loop |
| Positive fixture | EX06-GOLD-001 |
| Negative fixture | dynamic definitions list, wrong loop target, mutated list |
| Status | LOCATED |

### EX07 — Router contracts

| Field | Value |
|---|---|
| Source | src/engines/question_router.py |
| Blob SHA | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b |
| Source spans | lines 5–55 (_ENGINE_CONTRACTS) |
| Gold content | literal subject/capability contract map, required/optional field sets |
| Positive fixture | EX07-GOLD-001 |
| Negative fixture | dynamic nested value or computed set |
| Status | LOCATED |

### EX08 — Allowed subjects

| Field | Value |
|---|---|
| Source | src/engines/question_router.py |
| Blob SHA | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b |
| Source spans | lines 58–62 (_ALLOWED_SUBJECTS) |
| Gold content | 28 allowed-subject values |
| Positive fixture | EX08-GOLD-001 |
| Negative fixture | set comprehension/mutation |
| Status | LOCATED |

### EX09 — Validator capability map

| Field | Value |
|---|---|
| Source | src/engines/output_validator.py |
| Blob SHA | 8801dbb55406bb51b5f92f52933346db778960a6 |
| Source spans | lines 11–19 (_SUBJECT_ENGINE_CAPABILITIES) |
| Gold content | 19 subject-specific validator IDs |
| Positive fixture | EX09-GOLD-001 |
| Negative fixture | duplicate or computed member |
| Status | LOCATED |

### EX10 — Validator branches

| Field | Value |
|---|---|
| Source | src/engines/output_validator.py |
| Blob SHA | 8801dbb55406bb51b5f92f52933346db778960a6 |
| Source spans | lines 43–206 EngineOutputValidator.validate; line 178 fallback membership branch |
| Gold content | capability-specific branch chain and bounded fallback structural check |
| Positive fixture | EX10-GOLD-001 |
| Negative fixture | unrelated nested capability comparison |
| Status | LOCATED |

### EX11 — API LessonRequest schema

| Field | Value |
|---|---|
| Source | api/index.py |
| Blob SHA | c288ab37654eb93cd88c575644b135dcce62fdee |
| Source spans | lines 61–65 |
| Gold content | question bound, 27-value subject regex, level enum |
| Positive fixture | EX11-GOLD-001 |
| Negative fixture | nested/unsupported regex or changed accepted value |
| Status | LOCATED |

### EX12 — API persistence subject mapping

| Field | Value |
|---|---|
| Source | api/index.py |
| Blob SHA | c288ab37654eb93cd88c575644b135dcce62fdee |
| Source spans | lines 321–350; subject IfExp at lines 324–330; session/activity persistence at 331–349 |
| Gold content | canonical subject membership and general fallback |
| Positive fixture | EX12-GOLD-001 |
| Negative fixture | computed set member or changed fallback branch |
| Status | LOCATED |

### EX13 — Direct test execution references

| Source | Blob SHA | Span |
|---|---|---|
| tests/test_subject_engine_capability_matrix.py | cb4f2c9dfeade61b1159cb5dc80d9a144aadb279 | lines 11–23 helper; lines 25–138 direct cases |
| tests/test_cross_discipline_capabilities.py | 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98 | lines 14–25 helper forwarding; test call sites throughout class |

Positive fixtures: EX13-GOLD-001 and EX13-GOLD-002. Negative fixture: test name/string without route call. Status: LOCATED.

### EX14 — Regression template generator

**Status: LOCATED by Batch 331; see Document 336.** Exact source: tests/test_engine_regression_200.py, blob SHA 274753439b426dd227dc758f7b29ca58cb1c562c. Eight top-level for i in range(25) loops at lines 50–237 each contain one _register call, representing 200 dynamically installed unittest methods. The parser must report eight static templates and the literal expansion count only; it must not import the module, evaluate closures/f-strings or materialize the 200 methods.

### EX15 — Shared test helper methods

| Field | Value |
|---|---|
| Source | tests/test_cross_discipline_capabilities.py |
| Blob SHA | 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98 |
| Source spans | lines 10–25; run_tool at 14–19, fail_tool at 21–25 |
| Gold content | exact one-level forwarding to self.core.route with unchanged argument order |
| Positive fixture | EX15-GOLD-001 |
| Negative fixture | swapped/transformed arguments or second helper edge |
| Status | LOCATED |

### EX16 — Metamorphic test references

**Status: LOCATED by Batch 331; see Document 336.** Exact source: tests/test_engine_metamorphic_properties.py, blob SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa. Eight named test methods occupy lines 25–145 and cover scale, symmetry, permutation, translation and duplication invariants. These are metamorphic checks, not independent absolute oracles.

### EX17 — Optional adapter tests

| Field | Value |
|---|---|
| Source | tests/test_chemistry_optional_adapters.py |
| Blob SHA | 15ea9ae2bfd22a85d0596bc597076739f8a1408f |
| Source spans | lines 8–58; ChemPy lines 12–29, RDKit lines 31–41, Cantera lines 43–58 |
| Gold content | optional dependency presence/fallback branches and result assertions |
| Positive fixture | EX17-GOLD-001 |
| Negative fixture | optional dependency missing and malformed response |
| Status | LOCATED |

### EX18 — Import inventory

Scope: all required Python source and test files in the complete pinned manifest.

Known examples include:
- src/engines/global_core.py lines 1–6;
- src/engines/chemistry_engine.py imports of CapabilitySpec and SourceGroundedSubjectEngine;
- src/engines/engine_registry.py lines 1–10;
- api/index.py imports lines 1–30;
- test imports in tests/test_subject_engine_capability_matrix.py lines 1–8.

EX18 is a file-set extractor, not a single-span extractor. Final positive corpus depends on complete tree acquisition. Status: PARTIAL until the full manifest exists.

## 4. Candidate detector source anchors

| Detector | Real source anchor | Baseline status |
|---|---|---|
| CD001 CapabilitySpec call | 27 direct calls listed under EX03; shared constructor at cross_discipline_capabilities.py:479 | positive located |
| CD002 declare_capability call | demand_driven_subject_engine.py:65; source_grounded_subject_engine.py:35,42; direct engine constructors | positive located |
| CD003 EngineCapability call | engine_registry.py:113–117 | positive located |
| CD004 register_discipline_capabilities | cross_discipline_capabilities.py:390 and 11 shared engine modules:11 | positive located |
| CD005 register call | engine_registry.py:118–120 | positive located |
| CD006 _ENGINE_MODULES | global_core.py:8 | positive located |
| CD007 _CORE_ENGINE_FACTORIES | global_core.py:66–68 | positive located |
| CD008 _ALIASES | global_core.py:36 | positive located |
| CD009 _GLOBAL_AI_SUBJECTS | global_core.py:35 | positive located |
| CD010 shared capabilities dictionary | cross_discipline_capabilities.py:394–477 | positive located |
| CD011 registry definitions list | engine_registry.py:113–117 | positive located |
| CD020 _ENGINE_CONTRACTS | question_router.py:5–55 | positive located |
| CD021 _ALLOWED_SUBJECTS | question_router.py:58–62 | positive located |
| CD022 _SUBJECT_ENGINE_CAPABILITIES | output_validator.py:11–19 | positive located |
| CD023 capability equality branches | output_validator.py:61–178 | positive located |
| CD024 LessonRequest subject field | api/index.py:61–65 | positive located |
| CD025 subject membership IfExp | api/index.py:324–330 | positive located |
| CD030 route/execute in tests | subject matrix helper line 16; cross-discipline helper line 15/22 | positive located |
| CD031 execute/run_tool/fail_tool helper calls | subject matrix line 15; cross-discipline lines 14/21 | positive located |
| CD032 cases assignment | subject matrix line 26 | positive located |
| CD033 _register inside regression loop | EX14 locator pending | unresolved |
| CD034 test_* method definitions | subject matrix line 25 onward; cross-discipline line 27 onward; optional adapters line 12/31/43 | positive located |
| CD035 skip/skipIf/skipUnless markers | no positive marker found in inspected optional adapter file; full test tree pending | synthetic positive required |
| CD036 literal test capability strings | subject matrix lines 26–138; cross-discipline expected map lines 27–48 | positive located |
| CD040 tracked map/set mutator calls | no real positive located in inspected declaration files | synthetic positive required |
| CD041 tracked AugAssign | no real positive located in inspected declaration files | synthetic positive required |
| CD042 tracked deletion | no real positive located in inspected declaration files | synthetic positive required |
| CD043 dynamic import/introspection hint | global_core.py:59–63 contains dynamic module import inside lazy factory | positive located |
| CD044 tracked alias assignment | no real positive located in inspected source set | synthetic positive required |
| CD045 global/nonlocal tracked binding | no real positive located in inspected source set | synthetic positive required |
| CD046 conditional registration | no real positive located in inspected shared registration sites | synthetic positive required |
| CD047 relevant decorators | demand_driven_subject_engine.py:26 and engine_registry.py:15 dataclass decorators | positive located |
| CD048 dynamic/wildcard import hint | global_core.py:61 dynamic import; full wildcard-import scope pending | positive located for dynamic import |

"no real positive located" is not a claim that no such syntax exists anywhere in the repository. It means no positive example was established in the source subset fetched for this batch. A synthetic fixture is required for detector correctness until the complete tree is available.

## 5. Gold inventory fixture counts

The following expected populations are tracked independently:
- 25 subject factories;
- 19 aliases;
- 27 direct declarations;
- 31 shared registration tuples;
- 50 inherited subject expansions;
- 3 global shared tools;
- 69 router entries;
- 28 allowed-subject values;
- 19 validator subject-specific IDs;
- 3 validator shared branches;
- 55 direct matrix references;
- 8 regression templates / 200 represented generated cases;
- 36 shared-handler test methods;
- 8 metamorphic references.

The 27 direct declaration line locators and 31 shared tuple source records are confirmed. The regression and metamorphic source locators remain pending. Counts are not summed across unlike populations.

## 6. Manual review protocol

### Reviewer A — source-first inventory

- fetches the pinned raw blob;
- reads the source without running the parser;
- records candidate spans and expected fields;
- records all relevant parent scopes and binding sources;
- signs off each gold record or marks it disputed.

### Reviewer B — independent verification

- does not use parser output to author the expected record;
- checks source path/blob SHA/byte offsets;
- independently confirms exact field mapping, handler binding and relationships;
- checks that negative/unsupported syntax is not falsely resolved;
- records agreement or a dispute.

### Dispute resolution

- preserve both reviewer notes;
- do not auto-resolve by majority or parser output;
- require a third qualified reviewer only for unresolved semantic/source-ownership disputes;
- version the gold record after resolution;
- keep the prior record and its status in history.

### Approval requirements

A fixture is GOLD_APPROVED only if:
- source identity matches pinned tree;
- source span is exact;
- expected output is independent of parser;
- both reviewers agree;
- extractor/detector versions are fixed;
- no runtime code was executed.

## 7. Source locator gaps and blockers

- EX14 and EX16 source locators are resolved in Batch 331 / Document 336.
- CD033 now has an exact _register source locator in tests/test_engine_regression_200.py:38–46 and eight loop sites at lines 50–237.
- CD035 has no real skip-marker positive in the inspected optional test file.
- CD040–CD042 and CD044–CD046 have no real positive mutation/alias/control-flow examples in the inspected subset; synthetic positives are required.
- EX18 full import inventory requires the full source tree.
- The complete Git tree remains unavailable through the current connector.

These are explicit source-scope blockers. Do not invent filenames or fixture IDs that imply a real source location.

## 8. Current status

- Pinned main commit/tree unchanged in this batch.
- EX01–EX17 have source locators (EX14 and EX16 recovered in Batch 331 / Document 336).
- EX18 remains PARTIAL pending full tree and complete Python source/test manifest.
- 27 direct CapabilitySpec source lines identified across 14 modules.
- 31 shared registration tuples and 11 shared subject call sites located.
- 33 detector rules remain defined; no new detector rule is added.
- No gold fixture file, test, parser or implementation was created.
- Source manifest remains PARTIAL.
- PR0 implementation remains NOT AUTHORIZED.

## 9. Next batch

**Batch 331 — PR0 Missing Gold Locator Investigation and Full Test-Tree Discovery Recovery.**

- Continue source-path investigation for EX14 regression templates and EX16 metamorphic references without guessing filenames.
- Search source documentation, workflow references and test registration patterns for exact path evidence.
- Determine whether these records were stale/renamed, moved, deleted or outside the current 61-file minimum.
- Define a safe tree-recovery fallback if the connector still cannot enumerate directories.
- Documentation-only; no parser, tests, fixtures, source, workflow, dependencies, database, merge or deployment changes.
