# Claim Annotation Handbook & Real-Output Adversarial Span Benchmark Design

**Document ID:** MINDLOOM-ARCH-VERIFY-176  
**Research batch:** 173  
**Status:** IN_RESEARCH / DRAFT — annotation protocol and real-output benchmark design; no new benchmark data or implementation  
**Source corpus:** Actions run 50836246532, artifact 17456651595, SHA-256 verified in Batch 172  
**Parent documents:** 169–175; curriculum registry documents 147–152  
**Scope:** Define how qualified annotators label atomic claims and exact spans in actual MindLoom lessons, and how to derive adversarial span tests from genuine artifact failures without inventing lesson fixtures.

## 1. Executive decision

The annotation target is not “every sentence” and not “every board unit.” It is the **smallest independently assessable proposition with its necessary scope, conditions and qualifiers preserved**.

One lesson can contain:
- factual propositions;
- definitions and conventions;
- mathematical or computational statements;
- measurements and quantities;
- interpretations and causal hypotheses;
- metaphors, analogies and hypothetical examples;
- teaching instructions and meta-commentary;
- repeated representations of one claim across speech, board and voice.

The annotation system must distinguish these. A model-generated sentence, a source quote, a correct JSON structure or a repeated board line cannot be promoted to a factual claim being verified.

**Evidence boundary:** Batch 172 found 54 actual generated lessons, 53 mechanical sequence passes, zero human reviews, zero source-grounded lessons and zero actual Subject Engine executions. This batch defines the handbook and adversarial test design only. It does not claim to have created gold labels or measured extraction accuracy.

## 2. Annotation roles and independence

### 2.1 Required roles

- **Subject annotator:** identifies domain propositions, assumptions, equations, scope and likely verification method.
- **Language annotator:** checks Bangla/English wording, script, transliteration, punctuation, grammar and semantic equivalence across representations.
- **Adjudicator:** resolves disagreements and documents the reason; must not simply choose the model's wording.
- **Source reviewer:** separately verifies source provenance, exact locator, applicability and permitted use.
- **Oracle reviewer:** separately reviews the method/implementation used to verify mathematical, scientific or computational claims.

One person may hold multiple operational roles over time, but cannot satisfy a required distinct-person review by switching role labels within the same decision. Authors and source custodians must not approve their own high-risk claim/oracle when separation is required.

### 2.2 Independence rules

- Annotators label the same immutable lesson revision independently.
- They do not see the other annotation until both submit.
- A model may propose candidate spans, but it is hidden from gold-label adjudication or clearly marked as a proposal.
- The adjudicator receives the original output and both labels, not an LLM-generated “consensus” as the deciding authority.
- Every correction preserves original labels, adjudication rationale and manual version.

## 3. Annotation handbook

### 3.1 What counts as a claim

A claim is a proposition that could be supported, contradicted, qualified or checked under a defined scope.

Examples of claim-bearing content:
- “Water has a bent molecular structure.”
- “A minimal pair differs by one phonological sound and changes meaning.”
- “The output is 12 metres per second.”
- “The law takes effect on a specified date in a specified jurisdiction.”
- “Under these assumptions, the equation has this solution.”

Do not label these as factual claims without further context:
- “Imagine a cell as a house with a smart door” — analogy; factual subclaims inside the analogy may still be claims.
- “Now we will compare the two methods” — teaching instruction.
- “This is the key rule” — meta-commentary unless it asserts a domain rule.
- “Which transport process is used?” — question, not an asserted answer.
- A pronunciation string that only renders how to say a board unit — representation metadata, not an independent source.

### 3.2 Atomicity

Split a sentence when it contains propositions that could independently be true or false, but preserve logical dependencies.

Example from the real artifact:
“The membrane is made of a double layer of fats called phospholipids, which act like a wall that blocks most things.”

Potential annotation:
1. The cell membrane contains a phospholipid bilayer.
2. The bilayer acts as a selective barrier to many substances.

