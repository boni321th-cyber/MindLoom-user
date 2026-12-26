# Assessment Item Quality, Answer-Key Verification & Uncertainty-Aware Mastery Architecture

**Document ID:** MINDLOOM-ARCH-MASTERY-212  
**Research batch:** 209  
**Status:** IN_RESEARCH / DRAFT — learning measurement design only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Depends on:** 210 learner evidence audit; 211 canonical subject registry audit.

## 1. Executive decision

Do not use the current LLM-generated MCQ answer key as unquestioned grading truth, and do not call cumulative correct/attempt percentage "mastery."

A robust learner model requires three distinct evidence objects:
1. **Assessment item validity** — is the question clear, aligned to one skill, and supported by lesson/source evidence?
2. **Answer-key correctness** — is the designated answer actually correct under the stated assumptions?
3. **Learner evidence** — what does the response reveal about the learner's current skill state, accounting for guessing, slips, item difficulty, ambiguity and uncertainty?

Only after all three are established should an observation update a calibrated learner model. FSRS belongs to review scheduling and memory-retention prediction, not as a substitute for skill mastery.

## 2. Research basis and implications

### 2.1 Bayesian Knowledge Tracing

The original Corbett & Anderson (1995) BKT model tracks a latent learned/unlearned state for a specific skill. Its classical parameters are:
- P(L0): initial probability the skill is learned;
- P(T): probability of transition to learned after an opportunity;
- P(G): probability of a correct guess while unlearned;
- P(S): probability of an incorrect slip while learned.

The model updates posterior knowledge after observing a correct/incorrect response, then applies the learning transition. Parameters are estimated empirically for each rule/skill, not chosen arbitrarily. Source: Corbett & Anderson paper, including parameter definitions and update equation: https://perso.liris.cnrs.fr/pierre-antoine.champin/2014/m2iade-ia2/_static/893CorbettAnderson1995.pdf.

BKT is not automatically valid for every subject. It assumes a meaningful skill unit and interpretable observation opportunity. If one item mixes several skills, maps to the wrong skill, or has an incorrect key, the update is invalid.

### 2.2 Assessment item quality

The 2023 Educator's Blueprint on high-quality MCQ design recommends defining objectives/scope, writing concise stems, testing knowledge rather than test-taking tricks, using independent and plausible options, writing useful explanations and gathering validity evidence. It notes that three options may sometimes be sufficient; MindLoom should not change its four-option format without pilot evidence. https://onlinelibrary.wiley.com/doi/full/10.1002/aet2.10836.

A systematic review of automatic question generation reports that expert review is commonly used as an initial quality check, but questions also need student administration to obtain empirical difficulty, discrimination and reliability evidence. https://link.springer.com/article/10.1007/s40593-019-00186-y.

A 2025 study of 270 AI-generated MCQs across nine tools reported 80% violated at least one item-writing guideline and 73.7% were likely to cause major measurement error without revision. This does not establish the quality of MindLoom's own questions, but it strongly argues against trusting model output based only on JSON shape. https://www.mdpi.com/2227-7102/15/2/144.

### 2.3 FSRS

FSRS is a spaced-repetition scheduler built around memory difficulty, stability and retrievability. It predicts recall/retention and schedules reviews; it does not identify whether a learner understands a broad subject skill. Official Open Spaced Repetition project: https://open-spaced-repetition.github.io/. Anki documentation describes desired retention and scheduling, not subject mastery: https://docs.ankiweb.net/deck-options.html.

Therefore:
- BKT/related learner models estimate skill-state evidence;
- IRT/Rasch can model item difficulty/discrimination and scale scores when data suffices;
- FSRS schedules when to review material/cards;
- these models may interoperate but cannot be collapsed into one score.

## 3. AssessmentItemContract v1

Every generated item should be stored as an immutable, versioned assessment artifact.

Required fields:
- item_id, item_version, subject_id, skill_ids[];
- lesson_id/session_id and lesson_content_digest;
- learning_objective_ref and item_type;
- stem and options;
- correct_answer_ref, not only a bare A/B/C/D string;
- answer_rationale and distractor_rationales;
- evidence_refs[] identifying exact lesson steps, source spans or computation receipts;
- assumptions, units and expected response semantics;
- generation_model/provider/version and prompt-template version;
- answer_key_validation_status;
- item_quality_status;
- reviewer status where required;
- difficulty_estimate and evidence basis;
- exposure_count and item history;
- locale/language and translation/equivalence metadata;
- created_at, expiry, retirement reason.

