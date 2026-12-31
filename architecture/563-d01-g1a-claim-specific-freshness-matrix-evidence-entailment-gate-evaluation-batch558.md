# D-01 G1-A Claim-Specific Freshness Matrix, Evidence Entailment and Gate Evaluation Rules — Batch 558

**Document ID:** MINDLOOM-ARCH-563  
**Research batch:** 558  
**Status:** IN_RESEARCH / DRAFT — claim-to-evidence/freshness matrix; no verifier or registry implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–562  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The existing finite registry contains 54 claims across six domains: REP-001–010, CI-001–008, RND-001–010, DB-001–012, LINK-001–006 and EVI-001–008. It also maps mandatory claim groups to G0–G15.

This batch converts those definitions into an operational matrix with:
- exact claim-specific evidence requirements;
- freshness class and initial freshness policy;
- required snapshot anchors;
- claim dependencies and prohibited inferences;
- gate closure rules;
- stale/conflict propagation and claim-state transitions.

It preserves the original proposed operational TTLs from Batch 533 as unapproved starting values:
- main ref preflight: at most 60 seconds;
- provider credential permission attestation: at most 5 minutes;
- mutable service/deployment state: at most 5 minutes;
- database project/schema/migration identity: at most 15 minutes;
- immutable historical artifacts: no expiry.

These values are not measured guarantees and do not replace a fresh read immediately before privileged action. Numeric TTLs remain subject to owner/security review.

## 2. Canonical claim evaluation model

A claim evaluation is keyed by:
- claim_id + claim_version;
- immutable target resource identity;
- environment/scope;
- observation interval;
- evidence record IDs and digests;
- minimum evidence class;
- freshness policy ID/version;
- registered entailment rule IDs;
- contradiction group;
- closure gate.

Claim status remains the Batch 533 state machine:
- UNASSESSED;
- SUPPORTED;
- PARTIALLY_SUPPORTED;
- NOT_EVALUATED;
- STALE;
- CONFLICT;
- REFUTED;
- ACCEPTED_RISK;
- VERIFIED_BY_REVIEW.

Semantics:
- SUPPORTED: every required evidence item and provenance rule is satisfied for the exact proposition/scope/time.
- PARTIALLY_SUPPORTED: some valid evidence exists, but one or more mandatory fields/records/methods/visibility requirements are missing.
- NOT_EVALUATED: no sufficient evaluation was performed; never interpreted as false or absent.
- STALE: an applicable TTL expired or a dependency anchor changed.
- CONFLICT: comparable evidence disagrees and no registered adjudication resolves it.
- REFUTED: accepted evidence disproves the exact proposition.
- ACCEPTED_RISK: residual risk acceptance only; never closes a factual/security claim.
- VERIFIED_BY_REVIEW: package acceptance by an authorized independent reviewer; it does not assert every claim is true and does not equal owner approval.

A claim may become SUPPORTED only when evidence class, source method, target identity, scope, temporal coherence, provenance and contradiction checks all pass.

## 3. Freshness class and TTL policy

### 3.1 Classes

| Class | Evidence behavior | Freshness policy |
|---|---|---|
| F0 — Immutable artifact | Git blob/tree/commit, pinned workflow/migration bytes, completed historical test artifact | No age expiry while digest and source identity remain verifiable |
| F1 — Resource identity/configuration | Repository identity/default branch metadata, provider project/workspace/service existence | Initial ordinary ceiling 15 minutes; refresh if resource identity or scope changes |
| F2 — Security policy/configuration | Branch protection, rulesets, credential permission, DB roles/grants/RLS | Initial ordinary ceiling 5 minutes; immediate revalidation before privileged action |
| F3 — Operational state | Main ref preflight, active deploy/live state, runtime project linkage, pool mode | Initial preflight ceiling 60 seconds for main ref; at most 5 minutes for other mutable service/deploy state; immediate re-read for action |
| F4 — Sensitive inventory | Render direct/group key names and linkage | At most 5 minutes; separate direct/group inventory and before/after anchors |
| F5 — Database state | Migration history, schema/catalog/security fingerprint | At most 15 minutes for identity/schema/migration evidence; re-read before any action depending on it |
| F6 — Authority/integrity/review | Credential permission attestation, owner approval, reviewer/trust status, redaction/no-mutation acceptance | Check expiry/revocation at point of use; package-bound artifacts do not age out but authority can expire/revoke |

