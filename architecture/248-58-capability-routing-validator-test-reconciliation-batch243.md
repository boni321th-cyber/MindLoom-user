# 58-Capability Declaration, Router, Planner, Validator and Test Reconciliation — Batch 243

**Document ID:** MINDLOOM-ARCH-248  
**Research batch:** 243  
**Status:** IN_RESEARCH / DRAFT — source reconciliation only; no tests executed  
**Source branch:** `main`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Scope:** All 25 engine module declarations, 31 shared discipline registrations, QuestionRouter contracts, capability catalogue, TaskPlanner, ExecutionOrchestrator, EngineOutputValidator and the direct capability matrix test file.

---

## 1. Executive result

This batch reconciles four different states that must not be conflated:

1. **Declared:** present in an engine manifest or registry.
2. **Router-selectable:** represented in `QuestionRouter._ENGINE_CONTRACTS` and capable of passing its grounding checks.
3. **Validator-supported:** accepted by `EngineOutputValidator` and given at least a structural release policy.
4. **Directly tested:** represented by a case in `tests/test_subject_engine_capability_matrix.py`.

The source inspection confirms:

- **58 subject-specific capability declarations:** 27 direct engine capabilities plus 31 shared registrations across 11 disciplines.
- **25/25 subject engine modules** are mapped by GlobalCore.
- The router contains 22 subject-capability contract entries (21 unique capability IDs because Bangla and English both declare `text_profile`), plus inherited query entries.
- Five direct subject capabilities are absent from router contracts: `python_static_analysis`, `frequency_table`, `pearson_correlation`, `probability_distribution`, and `hypothesis_test`.
- None of the 31 shared discipline handlers appears in the router contract map.
- The output validator allowlist contains 19 IDs. Six router-exposed subject capability IDs are missing from it: `ohms_law`, `kepler_orbital_period`, `text_profile` (two subject declarations), `midi_pitch_frequency`, and `one_sample_t_test`. In addition, inherited `knowledge_search` is not accepted by the validator.
- Two validator IDs are not explicit router capability choices: `frequency_table` and `pearson_correlation`.
- The direct matrix has 55 cases. Three declared capabilities are absent: Chemistry `molecule_analysis`, Chemistry `chemical_equilibrium`, and Statistics `one_sample_t_test`.
- The 55-case matrix calls `GlobalCore.route` directly. It does not exercise QuestionRouter → TaskPlanner → ExecutionOrchestrator → EngineOutputValidator.
- A concrete impossible route contract exists for `electronics:ohms_law`: the router requires all three fields, rejects null values during grounding, while the handler requires exactly two non-null values. No payload can satisfy both policies.

**Result:** declaration coverage is not integrated learner-route coverage. Current source has material reachability, validation-parity and test-layer gaps. No capability is certified production-ready by this reconciliation.

## 2. Source inventory and declaration counts

### 2.1 25 subject engine modules

GlobalCore maps 25 subject IDs to dedicated engine modules:

astronomy, bangla, biology, chemistry, economics, electronics, english, geography, ict, mathematics, music, physics, statistics, history, computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design.

### 2.2 27 direct capability declarations

| Subject | Direct declarations |
|---|---|
| astronomy | kepler_orbital_period |
| bangla | text_profile |
| biology | dna_sequence_analysis |
| chemistry | molecule_analysis, reaction_balance, chemical_equilibrium |
| economics | market_equilibrium, price_elasticity |
| electronics | ohms_law |
| english | text_profile |
| geography | great_circle_distance, spherical_polygon_area |
| ict | base_conversion, truth_table, boolean_expression_truth_table |
| mathematics | linear_equation |
| music | midi_pitch_frequency |
| physics | projectile_motion, linear_kinematics, work_and_energy |
| statistics | descriptive_statistics, frequency_table, pearson_correlation, probability_distribution, hypothesis_test, one_sample_t_test |
| computer_science | python_static_analysis |
| **Total** | **27 subject declarations** |

### 2.3 31 shared discipline registrations

The complete 31-handler list and per-handler source findings are in Document 247. These are registered through `register_discipline_capabilities` and are declared by the 11 broad engines. They are not a separate curriculum or topic catalogue.

**Total subject-specific declarations: 27 + 31 = 58.**

Each subject engine also inherits `domain_query` and `knowledge_search` from `SourceGroundedSubjectEngine`. Those 50 raw manifest rows (two per engine) are not 50 distinct calculation algorithms; each pair points to the shared knowledge-search handler.

## 3. Router contract reconciliation

File: `src/engines/question_router.py`, SHA `73ffaa5a51ca28481b00d205ad241b0b1187cf4b`.

