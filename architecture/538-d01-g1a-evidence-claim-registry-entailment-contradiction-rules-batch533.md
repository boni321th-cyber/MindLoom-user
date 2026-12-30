# D-01 G1-A Evidence Claim Registry, Evidence-Class Entailment and Contradiction Resolution Rules — Batch 533

**Document ID:** MINDLOOM-ARCH-538  
**Research batch:** 533  
**Status:** IN_RESEARCH / DRAFT — claim semantics and adjudication protocol; no verifier or registry implementation  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–537  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The evidence schema from Batch 532 describes what an evidence record contains. It does not yet define exactly which factual claims that record is allowed to support. This batch introduces a finite claim registry and a conservative entailment model.

The key rule:

> Evidence supports only the narrow claim its method, scope, time and provenance establish. It must not be promoted into a broader claim merely because the result looks plausible.

Examples:
- A `render.yaml` file proves that a service is declared in source; it does not prove a live Render service exists.
- A migration file proves that SQL exists in the pinned repository; it does not prove it was applied to production.
- A workflow's `permissions` block proves the source-declared token permissions; it does not prove the effective job token permissions for every event.
- A read-only SQL transaction prevents many write operations; it does not prove the database role cannot read student data.
- A deployment record identifies the commit used by that deployment; it does not prove that the currently serving instance has not drifted or that the deployed behavior is correct.

The registry has four layers:
1. claim definition and exact proposition;
2. minimum evidence class and mandatory provenance;
3. entailment and prohibited inference rules;
4. contradiction, temporal freshness and adjudication.

## 2. Claim object

Each claim definition contains:
- `claim_id`: immutable identifier;
- `claim_version`;
- `domain`: REPOSITORY, GITHUB_POLICY, GITHUB_CI, RENDER, SUPABASE, DATABASE_SECURITY, CROSS_PROVIDER, EVIDENCE_PACKAGE, OWNER_AUTHORITY;
- `proposition`: narrow, testable statement;
- `target_selector`: resource identity fields required to scope the claim;
- `minimum_evidence_class`;
- `required_record_types`;
- `required_provenance`;
- `freshness_policy_id`;
- `allowed_inference_rules`;
- `prohibited_inferences`;
- `contradiction_group`;
- `closure_gate`;
- `owner_or_reviewer_role`.

Evidence record `claims[]` can reference only registered claim IDs. The record cannot define a new proposition in free text and self-assert that it supports it.

## 3. Evidence classes and entailment

| Class | What it can support | What it cannot support by itself |
|---|---|---|
| E0 SOURCE_DECLARED | source/config/migration/workflow declaration at a pinned commit | live provider state, applied migration, deployed behavior, effective permissions |
| E1 PUBLIC_METADATA | public repository/resource metadata observed from provider endpoint | authenticated private settings, full permission manifest, runtime secret/config values |
| E2 AUTHENTICATED_READ | resource fields returned to a connected principal within known request scope | absence of inaccessible settings, effective credential permissions unless explicitly attested |
| E3 PERMISSION_ATTESTATION | exact principal/credential permission scope and expiry, with owner/admin provenance | runtime isolation, deployed configuration, actual behavior |
| E4 RUNTIME_CONFIGURATION | active provider/service/database configuration at an identified revision/time | correctness under load, security behavior not exercised, future state |
| E5 BEHAVIORAL_RESULT | behavior under a controlled protocol and recorded environment | all untested paths, future config, universal correctness |
| E6 INDEPENDENT_ACCEPTANCE | independent reviewer acceptance of exact evidence/package digest | owner action authorization unless that exact approval event is separately represented |

### 3.1 Monotonic evidence rule
A lower evidence class cannot entail a higher-class claim:
- E0 cannot entail E4;
- E1 cannot entail E3;
- E2 cannot entail that the credential is read-only;
- E3 cannot entail E5;
- E5 cannot entail E6;
- E6 review cannot entail G12 owner approval.

