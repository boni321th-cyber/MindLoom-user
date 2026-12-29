# D-01 Oracle Work-Package Execution Order, Coverage Exit Criteria and Evidence-Debt Burn-Down — Batch 406

**Document ID:** MINDLOOM-ARCH-411  
**Research batch:** 406  
**Status:** IN_RESEARCH / DRAFT — evidence programme sequencing; no oracle or tests executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before execution)  
**Parent:** Documents 405, 408–410  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The 61 custom/global oracle strategies and 50 inherited retrieval evidence plans must be executed as a dependency-aware programme, not as one giant test batch.

Current evidence state from the preceding research:
- 61 direct/shared/global identities have a documented oracle strategy;
- 50 inherited retrieval identities have a documented provenance/claim-alignment plan;
- no A1/A2/A3 receipt is approved by these research documents;
- no identity is production-ready or canary-eligible;
- six identities remain explicitly blocked under Document 405.

This batch defines work-package order, coverage exit criteria, evidence debt and stop conditions. It does not claim that any work package has been implemented or completed.

## 2. Evidence programme structure

Each work package has:
- a bounded identity set;
- prerequisite work packages;
- semantic contract freeze;
- independent reference/oracle;
- golden-vector and property/metamorphic plan;
- resource/security evidence;
- reviewer scope;
- immutable receipt requirements;
- explicit exit decision.

Work packages may overlap only when source/contract dependencies and reviewers are independent. A package cannot bypass a prerequisite by using the handler output as a temporary oracle.

## 3. Dependency-aware work-package order

| Order | Work package | Primary identity scope | Prerequisites | Exit result |
|---:|---|---|---|---|
| 0 | WP00 — Source and identity freeze | all 111 identities | current source commit/tree; Document 390/405 reconciliation | exact identity/handler/source manifest |
| 1 | WP01 — Contract semantics and model closure | all 111 | WP00 | approved field/units/error/output semantics and model refs |
| 2 | WP02 — Small exact deterministic oracles | base_conversion, midi_pitch_frequency, truth_table, propositional_truth_table, propositional_argument_validity, timeline_interval_analysis, z_score_standardization | WP01 | reviewed exact oracle/vector sets |
| 3 | WP03 — Core Mathematics and Physics | linear_equation, linear_kinematics, projectile_motion, work_and_energy, market_equilibrium, price_elasticity | WP01; WP02 patterns | exact/independent numerical oracle receipts |
| 4 | WP04 — Core Statistics | descriptive_statistics, frequency_table, pearson_correlation, one_sample_t_test; then probability_distribution and hypothesis_test | WP01; WP02/03 reference framework | convention-complete statistics evidence; family-level pass or blocked status |
| 5 | WP05 — Geometry, Astronomy and Electronics | great_circle_distance, spherical_polygon_area, kepler_orbital_period, ohms_law | WP01; unit/coordinate convention review | independent formula/reference receipts |
| 6 | WP06 — Chemistry and Biology | molecule_analysis, reaction_balance, chemical_equilibrium, dna_sequence_analysis | WP01; parser/solver security and domain review | bounded chemical/sequence verification; equilibrium remains blocked until A2 gates pass |
| 7 | WP07 — Accounting and Business | financial_ratios, straight_line_depreciation, cash_conversion_cycle, break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover | WP01; accounting/finance convention review | reviewed formula and period/currency evidence |
| 8 | WP08 — Engineering and Health/Sports | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion, session_training_load, weekly_training_load_summary | WP01; qualified engineering/health reviewer | A2/A3 review receipts or continued block |
| 9 | WP09 — Law, Psychology, Political Science, Sociology | legal_citation_completeness, irac_structure_check, Likert, Cronbach alpha, z-score, seat allocation, turnout, crosstab, Shannon, Gini | WP01; jurisdiction/sampling/reviewer scope | domain-specific evidence, interpretation limits and source provenance |
| 10 | WP10 — Language, Arts and Music | Bangla/English text_profile, color_contrast, hsl_color_harmony, palette_contrast_audit, MIDI frequency | WP01; corpus/standard/human review where quality claims arise | deterministic measures and separately reviewed subjective claims |
| 11 | WP11 — Global tools | safe_arithmetic, symbolic_math, graph_engine | WP01; parser/security review | independent computation/security receipts; graph stays blocked until secure boundary |
| 12 | WP12 — Inherited retrieval evidence | 50 domain_query/knowledge_search identities | WP00; source governance and privacy policy | provenance/freshness/claim alignment and per-subject access receipts |
| 13 | WP13 — Integrated route/display evidence | all 111 | relevant WP02–WP12 evidence and G0–G8 | full route→plan→execute→verify→display parity evidence |
| 14 | WP14 — Release readiness | only individually complete identities | WP13; owner approval | per-identity activation decision; no bulk enablement |

The order is a dependency plan, not a ranking of educational importance. WP06/WP08/WP11 contain high-risk blockers and must receive explicit containment/security work while lower-risk exact oracles are built; they must not be forgotten or implicitly treated as accepted because later packages proceed.