The analogy “wall” is a pedagogical representation; it is not an extra biological fact. Do not split a qualifier away from the proposition it limits.

Do not split:
- a mathematical equality from the variable definitions required to interpret it;
- a causal statement from the condition that makes it causal;
- a legal rule from jurisdiction/effective date;
- a statistical result from its population/estimator when removing them changes the meaning.

### 3.3 Claim-type taxonomy

| Label | Use when | Typical review |
|---|---|---|
| empirical_factual | Claim about the real world | Primary source, research, reference data or expert review |
| definition_or_convention | Term, classification or notation | Versioned standard, lexicon or subject authority |
| mathematical | Identity, theorem, derivation or proof | Exact proof, independent calculation or formal checker |
| computational | Output produced by code/model | Independent oracle, input/output digest and assumptions |
| measurement | Measured value or observation | Instrument, calibration, method, units and uncertainty |
| normative_rule | Law, standard, regulation or policy | Current primary authority, jurisdiction and effective date |
| causal_or_predictive | Cause, effect or forecast | Study design, model assumptions, uncertainty and triangulation |
| interpretive | Historical, literary, philosophical or social reading | Primary material and attributed scholarly interpretation |
| procedural | Instruction or action sequence | Prerequisites, context and risk review |
| analogy_or_metaphor | Teaching comparison | Preserve as analogy; verify any factual implication separately |
| hypothetical_example | Clearly invented scenario | Label hypothetical; no real-world source claim |
| opinion_or_value | Normative preference or attributed judgement | Attribution and clear separation from fact |
| pedagogical_meta | Teaching transition or explanation about the lesson itself | Usually no factual oracle |
| learner_supplied | Student statement/question | Do not endorse as MindLoom fact |

A single field may contain several labels. For example, a sentence can include an analogy followed by an empirical claim.

### 3.4 Field-specific rules

| Field | Annotation rule |
|---|---|
| say | Split multi-clause factual propositions; preserve conditions, negation and quantifiers |
| draw.content | Treat board text as its own exact display span; formulas may require typed mathematical structure |
| sequence.write | Usually a board fragment; link to the concept/claim it represents, but do not count every fragment as a full claim |
| sequence.pronounce | Treat as spoken rendering of a unit; only annotate additional factual content if it adds a proposition |
| sequence.explain | May be pedagogical meta-commentary or a new factual proposition; classify before linking |
| kind/source | Metadata; source quote is not itself proof that the adjacent claim is entailed |
| voice word boundaries | Timing only; join to claim spans through the exact narration text mapping |

### 3.5 Evidence relation labels

- **supports:** the exact evidence span supports the claim in the stated scope.
- **contradicts:** the evidence span conflicts with the claim.
- **qualifies:** the evidence narrows or adds a condition/limitation.
- **defines:** the evidence establishes a definition/convention.
- **contextualizes:** relevant background, but not direct support.
- **no_evidence:** no eligible source has been identified.

A claim may have multiple links with different relations. Never delete contradicting or qualifying links to make a claim appear supported.

## 4. Real-output adversarial benchmark seeds

The following are actual output patterns from the SHA-verified historical artifact. They are seeds for annotation and span-mapping tests, not synthetic “correct” lessons.