### 3.1 Router-exposed direct subject contracts

The map exposes 22 subject/capability pairs (21 unique IDs):

- Mathematics: linear_equation
- Physics: projectile_motion, linear_kinematics, work_and_energy
- Chemistry: molecule_analysis, reaction_balance, chemical_equilibrium
- Biology: dna_sequence_analysis
- Geography: great_circle_distance, spherical_polygon_area
- ICT: base_conversion, truth_table, boolean_expression_truth_table
- Economics: market_equilibrium, price_elasticity
- Statistics: descriptive_statistics, one_sample_t_test
- Electronics: ohms_law
- Astronomy: kepler_orbital_period
- English: text_profile
- Bangla: text_profile
- Music: midi_pitch_frequency

The router map also declares `domain_query` for all subjects, but omits inherited `knowledge_search` for Mathematics, Physics and Chemistry; it includes it for the other 22 subject entries. The output validator does not allow `knowledge_search` at all.

### 3.2 Five direct declarations not router-selectable

| Missing direct capability | Effect |
|---|---|
| computer_science:python_static_analysis | Student question cannot select the static analyzer through the router contract |
| statistics:frequency_table | Handler exists and is directly tested, but no explicit router contract |
| statistics:pearson_correlation | Handler exists and is directly tested, but no explicit router contract |
| statistics:probability_distribution | Handler exists and is directly tested, but no explicit router contract |
| statistics:hypothesis_test | Handler exists and is directly tested, but no explicit router contract |

The router can still select `domain_query` for conceptual explanation, but that is not execution of the omitted deterministic handler.

### 3.3 All 31 shared registrations are absent from router contracts

The 31 handlers in Document 247 are not listed in `_ENGINE_CONTRACTS`. They may appear in a subject's capability manifest and capability catalogue, but the LLM router has no exact contract ID/required/optional field specification with which to select them. A direct `GlobalCore.route` call can invoke them, but that bypasses learner-question routing.

This creates a distinction between **declared and callable** versus **reachable through the current question router**.

### 3.4 Confirmed impossible Ohm's-law route

The mismatch is exact:

- `ElectronicsEngine` declares required fields `voltage_v`, `current_a`, `resistance_ohm`.
- `QuestionRouter._ENGINE_CONTRACTS` marks all three as required and none optional.
- Router grounding rejects `None` values.
- The actual handler requires exactly two non-null values among the three.

Consequences:
- If the learner supplies two values, the router rejects the payload because the third required key is absent.
- If the model supplies all three non-null values, the handler rejects because three values are present.
- If the model supplies the third key as null, router grounding rejects the null.

Thus no payload can pass both router and handler semantics. The direct unit case passes all three keys with one null, but it calls GlobalCore directly and bypasses QuestionRouter. This is a source-proven contract contradiction and a high-priority integration defect.

## 4. Capability catalogue and planner

### 4.1 Capability catalogue

File: `src/engines/capability_catalog.py`, SHA `fec7fbb5365bc224d9609f020cc9f830e32f90c7`.

Positive controls:
- Reads declarations from GlobalCore manifests rather than maintaining a second list of subject IDs.
- Inspects one subject at a time.
- Produces a canonical SHA-256 manifest hash and schema version.
- Adds the three executable global registry tools (safe_arithmetic, symbolic_math, graph_engine) when `include_shared=True`.
- Labels the result `declarations_only` and explicitly states that schemas, resource profiles and verification are incomplete.

Important limits:
- Subject input schema contains only required field names and `field_types: not_declared`; output schema is `not_declared`.
- Execution metadata explicitly states `resource_profile: unmeasured` and `timeout_policy: not_enforced`.
- Verification metadata says `not_assessed_by_catalog` for subject declarations.
- Cache entries use `lru_cache` without an explicit catalogue invalidation/version-bump API. Process restart/code deployment naturally resets process memory, but live declaration/policy changes within a running process need a defined cache invalidation contract.
- The catalogue is a declaration aggregator, not proof that a route, handler, validator or learner-facing release works.

### 4.2 TaskPlanner

File: `src/engines/task_planner.py`, SHA `c0eaedb5f42f33ab292735fbf6defce3f5169e42`.

Positive controls:
- Requires a successful route and nonempty question.
- Uses the capability catalogue to derive declared IDs.
- Refuses a requested capability absent from the catalogue.
- Creates a response_generation placeholder plus explicit executable candidates.
- Binds the plan to the catalogue manifest hash and schema version; declares that planning does not execute.

