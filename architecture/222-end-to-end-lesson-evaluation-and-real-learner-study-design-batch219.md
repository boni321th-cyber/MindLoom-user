# End-to-End Lesson Evaluation & Real Learner Study Design — 25 Subjects

**Document ID:** MINDLOOM-ARCH-EVAL-222  
**Research batch:** 219  
**Status:** IN_RESEARCH / DRAFT — evaluation protocol proposal only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

MindLoom's current evidence supports regression and structural behavior, not real learning effectiveness:
- 655 Python tests and 2 browser E2E tests passed in the recorded CI run;
- 55 direct deterministic subject-capability cases exist across 25 engines, but do not prove full orchestration or independent correctness;
- the 215-prompt live benchmark generated 54 lessons, 53 sequence-contract passes and 161 unavailable/failed prompts; 447 rate-limit errors were recorded;
- the live benchmark did not execute subject-specific engines, complete human educator review or measure learning gain;
- the 190-prompt offline benchmark checks structural coverage, not factual truth or learner outcomes;
- no delayed retention/transfer study or native Bangla/English educator review was found.

Therefore MindLoom must not claim "teaches better", "mastery", "25 engines proven" or "human-level tutoring" from current CI or prompt-generation counts.

## 2. What the research evidence says — and does not say

### 2.1 Traditional intelligent tutoring systems
Xu et al. (2019) meta-analysis of K-12 reading-comprehension ITS included 19 studies/13 publications and approximately 10,000 students. It reported a positive pooled effect, but the standardized-measure comparison with human tutoring was much smaller (effect size 0.20). The topic was reading comprehension, not modern generative AI across 25 subjects.

### 2.2 K-12 ITS systematic review
Charland et al. (2024) reviewed 20 studies and 2,853 students, mainly quasi-experimental STEM studies. Effects were generally positive against traditional instruction but diminished against non-intelligent tutoring systems. The review called for longer interventions and more diverse samples.

### 2.3 Generative AI tutor evaluation
Jurenka et al. (2024) proposed an evaluation-driven approach using seven educational benchmarks and educator/learner evaluation for LearnLM-Tutor. It supports multi-dimensional evaluation, not a claim that prompt engineering alone creates effective learning.

### 2.4 Pedagogical dialogue benchmarks
Maurya et al. (2024) introduced MRBench with 192 conversations and 1,596 responses, using eight pedagogical dimensions for mathematical mistake remediation. The study reports that an LLM evaluator had limited understanding of richer pedagogical concepts and that expert human tutors outperformed novice tutors. This is a useful evaluation reference, but it is limited to mathematics mistake-remediation dialogue and does not establish learning gain across subjects.

### 2.5 Emerging learner-outcome studies
- A 2025 exploratory UK classroom RCT reported 165 students across five schools, with expert tutors supervising LearnLM messages. The AI-supported group performed at least as well as the human-chat comparison on measured outcomes and was 5.5 percentage points more likely to solve novel problems on later topics. This is promising but small, mathematics-focused and human-supervised.
- StudentBench (2026) reports 2,383 adult English-speaking participants and GRE learning outcomes, with AI tutoring statistically equivalent to expert human tutoring in its study. The paper excerpt notes no months-long retention measure, no non-AI practice control, and no test across languages/devices/educational settings. Treat it as emerging evidence, not proof for Bangla K-12 or MindLoom's 25 subjects.

**Synthesis:** well-designed tutoring systems can improve learning, but results depend on subject, comparison condition, intervention length, tutor supervision, assessment validity and learner population. Engagement and fluent dialogue are not learning outcomes.

## 3. Evaluation layers — do not collapse them

| Layer | Primary question | Evidence |
|---|---|---|
| L0 Contract | Is the lesson structurally valid? | Schema/sequence tests |
| L1 Capability | Does the subject capability execute? | Direct tests |
| L2 Orchestration | Can the learner question reach the right engine safely? | Router/planner/orchestrator integration |
| L3 Correctness | Are claims/calculations correct and supported? | Independent oracle/source audit |
| L4 Pedagogy | Does the explanation teach well? | Blinded educator rubric and dialogue review |
| L5 Multimodal | Is voice natural and board/voice mapping correct? | Native-speaker review and alignment tests |
| L6 Learning | Does the learner retain and transfer knowledge? | Controlled learner study, delayed post-test |
| L7 Equity | Does quality vary across language, subject, grade, device or learner group? | Stratified subgroup analysis |

A pass at L0 cannot be reported as L3, L4 or L6.

## 4. 25-subject benchmark design

