# 25-Subject Lesson Benchmark, Expert Review & Learning-Gain Evidence Audit

**Document ID:** MINDLOOM-ARCH-BENCH-216  
**Research batch:** 213  
**Status:** IN_RESEARCH / DRAFT — evaluation methodology only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** tests/subject_topic_benchmark.py, tests/test_subject_topic_quality.py, tests/test_subject_teaching_guides.py and learning-quality claims.

## 1. Executive finding

MindLoom's benchmark is unusually explicit about separating structural output checks from factual accuracy and learning gain. It:
- evaluates shared AIEngine.generate_lesson across 25 subject contexts;
- uses ephemeral prompts and does not persist them as curriculum;
- checks lesson structure and write/pronounce/explain sequence contracts;
- includes a 10-dimension human-review template;
- explicitly sets learning_gain_measured=false;
- requires human pronunciation, semantic explanation and factual board-grounding review.

But the benchmark is not yet a complete evaluation system:
- the 10-dimension rubric is a template, not evidence that independent reviews have been completed;
- each case has one review object, not a multi-reviewer workflow;
- human_review_completed currently counts non-empty reviewer_notes, not completion of all 10 scores, reviewer identity, blinding or inter-rater agreement;
- automated checks are structural/contract checks and cannot verify factual or conceptual truth;
- no learner outcome study is performed;
- the 145-prompt figure appears in documentation, but the code calculates expected_total dynamically from the current prompt dictionaries; the actual total must be taken from a completed run artifact, not assumed from docs.

## 2. Current benchmark implementation facts

Source inspection of tests/subject_topic_benchmark.py shows:
- live benchmark requires GROQ_API_KEY and a working AI client; otherwise it exits without running;
- all_cases is constructed from TOPIC_CASES and ADDITIONAL_SUBJECT_CASES plus one SEQUENCE_STRESS_CASE per subject;
- expected_total is computed dynamically;
- report records prompt_count, subject coverage, model, generation status, structure assessment, sequence assessment, review template and learning_gain_measured=false;
- concurrency is 1 and the report supports resumable checkpoints;
- checkpoint semantics state it is evaluation cache only, not learner history/curriculum;
- the report says the benchmark exercises AIEngine.generate_lesson and subject_engine_executed_for_lesson=false.

The automated structure score is 5 checks:
1. title present;
2. step count in level range;
3. spoken explanation per step;
4. board content per step;
5. final step is a question.

The teaching-sequence contract checks:
1. sequence exists and is bounded;
2. write/pronounce/explain fields are non-empty and bounded;
3. write units reconstruct board content exactly;
4. explanation adds meaning rather than echoing write/pronounce;
plus at least three steps.

These checks validate output form, not whether the spoken explanation is correct, whether pronunciation is natural, or whether the learner learned the concept.

## 3. Review completion metric defect

The current report computes human_review_completed as the number of cases with a truthy reviewer_notes field.

This is insufficient:
- a reviewer can add notes without scoring any dimension;
- a reviewer can score one dimension and still leave the rest empty;
- no reviewer identity/qualification is required;
- no independent second reviewer is required;
- no timestamp or rubric version is recorded;
- no blind-to-model status is required;
- no adjudication record exists.

Therefore this field must not be interpreted as completed expert review. Rename or replace it with explicit metrics:
- review_records_submitted;
- review_records_complete;
- cases_with_two_independent_reviews;
- cases_with_critical_error;
- reviewer_agreement_computed;
- adjudications_pending/completed.

A review is complete only if all required dimension scores, critical-error status, reviewer identity/role, rubric version, timestamp and conflict declaration are present. Identity must be authenticated, not a free-text label.

## 4. Evaluation evidence layers

Report separate scorecards:

### Layer A — schema/structure
- output parse success;
- required lesson fields;
- step counts;
- board/narration alignment structure;
- sequence reconstruction;
- malformed output rate.

### Layer B — factual and conceptual correctness
- factual claims checked against authoritative source or independent oracle;
- critical factual error rate;
- unsupported citation/source claims;
- conceptual completeness and internal consistency;
- correct assumptions, units and scope.

### Layer C — pedagogy
- level appropriateness;
- explanation sequencing;
- worked example quality;
- misconception prevention;
- active recall and feedback quality;
- transfer/generalization support;
- cognitive load and accessibility.