F-class is a default family, not a TTL by itself. Claim policy must include exact maximum age, acquisition interval, uncertainty, anchor requirements and preflight rule.

### 3.2 Required freshness policy fields

Every claim's policy record includes:
- policy_id and version;
- claim_id and version;
- freshness_class;
- max_age_seconds for ordinary evaluation;
- max_age_seconds for action preflight;
- max_collection_interval_seconds;
- max_clock_uncertainty_seconds;
- required_anchor_before_after;
- required_revision/ETag fields where exposed;
- event timestamp requirement;
- dependency claim IDs;
- revalidation trigger;
- stale retention policy;
- owner/security approval status.

A missing policy is a blocker. No generic default silently applies to an unknown claim.

### 3.3 Clock and interval rules

Use event time, observation time, ingestion time and verifier time separately. Preserve raw provider timestamps. Evaluate time as uncertainty intervals rather than assuming a perfectly synchronized clock.

Strict ordering A before B is allowed only when:
- A's latest possible instant is earlier than B's earliest possible instant; or
- explicit causal evidence establishes order.

If intervals overlap, order is unknown. Do not sort by string timestamp and infer causality.

## 4. Claim-specific matrix — repository and GitHub

| Claim | Minimum evidence | Freshness | Required anchors | Dependencies / closure |
|---|---|---|---|---|
| REP-001 | E1 repository metadata | F1, ≤15 min | repository_id, canonical full_name, provider observation | G0 target identity |
| REP-002 | E1 repository metadata | F1, ≤15 min | repository_id, default_branch, observed_at | G0; branch ref claim separate |
| REP-003 | E1 ref + commit/tree response | F3; ordinary ≤5 min, action preflight ≤60 sec | repository_id, ref, resolved commit SHA, tree SHA, observation interval | G0/G13; mutable ref cannot replace pinned commit |
| REP-004 | E0/E1 Git tree/blob evidence | F0 | commit/tree/path/mode/blob object ID/raw SHA-256 | G0; immutable source claim |
| REP-005 | E0 pinned workflow blob | F0 | commit/tree/path/blob SHA/raw SHA-256 | CI-001 source permission declaration only |
| REP-006 | E0 pinned migration blob | F0 | commit/tree/path/blob SHA/raw SHA-256 | DB-003; does not prove applied state |
| REP-007 | E2 authenticated classic branch-protection GET | F2, ≤5 min; re-read before action | repository_id, exact branch, endpoint status, permission profile, complete field projection | G3; inaccessible/404 is not absence |
| REP-008 | E2 complete ruleset list/detail | F2, ≤5 min | repository_id, ruleset IDs, source/enforcement, includes_parents, pagination | G3; parent scope must be explicit |
| REP-009 | E3 credential permission manifest | F6, ≤5 min ordinary and immediate preflight recheck | principal/app ID, installation/repo scope, permission manifest digest, expiry/revocation | G4/G13; source YAML is insufficient |
| REP-010 | E2 active branch rules + classic protection where applicable | F2, ≤5 min and preflight | repository_id, branch, active rules response, observation time, visibility | G3; do not infer from protected flag alone |

### 4.1 CI claims

| Claim | Minimum evidence | Freshness | Required anchors | Dependencies / closure |
|---|---|---|---|---|
| CI-001 | E0 workflow YAML | F0 | workflow path/blob SHA and commit | source declaration only |
| CI-002 | E2 repository Actions default token policy | F2, ≤5 min | repository_id, exact endpoint and permission profile | G4; does not establish run token |
| CI-003 | E3 provider-attested effective token permission receipt | F6, ≤5 min and before relevant execution/action | run_id, attempt, job_id, principal and exact permission set | G4; workflow declaration insufficient |
| CI-004 | E2 workflow run metadata | F0 per immutable run attempt; latest-run query F3 | run_id, run_attempt, head_sha, status/conclusion, observed_at | G8; status and conclusion distinct |
| CI-005 | E2 complete named job inventory/results | F0 per run attempt; latest-run query F3 | run_id/attempt, job IDs, page completeness, conclusions | G8; skipped jobs remain skipped |
| CI-006 | E5 exact test execution receipt | F0 | pinned commit, environment/toolchain, command, job/result digest | G8/G15; no production inference |
| CI-007 | E5 live benchmark receipt | F0 as historical event; provider availability is separate F3 | workflow run/attempt, model/provider, budget, benchmark digest | G8; no workflow definition → execution inference |
| CI-008 | E6 complete action/audit coverage + signed reviewer receipt | F6, bounded to explicit audit interval | audit source scope, interval, coverage proof, package digest | G5/G9; absence from partial listing is insufficient |

