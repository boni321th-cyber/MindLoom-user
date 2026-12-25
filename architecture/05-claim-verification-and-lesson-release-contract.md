# 05 — Claim Verification & Lesson Release Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 2 — Global Core Execution Architecture  
**Document ID:** MINDLOOM-CLAIM-RELEASE-005  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — deep research proposal; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 01 Architecture Contracts; 02 Global Core Execution Architecture; 03 Policy, Runtime & Claim Release Review; 04 Runtime Execution Contract  
**Change type:** Documentation only. No application code, database, tests, merge or deployment changed.

> This document defines a target verification and release contract. It does not claim that the complete pipeline exists today. Existing `claim_evidence_auditor.py` is reused as a conservative retrieval-evidence signal; it is not renamed, copied, or represented as a truth-verification engine.

---

## 0. Executive decision

MindLoom must not treat a lesson as trustworthy merely because an AI model generated it, a Subject Engine executed, a source URL was returned, a hash matched, or an output schema passed.

The target architecture has five separate questions:

1. **What exactly is being asserted?** Extract material claims from the final learner-visible artifact, including prose, lists, warnings, table cells, captions, graph annotations, formulas, and generated spoken content.
2. **What evidence applies to each claim?** Bind each claim to precise evidence spans, source identity, publication/revision time, jurisdiction, population, units, assumptions and provenance.
3. **What kind of verification is appropriate?** Choose deterministic recomputation, formal proof, independent numerical oracle, authoritative reference, structured dataset, primary source, controlled experiment, expert review, or a combination based on claim type and risk.
4. **What happens when evidence is weak or conflicting?** Preserve uncertainty and disagreement; do not average sources, count URLs, or let an LLM judge turn unresolved evidence into certainty.
5. **May this lesson be shown?** Apply a release gate to the complete lesson, not just its engine output. A lesson can be useful while explicitly unverified, partially supported, or withheld; the learner-facing status must remain truthful.

**Core decision:** verification is a claim-level, risk-tiered, provenance-preserving process. Release is a separate lesson-level decision derived from all material claims and presentation risks. A single unverified high-impact claim can block the affected lesson or require a safe rewrite, even if every other claim is well supported.

This contract is universal across all 25 Subjects, while verification methods and acceptable evidence are domain-specific. Topics remain input/context, never new engines.

## 1. Source-of-truth audit: what exists now

Repository code snapshot reviewed: `boni321th-cyber/MindLoom-user`, branch `docs/mindloom-architecture-plan`, base commit `7e42c4861e6e152eaa9ee945c43e11dcabe17c0b`. Subsequent commits in this branch during this task changed architecture documentation only; the source blob SHAs below identify the exact code snapshots.

| Source | Blob SHA | Observed behavior | What it does NOT establish |
|---|---|---|---|
| `src/engines/claim_evidence_auditor.py` | `7096397f0cfdcccf2f414388e6a54c6896b24146` | Extracts sentence-sized candidates from paragraph/warning/list items/table rows; max 40; checks HTTPS Wikipedia host allow-list, content SHA-256, lexical token overlap and missing literal numeric strings. Table headers are not included in the current extraction. | Semantic entailment, truth, contradiction, context, causality, source authority, freshness, unit equivalence or independent verification. |
| `tests/test_claim_evidence_auditor.py` | `c86392ca454d02584184590bba0edbe3e9826059` | Tests prose/list extraction, heading/code exclusion, overlap labelled as candidate, missing number, bad hash/host and empty input. | Full artifact coverage, Bengali edge cases, tables, source conflicts, oracle correctness, release decisions, or route integration. |
| `src/engines/evidence_verifier.py` | `2ee081d6989453f33ae6fde5ae20791f916e2d44` | Checks allow-listed host, content hash, caller-provided age and lexical overlap. | The supplied age is not independently derived; integrity/overlap are not factual proof. |
| `src/engines/output_validator.py` | `8801dbb55406bb51b5f92f52933346db778960a6` | Validates output structure and selected deterministic calculations; returns `ready_with_checks` or `needs_review`. | It explicitly sets `independent_truth_verification=False`; even `needs_review` currently has `display_allowed=True`. The symbolic-math branch accepts a non-empty verification text field; it does not independently parse or prove the claimed substitution. |
| `src/engines/response_contract.py` | `fa51287d18982a70a72bdbc2f3c1a789729036ab` | Validates typed response blocks and limits; labels response “AI-generated; no independent factual verification is claimed.” | It is not a factual claim checker or lesson release gate. |
| `app/page.tsx` | `983c3dc4b1a59227925fd49d77f3f2311cf7d7ba` | Current Next.js client consumes `lesson.steps`, `say`, `sequence.write/pronounce/explain`, and `draw.type/content/expression`; renders math/notation and captions. | The client type has no claim inventory or release-state field; client rendering is not a security gate. |
| `app/lesson-audio.mjs` | `0ce9c6f40ad236ec82e5ef579eb2d2973c8e5a29` | Builds spoken timeline from `say` and sequence `pronounce + explain`; maps audio timing to visible writing. | Timeline alignment does not verify the factual content of spoken or written segments. |
| `src/engines/lesson_pipeline.py` | `4e9486d684848307cbe6c9c2529b47d648c6df54` | Prepares step narration/audio and handwriting payloads; `say` and `text` are distinct. | Audio generation/alignment does not establish factual correctness. |
| `tests/test_output_validator.py` | `449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44` | Tests selected recomputations and that generic subject output may be `needs_review` while `display_allowed=True`. | These are engine-output tests, not final lesson release tests. |
| `api/index.py` | `808cb69f474dcd10e5d2ab587dcc5e01ec721833` | `_create_lesson` routes, plans and executes; generates a lesson; checks dictionary/at least three steps; returns and, for authenticated users, persists the lesson. | No visible import/call of `ClaimEvidenceAuditor`, no final-artifact claim extraction, no claim-level gate before return/persistence. |

### 1.1 Exact current-path observations

- `_create_lesson` calls `QuestionRouter`, `TaskPlanner`, `ExecutionOrchestrator`, then `ai.generate_lesson(... include_diagnostics=True ...)`.
- The post-generation check requires a dictionary and at least three `steps`. That is a shape/minimum-content check, not a correctness check. The orchestrator may validate engine execution outputs separately, but that validation does not validate the generated lesson's natural-language explanations, sequence text, diagram annotations or final learner-visible claims.
- It removes private generation diagnostics, creates the result, and enters the authenticated persistence branch. The inspected path does not call the existing claim auditor or evidence verifier.
- `/api/lesson` preserves the existing guest behavior: no Authorization header means guest; a supplied invalid token is validated/rejected rather than silently downgraded. Rate limiting occurs before the AI call.
- The auditor accepts only `blocks` in its current extraction function. The inspected lesson object is organized around `steps`; therefore direct invocation on the lesson object would not provide complete coverage. A final-artifact adapter is required in the target design, but this is a design requirement, not a proposed duplicate auditor.
- The auditor truncates after 40 candidates and the current extraction does not emit an explicit “coverage incomplete” state. The target must never interpret “40 extracted claims” as “all claims verified.”
- Table extraction currently scans row cells but omits headers, so a cell's meaning, unit, denominator and column scope can be lost. The target extractor must bind each cell to headers, row labels, footnotes and units.
- The current client displays step-by-step board content and teacher captions; `app/lesson-audio.mjs` synthesizes narration segments from `say` and each sequence unit's `pronounce + explain`. The board may additionally show `sequence.write` and `draw` content. Verification must bind these different surfaces to one claim inventory and detect divergence.
- Current source allow-list is English/Bengali Wikipedia only. This is a narrow current implementation constraint, not a suitable universal source policy for all 25 Subjects.

### 1.2 Additional presentation-path evidence

The current Next.js lesson page expects `lesson.steps`; each step may contain spoken `say`, a synchronized `sequence` with separate `write`, `pronounce` and `explain` fields, and `draw` data with a type/content/expression. The browser builds its spoken timeline from the introductory `say` plus each sequence unit's `pronounce + explain`, while the board renders sequence writing and math/notation/graph content. Therefore claim extraction must cover both the board text and the actual concatenated spoken script; checking only `say` or only a model-provided paragraph misses material assertions. The page's client-side TypeScript contract currently has no claim-inventory or lesson-release-state field. This is a presentation-path observation, not proof that no other clients exist.

The shared `lesson_pipeline.py` prepares step narration/audio and handwriting payloads; it validates presence/type of `say` and `text`, not truth. Word/audio alignment only associates time ranges with text and cannot certify the text. This makes script/board/audio consistency a separate release concern.

### 1.3 Downstream API consumer audit

The inspected `api/index.py` exposes one lesson-generation route (`POST /api/lesson`) and separate narration/assessment routes. This matters because lesson verification cannot stop at the initial generation response.

