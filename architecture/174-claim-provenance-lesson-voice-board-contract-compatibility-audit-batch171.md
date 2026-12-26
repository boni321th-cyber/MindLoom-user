# Claim Provenance Compatibility & Lesson/Voice/Board Contract Impact Audit

**Document ID:** MINDLOOM-ARCH-VERIFY-174  
**Research batch:** 171  
**Status:** IN_RESEARCH / DRAFT — source-level compatibility audit; no implementation  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent documents:** 169–173; lesson/voice contracts and registry documents 05, 21, 147–152  
**Scope:** Trace exact compatibility boundaries for claim IDs, evidence links, oracle/release metadata and learner-visible provenance across lesson JSON, API, persistence, board rendering, voice timing, step navigation and assessment reuse.

## 1. Executive finding

The current lesson and voice contracts are intentionally compact and strongly typed, but they do not carry claim-level provenance.

The current pipeline has these boundaries:

1. AIEngine normalizes generated lesson content into a fixed title + steps structure.
2. Each step contains say, draw and sequence; sequence units contain write, pronounce and explain. Optional kind/source metadata is retained, but arbitrary extra fields are not.
3. The API calls generate_lesson without passing shared RAG matches/citations as its reference argument; engine_context is a separate computation-labelled string.
4. Authenticated persistence stores only the lesson object in learning_sessions.lesson_content.
5. The frontend types and renders lesson steps/sequence/draw; it does not define claim IDs, evidence links or source-citation components.
6. Voice synthesis receives one concatenated narration string and returns word boundaries with offsets into that string. Those offsets synchronize speech and board writing; they are not claim IDs or evidence provenance.

**Architecture decision:** preserve the existing lesson v1 content shape and add a versioned, normalized provenance sidecar. Generate claim IDs server-side after lesson normalization; never ask the language model to mint trusted IDs or verification states. Keep evidence content and oracle execution records outside the 256 KiB lesson_content JSONB column.

## 2. Exact source-derived contract

### 2.1 Lesson generation and normalization

The lesson prompt requires:
- each step to contain one say, one draw object and one sequence array;
- each sequence item to contain exactly write, pronounce and explain;
- joining write values to reproduce draw.content after whitespace normalization;
- optional kind and source fields for local-reference grounding.

The AIEngine normalizer reconstructs each step from accepted fields and returns only title and steps. It does not preserve arbitrary model-supplied claim IDs, evidence IDs, citations, oracle results or release decisions. This is a useful trust boundary: untrusted model output cannot authoritatively set verification metadata.

The existing normalizer also enforces step/sequence limits and validates the board-writing sequence. Claim annotations must therefore be attached after normalization, not inserted into the model's JSON and assumed to survive.

### 2.2 API orchestration and evidence handoff

The audited POST /api/lesson path:
- routes and executes the selected Subject Engine;
- serializes execution into engine_context;
- calls AIEngine.generate_lesson without a RAG-derived reference argument;
- returns route, plan, engine_execution and lesson;
- persists only lesson into learning_sessions.lesson_content for authenticated learners.

The API does not persist the retrieved source/citation manifest alongside lesson_content, nor a lesson revision/claim mapping. Guest lessons are not persisted.

The engine_context prompt labels the context as computation, not source citation. It must not be repurposed as a trusted source channel. The evidence manifest needs its own typed API field and generator input.

### 2.3 Persistence boundary

The existing migration constrains lesson_content to a JSON object no larger than 262,144 bytes (256 KiB). The API currently saves the lesson object, not the full route, plan, engine execution, retrieved chunk text or diagnostics.

Embedding full source passages, claim evidence links, oracle runs and repeated citations into this one JSONB object would:
- inflate the payload and risk violating the existing limit;
- duplicate canonical evidence data;
- make source revocation and reverse invalidation difficult;
- mix learner-facing lesson content with internal verification/audit data.

**Decision:** keep lesson_content as the compact learner-visible lesson v1 payload. Persist claim instances, evidence links, verification runs and release receipts in normalized sidecar tables from Batch 170. The lesson row may later receive a small revision/provenance reference only after a migration and compatibility review.

### 2.4 Frontend contract and board

The current TypeScript LessonStep shape exposes say, optional sequence of write/pronounce/explain and draw. It does not expose a stable step ID, claim ID, evidence ID, citation relation, verification status or release receipt.

The board renders draw content and sequence write units. The current “I didn’t understand this part” action anchors to the active write unit and spoken segment, not to a claim/evidence ID. This is a useful interaction anchor but not a source citation.

The frontend should remain backwards-compatible:
- existing lesson fields remain renderable when provenance metadata is absent;
- new metadata is an optional, versioned sidecar keyed by lesson revision and stable step/span IDs;
- unknown or malformed provenance metadata is ignored for display, never interpreted as approval;
- the board must not show “verified” from a raw string supplied by the model.

### 2.5 Voice timeline and offset semantics

