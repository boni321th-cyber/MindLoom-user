# 58-Capability Runtime Admission Matrix & $0 Subject-Engine Disposition

**Document ID:** MINDLOOM-ARCH-RESOURCE-243  
**Research batch:** 238  
**Status:** IN_RESEARCH / DRAFT — provisional resource classes, no measurements or admission changes  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 187, 188, 199, 230, 235, 236, 242.

## 1. Executive decision

The 58 subject-specific declarations can be assigned provisional compute classes, but none is currently proven safe for production admission because the catalogue reports resource_profile=unmeasured and timeout_policy=not_enforced. The classes below are static complexity/dependency judgments, not benchmark results.

Keep two independent dimensions:

### Compute class
- **B0 — scalar/light:** small deterministic scalar calculation; candidate for synchronous API after measurement and bounded concurrency.
- **B1 — bounded input:** text/list/formula/structured payload with explicit caps; inline only after measured wall-time/RSS/output bytes and concurrency.
- **B2 — dependency/heavy/large input:** scientific/native dependency, large arrays, nonlinear/exponential growth or substantial memory; defer from current API until isolated runtime/resource proof.
- **B3 — worker-only:** OCR, bulk document parsing, embeddings, model inference, large simulations or long-running tasks; disabled until a real durable isolated worker exists.

### Assurance class
- **A0 — structural only:** schema/shape validation; not correctness.
- **A1 — independent deterministic/oracle:** independent formula, library, property/metamorphic test or reference dataset.
- **A2 — authoritative source/qualified review:** source-backed or expert-reviewed interpretation; needed for legal/history/health/psychology and other contextual claims.
- **A3 — high-impact/regulated:** blocked pending explicit policy, qualified review and approved release conditions.

Human review is an assurance gate, not a compute tier. Do not use B4 as a compute class.

## 2. Full 58-capability provisional matrix