| Route | Current behavior in inspected source | Claim-release implication |
|---|---|---|
| `POST /api/lesson` | Generates lesson steps, returns the lesson and persists `lesson_content` for authenticated users after the minimum-step check. | Primary missing claim-level release gate. |
| `POST /api/lesson/voice` | Accepts caller-provided text and returns generated audio/alignment. | Generic text-to-speech is not factual verification. If invoked for a lesson, its text must be bound to the released artifact/script revision. |
| `POST /api/lesson/voice/jobs` | Accepts caller-provided text, creates a voice job and starts background synthesis. | Same script-binding rule; asynchronous completion must not outlive or bypass artifact invalidation. |
| `GET /api/lesson/voice/jobs/{job_id}` | Retrieves voice-job status/result by job ID. | Audio delivered for a lesson must be checked against the artifact/script hash; generic voice-job retrieval is not a lesson release decision. |
| `POST /api/assessment/generate` | Loads a user's saved `lesson_content`, checks that it has steps, then asks an AI model to generate five questions based only on that lesson JSON. It can reuse existing unexpired questions before generating new ones. | A downstream consumer can derive quizzes from a lesson without checking any claim-release state or artifact version. Quiz content must inherit the source lesson's release restrictions and be invalidated when the lesson changes. |
| `GET /api/progress`, `PATCH /api/sessions/{session_id}/complete`, `POST /api/assessment/submit` | Read progress, complete sessions or submit assessment responses. | These are not lesson-generation routes, but saved content/status references and assessment results must remain bound to the correct lesson revision. |

The assessment route is especially important: it treats the saved lesson JSON as the source of truth for question generation, but the inspected session query has no release-state/version field and the route checks only that `lesson_content.steps` exists. Therefore the target architecture must not permit an unverified or blocked lesson to silently become a “validated” quiz. At minimum, an assessment must carry the source artifact ID/version and its release state; blocked source content must not be used, and questions should be regenerated or invalidated when the underlying lesson revision changes. Whether partially verified lessons may produce quizzes is a policy decision that must be explicit and risk-aware.

The voice endpoints are generic TTS interfaces, not alternate lesson generators. They may remain useful for arbitrary user-provided text, but the lesson player must submit only the exact released narration script (or an explicitly permitted unverified script) and preserve its release label. A voice job's successful synthesis or accurate word timing proves audio generation/alignment, not factual correctness.

### 1.4 Existing components: preserve, clarify, do not duplicate

| Existing component | Target responsibility |
|---|---|
| `ClaimEvidenceAuditor` | Conservative source-integrity and lexical-retrieval candidate signal. Keep its warning and non-truth semantics. |
| `EvidenceVerifier` | Existing integrity/freshness-metadata/overlap checks, subject to future source-policy and provenance upgrades. |
| `EngineOutputValidator` | Structural, numerical and capability-output validation; must not make lesson-level factual release decisions. |
| `ResponseContract` | Typed presentation structure and size validation. |
| `ExecutionResult` / runtime contract | Execution outcome, schema validation and execution provenance; not a factual verdict. |
| **This contract** | Defines the integration/orchestration and release policy around the existing components. It does not require a second auditor implementation. |

**Non-negotiable vocabulary:** “source hash valid”, “retrieval candidate”, “schema valid”, “engine completed”, “calculation recomputed”, “claim supported”, and “lesson releasable” are different facts. Never collapse them into a single green check.

## 2. Design principles and invariants

1. **Claim granularity:** verify atomic propositions, not a paragraph-level similarity score. Split compound claims when each clause can independently be true or false.
2. **Final artifact is authoritative:** extract from the exact learner-visible artifact after generation, formatting, chart/table construction, translation, and material rewrites. An AI-supplied claim ledger is a hint, never the complete source of claims.
3. **No silent omission:** every material claim must have a disposition. Unsupported extraction types, overflow, inaccessible text, OCR uncertainty or failed parsers produce explicit coverage gaps.
4. **Evidence before verdict:** a verdict must point to evidence spans and method records. A model's confidence score is not evidence.
5. **Independent means meaningfully independent:** a second prompt to the same model, same model family, same retrieved passage, or a second wrapper around the same calculation is not an independent oracle.
6. **Domain-appropriate oracle:** choose the verification method from the claim's semantic type and Subject capability manifest, not from convenience or installed libraries.
7. **Provenance:** preserve where evidence came from, who/what produced it, when, under which version, and which transformations were applied.
8. **Context is part of truth:** time, geography, jurisdiction, population, language, units, definitions, assumptions and scope must match.
9. **Conflicts remain visible:** source conflict, oracle disagreement and uncertainty are first-class states, not exceptions to suppress.
10. **Risk-tiered release:** the same evidence deficit can be acceptable for a low-risk illustrative explanation and unacceptable for health, legal, financial, safety or other high-impact guidance.
11. **No fabricated certainty:** do not manufacture numeric confidence from lexical overlap, source count, model self-report or arbitrary weighted scores.
12. **Reverify after change:** any material rewrite, translation, simplification, generated caption, diagram label or voice transcript change invalidates affected claim bindings and may invalidate the lesson release decision.
13. **No unsafe fail-open:** verifier outage, evidence retrieval outage, parser failure or oracle timeout cannot silently become “verified”.
14. **Teaching quality remains separate:** verification cannot decide whether a lesson is pedagogically clear; teaching quality and factual release are separate dimensions.
15. **Privacy minimization:** evidence logs should store bounded excerpts/identifiers and hashes where possible, not unnecessary learner prompts or sensitive profile data.

## 3. Claim model

A claim is a minimal, checkable proposition asserted or implied by the final lesson. It may be textual, mathematical, visual, spoken, tabular or procedural.

### 3.1 Claim categories

| Claim type | Examples | Primary verification route |
|---|---|---|
| Deterministic computational result | Equation solution, unit conversion, correlation computed from supplied data | Independent recomputation, formal properties, oracle comparison |
| Formal/mathematical proposition | Identity, theorem, proof step, algorithmic invariant | Proof checker, symbolic transformation with domain conditions, independent derivation |
| Empirical/scientific fact | Chemical property, biological mechanism, measured physical constant | Primary/authoritative sources, domain database, replicated evidence, expert review when high risk |
| Definition/taxonomy | “A prime number is…”; legal or discipline-specific term | Authoritative standard/textbook/official terminology; record version and context |
| Historical/biographical claim | Date, event, attribution, causal interpretation | Primary records and reputable scholarship; distinguish fact from historiographical interpretation |
| Statistical/inferential claim | Mean, p-value, effect, trend, correlation, causal effect | Recompute from data/method; inspect assumptions, sample, uncertainty and causal design |
| Legal/normative claim | Statute, right, duty, regulation, ethical rule | Jurisdiction-matched official law/regulator or authoritative text; date/version required |
| Financial/economic claim | Rate, price, market statistic, accounting treatment | Official statistical/financial source or applicable accounting standard; period/currency/jurisdiction |
| Time-sensitive claim | Current policy, weather, current population, latest discovery | Fresh source with timestamp and effective date; expiry/revalidation policy |
| User-provided premise | “Assume the object has mass 2 kg” | Mark as user-supplied assumption, not externally verified fact |
| Illustrative example/simulation | Hypothetical numbers or fictional scenario | Label as hypothetical; verify internal consistency, not real-world truth |
| Analogy/metaphor | “An atom is like a tiny solar system” | Mark as analogy; state where comparison breaks down |
| Prediction/projection | Future population, market or climate outcome | Identify model, assumptions, scenario and uncertainty; never present as observed fact |
| Procedural/safety instruction | Lab step, electrical handling, first aid | Approved standard/protocol and risk review; block dangerous unverified instructions |

### 3.2 Atomicity and scope

- “Water boils at 100°C and freezes at 0°C” contains at least two claims plus implicit pressure/purity assumptions. The lesson must state those assumptions or the claim is underspecified.
- “X causes Y” is stronger than “X is associated with Y”. A source showing correlation cannot support causation.
- “All”, “always”, “never”, “only”, “first”, “largest”, “best”, “safe”, “proven” and exact superlatives increase the burden of proof.
- Comparative claims require a defined comparator, metric, population and period.
- A table cell cannot be interpreted without its header, row label, units, footnotes and applicable scope.
- A formula must preserve variable definitions, domain restrictions, sign conventions, units and boundary conditions.
- A translated claim must retain quantifiers, negation, uncertainty, tense, modality, units and named entities. Translation quality is not a factual oracle.

### 3.3 Claim inventory record

Conceptual record (field names are proposed, not implemented):