### Layer D — voice and visual quality
- Bangla/English pronunciation correctness;
- prosody, pace, naturalness and intelligibility;
- word/board synchronization;
- notation rendering and legibility;
- mobile/keyboard/screen-reader usability.

### Layer E — learner outcomes
- baseline knowledge;
- immediate learning;
- delayed retention;
- transfer to novel problems;
- completion/attrition;
- time-on-task and learner-reported confidence as secondary signals.

A pass in one layer cannot substitute for another.

## 5. Ten-dimension rubric governance

The current dimensions are:
- factual_accuracy;
- conceptual_completeness;
- reasoning_validity;
- level_appropriateness;
- examples_and_transfer;
- misconception_prevention;
- active_recall;
- spoken_language_quality;
- board_visual_quality;
- uncertainty_and_source_honesty.

Keep the 0–4 ordinal scale, but define observable anchors for every score per dimension. "3=good" without behavior anchors creates reviewer drift.

For each dimension:
- 0: critical failure or unusable;
- 1: major gaps;
- 2: partial / mixed;
- 3: meets expected standard;
- 4: strong, precise and effective;
- NA: dimension genuinely not applicable, with rationale; do not silently score NA as zero or omit it from denominator.

A critical factual/safety error must override the arithmetic average and block high-quality designation. The threshold for "critical" must be defined by subject-specific policy and reviewed by subject experts.

## 6. Independent review design

Recommended process:
1. Freeze lesson/model/prompt versions and fixture provenance.
2. Remove provider/model identity from reviewer view where feasible.
3. Randomize review order.
4. Assign at least two independent qualified reviewers to a stratified subset; high-risk or critical claims may require additional review.
5. Reviewers score independently before discussion.
6. Compute agreement before adjudication.
7. Adjudicate disagreements and retain both original scores plus adjudication.
8. Record reviewer expertise, language proficiency and conflict declaration.
9. Publish per-dimension distributions and uncertainty, not only one mean score.

Use agreement statistics appropriate to the scale:
- ordinal ratings: weighted Cohen's kappa for two raters, or an appropriate multi-rater ordinal agreement method;
- composite continuous scores: ICC only when the model, unit of analysis and absolute-agreement/consistency choice are specified;
- also report exact agreement and within-one-point agreement.

Do not calculate inter-rater reliability from a single reviewer per case. Reliability is not validity: reviewers can agree and still apply a flawed rubric.

## 7. Sampling strategy across 25 subjects

Use stratified sampling over:
- all 25 subjects;
- Bengali and English output;
- beginner/intermediate/advanced;
- explanation, calculation, comparison, procedure, reasoning and visual/graph intents;
- capability-backed vs no matching capability;
- source-grounded vs no retrieved evidence;
- model/provider and prompt version;
- easy, boundary, ambiguous and adversarial input classes.

A fixed number of prompts per subject is a coverage floor, not statistical sufficiency. Determine sample sizes from the desired confidence interval width, expected error rate, reviewer capacity and cost. Avoid claiming representative quality from a few prompts.

For model comparisons:
- use matched prompts and controlled generation settings;
- repeat stochastic generations where needed to estimate variance;
- separate prompt-level paired comparisons from independent sample comparisons;
- record failures, refusals and timeouts, not just accepted lessons;
- do not cherry-pick the best output.

The benchmark should report per-subject and per-language confidence intervals and show missing strata.

## 8. Factuality and source-verification protocol

For factual claims:
- break the lesson into atomic claims;
- record claim text, step/board location and evidence source;
- distinguish supported, contradicted, unsupported and not-verifiable;
- record source version/date and jurisdiction when relevant;
- use independent domain experts for contested/high-impact claims;
- do not treat model self-critique or a second generation as independent evidence.

For deterministic computations:
- bind the result to a capability contract;
- independently recompute;
- record input/output digests, oracle version, units and tolerance.

For history and social sciences:
- preserve source attribution and distinguish fact, interpretation and causal claim.
For law/health/psychology:
- apply high-impact policy and qualified review; prompt guidance alone is not enough.

## 9. Voice and board evaluation

Mechanical timeline alignment is not perceptual voice quality. Human review should assess:
- phoneme/word pronunciation;
- Bengali conjunct and loanword handling;
- stress, pauses, prosody and naturalness;
- teacher-like calmness vs flat text reading;
- speech speed and intelligibility;
- whether a spoken word matches the visible written unit;
- whether approximate alignment is clearly marked as approximate.

