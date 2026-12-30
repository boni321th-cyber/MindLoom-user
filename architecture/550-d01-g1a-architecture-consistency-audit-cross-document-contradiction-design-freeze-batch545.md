# D-01 G1-A Architecture Consistency Audit, Cross-Document Contradiction Register and Design-Freeze Criteria — Batch 545

**Document ID:** MINDLOOM-ARCH-550  
**Research batch:** 545  
**Status:** IN_RESEARCH / DRAFT — cross-document consistency audit; no implementation or provider access  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–549  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch audits the D-01 evidence/authorization/recovery sequence (Batches 530–544; documents 535–549) for internal consistency, duplicate rules, unsupported claims, threshold conflicts and traceability gaps.

**Overall result: the architecture is directionally coherent, but not design-frozen.** One material evidence-model correction was required: the Supabase CLI's documented migration-history comparison uses migration timestamps; the architecture must not imply that the remote `supabase_migrations.schema_migrations` history itself attests SQL file checksums. Git source blob digests prove the identity of the approved migration files; provider migration history proves applied version/timestamp state; a separate schema fingerprint and deployment provenance are required to connect the two.

The correction was applied to:
- Document 542 / Batch 537 (coverage and migration reconciliation);
- Document 546 / Batch 541 (partial migration recovery);
- Document 547 / Batch 542 (failure-injection test matrix);
- Document 548 / Batch 543 (independent migration oracle);
- Document 549 / Batch 544 (readiness summary).

Document 541 / Batch 536 was also clarified: provider request ceilings 60+40+30 are independent maxima, while the global cap of 120 requests/run takes precedence.

No source, schema implementation, verifier, provider configuration, credential, database, workflow, branch policy, PR, merge or deployment was changed.

## 2. Audit scope and method

Reviewed:
- D-01 documents 535–549 (Batches 530–544);
- the corresponding master plan and README entries;
- cross-document references to E0–E6, R0–R6, S0–S9, G0–G15, INV-01–INV-15 and provider findings;
- migration-history semantics against current official Supabase CLI documentation.

Checks:
1. document ID/batch/file-number consistency;
2. source baseline and provider observation consistency;
3. evidence class and claim entailment;
4. provider permission and account boundaries;
5. rate/retry/resource budgets;
6. time/snapshot/freshness rules;
7. approval authority and scope;
8. execution/recovery/oracle semantics;
9. migration-history/checksum correctness;
10. README/master-plan next-batch traceability.

The audit is documentation-only. It did not fetch provider runtime state, access a database or run a verifier.

## 3. Cross-document traceability matrix

| Concern | Source documents | Downstream dependency | Audit result |
|---|---|---|---|
| Repository baseline | 535, 549 | REP-001–010; G0/G3/G4 | CONSISTENT; branch-policy limitation preserved |
| GitHub read/write separation | 535, 536, 543, 544, 545 | INV-03; G4; S1/R2/R4 | CONSISTENT; current connector push=true remains blocker |
| Render account/service/env boundary | 535, 536, 541, 542, 549 | RND-001–010; INV-05–08; G0/G4/G8 | CONSISTENT; no workspace selected |
| Supabase project/database boundary | 535–537, 542, 546–549 | DB-001–012; INV-09–13; G6 | CHECKSUM CLAIM CORRECTED |
| Evidence classes/schema/digests | 535–538 | E0–E6; EVD001–020; G9 | CONSISTENT; schema implementation remains open |
| Claims/contradictions | 538, 539, 542, 548 | REP/CI/RND/DB/LINK/EVI claims | CONSISTENT; unresolved claim authority is explicit |
| Snapshot/freshness | 539, 540, 541, 548 | TMP001–014; ACQ001–018 | CONSISTENT; clock uncertainty may remain unknown |
| Rate/retry/resource budget | 540, 541, 542 | ACQ/BUD findings | CLARIFIED global/per-provider budget precedence |
| Coverage and sampling | 542, 549 | INV-01–15; COV001–020; G0–G15 | CONSISTENT; critical evidence full census |
| Owner authority/approval | 543, 544, 549 | S0–S9; AP0–AP12; AUTH/PRE | CONSISTENT; chat continuation is not G12 |
| Executor/credentials/receipts | 545, 546, 548 | C0–C9; EXE/REC/ORA | CONSISTENT; non-repudiation claim appropriately qualified |
| Failure/recovery/test | 546, 547, 548 | F0–F15; GH/RN/SB tests; REC/RFT/ORA | CONSISTENT; no production fault injection |
| Readiness/critical path | 549 | G0–G15; D01 findings | CONSISTENT; no implementation readiness claim |