## 4. First work-package entry and exit gates

### WP00 — Source and identity freeze
Entry:
- exact current main commit and root tree captured;
- source manifest includes every engine, shared helper, router, validator, model, API and test path;
- document 390's 111 identities reconciled against source.
Exit:
- 111 unique identities;
- no unresolved owner/handler mapping;
- source blob hashes and locators recorded;
- all scope drift explained;
- any discrepancy becomes a blocker.

### WP01 — Contract semantics and model closure
Exit:
- input/output schema references resolved for every identity;
- strictness, coercion, null, defaults, units, cardinality, error union and normalization specified;
- cross-field and semantic constraints written;
- route disposition and policy references explicit;
- output completeness/truncation semantics defined;
- unresolved models remain CONTRACT_INCOMPLETE.

### WP02 — Small exact deterministic oracles
Exit:
- exact reference implementation independent from production handler;
- reviewed golden vectors include nominal, boundaries, invalid values and maximum size;
- property/metamorphic relations are mathematically justified;
- exact/tolerance policy frozen;
- oracle author/reviewer separation established;
- G5 evidence receipt bound to source/contract/runtime/oracle/vector digests.

### WP03–WP12 — Domain packages
Every package exits only when:
- every supported operation/family/variant is enumerated;
- every semantic convention has a test or explicit unsupported status;
- all golden vectors have provenance;
- independent oracle profile is reviewed;
- resource/security tests cover worst-case accepted input;
- all failures are resolved or remain visible as FAIL/INDETERMINATE/BLOCKED;
- no required case is silently omitted;
- evidence ledger receives version-bound receipts.

## 5. Coverage exit criteria

Coverage is multidimensional. A single percentage must not conceal missing operation families or high-risk edge cases.

For each capability define:
- **semantic coverage:** all documented branches, input variants, operations and output variants;
- **boundary coverage:** lower/upper/zero/empty/singleton/invalid/overflow boundaries where applicable;
- **oracle coverage:** each required behavior compared against independent evidence;
- **assumption coverage:** every assumption/convention represented by a fixture or explicit review;
- **security coverage:** parser/native/dependency attack surface tested;
- **resource coverage:** worst-case input and output envelope measured;
- **route coverage:** intended API and direct-call paths exercised;
- **display coverage:** success, warning, retrieval-only, human-review and withhold cases tested.

A capability cannot pass because "90% of tests" pass if the remaining 10% include an unsupported family, safety boundary or untested output variant. Critical cases are mandatory, not statistically averaged.

### 5.1 Family-specific exit rules

| Family | Minimum completeness rule |
|---|---|
| Exact integer/boolean | exhaustive small-domain comparison where feasible; all digit/operator/arity rules and limits covered |
| Symbolic/math | all supported grammar productions and root/domain cases; independent substitution plus completeness method |
| Physics/engineering | every supported unknown/operation and unit convention; dimensional consistency; qualified review where safety-relevant |
| Statistics | each named test/distribution family × allowed operation/parameter set; explicit assumptions, tails, ties, NaN and small samples |
| Chemistry | supported molecular/reaction forms, charge/element conservation, mechanism/range limits and domain-source review |
| Biology | sequence alphabet/length/count semantics; no unsupported biological interpretation |
| Geography/astronomy | coordinate frames, constants, epoch/time scale, poles/antimeridian and numerical boundaries |
| Language/arts | deterministic counts separated from subjective quality; benchmark corpus provenance and inter-rater policy |
| Professional/social domains | formula/structure correctness plus source/jurisdiction/sampling and qualified reviewer scope |
| Retrieval | every source has provenance/freshness/scope; claim alignment tested; no source = no factual verified answer |
| Global tools | parser grammar, resource bounds, direct-call bypass and output/display contract all covered |

## 6. Evidence debt accounting

Evidence debt is the set of required evidence items not yet accepted for the current contract version.

Ledger dimensions:
- missing semantic contract;
- missing input/output model;
- missing handler/source provenance;
- missing independent oracle;
- missing golden vectors;
- missing security/resource profile;
- missing route/validator parity;
- missing display policy;
- missing qualified review;
- missing owner approval.

Each debt item has:
- debt_id;
- contract_id;
- gate_id;
- evidence_type;
- severity/blocking status;
- dependency/prerequisite;
- owner role;
- opened_at;
- target review window (if approved);
- state: OPEN, IN_PROGRESS, BLOCKED, RESOLVED, EXPIRED, REOPENED;
- evidence_ref when resolved;
- reason for deferral.

Do not report a single overall debt score as if all items were equivalent. A missing oracle for a deterministic calculation is not equivalent to a minor documentation gap; blockers must remain visible individually.

### 6.1 Current evidence debt statement

Based on the current architecture documents:
- 61 custom/global identities have strategy definitions, but no approved A1/A2/A3 receipts from this research sequence;
- 50 inherited identities have provenance/claim-alignment plans, but no universal evidence approval;
- all 111 identities still require exact current-source reconciliation and complete D-01 gate evidence;
- six explicit blockers remain;
- no canary/production approval exists.

