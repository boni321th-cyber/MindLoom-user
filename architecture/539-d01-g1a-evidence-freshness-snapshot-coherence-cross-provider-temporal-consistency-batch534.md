# D-01 G1-A Evidence Freshness, Snapshot Coherence and Cross-Provider Temporal Consistency Protocol — Batch 534

**Document ID:** MINDLOOM-ARCH-539  
**Research batch:** 534  
**Status:** IN_RESEARCH / DRAFT — temporal consistency protocol; no provider access or verifier implementation  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–538  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

GitHub, Render and Supabase do not expose one shared atomic snapshot. Each provider has its own clocks, resource revisions, event timestamps, eventual-consistency behavior and pagination boundaries. Therefore a package collected across providers is not automatically a single point-in-time truth.

This batch defines a conservative protocol:
- distinguish event time, observation time, ingestion time and verifier time;
- preserve original provider timestamps and their time basis;
- attach clock-uncertainty bounds where available;
- never infer causal ordering from wall-clock timestamps alone when uncertainty intervals overlap;
- use immutable revision IDs/digests as primary identity and time as supporting metadata;
- bracket mutable provider reads with before/after anchor reads;
- restart affected evidence collection when a dependency changes;
- represent deployments, rolling instances and database migrations as a timeline rather than one boolean "current" state.

A coherent evidence package means every claim has a well-defined snapshot interval and every cross-provider relationship is supported within that interval. It does not mean all providers were read at the same instant.

## 2. Four different time dimensions

Every observation may contain the following:

| Field | Meaning | Example |
|---|---|---|
| `event_time` | When the provider says the underlying event occurred | deployment completed_at |
| `observed_at` | When the collector received/observed the response | local UTC timestamp |
| `ingested_at` | When the evidence package persisted the sanitized record | package writer timestamp |
| `verified_at` | When the offline verifier checked the record/package | verifier receipt timestamp |

Additional optional fields:
- `provider_created_at`;
- `provider_updated_at`;
- `provider_revision`;
- `request_started_at`;
- `response_received_at`;
- `source_clock_id`;
- `clock_uncertainty_ms`;
- `monotonic_elapsed_ns`;
- `timestamp_semantics` (EVENT, CREATED, UPDATED, DEPLOY_STARTED, DEPLOY_COMPLETED, MIGRATION_APPLIED, OBSERVED, UNKNOWN).

Do not substitute one timestamp for another. A deployment's creation time is not its activation time. A migration file commit time is not its database application time. The collector's response receipt time is not the provider event time.

## 3. Timestamp representation and clock quality

### 3.1 Wire representation
- Use RFC 3339 timestamps with explicit UTC offset.
- Normalize verified instants to UTC for comparison, while preserving the exact original provider string.
- Prefer a `Z` UTC representation for normalized timestamps.
- Reject timezone-free timestamps for ordering claims.
- Preserve fractional-second precision exactly as supplied; do not invent precision.
- Store timestamps as strings in canonical evidence JSON to avoid floating-point timestamp conversion.
- Record unknown timezone/clock basis as UNKNOWN, not as UTC.

