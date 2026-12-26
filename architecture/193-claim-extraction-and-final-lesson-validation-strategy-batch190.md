# Claim Extraction & Final-Lesson Validation Strategy

**Document ID:** MINDLOOM-ARCH-VERIFY-193  
**Research batch:** 190  
**Status:** IN_RESEARCH / DRAFT — claim-verification research and pipeline design; no implementation  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 185–192  
**Scope:** Design claim decomposition, evidence retrieval, attribution, contradiction checking, numerical oracle verification, final lesson audit and multilingual evaluation for Bangla-English educational output.

## 1. Executive decision

A lesson cannot be verified by checking only the evidence pack that was supplied before generation. The final generated lesson may add, alter, generalize, omit or contradict claims. Therefore validate the **final lesson output**, not just the prompt or tool results.

Research supports five design constraints:
1. Long-form output must be decomposed into atomic claims; a single document-level true/false label hides mixed support.
2. Claim decomposition itself is fallible and changes factuality scores; measure extraction quality separately.
3. Citation presence is not citation support; citations must support the exact claim span.
4. Not every sentence is verifiable; distinguish factual claims from analogies, examples, opinions and pedagogical framing.
5. English-only verification is not reliable for Bangla/code-mixed lessons; language, source coverage and native-speaker evaluation matter.

**Architecture decision:** use an LLM only to propose claim candidates and semantic links. The server assigns IDs, retrieves exact evidence, runs deterministic or independent oracles, checks rights and applies a release policy. An NLI/LLM verifier is a triage signal, not the final truth oracle.

## 2. Research evidence and design implications

### 2.1 Atomic claims improve granularity, but not automatically correctness

FActScore defines atomic facts as short statements conveying one piece of information and estimates factual precision as the share supported by a reliable knowledge source. Its experiments were focused on biographies and Wikipedia; it measures factual precision, not recall or coverage. It should not be copied as a universal educational truth score.

ALCE evaluates fluency, correctness and citation quality separately. Its ELI5 experiments found that even the best evaluated model had many answers with incomplete citation support; citations appended after generation can look convincing without being sufficiently aligned to each claim.

WiCE decomposes claims into subclaims and evaluates fine-grained entailment. It reports difficult retrieval/entailment cases and models below human performance; its source data are English Wikipedia-derived, so it is not a Bangla benchmark.

### 2.2 Decomposition quality must be measured independently

A Closer Look at Claim Decomposition finds factuality scores are sensitive to decomposition method. LLM decomposition can miss subclaims, create incoherent subclaims or introduce claims not entailed by the original sentence.

Therefore:
- preserve the original sentence and its exact span;
- maintain parent-claim and subclaim links;
- measure decomposition precision, recall and coherence against human annotations;
- reject any generated subclaim that is not entailed by the original text;
- never let a decomposition model create a new source locator or verification receipt.

### 2.3 Verifiable and non-verifiable content must be separated

VERISCORE highlights that long-form outputs contain both verifiable and unverifiable content. Analogies, subjective framing, teaching metaphors and some normative statements should not be forced into a fact-checking label.

Each claim candidate must be classified as:
- verifiable_factual;
- quantitative_or_computational;
- definition_or_standard;
- source_derived;
- interpretive_or_normative;
- pedagogical_explanation;
- hypothetical_example;
- analogy_or_metaphor;
- quotation;
- question_or_instruction;
- unverifiable_or_underspecified.

Only the appropriate categories require external evidence. The system must not inflate factual precision by dropping difficult but important claims from extraction.

### 2.4 Attribution/NLI is not a reliable sole release gate

AttributionBench reports substantial difficulty for automatic attribution evaluation, including nuanced information and differences between model-accessible context and human annotator context. Its evaluated fine-tuned model achieved around 80% macro-F1, not perfect attribution.

WiCE also reports evidence retrieval and entailment gaps. A high entailment score therefore cannot prove source truth, source authority, temporal validity, correct entity resolution or rights permission.

Use NLI to prioritize human review and flag likely support/contradiction. Require independent evidence and deterministic checks for release.

### 2.5 Bangla and code-mixed verification need native-language evidence

Multilingual FActScore reports inconsistent scoring across languages with different resource levels. Knowledge-source coverage changes the estimated score; Wikipedia coverage can distort medium/low-resource language results; translating to English can overestimate scores for weaker evaluators.

Therefore:
- extract and evaluate Bangla claims in Bangla first;
- preserve the original Bangla span and script;
- support Bangla-English code-switching and mixed-script notation;
- do not use English translation as the only claim/evidence alignment;
- use native-speaker annotations and Bangla source coverage checks;
- record source language separately from lesson language;
- report Bangla and English results separately.

### 2.6 Factual precision is not factual coverage