### 3.2 Same-class does not mean same-scope
Two E4 records may refer to different services, environments, deployment revisions or timestamps. Evidence class alone does not establish that they are comparable.

### 3.3 Evidence strength is claim-specific
Some claims require multiple independent records. For example, "deployed from the intended repository commit" requires both:
- provider deployment record with deployed commit SHA;
- provider service linkage record identifying the repository and branch/ref.

Neither record alone proves the whole relationship.

## 4. Finite claim registry

### 4.1 Repository identity and source claims

| Claim | Proposition | Minimum class | Required evidence |
|---|---|---:|---|
| REP-001 | The target GitHub repository has the specified immutable repository ID/full name. | E1 | repository metadata |
| REP-002 | The repository default branch is the stated branch at observation time. | E1 | repository metadata |
| REP-003 | The observed branch ref resolved to the stated commit SHA and tree SHA. | E1 | branch ref + commit/tree response |
| REP-004 | The specified file blob exists at the frozen commit. | E0/E1 | commit/tree/blob path + blob SHA |
| REP-005 | The source workflow file declares the stated permission block. | E0 | pinned workflow blob |
| REP-006 | The source migration file declares the stated SQL operation. | E0 | pinned migration blob |
| REP-007 | Branch protection settings returned by GitHub match the captured values. | E2 | authenticated branch protection GET + complete response |
| REP-008 | The repository rulesets returned by GitHub match the captured values. | E2 | authenticated ruleset GET + complete pagination |
| REP-009 | The connected GitHub credential has only the stated repository permissions. | E3 | exact App/PAT permission manifest + installation/repo scope |
| REP-010 | The branch protection policy is currently active for the target branch. | E2 | active rules/protection read + branch identity + timestamp |

Prohibited:
- REP-005 does not entail REP-009.
- REP-006 does not entail that the migration has been applied.
- An empty ruleset response does not entail absence unless endpoint scope and pagination are complete.
- A `protected=false` branch field does not replace a complete policy read when that read is inaccessible or scope-limited.

### 4.2 GitHub Actions and CI claims

| Claim | Proposition | Minimum class | Required evidence |
|---|---|---:|---|
| CI-001 | The workflow YAML declares the stated permissions. | E0 | workflow blob SHA |
| CI-002 | Repository-level Actions default token policy is the stated value. | E2 | Actions permissions GET |
| CI-003 | The effective token permissions for a specific run/job are the stated values. | E3 | provider-attested effective permission receipt for that run/job |
| CI-004 | A specific workflow run completed with the stated conclusion. | E2 | run metadata + run ID + attempt |
| CI-005 | The named jobs completed with the stated conclusions. | E2 | job metadata + pagination |
| CI-006 | A test suite passed on the pinned commit under the stated environment. | E5 | run/job receipt, commit SHA, environment, exact test command and result |
| CI-007 | A live provider benchmark was executed. | E5 | workflow run receipt, provider/model, budget and sanitized benchmark report |
| CI-008 | A workflow was not dispatched during the audit window. | E6 | complete action/audit event coverage + signed reviewer receipt |

Prohibited:
- CI-001 does not entail CI-002 or CI-003.
- CI-004 does not entail CI-006 unless the relevant job and test result are present.
- A passing unit test does not entail production behavior.
- A workflow_dispatch definition does not entail a dispatch occurred.
- Absence of a run in a partial run listing does not prove no run occurred.

### 4.3 Render claims

| Claim | Proposition | Minimum class | Required evidence |
|---|---|---:|---|
| RND-001 | The repository declares a Render service with the stated configuration. | E0 | pinned render.yaml |
| RND-002 | A Render service with the stated resource ID exists in the confirmed workspace. | E2 | workspace + service metadata |
| RND-003 | The service is linked to the specified GitHub repository and branch/ref. | E4 | live service config/provider linkage |
| RND-004 | The latest successful deployment used the stated commit SHA. | E4 | deployment record + service identity |
| RND-005 | The currently serving deployment is the stated deployment/revision. | E4/E5 | current service/deploy state + runtime confirmation |
| RND-006 | The direct service environment contains the listed key names. | E2/E4 | key-name-only inventory + service ID |
| RND-007 | Linked environment groups contain the listed key names. | E2/E4 | group linkage + key-name-only group inventory |
| RND-008 | No environment variable value was captured into the evidence package. | E6 | redaction scan + package digest + reviewer |
| RND-009 | The service uses the stated Supabase project ref. | E4 | runtime configuration metadata or provider-safe ref confirmation |
| RND-010 | Render plan/region/runtime are the stated live values. | E4 | current service metadata |

