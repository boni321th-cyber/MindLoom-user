# Owner Architecture Approval Record — Decision Defaults and Revision Protocol

**Document ID:** MINDLOOM-ARCH-OWNER-238  
**Research batch:** 233  
**Status:** PENDING OWNER RESPONSE — no decision is pre-approved  
**Parent:** Documents 228, 230, 236 and 237.

## 1. Purpose

This document is the single approval record for the 14 architecture decisions required before the first implementation PR. It is not a request to approve production deployment. Architecture approval, implementation approval, merge approval and deployment approval remain separate.

Current status for every decision: **PENDING**.

## 2. Recommended decision defaults

| ID | Decision | Recommended default | Alternative requiring explicit rationale |
|---|---|---|---|
| D-01 | Canonical capability schema source | CapabilitySpec plus referenced Pydantic v2 input/output models | Separate JSON Schema files or other model framework |
| D-02 | Retrieval identity | knowledge_search canonical; domain_query alias to same behavior | Keep distinct only if different semantics, handler, schema and tests are specified |
| D-03 | Capability identity | subject-qualified subject:<subject_id>:<capability_id> and shared:shared:<capability_id> (final syntax must be consistent with Document 226) | Bare capability IDs with explicit subject binding in every request |
| D-04 | Subject normalization | Versioned exact SubjectRegistry; exact aliases only; no fuzzy matching | Additional explicit locale-specific aliases |
| D-05 | Schema projection | JSON Schema Draft 2020-12 for standalone capability schemas; OpenAPI 3.1.2 for HTTP API | Other dialect with compatibility proof |
| D-06 | Canonical digest | RFC 8785 JCS followed by SHA-256; source/schema/policy digests bound separately | Existing Python json.dumps hash for legacy compatibility only |
| D-07 | Raw JSON boundary | Request byte cap before parse; duplicate-key/non-finite rejection; strict bounded parsing and schema validation | Framework default parsing only with demonstrated equivalent guarantees |
| D-08 | Explicit subject behavior | Selected subject constrains capability owner; preserve a valid same-subject grounded capability; reject cross-subject tool ownership; fallback to subject-scoped retrieval/clarification | Always force retrieval for explicit subject |
| D-09 | Routing dispositions | Per-capability approved LLM_SELECTABLE / STRUCTURED_INPUT_ONLY / INTERNAL_ONLY / BLOCKED state | All capabilities free-text selectable (not recommended) |
| D-10 | Validator policy | Canonical contract-generated structural and semantic policy; fail closed | Independent manually maintained validator list |
| D-11 | Runtime admission | No execution without dependency readiness and measured/enforced resource budget | Best-effort in-process execution with unmeasured limits |
| D-12 | First pilots | Physics linear_kinematics, then ICT base_conversion | Another pair with documented dependency/oracle rationale |
| D-13 | Rollout | Report-only → shadow schema → shadow routing → canary → parity → retire duplicate lists | Direct switch-over |
| D-14 | Merge/deploy | Separate explicit approval for each integration/release step | Combined approval (not recommended) |

Note: D-03 syntax in Document 226 is the source of truth for final identifier formatting. The exact string form must be frozen once and used consistently in Python, JSON, API, tests and TypeScript.

## 3. Approval semantics

A decision is approved only when the owner explicitly:
- accepts the recommended default; or
- replaces it with a clearly stated alternative.

Silence, "next", "continue research", or permission to write documentation does not approve runtime changes.

Recommended concise response:
- "Approve all 14 recommended defaults" — approves D-01 through D-14 as architecture decisions, but does not approve source implementation, merge or deployment.
- "Approve D-01, D-02, ...; revise D-xx to ..." — records partial approval and explicit alternatives.
- "Do not freeze; continue research on ..." — keeps all relevant decisions pending.

## 4. What architecture approval authorizes

If all 14 decisions are approved, it authorizes only:
- freeze the approved architecture baseline;
- create a fresh implementation branch from current main;
- prepare PR0 report-only CCM generator and import/determinism tests;
- run offline/CI validation on that isolated branch;
- present the report and test evidence for a separate implementation review.

It does **not** authorize:
- modifying learner-facing routing behavior;
- changing API response schemas;
- changing capability handlers;
- adding dependencies;
- changing Supabase schema or running migrations;
- changing production secrets or provider configuration;
- merging a PR;
- deploying to Vercel/Render;
- enabling new learner data collection.

Each requires a later scoped approval.

## 5. Freeze prerequisites

Before marking architecture frozen:
- all 14 decisions approved or explicitly revised;
- decision register updated with approver and date;
- canonical master plan/README cross-links verified;
- report-only CCM acceptance criteria fixed;
- no unresolved contradictions in the architecture record;
- source baseline and current main SHA refreshed;
- final freeze commit identified.

## 6. Approval record template

| Decision | Owner status | Owner alternative / notes | Recorded at |
|---|---|---|---|
| D-01 | PENDING | — | — |
| D-02 | PENDING | — | — |
| D-03 | PENDING | — | — |
| D-04 | PENDING | — | — |
| D-05 | PENDING | — | — |
| D-06 | PENDING | — | — |
| D-07 | PENDING | — | — |
| D-08 | PENDING | — | — |
| D-09 | PENDING | — | — |
| D-10 | PENDING | — | — |
| D-11 | PENDING | — | — |
| D-12 | PENDING | — | — |
| D-13 | PENDING | — | — |
| D-14 | PENDING | — | — |

Approver: not recorded  
Approval date: not recorded  
Architecture freeze commit: not recorded  
Implementation authorization: not granted  
Merge authorization: not granted  
Deployment authorization: not granted

## 7. Current decision

**PENDING OWNER RESPONSE.** No architecture approval or implementation authorization is inferred from this document.

**Next:** Batch 234 — if approval is not yet given, continue only with non-mutating research on the remaining architecture risks; if approval is given, first create the approved report-only PR0 plan without changing runtime code.
