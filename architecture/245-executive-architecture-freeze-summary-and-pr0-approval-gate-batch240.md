# Executive Architecture Freeze Summary & First Work-Package Gate

**Document ID:** MINDLOOM-ARCH-EXEC-245  
**Research batch:** 240  
**Status:** READY FOR OWNER DECISION — NOT APPROVED / NOT FROZEN  
**Current source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Research branch:** docs/mindloom-architecture-plan  
**Canonical roadmap:** Document 244.

## 1. Executive summary

MindLoom's architecture research is consolidated through Batch 240. The architecture should now move from redesign to controlled evidence-backed implementation, but only after owner approval of the 14 decisions in Document 238.

The design is centered on:
- 25 topic-independent Subject Engines;
- GlobalCore lazy dispatch;
- one scope-qualified CapabilityContract;
- one versioned SubjectRegistry;
- generated router/planner/validator policy;
- independent correctness and source evidence;
- explicit claim-release and learner-facing assurance state;
- optional rights-controlled knowledge ingestion;
- bounded $0 runtime/provider admission;
- evidence-based assessment and mastery;
- external 25-subject skill graph;
- synchronized teacher-style board and voice with separate quality measures.

## 2. Decisions to approve

The recommended defaults are:

1. CapabilitySpec + referenced Pydantic v2 input/output models as canonical editable contract.
2. knowledge_search canonical; domain_query compatibility alias.
3. Scope-qualified subject/shared capability IDs.
4. Exact versioned SubjectRegistry; no fuzzy matching.
5. JSON Schema 2020-12 and OpenAPI 3.1.2 with explicit dialect.
6. RFC 8785 JCS + SHA-256 for cross-language digests.
7. Strict bounded raw JSON boundary; duplicate keys/non-finite values rejected.
8. Explicit subject constrains ownership; preserve a valid same-subject grounded capability.
9. Each capability receives an approved LLM-selectable, structured-input, internal-only or blocked disposition.
10. Validator policy is generated from canonical validation profiles and fails closed.
11. No execution without dependency/resource admission and a confirmed target host profile.
12. First pilots: Physics linear_kinematics, then ICT base_conversion.
13. Rollout: report-only → shadow schema → shadow routing → canary → parity → retire duplicate policy lists.
14. Merge and deployment require separate explicit approval.

Full alternatives and approval semantics are in Document 238. All 14 remain PENDING.

## 3. P0 blockers

| Blocker | Verified current state | Required closure |
|---|---|---|
| Canonical CCM | Current catalogue is declarations_only; typed schemas absent | Report-only inventory, then canonical contracts |
| Route parity | Router and validator are separate hardcoded lists | Generated policy and end-to-end parity |
| Explicit subject | API overwrites valid direct capability with domain_query | Preserve same-subject capability; reject cross-subject |
| Database taxonomy | Six learner tables allow only 13 subjects + general in checked-in migrations | Live Supabase audit and staged 25-subject migration |
| API ingress | No raw body cap/strict duplicate-key parser | Bounded ASGI ingress before parse/auth |
| Authentication admission | Invalid bearer calls Supabase Auth before rate limiting | Pre-auth IP admission + post-auth user limits |
| Provider budget | No shared account token budget/global concurrency/circuit breaker | Atomic shared reservation/lease and bounded retries |
| Frontend assurance | Execution verification metadata not retained as structured UI state | Claim-level assurance envelope |
| Assessment integrity | LLM answer keys not independently verified | Versioned item evidence and V0–V3 verification |
| Mastery semantics | One correct/incorrect response initializes raw score to 100/0 | Separate raw accuracy from calibrated estimate |

## 4. $0 deployment reality

- Repository defines Vercel API Function with maxDuration=30 seconds and a Render Free web service.
- No matching MindLoom-user Vercel project or mindloom-api Render service was visible in the connected accounts.
- Render Free is not a durable background-worker/production SLA; its filesystem is ephemeral and service sleeps.
- Supabase Free can host small shared state but has finite database/shared-compute quotas.
- No worker is currently available in the connected Render workspace.
- B2/B3 capabilities, arbitrary PDF/DOCX/OCR and long-running TTS remain deferred.
- No 10,000-concurrent-user claim is supported by current evidence.

## 5. First approved work package: PR0

If the owner approves all 14 defaults, the first implementation package is only:

**PR0 — Report-only CCM generator and safety tests**

Deliverables:
- 25 subject manifests;
- 19 aliases;
- 111 raw registration rows;
- router and validator snapshots;
- 55 direct test references and three missing direct test cases;
- clean-subprocess import guard;
- no handler, database, network, optional dependency or secret access;
- JCS digest with Python/TypeScript golden vectors;
- exact source commit and test evidence binding.

PR0 does not change runtime routing, capability behavior, database schema, dependencies, frontend or deployment. It produces evidence for a separate review.

## 6. Approval boundary

Architecture approval:
- freezes the approved architecture decisions;
- permits a fresh implementation branch from current main;
- permits PR0 only.

It does not approve:
- PR1+ runtime implementation;
- database migrations;
- new dependencies;
- merge;
- production deployment;
- enabling B2/B3;
- changing provider or host configuration.

Each requires its own scope and approval.

## 7. Current state

- Architecture research: consolidated through Batch 240.
- Master plan and README: updated through Batch 240.
- Owner decisions: 14 pending.
- Architecture freeze: not approved.
- Source implementation: unchanged.
- Tests/import guard: not run in this research session.
- Report-only CCM: not implemented or generated.
- Database migration: not performed.
- Merge/deployment: not performed.

**Next action requires owner decision.** If all defaults are accepted, record approval against Document 238 and begin PR0 on a fresh branch. If any default is rejected, revise only the named decision and its dependent documents; do not redesign unrelated layers.
