# Claim Extraction Benchmark Readiness & Real Lesson Corpus Audit

**Document ID:** MINDLOOM-ARCH-VERIFY-175  
**Research batch:** 172  
**Status:** IN_RESEARCH / DRAFT — real artifact audit and benchmark protocol; no extractor implementation or human-label claim  
**Source baseline:** benchmark workflow run 50836246532 at commit aeb23e5d47b0d0e4a8da010d5027c6ebe960811e; current repository audit baseline main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent documents:** 169–174; docs/LIVE_LESSON_BENCHMARK.md; tests/subject_topic_benchmark.py  
**Scope:** Inspect an actual historical live-provider benchmark artifact, establish the limits of its coverage, and define a defensible claim/span annotation and extraction-evaluation protocol. No code, test, dependency, migration, merge or deployment.

## 1. Executive result

A real GitHub Actions artifact exists and was downloaded and integrity-checked. It is useful as a **pilot corpus of generated lesson outputs**, but it is not a claim-verification benchmark and does not demonstrate all-25-engine capability.

The artifact proves:
- 215 prompt cases were attempted across 25 subject contexts;
- 54 lessons were generated; 53 passed the mechanical teaching-sequence contract;
- only 10 subject contexts produced any lesson; 15 had zero generated lessons;
- every case records subject_engine_executed_for_lesson = false;
- all 54 generated cases record source_supported = false and grounded = false;
- no human review was completed;
- learning gain was not measured.

Therefore:
- the corpus can be used to design and pilot claim-span annotation;
- it cannot establish factual claim extraction precision/recall, evidence-link correctness, oracle coverage, or 25-engine teaching quality;
- the 15 ungenerated subjects need a separate successful-generation dataset before any 25-subject claim extraction benchmark is representative;
- generated text must be independently adjudicated before it becomes gold labels.

## 2. Artifact identity and integrity

| Field | Verified value |
|---|---|
| Repository | boni321th-cyber/MindLoom-user |
| Workflow | MindLoom core tests |
| Run ID | 50836246532 |
| Run URL | https://github.com/boni321th-cyber/MindLoom-user/actions/runs/50836246532 |
| Event / run | workflow_dispatch / run attempt 1 |
| Head branch / SHA | main / aeb23e5d47b0d0e4a8da010d5027c6ebe960811e |
| Created | 2026-12-21 15:38:28 UTC |
| Artifact | mindloom-subject-topic-benchmark |
| Artifact ID | 17456651595 |
| Artifact SHA-256 | 639cd512f5a2b3f6eaaf04b576973351dba308da66ef0dad1fd54fc0a61c1d6f |
| Extracted JSON | subject-topic-benchmark.json |
| JSON size | 1,272,278 bytes |
| JSON SHA-256 | d6fac3882aa190bb61ced18ca30d5a16710c1ff1ad1269606ba0a8d9306971fd |
| Benchmark version | 4.0 |

The ZIP SHA-256 was recomputed after download and matched the GitHub artifact digest. The JSON was extracted and parsed successfully. The artifact is a historical Actions output, not a committed fixture or a live production database record.

## 3. Actual benchmark results — corrected interpretation

### 3.1 Overall counts

| Measure | Result |
|---|---:|
| Prompt cases attempted | 215 |
| Registered subject contexts | 25 |
| Lessons generated | 54 |
| Generated lessons passing sequence contract | 53 |
| Generated lessons failing sequence contract | 1 |
| Cases with no usable lesson | 161 |
| Human reviews completed | 0 |
| Subject Engine actually executed for lesson | 0 / 215 |
| Generated lessons marked source-supported | 0 / 54 |
| Generated lessons marked grounded | 0 / 54 |
| Learning gain measured | No |

The conditional mechanical pass rate among generated lessons is 53/54 (98.15%). The proportion of all requested cases that both generated and passed is 53/215 (24.65%). These are different denominators and neither is a factual-accuracy score.

### 3.2 Subject coverage

