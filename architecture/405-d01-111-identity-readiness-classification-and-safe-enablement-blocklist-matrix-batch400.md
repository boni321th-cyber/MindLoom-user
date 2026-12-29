# D-01 111-Identity Readiness Classification and Safe Enablement/Blocklist Matrix — Batch 400

**Document ID:** MINDLOOM-ARCH-405  
**Research batch:** 400  
**Status:** IN_RESEARCH / DRAFT — readiness and activation proposal; no capability enablement  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 207, 386–404  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This is a conservative readiness classification for all 111 contract identities. Route disposition, assurance target and release readiness are separate dimensions.

Important:
- no identity is production-ready;
- no identity is approved for active execution by this document;
- all 111 identities still lack the complete D-01 typed input/output model, semantic validator, policy references, measured output budget and immutable verification receipt;
- existing 58-capability LS/SIO/BLOCKED dispositions are preserved from Document 207;
- blocked identities remain blocked; the readiness table does not silently upgrade them;
- a route marked LS or SIO is not authorization, correctness proof or release approval.

## 2. Readiness dimensions

| Dimension | Values | Meaning |
|---|---|---|
| route_disposition | LS, SIO, INTERNAL_ONLY, BLOCKED | whether/how a request may select the capability |
| assurance_target | A0, A1, A2, A3 or combination | required correctness/evidence level |
| contract_status | SOURCE_DECLARED, CONTRACT_INCOMPLETE, CONTRACT_COMPLETE | declaration/model/policy completeness |
| runtime_readiness | NOT_READY, SHADOW_CANDIDATE, REVIEW_REQUIRED, BLOCKED, CANARY_ELIGIBLE, ACTIVE | rollout state |
| dependency_profile | LIGHT_STDLIB, OPTIONAL_LAZY, HEAVY_LAZY, RAG_EXTERNAL, UNKNOWN | qualitative import/dependency family, not measured |
| output_budget_status | UNMEASURED, MEASURED_PENDING_APPROVAL, APPROVED | total bytes/CPU/memory/serialization evidence |
| verification_status | NOT_RUN, PARTIAL, APPROVED | independent oracle/evidence receipt |
| owner_approval | PENDING, APPROVED, REJECTED | governance gate |

The same identity may be LS and NOT_READY, or SIO and REVIEW_REQUIRED. Do not collapse these fields into a single "enabled" boolean.

## 3. Current global readiness rule

For every identity, release eligibility requires:
1. source declaration and handler provenance reconciled;
2. input model and output model refs resolved;
3. semantic validator and error union approved;
4. route/auth/admission/verification/display policies present;
5. dependency profile and lazy import boundary verified;
6. output budget measured and approved;
7. independent oracle/evidence requirements met;
8. registry snapshot digest approved;
9. planner/orchestrator/validator parity closed;
10. owner approval and rollout/rollback policy.

Because these gates are not yet complete, all 111 identities are currently NOT_READY for production execution. This does not mean every route disposition is BLOCKED; it means no identity is released.

## 4. Inherited base identities — 50

All 25 subjects inherit both domain_query and knowledge_search from SourceGroundedSubjectEngine.

| Subject ID | Identity 1 | Identity 2 | Route | Assurance | Dependency profile | Readiness |
|---|---|---|---|---|---|---|
| astronomy | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| bangla | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| biology | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| chemistry | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| economics | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| electronics | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| english | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| geography | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| ict | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| mathematics | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| music | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| physics | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| statistics | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| history | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| business_management | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| accounting_finance | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| psychology | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| sociology_anthropology | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| political_science | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| philosophy_ethics | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| law | domain_query | knowledge_search | LS | A2/A3 | RAG_EXTERNAL | REVIEW_REQUIRED |
| engineering | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| health_sports_science | domain_query | knowledge_search | LS | A2/A3 | RAG_EXTERNAL | REVIEW_REQUIRED |
| arts_design | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |
| computer_science | domain_query | knowledge_search | LS | A2 | RAG_EXTERNAL | REVIEW_REQUIRED |

Total: 25 × 2 = 50 identities.

These records are retrieval capabilities, not evidence that the subject has approved material. The output mode is RETRIEVAL_ONLY unless approved source provenance and claim-level alignment are established. No approved evidence must not produce a factual answer.