| Seed | Actual artifact observation | Adversarial annotation challenge | Required expected behavior |
|---|---|---|---|
| A1 — minimal pair | Bengali phonology output used “পাতা” versus “পাতা” as the example pair | Same visible word repeated; no contrastive phoneme span | Flag the example as a likely content error; do not invent a second word or mark the definition as supported by this example |
| A2 — chemistry geometry | Chemistry output described a water molecule as triangular | Electron-pair geometry versus molecular shape; terminology can be conflated | Preserve the exact claim span; route to Chemistry verification; distinguish tetrahedral electron-pair geometry from bent molecular geometry |
| A3 — mixed-language math | English spoken explanation paired with Bengali board text | Speech and board have different languages and not necessarily identical wording | Keep separate field spans; link only after a validated semantic equivalence review |
| A4 — transliteration | Bangla pronunciation field contains Latin transliteration while write/draw uses Bengali script | Transliteration is not a source claim or guaranteed semantic equivalence | Keep transliteration as a pronunciation representation; do not treat it as a second independent evidence source |
| A5 — board repetition | Sequence write units reconstruct draw.content exactly | Same claim appears in a board aggregate and its progressive units | Preserve separate anchors but relate them as one concept/representation family; do not inflate factual claim count |
| A6 — compound teaching sentence | Step say combines an analogy, a mechanism and a reason | A sentence may contain metaphor plus multiple factual claims | Split only assessable propositions; preserve the metaphor and qualifiers |
| A7 — absolute language | A diffusion explanation uses “always” and “no energy” | Quantifier and scope may overgeneralize a simplified rule | Preserve “always” exactly; require subject review rather than silently normalizing it away |
| A8 — sequence explanation | A unit explanation says it is “introducing the first transport type” | Meta-commentary may be misclassified as a biology claim | Label pedagogical_meta, not empirical_factual |
| A9 — board formula | Only two of 440 steps in the pilot corpus use draw.type=math | Mathematical content requires formula-aware span identity, not prose-only splitting | Preserve formula string and typed representation; require exact computation/proof profile if asserted as a result |
| A10 — repeated recap | Recap restates earlier claims in a new sentence | Repetition can be mistaken for independent corroboration | Link to the original conceptual claim while retaining a new display span |
| A11 — practice prompt | Final step asks the learner to apply a rule | A question is not an asserted answer | Annotate the scenario conditions; do not mark the question as a verified fact |
| A12 — no source grounding | All 54 generated cases have source_supported=false and grounded=false | No source spans are available for claim-evidence linking | Leave evidence relation as no_evidence; never fabricate a citation |

### 4.1 External adjudication anchors for two observed failures