| Subject | Capability | Compute class | Required assurance target | Main resource/claim constraint |
|---|---|---:|---|---|
| Accounting & Finance | financial_ratios | B0 | A1 | aligned periods, currency, sign conventions; no investment advice |
| Accounting & Finance | straight_line_depreciation | B0 | A1 | cost/residual/useful-life validation |
| Accounting & Finance | cash_conversion_cycle | B0 | A1 | days/period alignment and supplied inputs |
| Arts & Design | color_contrast | B0 | A1 | WCAG formula/version and color-space correctness |
| Arts & Design | hsl_color_harmony | B0 | A1 | deterministic color conversion; harmony is heuristic |
| Arts & Design | palette_contrast_audit | B1 | A1 | bounded palette size and pairwise output cap |
| Astronomy | kepler_orbital_period | B0 | A1 | units, central-body assumptions; no real ephemeris claim |
| Bangla | text_profile | B1 | A1 + language review | 20k-character cap; Unicode/conjunct correctness |
| Biology | dna_sequence_analysis | B2 | A1 | current 2,000,000-base ceiling is too large for unmeasured inline execution |
| Business Management | break_even_analysis | B0 | A1 | price/cost/unit consistency |
| Business Management | unit_economics | B0 | A1 | per-unit period/currency consistency |
| Business Management | discounted_cash_flow | B1 | A1 | up to 200 cash-flow items; rate/period conventions |
| Business Management | inventory_turnover | B0 | A1 | average inventory and period alignment |
| Chemistry | molecule_analysis | B2 | A1 + source review | RDKit/native dependency and molecule complexity |
| Chemistry | reaction_balance | B2 | A1 | ChemPy/SymPy fallback dependency must be explicit |
| Chemistry | chemical_equilibrium | B2 | A1/A2 | Cantera/native scientific model, assumptions and mechanism |
| Computer Science | python_static_analysis | B1 | A1 + security review | parse only; no execution; bound source bytes/AST depth/nodes |
| Economics | market_equilibrium | B0 | A1 | supplied curves/assumptions only |
| Economics | price_elasticity | B0 | A1 | zero/near-zero baseline and interpretation guard |
| Electronics | ohms_law | B0 | A1 | units, sign convention, component context |
| Engineering | axial_member_analysis | B0 | A1 | educational model only; no certified design |
| Engineering | simply_supported_beam_center_load | B0 | A1 | idealized support/loading assumptions |
| Engineering | thermal_expansion | B0 | A1 | coefficient, temperature and unit validation |
| English | text_profile | B1 | A1 + language review | bounded text; not full grammar/meaning correctness |
| Geography | great_circle_distance | B0 | A1 | spherical Earth model explicit |
| Geography | spherical_polygon_area | B1 | A1 | vertex count, winding/antimeridian and output bounds |
| Health & Sports Science | session_training_load | B0 | A1/A2 | descriptive metric only; no diagnosis/prescription |
| Health & Sports Science | weekly_training_load_summary | B1 | A1/A2 | bounded sessions; no medical inference |
| History | chronology_audit | B1 | A1 + A2 for truth claims | sorts supplied dates; does not verify historical facts |
| History | timeline_interval_analysis | B0 | A1 | date parsing/time-zone convention |
| ICT | base_conversion | B0 | A1 | radix and digit bounds |
| ICT | truth_table | B1 | A1 | exponential row count; explicit variable cap required |
| ICT | boolean_expression_truth_table | B1/B2 | A1 | parser complexity and exponential output cap |
| Law | legal_citation_completeness | B1 | A2/A3 | structure only; jurisdiction/authority verification required |
| Law | irac_structure_check | B1 | A2/A3 | structure only; never claim legal advice or legal correctness |
| Mathematics | linear_equation | B2 | A1 | current handler uses SymPy and supports polynomial equations up to degree four; name/behavior mismatch must be resolved |
| Music | midi_pitch_frequency | B0 | A1 | MIDI note range and tuning reference |
| Philosophy & Ethics | argument_structure | B1 | A2 | structural argument analysis; premise truth is not verified |
| Philosophy & Ethics | propositional_truth_table | B1 | A1 | exponential output cap |
| Philosophy & Ethics | propositional_argument_validity | B1 | A1/A2 | formal validity can be checked; premise truth/value judgement cannot |
| Physics | projectile_motion | B0 | A1 | explicit idealized assumptions and units |
| Physics | linear_kinematics | B0 | A1 | units, signs and initial-condition validation |
| Physics | work_and_energy | B0 | A1 | force/displacement assumptions and units |
| Political Science | dhondt_seat_allocation | B1 | A1 | bounded parties/seats; supplied vote counts only |
| Political Science | largest_remainder_allocation | B1 | A1 | bounded parties and deterministic tie-break rule |
| Political Science | voter_turnout | B0 | A1 | denominator and eligible-voter definition |
| Psychology | likert_scale_score | B1 | A1/A2 | reverse-coded items/missingness; no diagnosis |
| Psychology | cronbach_alpha | B2 | A1/A2 | matrix dimensions, sample assumptions and interpretation limits |
| Psychology | z_score_standardization | B1 | A1 | zero variance and sample/population convention |
| Sociology & Anthropology | categorical_crosstab | B1/B2 | A1/A2 | row/column cardinality and output cap |
| Sociology & Anthropology | shannon_diversity | B1/B2 | A1/A2 | sample size, zero counts and interpretation |
| Sociology & Anthropology | gini_coefficient | B1/B2 | A1/A2 | input size and distribution assumptions |
| Statistics | descriptive_statistics | B1/B2 | A1 | 100k-scale input must be reduced or deferred pending measurement |
| Statistics | frequency_table | B1/B2 | A1 | cardinality and output-row cap |
| Statistics | pearson_correlation | B1/B2 | A1 | sample size, missingness and assumptions |
| Statistics | probability_distribution | B1/B2 | A1 | support/parameter bounds and numerical stability |
| Statistics | hypothesis_test | B2 | A1 | SciPy/native dependency, assumptions and interpretation |
| Statistics | one_sample_t_test | B2 | A1 | separate direct coverage; independent known-answer cases required |

**Count: 58 unique subject-specific capabilities across 25 engines.** Compute class assignments are provisional. No row is currently admitted inline or to a worker because the source catalogue has no measured/enforced resource profile and no live MindLoom worker deployment was found in the connected workspace.

## 3. Shared capabilities and retrieval are separate

The 58 matrix does not include:
- shared:safe_arithmetic — provisional B0, A1;
- shared:symbolic_math — provisional B2, A1;
- shared:graph_engine — provisional B1/B2 depending on graph size, A1 for deterministic rendering contract.

