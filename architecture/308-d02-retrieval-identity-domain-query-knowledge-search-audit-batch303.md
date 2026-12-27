# D-02 Retrieval Identity Audit: domain_query and knowledge_search Behavioral Equivalence — Batch 303

**Document ID:** MINDLOOM-ARCH-308  
**Research batch:** 303  
**Status:** IN_RESEARCH / DRAFT — source and test-reference audit; no alias or route change  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 226, 238, 266, 304 and 305

---

## 1. Executive result

The current subject engine declares both domain_query and knowledge_search, and both declarations bind to the same method: self._search_knowledge. Their input contract is identical (required field query), and the implementation returns the same retrieval behavior and response shape for either capability ID.

The descriptions differ:
- domain_query: answer-domain evidence retrieval for any subject question;
- knowledge_search: retrieve approved, traceable subject source passages.

But there is no distinct handler or branch in _search_knowledge based on which ID was selected. The current behavioral evidence therefore supports **same implementation / same input / same output behavior**, not two distinct retrieval algorithms.

There is a separate integration inconsistency:
- the 25-subject engine base registers both names;
- QuestionRouter's explicit _ENGINE_CONTRACTS contains domain_query for all 25 subjects but knowledge_search for only 21;
- EngineOutputValidator's allowlist contains domain_query but not knowledge_search;
- the planner/catalogue can recognize knowledge_search, but the output validator rejects it as an unknown capability;
- the only inspected direct test for knowledge_search calls ICTEngine.execute directly and does not exercise the router/planner/orchestrator/validator path.

The D-02 default (knowledge_search canonical; domain_query compatibility alias) is technically plausible and consistent with the more precise evidence-retrieval semantics, but owner approval is still required. No aliasing, ID removal or runtime change is authorized.

## 2. Source snapshot

Main branch was verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

All findings below are static source inspection only. No engine, router, planner or test module was imported or executed during this audit.

## 3. Declaration equivalence

Source: src/engines/source_grounded_subject_engine.py  
Blob SHA: a6217f1daee10fbfa3767d2348fb65d12e329a9f

The base constructor declares:

| Field | domain_query | knowledge_search |
|---|---|---|
| CapabilitySpec ID | domain_query | knowledge_search |
| Description | Answer-domain evidence retrieval for any subject question | Retrieve approved, traceable subject source passages |
| Loader | lambda: self._search_knowledge | lambda: self._search_knowledge |
| Required fields | ("query",) | ("query",) |
| Version | "1.0" | "1.0" |

There is exactly one _search_knowledge method in this class. Neither declaration passes an alias-specific mode or behavior parameter.

The 25 subject engine module set includes subject-specific engines that use the shared source-grounded base. The base constructor creates the two declarations for each engine that inherits and invokes this constructor. Prior source inventory records 25 inherited registrations of each name.

## 4. Handler behavior

Source: src/engines/source_grounded_subject_engine.py, _search_knowledge method (same blob SHA).

The method:
1. requires query to be text;
2. trims whitespace and rejects empty query;
3. caps query length at 4,096 characters;
4. tokenizes and case-folds searchable terms;
5. searches approved in-memory subject passages;
6. queries the shared persistent RAG store for the same subject;
7. combines retrieved matches;
8. builds citations from passage/document provenance and reviewer metadata;
9. returns evidence_found or no_approved_evidence with matches, citations and verification-scope warning.

The handler receives only payload; it does not receive the capability ID. Thus it cannot implement different domain_query versus knowledge_search semantics based on the selected name.

**Behavioral conclusion:** same function + same payload contract + no alias discriminator means no source evidence of distinct behavior.

This does not prove that the two descriptions should remain identical or that the owner must choose one canonical name. It establishes the current code behavior only.

## 5. Cross-layer registration and routing parity

### 5.1 Subject engine declarations

- 25 subject engines inherit the shared source-grounded retrieval declaration pattern.
- Each contributes domain_query and knowledge_search declarations.
- This is 50 declaration rows before alias consolidation, not 50 independent retrieval implementations.

### 5.2 QuestionRouter

Source: src/engines/question_router.py  
Blob SHA: 73ffaa5a51ca28481b00d205ad241b0b1187cf4b

Static count:
- 25 subject entries in _ENGINE_CONTRACTS;
- domain_query appears in all 25;
- knowledge_search appears in 21;
- the four subject entries without an explicit knowledge_search contract are mathematics, physics, chemistry and (as listed in the actual map) the map's remaining non-knowledge_search entry is not inferred; verify exact set from the source spans before any generated parity claim.

The source contract map is manually maintained. The LLM prompt tells the model to select domain_query for conceptual questions and to use domain_query when no supported calculation applies. It does not tell the model to select knowledge_search as the canonical retrieval name.

The router's 21 knowledge_search entries therefore do not create a distinct behavior. They are additional aliases for the same registered handler and are inconsistent with the 25-subject registration model.

### 5.3 EngineOutputValidator

Source: src/engines/output_validator.py  
Blob SHA: 8801dbb55406bb51b5f92f52933346db778960a6

- _SUBJECT_ENGINE_CAPABILITIES contains domain_query.
- It does not contain knowledge_search.
- Successful subject-engine results are passed to EngineOutputValidator.validate(capability, output, input_payload) by ExecutionOrchestrator.
- When capability is not in the validator allowlist, the validator returns "No validation contract exists for this capability."

Therefore a knowledge_search execution that reaches the successful-output validation path is rejected as an unknown capability, while domain_query is recognized and receives the generic bounded-structure validation path.

This is a concrete cross-layer parity gap, not a claim that every possible API request currently selects knowledge_search.

