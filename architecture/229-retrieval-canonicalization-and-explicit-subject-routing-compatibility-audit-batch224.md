# Retrieval Canonicalization & Explicit-Subject Routing Compatibility Audit

**Document ID:** MINDLOOM-ARCH-RETRIEVAL-229  
**Research batch:** 224  
**Status:** IN_RESEARCH / DRAFT — source-callsite audit and compatibility proposal only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 118, 123, 127, 135, 226, 227, 228  
**Scope:** inherited domain_query/knowledge_search declarations, retrieval handler, router contracts, planner/orchestrator/validator, API explicit-subject override and compatibility tests.

## 1. Executive decision

The source confirms that domain_query and knowledge_search are not two different operations. All 25 subject engines inherit both CapabilitySpec declarations from SourceGroundedSubjectEngine, and both declarations load the exact same _search_knowledge handler. The handler searches approved in-memory passages and the shared RAGKnowledgeBase; it does not itself generate a lesson or answer.

**Recommendation remains: knowledge_search should be the canonical retrieval capability; domain_query should become a deprecated compatibility alias**, unless the owner chooses to implement genuinely different domain-query semantics. This recommendation is not approved yet.

The second critical issue remains: explicit subject selection in api/index.py unconditionally overwrites any direct subject capability with domain_query. That means a valid model-proposed same-subject calculator is lost when the learner has selected a subject in the UI. The safe policy is: explicit subject constrains ownership; it must not force retrieval or erase a valid same-subject capability.

No source change is authorized by this audit.

## 2. Source-verified retrieval implementation

### 2.1 Inherited declaration

src/engines/source_grounded_subject_engine.py declares:
- domain_query, required field query, loader self._search_knowledge;
- knowledge_search, required field query, loader self._search_knowledge.

Both declarations have version 1.0 and the same required-field shape. They are separate names for one handler and one behavior.

All 25 dedicated subject engine classes inspected inherit SourceGroundedSubjectEngine. This means the inherited pair exists in all 25 subject manifests.

### 2.2 Handler semantics

_search_knowledge:
- accepts a text query only;
- strips and rejects empty queries;
- caps query length at 4096 characters;
- tokenizes query and in-memory approved passages;
- ignores passages that are not explicitly approved;
- scores in-memory passages by token overlap;
- calls RAGKnowledgeBase.retrieve(query, self.subject_id, limit=20);
- combines shared RAG matches with in-memory matches;
- constructs citation records from retrieved source metadata, including title/filename/locator/document digest/reviewer/review timestamp;
- does not call an AI provider and does not produce the final lesson.

The final AI lesson is generated separately by AIEngine. The retrieval capability is therefore more accurately named knowledge_search than domain_query.

### 2.3 Failure behavior

The handler catches shared-store errors and returns status shared_store_error with the exception type, rather than throwing the exception through the caller. This is useful for availability but must remain distinguishable from a successful empty search. The downstream lesson-generation path must not interpret:
- no approved passages;
- shared store unavailable;
- shared store error;
- successful retrieval with zero matches
as equivalent evidence states.

The exact fallback/claim-release policy is addressed in Documents 211, 212 and 224. This batch focuses on identity and route compatibility.

## 3. Exact registration and behavior counts

All 25 engines inherit two retrieval names:
- 25 domain_query registrations;
- 25 knowledge_search registrations.

The 58 subject-specific deterministic capabilities are separate.
The shared EngineRegistry contains 3 callable shared tools.

Therefore:
- raw source registrations = 50 inherited retrieval declarations + 58 subject-specific declarations + 3 shared callables = 111;
- if the 25 pairs are confirmed as aliases, active behavior identities = 25 canonical retrieval behaviors + 58 subject-specific behaviors + 3 shared behaviors = 86;
- 25 legacy alias names remain resolvable for compatibility.

Preserve both counts:
- 111 = historical/raw registration IDs;
- 86 = proposed normalized behavior identities under the knowledge_search canonicalization decision.

Do not claim 86 is already the active runtime catalog. The current catalog still serializes all 111 registrations as separate rows.

## 4. Router compatibility audit

QuestionRouter._ENGINE_CONTRACTS contains:
- domain_query for all 25 subjects;
- knowledge_search for 22 subjects (missing from mathematics, physics and chemistry);
- 22 subject-specific custom capability contracts.

The prompt text instructs the model to choose domain_query for conceptual questions and copy the complete original question into query. It does not instruct the model to choose knowledge_search. Therefore the 22 knowledge_search entries are currently redundant and not the primary model route.