Nor does it count the 50 raw inherited retrieval registrations as 50 separate algorithms:
- domain_query and knowledge_search are two names for the same _search_knowledge handler per subject;
- provisional B1, but the local SQLite RAG store is ephemeral and not shared across serverless instances;
- retrieval must remain source-approved and distinguish zero matches from store failure;
- durable shared retrieval requires a persistent/shared store, not local SQLite on Render/Vercel ephemeral filesystem.

AI text generation and TTS are provider tasks, not subject capability IDs. They require separate provider budgets and audio budgets from Document 241.

## 4. Current $0 runtime disposition

### Vercel
- repository vercel.json sets api/index.py maxDuration=30 seconds;
- Hobby Fluid Compute can scale invocations, but shared provider quotas and Supabase capacity remain bottlenecks;
- no global provider budget or concurrency cap is implemented;
- long TTS/parser jobs must not rely on the 30-second API function.

### Render Free
- render.yaml defines a Free web service, not a background worker;
- free service sleeps and uses ephemeral storage;
- no durable worker or persistent disk is configured;
- B2/B3 cannot be treated as production-safe on this service.

### Supabase Free
- can support small shared admission counters/leases;
- has finite database and shared compute quotas;
- not an unlimited Redis or job queue;
- if shared admission storage is unavailable, new expensive provider work must fail closed or degrade safely.

## 5. Required admission algorithm

For every request:
1. canonicalize subject and capability identity;
2. validate typed input and strict raw body boundary;
3. verify dependency readiness;
4. check rights/privacy and evidence requirements;
5. select compute class B0–B3;
6. check measured input, wall-time, memory, output and concurrency budgets;
7. reserve provider tokens/audio if the task uses an external provider;
8. run inline only if B0/B1 profile is approved and the request fits;
9. otherwise defer/deny; never silently downgrade B2/B3 to inline;
10. validate output structurally and with its A1/A2/A3 assurance profile;
11. emit explicit admission and release state.

## 6. Measurement requirements

For every candidate B0/B1 capability:
- min/typical/max input;
- worst-case valid input;
- CPU time and wall time;
- peak RSS;
- input/output bytes;
- cold import and warm execution;
- 1/2/5/10 concurrent calls;
- error/timeout/partial-output behavior;
- exact Python/package/runtime/container versions;
- independent oracle correctness;
- Vercel and/or Render exact target environment.

Do not use laptop timing to approve Vercel or Render limits. No measurements are claimed in this document.

## 7. Assurance overlay and release states

Compute class does not imply correctness. Use separate states:
- execution admission: admitted_inline | admitted_worker | deferred_worker_required | dependency_missing | resource_exceeded | blocked;
- assurance: A0 structural | A1 independent oracle | A2 source/expert | A3 high-impact review;
- claim release: supported | partially_supported | needs_review | unverified | blocked.

A0-only outputs may be previewed with an explicit unverified label but cannot receive a verified badge or update calibrated mastery. A3 outputs remain blocked until approved review/policy.

## 8. Historical tier corrections

Document 187's B0–B4 labels mixed compute and human-review requirements. This document corrects the model:
- compute uses B0–B3 only;
- human/source review is represented by assurance A2/A3 and claim-release state;
- do not preserve B4 as a compute tier.
The underlying provisional capability classifications from Document 187 are retained where still relevant, but current source, host config and unmeasured resource state take precedence.

## 9. Acceptance criteria

- All 58 capabilities have an explicit provisional compute class and assurance target.
- No capability is called production-ready based on class alone.
- B0/B1 admission requires exact target-runtime measurement and enforced limits.
- B2/B3 remain deferred until an isolated runtime/worker is deployed and proven.
- B4 is not used as a compute class.
- Shared retrieval and three shared tools are not double-counted.
- Current local SQLite RAG persistence is not treated as shared/durable.
- Provider/token/audio budget is reserved before external call.
- No runtime executes a capability whose dependency/resource profile is unmeasured.
- High-impact/regulated outputs have explicit A2/A3 release gates.

## 10. Status and next work

- Static resource matrix: completed for 58 declarations.
- Runtime measurements: none.
- Capability admission implementation: none.
- Vercel/Render MindLoom deployment: not visible in connected accounts.
- Worker: none deployed in the connected Render workspace.
- Provider budget: not implemented.
- No source, test, dependency, database, migration, CI or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 239 — create the final dependency graph for all architecture blockers and owner decisions, with a single implementation sequence and explicit prerequisites; then prepare the architecture freeze package without declaring it approved. No implementation before owner approval.