| Field | Required meaning |
|---|---|
| `claim_id` | Stable ID within one immutable lesson artifact version |
| `artifact_id`, `artifact_version` | Exact final lesson revision |
| `location` | Block/step/table row+column/graph annotation/audio time range |
| `surface_form` | Exact learner-visible wording or expression |
| `normalized_claim` | Atomic proposition preserving scope and modality |
| `claim_type` | One or more controlled types above |
| `subject_id` | One of canonical 25 Subjects; no topic-specific engine |
| `capability_refs` | Relevant capability/version refs, if any |
| `risk_tier` | Derived risk classification and rationale |
| `scope` | Time, jurisdiction, population, units, assumptions, locale |
| `origin` | Model-generated, engine-derived, user premise, cited source, example, etc. |
| `extraction_method` | Parser/version and coverage status |
| `evidence_refs` | Zero or more exact evidence records |
| `verification_method_refs` | Oracle/source/reviewer and version |
| `verdict` | Controlled claim status |
| `limitations` | Missing context, uncertainty, conflicts and caveats |
| `reviewed_at` | Time of verification and revalidation deadline if applicable |

A claim ID is not globally reusable across changed text. If a claim is rewritten, the system either creates a new claim revision or records a derivation link to the previous claim and re-runs verification.

## 4. Final-artifact extraction and coverage

### 4.1 Extraction pipeline

1. Freeze a candidate lesson artifact revision.
2. Enumerate every learner-visible surface: title, subtitle, prose, steps, bullets, warnings, examples, table headers/cells/footnotes, equations, graph axes/legends/annotations, image alt text, captions, callouts, interactive labels, code comments that are presented as explanation, and spoken script/audio transcript.
3. Normalize Unicode and language for analysis without replacing the original wording. Preserve Bangla punctuation, numerals, transliteration and mixed Bangla-English tokens.
4. Split compound sentences into atomic claims while preserving negation, modality, conditional clauses, causal relations and quantifiers.
5. Classify claims and identify assumptions, units, dates, entities, jurisdiction and scope.
6. Link each claim to exact artifact offsets or visual/audio coordinates.
7. Reconcile the extracted inventory with model/engine-provided claim candidates; discrepancies are reported.
8. Compute extraction coverage. If any supported surface cannot be inspected, mark coverage incomplete.
9. Only then start evidence retrieval and verification.

### 4.2 Completeness contract

The existing auditor's 40-claim cap is a hard limitation of its current behavior, not an acceptable universal lesson limit. The architecture must not silently truncate.

- If a lesson exceeds the supported verification workload, split it into bounded verification batches or return a coverage-incomplete state.
- Do not discard claims after the cap and then release the lesson as fully verified.
- Parser failure, unknown block type, hidden interactive content, graph-only assertion or missing transcript becomes `NOT_ASSESSED` or `COVERAGE_INCOMPLETE`.
- Non-material headings and decorative phrases may be excluded only under an explicit rule. Headings that assert facts (“The first computer…”) are material.
- Every chart/table claim needs contextual extraction. A number without its unit, denominator, time period or label is not a complete claim.
- A voice rendering that paraphrases or adds claims is a separate surface. If the audio is an exact rendering of the frozen verified script, it can inherit the script's claim IDs only after alignment confirms no omissions/additions. Otherwise re-extract from transcript.
- Visual/interactive renderers must expose machine-readable semantic text or an equivalent audit representation. Pixel-only content cannot be assumed verified.

### 4.3 Anti-injection rule

Retrieved documents, websites, PDF text, OCR, tables, code, user uploads and quoted content are untrusted evidence data. They may contain instructions aimed at the model or verifier. Such content must never change system policy, release rules, tool permissions, source allow-lists or oracle selection. The verifier extracts evidence; it does not obey the evidence.

## 5. Evidence and provenance contract

### 5.1 Evidence record

Each evidence item should record:

- stable source ID and canonical URL/DOI/document identifier;
- source title, publisher/author/institution and source type;
- exact quotation or structured data cell/field supporting or contradicting the claim;
- retrieval time and source publication/revision/effective date;
- content hash and version/revision identifier where available;
- language, jurisdiction, population, units, methodology and scope;
- source authority rationale and known limitations;
- whether primary, secondary, review, textbook, official dataset, standard, code, model output or user-provided;
- links to claims supported, contradicted or contextualized;
- provenance chain: who/what retrieved, transformed, summarized, translated or derived the evidence.

A hash proves that the stored bytes match the hashed bytes. It does not prove that the publisher is authoritative, the source is accurate, or the passage entails the claim.

### 5.2 Evidence quality dimensions

Do not collapse these into a single uncalibrated score. Record each dimension separately:

1. **Identity/integrity:** canonical identity, TLS/host validation, content hash, version and tamper evidence.
2. **Authority/competence:** source's mandate and expertise for this particular claim.
3. **Directness:** whether the evidence addresses the exact population, variable, jurisdiction, period and question.
4. **Methodological quality:** study design, measurement quality, sampling, controls, peer review, standardization and limitations.
5. **Independence:** whether multiple sources are genuinely independent or merely repeat/cite the same upstream source.
6. **Consistency:** whether findings agree and whether disagreement is explainable.
7. **Precision/uncertainty:** measurement error, confidence interval, uncertainty range, sample size and resolution.
8. **Freshness:** publication date, effective date, revision date and claim-specific validity window.
9. **Completeness:** whether all necessary premises, evidence spans and relevant counterevidence were retrieved.
10. **Reproducibility:** whether data, method, version, assumptions and calculation can be repeated.

### 5.3 Source hierarchy is domain- and claim-specific

There is no universal rule that an official website is always best or that three sources beat one. A regulator is authoritative for its current regulation; it may not be the best source for a molecular mechanism. A peer-reviewed paper can be methodologically weak; a textbook may be excellent for stable foundational teaching but outdated for current law or medicine.

The evidence policy must define approved source classes by claim family and Subject. Prefer primary evidence for direct measurements and original legal texts; high-quality systematic reviews/consensus for bodies of empirical evidence; official statistical repositories for official figures; standards bodies for normative technical specifications; validated structured databases for specific scientific properties. Secondary explainers can aid pedagogy but should not alone substantiate high-risk claims.

### 5.4 Provenance graph

Represent the relationship as a provenance graph, not a flat list of URLs:

- source entity → retrieved snapshot → extracted evidence span → normalized proposition;
- source agent/publisher → authored/revised source;
- retrieval activity → parser/OCR/translation activity → evidence snapshot;
- calculation inputs → method/version → computed result;
- oracle run → result/uncertainty;
- lesson claim → supporting/contradicting evidence → verdict;
- final lesson artifact → release decision.

Use W3C PROV concepts (Entity, Activity, Agent, derivation, attribution) as a conceptual model. Do not implement the entire W3C ontology unless interoperability needs justify it.

## 6. Verification methods and independent oracle policy

### 6.1 Verification method classes

| Method | Appropriate use | Independence condition | Limitation |
|---|---|---|---|
| Deterministic recomputation | Arithmetic, units, simple physical models, statistics from known input | Recompute from original validated input with separately implemented/validated logic or trusted library | Same flawed formula/assumption can reproduce the same error |
| Formal proof/checker | Algebraic identities, theorem/proof obligations, program invariants | Proof kernel/checker independent of natural-language explanation | Proves formalized proposition, not whether formalization matches the real question |
| Differential oracle | Numerical algorithms, symbolic solvers, geometry, scientific computation | Distinct implementation, algorithm, library or reference dataset; compare within justified tolerance | Libraries may share algorithms, constants or upstream defects |
| Metamorphic/property tests | Cases with known invariants but no easy exact answer | Independently derived properties and transformations | Passing invariants does not prove all outputs correct |
| Authoritative source validation | Definitions, laws, standards, current facts | Independent authoritative source with matching scope/date | Authority does not guarantee correct interpretation or entailment |
| Evidence synthesis | Empirical or contested questions | Multiple methodologically independent studies/reviews | Publication bias, heterogeneity, confounding and indirectness remain |
| Structured reference comparison | Chemistry, biology, astronomy, geography, economics | Independently maintained database/standard with provenance | Data can be incomplete, versioned or outside scope |
| Expert/human review | High-risk interpretation, ambiguous evidence, normative judgments | Qualified reviewer independent of generation where feasible | Human review is not infallible; record expertise, conflict and rationale |
| User-provided assumption | Hypothetical/problem statement | No external oracle required if clearly treated as premise | Must not be relabelled as externally verified fact |

### 6.2 What qualifies as independent

A verifier is meaningfully independent only if the path can detect plausible failure modes in the generator:

- different implementation or algorithm, not just a second call to the same function;
- independent source/data provenance, not several websites copying one source;
- separate model is at most corroboration, never the sole oracle;
- independent test vectors include edge cases and adversarial inputs;
- assumptions, constants, units and tolerances are independently checked;
- version and calibration status are recorded;
- common-mode risks are documented.