The frontend builds one narration timeline from:
- the step introduction in say;
- each sequence unit's pronounce and explain text.

The voice API accepts narration text and language, then returns word boundaries with start/end times and source_start/source_end offsets. The API converts Python Unicode code-point offsets to browser UTF-16 code-unit offsets. The frontend maps those offsets back to timeline segments and progressively reveals the board's write units.

These offsets answer “which text was spoken at this time?” They do not answer:
- which factual claim does this word support;
- which source span supports that claim;
- whether the source is current or rights-cleared;
- whether the claim passed an independent oracle.

**Compatibility rule:** claim spans and voice word boundaries must use an explicit coordinate system and text digest. Canonical server-side offsets should be tied to an immutable field text hash and declared Unicode indexing convention. If browser offsets are needed, transport an explicit UTF-16 mapping; never compare Python code-point offsets directly to JavaScript string offsets.

## 3. Claim-span anchor model

A lesson claim may appear in more than one pedagogical representation. Do not assume one claim equals one step or one voice segment.

### 3.1 Stable anchors

A claim span should identify:
- lesson_id and immutable lesson_revision_id;
- stable step_id, not only array index;
- field path: say, draw.content, sequence[n].write, sequence[n].pronounce or sequence[n].explain;
- start/end offsets with declared coordinate convention;
- exact field text digest and claim text digest;
- claim version and claim type.

The lesson step array index is only a display order. If steps are reordered or edited, the claim ID must not silently point to different text. A new revision produces new span anchors and re-evaluated release decisions.

### 3.2 Multiple representations

| Representation | Learner purpose | Claim annotation requirement |
|---|---|---|
| say | Teacher's step-level explanation | Claim spans anchor to exact spoken text |
| draw.content | Board's compact text/formula | Claim spans anchor to exact board text; formula semantics may need a typed representation |
| sequence.write | Progressive board writing | Link to the relevant board claim or notation span |
| sequence.pronounce | Spoken rendering of a board unit | Link to the same concept/claim without treating pronunciation as a separate factual source |
| sequence.explain | Why/meaning of a written unit | May contain additional claims and needs its own span IDs |
| voice word boundaries | Timing overlay | Maps to text offsets only; references claim spans indirectly through text digest and field mapping |

A single factual claim can be linked to multiple display spans. A single sentence can contain multiple atomic claims. Both cases require a many-to-many mapping, not a single citation field on the step.

### 3.3 No source text in voice output

Do not inject citations, URLs, reviewer names, oracle IDs or internal verification messages into say/pronounce/explain merely to make them audible. Keep spoken pedagogy natural. Citation display and verification explanation are separate UI affordances, with optional spoken disclosure only when the pedagogy or risk policy requires it.

## 4. Recommended backward-compatible API envelope

This is a target contract, not an existing API response.

- Keep existing lesson.title and lesson.steps unchanged.
- Add an optional top-level lesson_revision object containing stable revision ID and contract version.
- Add an optional top-level claim_provenance manifest containing claim IDs, exact span anchors, evidence-link references, verification state dimensions and release receipt IDs.
- Do not put full evidence text or raw oracle payloads in the learner response; provide authorized source metadata and bounded citation locators.
- Persist normalized sidecar records server-side for authenticated lessons. Guest lessons may return a short-lived provenance manifest only if access, privacy and retention policy permit; otherwise return the lesson without persisted claim history.
- A client that does not understand claim_provenance continues to render lesson v1.
- The server remains authoritative for release decisions. The client can display them but cannot change them.

Suggested response structure:

    {
      "ok": true,
      "lesson_revision": {
        "id": "server-issued opaque revision ID",
        "contract_version": "lesson-v1+claim-provenance-v1"
      },
      "lesson": {
        "title": "...",
        "steps": ["existing lesson-v1 shape"]
      },
      "claim_provenance": {
        "manifest_version": 1,
        "claims": ["server-issued claim/span/evidence references"]
      }
    }

The example is illustrative only. IDs and records must be created by the server and backed by the registry; no literal sample identifiers or seeded facts are required.

## 5. Data size, storage and response budgets

The 256 KiB constraint applies to the existing lesson_content JSONB object. Do not raise it automatically to accommodate provenance.

Required budget policy:
1. Keep lesson v1 payload under the existing limit and measure actual UTF-8/JSONB storage size before persistence.
2. Store claim instances and evidence links relationally; store long evidence text in canonical evidence/object storage, not duplicated per lesson.
3. Keep the learner API manifest compact: opaque IDs, short labels, locators, bounded status/reason codes and source display metadata only.
4. Do not include raw oracle input/output dumps, full dependency trees, reviewer private details, internal prompts or model traces in the learner response.
5. Bound maximum claims per lesson, spans per claim, evidence links per claim and total citation metadata. These limits require real lesson benchmarks in Bangla/English and math-heavy lessons before selection.
6. If persistence fails due to size, fail with a safe stage error or save a compact lesson only under an explicit policy; never silently truncate claim text, citations or evidence relations.

