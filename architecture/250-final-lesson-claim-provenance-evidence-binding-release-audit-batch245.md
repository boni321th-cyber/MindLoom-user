# Final Lesson Claim Provenance, Evidence Binding and Learner-Facing Release Audit — Batch 245

**Document ID:** MINDLOOM-ARCH-250  
**Research batch:** 245  
**Status:** IN_RESEARCH / DRAFT — source inspection only; no tests executed  
**Source branch:** `main`  
**Scope:** AIEngine lesson/reference handling, lesson normalization and source checks, API result envelope, frontend lesson types and rendering.

---

## 1. Executive summary

This batch follows the lesson request all the way into generated lesson steps and the frontend.

### Confirmed architecture facts
- The lesson generator has a separate local-note reference path: `load_reference(subject, topic)` searches `knowledge/<subject>/*.md` and `.txt`, then supplies matched text to the prompt.
- The API's subject-engine `domain_query` result is passed through `format_engine_context` as `engine_context`, not as the `reference` argument. Therefore engine RAG passages and local teacher-note references are two separate context channels.
- When local reference notes are present, the prompt asks for step `kind` and exact `source` quote; `_verify_grounded` checks quote presence and a subset of step text.
- Lesson normalization preserves optional `kind` and `source` on steps, but the frontend TypeScript `LessonStep` type includes only `say`, `sequence` and `draw`.
- The frontend stores the API response but renders the lesson title, board and voice controls; it does not display `engine_execution`, `release_status`, source quote, citation/provenance or validation warning.
- The API returns `engine_execution` with release labels, but the frontend does not use it. The final learner-facing release status is therefore not visibly bound to the generated lesson.

### High-priority evidence-binding gaps
1. Engine RAG citations are not passed through the dedicated local-reference channel and are instead embedded in a generic engine context labelled “not a source citation”.
2. Local-note grounding checks do not inspect every spoken field: `sequence.pronounce` and `sequence.explain` are not checked by `_verify_grounded`; number checks cover `say` and board `draw.content`, not all narration.
3. Local-note provenance is represented as an exact quote string, not a stable source ID, document digest, page/locator, edition or review receipt.
4. The lesson's `_source_supported` flag means it passed the local note checks, while `_grounded` is always set false. Neither field is surfaced as a learner-facing provenance contract.
5. The frontend does not render `needs_review` status or source provenance. A model-generated spoken disclaimer is not a reliable substitute for a machine-readable visible status.
6. The final lesson schema has no claim-to-evidence/computation linkage. A step may combine source facts, model reasoning and calculations without a machine-readable map of which evidence supports which claim.

No tests, source changes or frontend changes were made.

## 2. Two separate evidence channels

### 2.1 Local teacher-note reference

File: `src/ai_engine.py`, SHA `3a77db24a5e464266b0c238ceb90d012ef24f27c`.

`load_reference(subject, topic)`:
- searches the configured knowledge directory under the selected subject;
- considers Markdown and text files;
- uses file stem and optional first-line `topics:` metadata as matching keys;
- matches normalized topic text by substring containment;
- ignores files containing placeholder markers or below a minimum normalized text length;
- returns the first matching file's body, truncated to the configured maximum reference length;
- returns plain text or `None`, not a structured source record.

When `reference` is present, the lesson prompt:
- labels it as local course notes whose teacher-review status is not guaranteed;
- instructs the model to keep factual claims within that material;
- asks for `kind` and `source` on each step;
- requires an exact quote for most step kinds;
- runs `_verify_grounded` before accepting the lesson.

Limits:
- first matching file wins; there is no multi-source retrieval/ranking/conflict resolution in this function;
- source filename, document digest, page, edition, publisher and reviewer are not returned with the text;
- substring topic matching is not a semantic retrieval contract;
- a plain string loses stable passage identity and source-level provenance.

### 2.2 Subject-engine RAG evidence

The inherited `domain_query` handler in `SourceGroundedSubjectEngine` returns approved passages, citation records, content digests, reviewer and retrieval metadata. The API passes successful execution results to `format_engine_context`, which serializes them as engine context.

The API calls `AIEngine.generate_lesson(..., engine_context=...)` and does not pass the engine RAG result as `reference`.

Consequences:
- the dedicated local-note source quote verifier does not run against engine RAG passages;
- the prompt classifies the entire engine context as a computation and says it is not a source citation;
- the engine RAG citation objects are not converted into the `[SOURCE n]` labels expected by the separate source-reference prompt rules;
- source retrieval and deterministic calculation do not have distinct context types.