Prohibited:
- RND-001 does not entail RND-002.
- RND-002 does not entail RND-003.
- RND-004 does not entail RND-005.
- RND-006 does not entail RND-007 because linked groups are separate.
- Presence of a key name does not entail the key value is valid or that the application uses it.
- A matching service name does not entail repository linkage.

### 4.4 Supabase and database claims

| Claim | Proposition | Minimum class | Required evidence |
|---|---|---:|---|
| DB-001 | The repository declares the stated Supabase project ref/URL. | E0 | pinned config/env example |
| DB-002 | The target live Supabase project has the stated project ref. | E2 | provider project metadata + owner-confirmed environment |
| DB-003 | The repository contains the stated migration file and digest. | E0 | pinned Git tree/blob |
| DB-004 | The migration is recorded as applied to the target project. | E4 | provider migration history + exact project ref |
| DB-005 | The live database catalog has the stated schema/object definitions. | E4 | catalog-only query/export + DB identity |
| DB-006 | The stated table has RLS enabled/forced and the captured policies. | E4 | pg_catalog/policy metadata |
| DB-007 | The stated role has the captured role attributes and memberships. | E4 | role catalog + membership/grant report |
| DB-008 | The database audit role cannot read application/student rows. | E3/E5 | privilege graph + negative permission tests under exact role |
| DB-009 | The database audit session was read-only. | E3/E5 | role attestation + session transaction state + query audit |
| DB-010 | The application rate-limit RPC uses the stated table/schema/function version. | E4 | function definition + migration state + schema identity |
| DB-011 | The database pool mode and application pool settings match the captured values. | E4 | provider connection mode + service runtime config |
| DB-012 | No student/application row data was included in the evidence package. | E6 | artifact scan + allowlist review + signed receipt |

Prohibited:
- DB-003 does not entail DB-004.
- DB-004 does not entail DB-005 if manual changes or failed migration state exist.
- DB-006 does not entail effective row isolation without policy evaluation.
- DB-009 does not entail DB-008; read-only transactions can still read sensitive rows.
- A role named `read_only` does not entail DB-008.
- A schema dump without migration history does not entail which migration produced it.
- A successful CI migration test does not entail production migration success.

### 4.5 Cross-provider linkage claims

| Claim | Proposition | Minimum class | Required evidence |
|---|---|---:|---|
| LINK-001 | The live Render service is linked to the intended GitHub repository. | E4 | service provider linkage + repo identity |
| LINK-002 | The active Render deployment was built from the stated GitHub commit. | E4 | deploy record + exact SHA |
| LINK-003 | The Render service points to the intended Supabase project. | E4 | sanitized runtime config/project ref |
| LINK-004 | The live Supabase migration state corresponds to the frozen source migration set. | E4 | project identity + migration history + source digests |
| LINK-005 | The frontend production deployment points to the stated API base URL. | E4 | frontend project/deployment runtime config |
| LINK-006 | All provider resources belong to the owner-approved target account/workspace/project set. | E3/E6 | owner-confirmed resource mapping + independent identity review |

Prohibited:
- same project/service name does not prove resource identity;
- shared region does not prove account linkage;
- matching Supabase project ref in `.env.example` does not prove live Render config;
- matching commit SHA does not prove the same branch or deployment environment;
- owner statement alone does not replace provider resource IDs where provider evidence is available.

### 4.6 Evidence integrity and authority claims

