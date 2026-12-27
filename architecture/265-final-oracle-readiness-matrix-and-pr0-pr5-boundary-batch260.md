# Final Oracle Evidence Readiness Matrix and PR0/PR5 Dependency Boundary — Batch 260

**Document ID:** MINDLOOM-ARCH-265  
**Research batch:** 260  
**Status:** IN_RESEARCH / DRAFT — consolidated readiness assessment; no implementation authorized  
**Parent:** Documents 251–264  
**Source/CI baseline last recorded:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; GitHub Actions run 51945077672

---

## 1. Executive decision

The architecture research now has a consolidated oracle and fixture readiness picture across all 25 subjects and 58 declarations.

### Current verified state
- 25 subject engines are declared in GlobalCore.
- 58 subject-specific capabilities exist: 27 direct declarations + 31 shared discipline registrations.
- 50 inherited retrieval rows and 3 global shared callable tools bring the aggregate to 111 raw registration rows.
- All 58 subject-specific capabilities have at least one test reference in the inspected test suite.
- 55 pairs are in the direct matrix and passed in exact-commit CI; three are absent from that matrix but have separate tests.
- The exact CI run reports 655 tests, with 654 named verbose results parsed; the count discrepancy remains unresolved.
- 200 generated regression cases and eight metamorphic properties cover eight shared capabilities.
- 36 shared-handler tests cover the 31 shared declarations.
- Two Chemistry optional-adapter tests pass success-or-unavailable behavior, but RDKit and Cantera success paths are not established in the CI environment.
- No complete A1 independent external-oracle receipt or A2 authoritative/human-review receipt was found for any of the 58 capabilities.
- No resource profile has been measured and enforced for the 58 capabilities.
- No complete API→router→planner→orchestrator→validator→lesson→frontend test was established.
- PR0 report generator/import guard/JCS determinism receipt is not implemented.
- All D-01–D-14 owner decisions remain pending.

**Result:** no capability is currently certified production-ready. Test existence and a green historical CI run do not replace independent oracle, resource admission, source provenance or learner-visible release state.

## 2. Consolidated readiness matrix — 25 subjects

| Subject | Capabilities | Current test evidence | Oracle/reference readiness | Fixture rights/readiness |
|---|---|---|---|---|
| Mathematics | linear_equation | direct matrix + input/symbolic tests | Z3/SymPy independent comparison proposed; no receipt | original exact rational fixtures can be created |
| Physics | projectile_motion, linear_kinematics, work_and_energy | direct matrix + validator secondary checks | analytic/SciPy oracle proposed; no receipt | original synthetic fixtures; NIST constants conditional |
| Chemistry | molecule_analysis, reaction_balance, chemical_equilibrium | direct matrix for reaction; optional adapter tests for molecule/equilibrium | RDKit/Cantera/ChemPy success oracle absent | NIST/PubChem source rights conditional; Open Babel GPL review |
| Biology | dna_sequence_analysis | direct matrix + sequence edge tests | Biopython/NCBI/EMBOSS comparison proposed; no receipt | synthetic sequences safe; NCBI per-record rights |
| Geography | great_circle_distance, spherical_polygon_area | direct matrix + selected validator checks | PROJ/GeographicLib independent comparison proposed | synthetic coordinates safe; official datum data conditional |
| ICT | base_conversion, truth_table, boolean_expression_truth_table | direct matrix + input-contract tests | Python/JS/Z3/exhaustive oracle proposed | original exact fixtures can be created |
| Astronomy | kepler_orbital_period | direct matrix + known-answer test | JPL Horizons/NAIF reference proposed; no receipt | NASA/JPL dataset-specific license and query version |
| Electronics | ohms_law | direct matrix + edge/subject tests | ngspice/Xyce proposed; no receipt | synthetic circuits safe; solver licenses need verification |
| Statistics | descriptive_statistics, frequency_table, pearson_correlation, probability_distribution, hypothesis_test, one_sample_t_test | direct matrix + dedicated SciPy test; selected validator checks | R/SciPy cross-implementation proposed; no receipt | synthetic fixtures safe; package versions/conventions pinned |
| Computer Science | python_static_analysis | direct matrix + AST tests | Ruff/Pyflakes/Bandit subset comparison proposed | synthetic code strings safe; tool licenses to verify |
| English | text_profile | direct matrix + word/sentence fixture | annotated corpus/human linguist review absent | original sentences safe; UD treebanks mixed licenses |
| Bangla | text_profile | direct matrix + small Bangla fixture | annotated Bangla corpus/human linguist review absent | BDNC license unknown; BanglaNLG noncommercial blocked; UD treebank-specific |
| Music | midi_pitch_frequency | direct matrix + A4/442 fixtures | MIDI specification/second library proposed | do not redistribute detailed MIDI spec without terms review |
| History | chronology_audit, timeline_interval_analysis | direct matrix + date fixtures | primary-source historian review absent | source-specific archive rights; original timeline fixtures possible |
| Business Management | break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover | shared tests + 25 regression cases for inventory | independent spreadsheet/model proposed; no receipt | original synthetic models safe; filing terms checked per source |
| Accounting & Finance | financial_ratios, straight_line_depreciation, cash_conversion_cycle | shared fixed fixtures; 25 regression for cash conversion | independent accounting model/IFRS interpretation absent | IFRS text reproduction restricted; original calculations possible |
| Psychology | likert_scale_score, cronbach_alpha, z_score_standardization | shared tests + 25 regression for z-score | R psych/validated instrument review absent | synthetic response matrices safe; scale item rights must be checked |
| Sociology & Anthropology | categorical_crosstab, shannon_diversity, gini_coefficient | shared tests + 25 regression for Gini | R vegan/ineq comparison absent | synthetic tables safe; public survey data license/privacy review |
| Political Science | dhondt_seat_allocation, largest_remainder_allocation, voter_turnout | shared tests + 25 regression for turnout | independent apportionment + official results absent | synthetic elections safe; official data jurisdiction-specific |
| Philosophy & Ethics | argument_structure, propositional_truth_table, propositional_argument_validity | shared tests + 25 regression for validity | Z3/exhaustive logic proposed; expert argument review absent | synthetic formal formulas safe; human argument samples require permission |
| Law | legal_citation_completeness, irac_structure_check | shared structural tests | jurisdiction-specific lawyer review absent | synthetic citations safe; no Bluebook text copying |
| Engineering | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion | shared tests + 25 regression for thermal | independent FEA/material reference absent | synthetic cases safe; standards/material data rights reviewed |
| Health & Sports Science | session_training_load, weekly_training_load_summary | shared tests | coach/sports scientist review absent | synthetic training logs only; no personal health data |
| Arts & Design | color_contrast, hsl_color_harmony, palette_contrast_audit | shared tests + 25 regression/metamorphic for palette | WCAG 2.2 reference not bound to test; subjective harmony review absent | original colors safe; cite standard/version, no bulk copying |

