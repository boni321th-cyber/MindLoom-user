# MindLoom Autonomous Universal Teaching Intelligence
## First-Principles Architecture, Orchestration and Benchmarking Blueprint

**Status:** Research and engineering blueprint; not a claim that all capabilities are implemented.
**Scope:** Shared teaching intelligence across the existing 25 topic-independent Subject Engines.
**Implementation policy:** Research first, inspect existing code, make the smallest evidence-backed change, test independently, then iterate. No dummy code/data/tests, no topic or chapter hardcoding inside engines, no unnecessary dependencies, and no merge or production deployment without explicit approval.

## 1. First-principles objective

MindLoom should help learners build durable, independently usable knowledge—not merely produce correct-looking explanations or increase assisted-practice scores. Success must be measured by unassisted mastery, delayed retention, near/far transfer, learner agency, time-on-task, cognitive load and equitable outcomes.

The blueprint treats cognitive-science findings as design hypotheses and constraints to test, not universal laws. Effect sizes and study summaries supplied in the research brief must be independently checked against primary publications and study limitations before they are used as acceptance thresholds or product claims. Retracted or secondary-only claims must not be treated as benchmark evidence.

### Design principles

1. **Evidence before implementation:** trace every proposed capability to an existing code path, a primary research source, and a measurable acceptance test.
2. **Learner agency over answer delivery:** scaffold the learner's thinking; avoid creating dependence on the assistant.
3. **Adaptive assistance:** provide explicit instruction and worked examples when evidence suggests novice status, then fade assistance as competence grows. Do not infer expertise from one correct answer.
4. **Active and constructive learning:** use retrieval, self-explanation, elaboration, interleaving and transfer when appropriate; do not force quizzes into every interaction.
5. **Independent verification:** an LLM's self-assessment is not proof. Use external oracles, reviewed rubrics and held-out learner outcomes.
6. **Topic-independent architecture:** subject engines expose domain capabilities. Topics, questions and lesson content are runtime inputs and evaluation cases, never hardcoded engine curricula.
7. **Explainability and privacy:** learner-model decisions must expose bounded evidence and uncertainty; collect only consented, necessary data.
8. **$0-first operation:** prefer browser-native and open-source options, lazy loading and replaceable providers. Free tiers are not assumed unlimited.

## 2. Six-layer target architecture

| Layer | Responsibility | Key controls |
|---|---|---|
| 1. Presentation & Multimodal Canvas | Responsive UI, teaching board, SVG/Canvas, MathJax, audio, optional captions | Coherence, signaling, spatial/temporal contiguity, segmentation, accessible alternatives |
| 2. Pedagogical Control & Dialogue Orchestrator | Teaching strategy, dialogue state, hints, example fading, pacing and checkpoints | ICAP-informed activity, novice/expert adaptation, anti-crutch policy |
| 3. Adaptive Student Modeling | Skill mastery, uncertainty, forgetting, misconceptions and review scheduling | Explainable BKT-family model + FSRS scheduling; cold-start and calibration safeguards |
| 4. 25 Subject Engines & Tool Orchestrator | Domain adapters, deterministic tools, cross-disciplinary routing and sandbox placement | Capability contracts, resource limits, deterministic execution where possible |
| 5. Independent Quality Verification | Domain oracles, pedagogical policy, multimodal QA, calibration and equity review | Fail-closed on unverifiable critical outputs; human oversight for high stakes |
| 6. Knowledge Graph & Telemetry Store | Skill/prerequisite graph, consented learner events, evaluation datasets and audit records | Pseudonymization, access controls, retention limits, student-level split and leakage checks |

These are logical layers, not a mandate to create six new services or duplicate existing modules. First map existing modules and responsibilities to the layers.

## 3. Pedagogical Control and Dialogue

### 3.1 Shared strategy control

Extend the existing shared Teaching Strategy Selector rather than creating a parallel selector. Candidate policy inputs include task intent and response mode; learner's explicitly supplied goal and confidence; verified, sufficiently recent mastery evidence; recurring error evidence with sample count and uncertainty; prerequisite status; time since last successful retrieval; and accessibility, language and pacing preferences.

Every decision should contain a policy version, selected strategy, reason codes, evidence provenance, confidence/uncertainty, next checkpoint and fallback. Missing or malformed evidence must result in a conservative fallback, not fabricated learner traits.

### 3.2 Dynamic Example Fading

Use a gradual sequence where appropriate:
1. fully worked example with explanation of why each step is valid;
2. partially completed example with one or more missing steps;
3. guided problem with progressively smaller hints;
4. independent problem;
5. near-transfer and far-transfer problem.