Do not store raw model output as an approved assessment item. Keep generation provenance and validated learner-facing item as distinct artifacts.

## 4. Item lifecycle

Recommended lifecycle:
1. drafted;
2. structurally_valid;
3. objective_aligned;
4. evidence_grounded;
5. answer_key_verified;
6. ambiguity_checked;
7. review_required or pilot_eligible;
8. empirically_calibrated;
9. active;
10. suspended/retired.

The item may not become gradeable until it reaches answer_key_verified and ambiguity_checked. High-impact or ambiguous items require human review. An item with no independent answer check remains formative/unscored, not mastery evidence.

## 5. Answer-key verification classes

### V0 — structural only
- JSON schema and field validation.
- Not gradeable for calibrated mastery.
- Suitable only for draft preview.

### V1 — deterministic exact verification
- Answer is computed from a canonical capability with a typed schema.
- Independent recomputation or formal proof is available.
- Units, assumptions, tolerance and input/output digests recorded.
- Suitable for bounded numerical/formal questions after independent checks.

### V2 — source-grounded factual verification
- Correct answer supported by trusted source references and exact lesson/source spans.
- Contradictory sources and date/jurisdiction/version scope handled.
- May still require expert review for contested domains.

### V3 — qualified human review / empirical validation
- Qualified reviewer confirms correctness, ambiguity and domain suitability.
- Student pilot data supports item difficulty/discrimination/reliability.
- High-impact legal/health/psychological assessment requires stronger review and cannot infer diagnosis.

Only V1–V3 items may contribute to a calibrated skill model, and only within the capability/skill scope that was verified. V0 can be used as unscored practice with transparent labeling.

## 6. Deterministic answer verification workflow

For every item:
1. Bind item to one or more versioned skill IDs and lesson evidence.
2. Parse answer semantics into a typed expected representation.
3. Verify exactly one option is correct under explicit assumptions.
4. Verify each distractor is incorrect for a documented reason.
5. Compare answer rationale to the correct option and source evidence.
6. For numeric/formal items, recompute using an independent oracle.
7. For factual items, check source evidence and temporal/jurisdiction scope.
8. Run ambiguity and duplicate-option checks.
9. Reject if evidence is missing, contradictory, or if multiple options are defensible.
10. Save a verification receipt with item digest, oracle/source/reviewer identity and result.

The same LLM that generated the question must not be the only verifier. A second call to the same model is not independent evidence. A deterministic string/schema check cannot verify domain truth.

## 7. Skill mapping for all 25 subjects

Capability IDs are not learner skills. A capability such as projectile_motion is a computational operation; a skill graph describes what a learner can understand or perform. Do not add topic/chapter lists inside engine implementations.

Use a versioned, external Skill/Concept Graph with:
- stable skill_id;
- canonical subject_id;
- concept/competency statement;
- prerequisites and dependency edges;
- observable evidence criteria;
- assessment objective mapping;
- language/localization variants;
- cognitive demand level;
- skill version and deprecation mapping.

Each of the 25 subjects needs its own reviewed skill ontology and assessment blueprint. The common schema can be shared, but the skill content and observable evidence must be domain-reviewed.