The 22 custom capability contracts are only a subset of 58 domain-specific declarations. The remaining 36 custom capabilities are not explicit LLM router choices. This is a separate routeability gap; retrieval alias normalization must not hide or inflate custom capability coverage.

The router only normalizes math and geo to canonical subjects in its post-processing path. GlobalCore has 19 aliases. Other aliases may be accepted by GlobalCore/catalog but are not all accepted by QuestionRouter. A single SubjectRegistry must eventually own aliases.

## 5. Validator compatibility audit

EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES includes domain_query but does not include knowledge_search.

Consequences:
- direct GlobalCore execution can run knowledge_search because the base engine declares it;
- a knowledge_search result sent to the current validator is rejected as an unknown/unapproved subject capability;
- the current QuestionRouter prompt chooses domain_query, which is in the validator allowlist, so the normal route avoids this particular mismatch;
- the 22 knowledge_search router entries are not end-to-end safe under the current validator;
- the 25 direct knowledge_search declarations are not proof of learner-facing routeability.

If knowledge_search becomes canonical, the validator must receive the canonical qualified CapabilityRef and use the generated validation profile. It must not simply add a bare string to the old allowlist.

## 6. Planner/orchestrator identity limitations

TaskPlanner:
- reads the per-subject capability catalogue;
- derives declared capability names by splitting the scoped ID at the first colon;
- accepts the route's bare engine_capability name;
- adds the capability name to the plan;
- binds the plan to the current manifest hash.

ExecutionOrchestrator:
- checks subject, question and manifest hash;
- compares planned bare capability names with the route-derived expected set;
- calls GlobalCore.route(subject, engine_capability, payload);
- calls EngineOutputValidator.validate(engine_capability, result, payload) with the bare name.

This is not yet canonical identity end-to-end. Subject scope is inferred from the route rather than carried in a typed CapabilityRef into validator/release. A future canonical resolver must normalize aliases before planning and preserve both requested alias and canonical identity in the execution receipt.

## 7. Explicit subject selection: exact current behavior

api/index.py _create_lesson:
1. runs QuestionRouter.understand(question);
2. reads the learner's selected subject;
3. if selected subject is not general, overwrites route.subject with selected subject;
4. if selected subject exists in GlobalCore.subjects, forcibly sets engine_capability=domain_query and engine_payload={query: original question};
5. otherwise clears the engine capability/payload.

This behavior erases a valid direct capability even if it belongs to the selected subject and all required values were grounded in the original question.

Example:
- Learner selects Physics.
- Question: "A body starts at 4 m/s, accelerates at 2 m/s² for 3 seconds. Find final velocity."
- Router proposes physics:linear_kinematics with explicit fields.
- API replaces it with physics:domain_query.
- The deterministic calculation is not executed through that request.

This is a route correctness issue, not a UI preference issue. It also means subject dropdown selection can reduce deterministic capability reachability.

## 8. Recommended compatibility policy

### 8.1 Canonical retrieval identity

Proposed canonical reference:
- canonical ID: subject:<subject_id>:knowledge_search (or the established subject:<subject_id>/<capability_id> syntax chosen in Document 226);
- legacy alias: subject:<subject_id>:domain_query;
- alias_of points to the canonical knowledge_search reference;
- one handler binding;
- one input/output schema;
- one validator profile;
- one test coverage identity.

Do not expose both names as two executable behaviors in the generated CCM.

### 8.2 Runtime compatibility window

Before canonicalization:
- preserve current domain_query route behavior;
- preserve existing domain_query and knowledge_search direct engine calls;
- add characterization tests that compare outputs from both names using the same fixture and isolated store;
- ensure retrieval is invoked exactly once per request.

During transition:
- resolver maps domain_query to knowledge_search before plan creation;
- execution receipt stores requested_capability_id=domain_query and canonical_capability_id=knowledge_search;
- legacy response projection can continue to show domain_query for old clients if required;
- no duplicate handler execution;
- manifest/plan digest includes alias-map version;
- unknown or conflicting aliases fail closed.

After migration:
- router prompts use canonical knowledge_search;
- generated validator policy handles canonical qualified ID;
- domain_query remains a compatibility alias until an explicitly versioned sunset;
- only one behavior identity appears in active capability counts.

### 8.3 Explicit subject policy