| Claim | Proposition | Minimum class | Required evidence |
|---|---|---:|---|
| EVI-001 | Every package artifact digest matches the exact artifact bytes. | E6 | verifier receipt |
| EVI-002 | The manifest is canonical under the declared JCS version. | E6 | canonicalizer receipt + byte equality |
| EVI-003 | The manifest signature is cryptographically valid. | E6 | DSSE verification receipt |
| EVI-004 | The signing key maps to the stated reviewer identity under the trust policy. | E6 | trust-store identity + certificate/key evidence |
| EVI-005 | The reviewer is authorized to accept the evidence package. | E6 | reviewer role/authorization record |
| EVI-006 | The owner explicitly approved the exact action scope/package/baseline and expiry. | E6 + G12 approval event | authenticated owner approval record |
| EVI-007 | The package contains no prohibited secret or student data. | E6 | redaction scan + independent reviewer receipt |
| EVI-008 | Evidence acquisition did not perform a provider mutation. | E6 | complete audit coverage + tool/action receipts |

Prohibited:
- EVI-003 does not entail EVI-004.
- EVI-004 does not entail EVI-005.
- EVI-005 does not entail EVI-006.
- a valid signature does not prove a factual claim is true;
- no recorded mutation in an incomplete audit trail does not entail EVI-008.

## 5. Claim entailment graph

Each claim has explicit prerequisites. The verifier may evaluate only registered rules.

Examples:
- LINK-002 requires RND-004 plus REP-003 and a direct equality match on the full commit SHA.
- LINK-004 requires DB-002, DB-004 and REP-006 for every migration in the frozen set, plus a complete applied-history listing.
- DB-008 requires DB-007 and a controlled E5 denial test; a schema-only report cannot prove it.
- EVI-006 requires an authenticated approval event bound to the exact package digest, action allowlist, repository baseline, expiration and revocation state.

No generic transitive inference is allowed. If A supports B and B supports C, the verifier may infer C only if the claim registry explicitly declares that composed rule and all intermediate scope/time constraints match.

## 6. Prohibited inference catalogue

| Rule | Invalid inference | Reason |
|---|---|---|
| PI-001 | Source YAML → live provider configuration | source and runtime are distinct evidence domains |
| PI-002 | Migration file → migration applied | applied history is provider state |
| PI-003 | Workflow YAML permission → effective token scope | repository/event/job policy can alter effective scope |
| PI-004 | Read-only transaction → no sensitive data access | SELECT remains possible |
| PI-005 | Role name "read_only" → non-BYPASSRLS | role attributes/memberships determine effective access |
| PI-006 | HTTP 403 → policy absent | access denied is not empty configuration |
| PI-007 | Empty first page → empty full resource set | pagination may be incomplete |
| PI-008 | Same resource name → same provider resource | names are not immutable identifiers |
| PI-009 | Latest main commit → deployed commit | deployment can lag or use another ref |
| PI-010 | Successful CI → production correctness | environment and behavior differ |
| PI-011 | Valid signature → factual truth | signature authenticates bytes only |
| PI-012 | Reviewer acceptance → owner action approval | separate authority gates |
| PI-013 | No secret value in manifest → no secret was accessed | package redaction and source access are different claims |
| PI-014 | No audit log entry → no action occurred | log coverage/retention may be incomplete |
| PI-015 | RLS enabled → all tables protected correctly | grants/policies/function/view semantics matter |
| PI-016 | Service-level env key list → linked-group inventory complete | group variables are separate |
| PI-017 | Deployment record → currently serving revision | rollout/instance state may differ |
| PI-018 | Provider migration history → no schema drift | manual DDL and failed/partial changes can exist |

## 7. Contradiction model

### 7.1 Contradiction identity
Two records contradict only if they refer to:
- the same claim ID and claim version;
- the same target resource identity;
- overlapping validity/observation intervals;
- compatible environment and scope;
- comparable semantic field values.

If any dimension differs, records may represent different snapshots rather than a contradiction.