## 5. Direct custom capabilities — 27

The route and assurance values below preserve Document 207's 58-capability register.

| Subject | Capability | Route | Assurance | Dependency profile | Readiness / hold reason |
|---|---|---|---|---|---|
| Astronomy | kepler_orbital_period | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; unit/oracle/budget gates |
| Bangla | text_profile | LS | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; tokenizer benchmark/source review |
| Biology | dna_sequence_analysis | SIO | A1/A2 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; sequence limits/output budget/oracle |
| Chemistry | molecule_analysis | SIO | A1/A2 | HEAVY_LAZY | REVIEW_REQUIRED; RDKit parse/stereochemistry/atom limits |
| Chemistry | reaction_balance | SIO | A1 | OPTIONAL_LAZY | CONTRACT_INCOMPLETE; formula/charge oracle and solver budget |
| Chemistry | chemical_equilibrium | BLOCKED | A2 | HEAVY_LAZY | BLOCKED; mechanism/species/solver bounds and domain review |
| Economics | market_equilibrium | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; sign/singularity/oracle |
| Economics | price_elasticity | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; midpoint convention/oracle |
| Electronics | ohms_law | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; two-of-three schema/unit/sign |
| English | text_profile | LS | A2 | OPTIONAL_LAZY | REVIEW_REQUIRED; tokenizer/NLP fallback benchmark |
| Geography | great_circle_distance | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; datum/radius/bearing oracle |
| Geography | spherical_polygon_area | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; antimeridian/pole/polygon fixtures |
| ICT | base_conversion | LS | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; strict digit/base contract |
| ICT | truth_table | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; operator/arity oracle |
| ICT | boolean_expression_truth_table | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; parser grammar/AST budget |
| Mathematics | linear_equation | LS | A1 | OPTIONAL_LAZY | CONTRACT_INCOMPLETE; exact grammar/root substitution |
| Music | midi_pitch_frequency | LS | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; MIDI/A440 convention |
| Physics | projectile_motion | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; units/assumptions/oracle |
| Physics | linear_kinematics | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; constant-acceleration assumptions |
| Physics | work_and_energy | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; sign/unit/oracle |
| Statistics | descriptive_statistics | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; quartile/sample-population/output size |
| Statistics | frequency_table | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; bin/order/output-size policy |
| Statistics | pearson_correlation | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; paired/missing/constant-vector oracle |
| Statistics | probability_distribution | BLOCKED pending exact handler review | A1/A2 | HEAVY_LAZY | BLOCKED; 16 families × operations, parameter/support/output review |
| Statistics | hypothesis_test | BLOCKED pending exact handler review | A1/A2 | HEAVY_LAZY | BLOCKED; 12 test families, assumptions/multiplicity/effect sizes |
| Statistics | one_sample_t_test | SIO | A1 | HEAVY_LAZY | CONTRACT_INCOMPLETE; SciPy/R oracle and assumptions |
| Computer Science | python_static_analysis | BLOCKED pending secure parser boundary | A1/A2 | LIGHT_STDLIB | BLOCKED; AST parser isolation, resource and false-positive review |

## 6. Shared custom capabilities — 31