| Subject context | Attempted | Generated | Sequence passes |
|---|---:|---:|---:|
| Biology | 11 | 8 | 7 |
| Chemistry | 11 | 10 | 10 |
| Physics | 11 | 8 | 8 |
| Mathematics | 11 | 7 | 7 |
| Geography | 11 | 3 | 3 |
| ICT | 11 | 5 | 5 |
| Statistics | 11 | 3 | 3 |
| Economics | 11 | 4 | 4 |
| Bangla | 11 | 5 | 5 |
| English | 11 | 1 | 1 |
| Astronomy | 7 | 0 | 0 |
| Electronics | 7 | 0 | 0 |
| Music | 7 | 0 | 0 |
| History | 7 | 0 | 0 |
| Computer Science | 7 | 0 | 0 |
| Business Management | 7 | 0 | 0 |
| Accounting & Finance | 7 | 0 | 0 |
| Psychology | 7 | 0 | 0 |
| Sociology & Anthropology | 7 | 0 | 0 |
| Political Science | 7 | 0 | 0 |
| Philosophy & Ethics | 7 | 0 | 0 |
| Law | 7 | 0 | 0 |
| Engineering | 7 | 0 | 0 |
| Health & Sports Science | 7 | 0 | 0 |
| Arts & Design | 7 | 0 | 0 |

This is not a 25-engine evaluation. It is a shared lesson-generator evaluation with 25 subject-name contexts. The artifact explicitly records that the Subject Engine was not executed for any case. The additional 15 subjects received prompts but produced no successful lesson output in this run.

### 3.3 Provider and workflow failure

The artifact records 595 model attempts:
- 54 accepted;
- 35 rejected;
- 506 errors.

The detailed reason totals are:
- 447 RateLimitError events;
- 59 BadRequestError events;
- 34 output-truncated rejections;
- 1 invalid lesson/sequence-contract rejection;
- 54 accepted generations.

The workflow run conclusion is failure. Job-level results:
- unit-tests: success;
- web-build: success;
- topic-benchmark: failure.

The topic benchmark failed because the full 215-case run did not complete with every case generated and mechanically valid. It must not be reported as a passing 25-subject benchmark.

### 3.4 Language and corpus size

The 54 generated lessons contain:
- 32 Bengali-output lessons;
- 22 English-output lessons;
- 440 lesson steps;
- 1,041 write/pronounce/explain sequence units.

The step-count distribution is 4–11, median 8, mean approximately 8.15. These are corpus-size descriptors only; they are not claim counts or quality metrics.

## 4. Why structural pass is not factual correctness

The benchmark checks sequence presence, bounded fields, board reconstruction and non-verbatim explanation. It does not verify truth.

The actual artifact contains outputs that require subject-expert correction before any gold-label use. Examples found during corpus inspection:

