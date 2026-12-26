# MindLoom Subject-Engine Architecture and Capability Inventory

## 1. Actual architecture

MindLoom registers **25 dedicated subject engines** and separate shared Global AI contexts for general and science. Engines are lazy-loaded through src/engines/global_core.py. Shared diagram, voice, OCR, graph, symbolic mathematics, ingestion, retrieval and analytics capabilities are reusable tools, not extra subject engines.

Registration, declaration and direct execution are separate from:
- learner-facing QuestionRouter selection;
- planner/orchestrator execution;
- validator coverage;
- independent correctness evidence;
- runtime resource admission;
- pedagogical quality and learner learning gain.

No curriculum topic/chapter hierarchy is embedded in engine code. Topics are evaluation inputs or external learner context only.

## 2. Current 58 subject-specific capability declarations

| Subject engine | Declared capability IDs | Current scope |
|---|---|---|
| Mathematics | linear_equation | One symbolic equation capability |
| Physics | projectile_motion; linear_kinematics; work_and_energy | Selected mechanics calculations |
| Chemistry | molecule_analysis; reaction_balance; chemical_equilibrium | Molecular/reaction/equilibrium operations; equilibrium requires additional mechanism and scientific assurance |
| Biology | dna_sequence_analysis | Sequence analysis |
| Geography | great_circle_distance; spherical_polygon_area | Spherical coordinate calculations |
| ICT | base_conversion; truth_table; boolean_expression_truth_table | Number systems and Boolean logic |
| Economics | market_equilibrium; price_elasticity | Selected microeconomics calculations |
| Statistics | descriptive_statistics; frequency_table; pearson_correlation; probability_distribution; hypothesis_test; one_sample_t_test | Descriptive, probability and inference operations |
| Electronics | ohms_law | Basic electrical relation |
| Astronomy | kepler_orbital_period | Idealized Kepler period calculation |
| English | text_profile | Supplied-text profiling, not comprehensive language tutoring |
| Bangla | text_profile | Supplied-text profiling, not comprehensive Bangla NLP |
| Music | midi_pitch_frequency | MIDI pitch-to-frequency conversion |
| History | chronology_audit; timeline_interval_analysis | User-supplied chronology and date arithmetic; not historical fact verification |
| Computer Science | python_static_analysis | Bounded Python AST inspection; never executes submitted code |
| Business Management | break_even_analysis; unit_economics; discounted_cash_flow; inventory_turnover | Bounded financial/business calculations |
| Accounting & Finance | financial_ratios; straight_line_depreciation; cash_conversion_cycle | Supplied statement/asset/working-capital calculations |
| Psychology | likert_scale_score; cronbach_alpha; z_score_standardization | Descriptive scoring/statistical calculations; not diagnosis |
| Sociology & Anthropology | categorical_crosstab; shannon_diversity; gini_coefficient | Descriptive data summaries; not causal explanation |
| Political Science | dhondt_seat_allocation; largest_remainder_allocation; voter_turnout | Electoral mathematics from supplied counts; not election-data verification |
| Philosophy & Ethics | argument_structure; propositional_truth_table; propositional_argument_validity | Formal/structural argument analysis; not truth of premises |
| Law | legal_citation_completeness; irac_structure_check | Citation-field and IRAC structure checks; not legal authority or advice |
| Engineering | axial_member_analysis; simply_supported_beam_center_load; thermal_expansion | Bounded classroom mechanics calculations; not certified design |
| Health & Sports Science | session_training_load; weekly_training_load_summary | Descriptive training-load metrics; not diagnosis or individualized prescription |
| Arts & Design | color_contrast; hsl_color_harmony; palette_contrast_audit | Color conversion and WCAG contrast calculations; not complete design judgement |

**Total: 58 subject-specific declarations across 25 subject engines.**

The 11 later source-grounded engines register 31 of these declarations through src/engines/cross_discipline_capabilities.py. The other 14 engine modules define 27 declarations directly.