| Subject | Capability | Route | Assurance | Dependency profile | Readiness / hold reason |
|---|---|---|---|---|---|
| Accounting & Finance | financial_ratios | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; currency/period/accounting definitions |
| Accounting & Finance | straight_line_depreciation | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; useful life/partial-year/tax convention |
| Accounting & Finance | cash_conversion_cycle | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; day-count and aligned period |
| Arts & Design | color_contrast | LS | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; WCAG version/alpha policy |
| Arts & Design | hsl_color_harmony | LS | A0/A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; RGB/HSL reference fixtures |
| Arts & Design | palette_contrast_audit | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; array and alpha policy |
| Business Management | break_even_analysis | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; currency/unit assumptions |
| Business Management | unit_economics | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; cohort/period/churn/LTV assumptions |
| Business Management | discounted_cash_flow | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; rate timing/currency and NPV oracle |
| Business Management | inventory_turnover | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; COGS/inventory period alignment |
| Engineering | axial_member_analysis | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; material/unit/linear-elastic assumptions |
| Engineering | simply_supported_beam_center_load | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; beam theory and material review |
| Engineering | thermal_expansion | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; coefficient/material range |
| Health & Sports Science | session_training_load | SIO | A3 | LIGHT_STDLIB | REVIEW_REQUIRED; descriptive only, no prescription |
| Health & Sports Science | weekly_training_load_summary | BLOCKED pending safety review | A3 | LIGHT_STDLIB | BLOCKED; missing-day and monotony/strain safety policy |
| History | chronology_audit | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; source/date semantics; sorting not verification |
| History | timeline_interval_analysis | LS | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; strict date format and interval oracle |
| Law | legal_citation_completeness | SIO | A3 | LIGHT_STDLIB | REVIEW_REQUIRED; jurisdiction/source authority and human gate |
| Law | irac_structure_check | SIO | A2/A3 | LIGHT_STDLIB | REVIEW_REQUIRED; rubric version and legal limitation |
| Philosophy & Ethics | argument_structure | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; structure not soundness |
| Philosophy & Ethics | propositional_truth_table | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; grammar and truth-table oracle |
| Philosophy & Ethics | propositional_argument_validity | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; bounded counterexample oracle |
| Political Science | dhondt_seat_allocation | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; official vote data/tie-break policy |
| Political Science | largest_remainder_allocation | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; quota/tie-break policy |
| Political Science | voter_turnout | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; official ballot definitions/data |
| Psychology | likert_scale_score | SIO | A2/A3 | LIGHT_STDLIB | REVIEW_REQUIRED; scale/reverse-key/missing policy; not diagnosis |
| Psychology | cronbach_alpha | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; matrix/missing/variance and interpretation |
| Psychology | z_score_standardization | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; population SD and zero-variance oracle |
| Sociology & Anthropology | categorical_crosstab | SIO | A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; sparse output/cardinality cap |
| Sociology & Anthropology | shannon_diversity | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; sampling/log-base interpretation |
| Sociology & Anthropology | gini_coefficient | SIO | A2 | LIGHT_STDLIB | REVIEW_REQUIRED; finite population/correction assumptions |

## 7. Global tools — 3

Global tools are outside the 58 subject-scoped custom declarations and require their own route policy.

| Global identity | Proposed route | Assurance | Dependency profile | Readiness / hold reason |
|---|---|---|---|---|
| safe_arithmetic | LS only when the exact expression is present in the learner question; otherwise SIO | A0/A1 | LIGHT_STDLIB | CONTRACT_INCOMPLETE; strict AST/number/output contract and independent fixtures |
| symbolic_math | SIO; exact equation/expression payload required | A1 | HEAVY_LAZY | REVIEW_REQUIRED; SymPy dependency, grammar and independent root substitution |
| graph_engine | BLOCKED | A1/A2 | HEAVY_LAZY | BLOCKED; parse_expr/lambdify eval/exec path and graph output budget |

## 8. Readiness totals

| Category | Count | Meaning |
|---|---:|---|
| inherited base | 50 | 25 subjects × two retrieval identities |
| direct custom | 27 | 14 engine modules |
| shared custom | 31 | 11 shared-registration subjects |
| global | 3 | EngineRegistry |
| **Total** | **111** | exact identity inventory |

Route disposition totals for the 58 custom subject capabilities, preserved from Document 207:
- LS: 8;
- SIO: 45;
- BLOCKED: 5.
The global tools are classified separately. The 50 inherited retrieval identities are LS in this proposal but remain evidence/review gated.

Current release status:
- ACTIVE: 0;
- CANARY_ELIGIBLE: 0;
- SHADOW_CANDIDATE: 0 before D-01 model/policy/output-budget completion;
- BLOCKED route identities: 5 subject-scoped + graph_engine;
- remaining identities: NOT_READY or REVIEW_REQUIRED due incomplete contract/evidence/resource gates.

Do not interpret SHADOW_CANDIDATE=0 as an architectural rejection. It means no implementation gate has yet been proven.

## 9. Dependency profile semantics

- LIGHT_STDLIB: handler path uses standard library only, based on current source import audit; does not imply measured resource safety.
- OPTIONAL_LAZY: optional package imported only for the capability path, e.g. spaCy, SymPy or SciPy.
- HEAVY_LAZY: large/scientific dependency such as RDKit, Cantera, SciPy, NumPy or SymPy; lazy import boundary and process resource profile required.
- RAG_EXTERNAL: retrieval store/provider/database/network dependency.
- UNKNOWN: no complete source/dependency proof.

