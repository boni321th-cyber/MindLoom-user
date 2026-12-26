# Pilot Annotation Sampling, Agreement Protocol & Gold-Set Freeze Criteria

**Document ID:** MINDLOOM-ARCH-VERIFY-177  
**Research batch:** 174  
**Status:** IN_RESEARCH / DRAFT — reproducible pilot sampling plan; no annotator labels or gold set created  
**Source corpus:** Actions run 50836246532, artifact 17456651595, extracted JSON SHA-256 d6fac3882aa190bb61ced18ca30d5a16710c1ff1ad1269606ba0a8d9306971fd  
**Parent documents:** 169–176  
**Scope:** Define a small, reproducible human-annotation pilot using actual benchmark outputs, separate span gold from truth gold, and specify agreement, adjudication and freeze requirements.

## 1. Executive decision

The historical artifact is small enough for a controlled annotation pilot but not representative enough for a final benchmark.

**Pilot recommendation:**
- 2 actual outputs for annotator calibration;
- 18 actual outputs for the independent pilot sample;
- 17 mechanically sequence-valid lessons and 1 mechanically invalid stress lesson in the main sample;
- two independent annotators per sample, plus a third adjudicator for disagreements;
- all other historical outputs retained as unlabelled pilot corpus;
- no final held-out accuracy claim from this artifact.

The 18-case sample covers all 10 subject contexts that produced outputs, and both Bengali and English output languages across the represented subjects. It does not cover the 15 subjects with zero successful output and does not prove Subject Engine execution.

## 2. Corpus and sample frame

### 2.1 Source frame

- 215 prompts attempted across 25 subject contexts.
- 54 lessons generated; 53 sequence-contract passes and 1 sequence-contract failure.
- 32 Bengali-output and 22 English-output lessons.
- 10 subject contexts with generated outputs; 15 with none.
- No Subject Engine execution, source grounding or human review.
- 440 lesson steps and 1,041 sequence units across the 54 generated outputs.

The unit of sampling is the **lesson artifact**, not an individual step or sequence unit. Steps and units are annotated within each selected lesson.

### 2.2 Calibration outputs

Use two real outputs outside the main 18-case sample:
- Bangla / Bengali / round 3 / case ID prefix 09d69f9a3878;
- Chemistry / Bengali / round 4 / case ID prefix 8bab993bcc10.

These are calibration examples only. Annotators may discuss them and refine the handbook. Their labels must not be included in the independent agreement score or the final evaluation set.

### 2.3 Main pilot sample — deterministic selection

Selection rule: for each represented subject, include one Bengali and one English output where both exist; for single-language subjects, include the earliest generated output. Preserve the one real sequence-contract-invalid lesson as a separate stress stratum instead of silently replacing it.

| Subject | Output language | Round | Case ID prefix | Pilot status |
|---|---|---:|---|---|
| Bangla | Bengali | 1 | 866dc92fc7ec | Primary |
| Biology | Bengali | 4 | 330b152c1f44 | Primary |
| Biology | English | 7 | b7f4ebceec15 | Stress — sequence invalid |
| Chemistry | Bengali | 2 | 0d042cab7616 | Primary |
| Chemistry | English | 1 | ccfbb87fd6ba | Primary |
| Economics | Bengali | 8 | 3aeb751a7bc1 | Primary |
| Economics | English | 7 | c81d37452fe0 | Primary |
| English | Bengali | 6 | eb8960ec7602 | Primary |
| Geography | Bengali | 4 | cac365e00036 | Primary |
| Geography | English | 3 | 08f8093b3efb | Primary |
| ICT | Bengali | 2 | 3953d430f04e | Primary |
| ICT | English | 1 | 283c4685802b | Primary |
| Mathematics | Bengali | 2 | f125640a434d | Primary |
| Mathematics | English | 1 | fc2af9669099 | Primary |
| Physics | Bengali | 2 | 2aa8639dd53c | Primary |
| Physics | English | 3 | bb6a54f8a615 | Primary |
| Statistics | Bengali | 2 | 369e98f5c673 | Primary |
| Statistics | English | 9 | 17f797506e07 | Primary |

Case ID prefixes are derived from the benchmark's deterministic SHA-256 case identity (subject, round, question, level, output language). The full case ID and original question must be retained in the annotation package; prefixes are for human navigation only.