**Required architecture:** unify both evidence paths into a typed evidence envelope without confusing source evidence with computation. Preserve source identity and review state, but never imply that human review or a content hash proves truth.

## 3. Lesson prompt and output contract

### 3.1 Prompt requirements

The lesson prompt requires:
- a title and 3–14 steps;
- each step to contain `say`, `draw` and a sequence;
- each sequence item to contain `write`, `pronounce` and `explain`;
- the joined write units to reproduce board content;
- natural spoken explanation, explicit reasoning and teaching sequence;
- when local reference exists, a step kind and exact source quote.

The prompt distinguishes local source notes from engine computation in intent, but the current `engine_context` block itself conflates computation and RAG content.

### 3.2 Normalization

`AIEngine._normalize`:
- rejects malformed steps and raw formula notation in spoken fields;
- validates draw types and bounded graph steps;
- requires 1–12 sequence items per step;
- applies per-field character limits;
- ensures joined `sequence.write` reproduces board `draw.content`;
- preserves optional `kind` and `source` fields;
- requires at least three normalized steps and caps output at fourteen.

This is a meaningful presentation/structure contract, but it is not a full claim-level correctness or evidence contract.

### 3.3 Local-reference verification coverage

`_verify_grounded(lesson, reference)` checks:
- most step kinds have a nonempty source quote;
- each quote is at least eight normalized characters and occurs in the reference text;
- numbers in `say` and `draw.content` appear in the reference;
- board words meet a lexical-overlap threshold.

It does **not** inspect:
- `sequence.pronounce`;
- `sequence.explain`;
- every spoken sentence for unsupported factual assertions;
- whether the cited quote semantically entails the full claim;
- whether the quote belongs to the correct source/page/edition;
- conflicting passages or source authority.

A quote being present in a document is not proof that it supports the generated claim. Lexical overlap is not entailment. The current check is a useful heuristic filter, not claim verification.

## 4. Provenance loss in the final lesson object

The lesson step normalizer preserves only the model-provided `kind` and exact `source` quote as optional fields. It does not bind them to:
- stable source ID;
- source URI or repository identifier;
- document SHA-256;
- page/section/locator;
- publication/edition date;
- reviewer identity and review decision;
- retrieval rank/query or source version;
- claim ID and verification state.

The lesson response adds internal flags:
- `_source_supported = bool(reference)`;
- `_grounded = False`;
- `_model = model_name`.

The API removes `_generation_attempts` before returning but retains other internal metadata. These flags do not replace a structured evidence receipt:
- `_source_supported` means a local note was supplied and the lexical/source-quote check passed;
- `_grounded = False` explicitly avoids claiming independent grounding;
- neither flag identifies which claim is supported by which passage.

## 5. API response and persistence

File: `api/index.py`, SHA `c288ab37654eb93cd88c575644b135dcce62fdee`.

The successful API result contains:
- `route`;
- `plan`;
- `engine_execution`;
- `lesson`;
- `engine_architecture`;
- and, for authenticated learners, optional saved `session` and `saved` flag.

For authenticated learners, the API stores `lesson_content: lesson` in `learning_sessions`. It does not visibly persist a separate immutable capability manifest digest, validator policy digest, source evidence receipt, claim/evidence map or execution-failure dependency list alongside the lesson in this function.

The response includes engine execution validation metadata, but it is not integrated into the lesson step schema.

## 6. Frontend consumption and learner-visible release

File: `app/page.tsx`, SHA `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1`.

### 6.1 TypeScript contract

The frontend `Lesson` type includes:
- `ok`, `error`, `detail`;
- `lesson.title` and `lesson.steps`;
- a limited `route` subject/level/language subset;
- session and saved fields.

The `LessonStep` type includes `say`, `sequence` and `draw`. It does not type `kind`, `source`, source IDs, evidence receipts or verification status. The top-level type does not include `engine_execution` or `plan`.

### 6.2 Runtime behavior

The frontend:
- POSTs only question and selected subject to `/api/lesson`;
- stores the response object using a spread, preserving extra runtime fields but not defining or consuming them;
- renders the lesson title/steps on the board;
- uses `say`, `draw` and `sequence` for synchronized board/narration;
- does not reference `engine_execution`, `release_status`, `display_allowed`, source quote or citations in the inspected component.