Gaps:
- It trusts the route object supplied by its caller; it does not independently re-prove that each engine payload value was grounded in the original learner question.
- It has no typed schema validation beyond checking that the payload is a nonempty dictionary and the capability ID is declared.
- Because the catalogue marks field types as undeclared, the planner cannot enforce numeric/string/nested shape semantics.
- Shared discipline handlers are technically in the manifest, but router absence prevents normal learner-question selection.

## 5. ExecutionOrchestrator reconciliation

File: `src/engines/execution_orchestrator.py`, SHA `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124`.

Positive controls:
- If no plan is supplied, it calls TaskPlanner.
- Rebuilds the current catalogue and checks plan subject, manifest hash, question, action list, duplicate capability names, declared capability set and expected executable candidate set.
- Executes only planned actions.
- Routes subject capabilities through GlobalCore and attaches validator output.
- Changes result status to `blocked_invalid_output` when validator says display is not allowed.

Gaps:
- The orchestrator trusts the incoming route as the validated route. It does not independently repeat the router's numeric grounding checks or verify a signed route receipt. The API call chain must be audited to ensure untrusted callers cannot submit a forged route object directly.
- It has no canonical typed input validation stage between plan validation and handler execution.
- It does not enforce resource budgets, deadlines, cancellation or worker admission here.
- A planned `response_generation` action is a planning placeholder; this orchestrator's candidate execution code only executes safe_arithmetic, symbolic_math, graph_engine and a subject-specific capability. The actual answer-generation owner must be traced in the API/lesson path.
- It checks manifest hash but not a separately signed policy/authorization receipt.
- It calls the validator only when execution result is successful; failed handler results are returned without validation metadata, which is acceptable for execution failure but should be reflected in telemetry.

## 6. Output validator reconciliation

File: `src/engines/output_validator.py`, SHA `8801dbb55406bb51b5f92f52933346db778960a6`.

### 6.1 Allowlist

The 19 IDs are:

`domain_query`, `dna_sequence_analysis`, `great_circle_distance`, `spherical_polygon_area`, `molecule_analysis`, `reaction_balance`, `chemical_equilibrium`, `projectile_motion`, `linear_kinematics`, `work_and_energy`, `linear_equation`, `base_conversion`, `truth_table`, `boolean_expression_truth_table`, `descriptive_statistics`, `frequency_table`, `pearson_correlation`, `market_equilibrium`, `price_elasticity`.

### 6.2 Router/validator mismatch

Router-exposed subject capabilities absent from validator:
- `ohms_law`
- `kepler_orbital_period`
- `text_profile` for English
- `text_profile` for Bangla
- `midi_pitch_frequency`
- `one_sample_t_test`

These are six subject/capability pairs but five unique IDs because `text_profile` is shared by two subjects. A successful direct subject execution for any of these, when passed through ExecutionOrchestrator, reaches a validator with no policy and is blocked.

Validator entries absent from router's explicit capability choices:
- `frequency_table`
- `pearson_correlation`

These can be directly executed and structurally validated, but cannot be selected through the current router contract.

The validator also omits `knowledge_search`, so inherited retrieval has no validator allowlist path.

### 6.3 Validation depth and independence

- Seven subject calculations have an inline secondary recomputation path: kinematics, projectile motion, work/energy, market equilibrium, price elasticity, great-circle distance and base conversion.
- The recomputation repeats the same formula in the validator using the same runtime arithmetic. It is a second code path, but not automatically an independent oracle; formula correlation, convention and shared floating-point limitations remain.
- Symbolic math validation checks solution entry shape, finite decimal strings and presence of a nonempty verification string. It does not independently parse the equation and substitute each solution.
- Other allowlisted subject outputs receive bounded structural validation and a `needs_review` release decision; `display_allowed` remains true with an explicit warning.
- Structural limits include depth ≤8, per-dictionary key count ≤256, per-list count ≤10,000, key length ≤128 and string length ≤2,000,000. There is no aggregate serialized-byte or total-node budget in this validator.
- A structurally valid output is not a correctness proof.

## 7. Direct test coverage reconciliation

File: `tests/test_subject_engine_capability_matrix.py`, SHA `cb4f2c9dfeade61b1159cb5dc80d9a144aadb279`.

Observed:
- `test_all_deterministic_subject_capabilities_execute` contains 55 direct cases.
- Each case calls `GlobalCore.route` and asserts top-level success, matching subject, `status == executed`, dictionary result and `result.ok`.
- It does not call QuestionRouter, TaskPlanner, ExecutionOrchestrator or EngineOutputValidator.
- It does not compare numerical results with independent oracles, test boundary/property behavior, measure resources or test UI/API serialization.
- A second method repeats a 12-case subset for the eleven shared-tool engines; it is not additional unique capability coverage.
- Additional tests check unknown capability build-required behavior and lazy/repeatable execution.