- A Bengali phonology lesson used the same written word on both sides of an alleged minimal-pair example (“পাতা” versus “পাতা”). A minimal pair must differ in one sound and have different meanings; see [Cambridge Dictionary — minimal pair](https://dictionary.cambridge.org/us/dictionary/english/minimal-pair?topic=phonology-and-phonetics).
- A chemistry lesson described the water molecule as triangular. OpenStax explains that H₂O has tetrahedral electron-pair geometry but a **bent molecular structure**, with an H–O–H angle of 104.5°; see [OpenStax Chemistry — Molecular Structure and Polarity](https://openstax.org/books/chemistry-atoms-first-2e/pages/4-6-molecular-structure-and-polarity).

These are corpus observations, not a comprehensive factual audit. They demonstrate why a lesson can pass a strict JSON/sequence contract and still contain a wrong or misleading subject claim.

The artifact's human_review objects contain an empty review rubric and no scores. The correct status is **human review pending**, not approved.

## 5. What can be benchmarked now

The 54 actual outputs are a pilot corpus for:
- step/field boundary mapping;
- atomic-claim candidate annotation;
- Bangla/English mixed-script offset handling;
- claim duplication across say, draw and sequence fields;
- formula/text segmentation cases;
- claim-to-board and claim-to-voice span mapping;
- annotation workload estimation.

They cannot yet benchmark:
- factual claim extraction against gold labels;
- source/evidence relation extraction, because no retrieved source evidence is attached;
- claim support/contradiction detection;
- independent oracle selection or correctness;
- full 25-subject generalization;
- actual Subject Engine lesson quality;
- pronunciation accuracy or learner outcomes.

Do not label the 1,041 sequence units as 1,041 claims. A board unit can be a fragment; one spoken sentence may contain several claims; one claim can be repeated in several representations.

## 6. Gold annotation protocol

### 6.1 Annotation unit

Annotate the smallest proposition that can be independently assessed without losing a necessary condition, unit, comparison, negation or scope qualifier.

For every candidate claim, record:
- immutable lesson artifact ID and source SHA;
- lesson revision and step index/ID;
- field path: say, draw.content, sequence[n].write, sequence[n].pronounce or sequence[n].explain;
- exact start/end offsets and declared coordinate system;
- exact field text hash and claim text hash;
- atomic claim text, language/script and normalization profile;
- claim type, subject, risk tier and required scope;
- whether the span is factual, normative, interpretive, procedural, hypothetical, opinion or learner-provided;
- duplicate/representation relation to other spans;
- evidence links, if present, with supports/contradicts/qualifies/defines relation;
- annotator rationale and uncertainty.

### 6.2 Independent annotation and adjudication

For each subject/language stratum:
1. Two independent annotators label the same actual lesson outputs.
2. At least one annotator must be subject-qualified; language/terminology review is required for Bengali and mixed-script spans.
3. Annotators must not see each other's labels before submission.
4. Disagreements on claim boundaries, claim type, scope, formula interpretation or evidence relation are sent to a third adjudicator.
5. Preserve both original labels and the adjudicated result; never overwrite disagreement history.
6. A generated lesson or model explanation cannot serve as its own gold reference.

A gold set is not complete until source evidence and claim correctness have also been independently checked for factual claims. Span labels alone are not truth labels.

### 6.3 Required label dimensions

| Dimension | Labels / examples |
|---|---|
| Atomicity | atomic, compound, dependent-clause, ambiguous |
| Claim type | empirical, normative, mathematical, computational, measurement, definition, interpretive, causal/predictive, procedural, opinion, hypothetical |
| Representation | spoken, board, write unit, pronunciation, explanation |
| Scope | units, time, jurisdiction, population, conditions, assumptions |
| Evidence relation | supports, contradicts, qualifies, defines, no evidence |
| Verification need | deterministic oracle, reference data, primary record, triangulation, expert review, not applicable |
| Risk | R0–R3 with reason |
| Span quality | exact, partial, overextended, underextended, missing, duplicate |
| Confidence of annotator | explicit uncertainty note, not a factual probability |

## 7. Evaluation metrics and failure taxonomy

### 7.1 Span and claim extraction

Report separately:
- exact-span precision, recall and F1;
- token/character-overlap precision, recall and F1;
- claim-segmentation precision and recall;
- compound-claim split/merge error rate;
- false omission rate for factual claims;
- duplicate-claim rate across representations;
- field-anchor resolution success;
- evidence-link precision/recall when a real source corpus exists.

Use both micro and macro averages. Macro-average across subjects/languages prevents high-volume subjects from hiding a zero-coverage subject. Publish per-subject and per-language results, not only one global score.

### 7.2 Agreement and adjudication

For categorical labels, select an agreement statistic appropriate to the label structure and number of annotators (for example, Cohen's kappa for two annotators or Krippendorff's alpha for multiple annotators). For spans, report exact-boundary agreement and overlap-based agreement separately. Agreement does not prove the labels are correct; adjudication and source review remain necessary.

No numeric acceptance threshold is set in this batch. Establish thresholds only after a pilot annotation round reveals real ambiguity and inter-annotator reliability.

### 7.3 Failure taxonomy

- **Boundary errors:** claim split too early/late; missing qualifier; punctuation/Unicode offset drift.
- **Atomicity errors:** multiple claims merged; one claim incorrectly split into fragments.
- **Negation/quantifier errors:** not, only, all, some, unless, at least, no longer, comparison direction.
- **Scope errors:** wrong unit, date, population, jurisdiction, edition, coordinate frame or condition.
- **Mathematical errors:** formula parsed as prose, sign/exponent lost, equation transformation not mapped to the result.
- **Tabular/diagram errors:** header-cell relationship, axis, legend or caption omitted.
- **Bengali language errors:** punctuation variants, কার/ফলা/মাত্রা, combining marks, Unicode normalization, regional forms and code-switching.
- **Transliteration errors:** Latin pronunciation text treated as the same claim as Bengali script without a validated mapping.
- **Representation errors:** say, draw and sequence fields are treated as independent facts when they are repetitions—or collapsed when they add different claims.
- **Evidence errors:** source locator missing, wrong source version, contradictory source discarded, unsupported claim linked by lexical overlap only.
- **Identity errors:** span ID reused after lesson edit/reorder or attached to the wrong step.

## 8. Span identity and Unicode safety rules

1. Freeze exact lesson text and field hashes before assigning claim spans.
2. Claim identity is revision-scoped. Do not use text hash alone as a global claim ID; identical text can appear in different lessons, contexts or scopes.
3. Each span anchor includes lesson revision, step identity, field path, offsets, coordinate convention and field text digest.
4. Canonical server offsets must declare their Unicode indexing model. Python code-point offsets cannot be compared directly with JavaScript UTF-16 code-unit offsets.
5. If the browser needs UTF-16 offsets, send an explicit server conversion or mapping. Do not normalize the source string after spans are created.
6. Any text edit, normalization change, step reorder or sequence rewrite creates new revision-local anchors and invalidates stale release receipts.
7. Voice word-boundary offsets map to the narration text only. They may be joined to claim spans through exact field/text mapping; they are not evidence links.
8. A claim repeated in say and draw may share a conceptual claim identity but must retain separate display-span anchors.
9. Pronunciation text is a spoken rendering, not a new source. Explain text can introduce additional claims and must be annotated independently.
10. Formula and code spans need typed parsing/AST or domain-specific representations where plain character spans cannot preserve meaning.

## 9. Benchmark construction plan

### Stage A — Corpus inventory
- Preserve the historical 54 generated outputs as an immutable pilot corpus.
- Mark 53 as sequence-contract-valid and 1 as sequence-contract-invalid.
- Mark all 54 as source-ungrounded and human-review-pending.
- Mark all 215 cases as not having executed the Subject Engine.
- Keep the 161 unavailable/failed cases as provider reliability records, not lesson-content samples.

### Stage B — Annotation pilot
- Stratify the existing 54 outputs by the 10 represented subjects and both output languages.
- Include every field type and mixed-script example; do not oversample only easy prose.
- Have two annotators independently label a pilot subset; adjudicate; revise the annotation manual before scaling.
- Use the pilot to estimate annotation time, disagreement patterns and true claim density. Do not publish extraction accuracy from the pilot until a frozen gold set exists.

### Stage C — Coverage completion
- Obtain actual generated lesson outputs for the 15 currently ungenerated subjects.
- Require explicit evidence that each relevant Subject Engine capability was invoked for engine-evaluation tracks; a subject name passed to the shared AIEngine is not engine execution.
- Generate both Bengali and English output strata where the subject supports them; preserve language-specific failures rather than silently substituting English.
- Collect real source-backed examples with permitted rights for evidence-link tests.

### Stage D — Frozen evaluation set
- Separate development, validation and held-out test by prompt family and lesson lineage.
- Prevent near-duplicate prompts or the same generated lesson from leaking between splits.
- Freeze model, prompt, normalizer, lesson contract, annotation manual and source snapshot versions.
- Keep all test labels hidden from the extraction implementation team until evaluation.
- Report provider availability separately from extraction accuracy.

### Stage E — Release gates
- Claim extraction cannot auto-promote verification status.
- High-risk claims require subject-specific oracle or qualified human review.
- No subject is marked covered if it has zero gold-labelled outputs.
- No global score may hide a zero-coverage subject/language.
- Any change to lesson normalizer, voice segmentation or Unicode handling requires span-anchor regression tests.

## 10. Corrections to earlier benchmark interpretation

The documentation describes 215 live requests across 25 subject contexts. The downloaded artifact refines that statement:
- only 54 of 215 requests produced lessons;
- only 10 subjects produced any lesson;
- the other 15 subjects had zero generated outputs;
- no Subject Engine executed for any of the 215 cases;
- the workflow run failed at the topic-benchmark job while unit tests and web build passed.

Therefore, do not describe this historical run as a completed 25-subject lesson evaluation or as proof of all-25-engine quality. It is a failed/incomplete shared-generator benchmark with a useful 54-output pilot corpus.

## 11. References

- Historical benchmark artifact: [GitHub Actions run 50836246532](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/50836246532).
- [Cambridge Dictionary — minimal pair](https://dictionary.cambridge.org/us/dictionary/english/minimal-pair?topic=phonology-and-phonetics).
- [OpenStax Chemistry — Molecular Structure and Polarity](https://openstax.org/books/chemistry-atoms-first-2e/pages/4-6-molecular-structure-and-polarity).
- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) for provenance entities, activities and agents.

## 12. Final status

**IN_RESEARCH / DRAFT.** The artifact is a real historical provider output corpus, but it has no gold claim labels, no source-grounded lessons, no human review and no actual Subject Engine execution. It is suitable for an annotation pilot only. Claim extraction accuracy remains **NOT MEASURED**.

No code, tests, dependencies, SQL, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 173 — design the claim-annotation handbook and adversarial span benchmark cases from real artifact failures, with adjudication instructions and source-grounding rules. Do not generate synthetic “passing” lessons or report unverified model-generated labels as ground truth.