The visible board does not display:
- “verified” vs “needs review”;
- whether a computation failed or was omitted;
- whether a claim is based on reviewed notes or general model knowledge;
- source citations or passage locators.

The prompt may cause the model to say that an unverified result is unverified, but this is model-generated prose and not a guaranteed, machine-enforced UI status. The frontend should receive and render a structured release/evidence summary.

## 7. Required final lesson evidence contract

The next architecture version should define an explicit lesson evidence graph.

### 7.1 Claim record
Each factual or computational claim should have:
- stable `claim_id`;
- exact text/step/sequence span;
- claim type: source_fact | computed_result | model_reasoning | pedagogical_example | assumption;
- subject/capability context where relevant;
- verification state: supported | partially_supported | needs_review | unverified | contradicted | blocked.

### 7.2 Evidence record
Each source evidence item should have:
- `evidence_id`;
- source type and stable source identifier;
- title/publisher/URI or repository identity;
- document/content digest;
- edition/publication date and retrieved timestamp;
- page/section/locator;
- quoted passage and exact text span;
- review status, reviewer and rationale where applicable;
- source quality/authority scope and conflict links.

A review decision is not a truth guarantee. The system must distinguish provenance integrity, human review, authoritative-source quality and independent factual verification.

### 7.3 Computation receipt
Each computed result should bind:
- capability ID/version and engine version;
- canonical input payload digest and typed units;
- output digest;
- schema version;
- oracle identity/version and tolerance;
- resource/admission receipt;
- validator policy version and release decision;
- assumptions and limitations.

### 7.4 Lesson-step binding
Each lesson step and sequence unit should reference zero or more claim IDs. Every claim should link to supporting evidence or computation receipt where appropriate. Unsupported explanatory bridges must be labelled as reasoning, not silently presented as source facts.

### 7.5 UI release contract
The frontend must render structured statuses, not rely on model prose:
- verified computation;
- needs-review computation;
- source-backed statement with citation;
- unverified general explanation;
- conflicting or missing evidence;
- failed/blocked calculation.

For small-screen teaching board design, keep the board clean; provenance can appear as a compact, accessible detail attached to the relevant step rather than a large permanent banner. The status must remain available when the lesson is saved and revisited.

## 8. Prioritized verification work

1. Define one typed lesson output schema that includes steps, claim references, source evidence, computation receipts and release summary.
2. Expand source-grounding validation to cover all spoken and written fields, not only `say` and `draw.content`.
3. Replace lexical-only source checks with claim-to-passage support checks; use human review or authoritative references where semantic entailment cannot be automated reliably.
4. Bind each source quote to a stable document/page digest and source record.
5. Separate RAG source evidence from deterministic computation in AI prompt context.
6. Make missing/failed deterministic execution explicit to lesson generation and final UI.
7. Add machine-readable learner-visible release status and citation UI.
8. Persist evidence/computation receipts with the lesson, not only raw lesson text.
9. Ensure the assessment-generation endpoint consumes verified lesson claims or clearly treats lesson content as generated educational material with unverified sections.
10. Add deterministic tests for provenance preservation from source store → AI prompt → normalized lesson → API response → frontend rendering → persisted session.

No tests or benchmarks were run. No source, test, dependency, database, migration, CI, merge or deployment changes were made.

## 9. Next batch

**Batch 246 — Final Architecture Contradiction and Decision Register Reconciliation.**

- Consolidate the source audits and design documents into one decision register.
- Resolve apparent conflicts between local teacher notes, shared RAG evidence, subject-engine computations and global AI knowledge.
- Map all owner decisions and their dependent implementation packages.
- Reconcile architecture documents, master plan and README references/status.
- Identify the exact first safe implementation package, while keeping implementation/merge/deployment authorization separate.
- Documentation-only; no code, tests, dependencies, database, migrations, CI, merge or deployment changes.

## 10. Source file evidence

- `src/ai_engine.py` — SHA `3a77db24a5e464266b0c238ceb90d012ef24f27c`
- `api/index.py` — SHA `c288ab37654eb93cd88c575644b135dcce62fdee`
- `app/page.tsx` — SHA `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1`
- `src/engines/source_grounded_subject_engine.py` — SHA `a6217f1daee10fbfa3767d2348fb65d12e329a9f`
- `src/engines/output_validator.py` — SHA `8801dbb55406bb51b5f92f52933346db778960a6`

No tests were executed. No application or frontend code was changed.
