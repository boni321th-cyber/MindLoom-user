# 176 — Integrated P0 Dependency Graph & Evidence-Gated Execution Sequence (Batch 173)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 173 — cross-system priority and dependency reconciliation  
**Document ID:** MINDLOOM-P0-DEPENDENCY-EXECUTION-176  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — planning synthesis only  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parents:** architecture/154–175  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No source, tests, SQL, branch protection, merge or deployment changed.

---

## 0. Executive decision

The findings from Batches 151–172 must not be implemented as one large rewrite. The work has distinct dependency chains and must be completed one evidence-gated task at a time.

There are four hard blockers before broad production claims:
1. canonical capability schema and PR-0 owner/subject-matter approval remain blocked;
2. live Supabase schema/RLS/default ACL/Storage state is unknown;
3. the API/database 25-vs-14 subject mismatch blocks authenticated persistence for 12 subjects;
4. learner-facing release state does not deterministically distinguish executed, checked, unverified, blocked and fallback explanations.

The first execution step is documentation PR review and live read-only database inspection. Do not start schema, routing or deployment changes in parallel.

---

## 1. Dependency graph

\`\`\`mermaid
flowchart TD
  A[Review docs-only PR #40] --> B[Read-only Supabase project inspection]
  B --> C[Resolve 25-vs-14 subject taxonomy]
  C --> D[Approve database migration design]
  E[Resolve PR-0 owner and SME approvals] --> F[Canonical Capability Contract]
  F --> G[Typed input/output schemas + manifest]
  G --> H[Independent oracle fixtures]
  H --> I[Resource profiles and complexity caps]
  I --> J[Router + planner + validator parity]
  J --> K[Learner release envelope]
  K --> L[Explicit-subject resolver + UI disclosure]
  H --> M[Helper/direct bounded fixes]
  I --> N[Production admission/concurrency policy]
  O[Voice alignment hardening] --> P[Voice job durability]
  P --> Q[Private audio persistence]
  R[Curriculum rights + reviewer policy] --> S[Evidence registry design]
  B --> S
  K --> T[Release acceptance]
  L --> T
  M --> T
  N --> T
  Q --> T
  S --> T
  T --> U[Staged production rollout]
\`\`\`

This graph shows dependencies, not permission to execute all branches simultaneously. Each task has its own acceptance gate below.

---

## 2. Execution sequence — one task per batch

### Task 0 — Review the documentation-only research PR

**Input:** PR #40, target docs/mindloom-architecture-plan.  
**Scope:** 39 documentation files, no application code or SQL.

Acceptance:
- architecture README and document register reviewed;
- findings are accepted, corrected or marked disputed;
- no merge until the owner reviews the exact diff;
- preserve the main branch at its audited source commit until review is complete.

### Task 1 — Read-only Supabase state inspection

Prerequisite: correct Supabase project connection and owner confirmation of the target project.

Read-only inventory:
- project reference/region;
- tables/columns/constraints;
- distinct subject values;
- RLS enabled/forced flags and all policies;
- table/sequence/function ACL;
- default ACL;
- SECURITY DEFINER/INVOKER and search_path;
- Storage buckets and object policies;
- migration history;
- existing indexes and query plans.

Acceptance:
- inspection report tied to project ref and inspection timestamp;
- no SQL mutation, DDL, policy change, bucket change or cleanup;
- identify whether the migration folder can reconstruct the current project.

### Task 2 — Resolve subject taxonomy mismatch

Prerequisite: Task 1.

Decision:
- generated CHECK constraints, or
- subject_catalog table with FKs.

Acceptance:
- all existing subject values accounted for;
- all 25 API subject keys plus general accepted;
- unknown values rejected;
- all six learner/assessment tables reconciled;
- no user data rewritten;
- rollback and deployment order documented.

### Task 3 — PR-0 owner and subject-matter approval

Prerequisite: exact pilot/schema proposal available.

Required decisions:
- capability ID/version and schema ownership;
- required/optional fields and units;
- error semantics;
- oracle and source requirements;
- timeout/complexity limits;
- readiness-state vocabulary;
- owner and subject-matter reviewer identity.

Acceptance:
- explicit approval record in architecture docs;
- PR-0 status no longer BLOCKED;
- no inferred approval from “next” or general research intent.

### Task 4 — Canonical Capability Contract pilot

Prerequisite: Task 3.

Pilot scope:
- Physics linear_kinematics;
- ICT base_conversion.

Acceptance:
- strict typed input/output schemas;
- schema/manifest version and digest policy;
- exact rational kinematics oracle;
- independent digit-array conversion oracle;
- JSON serialization and JavaScript exact-string tests;
- complexity and output-byte bounds;
- no route expansion yet.

### Task 5 — High-risk helper bounds

Prerequisite: independent test design approved.

Order:
1. categorical_crosstab cell preflight;
2. Shannon normalized-key collision policy;
3. vote-allocation integer bounds and tie-break policy;
4. grouped Statistics aggregate sample cap;
5. binomial/distribution parameter caps.

Acceptance:
- independent oracle tests;
- adversarial boundary tests;
- response-byte limits;
- measured CPU/RSS;
- no silent truncation or semantic remapping.

### Task 6 — Direct scientific capability corrections

Order:
1. MIDI derived-frequency finite check;
2. Kepler central-mass approximation label or total-mass contract;
3. Chemistry formula/charge/mechanism scope;
4. Geography polygon validity and independent geodesic reference;
5. Biology output-byte limits;
6. English spaCy model allowlist/cache;
7. statistics stable numerical algorithms and reference fixtures.

Acceptance:
- exact scope/assumptions;
- independent references;
- resource caps;
- versioned output contract;
- explicit limitation in learner-visible response.

### Task 7 — Canonical route and release contract

Prerequisite: Task 4 pilot contract plus sufficient oracle evidence.

Acceptance:
- explicit subject is a hard constraint but does not force domain_query when a matching deterministic capability exists;
- router proposes only canonical manifest IDs;
- planner binds exact schema/manifest version;
- validator blocks unapproved IDs;
- ready_with_checks is not called independently verified;
- needs_review has deterministic structured warning;
- blocked execution is not silently presented as a successful calculation;
- API and frontend render the same release envelope.

### Task 8 — Voice word-to-board alignment

Prerequisite: preserve current provider word-boundary pipeline.

Order:
1. Bangla mark-preserving word normalization;
2. grapheme-cluster-safe progressive board reveal;
3. separate pronounce and explain timing;
4. semantic spoken-token-to-board-fragment map;
5. language-aware symbol expansion;
6. mixed-language policy;
7. progressive text-only fallback when voice unavailable;
8. live provider/browser and native-speaker acceptance.

Acceptance:
- no split Bangla grapheme;
- exact provider word spans preserved;
- estimated spans labelled;
- board fragment finishes at the correct spoken token, not across the entire explanation;
- captions/speed controls remain functional.

### Task 9 — Voice job durability and audio storage

Prerequisite: read-only database/Storage inspection and measured voice resource envelope.

Order:
1. isolate polling quota from create quota;
2. Retry-After-aware polling and bounded backoff;
3. lease/reclaim/fencing for job execution;
4. bounded worker concurrency and provider timeouts;
5. audio size validation before reading/encoding;
6. private object storage only after bucket/RLS/quota approval;
7. cleanup/retention tests.

Acceptance:
- process restart does not orphan jobs;
- duplicate workers cannot overwrite a newer lease;
- no unbounded JSONB base64 growth;
- user ownership is enforced;
- text-only lesson remains available.

### Task 10 — Curriculum evidence and learner model

Prerequisites:
- live Supabase schema inspection;
- curriculum rights policy;
- reviewer identity and separation-of-duties approval;
- canonical claim/evidence schema.

Order:
1. NCTB source rights and license determination;
2. registry schema and immutable review events;
3. source acquisition and hash provenance;
4. claim/evidence relation and release gate;
5. reviewer identity/role and audit log;
6. BKT calibration and explainability;
7. FSRS scheduling design and validation;
8. consent, retention and learner data deletion policy.

Acceptance:
- no source is marked approved without rights/reviewer evidence;
- no lexical similarity is treated as factual verification;
- BKT and FSRS responsibilities remain separate;
- no unvalidated learner prediction changes progression automatically.

### Task 11 — Resource and load validation

Prerequisite: per-capability bounds and deployment resource inventory.

Measure:
- cold/warm import;
- CPU and wall time;
- peak RSS;
- input/output bytes;
- concurrency 1/2/3/5/10;
- cancellation and timeout behavior;
- provider queue and database saturation.

Load steps:
- 100 → 500 → 1,000 → 5,000 → 10,000 concurrent users only as staged test targets, not production promises.

Acceptance:
- load-test report with environment and commit;
- failure budget and degradation policy;
- no test claims beyond the measured envelope;
- free-tier capacity is described honestly.

---

## 3. Cross-cutting release gates

A capability may progress through:
DECLARED → EXECUTABLE → TESTED → ORACLE_VERIFIED → RESOURCE_VERIFIED → ROUTED → RELEASED → DEPLOYED.

These are independent states. Do not collapse them into one ready flag.

A lesson release must separately record:
- which capability ran;
- which manifest/schema version was used;
- validation state;
- independent oracle state;
- external source state, if relevant;
- resource-limit state;
- human review state;
- fallback state.

A successful AI explanation is not evidence that a deterministic capability ran.

---

## 4. Work that must remain blocked

Until the relevant acceptance gates pass:
- no broad 25-engine production-readiness claim;
- no new direct/helper router allowlist entries;
- no validator bypass for unknown capabilities;
- no automatic promotion from needs_review to ready;
- no live database or Storage mutation;
- no new paid service or dependency without an approved resource case;
- no production merge/deploy of unresolved PR-0 or database changes;
- no BKT/FSRS auto-progression based on unvalidated models.

---

## 5. Current stop conditions

The following cannot be resolved by repository-only research:
1. actual live Supabase RLS/default ACL/function ACL/Storage state;
2. actual Render service/worker/database resource topology in the user's intended workspace;
3. owner and subject-matter approval for PR-0;
4. NCTB source processing/redistribution rights;
5. human listening evaluation of teacher voice and Bangla prosody.

When a task reaches one of these stop conditions, continue independent repository research but do not invent the missing approval or live state.

---

## 6. Non-decisions

- No task in this sequence is approved for implementation merely by being listed.
- No migration or API change is authorized.
- No concurrency limit or free-tier capacity number is claimed.
- No live Supabase or Render state is inferred.
- No deployment is approved.

**Final status: IN_RESEARCH / DRAFT.** This is the dependency-ordered execution plan for the next phases. It is deliberately sequential and evidence-gated to prevent parallel changes from breaking the current working system.
