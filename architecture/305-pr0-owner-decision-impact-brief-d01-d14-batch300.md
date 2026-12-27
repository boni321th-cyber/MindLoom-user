# PR0 Owner Decision Impact Brief: D-01–D-14 Dependencies, Trade-offs and Evidence Gaps — Batch 300

**Document ID:** MINDLOOM-ARCH-305  
**Research batch:** 300  
**Status:** SUPPLEMENTARY RESEARCH / DRAFT — decision support only; no owner choice recorded  
**Parent:** Documents 238, 266 and 304  
**Application baseline:** historical main SHA 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; refresh required before implementation

---

## 1. Purpose and decision boundary

Batch 299 consolidated the PR0 research tranche. This supplementary brief makes the 14 pending architecture decisions easier to evaluate by stating:
- the decision in plain language;
- the recommended default already recorded in the canonical approval file;
- what evidence supports the default;
- the main trade-off and cost of alternatives;
- dependencies and what cannot safely proceed while pending.

This document is not a ballot, does not record approval, and does not replace Document 238. No "allow", "next", or research continuation instruction is interpreted as approval of any D-01–D-14 choice.

## 2. Decision-by-decision impact analysis

### D-01 — Canonical capability schema source

**Question:** Where is the single editable definition of each capability's identity, input/output contract and constraints?

**Recorded default:** CapabilitySpec plus referenced Pydantic v2 input/output models.

**Why:** One typed source can generate or validate JSON Schema, OpenAPI projections, router contracts, validator policy and TypeScript types. Separate manually edited representations create drift.

**Required evidence:** field inventory for all 58 declarations; model coverage; unit/constraint representation; compatibility proof for generated JSON Schema and OpenAPI; schema evolution policy.

**Trade-off:** Pydantic ties the source contract to the Python application ecosystem. Separate JSON Schema files are more language-neutral but require explicit code generation/validation and ownership rules.

**Blocked until decided:** PR1 canonical contract, PR4 generated routing/validator parity.

### D-02 — Retrieval identity

**Question:** Are knowledge_search and domain_query one capability identity or separate behaviors?

**Recorded default:** knowledge_search canonical; domain_query compatibility alias to the same behavior.

**Why:** Existing source review identified overlapping retrieval concepts. One canonical identity simplifies routing, evidence handling and tests while preserving old callers through an alias.

**Required evidence:** compare actual handlers, input/output semantics, citation/evidence requirements, caller inventory and regression tests.

**Trade-off:** Keeping separate IDs is justified only if there is a meaningful behavioral/schema distinction. Collapsing them without proving equivalence could erase a real semantic difference.

**Blocked until decided:** canonical capability identity, compatibility mapping and retrieval-specific routing policy.

### D-03 — Capability identity grammar

**Question:** How are subject capabilities distinguished from global shared tools in every layer?

**Recorded default:** subject-qualified subject:<subject_id>:<capability_id> and shared:shared:<capability_id>, with final syntax governed by Document 226.

**Why:** Bare names can collide across 25 subjects and shared tools; qualified identities support parity, persistence and audit.

**Required evidence:** exact grammar in Document 226; collision scan across 58 declarations and 3 shared tools; migration/compatibility map for current IDs in Python/API/tests/TypeScript/persistence.

**Trade-off:** Bare IDs are shorter but every consumer must carry an explicit, validated owner context. Mixed grammars are not acceptable.

**Blocked until decided:** report semantic IDs, registry contracts and future persistence/API compatibility.

### D-04 — Subject normalization

**Question:** How does the system map user/API input to one of the 25 canonical subject identities?

**Recorded default:** versioned exact SubjectRegistry and exact aliases; no fuzzy matching.

**Why:** A versioned registry prevents inconsistent normalization between GlobalCore, router, API, database and frontend. Fuzzy matching can silently select the wrong subject.

**Required evidence:** complete 25-subject registry; all existing aliases; collisions; case/whitespace/locale test vectors; persisted historical subject values.

**Trade-off:** Locale-specific aliases can improve usability but must be explicit, versioned and collision-tested.

**Blocked until decided:** PR1 registry and PR3 taxonomy/database compatibility.

### D-05 — Schema dialects

**Question:** Which schema standards govern capability contracts and HTTP API projections?

**Recorded default:** JSON Schema Draft 2020-12 for standalone capability schemas; OpenAPI 3.1.2 for HTTP API.