No maximum claim count or citation count is approved in this batch; they must be derived from real generated lessons and adversarial size tests.

## 6. Source and verification display contract

The learner-facing UI should distinguish:
- source citation available;
- source supports only part of the statement;
- claim checked by a named method/oracle;
- claim requires review;
- sources disagree;
- source is stale/revoked;
- no approved evidence available.

Do not expose internal class letters A–E as user-facing trust grades. Do not display “verified” without the scope, method and limitations. A citation click should resolve to the exact permitted source locator, not a raw storage path or private signed URL.

The UI should show the smallest useful explanation: source title, page/section, publication/version date where applicable, and a short status label. The full audit record remains in the server-side registry.

## 7. Existing test coverage and gaps

| Existing test area | What it covers | Missing for claim provenance |
|---|---|---|
| test_teaching_sequence_contract.py | Exact write/pronounce/explain fields and board-text reproduction | Stable claim/span IDs and evidence-link preservation |
| test_voice_alignment.py | Word-boundary mapping, UTF-16 offsets, unmatched words | Claim-to-word-to-source mapping and edited text invalidation |
| test_writing_voice_integration.py | Legacy written/voice integration and failure isolation | New lesson-v1 + provenance sidecar compatibility |
| app/tests/e2e/lesson-playback.spec.ts | Browser lesson playback behavior | Citation/claim anchors through board, captions, step navigation and mobile |
| test_output_validator.py | Bounded output structure and limited deterministic recomputation | Claim release receipts and source-evidence verification |
| API/session tests | Lesson generation and persistence behavior | 256 KiB + sidecar atomicity, revision identity and evidence manifest access |

Required future tests:
- existing v1 lesson JSON renders unchanged with no provenance metadata;
- unknown metadata version is safely ignored or rejected by the API contract;
- normalization cannot preserve model-invented claim IDs or verified statuses;
- server-generated claim IDs are stable only within exact revision/text hash;
- every span offset resolves to the exact field text and hash;
- Python code-point ↔ browser UTF-16 mapping is tested with Bangla, combining marks, emoji and mixed scripts;
- voice timing boundaries map to narration offsets, then to the correct claim spans without being treated as evidence;
- board write units and draw.content preserve their claim anchors after progressive rendering;
- editing/reordering a step invalidates stale anchors and release receipts;
- source revocation invalidates future claim display while preserving historical audit;
- lesson_content stays within 256 KiB without silently dropping content or metadata;
- assessment generation reading lesson_content remains compatible with v1 and ignores internal provenance sidecars unless explicitly authorized.

## 8. Implementation dependency order

1. Freeze the lesson-v1 contract and create a machine-readable schema from the actual normalizer.
2. Define stable lesson revision and step identity without changing existing visible content.
3. Implement server-side claim extraction/annotation as proposal-only; measure precision/recall across Bangla, English, equations, tables and diagrams.
4. Persist claim instances/evidence links using Batch 170's relational extension and the existing registry.
5. Implement typed evidence handoff to generate_lesson; do not put RAG evidence into computation-labelled engine_context.
6. Add claim-level verification and release receipts; do not allow frontend or model to set status.
7. Add optional claim_provenance API field and accessible citation UI; preserve clients without it.
8. Add voice/board offset mapping only after stable text hashes and Unicode offset conventions are proven.
9. Run size, compatibility, accessibility, security and end-to-end tests before enabling the feature.

No code or schema migration is authorized by this sequence.

## 9. Open decisions

| Decision | Status | Required evidence |
|---|---|---|
| Claim extraction strategy | OPEN | Bangla/English benchmark including formula/table/diagram content; measured false splits and missed claims |
| Step identity strategy | OPEN | Stable generated UUID vs deterministic revision-local identity; reorder/edit semantics |
| Offset coordinate convention | OPEN | Cross-language UTF-16/code-point/grapheme tests and normalization policy |
| Guest provenance lifetime | OPEN | Privacy, abuse, source-rights and retention requirements |
| Citation UI and screen-reader behavior | OPEN | Accessible interaction and mobile board tests |
| Lesson metadata size budgets | OPEN | Real worst-case lesson samples and adversarial payload measurements |
| Assessment use of claim provenance | OPEN | Explicit policy and authorized retrieval path |

## 10. Final status

**IN_RESEARCH / DRAFT.** The existing lesson, board and voice path can remain backward-compatible if claim provenance is stored as a server-owned sidecar keyed to immutable lesson revisions and exact text spans. Voice word timings are alignment metadata, not source evidence. The 256 KiB lesson_content constraint is a reason to normalize provenance, not raise the JSONB limit by default.

No code, SQL, dependency, test, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 172 — claim extraction quality benchmark and span-identity failure analysis across Bangla/English prose, equations, tables, diagrams and board/voice segments. The benchmark must use real representative lesson outputs and independently adjudicated labels; no fabricated fixtures may be presented as accuracy evidence.