### 4.1 Coverage axes
For each of the 25 subject roots:
- subject and domain;
- at least multiple concept/KC types once taxonomy exists;
- Bangla, English and code-switch where relevant;
- beginner/intermediate/advanced learner context;
- intents: explain, solve, calculate, derive, prove, compare, analyze, translate, create;
- input type: natural language, structured values, formula, graph, text/code;
- misconception/learner error type;
- modality: board-only, voice+board, captions on/off;
- guest/authenticated behavior where applicable.

Use a balanced incomplete block design for the full matrix rather than attempting every Cartesian combination. Report denominators per subject and language. Do not let high-volume Mathematics tests hide a weak Law/Bangla/Arts result.

### 4.2 Subject-specific gold sets
Each subject needs:
- capability vectors and independent oracles;
- source-backed factual questions;
- educator-authored lesson objectives;
- common misconception cases;
- validated assessment items;
- Bangla/English terminology and notation where relevant;
- examples with explicit units/assumptions;
- adversarial and out-of-scope prompts.

Gold answers must be independently authored/reviewed, not generated by the same model being evaluated.

### 4.3 Automated quality metrics
- capability route accuracy;
- input schema rejection precision;
- independent oracle agreement;
- claim evidence precision/recall;
- unsupported-claim rate and severity;
- unit/notation correctness;
- lesson schema and board reconstruction;
- pedagogical rubric agreement with expert labels;
- voice pronunciation/naturalness;
- exact/mapped/phrase/segment/estimated alignment proportions;
- API failure/rate-limit/latency/resource metrics.

Report confidence intervals and per-subject/per-language breakdowns.

## 5. Educator review protocol

Use two independent subject reviewers for high-risk or ambiguous lessons; at least one subject expert plus one language reviewer for Bangla/English language quality. Add a third adjudicator for disagreements.

Rubric dimensions:
1. factual/technical correctness;
2. completeness and no missing reasoning steps;
3. clarity and age/level appropriateness;
4. sequence and pacing;
5. explanation of why each step is needed;
6. worked example quality;
7. misconception detection/correction;
8. appropriate scaffolding without answer over-disclosure;
9. cultural/linguistic fit;
10. accessibility and notation clarity;
11. source/claim transparency;
12. learner autonomy and optional practice.

Reviewers must see the lesson and question but be blinded to provider/model where possible. Record inter-rater agreement and adjudication. An LLM judge can triage but cannot replace human review for pedagogy or high-impact facts.

## 6. Real learner study — staged design

### Stage A: Feasibility and usability pilot
Purpose:
- test consent, onboarding, audio/board usability, device compatibility and study procedures;
- estimate assessment variance, attrition and clustering for power calculations;
- identify confusing lessons and safety incidents.

This pilot is not a learning-effectiveness trial and should not be used to claim impact.

### Stage B: Controlled learning study
Recommended design:
- randomize learners or classes to MindLoom vs a clearly defined comparison condition;
- comparison content, time-on-task and learning objectives should be matched;
- if classes are randomized, account for intraclass correlation;
- pre-register primary outcome, analysis, exclusions and subgroup hypotheses;
- blind outcome scorers and educators where feasible;
- maintain teacher/guardian support and a safe escalation path.

Possible comparison sequence:
1. MindLoom teacher-style multimodal lesson;
2. matched standard digital/teacher-led lesson;
3. later component study comparing MindLoom board+voice against the same lesson without one modality to isolate modality effects.

Do not run a three-arm study before feasibility/power calculations. Human tutoring is a useful benchmark but may be too expensive and difficult to standardize as the only comparator.

### Stage C: Delayed retention and transfer
- immediate post-test after learning;
- delayed retention test after a pre-specified interval (e.g. 1–4 weeks, selected for subject/course cadence);
- near-transfer problem with changed surface details;
- far-transfer problem requiring the same concept in a new context;
- independent test without AI assistance;
- optional later follow-up for longer retention if feasible.

The primary endpoint should be a delayed independent learning outcome, not number of messages, lesson completion or satisfaction.

## 7. Sample size and statistical analysis

Do not pick an arbitrary sample size. Determine it from:
- smallest educationally meaningful effect;
- pilot variance;
- desired power (commonly 80–90%);
- type-I error and multiple primary outcomes;
- class/school clustering and intraclass correlation;
- expected attrition and missing delayed tests;
- subject/language subgroup requirements.

Analysis:
- intention-to-treat primary;
- pre-specified mixed-effects model for learner/class/item clustering;
- baseline score adjustment;
- subject and language effects;
- confidence intervals and standardized effect sizes;
- multiplicity correction for secondary outcomes;
- missing-data sensitivity analysis;
- report treatment fidelity and teacher intervention.

Do not infer causal effect from a before/after uncontrolled cohort. Do not pool all 25 subjects into one effect without reporting heterogeneity and subject-level uncertainty.

## 8. Bangladesh/Bangla and multilingual evaluation