## 3. Consolidated 58-capability readiness

Each of the 58 capabilities currently has:
- test_reference_exists: yes;
- exact_commit_suite: pass at the suite level;
- independent_external_oracle: unknown;
- authoritative_reference_receipt: unknown;
- human_review_receipt: unknown;
- measured_resource_profile: no;
- enforced_timeout/admission: no evidence;
- full_integrated_learner_path: not established;
- learner-visible release/citation state: not established.

Specific exceptions:
- 55 direct matrix pairs executed and passed;
- molecule_analysis and chemical_equilibrium have optional dependency-aware tests, but successful RDKit/Cantera execution is unknown;
- one_sample_t_test has a dedicated SciPy test and passed;
- 8 shared capabilities have 25 generated formula-regression cases and 8 related metamorphic tests;
- all 31 shared handlers have the 36-test shared suite.

No A1/A2 capability status is granted by this matrix.

## 4. Readiness gate for each capability

### 4.1 Minimum contract gate
- canonical subject/capability identity;
- typed input/output schema;
- explicit units, assumptions and allowed ranges;
- bounded parser/input/output complexity;
- declared dependency and readiness check;
- idempotency/cancellation semantics where relevant.

### 4.2 Verification gate
- A0 structural checks;
- A1 independent oracle for deterministic calculations;
- A2 authoritative data/qualified review for domain claims;
- A3 review for high-consequence or interpretive content;
- boundary and metamorphic tests;
- exact-commit evidence receipt.

### 4.3 Runtime admission gate
- measured CPU and wall time;
- peak RSS and output bytes;
- concurrency and cancellation profile;
- enforced timeout and resource budget;
- dependency import and cold-start cost;
- rate/budget policy;
- fail-closed behavior.

### 4.4 Release gate
- validator policy generated from canonical contract;
- engine failure/blocked status preserved;
- no unsupported numeric result stated as computed;
- source evidence and computation receipts bound to claims;
- learner-facing needs_review/blocked/source citation status rendered;
- persisted lesson preserves receipts and replay semantics.

### 4.5 Release labels

| Release label | Required evidence | Current status |
|---|---|---|
| ready | schema + A0 + A1/A2 as required + resource admission + integrated tests | none established |
| ready_with_checks | bounded deterministic capability with independent check, explicit limitations, resource budget and visible status | not established as a complete release contract |
| needs_review | safe partial output, visible review status, no false verified claim | some backend outputs already use this; frontend binding is missing |
| blocked | missing dependency/schema/oracle, unsafe input/resource or contradiction | required for unresolved high-risk paths |
| not_assessed | insufficient evidence | current default for unverified capabilities |