### 7.2 Contradiction categories
- C0 — exact value conflict;
- C1 — identity conflict (same name, different immutable IDs);
- C2 — temporal conflict (older vs newer state);
- C3 — source/runtime divergence;
- C4 — partial coverage (one source omits fields);
- C5 — permission/scope conflict;
- C6 — semantic conflict (same raw data, different interpretation);
- C7 — provenance conflict (same evidence ID, different digest);
- C8 — behavioral/config conflict (observed behavior differs from declared configuration).

### 7.3 Resolution policy
1. Preserve both records and their digests.
2. Determine whether target identity and observation intervals match.
3. Determine whether the conflict is between different claim domains (for example, source-declared vs runtime).
4. Apply only the explicit claim-specific resolution rule.
5. If no rule resolves it, set claim status CONFLICT and block dependent gates.
6. Record adjudicator, rationale and exact evidence IDs.
7. Never delete or rewrite the losing evidence record.

### 7.4 Precedence is not a universal ranking
A newer E4 provider response may establish the current live state, while an E0 source file still accurately establishes what the repository declares. They are not necessarily contradictory; they answer different claims.

For the same claim and same target:
- provider-attested current state may supersede an older observation only when its revision/time is newer and the provider response is complete;
- an E5 behavioral failure is not dismissed merely because E4 configuration appears correct;
- an owner statement cannot override immutable provider IDs or cryptographic digest mismatch;
- a provider API response cannot override a cryptographically verified source commit's contents.

## 8. Temporal freshness policy

Freshness is claim-specific, not one global TTL.

| Claim family | Immutable or mutable? | Freshness rule |
|---|---|---|
| Repository blob/commit digest | immutable | no expiry; ref mapping is a separate mutable claim |
| Main branch pointer | mutable | re-read at collection start/end; action preflight requires a fresh re-read |
| Branch protection/rulesets | mutable | timestamped read; re-read before action admission |
| Actions run result | immutable per run attempt | no expiry for historical result; latest-run claim requires fresh listing |
| Render service config | mutable | timestamped observation; re-read before deployment/action |
| Render active deployment | mutable | deployment and live instance state re-read before action |
| Environment key names | mutable | timestamped; no value freshness claim |
| Supabase migration history | append/update history | re-read at package boundary; reconcile to exact project |
| Database schema/roles/RLS | mutable | snapshot timestamp and schema revision; re-read before any action depending on it |
| Provider credential permissions | mutable/revocable | attest at acquisition and immediately before action; expiry/revocation checked |
| Owner approval | mutable/expiring | exact package digest, scope, expiry and revocation checked at preflight |

Suggested initial operational freshness limits for future implementation:
- action preflight repository ref: <= 60 seconds old;
- provider credential permission attestation: <= 5 minutes old;
- service/deployment state: <= 5 minutes old;
- database project/schema/migration identity: <= 15 minutes old;
- historical immutable artifact digests: no expiry.

These are conservative design proposals, not measured guarantees. They require owner/security review and should be configurable by gate. A TTL never replaces a mandatory immediate pre-action read.

## 9. Claim status state machine

Allowed statuses:
- UNASSESSED;
- SUPPORTED;
- PARTIALLY_SUPPORTED;
- NOT_EVALUATED;
- STALE;
- CONFLICT;
- REFUTED;
- ACCEPTED_RISK (only for residual risk, never factual truth);
- VERIFIED_BY_REVIEW (E6 acceptance only).

Transitions:
- UNASSESSED → SUPPORTED only when minimum evidence and all provenance requirements pass.
- SUPPORTED → STALE when freshness expires or a dependency changes.
- SUPPORTED → CONFLICT when a comparable contradictory record appears.
- PARTIALLY_SUPPORTED → SUPPORTED only after missing required evidence arrives.
- CONFLICT → SUPPORTED/REFUTED only after a documented adjudication with new evidence.
- NOT_EVALUATED is never treated as false or true.
- ACCEPTED_RISK cannot close a factual claim or hard security gate.
- VERIFIED_BY_REVIEW applies to acceptance of a package digest, not the truth of every underlying claim.