### 2.4 Known sampling limitations

- The English subject context has only one generated output and it is Bengali; there is no English-language output for that subject in this artifact.
- The Bangla subject context has only Bengali output.
- The sample includes 8 subjects with both output languages and 2 subjects with Bengali-only output.
- Astronomy, Electronics, Music, History, Computer Science, Business Management, Accounting & Finance, Psychology, Sociology & Anthropology, Political Science, Philosophy & Ethics, Law, Engineering, Health & Sports Science and Arts & Design have no generated outputs in the artifact.
- No output in the sample is evidence-grounded; this is a span annotation pilot, not a complete truth-verification gold set.

## 3. Two separate gold tracks

### 3.1 Span Gold

Answers:
- where are the atomic claims?
- what exact text span represents each claim?
- what type and scope does it have?
- how does it map across say/draw/sequence/voice?
- which spans are duplicate, paraphrase, transliteration, qualification or expansion?

Span Gold can be created from the existing lesson artifact, even when the lesson is factually wrong, provided the annotation marks the claim as unverified and preserves its exact text.

### 3.2 Truth/Evidence Gold

Answers:
- is the claim correct within the stated scope?
- which exact eligible source supports, contradicts or qualifies it?
- is the source current, authoritative and applicable?
- which independent oracle/reviewer established the result?

Truth/Evidence Gold cannot be inferred from the historical artifact because all generated lessons are source_supported=false and grounded=false. It requires a separately curated, rights-cleared evidence set and independent subject review. A correct span label does not imply a true claim.

Do not combine Span Gold and Truth/Evidence Gold into one label or one score.

## 4. Annotator assignment and training

### 4.1 Roles

- Annotator A: subject specialist or qualified domain reviewer.
- Annotator B: independent subject specialist with language competence for the output language; for Bangla/mixed-script content, a Bangla language reviewer must be included.
- Adjudicator C: independent senior reviewer for unresolved span/type/scope disagreements.
- Source reviewer: separate from the claim author; validates evidence source and exact locator.
- Oracle reviewer: separate from oracle implementer for independent method approval.

For low-resource subjects, if two qualified independent annotators are unavailable, mark that subject's pilot as NOT ADJUDICATED. Do not substitute two generalist LLM calls.

### 4.2 Calibration sequence

1. Give both annotators the same two calibration outputs and annotation handbook version.
2. Annotators label independently.
3. Discuss boundary, atomicity, representation and claim-type disagreements.
4. Revise the handbook only through a versioned change log.
5. Repeat calibration on a fresh actual output if the revision materially changes definitions.
6. Freeze the pilot manual version before the main 18-case blind annotation.

Calibration data is excluded from agreement and performance metrics.

### 4.3 Main independent annotation

- Both annotators label every field of all 18 selected lessons.
- Each claim span must include exact field path, start/end, offset convention, field hash and claim hash.
- Annotators separately mark claim type, scope, risk, representation relation and uncertainty.
- No discussion is allowed until both submissions are locked.
- Missing/ambiguous spans are recorded explicitly; annotators must not invent text.
- The sequence-invalid stress lesson is annotated for recoverable spans and separately labelled as an invalid-input case.

## 5. Agreement measurement

### 5.1 Span agreement

Report:
- exact-boundary agreement;
- token-overlap precision/recall/F1;
- character-overlap precision/recall/F1;
- claim-level one-to-one matching rate;
- false split, false merge and missed-claim counts;
- agreement by field path and language.

A claim with partially overlapping spans is not automatically a match; adjudication determines whether it is a boundary variation or a different proposition.

### 5.2 Categorical agreement

For claim type, risk tier, representation relation and evidence relation:
- use Cohen's kappa where the label is categorical and exactly two annotators are used;
- use Krippendorff's alpha where the number of annotators or missing labels requires it;
- report raw agreement and class prevalence alongside the statistic;
- inspect confusion matrices, especially empirical_factual vs analogy_or_metaphor vs pedagogical_meta.

Agreement statistics are diagnostic, not proof of correctness.

### 5.3 No premature thresholds