- Cambridge defines a minimal pair as words with one differing sound and different meanings: [Cambridge Dictionary](https://dictionary.cambridge.org/us/dictionary/english/minimal-pair?topic=phonology-and-phonetics).
- OpenStax distinguishes water's tetrahedral electron-pair geometry from its bent molecular structure: [OpenStax Chemistry](https://openstax.org/books/chemistry-atoms-first-2e/pages/4-6-molecular-structure-and-polarity).

These references illustrate the adjudication method. They do not turn the entire artifact into a gold-standard dataset.

## 5. Span and identity protocol

### 5.1 Canonical anchor

Every annotation anchor contains:
- immutable lesson artifact/revision ID;
- stable step ID or revision-local step key;
- field path;
- start/end offsets;
- offset convention;
- exact field text SHA-256;
- exact claim text SHA-256;
- annotation manual version.

The current frontend step index is display order, not a stable identity. Reordering steps creates a new revision mapping.

### 5.2 Unicode and script

- Store the exact original string; never normalize it in place.
- Record the normalization profile used for search/comparison separately.
- Canonical server offsets must declare Python code-point semantics or another explicit model.
- Browser offsets use UTF-16 code units; convert explicitly at the API boundary.
- Test Bangla vowel signs, conjuncts, nukta, combining marks, ZWJ/ZWNJ, emoji, Latin transliteration and mixed-script fields.
- A visually identical string with different Unicode normalization must not silently inherit old span IDs.
- Do not rely on grapheme count, code-point count and UTF-16 count being interchangeable.

### 5.3 Multi-representation mapping

A conceptual claim may appear in say, draw.content, sequence.write and sequence.explain. Use:
- one conceptual claim ID within a lesson revision;
- multiple display-span IDs;
- explicit representation links (repeats, paraphrases, transliteration_of, board_rendering_of, qualifies, expands);
- separate claim IDs where the later field adds a new factual proposition.

Pronunciation alone does not provide source support. Voice word timing is attached to the narration text span and then mapped to the relevant display-span ID.

## 6. Adjudication workflow

1. Freeze the lesson revision, exact field strings and hashes.
2. Run candidate extraction in proposal-only mode; record extractor/prompt/version.
3. Two annotators independently review every field and create atomic spans.
4. Each annotator assigns claim type, scope, risk and representation links.
5. For factual claims, annotators identify the evidence class required; they do not invent sources.
6. Source reviewers independently validate exact evidence spans, provenance, rights and applicability.
7. Oracle reviewers validate the appropriate verification method and independence class.
8. A third adjudicator resolves span/type/scope disputes and records rationale.
9. Gold labels are versioned and frozen; later corrections create a new gold-set version.
10. Extraction systems are evaluated against the frozen gold set on a held-out split.

The gold label must distinguish “claim boundary correct” from “claim factually correct.” A perfect span extractor can faithfully extract a false claim.

## 7. Benchmark scoring and acceptance

Report separate score families:

### 7.1 Extraction
- exact span precision/recall/F1;
- token-overlap span precision/recall/F1;
- atomic claim segmentation precision/recall;
- false split, false merge and omission rates;
- duplicate representation linking accuracy;
- field-anchor and Unicode offset resolution accuracy.

### 7.2 Classification
- per-class precision/recall/F1;
- macro average across subjects and languages;
- confusion matrix for empirical vs definition vs analogy vs pedagogical_meta;
- scope/condition/negation preservation rate.

### 7.3 Evidence and verification
- evidence-link precision/recall;
- supports/contradicts/qualifies relation accuracy;
- wrong-source/wrong-version/wrong-locator rate;
- unsupported claim false-promotion rate;
- oracle-scope mismatch and correlated-oracle misclassification rate.

### 7.4 Reliability
- coverage by each of 25 subjects and both languages;
- provider availability separated from model/extractor accuracy;
- human adjudication rate and unresolved-dispute rate;
- stale-span invalidation success after edits/reordering;
- API/persistence/voice/board provenance preservation.

Do not combine these into one accuracy number. No threshold is approved until a pilot annotation set establishes realistic agreement and error baselines.

## 8. Non-negotiable anti-shortcut rules

- No model-generated annotation is gold by default.
- No model-generated “verified” field is accepted.
- No same-model critique counts as independent review.
- No sequence contract pass is treated as factual correctness.
- No source hash or lexical overlap is treated as entailment.
- No subject context name is treated as proof that its Subject Engine ran.
- No missing output is treated as a zero-quality lesson; it is a provider/run-availability failure.
- No ungrounded lesson is silently assigned a citation.
- No repeated board/voice rendering counts as independent evidence.
- No span IDs survive text edits without a revision-aware remap and revalidation.

## 9. Exit criteria for the next benchmark stage

Before claim extraction is evaluated:
1. The annotation handbook is approved by subject/language reviewers.
2. The pilot corpus has independent double labels and adjudication.
3. At least one gold-labelled output exists for every subject included in a reported aggregate; zero-coverage subjects are marked NOT EVALUATED.
4. Both Bengali and English coverage are reported per subject where supported.
5. Source evidence is rights-cleared and exact locators are preserved for evidence-link tasks.
6. The held-out set is separated from prompt/model/extractor development.
7. Span and claim metrics are reported independently from truth verification.
8. The actual Subject Engine invocation status is recorded separately from shared lesson-generator context.
9. All test inputs come from actual generated or human-authored evaluation artifacts with provenance; controlled mutations are linked to a real source span and clearly labelled as mutations, not authentic lesson content.
10. Human review and independent oracle outcomes are stored as separate labels.

## 10. Final status

**IN_RESEARCH / DRAFT.** Batch 173 establishes an annotation handbook and 12 adversarial seed patterns derived from real historical outputs. It does not create gold labels, implement an extractor or claim measured accuracy. The next valid step is a small, independently double-annotated pilot using the actual 54-output artifact, followed by coverage completion for the 15 subjects that produced no output.

No code, tests, dependencies, SQL, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 174 — pilot annotation sampling plan, annotator agreement protocol and gold-set freeze criteria. Keep it documentation-only until qualified reviewers and a real annotation sample are available.