## 5. Claim-specific matrix — Render

| Claim | Minimum evidence | Freshness | Required anchors | Dependencies / closure |
|---|---|---|---|---|
| RND-001 | E0 pinned render.yaml/source config | F0 | commit/tree/path/blob SHA | source declaration only |
| RND-002 | E2 workspace + service metadata | F1, ≤15 min | workspace_id, service_id, owner scope, observed_at | G0 target identity |
| RND-003 | E4 live service configuration/linkage | F2, ≤5 min | service_id, workspace_id, repo identity, branch/ref, updatedAt | LINK-001; permission visibility |
| RND-004 | E4 deploy record + service identity | F3, ≤5 min | service_id, deploy_id, commit SHA, deploy status, observed_at | LINK-002; "latest successful" requires complete deploy listing |
| RND-005 | E4/E5 current deploy + runtime confirmation | F3, ≤60 sec before action/release decision | current service/deploy ID, runtime build identity, health evidence, interval | G8/G13/G15; deploy record alone insufficient |
| RND-006 | E6 owner-sanitized direct-service key-name export | F4, ≤5 min | service_id, DIRECT_SERVICE export digest, key names/secret flags only | G5/G9; direct API endpoint is prohibited because it returns values |
| RND-007 | E2/E4 linked group metadata + E6 owner-sanitized group key-name export | F4, ≤5 min | service_id, environment_group_id, LINKED_GROUP export digest, key names/secret flags only | G5/G9; if no owner export, PARTIAL |
| RND-008 | E6 complete package scan + reviewer receipt | F6, exact package digest | scanner/policy version, sanitized package digest, detector summary | G5/G9; no values or value hashes |
| RND-009 | E4 sanitized runtime config/project-ref confirmation | F3, ≤5 min | service_id, exact Supabase project_ref, source field and redaction receipt | LINK-003; source .env example insufficient |
| RND-010 | E4 current service metadata | F2, ≤5 min | service_id, workspace_id, plan/region/runtime, updatedAt | G0/G8; missing conditional fields remain explicit |

Render direct-service and linked-group key-name inventories both require owner-sanitized exports. Neither variable endpoint may be called under the no-secret-value policy. If either export is unavailable, its claim remains PARTIALLY_SUPPORTED; do not broaden token scope or export values to close it.

## 6. Claim-specific matrix — Supabase and database

| Claim | Minimum evidence | Freshness | Required anchors | Dependencies / closure |
|---|---|---|---|---|
| DB-001 | E0 pinned config/env example | F0 | commit/tree/path/blob SHA; redact any example values | source declaration only |
| DB-002 | E2 project metadata + owner-confirmed environment | F1, ≤15 min | project_ref, project identity, owner scope, observed_at | G0; source-declared ref insufficient |
| DB-003 | E0 Git migration file | F0 | project migration path, version/name, blob SHA, raw SHA-256 | source file identity |
| DB-004 | E4 provider migration history | F5, ≤15 min | project_ref, version/name set digest, observation time, endpoint scope | G6; no invented applied_at or remote checksum |
| DB-005 | E4 catalog-only metadata snapshot | F5, ≤15 min | project/database identity, query-set digest, schema fingerprint, interval | G6; application rows prohibited |
| DB-006 | E4 RLS/policy catalog metadata | F2/F5, ≤5 min before security-sensitive action; ≤15 min ordinary | table identity, RLS enabled/forced, policy metadata, query-set digest | G6; RLS enabled alone not row isolation proof |
| DB-007 | E4 role/membership/grant metadata | F2/F5, ≤5 min before action; ≤15 min ordinary | role IDs/names, attributes, membership edges, object grants | G4/G6; role name is not authority proof |
| DB-008 | E3 privilege graph + E5 negative permission tests under exact audit role | F6/F2; permission attestation ≤5 min, tests bound to role/config snapshot | role identity, memberships, effective privileges, BYPASSRLS, tested table set, query receipts | G4/G6; read-only transaction alone insufficient |
| DB-009 | E3 role/session attestation + E5 query/session receipt | F6/F5; session-bound | exact role, transaction read-only state, session/connection ID, query audit | G6; does not entail no row access |
| DB-010 | E4 function/schema metadata + migration history | F5, ≤15 min | function identity/definition digest, table/schema identity, migration set | G6; source migration alone insufficient |
| DB-011 | E4 provider pool mode + runtime application config | F3/F5, ≤5 min | project/database identity, pool mode, service runtime config digest | G6/LINK-003; no secret connection string |
| DB-012 | E6 complete artifact scan + allowlist/manual review | F6, exact package digest | source/sanitized digests, scanner/policy, review receipt | G5/G9; no student/application rows |