## 4. Material correction — Supabase migration-history checksum semantics

### 4.1 Verified documentation semantics
Supabase's CLI reference states that:
- local migrations are stored in `supabase/migrations`;
- remote applied migrations are tracked in `supabase_migrations.schema_migrations`;
- `supabase migration list` compares only migration timestamps to identify differences;
- `supabase db push` records a migration after successful application and skips migrations already recorded.

Sources:
- [Supabase CLI migration list](https://supabase.com/docs/reference/cli/supabase-status)
- [Supabase CLI migration commands](https://supabase.com/docs/reference/cli/introduction)
- [Supabase database migrations](https://supabase.com/docs/guides/deployment/database-migrations)

Therefore, the D-01 evidence model must not claim that a standard remote migration-history entry contains or validates the checksum of the SQL file that was executed.

### 4.2 Correct three-part proof
The migration proof is split into three separate facts:

1. **Source integrity:** exact migration file version/name and Git blob digest at the frozen commit.
2. **Applied-history evidence:** target project's remote migration version/name/timestamp entries, compared to the local migration version/timestamp set according to the CLI's documented behavior.
3. **Applied-schema evidence:** independently observed schema/catalog fingerprint, RLS/policy/grant/function state and deployment provenance.

A source digest cannot prove the exact bytes executed remotely unless a separate deployment/execution attestation binds those bytes to the provider operation. The migration history timestamp cannot prove schema equality. The schema fingerprint cannot prove which migration file produced it.

### 4.3 Corrected documents
- **Document 542 / Batch 537:** set (S) now holds migration version/name with Git blob digest; set (A) holds provider version/name/timestamp; no remote checksum is assumed.
- **Document 546 / Batch 541:** recovery checks compare provider version/name/order and verify source blob digests separately.
- **Document 547 / Batch 542:** SB02/SB07 now distinguish provider history from Git source integrity.
- **Document 548 / Batch 543:** independent oracle compares history version/name/order, source blob digests and live schema separately.
- **Document 549 / Batch 544:** readiness summary now names migration history version/name/order and separate source digests.

This correction avoids a false assurance that provider migration history proves SQL file identity.

## 5. Budget consistency correction

Document 541 / Batch 536 sets:
- GitHub max 60 reads;
- Render max 40 reads;
- Supabase Management API max 30 reads;
- global max 120 reads/run.

The per-provider maxima sum to 130. This is not an intended 130-request entitlement. The document now explicitly states that the global 120 cap takes precedence and not all provider maxima can be consumed in one run.

No provider quota was queried and these remain conservative internal budgets, not measured account limits.

## 6. Remaining design decisions — not silently resolved

| Decision ID | Open decision | Why it matters | Blocking stage |
|---|---|---|---|
| DF-001 | Exact GitHub read-only identity type (App vs fine-grained PAT) | current connected principal has push=true | Stage B |
| DF-002 | Whether branch protection can be read with an isolated Administration-read identity or sanitized owner export | G3 closure | Stage B/C |
| DF-003 | Exact Render workspace/service and permission model available to the connected account | account separation and no secret values | Stage B |
| DF-004 | Whether linked Render environment-group key names can be enumerated without value-read permission | complete env inventory | Stage B |
| DF-005 | Supabase sanitized export vs owner-provisioned metadata-only database role | DB privacy and RLS assurance | Stage B |
| DF-006 | Whether provider migration execution provenance exists beyond version/timestamp history | source-to-applied-SQL binding | Stage C |
| DF-007 | Runtime build identity availability on MindLoom API | Render health-to-commit oracle | Stage C |
| DF-008 | Exact JCS/DSSE schema IDs, signature algorithm and trust root | package verification | Stage C |
| DF-009 | Measured resource caps and TTL values | current limits are proposals | Stage B/C |
| DF-010 | Exact reviewer identity/independence and owner authority proof | G11/G12 | Stage B/D |
| DF-011 | Whether production branch protection will be enabled and what bypass actors are allowed | G3 | Stage C |
| DF-012 | Exact rollback/PITR and forward-recovery policy for production DB | G6/G8 | Stage D |

No default assumption closes these decisions.

## 7. Terminology and identifier consistency

Canonical namespaces:
- E0–E6 = evidence strength/class;
- R0–R6 = action risk;
- S0–S9 = approval scope;
- G0–G15 = readiness/authorization gates;
- INV-01–INV-15 = evidence inventory items;
- REP/CI/RND/DB/LINK/EVI = claim families;
- TMP = temporal findings;
- ACQ = acquisition state/retry findings;
- BUD = resource/rate-limit findings;
- COV = completeness findings;
- AUTH/PRE = approval/preflight findings;
- EXE = executor/credential findings;
- FAI/REC = action failure/recovery findings;
- RFT = recovery test findings;
- ORA = independent oracle findings.

Rules:
- identifiers are immutable once referenced by a gate or evidence package;
- a corrected meaning requires a new version or explicit supersession note;
- document file number and research batch number are distinct namespaces;
- no finding is considered closed because it was renamed or moved.

## 8. Design-freeze criteria

D-01 may be marked DESIGN-FROZEN only when:
- all critical terminology and state machines are consistent;
- all source/provider claims have traceable evidence requirements;
- all open decisions DF-001–DF-012 are resolved or explicitly deferred with no false readiness claim;
- migration history/source digest/schema proof are separated;
- global/per-provider budgets are mathematically consistent;
- all cross-document references resolve to existing documents;
- the master plan and README match the actual document/batch sequence;
- an independent reviewer accepts the design digest;
- owner approval remains separate from design acceptance.

Design freeze does not authorize implementation or production operation.

## 9. Implementation entry criteria after design freeze

Even after D-01 design freeze, implementation cannot begin until:
- G0–G6 evidence requirements are met for the intended implementation scope;
- exact GitHub branch protection and least-privilege credentials are established;
- Render and Supabase target resources are confirmed;
- database migration compatibility and recovery evidence are complete;
- verifier/schema/claim registry are approved;
- source-change paths and acceptance tests are explicitly scoped;
- G11 review and exact S4/S5 approval are recorded.

Production deployment still requires a separate R6/S7 approval and G12/G13/G14/G15 closure.

## 10. Findings from consistency audit

- **CONS001 — Supabase remote migration checksum overclaim:** corrected in five downstream documents.
- **CONS002 — Global request budget ambiguity:** clarified in Batch 536 document.
- **CONS003 — Render health endpoint does not prove build identity:** correctly limited in Batch 543/544; implementation remains open.
- **CONS004 — GitHub connector is not read-only:** consistently recorded as G4 blocker.
- **CONS005 — Provider account/resource identity is unverified:** consistently recorded as G0 blocker.
- **CONS006 — Proposed TTL/resource budgets are not measured:** consistently marked as design proposals.
- **CONS007 — Owner approval is separate from documentation continuation:** consistently recorded.
- **CONS008 — Production recovery/rollback has no test evidence:** consistently marked NOT STARTED.

## 11. Acceptance criteria

- [ ] All 15 D-01 documents 535–549 are present and have the correct research batch.
- [ ] All cross-document claim/gate/finding references are traceable.
- [ ] Supabase migration history does not claim remote SQL checksums without independent attestation.
- [ ] Source blob digest, provider migration version/timestamp and live schema are separate evidence claims.
- [ ] Global request budget precedence is explicit.
- [ ] All remaining DF-001–DF-012 decisions are visible.
- [ ] Design-freeze and implementation-entry criteria are distinct.
- [ ] No provider action, source change, credential, test execution, database query, merge or deployment occurs.

## 12. Current state

- Documentation-only consistency audit.
- Supabase migration-history semantics corrected in Documents 542, 546, 547, 548 and 549.
- Global request-budget precedence clarified in Document 541.
- No provider, workspace, database, credential, workflow, branch, source, PR, merge or deployment action.
- D-01 is NOT DESIGN-FROZEN.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 546 — D-01 G1-A Open Decision Resolution Research: GitHub Branch Protection, Render Environment-Group Visibility and Supabase Migration Provenance.**

- Research DF-001–DF-006 using authoritative provider documentation and available repository evidence.
- Distinguish what can be resolved from public/API docs from what requires owner/provider access.
- Define safe options and exact proof needed for each unresolved decision.
- Update the decision register with RESOLVED_BY_SPEC, OWNER_DECISION_REQUIRED or PROVIDER_EVIDENCE_REQUIRED.
- Documentation-only; no credential, provider resource selection, database access or implementation.