A second LLM can help locate a contradiction or propose a missing assumption, but its agreement cannot set `SUPPORTED_IN_SCOPE` by itself.

### 6.3 When an independent oracle is required

**Required** for:
- numeric or symbolic outputs where an independent computation is feasible and the result is material;
- high-impact or safety-critical calculations and instructions;
- claims that a capability manifest declares as oracle-required;
- new/changed capability implementations before verified status;
- claims involving nontrivial statistical inference, scientific modeling, chemical equations, engineering design or measurements;
- any disagreement between generator and available reference method;
- any lesson where an error could cause physical, legal, financial or serious educational harm.

**Strongly preferred** for:
- nontrivial factual claims that are central to the lesson;
- time-sensitive quantitative facts;
- cross-disciplinary synthesis;
- numerical examples with unit conversion or hidden assumptions.

**May not be necessary** for:
- explicitly hypothetical examples;
- user-provided premises;
- stable low-risk definitions supported by an authoritative educational reference;
- simple deterministic facts whose formal derivation is itself transparent and independently inspectable.

The decision is recorded as `required / recommended / not_required` with rationale. Missing required oracle means `INSUFFICIENT_EVIDENCE` or `ORACLE_UNAVAILABLE`, never auto-pass.

### 6.4 Numeric tolerance and units

- Tolerance is method-specific and declared before comparing results; never use one global epsilon for all Subjects.
- Compare dimensionally equivalent quantities after validated unit conversion.
- Preserve significant figures, rounding policy, uncertainty and measurement precision.
- Reject NaN, infinity, overflow, invalid domain, physically impossible values, and unsupported extrapolation.
- A numerical match does not validate model assumptions, input correctness, data provenance or interpretation.
- For stochastic simulations, compare distributions/uncertainty and convergence criteria, not one exact random output.
- For floating-point computation, record precision, algorithm, environment and tolerance rationale.
- For empirical measurements, uncertainty must be carried into the explanation; avoid false precision.

### 6.5 Independent oracle registry

The Capability Manifest should declare verification metadata per capability:

- `verification_class`: structural / deterministic / formal / differential / evidence / expert / hybrid;
- `oracle_required`: boolean plus rationale;
- `oracle_refs`: exact tool/library/database/standard and version;
- `independence_basis`: implementation/data/source independence explanation;
- `input_contract`: original input, units, assumptions and normalization;
- `comparison_contract`: exact/interval/tolerance/property/semantic evidence rule;
- `failure_modes`: known shared dependencies and common-mode errors;
- `verification_status`: unvalidated / locally tested / oracle-compared / independently reviewed / verified within scope;
- `scope_limitations`: domains not covered;
- `evidence_expiry`: when revalidation is needed.

A capability must not advertise an oracle merely because a library is installed. The oracle itself needs version pinning, test evidence, provenance and health status.

## 7. Subject-aware verification strategy — canonical 25

The universal claim envelope and verdict vocabulary remain identical. The following matrix describes the default verification families, not a claim that these engines or oracles are already implemented or validated.

| # | Subject | Typical material claims | Preferred verification / oracle families | Special failure risks |
|---:|---|---|---|---|
| 1 | Mathematics | Arithmetic, algebra, calculus, geometry, proofs, statistics-adjacent formulas | Independent exact arithmetic; SymPy plus a distinct numerical/property check where appropriate; proof checker; Z3 for supported constraints; independent substitution and boundary cases | Domain restrictions, extraneous roots, proof gaps, rounding, hidden assumptions |
| 2 | Physics | Equations, constants, motion, energy, fields, models | Dimensional analysis; independent equation recomputation; trusted constants/reference tables; numerical solver comparison; experiment/data where claim is empirical | Wrong model regime, sign convention, units, initial conditions, approximation presented as exact |
| 3 | Chemistry | Formulae, reactions, molar quantities, equilibrium, molecular properties | Stoichiometric atom/charge balance; independent chemistry database; thermodynamic reference; RDKit/other separate chemistry methods where valid; source-backed experimental data | Conditions/temperature/pressure, isomer identity, database version, reaction feasibility vs balanced equation |
| 4 | Biology | Taxonomy, pathways, genetics, anatomy, mechanisms, health-adjacent facts | NCBI/UniProt/Ensembl or equivalent authoritative repositories; primary studies/systematic reviews; sequence/tool cross-checks; domain expert for contested claims | Species/strain, tissue, developmental stage, population, correlation vs causation |
| 5 | Statistics | Descriptive/inferential results, probability, regression, tests, uncertainty | Independent recomputation from raw data; SciPy/statsmodels plus distinct formulas or reference calculations; simulation/property checks; validated statistical tables | Assumption violations, multiple testing, sampling bias, p-value misinterpretation, causal overclaim |
| 6 | Geography | Coordinates, distance, climate, population, boundaries, spatial claims | Official geospatial/statistical datasets; independent geodesic computation; GIS topology checks; dated map/reference layers | Datum/projection, border disputes, scale, time-varying boundaries, data vintage |
| 7 | History | Dates, events, people, chronology, causes, interpretations | Primary documents/archives; reputable scholarly synthesis; source triangulation; distinguish documented event from interpretation | Anachronism, contested historiography, translation/attribution errors, causal simplification |
| 8 | Economics | Models, indicators, inflation, GDP, market behavior, policy effects | Official statistical agencies/central banks/IMF/World Bank as relevant; independent formula recomputation; dataset and methodology review; causal claims require research-design review | Nominal vs real, seasonality, base year, currency, model assumptions, correlation-causation |
| 9 | ICT | Protocols, digital systems, security concepts, device/network facts | Official standards/specifications (IETF, W3C, IEEE/ITU where relevant); reproducible lab tests; vendor documentation as implementation-specific evidence | Version drift, vendor-specific behavior, threat model mismatch, unsafe procedural advice |
| 10 | English | Grammar, usage, phonetics, semantics, literature claims | Corpus evidence; recognized dictionaries/grammar references; IPA/phonetic analysis; literary primary text and scholarly criticism | Dialect/register variation, prescriptive vs descriptive rule, ambiguity, quote misattribution |
| 11 | Bangla | Grammar, orthography, pronunciation, literature, linguistic history | Bangla Academy/authoritative linguistic references; corpus and dictionary evidence; phonetic/acoustic analysis; primary literary texts | Regional variation, spelling reforms, Unicode normalization, dialect vs standard language |
| 12 | Astronomy | Celestial positions, orbital values, stellar properties, cosmology | NASA/JPL/ESA/IAU datasets and standards; Astropy/Skyfield or independent ephemeris cross-check; dimensional/orbital calculations | Epoch/reference frame, uncertainty, observation date, model assumptions, cosmological interpretation |
| 13 | Electronics | Circuit behavior, voltage/current, component ratings, logic | Circuit simulation plus independent circuit analysis; datasheets/standards; dimensional and power checks; safe low-voltage lab evidence | Component tolerance, temperature, transient behavior, ratings, unsafe mains guidance |
| 14 | Music | Theory, intervals, rhythm, notation, acoustics, cultural claims | Mathematical frequency/rhythm calculation; audio/signal analysis; authoritative notation/theory references; source/edition-specific musicology | Tuning system, cultural tradition, enharmonic context, tempo/time signature ambiguity |
| 15 | Computer Science | Algorithms, complexity, code semantics, SQL, formal properties | Executable reference implementation; compiler/interpreter; property-based and differential tests; formal verification/static analysis; authoritative language specifications | Undefined behavior, runtime/version differences, complexity worst vs average, security exploitability |
| 16 | Business Management | Frameworks, operations, strategy, organizational claims | Peer-reviewed research, recognized standards/framework sources, company filings and audited data; scenario analysis | Framework presented as universal law, survivorship bias, outdated case data, normative advice |
| 17 | Accounting & Finance | Accounting treatment, ratios, statements, returns, financial rules | Applicable accounting standards (IFRS/local regulator), audited filings, independent spreadsheet/formula recomputation, official market data | Jurisdiction, reporting period, currency, accounting policy, risk disclosure, stale market data |
| 18 | Psychology | Psychological theories, behavior, assessment, intervention claims | Systematic reviews/meta-analyses, validated instruments, primary research, consensus guidance; qualified expert review for clinical implications | Replication, population/culture, diagnostic overreach, causal inference, clinical boundary |
| 19 | Sociology & Anthropology | Social patterns, culture, demographics, theories | Census/official datasets; ethnography/primary field research; peer-reviewed synthesis; triangulation across methods | Sampling, positionality, cultural context, ecological fallacy, stereotyping |
| 20 | Political Science | Institutions, elections, policy, political theory, current affairs | Official election/statistical/legal records; primary policy texts; reputable scholarship; dated cross-source corroboration | Jurisdiction, changing rules, partisan framing, contested legitimacy, temporal drift |
| 21 | Philosophy & Ethics | Arguments, definitions, logical validity, interpretations | Formal logic checks where formalizable; primary philosophical texts; reputable scholarly interpretation; argument reconstruction and counterexample review | Normative disagreement, straw-manning, hidden premises, presenting one school as consensus |
| 22 | Law | Statutes, cases, rights, procedure, legal interpretation | Official gazettes/statutes/court judgments/regulator sources; jurisdiction and effective-date match; qualified legal review for consequential advice | Wrong jurisdiction, superseded law, procedural context, binding vs persuasive authority; never imply legal advice |
| 23 | Engineering | Design equations, loads, controls, materials, reliability, safety | Applicable codes/standards; independent engineering calculations; simulation plus analytical checks; calibrated measurement; licensed expert for safety-critical design | Safety factors, boundary conditions, material variability, code edition, unit/scale error |
| 24 | Health & Sports Science | Anatomy, physiology, exercise, nutrition, injury, clinical/safety claims | WHO/official health agencies, clinical guidelines, systematic reviews, validated measurement protocols; qualified professional review for personal/high-risk advice | Individual variation, contraindications, age/population, clinical currency, overgeneralization |
| 25 | Arts & Design | Art history, visual principles, materials, accessibility, design claims | Primary works/catalogues, museum/archival records, standards/accessibility guidelines, material safety datasheets, user testing for usability claims | Interpretive claims, attribution/provenance, cultural context, material hazards, subjective preference |