FActScore-style precision can reward a short answer that says only a few supported facts while omitting key teaching content. ICAT-style coverage evaluation also measures alignment with the diverse aspects expected in a response.

MindLoom must report separately:
- claim extraction precision/recall;
- evidence support precision;
- citation completeness/precision/recall;
- factual precision;
- expected-content coverage/recall;
- contradiction and unsupported-claim rates;
- abstention quality;
- pedagogical completeness.

Do not combine them into a single opaque “accuracy score.”

## 3. Final lesson claim extraction

### 3.1 Two-pass extraction

**Pass A — intended claim plan**
- Extract claims from verified capability outputs, evidence packs, lesson objective and planned teaching steps.
- Mark which claims are required, optional, illustrative or forbidden.
- Assign no public IDs yet.

**Pass B — final generated lesson**
- Extract claims from every final field: title, objective, say, write, draw labels, sequence, examples, summary, practice questions, answer keys and captions.
- Compare final claims with Pass A.
- Detect new claims, dropped required claims, changed numbers, changed units, stronger quantifiers, changed dates and contradictory statements.
- Assign server-generated claim IDs only after the final candidate set is validated.

This second pass is mandatory because the generator can add factual details that were not present in the verified context.

### 3.2 Atomicity rules

An atomic claim should express one independently checkable proposition while preserving meaning:
- split conjunctions when each clause can be true/false independently;
- preserve negation and modality (may, must, usually, approximately);
- preserve quantifiers (all, some, most, at least);
- preserve conditions and exceptions;
- keep units, time period, jurisdiction and entity identity attached;
- do not split a mathematical expression away from its variables/assumptions;
- do not remove causal qualifiers or turn correlation into causation;
- maintain parent-claim links when a subclaim depends on context.

Examples:
- “The beam is simply supported and carries a central point load” is one model-condition claim with two coupled assumptions.
- “The beam's maximum moment is PL/4 and its central deflection is PL³/(48EI)” contains two separately checkable quantitative claims.
- “All metals expand when heated” is too broad unless the material, phase and conditions are specified.
- A teaching analogy is not a factual scientific law and should be labelled as an analogy.

### 3.3 Structured claim candidate

Required fields:
- source_text_digest;
- exact_span_start/end;
- coordinate_system (Unicode code points; optional UTF-16 mapping);
- language/script and code-switch segments;
- claim_type and verifiability;
- subject/capability context;
- entities, quantities, units, dates and qualifiers;
- parent/subclaim relationship;
- candidate evidence topics (not source IDs);
- risk and importance;
- extraction method/version;
- extraction confidence for triage only.

The LLM must not set claim_id, evidence_item_id, source locator, oracle result, rights decision or release status.

## 4. Evidence retrieval and attribution

### 4.1 Evidence retrieval contract

For every verifiable/source-derived claim:
1. normalize entities, time, units and language without losing the original text;
2. retrieve from permitted sources using claim + context;
3. rank by authority, relevance, exact support and freshness;
4. fetch the source record or exact page/paragraph/table span;
5. record source version and content digest;
6. classify support, contradiction, qualification or irrelevance;
7. record rights for each intended operation.

Do not treat search-result snippets as final evidence. Do not treat a URL or source title as proof of support.

### 4.2 Evidence relations

- supports: directly supports the claim as stated;
- partially_supports: supports only part or a weaker version;
- contradicts: conflicts with the claim;
- qualifies: narrows scope or adds an exception;
- defines: supplies an authoritative definition;
- contextualizes: relevant context but not direct proof;
- irrelevant: does not support or contradict the claim.

For multi-clause claims, each subclaim must have its own evidence relation. A citation supporting one clause cannot be attached to the entire sentence as if it supports all clauses.

### 4.3 Source hierarchy

Use a domain-specific authority policy:
- official standards/specifications and primary records;
- primary datasets and research papers with methods/data;
- authoritative textbooks/reference works;
- peer-reviewed reviews for synthesis;
- reputable secondary sources for context;
- general web pages only when stronger sources are unavailable and the claim is low risk.

A source's authority is domain-dependent. A general encyclopedia may be useful for orientation but should not override official standards, original datasets or jurisdiction-specific law.

### 4.4 Contradiction and freshness

- Preserve conflicting source records; do not silently choose one.
- Store source publication/effective date separately from retrieval date.
- For changing facts, apply a freshness TTL and re-check at release time.
- If sources disagree or are stale, mark disputed/stale and block a verified claim unless the lesson explicitly teaches the disagreement.
- Source absence means not_verified, not false.
- A source may support a claim but lack rights for external model/TTS use; rights are checked independently.

## 5. Verification layers

### Layer 1 — deterministic structural checks
- schema/type validation;
- units and dimensions;
- finite values and numeric ranges;
- exact equation/variable binding;
- source locator exists and matches digest;
- citation points to the correct source span;
- no unsupported citation ID.