Automated acoustic measures can help monitor signal quality, duration and clipping, but they cannot by themselves establish naturalness or pedagogical effectiveness.

Review on representative browsers/devices and low-bandwidth conditions. Separate provider failure, missing voice, empty audio, alignment incomplete and perceptual quality.

## 10. Learning-gain study design

A learning-gain claim requires learner evidence, not model output inspection.

Minimum study design:
- define a narrow target skill and approved assessment items;
- consent and privacy/ethics review;
- baseline test before intervention;
- intervention lesson and controlled exposure;
- immediate posttest with equivalent but non-identical items;
- delayed retention test after a preregistered interval;
- transfer task with novel contexts;
- appropriate comparison group or randomized assignment where feasible;
- account for prior knowledge, attrition, exposure and assistance;
- preregister primary outcome and analysis plan;
- report effect size, confidence intervals and missing data;
- use blinded scoring for constructed responses where feasible.

A pre/post gain without a comparison condition cannot establish that MindLoom caused the gain; other factors can explain improvement. NCES evidence guidance discusses the unique causal value of random assignment and the limitations of simple pre/post designs: https://nces.ed.gov/sites/default/files/ncee/document/2024/11/evidence_based.pdf.

Immediate posttest is not long-term retention. Research on online tutorials has shown immediate score gains can decline substantially over days/weeks, so delayed testing is essential: https://pmc.ncbi.nlm.nih.gov/articles/PMC2517967/.

## 11. Fairness and language equivalence

For Bengali and English:
- evaluate equivalent constructs, not literal translation only;
- keep reading complexity from becoming an irrelevant barrier to a non-language skill;
- review technical vocabulary and accepted answer variants;
- evaluate Bangla text rendering, punctuation, Unicode normalization and spoken pronunciation;
- test for differential item functioning when enough response data exists;
- compare performance and error rates by language form;
- do not compare raw scores across language forms before evidence of equivalence.

The Standards for Educational and Psychological Testing emphasize validity, reliability and fairness as separate concerns. Sources: https://www.apa.org/science/programs/testing/standards.aspx and https://ncme.org/resources/books/testing-standards/.

## 12. Benchmark report schema improvements

Recommended report fields:
- benchmark_version, prompt_set_version, rubric_version;
- code revision, model/provider/version, generation parameters;
- prompt_count derived from fixtures and per-stratum counts;
- generated, rejected, error, timeout, skipped counts;
- structural and sequence-contract results;
- expert review record counts and completeness;
- inter-rater agreement and adjudication;
- factual claim verification results;
- critical error count;
- voice/board perceptual review results;
- learner-study results in a separate artifact;
- explicit score semantics and confidence intervals.

Never combine automated structure score, expert rubric score and learner outcome into one blended number.

## 13. Acceptance criteria

- Benchmark denominator is computed from versioned fixtures.
- Every result records code/model/prompt version.
- Automated scores are labelled structure/contract only.
- Human review completeness checks every dimension and authenticated reviewer metadata.
- At least two independent reviews are used where agreement is reported.
- Critical errors block high-quality labels.
- All 25 subjects and both language forms have transparent coverage.
- Factuality uses source/oracle evidence, not model confidence.
- Voice naturalness is human-reviewed separately from timeline alignment.
- Learning-gain claims require controlled learner outcome evidence and delayed retention/transfer.
- No benchmark prompt is converted into persistent curriculum or learner skill automatically.

## 14. Research references

- AERA/APA/NCME Standards for Educational and Psychological Testing: https://www.apa.org/science/programs/testing/standards.aspx
- NCME Testing Standards: https://ncme.org/resources/books/testing-standards/
- Inter-rater reliability overview (2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC12331005/
- NCES evidence-based practice guide: https://nces.ed.gov/sites/default/files/ncee/document/2024/11/evidence_based.pdf
- Knowledge retention after an online tutorial: https://pmc.ncbi.nlm.nih.gov/articles/PMC2517967/
- Integrative review of course-intervention assessment: https://pmc.ncbi.nlm.nih.gov/articles/PMC10159610/

## 15. Next batch

Batch 214 — consolidate the architecture's remaining blockers into a dependency-ordered closure plan, with explicit gates, source evidence, owner decisions, and no overlapping/duplicate work. This will prepare the architecture for a final readiness decision without pretending that unapproved runtime implementation has occurred.

**No live benchmark was run, no learner study was conducted, and no source/test/prompt/database/dependency/deployment changed.**