## 3. Shared source-grounded capabilities

Subject engines also expose shared domain_query and knowledge_search behavior where registered by their base lifecycle. Retrieval requires approved, attributable source passages and is not a substitute for a deterministic domain capability or a reviewed curriculum.

Passage review is default-deny. Reviewer display text is not authentication. Trusted server-side reviewer authorization must be injected and validated for the subject and document. The public lesson API does not itself establish a general authenticated source-approval workflow.

## 4. Direct test and benchmark scope

- tests/test_subject_engine_capability_matrix.py contains 55 deterministic direct calls through GlobalCore.route across all 25 subjects.
- Three declarations do not have a case in that matrix: Chemistry molecule_analysis, Chemistry chemical_equilibrium and Statistics one_sample_t_test.
- Direct tests do not prove router/planner/orchestrator/validator parity or independent correctness.
- tests/subject_topic_benchmark.py contains 145 ephemeral prompts across 25 subject contexts and exercises the shared AIEngine.generate_lesson. It explicitly records that a subject engine was not executed for lesson generation.
- The automated benchmark score checks lesson structure. It does not certify factual correctness, expert teaching quality or learner learning gain.
- Human expert review and consented learner outcome studies are separate evidence requirements.

## 5. Capability governance and current blockers

Current code has separate hardcoded policy sources:
- QuestionRouter._ENGINE_CONTRACTS and _ALLOWED_SUBJECTS;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES;
- capability_catalog declaration projection.

The catalogue is declarations_only and does not yet provide complete typed input/output schemas or measured/enforced resource profiles. The router and validator are not generated from one canonical contract. The 55-case direct matrix is not an integrated routeability test.

See:
- architecture/205 — capability contract/router/validator audit;
- architecture/206 — exact 25-engine/58-capability parity inventory;
- architecture/207 — proposed routing disposition and schema assurance.

## 6. Learning taxonomy boundary

The repository currently has 25 subject IDs, static subject teaching guides, ephemeral benchmark prompts, capability IDs and session topic/skill string fields. These are not a governed 25-subject skill graph.

Concept IDs, learner skill IDs, capability IDs, topic labels and benchmark prompts must remain distinct. A versioned external skill/concept graph is proposed; it is not yet implemented. No sample prompt or test fixture may be seeded as real curriculum.

## 7. Subject-specific teaching guidance

src/ai_engine.py contains static teaching-method and safety guidance for every subject. tests/test_subject_teaching_guides.py verifies coverage and prompt injection in Bengali and English. These instructions are prompt guidance, not enforceable safety policy, verified subject knowledge or curriculum.

Safety constraints that matter for release must be enforced by server-side policy and UI state, not solely by prompt prose.

## 8. Persistence and deployment caveats

Checked-in migrations constrain six learner tables to 13 subjects plus general; 12 newer engine IDs are missing. This is repository migration evidence only. Live Supabase constraints and row distributions have not been inspected. Do not deploy a taxonomy migration without authorized live-state inspection, staging rehearsal and RLS tests.

## 9. Further quality requirements

1. Canonical typed CapabilityContract generated from source manifests.
2. Router/planner/orchestrator/validator parity for all 58 declarations.
3. Independent oracle/reference evidence for numerical and scientific claims.
4. Measured resource limits and runtime admission.
5. Assessment item answer-key verification before mastery updates.
6. Raw accuracy separated from calibrated skill-state estimates.
7. Reviewed external skill graph for all 25 subjects.
8. Subject-specific factuality, safety and pedagogical regression tests.
9. Learner studies before claims of improved learning.

## 10. Status

This file describes the repository source snapshot and known limitations. It does not claim full subject expertise, full end-to-end coverage, production deployment status or learning gain. Architecture remains IN_RESEARCH / DRAFT on docs/mindloom-architecture-plan.