**Why:** OpenAPI 3.1 aligns its Schema Object with JSON Schema 2020-12; the split gives clear ownership for standalone capability contracts versus HTTP API description.

**Required evidence:** actual Pydantic output compatibility; validator support for required keywords; format assertion policy; OpenAPI toolchain compatibility; TypeScript generation tests.

**Trade-off:** Other dialects may be necessary for framework constraints, but require explicit compatibility proof and must not silently down-convert semantics.

**Blocked until decided:** schema generation and cross-language validation.

### D-06 — Canonical digest

**Question:** How can report/contract digests be deterministic across languages and processes?

**Recorded default:** RFC 8785 JSON Canonicalization Scheme followed by SHA-256, with source/schema/policy digests bound separately.

**Why:** Ordinary Python JSON serialization is not a cross-language canonicalization contract. Domain-separated digests avoid ambiguous reuse between source, report and policy objects.

**Required evidence:** golden vectors for numbers, Unicode, escaping, key ordering and arrays; cross-language byte equality; negative tests for non-finite values and duplicate keys.

**Trade-off:** Legacy json.dumps hashes may be retained as compatibility metadata but cannot be the canonical identity for cross-language artifacts.

**Blocked until decided:** PR0 stable report identity and PR1 contract digests.

### D-07 — Raw JSON boundary

**Question:** What guarantees apply before request JSON is parsed and validated?

**Recorded default:** raw request byte cap before parse; duplicate-key and non-finite rejection; strict bounded parsing and schema validation.

**Why:** Endpoint-level validation occurs after body parsing in common frameworks. A byte cap after parse does not protect the parser from oversized bodies or ambiguous duplicate keys.

**Required evidence:** ASGI ingress behavior; proxy/server body limits; authentication/rate-limit ordering; strict parser tests; request-size and nesting limits.

**Trade-off:** Framework defaults reduce custom code but are acceptable only if equivalent pre-parse guarantees are measured and tested.

**Blocked until decided:** PR2 ingress and resource admission boundary.

### D-08 — Explicit subject behavior

**Question:** What should happen when a learner chooses a subject and asks for a capability or direct computation?

**Recorded default:** selected subject constrains capability ownership; preserve a valid same-subject grounded capability; reject cross-subject ownership; otherwise use subject-scoped retrieval or clarification.

**Why:** The existing source audit reported that explicit subject selection can overwrite a valid direct capability with domain_query. The default protects subject ownership without discarding valid direct execution.

**Required evidence:** same-subject direct capability cases; cross-subject attempts; ambiguous requests; retrieval fallback; full API→router→planner→orchestrator tests.

**Trade-off:** Always forcing retrieval is simpler but loses deterministic tool use. Allowing cross-subject capability execution weakens the meaning of explicit subject selection.

**Blocked until decided:** PR4 routing behavior. No behavior change is authorized by this analysis.

### D-09 — Capability routing disposition

**Question:** Which of the 58 registered capabilities may the language model select from free text?

**Recorded default:** per-capability LLM_SELECTABLE, STRUCTURED_INPUT_ONLY, INTERNAL_ONLY or BLOCKED.

**Why:** A declaration or successful handler call does not prove that a model can safely invent all required input values. Typed structured input and grounded values must be distinguished.

**Required evidence:** per-capability input provenance; user-input grounding; risk class; independent oracle; resource bounds; domain review; output validator; failure behavior.

**Trade-off:** Making every capability selectable is simple but permits invented inputs, ungrounded calculations and potentially unsafe domain actions.

**Blocked until decided:** model planner allowlist and public capability contract.

### D-10 — Validator policy source

**Question:** How do router, capability declarations and output validator stay in parity?

**Recorded default:** canonical contract-generated structural and semantic validator policy; fail closed.

**Why:** Current source review found separately maintained router and validator lists with parity gaps. Generated policy reduces duplicated authority.

**Required evidence:** full 58-capability disposition matrix; schema-to-validator mapping; semantic checks; shared capability policy; backwards compatibility and shadow comparison.

**Trade-off:** Manual lists may be easier short-term but recreate drift and make omissions hard to detect.

**Blocked until decided:** PR4 validator/routing integration.

### D-11 — Runtime admission

**Question:** When may a capability actually execute, and under what resource budget?

**Recorded default:** no execution without dependency readiness and measured/enforced resource budget.