Critical no-row-data constraint: the built-in Supabase supabase_read_only_user is not a valid evidence role for DB-008/DB-012 because it reads all tables via pg_read_all_data and bypasses RLS. A narrower role or owner-sanitized export is required; otherwise the relevant claims stay PARTIAL/NOT_EVALUATED.

## 7. Claim-specific matrix — cross-provider and evidence integrity

| Claim | Minimum evidence | Freshness | Required anchors | Dependencies / closure |
|---|---|---|---|---|
| LINK-001 | E4 Render service repo linkage + E1 GitHub repository identity | F2/F1, ≤5/15 min | service_id, repository_id, canonical full_name, observation intervals | RND-003 + REP-001 |
| LINK-002 | E4 deploy record + E1 pinned GitHub commit/tree | F3/F0, ≤5 min for deploy state | deploy_id, service_id, exact full commit SHA, head/tree identity | RND-004 + REP-003/004 |
| LINK-003 | E4 sanitized runtime project-ref evidence + E2 Supabase project identity | F3/F1, ≤5/15 min | service_id, project_ref, runtime config digest, project identity | RND-009 + DB-002 |
| LINK-004 | E4 Supabase migration history + E0 source migration inventory + E4 catalog snapshot | F5/F0, ≤15 min | project_ref, versions/names, source blob digests, schema fingerprint and observation interval | DB-002/003/004/005; no SQL checksum equivalence claim |
| LINK-005 | E4 frontend project/deployment config + API resource identity | F3, ≤5 min | frontend deploy/project ID, API base URL projection, target service identity | requires separate frontend evidence source |
| LINK-006 | E3/E6 owner-confirmed resource mapping + independent identity review | F6; expiry/revocation at point of use | exact immutable IDs, owner scope, approval/confirmation digest | G0/G1/G2 |
| EVI-001 | E6 verifier digest receipt | F0 for immutable package digest | exact artifact bytes, algorithm, domain prefix, package digest | G9 |
| EVI-002 | E6 JCS canonicalizer receipt | F0 | RFC 8785 implementation/version, canonical bytes digest, official vector receipt | G9 |
| EVI-003 | E6 DSSE verification receipt | F0 for exact envelope; trust status separately F6 | payloadType, exact payload bytes, signatures, verifier receipt | G9; cryptographic validity only |
| EVI-004 | E6 trusted key-to-reviewer identity evidence | F6; revocation checked at review | trust root/version, key identity, reviewer identity and interval | G11 |
| EVI-005 | E6 reviewer authorization record | F6; check at review time | role/scope, reviewer identity, package digest, independence | G11 |
| EVI-006 | E6 authenticated owner approval event | F6; expiry/revocation at preflight | exact action/package digest, target IDs, allowed operations, expiry, nonce | G1/G2/G12/G13 |
| EVI-007 | E6 redaction scan + independent review | F6, package digest bound | scanner/policy, complete artifact set, sanitized package digest | G5/G9 |
| EVI-008 | E6 complete audit/action coverage + reviewer receipt | F6, exact bounded audit interval | all connected action surfaces, provider audit IDs, collector tool receipts | G5/G9; incomplete logs cannot prove no mutation |

## 8. Entailment and dependency graph

Only registered rules may derive one claim from another.