### Layer 2 — independent domain oracle
- calculators and scientific engines: independent formula/software implementation;
- symbolic math: second solver plus substitution/property checks;
- statistics: independent R or separate implementation, assumptions and method;
- chemistry: independent thermodynamic/reference data;
- language: Unicode rules, dictionary/corpus and native-speaker checks;
- legal/history: primary authority and qualified reviewer.

### Layer 3 — semantic entailment triage
- NLI model predicts entailment/contradiction/neutral between claim and evidence;
- compare exact claim span, not the entire lesson paragraph;
- run on each subclaim and each evidence span;
- use multiple evidence passages for multi-hop claims;
- record model/version and calibration set;
- disagreement triggers review, not majority-vote truth.

### Layer 4 — human adjudication
Required for:
- high-risk health/legal/engineering/psychology claims;
- contested historical/political claims;
- Bangla pronunciation/linguistic nuance;
- ambiguous evidence or source conflicts;
- low-confidence extraction or verifier disagreement;
- claims whose truth depends on normative or interpretive assumptions.

### Layer 5 — release policy
A claim may be released only with the appropriate status:
- verified_for_scope;
- source_supported;
- unverified_general_explanation;
- illustrative_only;
- needs_human_review;
- disputed;
- stale;
- blocked.

No global “verified lesson” status is permitted when one or more material claims remain unsupported or blocked.

## 6. Final-lesson audit and repair

For every generated lesson:
1. extract final claims from all text and visual fields;
2. compare against intended claim plan;
3. detect unsupported additions;
4. detect dropped required content;
5. compare numeric/equation claims against verified capability results;
6. compare source-derived claims against exact evidence spans;
7. verify each citation's positional scope;
8. detect contradictory claims inside the same lesson;
9. check qualifiers, units, dates, language and scope;
10. assign release state per claim and output channel;
11. create immutable release receipt for the exact content digest.

Repair actions:
- **rewrite:** reduce an overbroad claim to the supported scope;
- **remove:** omit a claim with no adequate support;
- **label:** clearly mark a general explanation or hypothetical example as unverified/illustrative;
- **request source:** ask the learner/teacher for the missing source when the question depends on a specific document;
- **abstain:** return a clear limitation when evidence is missing or conflicting;
- **human review:** hold high-risk or ambiguous content.

Never fabricate a citation or replace a missing reference with an LLM-generated source title.

## 7. Metrics and evaluation protocol

| Metric | Definition | Why it is required |
|---|---|---|
| Claim extraction precision | extracted claims that match gold claims / extracted claims | Detect invented or incoherent claims |
| Claim extraction recall | gold claims found / all gold claims | Detect missed factual assertions |
| Decomposition coherence | subclaims entailed by original claim / all extracted subclaims | Detect semantic drift |
| Evidence retrieval Recall@k | gold evidence retrieved in top k | Detect retrieval misses |
| Citation precision | citations that support their attached claim / citations emitted | Detect decorative/irrelevant citations |
| Citation recall/completeness | factual claims with adequate evidence / factual claims requiring evidence | Detect unsupported uncited claims |
| Entailment support accuracy | support/contradiction/neutral vs human adjudication | Evaluate NLI triage |
| False-support rate | unsupported claims incorrectly marked supported | Critical release safety measure |
| Contradiction recall | known contradictions detected / all known contradictions | Detect conflicts |
| Numeric oracle agreement | outputs matching independent oracle within policy | Verify calculations |
| Factual precision | supported verifiable claims / all verifiable claims | Measure unsupported facts |
| Expected-content coverage | required aspects/claims adequately covered / expected aspects | Avoid short but incomplete lessons |
| Abstention precision/recall | appropriate abstentions vs unsupported releases | Ensure safe uncertainty |
| Reviewer agreement | inter-annotator agreement and adjudication rate | Measure ambiguity and annotation consistency |
| Language-stratified scores | metrics separately for Bangla, English and code-mixed text | Prevent English-only performance from hiding Bangla failures |

FActScore-like precision must be paired with coverage/recall. ICAT-like aspect coverage should be adapted to the lesson objective, not used as a generic factuality score.

## 8. Gold dataset design

Create a rights-cleared, versioned evaluation corpus:
- all 25 subjects;
- Bangla, English and Bangla-English code-mixed lessons;
- factual, quantitative, computational, definitional, interpretive, illustrative and non-verifiable claims;
- short and long lessons;
- simple and compound sentences;
- equations, tables, charts, diagrams, captions and voice scripts;
- multi-hop evidence and multiple-source synthesis;
- time-sensitive and jurisdiction-sensitive claims;
- positive, negative, partial-support, contradiction and no-evidence examples.