### 5.4 CapabilityCatalog and TaskPlanner

Sources:
- src/engines/capability_catalog.py, blob SHA fec7fbb5365bc224d9609f020cc9f830e32f90c7;
- src/engines/task_planner.py, blob SHA c0eaedb5f42f33ab292735fbf6defce3f5169e42.

The catalog enumerates declarations from the subject engine manifest, so both IDs appear. TaskPlanner extracts the catalog IDs and checks that a requested engine_capability is declared. It does not canonicalize domain_query to knowledge_search or vice versa.

ExecutionOrchestrator also checks the plan against the catalogue, then dispatches the selected capability through GlobalCore and validates the output. This means catalogue membership alone does not guarantee validator acceptance.

## 6. Test evidence

Inspected test files:
- tests/test_rag_knowledge_base.py — blob SHA dbffb46a792ac76e81a32c167ff6fa9030693fda;
- tests/test_subject_engine_capability_matrix.py — blob SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279;
- tests/test_question_router.py — blob SHA 758bf37f610225b7748d20e751b7f22721d224d1;
- tests/test_output_validator.py — blob SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44;
- tests/test_demand_driven_subject_engine.py — blob SHA 5679694852d8537943d21eb5cf5b99ab106ef92b.

Findings:
- tests/test_rag_knowledge_base.py contains one direct ICTEngine.execute("knowledge_search", ...) case that validates retrieval from the shared persistent RAG store.
- The inspected test file contains no domain_query call.
- The inspected router, output-validator, demand-driven engine and 25-subject capability-matrix test files contain no literal domain_query or knowledge_search references.
- No inspected test drives either retrieval name through the full QuestionRouter → TaskPlanner → ExecutionOrchestrator → EngineOutputValidator path.
- No paired equivalence test proves same inputs produce equivalent results under both IDs.
- No compatibility test asserts old domain_query callers remain supported after a proposed alias mapping.

The exact test-source scan here is limited to the five named files; this is not a claim that no other repository test mentions retrieval.

## 7. Decision options

### Option A — knowledge_search canonical; domain_query compatibility alias

- Canonical capability identity is knowledge_search.
- domain_query is accepted as a deprecated compatibility alias mapped to knowledge_search before planning/execution.
- Keep one handler, one schema, one validator policy and one test contract.
- Record the original requested ID for audit/compatibility telemetry.
- The alias must not create a second handler invocation.
- Remove domain_query only after the approved sunset/compatibility period.

Advantages:
- matches the recorded D-02 default;
- name describes the source-grounded retrieval behavior precisely;
- avoids two public IDs for one implementation.

Risks:
- existing router prompt, API callers and tests may expect domain_query;
- alias normalization must be applied consistently before planner, validator and manifest binding.

### Option B — domain_query canonical; knowledge_search compatibility alias

Advantages:
- matches the current QuestionRouter prompt and its 25-subject route table;
- may preserve more current LLM prompt behavior.

Risks:
- name is less precise for a source-grounded retrieval operation;
- current validator already knows domain_query, but 4 router subject contracts do not explicitly list knowledge_search and this does not resolve the underlying duplicated declaration.

### Option C — retain both as distinct capabilities

This is not supported by current implementation evidence. To justify it, the owner must specify:
- materially different retrieval semantics;
- separate input/output contracts;
- distinct handler behavior or explicit mode parameter;
- separate route disposition and validation policy;
- separate test and evidence requirements.

Without those changes, retaining two names as distinct capabilities would overstate the number of independent behaviors.

## 8. Recommended target if D-02 is approved

1. Preserve both IDs in the report-only inventory.
2. Add an explicit alias record: domain_query → knowledge_search.
3. Normalize aliases at the trusted server boundary before planner and validator lookup.
4. Bind the canonical ID in execution plans, receipts, output validation and persisted lesson provenance.
5. Keep original requested ID in a separate audit field.
6. Use one handler invocation; never execute both names to compare.
7. Update router contract projection so all 25 subjects expose the same canonical retrieval identity.
8. Update validator allowlist/policy from the canonical contract source.
9. Add tests for direct canonical call, legacy alias call, no double execution, unknown ID rejection, same-subject retrieval and cross-subject isolation.
10. Preserve historical declaration counts in migration/audit reports; report active behavior identities separately from alias registrations.

No step above is authorized for implementation by this research document.

## 9. Findings

- RET001 — domain_query and knowledge_search declarations use the same handler.
- RET002 — both declarations have identical required_fields and version.
- RET003 — the handler does not receive or branch on capability ID.
- RET004 — router has 25 domain_query entries but only 21 explicit knowledge_search entries.
- RET005 — output validator allowlist contains domain_query but not knowledge_search.
- RET006 — planner/catalogue recognizes declared knowledge_search but does not canonicalize aliases.
- RET007 — direct knowledge_search test does not cover integrated router/planner/orchestrator/validator path.
- RET008 — no paired behavioral-equivalence/compatibility test was found in the inspected files.

## 10. Current status

- D-02: PENDING — source behavior supports one implementation, owner choice still required.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No retrieval ID, router, validator, API, persistence, test or runtime change.

## 11. Next batch

**Batch 304 — D-04 Subject Registry and Alias Normalization Audit: Canonical IDs, Collisions and API/Router Drift.**

- Compare GlobalCore's 25 subject IDs and 19 aliases with QuestionRouter's 28 allowed values, API subject regex and persistence mapping.
- Inspect exact normalization order, collision behavior, unknown subject fallback and route/persistence consistency.
- Identify whether a versioned exact SubjectRegistry can be derived without breaking historical values.
- Documentation-only; no subject registry, alias or API change.