| Rule | Required source claims | Derived claim | Additional equality/scope condition |
|---|---|---|---|
| ENT-001 | REP-001 + RND-002 | LINK-001 candidate | repository and service identity scopes resolved |
| ENT-002 | RND-003 + REP-001 | LINK-001 supported | exact provider repository identity, not display-name-only |
| ENT-003 | REP-003 + RND-004 | LINK-002 supported | full commit SHA equality and same target service/deploy |
| ENT-004 | DB-002 + RND-009 | LINK-003 supported | exact project_ref equality and compatible observation intervals |
| ENT-005 | DB-003 + DB-004 + DB-005 | LINK-004 candidate | all source migration versions reconciled to provider history and schema snapshot; no remote SQL digest inference |
| ENT-006 | EVI-003 + EVI-004 + EVI-005 | package reviewer acceptance candidate | exact package digest, trusted identity and authorized reviewer scope |
| ENT-007 | EVI-006 + fresh G0/G3/G4/G6 evidence | G13 preflight candidate | approval still valid and exact action targets unchanged |
| ENT-008 | EVI-001 + EVI-002 + provenance closure | G9 integrity candidate | all files/records/artifacts included and exact manifest digest |

A candidate derivation is not automatically SUPPORTED. Each input claim must itself be supported, fresh, conflict-free and target-compatible. No generic transitive closure is permitted.

## 9. Gate evaluation matrix G0–G15

| Gate | Mandatory claims/evidence | Freshness requirement | Closure rule |
|---|---|---|---|
| G0 repository/provider baseline | REP-001–004, RND-002, DB-002, LINK-006 | F0 + F1/F6 | target IDs exact and owner scope confirmed |
| G1 owner identity | EVI-006 issuer/owner identity | F6 | authenticated authority proof; no inferred identity |
| G2 scope/action allowlist | manifest scope, target selectors, owner confirmation/approval | F6 | exact resource/action allowlist; no wildcard |
| G3 branch policy | REP-007/008/010 | F2 | classic protection, rulesets and active rules evaluated with visibility |
| G4 credential permissions | REP-009, CI-002/003, Render permission evidence, DB-007/008 | F6/F2 | least privilege proven; insufficient visibility remains OPEN |
| G5 verifier isolation/resource budget | EVI-001–008 plus sandbox/resource/redaction receipts | F6/F0 | exact build, limits, no prohibited data and audit coverage |
| G6 database persistence/security | DB-004–012 | F5/F2/F6 | project, migration, catalog, role, RLS, grants and pool claims supported |
| G7 executor/fencing | EVI-006 + action executor identity/lease/permission claims | F6 | action-specific fencing and credential scope proven |
| G8 remote recovery | RND-004/005, CI-004/005 and recovery/provider outcome evidence | F3/F0 | before/after anchors and independent recovery proof |
| G9 evidence package | EVI-001–005, EVI-007 and provenance graph closure | F0/F6 | digest/signature/redaction/provenance and schema valid |
| G10 formal verification | model/input/output digests and exhaustive verification receipt | F0 for artifacts; policy version current | independent model verification and scope limits accepted |
| G11 independent review | EVI-004/005 + exact package digest | F6 | authorized independent reviewer accepts exact package |
| G12 owner approval | EVI-006 | F6 | explicit action/package/target/expiry-bound approval |
| G13 fresh preflight | fresh REP/RND/DB/credential claims + approval revocation/expiry | F3/F2/F5/F6 | re-read immediately before action; all anchors unchanged |
| G14 action execution | G12 scope + G13 preflight + action-specific authorization | point-of-use | one-time exact action only; receipt required |
| G15 post-work acceptance | new source/provider/test evidence + independent review | new run/snapshot | independent after-state and no unintended side effects |

A gate is CLOSED only if every mandatory claim is SUPPORTED (and the required E6 review/approval state is present), no critical contradiction remains, all freshness rules pass and the evidence package is complete. NOT_EVALUATED, STALE, CONFLICT, REFUTED or PARTIALLY_SUPPORTED on a mandatory claim keeps the gate OPEN/BLOCKED.

ACCEPTED_RISK cannot close a factual claim, least-privilege requirement, privacy prohibition, owner authority requirement or hard safety gate.

## 10. Contradiction severity and propagation

### 10.1 Severity