RFC 3339 defines an Internet timestamp profile with an explicit relationship to UTC and numeric offsets; RFC 9557 updates the interpretation of the `Z` convention. [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339.html) [RFC 9557](https://www.rfc-editor.org/rfc/rfc9557.html).

### 3.2 Clock synchronization
NTP is widely used to synchronize distributed system clocks, but synchronization is an estimate with offset, delay, jitter and error. A protocol must not assume all provider clocks are exact or share a single clock discipline. [RFC 5905 — NTPv4](https://www.rfc-editor.org/rfc/rfc5905.html).

Required fields:
- `clock_source`: PROVIDER, COLLECTOR, NTP_ATTESTED, UNKNOWN;
- `clock_uncertainty_ms`: non-negative measured bound if known, otherwise null;
- `clock_assurance_method`: provider contract, signed timestamp, NTP status or UNKNOWN;
- `clock_observed_at`: when clock quality was observed.

If uncertainty is unknown, the timestamp can still be displayed and used for rough ordering, but it cannot support a strict cross-provider happens-before proof.

### 3.3 Uncertainty intervals
For a timestamp (t) with known uncertainty (epsilon), represent the possible event interval:

[
I(t) = [t-epsilon,;t+epsilon]
]

A strict ordering claim (A prec B) is allowed only if:

[
operatorname{upper}(I(A)) < operatorname{lower}(I(B))
]

If the intervals overlap, the order is UNKNOWN. Do not break ties using lexical resource IDs, response order or local clock assumptions.

## 4. Snapshot coherence model

### 4.1 No global atomic snapshot
The protocol must never claim that a GitHub commit, Render deployment and Supabase migration state were read atomically. The package is a bounded collection window with explicit provider anchors.

Define:
- `collection_window_start`;
- `collection_window_end`;
- per-provider `snapshot_started_at` and `snapshot_completed_at`;
- per-provider immutable revision/anchor;
- `anchor_before`;
- `anchor_after`;
- `coherence_status`: COHERENT, COHERENT_WITHIN_BOUND, DRIFTED, PARTIAL, UNKNOWN.

### 4.2 Anchor-before / read / anchor-after
For each provider:
1. Read the smallest immutable/current-state anchor (for example, GitHub main SHA; Render active deployment ID; Supabase project ref and migration head).
2. Read the required resource details.
3. Read the anchor again.
4. Compare before and after.
5. If the anchor differs, mark dependent observations DRIFTED and reacquire.
6. If the provider offers no revision/anchor, record the weaker time-bounded observation and do not claim atomicity.

### 4.3 Cross-provider bracket
Recommended sequence:
1. GitHub main commit/tree anchor.
2. Render service/deploy anchor.
3. Supabase project/migration/schema anchor.
4. Detailed reads for each provider.
5. Re-read Supabase migration/schema anchor.
6. Re-read Render active deploy/service anchor.
7. Re-read GitHub main SHA/tree anchor.
8. Build the evidence graph only after all anchors are compared.

The exact order may change to minimize latency, but the start/end brackets are mandatory.

### 4.4 Coherence decision
- COHERENT: every required provider anchor is identical before/after, and every mutable claim has a complete response within its window.
- COHERENT_WITHIN_BOUND: provider revisions stable; timestamps have known uncertainty; collection interval is within the claim's allowed window.
- DRIFTED: at least one relevant anchor changed during collection.
- PARTIAL: some provider evidence missing, but no contradictory revision was observed.
- UNKNOWN: provider cannot expose a meaningful anchor or time basis.

Only COHERENT or explicitly approved COHERENT_WITHIN_BOUND snapshots may satisfy action-preflight evidence. DRIFTED/PARTIAL/UNKNOWN cannot close a hard gate.

## 5. Provider-specific temporal anchors

### 5.1 GitHub
Primary anchors:
- repository ID;
- main branch ref SHA;
- commit SHA;
- root tree SHA;
- blob SHA for each source file;
- workflow run ID + attempt number for CI evidence;
- ruleset/policy revision or observed_at if no immutable revision is exposed.

Rules:
- commit/tree/blob hashes are immutable source identity; branch ref is mutable.
- Git commit author/committer timestamps are claims in commit metadata, not a trusted provider observation clock.
- a main ref changing during the collection invalidates branch-relative claims; immutable blob evidence remains valid for the exact old commit.
- a workflow run ID is immutable for that run attempt; "latest run" is a mutable listing claim.
- record event, created, updated and completion times separately where exposed.

### 5.2 Render
Primary anchors:
- confirmed workspace ID;
- service ID;
- service config revision/updated_at if exposed;
- deployment ID;
- deploy commit SHA;
- deploy state and completed_at;
- active/serving instance state if exposed.

Rules:
- a service config can change without a new Git commit;
- a deploy can complete while the previous deployment is still draining;
- a rolling release can have multiple instance generations serving concurrently;
- a deployment record is not automatically proof that every request is handled by that revision;
- if per-instance rollout state is not available, narrow the claim to "Render reports deployment X as current/active" and do not claim all instances have converged.

### 5.3 Supabase/PostgreSQL
Primary anchors:
- project ref and environment;
- migration history head;
- migration version/checksum list;
- schema/catalog fingerprint;
- database engine/version;
- relevant role/grant/RLS/function definition fingerprint.

Rules:
- migration file commit time is not migration applied time;
- migration history can advance while a Render deploy is still rolling out;
- manual DDL can cause schema fingerprint drift without a migration history change;
- a database schema fingerprint should be computed from an allowlisted metadata projection, not application row contents;
- role/policy state is mutable and must be timestamped separately from migration history.

### 5.4 Cross-provider event timeline
Each linked event includes:
- source event ID;
- provider resource ID;
- event type;
- event time and semantics;
- observation time;
- uncertainty interval;
- causal predecessor/successor evidence IDs if directly supported;
- source revision/digest.

Never infer a causal edge merely because timestamp A is numerically earlier than timestamp B when uncertainty intervals overlap or timestamp semantics differ.

## 6. Deployment and migration overlap

A common sequence:
1. GitHub commit C2 lands on main.
2. Render begins deployment D2 from C2.
3. Supabase migration M2 applies.
4. Some Render instances still serve D1.
5. D2 finishes and traffic shifts.
6. old instances drain.

A snapshot during steps 2–5 can contain:
- GitHub main = C2;
- Render deployment status = deploying or mixed;
- Supabase migration head = M2;
- live requests handled by D1 and D2 concurrently.

This is not necessarily a contradiction. It is a rollout interval.

Required claims:
- source commit identity;
- deployment state and commit;
- migration applied state;
- rollout/instance convergence state if available;
- compatibility assumptions for old and new application versions.

If instance convergence cannot be observed, the package must not claim "all traffic runs C2". It can only state the exact provider-reported deployment status and observation time.

## 7. Dependency-aware freshness and invalidation

Freshness is a graph property, not just a TTL. If a source node changes, all dependent claims become stale even if their timestamps are recent.

### 7.1 Dependency edges
- GitHub main SHA → source tree/blob manifest → workflow/source declarations.
- GitHub workflow blob → workflow declaration claims.
- GitHub Actions run → job/test result claims.
- Render service config revision → linked repo/ref and environment key-name claims.
- Render deploy ID/commit → deployment linkage and active-deploy claims.
- Supabase migration head → applied migration claims.
- Supabase schema fingerprint → schema/RLS/function/grant claims.
- Supabase role/grant fingerprint → DB privilege claims.
- Provider identity → all claims scoped to that provider resource.

### 7.2 Invalidation algorithm
When any anchor changes:
1. identify the changed evidence node;
2. traverse all downstream claim and relationship dependencies;
3. mark dependent claims STALE;
4. preserve the old evidence package unchanged;
5. reacquire only the affected dependency closure if the new snapshot can be coherently bracketed;
6. re-run semantic consistency and signature verification;
7. create a new package ID/digest; never overwrite the old package.

No partial package may inherit a previous package's COMPLETE status.

### 7.3 Freshness and revalidation
- immutable content hashes do not expire;
- mutable resource pointers expire based on claim-specific TTL and action preflight;
- credential permission attestations must be checked again before any action;
- owner approval must be rechecked for expiry/revocation and exact digest;
- a TTL passing does not automatically mean the resource changed; it means the evidence is no longer sufficient for a current-state claim.

## 8. Clock skew, timestamp anomalies and ordering failures

Finding codes:
- TMP001 — timestamp lacks explicit offset/time basis;
- TMP002 — source clock uncertainty unknown;
- TMP003 — provider timestamp appears in the future beyond allowed uncertainty;
- TMP004 — event/observation/ingestion timestamps mislabelled;
- TMP005 — cross-provider uncertainty intervals overlap; ordering unknown;
- TMP006 — provider anchor changed during collection;
- TMP007 — mutable claim exceeds freshness policy;
- TMP008 — commit/deploy/migration sequence is inconsistent with claimed causal order;
- TMP009 — provider response order is mistaken for event order;
- TMP010 — rolling deployment convergence not established;
- TMP011 — database schema fingerprint changed without matching migration evidence;
- TMP012 — provider time is timezone-free or malformed;
- TMP013 — wall clock moved backward during collector session;
- TMP014 — pagination spans multiple provider revisions without snapshot guarantee.

### 8.1 Wall-clock rollback
The collector records:
- UTC wall-clock time;
- monotonic elapsed time for each request and collection interval;
- process start identifier;
- local clock health/offset evidence if available.

If wall-clock time moves backward or jumps beyond a configured threshold, mark affected observations TMP013 and do not compute a false sequence from wall-clock ordering.

### 8.2 Provider pagination
If a paginated listing is not snapshot-isolated:
- record first/last page times;
- record page cursor and item IDs;
- detect duplicate/missing IDs where provider semantics permit;
- re-fetch the anchor after the final page;
- if anchor changes or stable pagination cannot be demonstrated, mark TMP014 and PARTIAL/DRIFTED.

### 8.3 Future timestamps
A provider timestamp in the future is not automatically malicious. Compare against measured clock uncertainty and provider semantics. If outside the permitted bound, mark TMP003 and prevent it from supporting strict freshness/order claims.

## 9. Snapshot decision examples

| Situation | Result | Allowed claim |
|---|---|---|
| GitHub main SHA identical before/after; blobs pinned | COHERENT for source snapshot | exact commit/tree/blob identity |
| GitHub main changed during source scan | DRIFTED | immutable old-commit facts only |
| Render deployment changes between service read and final anchor | DRIFTED | preserve old deployment observation; reacquire |
| Supabase migration head unchanged but schema fingerprint changes | CONFLICT/TMP011 | manual schema drift suspected; no applied-state inference |
| GitHub commit time precedes Render deploy time with known clock bounds | ordered if intervals disjoint | deployment may be after that commit; still require exact commit SHA |
| Provider timestamps overlap uncertainty intervals | UNKNOWN order | no causal sequence claim |
| Render reports deployment active but no per-instance state | COHERENT_WITHIN_BOUND | provider-reported active deployment only |
| Supabase migration applied while Render deploy still rolling | COHERENT rollout window if both anchors stable | migration/deploy overlap; do not claim all instances migrated |
| Provider response 403 while other providers return 200 | PARTIAL | no absence claim for inaccessible resource |
| Pagination completes but provider anchor changed | DRIFTED | reacquire affected list |

## 10. Freshness policy versioning

Each claim's freshness policy includes:
- `policy_id`;
- `claim_id`;
- maximum age for ordinary evidence;
- maximum age for action preflight;
- required anchor-before/after check;
- whether event timestamp is required;
- maximum permitted clock uncertainty;
- revalidation dependencies;
- whether stale evidence may be retained for historical analysis;
- reviewer/owner approval.

Initial candidate values from Batch 533 (60 seconds for main ref preflight, 5 minutes for credentials and mutable service/deploy state, 15 minutes for database identity/schema) remain proposals. They must be measured against provider API latency, rate limits, expected deployment duration and actual operational risk before adoption.

## 11. Acceptance criteria

- [ ] Event, observation, ingestion and verification timestamps are separate.
- [ ] Original provider timestamp strings are preserved.
- [ ] UTC normalization follows RFC 3339 semantics; unknown time basis remains unknown.
- [ ] Clock uncertainty is represented explicitly.
- [ ] Cross-provider ordering requires non-overlapping uncertainty intervals or explicit causal evidence.
- [ ] GitHub/Render/Supabase anchors are read before and after collection.
- [ ] Mutable provider changes invalidate all dependent claims.
- [ ] Deployment rolling states and migration overlaps are represented as timelines.
- [ ] No claim that all instances serve a deployment without convergence evidence.
- [ ] Pagination consistency and drift are detected.
- [ ] Wall-clock rollback/future timestamp conditions are surfaced.
- [ ] A new package ID/digest is created after re-acquisition.
- [ ] No old COMPLETE status is inherited by a partial refresh.
- [ ] No provider access, schema implementation or action execution is performed in this batch.

## 12. Current state

- Documentation-only temporal consistency and snapshot coherence protocol.
- No provider account or resource accessed.
- No timestamp verifier, freshness engine or dependency invalidation implementation created.
- No credentials, secrets, database, workflow, branch, source, PR, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 535 — D-01 G1-A Cross-Provider Snapshot State Machine, Reconciliation and Recovery Matrix.**

- Define state machine transitions for acquisition, drift, retry, partial evidence, conflict and recovery.
- Specify retry idempotency, provider rate limits and backoff without turning unknown outcomes into success.
- Define reconciliation when GitHub, Render and Supabase snapshots cannot be made coherent.
- Specify package supersession, immutable history and safe restart boundaries.
- Documentation-only; no provider reads, retries, action execution or implementation.