| Subject | Skill-map evidence requirements |
|---|---|
| Mathematics | symbolic reasoning, representation, procedure selection, proof/justification, transfer; distinguish calculation fluency from conceptual understanding |
| Physics | model selection, units/dimensions, assumptions, diagrams, causal reasoning, limiting cases |
| Chemistry | representation, formula/reaction interpretation, stoichiometry, molecular structure, equilibrium assumptions and lab safety |
| Biology | sequence/data interpretation, mechanisms, systems reasoning, experimental design, evidence vs hypothesis |
| Geography | spatial reasoning, coordinate/map interpretation, scale, physical/human systems and data provenance |
| ICT | logic, data representation, digital systems, security/privacy concepts and applied troubleshooting |
| Economics | model assumptions, equilibrium/elasticity interpretation, incentives, evidence and limitations |
| Statistics | data quality, distribution, inference assumptions, uncertainty, interpretation and misuse detection |
| English | reading comprehension, grammar in context, composition, argument/evidence and pragmatic communication |
| Bangla | reading/writing, grammar, morphology, orthography, semantics and register; Unicode/tokenization-aware assessment |
| Electronics | circuit interpretation, units, component behavior, measurement and safety |
| Astronomy | scale/reference frames, orbital models, observations, uncertainty and model limits |
| Music | rhythm, pitch, notation, listening, structure and performance; distinguish computational pitch conversion from musicianship |
| History | chronology, sourcing, corroboration, causation, context and historiography |
| Computer Science | algorithms, data structures, programming reasoning, testing, complexity and secure coding |
| Business Management | strategy, operations, organizational reasoning, evidence-based decisions and assumptions |
| Accounting & Finance | statement interpretation, accounting principles, cash flow, risk, time value and ethical reporting |
| Psychology | research methods, measurement, bias, interpretation and non-diagnostic ethical limits |
| Sociology & Anthropology | social theory, field methods, cultural context, ethics, sampling and representation |
| Political Science | institutions, political systems, electoral methods, evidence, comparative analysis and neutrality |
| Philosophy & Ethics | argument validity, conceptual analysis, normative frameworks, counterexamples and uncertainty |
| Law | jurisdiction, authority hierarchy, issue spotting, statutory/case interpretation and legal ethics; no legal advice claim |
| Engineering | system modeling, units, assumptions, safety factors, design constraints and failure analysis |
| Health & Sports Science | anatomy/physiology concepts, measurement, training principles and safety; no diagnosis or individualized medical prescription |
| Arts & Design | visual principles, accessibility, composition, critique, intent and audience; computational contrast is not total design quality |

## 8. Learner evidence and uncertainty model

Keep raw observations separate from latent estimates.

### Raw observation
- learner_id;
- item_id/version;
- skill_ids with weights;
- response correctness and response type;
- response time (optional and privacy-reviewed);
- hint/assistance exposure;
- attempt number;
- item quality/answer-key verification state;
- evidence provenance;
- timestamp;
- confidence/uncertainty metadata.

### Derived skill state
- skill_id and skill_graph_version;
- model_type and model_version;
- posterior mastery estimate;
- uncertainty/credible interval;
- evidence_count and effective evidence_count;
- slip/guess or item discrimination parameters;
- last evidence time;
- calibration status;
- stale/recalibration flag.

Do not overwrite observations when the model changes. Recompute derived state from immutable observations and versioned parameters.

## 9. BKT update requirements

For binary skill evidence, classical BKT maintains prior P(L) and parameters P(T), P(G), P(S). For a correct response:
P(L | correct) = P(L)(1-P(S)) / [P(L)(1-P(S)) + (1-P(L))P(G)].
Then learning transition:
P(L_next) = P(L | response) + [1-P(L | response)]P(T).

For an incorrect response:
P(L | incorrect) = P(L)P(S) / [P(L)P(S) + (1-P(L))(1-P(G))].
Then apply the same learning transition if the model assumes learning opportunity after the attempt.

These equations are not sufficient by themselves. MindLoom must:
- fit/validate parameters per skill or defensible skill family;
- use item-quality gates before updating;
- model guess/slip rather than treating correct/incorrect as perfect evidence;
- prevent one item that maps to multiple skills from updating every skill as if independently observed;
- monitor calibration and predictive validity;
- account for assistance, hints, retries and repeated exposure;
- use a fallback insufficient-evidence state when data is sparse;
- validate fairness across language, age/grade and relevant cohorts without sensitive inference.

Do not hardcode one global parameter set for all 25 subjects. A pilot should compare simple baselines against BKT and measure whether BKT improves predictive calibration and learning decisions.

## 10. Beyond binary BKT

Potential models should be evaluated only after item/skill quality is established:
- BKT: interpretable binary skill-state model; needs skill-specific observations and parameters.
- Performance Factors Analysis: models counts of successes/failures per skill; does not directly model a latent binary mastery state.
- IRT/Rasch: item difficulty/discrimination and learner ability on a calibrated scale; needs sufficient response data and unidimensionality/fit checks.
- Multidimensional IRT: only if construct structure and data volume justify it.
- Deep Knowledge Tracing: data-hungry and less interpretable; not a sensible first model for a $0 constrained product without large validated data.
- Rule-based evidence thresholds: transparent cold-start baseline; must report uncertainty and not overclaim mastery.

Start with a transparent raw-evidence dashboard plus conservative BKT pilot for carefully mapped skills. Do not deploy opaque deep models before enough reliable data exists.

## 11. FSRS integration boundary

FSRS should schedule retrieval practice for a specific memory unit/card/concept after a valid review observation. It does not directly decide that a broad skill is mastered.