- **S0 informational:** different snapshots/scopes or a normal state transition; preserve timeline.
- **S1 limited:** noncritical descriptive field disagreement; claim becomes PARTIALLY_SUPPORTED until reconciled.
- **S2 material:** same resource/claim/overlapping interval differs on a material configuration/policy field; claim CONFLICT and dependent gates blocked.
- **S3 critical:** identity, credential privilege, owner authority, secret/student-data exposure, migration/schema/security state or action outcome conflict; gate immediately BLOCKED and package may be REJECTED.

Severity is assigned from claim impact and gate dependency, not from the number of conflicting records.

### 10.2 Propagation

When a claim becomes STALE/CONFLICT/REFUTED:
1. preserve all original evidence records;
2. mark the claim evaluation with exact finding and evidence IDs;
3. traverse only registered dependent-claim edges;
4. invalidate dependent evaluations whose premises are no longer valid;
5. mark dependent gates OPEN/BLOCKED;
6. create a new acquisition run/package for revalidation;
7. retain the prior package as immutable historical evidence.

A new observation does not delete the earlier contradiction. Adjudication must explicitly state whether it is a transition, scope mismatch, visibility mismatch, corrected source, or unresolved conflict.

## 11. Prohibited entailments and gate bypasses

The following must fail closed:
- REP-005 → REP-009 (workflow YAML does not prove credential scope).
- REP-006/DB-003 → DB-004 (migration file does not prove applied migration).
- CI-001 → CI-003 (declared permissions do not prove effective token scope).
- CI-004 → CI-006 (run conclusion alone does not prove the relevant test suite passed).
- RND-004 → RND-005 (deploy commit does not prove currently serving revision).
- RND-006 → RND-007 (direct env inventory does not cover groups).
- DB-009 → DB-008 (read-only transaction does not prove no sensitive SELECT).
- DB-006 → safe row isolation (RLS flag alone is insufficient).
- EVI-003 → EVI-004/005/006 (signature validity does not prove identity, authorization or owner approval).
- EVI-005 → EVI-006 (reviewer acceptance does not authorize owner action).
- LINK-002 → runtime health/correctness.
- EVI-008 from incomplete action logs.
- ACCEPTED_RISK → closure of a factual or hard security gate.

## 12. Decision examples

| Situation | Claim result | Gate effect |
|---|---|---|
| Source migration exists; provider history not inspected | DB-003 SUPPORTED; DB-004 NOT_EVALUATED | G6 OPEN |
| Render direct env key list complete; group key list unavailable | RND-006 SUPPORTED; RND-007 PARTIALLY_SUPPORTED | G5/G9 OPEN if group inventory mandatory |
| GitHub branch protection returns 403 | REP-007 NOT_EVALUATED/NOT_VISIBLE | G3 OPEN |
| Ruleset list empty but parent inclusion unknown | REP-008 PARTIALLY_SUPPORTED | G3 OPEN |
| Render deploy is queued | RND-004 may be PARTIAL; RND-005 NOT_EVALUATED | G8/G13 OPEN |
| Deploy record says live but runtime build identity not observed | RND-004 SUPPORTED; RND-005 PARTIALLY_SUPPORTED | G8 not closed |
| DB migration history matches versions but catalog differs | DB-004 SUPPORTED; DB-005 CONFLICT/STALE | G6 BLOCKED |
| Signature valid but signer not in trust registry | EVI-003 SUPPORTED; EVI-004 REFUTED/NOT_EVALUATED | G9/G11 OPEN |
| Reviewer accepted package; owner approval absent | EVI-005 SUPPORTED; EVI-006 NOT_EVALUATED | G11 may close; G12 remains OPEN |
| Main ref moved after preflight | REP-003 STALE for G13 | G13 must repeat |
| Supabase metadata role has broad table read | DB-008 REFUTED for no-row-access claim | G4/G6 BLOCKED |

## 13. Required test matrix

Future tests only; no tests or fixtures created.