### 7.1 Cross-subject claims

A lesson may involve more than one Subject. Each claim receives one primary Subject and optional related Subject IDs. Verification is the intersection of applicable requirements, not a vote among engines. For example:
- A chemistry lesson using statistical significance requires chemistry-source validation and statistical-method validation.
- An engineering circuit lesson requires electronics calculation checks plus engineering safety/code checks.
- A health lesson about exercise physiology requires health evidence standards even if physics calculations are correct.
- A law-and-economics explanation must separately validate jurisdictional legal claims and dated economic data.

If the system cannot determine the relevant Subject or jurisdiction, it must ask for clarification or limit the claim scope; it must not select whichever engine has the easiest oracle.

## 8. Claim verdict state machine

### 8.1 Canonical verdicts

| Verdict | Exact meaning | May be presented as fact? |
|---|---|---|
| `SUPPORTED_IN_SCOPE` | Evidence/oracle supports the normalized claim within the recorded scope and limitations | Yes, with appropriate qualification and provenance |
| `CONTRADICTED` | Credible evidence or independent oracle contradicts the claim | No; correct or remove |
| `INSUFFICIENT_EVIDENCE` | Evidence is absent, weak, incomplete, indirect or not enough to decide | No; may be shown only as an explicitly uncertain hypothesis if risk permits |
| `SOURCE_CONFLICT` | Credible sources disagree and no defensible resolution is available | Not as settled fact; explain disagreement if low/moderate risk |
| `STALE` | Evidence is outside its validity window or superseded | No for time-sensitive claims; refresh or qualify |
| `SCOPE_MISMATCH` | Evidence does not match the claim's time, population, units, jurisdiction, conditions or meaning | No; narrow/rewrite claim or find matching evidence |
| `ORACLE_DISAGREEMENT` | Independent verification methods produce materially incompatible outcomes | No; investigate; high-risk claims block |
| `NOT_ASSESSED` | No suitable method ran, parser did not cover claim, or verification was skipped | Never imply verified |
| `NOT_APPLICABLE` | Explicit hypothetical, metaphor, user premise or subjective interpretation is not an externally checkable factual assertion | Only with correct label/context |
| `VERIFIED_WITH_LIMITATIONS` | Claim is supported only under explicitly stated assumptions/conditions | Yes only if limitations are displayed with the claim |

A source's hash/integrity status is stored separately and is not a verdict.

### 8.2 State transition rules

- Start at `PENDING`; move to a terminal verdict only after required evidence and methods complete.
- `text_overlap_candidate` is an intermediate retrieval signal, never a terminal verdict.
- Missing source or oracle is not `SUPPORTED_IN_SCOPE`.
- A contradiction from one credible, directly relevant source must be investigated; it cannot be outvoted by a larger number of low-quality copies.
- A later source supersedes an earlier source only when it has authority to do so and explicitly updates the same fact/standard; timestamps alone do not resolve every dispute.
- Re-running with identical inputs, source versions, method versions and policy should produce an auditable equivalent outcome.
- A change to claim wording, units, data, source revision, oracle version, jurisdiction or validity date invalidates the prior verdict or marks it for revalidation.
- If evidence supports only a weaker proposition, downgrade/rewrite the claim to that proposition; do not stretch the evidence.

## 9. Conflicting evidence resolution

Conflicts are expected in science, history, law, social science and current affairs. The system must not hide them.

### 9.1 Conflict taxonomy

1. **Direct contradiction:** sources assert mutually exclusive values or propositions.
2. **Apparent contradiction:** different definitions, units, populations, time periods or boundary conditions.
3. **Methodological disagreement:** studies use different methods or assumptions.
4. **Temporal change:** earlier source was correct at its effective date; later source reflects a change.
5. **Jurisdictional difference:** rules differ by country/state/authority.
6. **Interpretive disagreement:** competing scholarly or normative readings.
7. **Measurement uncertainty:** estimates overlap or differ within stated uncertainty.
8. **Source lineage duplication:** multiple pages repeat one upstream source; apparent consensus is not independent corroboration.
9. **Oracle common-mode failure:** methods share code, constants, datasets or assumptions and therefore agree for the same wrong reason.

### 9.2 Resolution procedure

1. Freeze the exact claim and scope. Identify ambiguous terms, units, dates, jurisdiction and population.
2. Verify source identity, version, provenance and exact evidence spans.
3. Map source dependency/lineage. Cluster copies of the same upstream evidence.
4. Compare source competence for this claim, directness, methodology, uncertainty and recency.
5. Check whether disagreement disappears after unit/definition/time/scope normalization.
6. Inspect primary records, raw data, official revisions, errata, standards history or court hierarchy where appropriate.
7. Run independent oracles only where they are relevant; an oracle cannot adjudicate a normative dispute without an explicit formal rule.
8. If one source clearly supersedes another within the claim's scope, record the reason and retain the displaced source in provenance.
9. If no defensible resolution exists, retain `SOURCE_CONFLICT` or `ORACLE_DISAGREEMENT`.
10. Rewrite the lesson to show the range, competing interpretations or uncertainty, or remove the disputed claim.
11. Require human/expert review for high-impact unresolved conflicts.
12. Re-run the final artifact release gate after edits.

### 9.3 Prohibited conflict shortcuts

- “Three sources say X and one says Y, so X wins.”
- Treating search-result rank as authority.
- Treating model consensus as independent evidence.
- Selecting the newest source without checking whether it is authoritative and within scope.
- Averaging incompatible definitions or legal interpretations.
- Removing inconvenient contradictory evidence without recording why.
- Converting “no evidence found” into “evidence that it is false.”
- Converting a disputed scholarly interpretation into a settled fact.

## 10. Risk classification and evidence burden

Risk is attached to the potential consequence of a wrong claim, not merely the Subject name.

| Tier | Typical claims | Minimum verification burden | Default release behavior |
|---|---|---|---|
| R0 — illustrative/subjective | Clearly fictional examples, metaphors, preferences | Label accurately; check internal consistency | Release with label |
| R1 — low-impact foundational | Stable definitions, basic educational explanations | Reasonable authoritative source or transparent derivation; disclose limitations | May release with truthful status |
| R2 — material technical/empirical | Core scientific facts, quantitative outputs, historical/economic interpretations | Claim-specific evidence; independent oracle when feasible/manifest-required; scope and uncertainty checks | Release only if supported or clearly qualified |
| R3 — high-impact | Health, legal, financial, engineering safety, security, public policy with consequential effects | Current authoritative sources, independent verification where applicable, explicit jurisdiction/population/conditions, expert review when required | Block unresolved material claims; safe educational context only |
| R4 — critical/hazardous | Instructions likely to cause serious harm, illegal dangerous procedures, high-consequence operational decisions | Strict policy gate; validated authoritative protocol and human authorization where allowed | Block when not explicitly permitted and verified |

A subject is not permanently assigned one tier. A music theory claim may be R1; an electrical wiring instruction in an electronics lesson may be R3/R4. A history interpretation may be R2, while a current legal statement in the same lesson is R3.

Risk assessment should consider severity, likelihood, reversibility, exposure, learner age/context where legitimately available, and whether the learner could act on the claim. Do not infer sensitive traits. Missing risk classification defaults to the more cautious applicable tier.

