# MindLoom Research Evidence Ledger — Learning Science v1

**Status:** Initial source-triage ledger, not a systematic review.  
**Repository branch:** `quality/fix-lesson-fixture-board-rhythm-ci`  
**Purpose:** prevent broad learning-science claims and effect sizes from becoming product rules without checking the underlying study, population, outcome, comparator and limitations.

## Decision summary

1. Retrieval practice, distributed practice and worked examples have meaningful research support, but their effects depend on task, prior knowledge, feedback, timing and outcome. MindLoom should use them as selectable pedagogical tools, not rigid global rules.
2. ICAP is a useful framework for describing observable learner engagement. It is not a universal law that every interactive activity beats every constructive or active activity.
3. Standard BKT estimates a binary skill state using initial mastery, learning transition, guess and slip parameters. The original formulation does not model forgetting; adding forgetting or hierarchical priors is a separate modeling choice that requires validation.
4. FSRS is a spaced-review scheduler grounded in memory-state prediction and schedule optimization research. It should schedule review items, not stand in for a curriculum prerequisite graph or conceptual mastery model. The underlying published evidence includes app-specific review logs; transport to MindLoom's subject-learning tasks is unproven.
5. One 2025 randomized study reports lower delayed retention after unrestricted ChatGPT-assisted study in a particular undergraduate AI-learning setting. Its sample and setting do not establish that all AI tutoring harms learning. It motivates testing anti-crutch designs, not banning assistance.
6. Multimedia principles are conditional design guidance. Captioning and text alternatives remain essential for accessibility and learner choice; avoid applying a blanket “no text with audio” rule.

## Evidence records

### E1 — Retrieval practice / classroom quizzing

- **Source:** Yang, Luo, Vadillo, Yu & Shanks (2021), *Testing (quizzing) boosts classroom learning: A systematic and meta-analytic review*, Psychological Bulletin 147(4), 399–435. DOI: https://doi.org/10.1037/bul0000309
- **Source type:** systematic review and meta-analysis; not a single primary experiment.
- **Reported sample:** 222 independent studies; data from 48,478 students.
- **Reported pooled estimate:** overall testing effect g = 0.499 in the reviewed classroom settings.
- **Moderators stated in abstract:** control learning strategy, test-format consistency, material matching, corrective feedback, number of repetitions, administration location/time, treatment duration and experimental design.
- **MindLoom implication:** retrieval prompts can be offered at useful lesson boundaries and in review sessions; do not force a quiz after every explanation. Keep immediate assisted task completion separate from unassisted delayed retention.
- **Limits:** pooled estimate is not a MindLoom target or guaranteed gain; transfer depends on the included study designs and moderator conditions.
- **Publication/retraction check:** bibliographic and abstract metadata reviewed; independent retraction-database check remains open.

### E2 — Retrieval, spacing and interleaving in authentic school classrooms

- **Source:** Camp et al. (2026), *A Meta-Analysis of the Effectiveness and Boundary Conditions of Retrieval Practice, Distributed Practice, and Interleaved Practice in Authentic School Classrooms*, Educational Psychology Review. DOI: https://doi.org/10.1007/s10648-026-10225-5
- **Source type:** three-level meta-analysis; not a primary experiment.
- **Reported sample:** 53 studies, 7,303 participants, 233 effect sizes (studies published 2006–2024).
- **Reported pooled estimates:** retrieval/testing g = 0.37; spacing g = 0.20; interleaving g = 0.40.
- **Reported moderators:** knowledge type, post-test format, practice/test format matching, comparison condition, retention interval, spacing ratio, and feedback provision/timing.
- **MindLoom implication:** schedule retrieval and spaced practice based on skill/item characteristics and retention interval. Avoid one fixed interval or a universal interleaving schedule.
- **Limits:** classroom-study averages do not identify the best schedule for every learner, age, language or domain. Treat 2026 results as current evidence to appraise further, not as a guaranteed product effect.
- **Publication/retraction check:** publisher page and abstract metadata reviewed; independent retraction-database check remains open.

### E3 — ICAP engagement framework

- **Source:** Chi & Wylie (2014), *The ICAP Framework: Linking Cognitive Engagement to Active Learning Outcomes*, Educational Psychologist 49(4), 219–243. DOI: https://doi.org/10.1080/00461520.2014.965823
- **Source type:** theoretical framework article with empirical support drawn from laboratory and classroom studies.
- **Framework:** observable engagement modes are Interactive, Constructive, Active and Passive; the authors propose an ordering hypothesis and discuss limitations/caveats.
- **MindLoom implication:** lesson actions can invite explanation, prediction, concept mapping and meaningful dialogue. Measure the learner's actual contribution rather than labeling a lesson “interactive” because a chat box exists.
- **Limits:** the hierarchy is a framework/hypothesis, not a guarantee that any interaction is productive. Interaction quality, task design, learner prior knowledge and control conditions matter.
- **Primary-source follow-up:** inspect the article's cited experiments for each specific MindLoom activity before defining acceptance thresholds.

### E4 — Expertise reversal / adaptive guidance