These are research-status facts, not a new execution audit. Recompute debt from actual evidence records once the ledger exists.

## 7. Partial coverage and honest status

Use these capability-level states:

| State | Meaning |
|---|---|
| STRATEGY_DEFINED | oracle and evidence approach documented |
| CONTRACT_FROZEN | semantics/schema/assumptions approved |
| ORACLE_READY | independent implementation/reference and reviewer approved |
| VECTOR_READY | golden corpus complete for declared scope |
| PARTIAL_COVERAGE | some operations/edge classes passed, required coverage missing |
| VERIFIED_FOR_SCOPE | all required evidence passed for exact scope/version |
| BLOCKED | policy/security/assumption/resource gate prevents execution |
| FAILED | correctness/security gate failed |
| EXPIRED/REVOKED | evidence no longer supports current version |

A family may be VERIFIED_FOR_SCOPE only for an explicitly enumerated subset. It must not be generalized to the whole subject engine or a broader operation family.

For example, one t-test family passing does not make hypothesis_test verified; one distribution family passing does not verify the other 15. A few successful chemistry molecules do not validate all SMILES/stereochemistry forms.

## 8. Prioritization and scheduling

Priority is assigned using:
1. learner value and frequency (measured, not guessed);
2. consequence of incorrect output;
3. determinism and oracle feasibility;
4. dependency/security complexity;
5. route/validator gap severity;
6. resource cost and expected test time;
7. reviewer availability and authority;
8. cross-capability dependency leverage.

Rules:
- high consequence increases review priority but does not make release faster;
- easy low-risk work can proceed while blocked high-risk items receive containment and reviewer assignment;
- do not select work solely because a dependency is already installed;
- no package advances because of schedule pressure if a hard gate is missing;
- no capability inherits a sibling's verification receipt unless semantic and implementation equivalence is proven.

## 9. Stop conditions and escalation

Stop the affected package when:
- source baseline changes before evidence is pinned;
- semantic conventions are disputed;
- oracle independence cannot be established;
- golden vectors have uncertain provenance;
- mismatch cannot be reproduced;
- tolerance is being changed after observing failures;
- resource/security boundary is unmeasured or breached;
- reviewer qualification/scope is insufficient;
- dependency or authoritative source is withdrawn;
- evidence record integrity fails.

Escalate to architecture owner for scope/contract decision; to domain reviewer for subject assumptions; to security reviewer for parser/native risks; to runtime owner for budgets/worker/cancellation; to governance owner for activation/approval. Do not resolve by silent scope reduction.

## 10. Work-package reporting template

Each package report must publish:
- exact source commit/tree;
- identity set and exclusions;
- contract versions and model digests;
- oracle profile and independence dimensions;
- vector count by edge class;
- property/metamorphic relation count and preconditions;
- operation/family coverage matrix;
- passed/failed/indeterminate/blocked/expired counts;
- resource/security measurements;
- reviewer scope and decision;
- evidence ledger refs;
- unresolved evidence debt;
- readiness decision and permitted next stage.

Counts must be derived from actual evidence artifacts, not copied from a plan.

## 11. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| DEBT406-01 | BLOCKER | oracle strategy is not a receipt; all 61 strategies remain unexecuted |
| DEBT406-02 | HIGH | all 50 retrieval identities need subject-specific provenance and claim alignment |
| DEBT406-03 | HIGH | operation-family coverage must not be inferred from one passing example |
| DEBT406-04 | HIGH | risk blockers need parallel containment, not silent deferral |
| DEBT406-05 | HIGH | evidence debt cannot be reduced to one unweighted score |
| DEBT406-06 | MEDIUM | source baseline and evidence versions must be re-pinned before implementation/execution |

## 12. Acceptance gates

- [ ] All oracle strategies map to dependency-aware work packages.
- [ ] WP00/WP01 precede execution of any oracle package.
- [ ] High-risk blocked identities have explicit containment work.
- [ ] Every package has measurable entry/exit criteria.
- [ ] Coverage is multidimensional and operation-specific.
- [ ] Partial coverage never promotes a whole family to verified.
- [ ] Evidence debt is tracked per contract/gate/evidence item.
- [ ] Evidence counts are computed from ledger records, not hand-edited totals.
- [ ] All stop conditions preserve failure evidence and block silent promotion.
- [ ] No oracle, tests, dependencies, activation or deployment created.

## 13. Status and next batch

D-01 remains PENDING. The oracle programme now has a dependency-aware sequence, family-specific coverage exit criteria and evidence-debt model. No work package has been executed; all current evidence status remains as previously documented.

No oracle code, fixtures, tests, dependencies, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 407 — D-01 Cross-Capability Shared Dependency, Oracle Reuse and Evidence Scope Isolation Audit.**

- Identify which oracle implementations/fixtures may be reused across capabilities without correlated-error risk.
- Define shared primitive vs semantic-contract reuse boundaries.
- Map shared dependencies and common failure modes across all 111 identities.
- Specify blast-radius and evidence invalidation rules.
- Documentation-only; no oracle or runtime implementation.