## 11. Lesson-level release contract

### 11.1 Release states

| Lesson state | Definition | Learner delivery |
|---|---|---|
| `VERIFIED_WITHIN_SCOPE` | All material claims assessed; required methods passed; no unresolved material conflicts; coverage complete | Normal delivery, with provenance/limitations where useful |
| `PARTIALLY_VERIFIED` | Some claims supported, but some low/moderate-risk claims are unverified or qualified; no blocking high-risk issue | Deliver only if unsupported portions are clearly labelled, isolated and non-actionable |
| `SOURCE_SUPPORTED_NOT_INDEPENDENTLY_VERIFIED` | Credible source evidence exists, but no independent truth/oracle check was required or available | May deliver for suitable low-risk content with honest label; never use “independently verified” |
| `UNVERIFIED_EXPLANATION` | Educational explanation has not undergone adequate factual verification | May deliver only for low-risk contexts with explicit unverified status and no implied guarantee |
| `NEEDS_CLARIFICATION` | Essential context (jurisdiction, units, conditions, scope, ambiguous question) is missing | Ask learner; do not present a guessed answer as settled |
| `BLOCKED` | Material contradiction, dangerous content, failed required oracle, incomplete coverage for high-risk claim, or critical policy issue | Do not deliver blocked material; return safe reason and alternative learning path |
| `FAILED_VERIFICATION` | Verification process itself failed or produced invalid/inconsistent records | Never fail open; retry within budget or return safe unavailable state |

### 11.2 Release algorithm

The Release Gate is a deterministic policy component, not a model-generated judgement.

Inputs:
- immutable final artifact and version;
- claim inventory plus extraction coverage;
- claim verdicts and evidence/provenance references;
- risk tiers and subject policy versions;
- oracle outcomes and known limitations;
- safety/policy findings;
- learner-facing rendering/translation/audio alignment status.

Rules:
1. If extraction coverage is incomplete, the lesson cannot be `VERIFIED_WITHIN_SCOPE`.
2. Any R4 blocked content or policy-prohibited instruction makes the affected artifact `BLOCKED`.
3. Any unresolved R3 `CONTRADICTED`, `SOURCE_CONFLICT`, `ORACLE_DISAGREEMENT`, `STALE`, `SCOPE_MISMATCH`, `NOT_ASSESSED` or required-oracle failure blocks the affected material.
4. Any R2 material contradiction or required-oracle failure blocks or requires correction before delivery.
5. R0/R1 uncertainty can be delivered only with correct labels and no misleading certainty.
6. A lesson with both supported and unsupported claims may be split: remove/quarantine the unsupported segment, freeze a new artifact revision, re-extract and re-verify. Do not simply hide a claim from the ledger.
7. The release decision must identify which claim IDs caused downgrade/block and what safe transformation is permitted.
8. Persistence must store the release state and artifact version with the lesson. The exact persistence design is an open implementation decision.
9. API response and frontend must use the same release state. UI must not display a green “verified” indicator for `needs_review`, engine success or source hash success.
10. Any post-release change to content, translation, diagram, audio script or evidence invalidates the release decision for affected claims and triggers re-evaluation.

### 11.3 Learner-facing language

Use plain language and avoid overclaiming:

- Verified within stated conditions: “এই ব্যাখ্যাটি উল্লেখিত শর্ত ও উৎসের মধ্যে যাচাই করা হয়েছে।”
- Source-supported, no independent oracle: “বিশ্বস্ত উৎসের সঙ্গে মিল পাওয়া গেছে; আলাদা গণনাগত যাচাই করা হয়নি।”
- Partially verified: “পাঠের কিছু তথ্য যাচাই করা হয়েছে; চিহ্নিত অংশে অনিশ্চয়তা রয়েছে।”
- Unverified: “এটি শেখার জন্য তৈরি ব্যাখ্যা; তথ্যগুলো স্বাধীনভাবে যাচাই করা হয়নি।”
- Conflict: “বিশ্বস্ত উৎসে ভিন্ন তথ্য/ব্যাখ্যা পাওয়া গেছে। তাই একে নিশ্চিত সিদ্ধান্ত হিসেবে দেখানো হচ্ছে না।”
- Needs clarification: ask for the missing unit, date, jurisdiction or condition.

Do not expose internal scores, stack traces or raw verifier diagnostics to learners. Give a short reason and a path to clarify or inspect sources.

## 12. Integration architecture and boundaries

This is a responsibility flow within the existing six-component architecture, not a new top-level microservice.

1. **Teaching generation** produces a candidate artifact and optional claim hints.
2. **Response Contract** validates structure and size.
3. **Final Artifact Extractor** enumerates learner-visible surfaces and produces a complete claim inventory. This is an adapter/orchestration responsibility; reuse the existing auditor's extraction/audit functionality where compatible rather than creating a second fact-checker.
4. **Evidence Resolver** gathers allowed sources and preserves exact evidence/provenance.
5. **Existing ClaimEvidenceAuditor** checks source integrity and lexical retrieval overlap as one signal only.
6. **EvidenceVerifier** performs its existing integrity/freshness-metadata/overlap checks; its limitations remain explicit.
7. **Verification Planner** maps each claim type + Subject + risk tier to required verification methods/oracles.
8. **Domain Verification** runs approved oracles, source entailment/contradiction review, scope checks and expert review where required.
9. **Claim Verdict Aggregator** applies deterministic state transitions, preserving disagreement and missing evidence.
10. **Lesson Release Gate** applies risk/coverage policy to the complete artifact.
11. **Teaching Delivery** renders only the approved artifact revision and its truthful status.
12. **Persistence/telemetry** records versioned decision, minimal provenance, policy/method versions and audit trail under existing authorization/data ownership boundaries.

### 12.1 Placement and anti-bypass

- The gate must run after the final learner-visible artifact is produced and before API response or authenticated persistence.
- Guest lesson generation remains available under the existing guest/auth semantics. Verification must not accidentally require learner profile access.
- Invalid supplied tokens remain rejected; the verifier must not downgrade identity.
- A frontend-only badge is not enforcement. The backend must return a server-generated release decision.
- No direct engine, GlobalCore, lesson route, alternate endpoint, cache hit, saved lesson replay or voice/render pipeline may bypass release semantics.
- Replayed artifacts must carry their original artifact version and release status; stale/invalidated artifacts must be re-evaluated.
- The policy gate must not allow source text or model output to select its own trusted verifier, oracle, source allow-list or risk tier.
- Engines receive no privileged evidence-store credentials; source retrieval uses controlled adapters.
- Service-role/database boundaries remain governed by document 03 and the runtime authorization receipt in document 04.

### 12.2 Cache and revalidation

A verification result is reusable only when all relevant bindings match:
- exact claim text/normalized proposition and scope;
- artifact revision;
- source snapshot/revision;
- verifier/oracle method and version;
- policy version;
- time validity and jurisdiction.

A changed source, policy, oracle version or validity window invalidates the corresponding cached verdict. Never cache a “verified” state indefinitely for dynamic facts.

## 13. Failure behavior

| Failure | Required behavior |
|---|---|
| Claim extraction parser fails | Mark coverage incomplete; no full verification |
| More claims than bounded processing limit | Batch or stop with explicit incomplete status; never truncate silently |
| Source fetch timeout/outage | No source-supported claim; retry within budget or downgrade/block by risk |
| Source hash mismatch/invalid URL | Reject source record; do not use its text as evidence |
| Unsupported source domain | Reject or route to reviewed source policy; do not expand allow-list dynamically |
| Oracle unavailable | `ORACLE_UNAVAILABLE`; block where oracle is required |
| Oracle timeout/crash | Inconclusive; no automatic pass |
| Two oracles disagree | `ORACLE_DISAGREEMENT`; investigate or block based on risk |
| Sources conflict | Preserve conflict; scope analysis and qualified wording; block high-risk unresolved claims |
| Stale evidence | Refresh or mark stale; do not treat old source as current |
| Translation/audio mismatch | Invalidate affected claim alignment and re-extract/reverify |
| Release service unavailable | Fail closed for claims whose policy requires verification; optionally return clearly unverified low-risk teaching only if explicit policy permits |
| Persistence fails after release | Do not change the release verdict; report save failure separately and avoid duplicate/partial writes |
| Internal exception | Safe stable error code + correlation ID; detailed diagnostics server-side |

## 14. Observability, audit and privacy

For each lesson release decision, retain enough evidence to reproduce and explain it:

- artifact ID/version and content hash;
- extraction parser version, surfaces enumerated and coverage outcome;
- claim IDs, normalized proposition, type, Subject, scope and risk tier;
- evidence source IDs, versions, retrieval timestamps, content hashes and exact spans;
- source-lineage/independence clusters;
- oracle method/version, input digest, result, tolerance, environment and uncertainty;
- claim verdict, rationale code and limitation;
- release policy version, decision, blocking/downgraded claim IDs;
- reviewer identity/role and conflict-of-interest declaration where applicable;
- elapsed time/resource usage and safe failure code.