## 5. PR0 and PR5 are different packages

### PR0 — report-only inventory

Purpose:
- enumerate 25 subject manifests;
- enumerate 19 aliases;
- record 111 raw registration rows;
- snapshot router/validator/test references;
- compare static AST and manifest-only declarations;
- clean-subprocess import/side-effect guard;
- JCS digest and cross-process determinism.

PR0 must not:
- execute any capability handler;
- install optional scientific libraries;
- call RAG, database or external reference APIs;
- change router, validator, API, lesson output or frontend;
- benchmark resource usage;
- promote capabilities;
- migrate IDs or schemas.

### PR5 — pilot correctness and resource admission

Purpose:
- establish independent oracle and resource evidence for selected pilot capabilities;
- first candidates remain Physics linear_kinematics, then ICT base_conversion, subject to D-12 approval;
- use separate optional CI extras, not production base dependencies;
- run exact boundary, oracle, property and metamorphic tests;
- measure CPU/RSS/latency/output/concurrency/cancellation;
- enforce runtime budget and safe fallback;
- produce an evidence receipt and rollback gate.

PR5 depends on:
- PR1 canonical schemas/IDs;
- PR2 strict ingress/admission;
- PR4 route/validator parity;
- explicit D-12 pilot approval.

No oracle package should leak into the Render production base solely because it is useful for test verification.

### PR6 — lesson assurance and frontend

PR6 consumes verified PR5 results and source evidence:
- claim/evidence/computation graph;
- failed/blocked calculation propagation;
- prompt separation of evidence vs computation;
- sequence-wide source checks;
- visible learner-facing release status;
- citations/provenance in lesson replay.

PR6 must not treat PR0 manifest presence as correctness proof.

## 6. Dependency boundary

| Component | PR0 | PR5 | Production runtime |
|---|---|---|---|
| Python AST parser | static source only | optional fixture parsing | not needed |
| JCS canonicalizer | report digest | evidence receipts | not necessarily runtime |
| SymPy/Z3 | no | optional test/oracle extras | only if a capability explicitly requires it |
| SciPy/R comparison | no | optional test/oracle extras | existing declared runtime dependencies only |
| RDKit/Cantera/ChemPy | no | optional isolated adapter CI | lazy optional packages; no import unless needed |
| PROJ/GeographicLib | no | optional oracle CI | only if a capability explicitly uses it |
| ngspice/Xyce | no | isolated oracle CI | not a mandatory web runtime dependency |
| NCBI/PubChem/JPL APIs | no | snapshot acquisition outside CI | no live learner-time dependency |
| reference snapshots | metadata refs only | pinned offline fixtures | not loaded unless lesson capability requires approved content |

## 7. Blockers before any capability can be promoted

1. D-01–D-14 owner decisions pending.
2. No canonical typed schema/registry/digest implementation.
3. Router/validator parity incomplete.
4. Ohm's-law route contract impossible.
5. Explicit subject override suppresses deterministic operation.
6. Failed engine execution is not represented as an explicit mandatory lesson state.
7. RAG source evidence is conflated with computation context.
8. Source grounding does not cover all spoken sequence fields.
9. Frontend does not render engine_execution/release_status/citations.
10. No independent oracle receipts for the 58 capabilities.
11. No measured/enforced per-capability resource budgets.
12. No complete learner request end-to-end integration test.
13. Chemistry optional success paths not established.
14. No report-only CCM or import guard artifact.

## 8. Next batch

**Batch 261 — Final Architecture Decision Pack, Owner Approval Checklist and Implementation Authorization Boundary.**

- Reconcile all D-01–D-14 options, defaults, consequences and dependencies into one concise approval pack.
- Ensure each decision has an exact alternative and downstream package list.
- Define how owner approval is recorded and bound to a decision-document digest.
- Distinguish architecture approval, PR0 implementation approval, later PR approvals, merge approval and deployment approval.
- Documentation-only; no implementation until explicit owner approval.

## 9. Evidence references

- Documents 251–264: contradiction register, CCM schema/parser, source map, CI evidence, test adequacy, oracle research, fixture licensing, offline snapshots and supply-chain controls.
- CI run 51945077672, unit job 160604096997.
- 655-test summary, 654 named verbose lines, 55 matrix pairs, 36 shared-handler tests, 200 generated regression cases, eight metamorphic tests.
- All 14 owner decisions remain pending.

No code, test, dependency, dataset, CI, API, database, migration, merge or deployment changes were made.