## 10. Gate mapping

| Gate | Mandatory claim groups |
|---|---|
| G0 repository/provider baseline | REP-001–004, RND-002, DB-002, LINK-006 |
| G1 owner identity | EVI-006 signer/owner identity proof |
| G2 scope/action allowlist | manifest scope + claim target selectors + owner approval |
| G3 branch policy | REP-007, REP-008, REP-010 |
| G4 credential permissions | REP-009, RND permission attestation, DB role privilege evidence |
| G5 verifier isolation/resource budget | EVI-001–008 plus runtime sandbox evidence |
| G6 database persistence/security | DB-004–012 |
| G7 action executor/fencing | EVI-006 plus executor-specific credential/lease claims |
| G8 remote recovery | RND-004/005, CI-004/005 and provider outcome/reconciliation claims |
| G9 evidence package | EVI-001–005, EVI-007, provenance graph completeness |
| G10 formal verification | model input/output digests and exhaustive verification receipt |
| G11 independent review | EVI-004/005 + exact package digest |
| G12 owner approval | EVI-006 |
| G13 fresh preflight | fresh REP/RND/DB/credential claims + approval expiry/revocation |
| G14 action execution | explicit G12 scope and action-specific authorization |
| G15 post-work acceptance | new immutable source/provider/test evidence and independent review |

A gate cannot close by counting supported claims if one mandatory claim is NOT_EVALUATED, STALE, CONFLICT or REFUTED.

## 11. Adversarial claim tests

- [ ] A source YAML record cannot satisfy a live Render configuration claim.
- [ ] A migration file cannot satisfy an applied migration claim.
- [ ] An empty first page cannot satisfy a complete inventory claim.
- [ ] A 403 cannot satisfy an absence claim.
- [ ] A deployment commit and main commit mismatch is represented as lag/divergence, not silently overwritten.
- [ ] A service name collision across workspaces is an identity conflict.
- [ ] A Supabase read-only role with BYPASSRLS fails DB-008.
- [ ] A read-only transaction that can SELECT a student table fails DB-008.
- [ ] A passing unit test cannot satisfy a production runtime claim.
- [ ] A valid signature from an unauthorized key fails EVI-005.
- [ ] An authorized reviewer signature cannot satisfy EVI-006 owner approval.
- [ ] An older provider observation becomes STALE after a dependency revision change.
- [ ] A complete new observation does not erase historical evidence.
- [ ] A contradictory E5 behavioral result is not overridden by a plausible E4 config record.
- [ ] Unknown claims are rejected rather than inferred from free text.

## 12. Acceptance criteria

- [ ] Every claim used by a gate has a finite registry entry.
- [ ] Each claim has exact scope, minimum evidence class and required provenance.
- [ ] E0–E6 entailment is conservative and claim-specific.
- [ ] All PI-001–PI-018 invalid inferences are blocked.
- [ ] Contradictions preserve both evidence records and block dependent gates.
- [ ] Freshness policies are per claim family and dependency-aware.
- [ ] NOT_EVALUATED is not treated as false/absent.
- [ ] Reviewer acceptance and owner approval remain separate claims.
- [ ] Every G0–G15 gate maps to mandatory claim groups.
- [ ] No verifier, schema code, provider action or implementation is created.

## 13. Current state

- Documentation-only claim registry and evidence adjudication protocol.
- No machine-readable registry or verifier implementation created.
- No provider account, credential, database, workflow or secret accessed.
- No repository source, branch, PR, merge, database, deployment or permissions changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 534 — D-01 G1-A Evidence Freshness, Snapshot Coherence and Cross-Provider Temporal Consistency Protocol.**

- Define coherent snapshot windows across GitHub, Render and Supabase.
- Specify provider-specific observation clocks, ordering and skew handling.
- Define dependency-aware staleness propagation and re-acquisition boundaries.
- Specify deployment lag, rolling instances and migration/application timing cases.
- Documentation-only; no provider reads, verifier implementation or action execution.