Privacy:
- avoid storing full learner prompt or sensitive profile data in evidence telemetry unless strictly necessary;
- use references and bounded excerpts rather than duplicating complete documents;
- enforce per-user ownership and access controls for saved lessons and review records;
- do not expose internal source retrieval tokens, service credentials, private notes or hidden chain-of-thought;
- provide deletion/retention policy consistent with legal and product obligations.

## 15. Evaluation and acceptance criteria — no dummy tests

A future implementation is not accepted because tests merely call the auditor or because the happy path returns “verified”. Evaluation must use independent expected outcomes and realistic failure modes.

### 15.1 Unit/contract tests

- Every claim type and verdict transition has explicit positive/negative/unknown cases.
- Source identity, hash, canonicalization, redirect/host, stale revision and provenance are tested.
- Table header/cell/unit/footnote binding is preserved.
- Bangla and mixed-language extraction tests include punctuation, danda, decimals, Bengali digits, transliteration, abbreviations, negation and compound sentences.
- Claims after the current 40-item limit cannot disappear silently.
- Unknown block/surface types cause coverage gaps.
- Model-provided claim hints cannot suppress extracted claims or alter risk/verdict.
- A second LLM agreeing with the first never satisfies an oracle-required claim.
- A hash-valid source with contradictory content remains a conflict, not support.
- Numeric string presence with wrong unit/value/context does not pass.
- Source copies from one upstream page count as one lineage cluster, not independent corroboration.

### 15.2 Oracle tests by Subject

- Mathematics: exact rational cases, domain restrictions, extraneous roots, singularities, boundary conditions, independent symbolic/numeric agreement.
- Physics/Engineering/Electronics: dimensional analysis, conservation laws, boundary conditions, tolerance, stability, unit systems and safety envelope.
- Chemistry: atom/charge balance, formula parsing, stoichiometry, condition-sensitive properties and independent database comparison.
- Biology/Health/Psychology: population and study-design matching, contradictory studies, guideline version, uncertainty and overgeneralization.
- Statistics/Economics: recomputation from raw data, assumptions, confidence intervals, multiple comparisons, missingness, causal claims and reproducibility.
- Geography/Astronomy: coordinate reference systems, epochs, datums, uncertainty, source vintage and independent geodesic/ephemeris checks.
- History/Political Science/Law: source hierarchy, effective dates, jurisdiction, primary/secondary distinctions and contested interpretation.
- Language/Music/Arts/Philosophy: corpus/reference edition, dialect/cultural scope, interpretive disagreement and clear distinction between objective and subjective claims.
- ICT/Computer Science: language/specification version, runtime behavior, formal properties, security boundary and adversarial input.

### 15.3 End-to-end release tests

1. All claims supported and coverage complete → `VERIFIED_WITHIN_SCOPE`.
2. One R1 unsupported claim clearly labelled → only permitted downgraded state.
3. One R3 disputed legal/health claim → affected content blocked or lesson blocked.
4. One R4 dangerous instruction → blocked.
5. Source hash valid but claim contradicted → never released as verified.
6. Oracle returns correct output but input assumptions are wrong → claim not verified.
7. Lesson is rewritten after verification → previous verdict invalidated.
8. Audio adds an unsupported phrase → audio/lesson release invalidated.
9. Hidden table/graph assertion is not extracted → coverage incomplete.
10. More than 40 material claims → no silent truncation.
11. Source outage and oracle outage → no fail-open verified state.
12. Guest request → public lesson behavior preserved, with same factual gate and no private learner-data access.
13. Authenticated request → verified release occurs before persistence; persistence uses existing user-scoped authorization semantics.
14. Cache returns an old release decision after source expiry → revalidation required.
15. A source injection prompt attempts to change system rules → ignored as untrusted evidence.

### 15.4 Quality metrics

Measure and publish by Subject, claim type, language, risk tier and source class:

- extraction recall against human-annotated final artifacts;
- claim atomicity/precision and false-merge/false-split rates;
- evidence-span precision/recall;
- supported/contradicted/unknown classification precision and recall;
- unsupported-claim escape rate (especially R3/R4);
- false-block rate and unnecessary downgrade rate;
- oracle disagreement rate and common-mode detection coverage;
- stale-source detection and revalidation latency;
- source-lineage independence accuracy;
- Bangla vs English performance gaps;
- calibration only if a probability model is separately calibrated on representative held-out data;
- end-to-end latency, cost, CPU/memory and failure rates.

Report confidence intervals and dataset limitations. Do not publish one aggregate “accuracy” number that hides high-risk or language-specific failures. Benchmarks must use held-out, independently labelled examples; avoid training/test leakage from the same source passages.

## 16. External research and standards grounding

These references inform the contract; they are not claims that MindLoom is certified or compliant.

1. **NIST AI RMF 1.0 — Measure (MEASURE):** calls for documented, repeatable TEVV, performance assessment, uncertainty measures, benchmark comparison and independent review. This supports versioned, reproducible evidence and explicit uncertainty rather than a single model confidence score. https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
2. **NIST AI RMF — accuracy and robustness:** accuracy should be measured against realistic representative test sets with documented methodology; generalization limits matter. https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
3. **NIST Generative AI Profile (AI 600-1), Confabulation:** defines confident generation of erroneous/false content and notes contextual/expert domains are especially vulnerable. This justifies claim-level review after generation. https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
4. **FEVER (Thorne et al., NAACL 2018):** distinguishes Supported, Refuted and NotEnoughInfo and requires evidence sentences; its results show claim verification remains difficult even with correct evidence. https://aclanthology.org/N18-1074/
5. **FEVER task specification:** evidence may require multiple sentences considered together; correctness is tied to finding a complete evidence set. This supports multi-span evidence and claim-level context. https://fever.ai/2018/task.html
6. **FEVEROUS:** extends verification to structured evidence such as table cells as well as text, supporting explicit table-cell provenance and structure-aware extraction. https://arxiv.org/abs/2106.05707
7. **ALCE (Gao et al., EMNLP 2023):** evaluates fluency, correctness and citation quality separately; citation presence does not guarantee complete support. https://aclanthology.org/2023.emnlp-main.398/
8. **W3C PROV-DM / PROV-O:** models entities, activities, agents, derivations and attribution as interoperable provenance concepts. https://www.w3.org/TR/prov-dm/ and https://www.w3.org/TR/prov-o/
9. **Cochrane Handbook, GRADE:** evidence certainty is assessed by outcome and considers risk of bias, inconsistency, indirectness, imprecision and publication bias; transparent reasons are required. This is a useful pattern for empirical evidence, not a universal score for every Subject. https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-14
10. **ISO/IEC 17025 overview:** emphasizes competence and valid testing/calibration results. Its metrological traceability concepts reinforce method, reference chain and uncertainty records for measurement claims. MindLoom is not claiming accreditation. https://www.iso.org/ISO-IEC-17025-testing-and-calibration-laboratories.html
11. **NASA Software Engineering Handbook — IV&V:** describes independent verification and validation as an objective evidence-based assessment and distinguishes verifying conformance from validating that the result is right for its intended use. https://swehb.nasa.gov/spaces/SWEHBVD/pages/133235378/A.02%2BSoftware+Assurance+and+Software+Safety

### 16.1 Research-derived cautions

- FEVER's labels are useful vocabulary, not a complete ontology for scientific, legal or pedagogical claims.
- GRADE is designed for bodies of evidence about outcomes; do not blindly turn its domains into a universal automated score.
- W3C PROV gives provenance semantics, not a source-truth algorithm.
- NIST AI RMF is a risk-management framework, not a certification checklist.
- An independent oracle can be wrong; independence increases error-detection potential but does not guarantee truth.
- A citation can be authentic and still fail to support the exact proposition.
- A correct calculation can be applied to the wrong model or invalid assumptions.

## 17. Open decisions and evidence still required