Three of 58 subject-specific declarations are absent from the 55-case matrix:
1. `chemistry:molecule_analysis`
2. `chemistry:chemical_equilibrium`
3. `statistics:one_sample_t_test`

The first two were previously identified as missing direct cases in the source audit; one-sample t-test is also absent. Their omission does not imply the handlers are unimplemented; it means this matrix does not prove their direct execution.

## 8. Consolidated status matrix

| Layer | Source status | Main gap |
|---|---|---|
| GlobalCore | 25 subject factories present | manifest is declaration, not correctness |
| Direct declarations | 58 subject-specific | typed schemas absent |
| Capability catalogue | aggregates declarations + 3 global tools | field types/output schema absent; resource unmeasured |
| QuestionRouter | 22 subject/capability pairs; 21 unique IDs | 5 direct IDs + all 31 shared tools missing; Ohm's law impossible |
| TaskPlanner | manifest-bound plan | trusts route provenance and untyped payload |
| Orchestrator | checks plan/candidates and dispatches | no route attestation, typed validation or resource admission |
| Output validator | 19 IDs | six router-exposed pairs absent; shared handlers absent; structural-only for most |
| Direct matrix | 55 cases | 3 declarations missing; no integrated path or oracle proof |
| Integrated tests | not established by inspected matrix | full route→plan→execute→validate suite remains required |

## 9. Priority corrective design requirements (not implementation authorization)

1. Create one canonical registry for subject ID, capability ID, typed input schema, typed output schema, units, optional fields, semantic constraints, resource class, assurance class and release policy.
2. Generate router contracts, catalogue declarations, validator dispatch and test inventory from that source of truth; do not hand-maintain four independent allowlists.
3. Resolve `ohms_law` by defining exactly two required non-null values and one optional/nullable field, or by using a tagged input variant that makes the missing field explicit. Router and handler semantics must match.
4. Decide whether the 31 shared discipline tools are intended for learner-facing form-based selection. If yes, define explicit UI payload schemas and route them through the same authorization/validation lifecycle; if not, mark them explicitly internal-only rather than appearing as generally executable.
5. Add route provenance/attestation or make the orchestrator itself perform trusted routing; never trust arbitrary caller-supplied route payloads.
6. Give every active capability a validator policy. Structural-only outputs must remain visibly `needs_review`; do not call same-formula recomputation an independent oracle.
7. Add the three missing direct cases only after their schemas and safe resource profiles are reviewed.
8. Add integrated deterministic tests for all router-selectable capabilities, plus explicit rejection tests for SIO/blocked/internal-only capabilities.
9. Add independent oracle receipts and resource benchmarks; no capability becomes production-ready from the 55 direct smoke cases alone.
10. Add aggregate output-byte and total-node budgets to validation, not only per-container bounds.

## 10. Next batch

**Batch 244 — Route Provenance, Grounding Integrity and Learner-Request Trust Boundary Audit.**

- Trace the actual API/lesson route call sites from untrusted HTTP request through QuestionRouter, planner, orchestrator and GlobalCore.
- Verify whether clients can supply or override route/planner/engine payload objects, and whether the orchestrator receives only trusted router output.
- Trace subject capability payload fields from LLM JSON to validation to execution; examine numeric grounding, duplicate values, nested lists, strings and optional/null semantics.
- Inspect response-generation placement and whether validation/release labels survive to final learner-facing output.
- No implementation, tests, dependencies, database, migration, CI, merge or deployment changes.

## 11. Source file evidence

- `src/engines/global_core.py` — SHA `9837baf2bacd2a62941dbc33e211a4149b9768c4`
- `src/engines/question_router.py` — SHA `73ffaa5a51ca28481b00d205ad241b0b1187cf4b`
- `src/engines/capability_catalog.py` — SHA `fec7fbb5365bc224d9609f020cc9f830e32f90c7`
- `src/engines/task_planner.py` — SHA `c0eaedb5f42f33ab292735fbf6defce3f5169e42`
- `src/engines/execution_orchestrator.py` — SHA `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124`
- `src/engines/engine_registry.py` — SHA `92ffa773d1ffc447bb87d98f334a791b5337991c`
- `src/engines/output_validator.py` — SHA `8801dbb55406bb51b5f92f52933346db778960a6`
- `tests/test_subject_engine_capability_matrix.py` — SHA `cb4f2c9dfeade61b1159cb5dc80d9a144aadb279`

No tests were executed in this batch. No source, test, dependency, database, migration, CI, merge or deployment changes were made.