Advance or fade assistance only on evidence from independent learner work, not merely completion, time spent or model-generated confidence. Permit the learner to request a worked example. Do not withhold essential information in safety-critical or accessibility contexts.

### 3.3 Anti-crutch policy

- Ask the learner to predict, explain, choose a next step or attempt a small action when pedagogically useful.
- Give graduated hints before revealing a full solution in practice mode.
- After revealing a solution, require a meaningful learner action before marking independent mastery.
- Keep explanation and answer disclosure distinct from mastery evidence.
- Never penalize a learner for asking for an explanation or accessibility support.

### 3.4 Misconception diagnosis

Do not label a misconception from a single wrong answer. Maintain candidate hypotheses with evidence, counter-evidence and uncertainty. Use a discriminating follow-up question or a short contrasting task to distinguish conceptual misunderstanding, prerequisite gap, arithmetic slip, language ambiguity and careless execution. Only promote a hypothesis after sufficient evidence and allow it to be corrected.

## 4. Bangla prosody and multimodal synchronization

The user-facing teaching experience should feel like a calm teacher writing and explaining—not a screen reader reading a finished slide.

### 4.1 Word-level synchronized teaching

Target pipeline:
1. lesson content is represented as semantic board events and utterance segments;
2. a pronunciation/normalization stage produces spoken forms for Bangla, English and mixed-language terms;
3. neural TTS returns audio plus word/phoneme timestamps when supported;
4. board renderer reveals the corresponding word or symbol in sync with audio;
5. pause, resume, seek, speed and replay operate against a stable timeline;
6. optional captions are available, with accessible alternatives.

A Web Speech API fallback may be used only where its actual device/browser behaviour is validated. Do not assume boundary events, pause/resume or voice availability is consistent across mobile browsers. Do not claim exact synchronization when only sentence-level timing is available.

### 4.2 Bangla text normalization and prosody

Research and test aspirated/unaspirated contrasts; dental/retroflex distinctions; conjunct consonants; chandrabindu and nasalization; inherent vowel realization and schwa behavior; Bangla numerals, dates, currency and lakh/crore grouping; code-switching and English technical vocabulary; and regional voice preferences (bn-BD and bn-IN), without treating accent as ability.

Build a curated, consent-safe pronunciation evaluation set with native-speaker review. Measure intelligibility, pronunciation error, prosodic naturalness, latency and word-timestamp alignment separately.

### 4.3 Mathematical speech

Evaluate MathJax and Speech Rule Engine integration, including semantic MathML/AST handling and a Bangla verbalizer if the required locale is unavailable. Multi-letter identifiers must be represented semantically as identifiers/words rather than blindly spelled character-by-character. Verify generated speech against the original expression and accessible math representation.

### 4.4 Multimedia principles

Apply Mayer's CTML principles selectively: coherence, signaling, spatial and temporal contiguity, segmenting, pre-training, modality and accessibility. Captions remain user-controllable. Do not apply a blanket rule that text must never accompany audio: captions, transcripts and text alternatives are necessary for accessibility and user choice. Test whether each presentation reduces extraneous load without removing needed information.

## 5. Subject engines and deterministic tool orchestration

The existing 25 Subject Engines remain the domain execution layer. The matrix below is a capability-planning taxonomy from the research brief, not authorization to add 25 new engines or hardcode topic lists. First create a crosswalk to the repository's canonical engine registry and identify overlap, missing capabilities and existing libraries.