Do not set arbitrary acceptance thresholds before the calibration and pilot. After the pilot:
- inspect label prevalence and disagreement causes;
- estimate confidence intervals where sample size permits;
- set separate minimum gates for span boundaries, claim types, risk and evidence relations;
- require stricter gates for R3 and high-consequence domains;
- record threshold rationale and owner approval.

A high aggregate score cannot compensate for a critical false omission, unsupported high-risk claim promotion or zero coverage in a subject.

## 6. Adjudication and unresolved labels

For every disagreement:
1. retain both original annotations;
2. classify the disagreement (boundary, atomicity, scope, type, language, representation or evidence);
3. adjudicator reviews the exact lesson text and any permitted source;
4. source reviewer supplies exact evidence only when truth/evidence is being adjudicated;
5. adjudicator records accepted label and rationale;
6. if unresolved, label unresolved and exclude from the relevant metric rather than guessing;
7. preserve adjudicator identity, manual version and event history.

A source reviewer cannot turn an absent source into a citation. If no source exists, evidence relation remains no_evidence.

## 7. Gold-set freeze requirements

A Span Gold version can be frozen only when:
- corpus artifact SHA and each case identity are recorded;
- lesson text, fields and hashes are immutable;
- annotation handbook and normalization profile versions are fixed;
- both independent labels are present for every included lesson;
- all critical disagreements are adjudicated or explicitly marked unresolved;
- exact offsets resolve against the exact stored field text;
- Bangla/English and mixed-script Unicode mapping tests pass;
- sequence-invalid cases are kept in a separate input-validity stratum;
- the dataset owner approves inclusion/exclusion rules;
- the gold version is immutable and corrections create a new version.

A Truth/Evidence Gold version additionally requires:
- rights-cleared source snapshots and exact locators;
- source applicability, freshness and provenance checks;
- independent subject review;
- oracle identity/version and validation record where applicable;
- contradiction/qualification links retained;
- claim scope and limitations explicitly documented.

## 8. Train/dev/test separation

The historical 54-output artifact is a pilot/calibration corpus, not the final held-out test set.

For a later extractor evaluation:
- use pilot annotations to refine the handbook and extraction proposal;
- freeze the extraction model, prompts, normalizer and manual before creating a new held-out dataset;
- collect fresh real outputs from a separate generation run and actual Subject Engine executions where the test is about engine capability;
- split by prompt family, source version and lesson lineage to prevent near-duplicate leakage;
- never put one lesson's paraphrase in training and the same factual claim in test without tracking that dependency;
- keep test annotations hidden until the extractor is frozen;
- report provider failures separately from extractor failures.

No percentage split is specified for the current 54 records because the sample is too small and has severe coverage gaps.

## 9. Data custody and reproducibility

The annotation package must include:
- source artifact URL, run ID, artifact ID and SHA-256;
- exact JSON SHA-256 and benchmark version;
- case ID, original prompt, subject context, language, model and generation status;
- original lesson JSON and per-field text hashes;
- annotation manual and normalization versions;
- annotator and adjudicator role identifiers (privacy-minimized);
- all original labels, adjudication decisions and reasons;
- source snapshots, rights decisions and oracle runs for Truth/Evidence Gold;
- a changelog and immutable dataset version ID.

Do not store API keys, provider secrets, learner identities or unrelated personal data in the annotation dataset. The historical artifact is benchmark data, not student history.

## 10. Exit criteria and next work

The pilot is ready to begin only when qualified annotators are assigned and the artifact is made available to them with its hash and provenance. Until then, this is a plan, not completed annotation.

After pilot completion:
1. publish span agreement and disagreement taxonomy;
2. revise and freeze handbook version 1;
3. create a new held-out corpus with missing subject coverage;
4. obtain real source-grounded lessons and Truth/Evidence Gold labels;
5. only then evaluate extraction precision/recall and verification quality.

## 11. Final status

**IN_RESEARCH / DRAFT.** Batch 174 defines a reproducible 2-calibration + 18-main-sample pilot using actual historical outputs, separates Span Gold from Truth/Evidence Gold, and defines agreement/adjudication/freeze rules. No annotators have been assigned, no labels have been created and no accuracy score is claimed.

No code, tests, dependencies, SQL, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 175 — source evidence acquisition and rights-cleared reference pack requirements for the pilot Truth/Evidence Gold track, across the 10 currently represented subjects and the 15 subjects still lacking generated outputs.