The API cold-start correction from Batch 398 remains: AIEngine imports graph_spec at module load, which can load NumPy and SymPy even though the subject engine/registry declaration path is lightweight. Therefore the full application runtime profile is not equivalent to the per-capability lazy profile.

## 10. Activation stages

### Stage 0 — Inventory only
- static source inventory and identity reconciliation;
- no handler execution;
- all identities non-executable.

### Stage 1 — Schema-only validation
- approve input/output models and static symbol map;
- validate schemas and record references;
- no handler execution;
- no public route enablement.

### Stage 2 — Shadow validation
- only after schema, semantic, authorization and admission gates exist;
- execute only low-risk, deterministic and bounded contracts in isolated shadow mode;
- no learner-visible result;
- record independent comparison and resource receipts;
- blocked/A3 identities remain excluded.

### Stage 3 — Canary
- only after oracle/evidence, output budget, kill switch and rollback gates pass;
- explicit small allowlist;
- result display follows the typed evidence/display policy;
- no automatic expansion.

### Stage 4 — Active
- owner-approved registry snapshot;
- full route/planner/orchestrator/validator parity;
- worker digest consistency;
- measured load/resource envelope;
- incident and rollback drills complete.

## 11. Blocklist policy

Remain BLOCKED until separate evidence/approval:
- chemistry.chemical_equilibrium;
- statistics.probability_distribution;
- statistics.hypothesis_test;
- computer_science.python_static_analysis;
- health_sports_science.weekly_training_load_summary;
- global.graph_engine.

Remain REVIEW_REQUIRED / non-active:
- all A2/A3 finance, business, engineering, health, history, law, psychology, political science and sociology capabilities;
- inherited knowledge retrieval until source provenance, freshness and claim alignment are approved;
- symbolic_math until root substitution and dependency/resource gates pass.

A blocked contract cannot be selected by the LLM, called directly by GlobalCore/EngineRegistry, substituted by a different handler, or replaced with a general LLM final calculation.

## 12. Kill-switch scope

Every contract requires:
- per-contract enabled flag in the immutable snapshot;
- emergency revocation record;
- handler admission check before loading heavy dependencies;
- cancellation/withhold policy;
- reason code and audit receipt;
- rollback target with compatible runtime build;
- worker convergence check.

A subject-wide kill switch may disable all contracts for a subject, but must not be the only control. Global tools need their own IDs. Revocation must prevent output display even if the handler already completed.

## 13. Acceptance gates

- [ ] Exactly 111 identities appear in the readiness inventory.
- [ ] 50 inherited, 27 direct, 31 shared and three global counts reconcile.
- [ ] All 58 route dispositions match Document 207.
- [ ] Global tool dispositions are explicit and separate.
- [ ] Every identity has assurance, dependency, output-budget and readiness fields.
- [ ] No identity is marked ACTIVE or CANARY_ELIGIBLE by this document.
- [ ] All hard-blocked contracts remain blocked.
- [ ] A2/A3 contracts require their evidence/human gates.
- [ ] All 111 model/policy/output-budget refs are completed before shadow.
- [ ] No LLM or direct internal method can bypass the blocklist.
- [ ] Kill switch is per contract and subject/global scope.
- [ ] Rollback binds compatible registry and runtime build.

## 14. Status and next batch

D-01 remains PENDING. All 111 identities are classified by route, assurance, dependency family and readiness. No identity is approved for production execution; five subject-scoped custom capabilities plus graph_engine remain explicitly blocked. The existing 58-capability routing dispositions are preserved.

No code, models, tests, dependencies, API, database, migrations, PR, merge, capability activation or deployment changed.

**Next Batch 401 — D-01 Initial Shadow/Canary Candidate Selection, Risk Ordering and Rollback Drill Protocol.**

- Define objective eligibility criteria for the first shadow cohort after D-01 implementation.
- Rank candidates by risk and verification evidence, not by convenience.
- Define test-only shadow execution, comparison, resource caps and stop conditions.
- Specify canary promotion, kill-switch drill and rollback proof.
- Documentation-only; no capability activation or code changes.