When a learner selects a non-general subject:
1. Canonicalize selected subject through one SubjectRegistry.
2. Treat selected subject as authoritative scope.
3. If router proposes a capability owned by that subject, validate its canonical ID and payload against the contract and preserve it.
4. If router proposes a capability owned by a different subject, reject the capability; do not silently execute it under the selected subject.
5. If no direct capability is proposed, use canonical knowledge_search for the selected subject with the complete original question.
6. If required fields are missing or ambiguous, ask one clarification; do not replace missing fields with inferred values.
7. If no matching retrieval capability is admitted, generate an explicitly AI-only lesson with no unsupported source-backed/verified claim.

Explicit subject selection must constrain, not manufacture, capability authorization.

## 9. Compatibility test matrix

| Scenario | Expected behavior |
|---|---|
| domain_query direct call | Works during compatibility window; canonical receipt identifies knowledge_search |
| knowledge_search direct call | Works; same handler and output semantics |
| both aliases in one plan | Reject duplicate behavior execution; normalize to one canonical action |
| 25 subject manifests | Each has one canonical retrieval identity plus alias metadata |
| mathematics/physics/chemistry router | Canonical knowledge_search available after resolver generation |
| all other 22 router contracts | Alias duplicates collapse to one canonical retrieval identity |
| validator receives legacy alias | Normalize to canonical reference or reject with explicit legacy mapping error; never unknown generic pass |
| unknown subject alias | Reject or canonicalize only through exact approved alias table |
| explicit Physics + valid linear_kinematics | Preserve physics capability and grounded payload |
| explicit Physics + Mathematics capability | Reject mismatched owner; ask clarification or safe subject-scoped retrieval |
| explicit Physics + no direct capability | Use physics knowledge_search, not a different subject |
| explicit general | Preserve current general AI behavior |
| missing numeric field | Ask clarification; no fabricated default |
| retrieval store unavailable | Preserve unavailable state; do not claim source-backed evidence |
| zero matches | Distinguish no approved evidence from retrieval failure |
| old client expects domain_query | Compatibility projection remains stable until sunset |
| one request | Exactly one retrieval handler call; no alias double execution |

## 10. Minimal staged change sequence (future implementation only)

PR0 — characterization and report-only:
- add deterministic route-policy tests using FakeAI/TestClient;
- record current explicit-subject override behavior;
- produce alias/callsite inventory;
- no runtime behavior changes.

PR1 — canonical resolver and alias metadata:
- add one SubjectRegistry/capability resolver using owner-approved alias rules;
- expose report-only canonical IDs and alias mapping;
- do not switch API routing.

PR2 — shadow route comparison:
- compare legacy and proposed subject/capability decisions;
- compare canonical payload and clarification outcomes;
- do not execute handlers twice;
- collect privacy-safe mismatch categories.

PR3 — retrieval alias canary:
- normalize domain_query to knowledge_search;
- update router/validator/orchestrator using generated CCM;
- preserve legacy response projection;
- one handler execution only;
- per-capability kill switch and rollback.

PR4 — explicit-subject behavior:
- preserve valid same-subject capability;
- reject cross-subject ownership;
- fallback to canonical knowledge_search only when no valid direct capability exists;
- monitor lost-calculation, wrong-subject and clarification rates.

PR5 — retire duplicate declarations:
- remove duplicate executable registration only after all 25 manifests, tests, API and legacy consumers are compatible;
- retain alias mapping and sunset version.

## 11. Owner decisions still pending

- Confirm knowledge_search canonical and domain_query alias, or define genuinely distinct semantics with separate handler/schema/tests.
- Confirm exact canonical CapabilityRef syntax from Document 226.
- Confirm whether explicit subject selection should preserve a same-subject model-proposed capability when grounded (recommended yes).
- Confirm behavior for cross-subject model proposal under explicit selection (recommended reject capability and use safe subject-scoped clarification/retrieval).
- Confirm legacy API response projection/sunset window.
- Confirm whether domain_query alias remains indefinitely or has a versioned sunset.

No approval is inferred from this research request.

## 12. Evidence limits and status

- Source call-site audit completed for all 25 engine class declarations, SourceGroundedSubjectEngine, router, catalog, planner, orchestrator, validator, GlobalCore, API and focused tests.
- Existing tests cover direct engine alias calls and manifest presence; no focused API test in tests/test_vercel_api.py covers selected-subject direct-capability preservation.
- No live request was executed.
- No tests were run in this batch.
- No source, test, dependency, API, database, migration, merge or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 225 — resolve owner-decision dependencies into a report-only source inventory/compatibility evidence plan; verify the branch's actual diff against main and identify any documentation-only corrections that can be safely retained without merging. No implementation branch until owner approval.
