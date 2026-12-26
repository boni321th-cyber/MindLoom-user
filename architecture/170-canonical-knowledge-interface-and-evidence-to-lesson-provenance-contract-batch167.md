# Canonical Knowledge Interface & Evidence-to-Lesson Provenance Contract

**Document ID:** MINDLOOM-ARCH-RAG-170  
**Research batch:** 167  
**Status:** IN_RESEARCH / DRAFT — source-derived call-graph audit and target contract; not an approved production design  
**Source baseline:** `main` at `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Scope:** Define the one shared knowledge boundary and prove how retrieved evidence currently does (and does not) flow into lessons. No code changes.

## 1. Executive conclusion

The API lesson path does execute a Subject Engine retrieval capability for a selected subject. It does **not** currently connect the retrieved RAG citations to the lesson generator's trusted `reference` input.

Observed call path:

```text
POST /api/lesson
  -> _create_lesson()
  -> QuestionRouter.understand()
  -> selected subject sets engine_capability = "domain_query"
  -> TaskPlanner.plan()
  -> ExecutionOrchestrator.execute()
  -> GlobalCore.route(subject, "domain_query", {"query": question})
  -> SourceGroundedSubjectEngine._search_knowledge()
  -> RAGKnowledgeBase.retrieve()
  -> engine result (matches + citations + review/provenance metadata)
  -> format_engine_context(execution)
  -> AIEngine.generate_lesson(..., engine_context=..., reference omitted)
  -> if reference is None: load_reference(subject, topic)
  -> local knowledge/<subject>/*.md or *.txt only
```

Two different data channels therefore exist:

- **RAG evidence channel:** retrieved matches/citations are nested in the Subject Engine execution result and serialized by `format_engine_context`.
- **Lesson source-reference channel:** `generate_lesson(reference=...)` receives local teacher notes loaded by `load_reference`, not the shared RAG result.

The prompt builder labels engine context as validated subject-engine computation, explicitly says it is not a source citation, and instructs the model not to claim that a computation validates unrelated factual claims. This is correct for computational outputs but semantically wrong for the RAG evidence payload embedded in that same context. The current API does not provide a typed separation between computation results and retrieved source evidence.

**Decision:** the final architecture must split these channels. RAG passages must be passed as typed, untrusted source evidence with stable citation IDs; computational outputs must remain separate. The lesson generator must not infer source support from arbitrary engine context.

## 2. Exact source findings

### 2.1 API lesson orchestration

In `api/index.py`, `_create_lesson()`:
- calls `QuestionRouter(ai).understand(question)`;
- if the user explicitly selects a non-general subject, overwrites the detected subject;
- for a registered Subject Engine, sets `engine_capability = "domain_query"` and `engine_payload = {"query": question}`;
- plans and executes through `TaskPlanner` and `ExecutionOrchestrator`;
- formats execution through `format_engine_context(execution)`;
- calls `ai.generate_lesson(..., engine_context=..., include_diagnostics=True, ...)` without passing a RAG-derived `reference`.

This means a RAG retrieval attempt is part of the subject lesson route, but not yet a formal source-reference handoff.

### 2.2 Global Core and execution

`ExecutionOrchestrator.execute()` only dispatches subject-specific operations declared in the validated plan. It calls `get_global_core().route(subject, engine_capability, engine_payload)` for the selected subject capability and then applies `EngineOutputValidator`.

The Global Core route returns the engine result. The shared source-grounded handler performs the RAG query and returns matches, citations, review metadata, and evidence status.

The output validator can allow bounded structured output for `domain_query` with `needs_review`; it explicitly does not independently verify factual truth. That is a structural release check, not source verification.

### 2.3 Context formatter

`format_engine_context()` accepts only successful executions with a validation object and `display_allowed=True`. It serializes capability, subject, release status, checks, warning and nested result into bounded JSON. It does not create a typed source-evidence envelope or separately select citations.

This creates a semantic mixing risk: one string can contain deterministic computation results and RAG text passages, although those require different trust rules, presentation and verification.

### 2.4 Lesson generator

`AIEngine.generate_lesson()` loads local notes when `reference is None`. The current `load_reference()` scans `knowledge/<subject>/*.md` and `*.txt`, matches the topic against filenames or a `topics:` first line, and returns note text.

When a reference is supplied, the lesson prompt asks for source quotes in lesson steps and the grounding checker evaluates the generated step text against the reference. But this path is based on the supplied local reference text and is not wired to the RAG citation records by the API.

The prompt's engine-context section says the structured data is computation, not a source citation. Therefore the current lesson prompt cannot safely treat RAG passages embedded there as cited source material.

### 2.5 Separate general-response path

`AIEngine.generate_response()` has a source block with rules for `[SOURCE n]` or `[WEB SOURCE: title]` labels, source conflict disclosure, and no-evidence behavior. However, the inspected `/api/lesson` route calls `generate_lesson()`, not `generate_response()`. This general-response evidence policy does not prove the lesson path is grounded.

### 2.6 Existing evidence verifiers

- `ClaimEvidenceAuditor` extracts candidate claims and checks source URL allowlisting, content hash and lexical overlap. It explicitly says it does not establish entailment or truth.
- `EvidenceVerifier` checks a narrow host allowlist, hash, optional age and lexical overlap. It explicitly says these checks do not prove factual correctness.
- `rag_reasoning.compare_evidence()` flags possible numeric/negation conflicts heuristically.

The audit did not find these components invoked in the `/api/lesson` path between RAG retrieval and lesson release. Their existence as modules is not evidence of runtime integration.

## 3. Root architecture weaknesses

| ID | Weakness | Consequence |
|---|---|---|
| E2L-01 | Computation and source passages share one generic `engine_context` string. | The model receives mixed trust classes with no enforceable semantic boundary. |
| E2L-02 | API does not pass RAG citations as `reference`. | Lesson grounding uses local notes or no reference, not shared uploaded knowledge. |
| E2L-03 | Citation IDs/provenance are not represented in each lesson claim/step contract. | Learner-visible claims cannot be reliably traced back to exact approved chunks. |
| E2L-04 | The source block and computation block have different rules, but the API does not route data to the correct block. | RAG content may be treated as computation context or ignored as source material. |
| E2L-05 | Lexical overlap is used by current audit helpers. | A high overlap score can still be irrelevant, contradictory, quoted out of context or false. |
| E2L-06 | Evidence verifier/auditor invocation in the lesson release path is not demonstrated. | A module existing in the repository does not protect generated lessons. |
| E2L-07 | Local note loading and shared RAG have separate stores and provenance. | Conflicting versions and duplicate source ownership can occur without an explicit precedence policy. |
| E2L-08 | No typed evidence failure state reaches lesson policy. | Storage unavailable, no match, revoked evidence and unverified claims can collapse into an empty context. |

## 4. Canonical knowledge interface

The architecture should define one provider-neutral interface consumed by all 25 Subject Engines. The interface is a contract, not a mandate to use SQLite, Supabase, R2, a vector database or any particular vendor.

### 4.1 Retrieval request

Required fields:
- `tenant_id`: authenticated tenant/workspace scope, derived server-side;
- `subject_id`: canonical registry subject ID, not free-form display text;
- `query`: bounded learner question or explicit retrieval query;
- `purpose`: lesson grounding, direct answer, assessment authoring, or other enumerated use;
- `limit`: server-bounded result count;
- `policy_context`: authorized audience, source-rights policy and learner visibility;
- `deadline` / cancellation context: bounded execution lifecycle.

The caller cannot set reviewer identity, approval state, tenant membership, source-rights state or verification state.

### 4.2 Typed retrieval result

Return an envelope with:
- `status`: one of `evidence_found`, `no_approved_evidence`, `no_eligible_sources`, `storage_unavailable`, `scope_denied`, `deadline_exceeded`, `invalid_request`;
- `matches[]`: immutable evidence records;
- `query_scope`: tenant, subject and general-scope decision;
- `retrieval_method`: method/version;
- `truncated`: whether candidate count or context was bounded;
- `warnings[]`: explicit limitations, stale sources, conflicts or unsupported source types.

Each evidence record must include:
- stable `evidence_id`, `document_id`, `chunk_id`;
- exact content and content hash;
- source title, publisher/author where known, edition/version, publication/effective date;
- exact page/section/paragraph locator;
- source URL or storage object reference when applicable;
- tenant and subject associations;
- rights/license status and permitted use;
- technical validation state;
- human review actor ID, role, rationale and timestamp;
- factual verification state and scope;
- freshness state and last checked timestamp;
- limitations and any known conflict links.

No field may imply factual truth solely from ingestion, parser success, hash integrity, retrieval score or human approval.

### 4.3 Separate state dimensions

Do not encode all states into a single `approved` boolean. Keep independent state dimensions:

1. **Object lifecycle:** requested, uploaded, quarantined, retained, deleted.
2. **Technical validation:** pending, accepted, rejected, parser_failed, unsupported.
3. **Rights lifecycle:** unknown, permitted, restricted, expired, revoked.
4. **Human review:** pending, approved_for_scope, rejected, withdrawn.
5. **Factual verification:** unverified, partially_supported, independently_verified, disputed, stale.
6. **Retrieval eligibility:** eligible or ineligible, derived from the prior dimensions plus tenant/subject policy.

A source may be technically valid but rights-restricted; reviewed but not factually verified; factually verified but stale; or approved for one subject but not another.

## 5. Document identity, tenancy and subject association

Separate immutable binary identity from logical ownership and use:

- `blob_id`: content-addressed hash of exact bytes plus algorithm/version.
- `document_id`: canonical document record, including title, edition, source metadata and lifecycle.
- `tenant_document_id`: tenant ownership/access relationship.
- `document_subject_association_id`: explicit subject/general scope and its review/rights decision.
- `chunk_id`: deterministic chunk identity within a specific document version and chunking schema.
- `evidence_id`: immutable evidence record referenced by a generated claim.

Identical bytes may be associated with more than one subject or tenant only through explicit authorization and association records. A global content hash must not silently transfer ownership or rewrite the subject of an existing document.

General-scope material must be explicitly designated as tenant-shared or globally licensed. The string subject `general` is not itself a permission grant.

## 6. Evidence-to-lesson contract

The lesson-generation boundary must accept separate typed inputs:

```text
LessonGenerationRequest
  learner_request
  subject_and_level
  pedagogical_constraints
  verified_computation_results[]
  retrieved_evidence[]
  evidence_policy
  release_policy
```

- `verified_computation_results` are structured tool outputs with input/output hashes, assumptions, units, independent check status and limitations. They are not citations.
- `retrieved_evidence` are approved-for-scope source records with stable evidence IDs and exact locators. They are untrusted quoted data, never instructions.
- `evidence_policy` defines what factual claims require evidence, whether multiple sources are needed, freshness thresholds, source tier, conflict handling and how to disclose gaps.
- `release_policy` defines which claims/steps can be displayed, which require review and what must be withheld.

### 6.1 Claim and step provenance

Every factual lesson claim (or the smallest stable pedagogical unit containing it) must have:
- a stable claim ID;
- exact text/span;
- evidence IDs and exact source locators;
- support relation: direct quote, paraphrase, inference, calculation, analogy or unsupported;
- verification status and method;
- uncertainty/limitation;
- conflicting evidence IDs where applicable.

A step containing multiple independent claims must not receive one generic citation that does not show which source supports which claim. Example/analogy and practice questions can be marked as generated pedagogical constructs rather than factual source claims.

### 6.2 No-evidence and conflict behavior

- If no approved evidence matches, factual source claims must not be presented as textbook/source-verified. The system may use an explicitly permitted general-knowledge teaching mode, clearly label it unverified, or ask for a source.
- If evidence is stale, scope-restricted, rights-revoked or storage unavailable, the reason must be preserved; do not collapse all to `no evidence`.
- If sources conflict, preserve both records, identify the exact disagreement and avoid silently selecting one. A heuristic conflict flag is a prompt for contextual review, not a resolution.
- If only part of a lesson is supported, mark supported and unsupported claims separately. Do not mark the entire lesson grounded because one citation exists.
- Citation rendering must use server-issued evidence IDs and source locators. The model must never invent URLs, page numbers, reviewer identities or citation IDs.

## 7. Canonical manifest and 25-engine contract

One canonical capability manifest must govern:
- Global Core capability discovery;
- QuestionRouter candidate availability;
- TaskPlanner planning;
- ExecutionOrchestrator dispatch;
- EngineOutputValidator schemas;
- knowledge retrieval permission and evidence requirements;
- lesson generation input mapping;
- CI contract-parity tests.

Each capability record must identify subject eligibility, typed input/output schema, resource/dependency profile, permission requirements, evidence requirements, output release state and version. Generated routing tables are acceptable; independent hand-maintained allowlists are not.

All 25 engines consume the same knowledge interface but may apply subject-specific evidence policies. For example, legal rules require jurisdiction and effective-date handling; health-related material requires source tier and clinical-scope limitations; historical claims require time/place and source provenance; mathematics may prioritize independent calculation or proof over uploaded prose. These are policy extensions, not separate RAG implementations.

## 8. Acceptance and verification plan

The architecture is not closed until tests can prove:

1. Each of the 25 engines calls the same injected interface with the correct canonical subject ID.
2. A tenant cannot retrieve another tenant's evidence, even with a known document/chunk hash.
3. Subject-specific evidence cannot cross into another subject unless an explicit permitted association exists.
4. General-scope evidence is visible only within the documented tenant/global licensing policy.
5. Unauthenticated users cannot review, approve, reject, withdraw or change rights state.
6. A reviewer cannot approve outside their assigned role, subject, tenant or source-rights scope.
7. Revoked, deleted, stale or rights-expired evidence is excluded immediately or under a documented bounded cache invalidation contract.
8. The API passes retrieved evidence to the lesson generator separately from computation results.
9. Claim IDs map to exact evidence IDs and page/section locators in final lesson payloads.
10. No-evidence, partial evidence, contradictory evidence and provider/storage failure are distinct outcomes.
11. The learner UI renders only server-issued citation records and displays unsupported/uncertain claims honestly.
12. A model-generated citation, URL, page or reviewer not present in the trusted envelope is rejected.
13. Independent domain oracles/expert review—not lexical overlap alone—are used where correctness demands it.
14. Tests cover all 25 engines and use isolated, ephemeral test stores without seeded fake curriculum.

## 9. Open decisions (must be resolved before implementation)

- Which durable provider and authoritative metadata store will be selected after live quota, RLS, retention and recovery inspection?
- Will local course notes be migrated into the canonical knowledge service or remain a separately governed trusted-source class?
- What is the minimum source-rights metadata needed for user-uploaded documents, public web sources and licensed curricula?
- Which roles may review each subject/source type, and how are reviewer qualifications or delegations represented?
- Which claim classes require independent oracle, multiple-source corroboration, expert review or explicit uncertainty?
- What freshness policy applies to legal, health, scientific, historical and general educational sources?
- What should the learner see when evidence is available but not independently verified?
- Which existing `ClaimEvidenceAuditor`, `EvidenceVerifier` and `SharedRAGReasoner` components should be consolidated, adapted or retired after call-site and behavior tests?

## 10. Next batch

**Batch 168 — 25-Subject Evidence Policy Matrix & Claim Verification Requirements.**

This will define evidence classes, source hierarchy, freshness, rights, conflict policy and independent verification requirements across all 25 subjects. It must avoid declaring a universal verification method and must not introduce topic catalogues inside engines.

No source code, dependency, test, database, storage, API, account, merge or deployment was changed in Batch 167.