- Bangla native reviewers must check pronunciation, script, technical vocabulary, colloquial clarity and code-switching.
- English reviewers assess accent, technical terms and language level.
- Test low-bandwidth, low-end Android/tablet and desktop workflows.
- Include varied grade/age and prior-knowledge levels.
- Avoid assuming that English-language benchmark performance transfers to Bangla.
- Curriculum overlays should be mapped to the selected official curriculum edition; do not mix boards/years in one unlabeled test set.
- For minors, obtain required ethics approval, parent/guardian consent and learner assent; minimize personal data and allow withdrawal.

## 9. Safety and fairness safeguards

- No high-stakes grading or progression decisions based solely on AI/BKT.
- Learners can always ask for direct explanation; no forced quiz lockout.
- Provide teacher/guardian escalation for incorrect or distressing content.
- Audit error rates by subject, language, grade, device and accessibility need.
- Avoid using demographic attributes to lower instructional quality or deny capability.
- Do not store raw responses longer than necessary; pseudonymize study data.
- Separate research consent from ordinary product terms.
- Pre-register safety incident definitions and stopping rules.

## 10. Release gates

A subject cannot be marked "validated" until:
- capability routeability and schema coverage are complete;
- independent oracle/reference suite passes;
- factual claims have appropriate evidence/review;
- assessment answer keys are validated;
- educator rubric meets the pre-registered acceptance criteria;
- Bangla/English voice review passes where voice is enabled;
- board/voice alignment status is honest and tested;
- accessibility/browser tests pass;
- no unresolved critical safety/privacy issue remains.

A product-wide learning-effectiveness claim requires controlled learner outcomes with delayed retention/transfer, not just subject-level expert review.

## 11. Current baseline and next evidence gap

Current baseline:
- 655 Python tests + 2 browser E2E pass in the recorded CI run;
- 55 direct deterministic capability cases;
- 215 live prompt attempts → 54 generated lessons → 53 sequence passes;
- 447 rate-limit errors;
- zero subject-engine execution in the 215-case live benchmark;
- no native-speaker review;
- no educator gold-set review;
- no delayed retention/transfer study.

Next measurable target:
- first build an evidence-backed 25-subject expert benchmark and end-to-end capability matrix;
- only after it passes, conduct a feasibility pilot;
- then run a powered controlled study.

## 12. Research references

- Xu, Z., Wijekumar, K., & Ramirez, G. (2019). The Effectiveness of Intelligent Tutoring Systems on K-12 Students' Reading Comprehension: A Meta-Analysis. British Journal of Educational Technology. SciSpace: https://scispace.com/papers/the-effectiveness-of-intelligent-tutoring-systems-on-k-12-4uoeq0954b
- Charland et al. (2024). Navigating the Future of Learning: A Systematic Review of AI-Driven Intelligent Tutoring Systems in K-12 Education. SciSpace: https://scispace.com/papers/navigating-the-future-of-learning-a-systematic-review-of-ai-1nfgl5ti72
- Jurenka et al. (2024). Towards Responsible Development of Generative AI for Education: An Evaluation-Driven Approach. arXiv. SciSpace: https://scispace.com/papers/towards-responsible-development-of-generative-ai-for-16uociip7208
- Maurya et al. (2024). Unifying AI Tutor Evaluation: An Evaluation Taxonomy for Pedagogical Ability Assessment of LLM-Powered AI Tutors (MRBench). SciSpace: https://scispace.com/papers/unifying-ai-tutor-evaluation-an-evaluation-taxonomy-for-4pvfh42ojywj
- Google LearnLM Team (2025). AI tutoring can safely and effectively support students: An exploratory RCT in UK classrooms. arXiv. SciSpace: https://scispace.com/papers/ai-tutoring-can-safely-and-effectively-support-students-an-olcb7yt44ahf
- Northcutt et al. (2026). StudentBench: AI and human tutoring yield equivalent GRE learning gains. SciSpace: https://scispace.com/papers/studentbench-ai-and-human-tutoring-yield-equivalent-gre-cuzsximddhpc

## 13. Evidence limitations

SciSpace records used for this research provide abstracts and extracted summaries, not full-text peer-review verification for every 2025/2026 preprint. Treat 2025/2026 emerging studies as provisional until venue/status and full methodology are independently checked. Older ITS meta-analyses are not directly equivalent to generative AI tutors. No study cited here validates MindLoom itself.

## 14. Status

**IN_RESEARCH / DRAFT.** No learner study, educator review, benchmark dataset or consent workflow was run/created. No learning-effectiveness claim is made.

No source code, tests, dependencies, database, migration, API, merge or deployment changed.

**Next:** Batch 220 — final cross-document consistency and readiness audit of the architecture research package through Batch 219, then list any remaining blockers before owner sign-off.