- every one of 54 claim IDs has a positive entailment fixture and at least one negative/prohibited-inference fixture;
- every claim requires exact resource identity and source method;
- every claim has a freshness-boundary test just below, at and above its policy threshold;
- clock uncertainty crossing a TTL boundary yields STALE/PARTIAL, not fresh;
- ETag/304 cannot refresh a claim whose endpoint/filter/permission context changed;
- a dependency anchor change invalidates all dependent claims/gates;
- NOT_EVALUATED is never interpreted as empty or false;
- every G0–G15 gate has one complete and one blocked scenario;
- one mandatory claim in CONFLICT blocks its dependent gate;
- ACCEPTED_RISK cannot close factual/security claims;
- reviewer approval cannot satisfy owner approval;
- package-level EVI-001–008 checks bind to exact package digest;
- no provider resource, credential, database, application row or production action is used in deterministic tests.

## 14. Proposed findings

New claim/gate findings, subject to global registry reconciliation:
- ENT001 — claim missing registered entailment rule.
- ENT002 — minimum evidence class not met.
- ENT003 — source/target/scope mismatch in composed claim.
- ENT004 — prohibited inference attempted.
- ENT005 — unsupported transitive inference.
- FRS001 — claim freshness policy missing.
- FRS002 — claim evidence stale at decision time.
- FRS003 — clock uncertainty crosses freshness boundary.
- FRS004 — dependency anchor changed without invalidation.
- FRS005 — freshness TTL treated as replacement for point-of-use preflight.
- GAT001 — gate closed with mandatory claim not SUPPORTED.
- GAT002 — ACCEPTED_RISK used to close factual/hard-security claim.
- GAT003 — reviewer attestation used as owner approval.
- GAT004 — gate dependency claim missing or stale.
- GAT005 — gate evidence from incompatible target/snapshot scopes.
- GAT006 — gate status inherited from a superseded package.

## 15. Open decisions and blockers

1. Owner/security approval of claim-specific numeric TTLs, including 60-second/5-minute/15-minute proposals.
2. Exact maximum clock uncertainty and collection interval per provider/claim.
3. Final mapping of every claim to E0–E6 and any required second independent source.
4. Whether selected claims require immediate re-read at action admission or only preflight.
5. Exact severity-to-gate behavior for S1/S2/S3 contradictions.
6. Final owner/reviewer authority and trust-root registry.
7. Whether Render environment-group key-name inventory can be safely exported; otherwise RND-007 remains partial.
8. Whether Supabase metadata-only role can prove DB-008 without broader table visibility; otherwise use owner-sanitized metadata export and keep DB-008 unproven.
9. G10 formal verification acceptance oracle and scope.
10. Reconcile ENT/FRS/GAT findings with existing D-01 finding registry before implementation.

## 16. Current state and change boundary

- Documentation-only claim/freshness/gate matrix.
- No machine-readable claim registry, schema, verifier, freshness engine or gate engine created.
- No GitHub, Render or Supabase account/resource queried.
- No credential, provider export, DB role, migration, database row or secret accessed.
- No code, dependency, test, fixture, workflow, branch, PR, merge, database or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 17. Research references

- D-01 Batch 533 finite claim registry and E0–E6 entailment: architecture/538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md
- D-01 Batch 534 temporal/freshness protocol and initial TTL proposals: architecture/539-d01-g1a-evidence-freshness-snapshot-coherence-cross-provider-temporal-consistency-batch534.md
- D-01 Batch 544 readiness graph and G0–G15 gate dependencies: architecture/549-d01-g1a-full-readiness-dependency-graph-critical-path-owner-decision-package-batch544.md
- RFC 3339 timestamp semantics: https://www.rfc-editor.org/rfc/rfc3339.html
- GitHub REST conditional requests and 304 semantics: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- Supabase PostgreSQL roles and read-only role visibility: https://supabase.com/docs/guides/database/postgres/roles

## 18. Next batch

**Batch 559 — D-01 G1-A Claim Registry Consistency Audit, Gate Coverage and Contradiction/Freshness Rule Validation.**

- Independently reconcile all 54 claim definitions against Batch 553 provider record types, Batch 554 common fields, Batch 555 provider fields and Batch 557 snapshot classes.
- Find missing claim coverage, duplicate/overlapping claims, inconsistent minimum evidence classes and gate dependencies.
- Validate all G0–G15 gates have complete prerequisite chains and explicit fail-closed outcomes.
- Check whether existing TTL proposals and freshness classes contradict each other or leave claims without a policy.
- Documentation-only; no claim registry code, schema, verifier, provider access or implementation changes.