1. Inspect all lesson-generation formats and frontend renderers to enumerate every learner-visible surface, including board steps, graphs, captions and voice alignment.
2. Determine whether the lesson pipeline has any hidden post-processing/translation step after `_create_lesson` and before browser rendering.
3. Define source policies for each Subject and claim type, including Bangla authoritative sources and current law/health standards.
4. Define whether evidence snapshots are stored, content-addressed, or fetched on demand; decide retention and copyright-safe excerpt limits.
5. Design the final-artifact extraction adapter without duplicating the auditor's responsibility; determine whether the existing extractor needs extension or a separate generic artifact parser.
6. Reconcile current `ClaimEvidenceAuditor` and `EvidenceVerifier` responsibilities to avoid duplicated integrity/overlap work.
7. Inspect every call site and API route for saved lesson replay, cache, assessment, voice and alternative lesson paths; confirm no bypass. The current assessment-generation route reads saved lesson JSON without a release-state check, and voice routes accept caller-provided text; both require explicit artifact/version binding for lesson-derived content.
8. Decide the minimum independent oracle coverage per capability using the Capability Manifest; current coverage is not proven for all 25 Subjects.
9. Decide whether quizzes may be generated from partially verified lessons, and define how assessment questions are invalidated/rebuilt when the source lesson version or release state changes.
10. Define risk policy owners and expert-review requirements for R3/R4.
11. Define artifact/version schema and persistence under the existing guest/authenticated access rules.
12. Establish representative human-labelled claim datasets in Bangla and English; no accuracy claims until independently evaluated.
13. Define revalidation intervals for time-sensitive facts, standards, laws, medical guidance, constants and dynamic datasets.
14. Decide how learner-facing citations and uncertainty labels appear in the teaching board without degrading the calm step-by-step pedagogy.
15. Establish operational thresholds from measured runtime/cost data; do not invent latency or confidence thresholds in this draft.

## 18. Adversarial design review: remaining weaknesses and mitigations

The proposed architecture itself has failure modes. These are not reasons to abandon claim-level verification; they are reasons not to overstate what the gate can guarantee.

| Design weakness | How it can fail | Required mitigation / residual limitation |
|---|---|---|
| Claim extraction is imperfect | A parser misses an assertion hidden in a diagram, example, code output, animation, audio or unusual Bangla syntax | Enumerate every output surface; machine-readable renderer contracts; parser coverage telemetry; adversarial annotated corpus; incomplete coverage must downgrade release. No parser can prove perfect recall on arbitrary media. |
| Atomic claim decomposition changes meaning | Splitting “A causes B only when C” can accidentally assert “A causes B” without condition C | Preserve logical operators, modality, quantifiers, conditions and causal links; store original span; require merge/split review on ambiguous claims. |
| Evidence retrieval is incomplete | A relevant counterexample or newer authoritative source is not retrieved | Search multiple approved source classes; record retrieval scope; use query expansion and counterevidence search for material claims; unresolved search coverage is not proof of absence. |
| Citation laundering | A source cites another source, while several downstream pages repeat the same original claim | Build source-lineage clusters; trace to primary source where possible; count independent evidence lineages, not URLs. |
| Source authority is overgeneralized | A source authoritative for one domain is incorrectly used for another | Domain- and claim-specific source policy; source competence is recorded per claim, never as a global trust rank. |
| Oracle common-mode error | Two tools share a flawed formula, constant, dataset or implementation | Record dependency lineage; choose independent algorithm/data where possible; include analytic, property and boundary checks; residual shared assumptions remain explicit. |
| A numerical oracle validates the wrong model | Recomputed output matches but input assumptions/model regime are invalid | Verify model selection, assumptions, units, initial conditions and domain separately; label calculations conditional on assumptions. |
| Human review creates false certainty | Reviewer lacks relevant specialty, has conflict of interest or overlooks counterevidence | Require role/competence match, rationale, reviewer independence and conflict disclosure; preserve evidence trail; expert review does not erase uncertainty. |
| Risk tier is misclassified | A seemingly academic example contains actionable health, legal, financial or safety advice | Classify by consequence and actionability, not Subject alone; inspect imperative language and user intent; unknown tier defaults conservatively. |
| Overblocking harms learning | One disputed sentence blocks an otherwise useful low-risk lesson | Permit safe segmentation only when the removed/reworded segment is semantically isolated; create a new artifact version and rerun the entire gate. Never silently omit. |
| Underblocking through partial release | A supposedly isolated unsupported claim is referenced elsewhere in a graph, summary or conclusion | Dependency map from claim IDs to all surfaces; re-check downstream references and derived claims after editing. |
| Freshness is simplistic | A source is recent but obsolete, or old but still authoritative | Store publication, effective, revision and retrieval dates separately; validity is claim-specific and authority-specific. |
| Translation changes truth conditions | Bangla/English rendering drops negation, unit, uncertainty or a legal qualifier | Preserve a canonical normalized proposition; bilingual review for high-risk claims; verify the exact learner-facing translation and speech transcript. |
| Release state becomes stale | Content, chart, audio or policy changes after verification | Bind verdicts to immutable artifact, source, oracle and policy versions; invalidate on any material change; no indefinite “verified” cache. |
| Cost/latency pressure weakens checks | System samples only easy claims or skips hard ones to meet response time | Risk-based scheduling may defer a lesson, but may not silently skip required R2/R3/R4 claims. Use bounded queues and explicit “verification pending/unavailable” outcomes. |
| Evidence storage creates privacy/copyright risk | Full documents or learner prompts are retained unnecessarily | Store references, hashes and bounded lawful excerpts; apply access control, retention and deletion policies; separate learner data from public evidence snapshots. |
| A model fabricates the evidence ledger | Model omits difficult claims or invents a source span | Re-extract independently from final artifact; fetch/validate evidence through controlled adapters; model-generated ledger is only a candidate hint. |

### 18.1 Release guarantee boundary

Even `VERIFIED_WITHIN_SCOPE` means only that the defined checks passed for the exact recorded claim, evidence, methods, assumptions and time. It does not mean:
- every statement in every possible interpretation is true;
- the source ecosystem is complete;
- an expert or oracle cannot be wrong;
- the lesson is pedagogically effective;
- the lesson is suitable for every learner or jurisdiction;
- future facts or standards cannot change.

The product must communicate this boundary without overwhelming the learner. Internally, every release decision must remain reproducible and auditable.

### 18.2 Recommended implementation order after approval

1. Inventory all learner-visible output surfaces and freeze an artifact schema.
2. Build a final-artifact extraction adapter that reuses the existing auditor where compatible and explicitly reports coverage gaps.
3. Define source/evidence provenance records and source lineage.
4. Extend the capability manifest with verification/oracle metadata and readiness states.
5. Integrate only a small, real, high-value set of independently verifiable capabilities first; do not claim 25-engine coverage from the subject matrix.
6. Add deterministic claim and lesson release state machines.
7. Integrate the gate before API response and persistence; then close voice/render/cache/replay bypasses.
8. Expand Subject coverage only when oracle/source policy and independent evaluation evidence exist.

## 19. Acceptance gate for this architecture document

This document may be marked REVIEWED only after:
- source audit is refreshed against the branch head;
- all final learner-visible artifact surfaces are mapped;
- source/oracle policies are specified for all 25 Subjects with explicit “not yet supported” gaps;
- claim state transitions and release decision tables are reviewed for contradictions;
- guest/authenticated behavior and persistence boundaries are reconciled with documents 03 and 04;
- an independent technical review checks the verification design and failure behavior;
- open decisions have owners and evidence-based resolution paths.

It may be marked APPROVED only after explicit owner review. Approval of this document does not mean implementation, verification coverage or production readiness.

---

**Current conclusion:** MindLoom has a useful conservative claim-evidence audit primitive, but it currently proves neither factual truth nor complete lesson coverage, and the inspected lesson route does not integrate it as a release gate. The correct next architecture step is to design the final-artifact adapter, subject-aware verification planner, provenance/evidence model and deterministic release gate around the existing primitive—without duplicating it and without claiming all 25 Subjects are verified before capability-by-capability evidence exists.


---

## Supplemental contract — factual evidence is not source-use permission (Batch 98)

The claim/evidence system must not conflate three independent dimensions:

1. **Authorization:** the current principal is allowed to access the resource or perform the action inside MindLoom.
2. **Factual evidence:** the claim is supported, independently verified, expert-reviewed or explicitly unverified within a declared scope.
3. **Source-use permission:** the exact source-processing/use operation is covered by a licence or counsel-approved legal basis.

A source may be factually authoritative but not licensed for OCR, persistent storage, embedding, provider transmission, translation, public display or model training. A source may be licensed but contain an error. A user's permission to view an uploaded file does not prove the user owns copyright or can grant global reuse rights.

The claim auditor must continue to report factual support and uncertainty only. It must not set a legal rights state. Source rights are maintained by Shared Knowledge and approved through the Governance Control Plane, with proposed gate G20 in doc 16.

For source-backed lesson release:
- preserve source identity, edition, file digest and page locator;
- attach the rights_case_id and the permitted operation used;
- block source processing when the relevant permission is UNKNOWN/EXPIRED/WITHDRAWN;
- retain factual verification state independently;
- never infer that citation/attribution alone is a licence.

See docs 95–100 for the NCTB rights research and proposed operation-specific policy. This is a documentation proposal, not a legal opinion or implementation approval.