**Why:** Lazy imports and declared timeouts do not establish CPU, memory, wall-time or concurrency bounds. Free-tier constraints make unmeasured execution a cost and reliability risk.

**Required evidence:** per-handler CPU/RSS/wall-time/output profiles; input complexity limits; concurrency and cancellation behavior; dependency health; isolation strength; retry/idempotency rules.

**Trade-off:** Best-effort in-process execution is simpler but provides no reliable resource isolation or capacity guarantee.

**Blocked until decided:** PR2 admission, PR5 pilots and any public execution of elevated-cost capabilities.

### D-12 — First pilot capabilities

**Question:** Which small set should prove the contract/oracle/admission pipeline first?

**Recorded default:** Physics linear_kinematics, then ICT base_conversion.

**Why:** The prior decision pack selected these as manageable deterministic pilot contracts with existing direct test evidence. Direct tests alone are not independent correctness proof.

**Required evidence:** independent oracle receipts, edge-case fixtures, units/conventions, resource measurements, schema completeness and output verification.

**Trade-off:** A different pair may be chosen, but requires written dependency/oracle/resource rationale. Pilot selection does not authorize production exposure.

**Blocked until decided:** PR5 pilot implementation.

### D-13 — Rollout sequence

**Question:** How should generated contracts replace duplicated runtime lists without a risky switch-over?

**Recorded default:** report-only → shadow schema → shadow routing → canary → parity → retire duplicate lists.

**Why:** Each stage produces comparison evidence and preserves rollback before learner-facing behavior changes.

**Required evidence:** report-only baseline; shadow mismatch metrics; deterministic kill switch; canary scope; rollback proof; owner gate between phases.

**Trade-off:** Direct switch-over is faster but discards the comparison window and makes regressions harder to attribute.

**Blocked until decided:** any runtime routing or validator migration.

### D-14 — Separate approval boundaries

**Question:** Does research/architecture approval also authorize implementation, merge or deployment?

**Recorded default:** separate explicit approval for architecture, implementation scope, each merge and each deployment.

**Why:** These actions have different blast radius and operational risk. A documentation permission must not be interpreted as permission to change production.

**Required evidence:** recorded owner approval tied to exact decision IDs, commit SHA, PR scope and release target.

**Trade-off:** Combined approval is administratively simpler but obscures which change was actually authorized.

**Blocked until decided:** architecture freeze, implementation branch, merge and deployment. This is a governance boundary and must not be waived by implication.

## 3. Decision dependency order

Recommended decision review sequence, without implying that any decision can be skipped:

1. D-01, D-03, D-04, D-05, D-06 — canonical contract and identity foundation.
2. D-02, D-08, D-09, D-10 — retrieval semantics and routing/validation policy.
3. D-07, D-11 — ingress and execution safety.
4. D-12 — pilot selection after contracts and evidence requirements are understood.
5. D-13 — rollout after shadow/canary controls are agreed.
6. D-14 — approval separation applies throughout and is not deferred until release.

Dependencies are logical review order, not a requirement to approve a whole group at once.

## 4. What is evidence, what is recommendation, what is unknown

| Category | Examples |
|---|---|
| Source evidence | Current source declarations, constructor patterns, router/validator sets and test references at a pinned commit |
| Test evidence | The recorded CI run and direct test matrix; neither alone proves independent correctness |
| Technical recommendation | Pydantic contract source, JCS digest, fail-closed validator, shadow rollout |
| Owner decision | Approve/revise D-01–D-14 and authorize specific implementation scope |
| Unknown requiring refresh | Current main HEAD, exact workflow YAML path, current branch protection and artifact settings, measured resource profiles |

Never promote a recommendation to a fact or an unknown to an assumption.

## 5. Owner response recording protocol

Use Document 238 as the only canonical decision register. For each decision, record:
- exact accepted default or exact replacement wording;
- owner rationale;
- affected downstream documents;
- status (PENDING / APPROVED / REVISED / DEFERRED);
- recorded date/time;
- approval reference.

Do not modify Document 238 merely because this brief was created. If the owner gives partial approval, record only the decisions explicitly named.

## 6. Current status

- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- Merge/deployment: NOT AUTHORIZED.
- This batch: supplementary decision research only.

## 7. Next step

Owner review is now the only step that can resolve the 14 product/governance choices. If the owner wants more research instead, name the unresolved decision or technical evidence gap; documentation research can continue without changing the pending statuses.

No implementation transition is implied.