| Domain capability family | Candidate tools / execution | Verification and pedagogy focus |
|---|---|---|
| Arithmetic & Number Sense | Step oracle, number line, fraction bars | Place value, fraction operations, concrete-to-abstract |
| Algebra & Symbolic Math | SymPy/CAS equivalence | Sign, distribution, worked-example fading |
| Geometry & Trigonometry | SVG diagrams, proof graph | Diagram reasoning, angle/side relations |
| Calculus & Analysis | SymPy, NumPy, plotting | Limits, rates, derivative/integral checks |
| Probability & Statistics | NumPy/SciPy/Pandas, Monte Carlo | Base rates, correlation/causation, data interpretation |
| Linear Algebra | NumPy matrix operations and visualizations | Geometric/algebraic dual representation |
| Classical Physics | 2D physics tools, dimensional analysis | Free-body diagrams, force/motion reasoning |
| E&M & Optics | Circuit and ray-diagram tools | Voltage/current, series/parallel, ray reasoning |
| Chemistry & Stoichiometry | Equation balancing, molecular visualization | Mole/mass, oxidation state, micro/macro links |
| Biology & Genetics | Labeled diagrams, Punnett/phylogeny graphs | Gene/allele, evolution misconceptions |
| Earth, Climate & Astronomy | Orbital/climate simulation, GIS | Causal chains and spatial systems |
| Computer Science & Programming | Python/JS sandbox, tests, trace tools | Debugging, state, recursion, off-by-one |
| Data Structures & Algorithms | Step animator, complexity analysis | Tracing, invariants, complexity |
| AI, ML & Data Science | Notebook/simulation, loss plots | Overfitting, leakage, evaluation |
| Engineering & Electronics | CAD/logic/circuit simulation | Constraints, units, design-build-test |
| Economics & Finance | Supply-demand and scenario calculators | Marginal/average, inflation and assumptions |
| History & Civics | Timelines, maps, primary-source comparison | Source criticism, causality, presentism |
| Geography & Geopolitics | Maps and demographic visualization | Projection, spatial pattern, causal restraint |
| Psychology & Cognitive Science | Experiment demonstrations, ethical rubric | Evidence quality and myth correction |
| Philosophy, Logic & Ethics | Logic/truth-table oracle, argument maps | Counterexamples and fallacies |
| Literature & Critical Reading | Annotation and concordance | Close reading, interpretation vs summary |
| Writing & Rhetoric | Rubric and revision-diff tools | Thesis, evidence, clarity and revision |
| Second Language Acquisition | Pronunciation analysis, spaced vocabulary | Retrieval, conversation and fossilization |
| Music Theory & Ear Training | Web Audio, pitch and rhythm tools | Listening/visual coordination |
| Medical, Health & Practical Skills | Reviewed case trees and checklists | Educational scope, no personal diagnosis |

### 5.1 Tool placement

- **Browser/WASM:** small, bounded, privacy-friendly deterministic tasks when startup, memory and mobile performance are acceptable.
- **Base API:** routing, orchestration and lightweight deterministic operations.
- **Optional worker:** heavier scientific, GIS, simulation, OCR or ML workloads with strict resource limits.
- **External service:** only if necessary, replaceable, privacy-reviewed and cost-compatible.

Pyodide package availability does not prove package compatibility or acceptable mobile performance. Benchmark cold start, warm start, memory, download size, execution time and failure recovery on low-end Android devices before adoption. Validate package hashes/integrity and sandbox permissions. Do not load large packages for conceptual lessons.

## 6. Adaptive student model: BKT + FSRS, with challengers

### 6.1 Proposed baseline

- Use an explainable BKT-family model as the initial skill-state estimator, with hierarchical priors and a validated forgetting extension only where data supports it.
- Use FSRS as a review scheduling component for memory items; do not treat it as a complete concept or prerequisite model.
- Represent prerequisites and misconception hypotheses separately from per-skill mastery.
- Preserve evidence counts, timestamps, item difficulty, hints, independent/assisted status and uncertainty.

Do not implement DKT/SAKT or another neural model as the default without sufficient consented, representative, student-split data and demonstrated improvement over simple baselines. Candidate challengers may run in shadow mode.

### 6.2 Evaluation dimensions

Keep these distinct: **Prediction** (next-response or recall prediction), **Calibration** (probabilities match observed frequencies), **Application** (model outputs improve teaching decisions), and **Impact** (decisions improve unassisted learning and retention).

Compare against simple baselines (e.g., recent accuracy and logistic/PFA-style models). Report cold-start and low-data performance, calibration, subgroup performance and confidence intervals. Avoid training/test leakage across a learner's timeline.

## 7. Independent verification gates

1. **Deterministic Tool Oracle Gate:** validate calculations, transformations, code and scientific outputs with independent tools, property tests or curated references. Record tool/version, inputs, tolerances and result. If no oracle exists, label the answer unverified and constrain claims.
2. **Pedagogical Policy & Anti-Crutch Gate:** inspect answer disclosure, hint progression, learner agency, strategy consistency and evidence used for mastery updates.
3. **Multimodal & Math Speech QA Gate:** validate board/audio event alignment, mathematical semantics, pronunciation, captions and accessibility. Check both audio and text alternatives; do not reject accessible captions as a redundancy violation.
4. **Calibration, Equity & Human Oversight Gate:** evaluate calibration and error rates across language, dialect, device and other ethically collected cohorts. Human review is required for high-stakes grading, certification and sensitive decisions.

LLM self-review may find candidate issues but cannot be the independent verifier for its own output. Critical verification failures must block publication or visibly downgrade the claim.

## 8. Comparative benchmarking protocol

**Primary outcome: Unassisted mastery**—the learner solves and explains new tasks without MindLoom or AI assistance.

Required outcome families:
- immediate post-test;
- delayed retention at at least 1 day, 1 week and (where feasible) one semester;
- near transfer with changed format;
- far transfer to a new context;
- time-on-task and perceived cognitive load/motivation;
- learner agency and help-seeking behaviour;
- subgroup/equity outcomes across language, dialect, device and socioeconomic context where ethically collected.