A safe relationship:
- Skill model identifies weak/uncertain concepts or prerequisites.
- Learning system creates reviewable knowledge units tied to those concepts.
- FSRS schedules those units using recall history and desired retention.
- Successful recall observations may be evidence for the skill model only when item mapping and answer quality are valid.
- Scheduling state and skill mastery remain separate tables/APIs.

FSRS should not schedule from invalid/unverified quiz items, and the learner model should not treat a due date or successful review interval as proof of conceptual understanding.

## 12. Validation and calibration metrics

Item-level:
- difficulty (proportion correct);
- discrimination (e.g. point-biserial where assumptions fit);
- distractor selection frequency;
- omission rate;
- ambiguity/appeal rate;
- exposure and leakage;
- differential item functioning / language-equivalence review.

Model-level:
- log loss;
- Brier score;
- calibration curve/slope/intercept;
- expected calibration error with careful binning;
- predictive accuracy as a secondary metric;
- false mastery / false weakness rates;
- calibration by subject/skill and approved cohorts;
- intervention utility and learning gain in controlled evaluation.

Do not optimize only accuracy. A model can rank learners well but be poorly calibrated; mastery decisions need calibrated uncertainty and consequence-aware thresholds.

## 13. Staged migration from current raw score

Stage 0 — label truthfully:
- preserve current mastery_score as legacy raw accuracy;
- rename in API/UI presentation to observed accuracy (or explicitly label legacy);
- stop displaying it as a probability of mastery.

Stage 1 — immutable evidence:
- add item version, answer-key status, lesson digest, skill mapping and attempt provenance;
- existing attempts without reliable item provenance remain legacy evidence.

Stage 2 — item quality gate:
- new generated items start unscored/draft;
- only V1–V3 verified items can contribute to calibrated model;
- invalid/ambiguous items are retired and excluded from mastery.

Stage 3 — model pilot:
- select a small, reviewed set of skills across multiple subjects;
- estimate BKT parameters using validated data;
- compare against raw accuracy and rule-based baseline;
- report uncertainty and calibration.

Stage 4 — gradual expansion:
- expand subject-by-subject only after skill maps, item quality and model calibration pass;
- keep all 25 subjects represented in the taxonomy plan, but do not fake calibration where data is absent.

Stage 5 — FSRS:
- enable scheduling separately for validated reviewable knowledge units;
- monitor retention and workload; never merge scheduler output into mastery score.

## 14. Acceptance gates

- Every assessment item has a versioned objective, skill mapping and lesson/source evidence.
- No LLM-authored key becomes gradeable solely from JSON shape.
- All numeric/formal items have deterministic independent verification or remain unscored.
- Every item has exactly one defensible correct answer and documented distractor rationale.
- High-impact subject items are review-gated.
- All 25 subjects have an explicit skill-map owner/review plan.
- Raw accuracy is not presented as calibrated mastery.
- One correct/incorrect response cannot create a 100%/0% mastery claim.
- BKT parameters are empirically fit and calibrated, not guessed.
- FSRS remains a separate scheduling system.
- Model versions and observations are immutable/replayable.
- Privacy, retention, RLS and subject taxonomy migrations are reviewed before deployment.

## 15. Research references

- Corbett & Anderson (1995), Knowledge Tracing: https://perso.liris.cnrs.fr/pierre-antoine.champin/2014/m2iade-ia2/_static/893CorbettAnderson1995.pdf
- Educator's Blueprint: A how-to guide for developing high-quality multiple-choice questions (2023): https://onlinelibrary.wiley.com/doi/full/10.1002/aet2.10836
- Systematic Review of Automatic Question Generation for Educational Purposes: https://link.springer.com/article/10.1007/s40593-019-00186-y
- Effectiveness Study of Generative AI Tools Used to Develop MCQ Items (2025): https://www.mdpi.com/2227-7102/15/2/144
- Open Spaced Repetition / FSRS: https://open-spaced-repetition.github.io/
- Anki FSRS documentation: https://docs.ankiweb.net/deck-options.html

## 16. Next batch

Batch 210 — research the 25-subject skill graph governance and assessment blueprint process in greater depth: skill identity, prerequisite DAG integrity, cross-subject competencies, objective-to-item mapping, Bangla/English equivalence, reviewer workflows, cold-start policy and longitudinal validation. No source code or database changes before explicit approval.

**No source, tests, prompts, dependencies, database, migration, merge or deployment changed.**