Annotation protocol:
- at least two independent annotators for claim decomposition and evidence alignment;
- adjudicator resolves disagreement for gold labels;
- subject experts for high-risk domains;
- native Bangla reviewers for Bangla/code-mixed claims;
- preserve original and normalized text;
- annotate claim spans, parent/subclaim relations, evidence spans and support relation;
- record annotation guidelines/version and inter-annotator agreement.

Split by source document/source family, not randomly by claim, to avoid leakage from the same source into train and test. Include real lesson outputs and real permitted sources; do not rely only on synthetic claims.

Adversarial cases:
- citation supports only one conjunct;
- source is irrelevant but topically similar;
- source is outdated or revoked;
- source contradicts another source;
- wrong entity with similar name;
- number correct but unit wrong;
- rounding changes threshold classification;
- qualifier removed (“some” becomes “all”);
- citation points to wrong paragraph/page;
- quote is misattributed or exceeds rights;
- claim hidden inside an analogy;
- claim extractor omits a sentence or creates a new claim;
- Bangla claim translated into English changes meaning;
- code-switched sentence splits incorrectly;
- final voice text differs from board text.

## 9. $0-compatible execution profile

Do not run an LLM verifier per atomic claim on Render Free:
- claim count can multiply provider calls and cost;
- 0.1 CPU/512 MB is not a safe local NLI/embedding runtime;
- no durable worker exists in the current Render topology;
- source retrieval and verification must remain bounded.

Constrained $0 profile:
- deterministic extraction for numbers, equations, units, citations and structured fields;
- one batched claim-candidate extraction call only when provider budget permits;
- batch evidence retrieval and verifier triage rather than one request per claim;
- use existing independent subject oracles for small calculations;
- use source/reference checks for source-derived facts;
- use human review for high-risk/ambiguous claims;
- if verification budget is unavailable, mark claims unverified or defer them; do not skip validation and still mark verified.

The system must preserve a clear general-explanation mode that does not pretend to be source-verified.

## 10. Release thresholds and calibration

Do not invent a universal NLI confidence threshold. Calibrate thresholds per claim type, language, source class and risk using a held-out human-adjudicated set.

Release rules:
- deterministic numeric claim: exact/within documented tolerance and units;
- source-derived fact: exact evidence span, source authority, current version and rights allowed;
- general explanation: may be shown as unverified educational explanation if low risk;
- analogy/example: label as illustrative;
- legal/health/engineering/psychology: qualified review where risk policy requires;
- disputed or stale evidence: show uncertainty or block;
- missing claim coverage: regenerate or explain limitation;
- low-resource Bangla with weak retrieval/annotation: abstain or human-review, not English-translation-only approval.

No model self-confidence, NLI probability or citation count alone can issue a verified receipt.

## 11. Research references

- FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation (2023): https://scispace.com/papers/factscore-fine-grained-atomic-evaluation-of-factual-34lmg4cs
- Enabling Large Language Models to Generate Text with Citations / ALCE (2023): https://scispace.com/papers/enabling-large-language-models-to-generate-text-with-2w66s2qp
- WiCE: Real-World Entailment for Claims in Wikipedia (2023): https://scispace.com/papers/wice-real-world-entailment-for-claims-in-wikipedia-16vsi62thp
- A Closer Look at Claim Decomposition (2024): https://scispace.com/papers/a-closer-look-at-claim-decomposition-y7fpozxli2
- An Analysis of Multilingual FActScore (2024): https://scispace.com/papers/an-analysis-of-multilingual-factscore-1qqcrdz5ow
- AttributionBench: How Hard is Automatic Attribution Evaluation? (2024): https://scispace.com/papers/attributionbench-how-hard-is-automatic-attribution-107bx5l7ug
- VERISCORE: Evaluating the Factuality of Verifiable Claims in Long-form Text Generation (2024): https://scispace.com/papers/veriscore-evaluating-the-factuality-of-verifiable-claims-in-4zd3we2lb8
- Beyond Factual Accuracy: Evaluating Coverage of Diverse Factual Information in Long-form Text Generation / ICAT (2025): https://scispace.com/papers/beyond-factual-accuracy-evaluating-coverage-of-diverse-7bfudpzrepb9

## 12. Final status

**IN_RESEARCH / DRAFT.** Claim extraction is a fallible measurement step, not a truth oracle. The final lesson must be re-audited after generation, with separate metrics for extraction quality, evidence retrieval, attribution, factual precision, coverage and abstention. Bangla/code-mixed performance requires native-language gold data and source coverage; English translation alone is insufficient.

No code, prompt, model, dataset, API, database, table, migration, account, worker, service, merge or deployment changed.

**Next:** Batch 191 — provenance-aware lesson/board/voice rendering contract and synchronized claim-to-word alignment, including revision invalidation when lesson text changes.