- **Source:** Kalyuga, Ayres, Chandler & Sweller (2003), *The Expertise Reversal Effect*, Educational Psychologist 38(1), 23–31. DOI: https://doi.org/10.1207/S15326985EP3801_4
- **Source type:** research review of experimental literature.
- **Claim supported:** instructional assistance effective for inexperienced learners can lose effectiveness or become counterproductive as expertise grows.
- **MindLoom implication:** start with sufficient explanation and worked examples when prior knowledge is weak; reduce redundant guidance only after independent evidence of competence. Do not infer expertise from one correct response.
- **Limits:** adaptation must be domain- and learner-evidence-sensitive; the review does not provide a universal mastery cutoff for MindLoom.

### E5 — Expertise reversal quantitative synthesis

- **Source:** *A cornerstone of adaptivity – A meta-analysis of the expertise reversal effect* (2025), Learning and Instruction 98, 102142. DOI: https://doi.org/10.1016/j.learninstruc.2025.102142
- **Source type:** meta-analysis of 60 experimental studies, 5,924 participants and 176 effect sizes.
- **Reported results:** low-prior-knowledge learners favored high-assistance instruction (d = 0.505); high-prior-knowledge learners favored low-assistance instruction (d = -0.428).
- **Reported moderators/qualification:** educational status, prior-knowledge assessment and content domain; evidence was less clear for younger learners and some humanities/language contexts. The asymmetry suggests novice assistance is more robust than withholding help from experts.
- **MindLoom implication:** example fading should be conservative and evidence-based; do not use a single accuracy threshold to withdraw support across subjects.
- **Limits:** these pooled effects are not direct predictions for MindLoom. Read the full paper and domain-specific moderator analyses before implementation decisions.

### E6 — Standard Bayesian Knowledge Tracing (BKT)

- **Source:** Corbett & Anderson (1994/1995), *Knowledge Tracing: Modeling the Acquisition of Procedural Knowledge*, User Modeling and User-Adapted Interaction 4, 253–278. DOI: https://doi.org/10.1007/BF01099821
- **Source type:** original model and tutoring-system research.
- **Standard parameters:** initial learned probability P(L0), transition/learning probability P(T), guess probability P(G), and slip probability P(S).
- **Key limitation:** standard BKT is a binary learned/unlearned skill model and assumes no transition from learned back to unlearned; it therefore does not explicitly model forgetting.
- **MindLoom implication:** BKT is a possible explainable per-skill baseline, not a ready-made complete learner model. Preserve attempts, evidence timing, hints and assisted/independent status; evaluate calibration and held-out predictions.
- **Important mismatch with current code:** current `estimate_cohort_mastery()` fits pyBKT over supplied cohort event sequences and returns latest learner-skill estimates. It requires at least two learners per skill and at least two responses per learner-skill. It is an isolated, consent-gated analytics function, not proof of a production-integrated per-learner hierarchical BKT model or forgetting model.
- **Limits:** original tutoring results were in a specific procedural programming context. Generalization across all MindLoom subjects must be tested.

### E7 — FSRS / memory-state scheduling

- **Source A:** Ye, Su & Cao (2022), *A Stochastic Shortest Path Algorithm for Optimizing Spaced Repetition Scheduling*, KDD 2022. DOI: https://doi.org/10.1145/3534678.3539081
- **Source B:** Su, Ye, Nie, Cao & Chen (2023), *Optimizing Spaced Repetition Schedule by Capturing the Dynamics of Memory*, IEEE Transactions on Knowledge and Data Engineering 35(10), 10085–10097. DOI: https://doi.org/10.1109/TKDE.2023.3251721
- **Source type:** algorithm research papers; scheduler/model evaluation based on real-world app review logs and simulation.
- **Research scope:** memory-state prediction and review schedule optimization; the 2022 work describes a large MaiMemo review-log dataset and a stochastic-shortest-path scheduler. The 2023 paper studies memory dynamics and reports comparisons with its selected baselines.
- **MindLoom implication:** consider FSRS only for review scheduling of discrete memory items (e.g., vocabulary, facts, formulas) after checking event compatibility, parameter estimation, and held-out calibration. Keep conceptual skill mastery and prerequisite dependencies separate.
- **Limits:** app-specific review logs and simulated conditions do not prove improved conceptual learning, far transfer or outcomes across all subjects. “FSRS-6” must be version-pinned and evaluated against simple baselines on MindLoom-appropriate data before adoption.
- **Current status:** no FSRS package or runtime integration is approved by this ledger.

### E8 — Generative AI as a possible cognitive crutch