Experimental design:
- Pre-register hypotheses, outcomes, exclusion rules and analysis.
- Use randomized or otherwise defensible comparison designs where feasible; distinguish observational results from causal claims.
- Compare pedagogically guarded MindLoom against appropriate baselines, including ordinary instruction or unguarded assistance only when ethically approved.
- Split datasets by learner, not random interaction rows. Keep each learner's future interactions out of training.
- Compare against simple baselines and report effect sizes, confidence intervals, attrition and missing-data handling.
- Separate immediate assisted performance from unassisted and delayed outcomes.
- Report null, negative and subgroup results; do not cherry-pick.
- Require independent replication before broad claims of universal effectiveness.

No single published effect size in the supplied brief should become MindLoom's success threshold. Recheck every cited primary source, population, outcome, comparator, duration and analysis before using it.

## 9. Evidence and source-validation ledger

Before implementation, create a source ledger for each research claim: primary paper/DOI/stable URL; publication status and retraction/correction; study design, sample and population; intervention and comparator; outcome definition and follow-up duration; effect size, uncertainty and analysis method; limitations and applicability to MindLoom; and the exact architecture decision the evidence informs.

Secondary summaries and vendor claims may guide discovery but cannot be the sole support for quantitative claims. Specifically recheck the studies and numerical claims named in the supplied brief, including retrieval practice, classroom quizzing, transfer, ICAP, refutation texts, novice/expert guidance, AI-crutch risks, pedagogically constrained AI tutoring, BKT/DKT/FSRS comparisons, Bangla TTS and browser speech support. Check current browser support directly against primary compatibility documentation and real-device tests.

## 10. Staged implementation plan

| Stage | Work | Exit evidence |
|---|---|---|
| 0. Research and code crosswalk | Verify sources; map six layers to current modules; crosswalk 25 engine names; inventory existing capabilities and duplication | Evidence ledger, architecture map, gap matrix; no code changes required |
| 1. Pedagogical control | Audit existing Teaching Strategy Selector; add evidence-aware example fading, hint policy and anti-crutch checks only where missing | Deterministic policy tests, adversarial cases, learner-action checks |
| 2. Misconception diagnosis | Candidate hypotheses, confidence, counter-evidence and discriminating questions | Expert-labelled dataset, false-positive/false-negative report |
| 3. Student model | Audit existing learner context, learning analytics and database pipeline; calibrate BKT baseline; add FSRS only for appropriate review items | Student-level split, calibration, retention and scheduling comparisons |
| 4. Independent verification | Map existing lesson quality gate and domain oracles; close gaps without duplicating gates | Independent oracle tests, failure-injection and policy tests |
| 5. Multimodal/Bangla voice | Audit current board/audio pipeline; word timing, normalization, math speech and accessibility | Real-device matrix, native-speaker review, alignment and latency metrics |
| 6. Tool orchestration | Audit actual 25 engines and library adapters; browser/WASM vs worker benchmark | Verified capability matrix, sandbox tests, mobile resource measurements |
| 7. Knowledge graph and telemetry | Audit existing schema and consent controls; add only missing prerequisite/evidence links | Privacy review, retention policy, leakage tests and access audit |
| 8. Comparative evaluation | Run pilot and pre-registered AI-free outcome study | Unassisted mastery, delayed retention, transfer, equity and uncertainty report |

Stages may overlap only when dependencies and test evidence are explicit. Each stage starts with repository inspection and research; no speculative rewrite.

## 11. Immediate next actions

1. Verify current branch head and CI for the Teaching Strategy Selector work; resolve failures before expanding scope.
2. Add this blueprint as the umbrella architecture document and link it from README.
3. Build a **current-code crosswalk**: existing modules, routes, data stores, libraries and tests mapped to the six layers and 25 canonical engines.
4. Build a **research evidence ledger** for the quantitative claims in the supplied brief; correct, qualify or exclude unsupported claims.
5. Prioritize the next code work from measured gaps. The next likely candidate is misconception diagnosis, but only after verifying overlap with existing assessment/error-pattern and learner-context code.
6. Do not merge or deploy without explicit approval.

## 12. Non-goals and safeguards

- Do not create topic-specific engines or hardcoded chapter/lesson curricula.
- Do not add a dependency because it appears in a proposed matrix; benchmark and prove a real capability need first.
- Do not use synthetic or dummy learner outcomes as proof of learning gain.
- Do not treat successful code execution, a valid JSON response, prompt wording or a quality-gate pass as proof of educational effectiveness.
- Do not infer medical diagnoses or make high-stakes decisions autonomously.
- Do not claim universal superiority from one subject, one cohort or short-term post-tests.