- **Source:** Barcaui (2025), *ChatGPT as a cognitive crutch: Evidence from a randomized controlled trial on knowledge retention*, Social Sciences & Humanities Open. DOI: https://doi.org/10.1016/j.ssaho.2025.102287
- **Source type:** randomized controlled trial.
- **Reported design:** n = 120 undergraduates learning AI; ChatGPT-assisted study compared with traditional non-AI study; surprise retention test 45 days later.
- **Reported result:** the abstract reports 57.5% correct for the AI-assisted group and 68.5% for the traditional group, t(83) = -3.19, p = .002, d = 0.68.
- **MindLoom implication:** test whether graduated hints, learner predictions, independent attempts and post-solution explanation improve unassisted retention compared with unrestricted answer delivery.
- **Limits:** one study, one domain, one learner population and one intervention contrast. It does not show that all AI tutoring is harmful, nor does it isolate which MindLoom anti-crutch feature would work. Read methods, attrition, group allocation and analysis before relying on the estimate.
- **Publication/retraction check:** publisher abstract reviewed; independent retraction-database check remains open.

### E9 — Multimedia learning and learner-paced segmentation

- **Source:** Mayer (2005 chapter; later handbook editions), *Principles for Managing Essential Processing in Multimedia Learning: Segmenting, Pretraining, and Modality Principles*. DOI: https://doi.org/10.1017/CBO9780511816819.012
- **Source type:** research synthesis/chapter summarizing experimental tests.
- **Claim summarized:** learner-paced segments may reduce essential overload; the chapter reports support across experimental tests for segmenting, pretraining and modality principles.
- **MindLoom implication:** support pause, resume, learner-paced progression and semantic chunks in the teaching board; test timing and comprehension on actual devices.
- **Limits:** a chapter summary and its median effect sizes are not a direct guarantee for word-by-word Bangla speech. Verify the cited experiments and task characteristics before applying quantitative effects.

### E10 — Multimedia redundancy, contiguity and accessibility qualification

- **Source:** Mayer & Fiorella (2021 handbook chapter), *Principles for Reducing Extraneous Processing in Multimedia Learning*. DOI: https://doi.org/10.1017/9781108894333.019
- **Source type:** research synthesis/chapter.
- **Claim summarized:** coherence, signaling, redundancy, spatial contiguity and temporal contiguity are discussed as ways to reduce extraneous processing.
- **MindLoom implication:** synchronize relevant spoken words with the board, remove decorative clutter, and visually signal the current writing/speech unit.
- **Accessibility constraint:** do not convert the redundancy principle into a ban on captions, transcripts or text alternatives. The blueprint correctly keeps captions user-controllable and accessibility-aware.
- **Limits:** visual/audio synchronization quality and learning impact require direct device and learner testing; the principle does not prove word-level TTS timestamp availability.

## Code-to-evidence implications (current branch source inspection)

- `src/teaching_strategy.py` is a deterministic, topic-independent rule selector. It includes a `misconception_repair` strategy sequence and correctly states that an error signal is not a diagnosis. This is a strategy suggestion, not a persistent candidate-hypothesis model with counter-evidence, confidence calibration and discriminating-question history.
- `src/learner_context.py` summarizes mastery and recurring error counts. It uses thresholds to create bounded prompt context; it does not itself estimate a calibrated latent skill state or distinguish causal misconception from slips.
- `src/engines/learning_analytics.py` imports pyBKT and River lazily, requires explicit consent, pseudonymous IDs and caller-supplied events. pyBKT is used for cohort fitting; River ADWIN detects a response-error distribution shift, not forgetting or ability. Calibration evaluation requires caller-asserted out-of-sample predictions but cannot verify the provenance itself.
- These components are useful foundations, but do not establish a live learner-facing BKT + FSRS system, a misconception diagnosis service, or evidence of learning impact.

## Open research tasks before setting product thresholds

1. Verify publication status, corrections and retractions for each cited paper in authoritative registries.
2. Read full methods/results and extract sample, age, domain, comparator, follow-up, attrition, effect size and uncertainty.
3. Trace each review/meta-analysis estimate to primary studies and identify dependent samples or moderator effects.
4. Inspect the supplied blueprint's remaining specific research claims (Bangla TTS, browser speech boundary events, MathJax/SRE locale, AI tutoring and delayed transfer) separately.
5. Define MindLoom's own pre-registered evaluation; do not use published pooled effects as acceptance thresholds.
6. Do not add FSRS, new BKT variants or other dependencies until a code/data audit demonstrates need and a representative, consented, leakage-safe evaluation set exists.

## References

- Yang et al. (2021): https://pubmed.ncbi.nlm.nih.gov/33683913/
- Camp et al. (2026): https://link.springer.com/article/10.1007/s10648-026-10225-5
- Chi & Wylie (2014): https://doi.org/10.1080/00461520.2014.965823
- Kalyuga et al. (2003): https://doi.org/10.1207/S15326985EP3801_4
- Expertise reversal meta-analysis (2025): https://doi.org/10.1016/j.learninstruc.2025.102142
- Corbett & Anderson (1994/1995): https://doi.org/10.1007/BF01099821
- Ye et al. (2022): https://doi.org/10.1145/3534678.3539081
- Su et al. (2023): https://doi.org/10.1109/TKDE.2023.3251721
- Barcaui (2025): https://doi.org/10.1016/j.ssaho.2025.102287
- Mayer (2005): https://doi.org/10.1017/CBO9780511816819.012
- Mayer & Fiorella (2021): https://doi.org/10.1017/9781108894333.019
