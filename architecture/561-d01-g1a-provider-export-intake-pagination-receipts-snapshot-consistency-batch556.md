# D-01 G1-A Provider Export Intake, Pagination Receipt and Snapshot-Consistency Protocol — Batch 556

**Document ID:** MINDLOOM-ARCH-561  
**Research batch:** 556  
**Status:** IN_RESEARCH / DRAFT — acquisition protocol; no provider access, exports or implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–560  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 555 defined provider-specific evidence records. This batch defines how to acquire provider data without confusing pagination completion with snapshot consistency.

The protocol separates five independent guarantees:

1. **Request completion:** every planned request completed or failed with a classified outcome.
2. **Pagination completion:** the provider's documented continuation mechanism reached its terminal state.
3. **Identity completeness:** every returned item has a valid unique identity within the selected scope.
4. **Snapshot coherence:** the underlying resource did not materially drift during collection, or drift is explicitly reported.
5. **Evidence completeness:** the exported projection contains all required fields visible under the approved permission profile.

A run may satisfy pagination completion but fail snapshot coherence. A 200 response may still be partial because permissions hide fields or because a parent inventory was excluded. No run is COMPLETE merely because the final page is empty.

## 2. Acquisition run model

Every provider acquisition is one immutable run with:
- run_id;
- provider and provider API version;
- acquisition plan digest;
- exact target resource IDs;
- endpoint/query set IDs;
- permission-profile reference and digest;
- start/end timestamps;
- run status;
- per-endpoint pagination receipts;
- per-resource anchor receipts;
- retry/rate-limit receipts;
- redaction/projection receipt;
- output evidence IDs and digests;
- final completeness decision.

No pages from separate run_ids may be concatenated into one COMPLETE inventory. A resumed run must either retain the same immutable run identity and all original page receipts, or start a new run and recollect the entire logical inventory. Do not resume from a cursor captured in a previous run unless the provider explicitly guarantees cursor stability across runs.

## 3. Pagination receipt schema proposal

Each paginated endpoint emits a distinct receipt.

| Field | Type | Requiredness | Meaning |
|---|---|---|---|
| pagination_receipt_id | ArtifactId | Always | Unique receipt identity |
| run_id | RunId | Always | One acquisition run |
| provider | enum | Always | GITHUB, RENDER or SUPABASE |
| endpoint_id | registered string | Always | Exact endpoint contract |
| api_version | string | Conditional | Required where API versioning exists |
| target_resource_id | string | Always | Exact immutable scope |
| request_filter_digest | Digest | Always | Digest of normalized filters, excluding credentials |
| page_size_requested | integer | Conditional | Requested limit |
| page_size_effective | integer | Conditional | Effective provider limit if known |
| page_count | integer | Always | Number of successful pages |
| item_count_total | integer | Always | Number of returned item envelopes |
| unique_item_count | integer | Always | Count after identity validation |
| cursor_mode | enum | Always | LINK_HEADER, CURSOR_TOKEN, PAGE_NUMBER, SINGLE_RESPONSE |
| cursor_chain_digest | Digest | Always | Digest of ordered continuation state, not raw cursor tokens |
| first_page_seen | boolean | Always | First page received |
| terminal_state_seen | boolean | Always | Provider-defined end reached |
| duplicate_cursor_detected | boolean | Always | Cursor repeated without valid progress |
| duplicate_item_ids | string[] | Always | Duplicate item identities, bounded and safe |
| failed_page_count | integer | Always | Failed page attempts |
| retry_count | integer | Always | Bounded retries |
| started_at / completed_at | timestamp | Conditional | Collection interval |
| pagination_status | enum | Always | COMPLETE, PARTIAL, FAILED, NOT_PAGINATED |
| limitations | string[] | Always | Known gaps |

Raw cursor values may be sensitive or bearer-like. Store only a keyed digest if correlation of opaque cursors is necessary; never log cursor tokens. For Render, a cursor is a provider pagination token and must be passed unchanged only to the same endpoint/resource scope. For GitHub, the continuation URL must be parsed and constrained to the expected GitHub API origin and endpoint family before following it.

## 4. Provider pagination state machines

### 4.1 GitHub REST Link-header pagination

Documented behavior:
- paginated responses expose a Link header with relation values such as next, prev, first and last;
- endpoints may omit Link when pagination is unsupported or all results fit in one response;
- most endpoints cap per_page at 100;
- if a caller requests above an endpoint maximum, GitHub may silently reduce the effective page size rather than returning an error.

Protocol:
1. Pin endpoint, API version, filters and requested per_page.
2. Request first page.
3. Parse the Link header according to HTTP link relation syntax; do not construct page URLs by assuming page numbers.
4. Follow rel=next only after validating scheme=https, host=api.github.com, repository/resource scope and endpoint family.
5. Keep filters/order stable across all pages.
6. Record response status, safe headers, item count and next-link presence.
7. Detect repeated next URLs and non-progressing pages.
8. Stop only when rel=next is absent on a successful terminal response.
9. If Link is absent on first response, classify as SINGLE_RESPONSE only if endpoint documentation confirms it is unpaginated or response contract establishes one-page completion.
10. If response is an error, malformed, rate-limited or cursor chain is ambiguous, do not mark COMPLETE.

Important:
- The requested per_page is not proof of effective per_page. Record documented maximum and observed item count.
- A missing rel=last does not imply truncation; rel=next is the continuation signal.
- GitHub docs recommend stable ordering when paging, because mutable sort orders can move records between pages.
- A stable sort does not provide a snapshot token; insertions/deletions may still shift page membership.

### 4.2 Render cursor pagination

Documented behavior:
- list endpoints use cursor pagination;
- limit defaults to 20 and maximum is 100;
- each item is returned with a cursor as a sibling to the resource object;
- the next request uses the cursor of the last resource returned in the previous response.

Protocol:
1. First request omits cursor and uses explicit limit.
2. Validate response envelope shape and that each cursor belongs to exactly one item.
3. Extract last item cursor; do not treat cursor as a resource field.
4. Request the same endpoint with identical filters/limit and the last cursor.
5. Record ordered cursor digests and item IDs.
6. Detect repeated cursor, cursor cycle, empty page with a cursor, duplicate item ID and page with no forward progress.
7. Terminal state is accepted only when the provider response contains no further cursor/continuation indication under the endpoint's documented response shape.
8. Do not infer that one page is complete merely because it contains fewer than limit items unless endpoint documentation explicitly defines that behavior.
9. Do not paginate the direct service environment-variable endpoint because it returns values and is outside the approved no-secret scope. Linked environment-group metadata has its own API cursor receipt. Owner-sanitized direct-service and group key-name exports use separate export-attestation receipts; there is no verified key-name-only variable API for either source.

### 4.3 Supabase Management API

The Management API has endpoint-specific response contracts; do not impose cursor pagination on endpoints that return a single complete project/migration response.

Protocol:
- inspect the exact endpoint specification for pagination parameters/headers before classifying it as paginated;
- if no pagination mechanism is documented, classify as SINGLE_RESPONSE and retain the exact endpoint contract and response-size boundary;
- if the response is too large, truncated by client/tool or exceeds the bounded parser, mark FAILED/PARTIAL rather than splitting it heuristically;
- record scoped token permissions, endpoint scope and rate-limit headers;
- treat 401/403 as auth/permission failure and 429 as rate-limit state, never as empty data;
- if a future endpoint introduces pagination, add a versioned endpoint adapter and dedicated receipt semantics before use.

The project migration history endpoint documents version/name entries; its response does not establish a cursor, applied-at timestamp or SQL checksum. The acquisition must not fabricate those fields.

## 5. Cursor and page validation

For every page:
- request target equals the planned endpoint and immutable resource scope;
- API version and filters match the run manifest;
- response body parses within byte/depth limits;
- expected collection envelope is present;
- item identity exists and is type-valid;
- no duplicate item identity within a snapshot unless endpoint contract explicitly allows repeated relation rows;
- continuation state is valid and makes progress;
- response status and safe rate-limit metadata are recorded;
- response is not silently truncated;
- raw provider body is redacted/projected before any persistent logging.

For every cursor:
- never expose raw token in user-visible output, logs, exception text or artifact;
- do not reuse across endpoint, resource, filters, API version or run;
- reject repeated cursor and cursor loops;
- enforce max page count, max total item count, max response bytes and max run duration;
- if cursor expires or provider rejects it, restart as a new run rather than stitching old and new pages.

## 6. Retry, rate-limit and backoff policy

### 6.1 Retryable conditions

Potentially retryable:
- network connection reset/timeout before a response;
- transient 5xx;
- provider 429;
- provider-documented temporary unavailable response.

Not automatically retryable:
- 400 malformed request;
- 401 invalid/missing authentication;
- 403 permission/scope denial;
- 404 resource/endpoint result requiring interpretation;
- 409 or conflict response;
- 422 validation error;
- schema-invalid response;
- cursor loop or identity conflict.

### 6.2 Retry receipt

Record:
- attempt number;
- safe response class/status;
- retry reason code;
- Retry-After / rate-limit reset metadata where exposed;
- chosen delay;
- backoff policy version;
- whether retry occurred in same run or forced a new run;
- terminal outcome.

Never record authorization headers or raw error payloads that may echo secrets.

### 6.3 Provider-specific rate-limit behavior

**GitHub**
- Respect Retry-After when present.
- If primary rate-limit remaining is zero, wait until x-ratelimit-reset.
- For secondary rate limits, honor Retry-After; otherwise wait at least one minute and increase delay exponentially after repeated failures.
- Avoid high concurrency and unnecessary polling; serialize requests per repository/resource where possible.
- Continuing requests while limited can lead to integration bans.

**Render**
- Observe RateLimit-Limit, RateLimit-Remaining and RateLimit-Reset when exposed.
- On 429, wait according to provider reset metadata and use bounded exponential backoff.
- A 403 insufficient_token_scope is not a rate limit; do not retry with broader permissions automatically.

**Supabase**
- Management API documents 120 requests/minute per user, per scope and per endpoint for standard endpoints, with special endpoint limits.
- Monitor X-RateLimit-Remaining and X-RateLimit-Reset.
- On 429, wait for reset and use bounded backoff.
- Scope limits are isolated by user/project-or-organization/endpoint; do not assume one project's quota describes another's.
- The documented rate limits are for the Management API host; project Data API traffic has a separate boundary.

### 6.4 Bounded retry defaults (proposal)

These are initial verifier safety limits, not provider guarantees:
- max attempts per page: 4 including first attempt;
- max total run duration: 15 minutes unless an owner-approved acquisition plan states otherwise;
- exponential backoff with full jitter for transient errors;
- never retry before provider-specified Retry-After/reset;
- after max attempts, mark page/run PARTIAL or FAILED and stop;
- do not run concurrent retries for the same endpoint/resource;
- no retry for permission/authentication errors without a separately authorized credential correction.

Tune only after observing actual provider limits and measured acquisition durations. Do not increase limits to conceal a provider or permission gap.

## 7. Snapshot consistency protocol

Pagination completion is not snapshot consistency. Providers may change resources while pages are being read.

### 7.1 Three consistency classes

| Class | Meaning | Allowed claim |
|---|---|---|
| S0 — Immutable snapshot | Source is content-addressed and immutable (Git commit/tree/blob) | Exact source snapshot identity |
| S1 — Anchored mutable snapshot | Provider exposes stable revision/ETag/update anchor that is rechecked | Snapshot coherent within anchor contract |
| S2 — Interval observation | No provider snapshot token/anchor; collection occurs over interval | Observed interval only; no atomic snapshot claim |

### 7.2 GitHub consistency

- Pin repository ID, commit SHA and tree SHA at run start.
- Acquire all source blobs by exact tree/blob identity, not branch name.
- Re-read the named branch ref only as a separate moving-ref observation; never let branch movement alter the frozen commit.
- If the branch moves during acquisition, the source snapshot remains valid for the pinned commit; record branch drift separately.
- For branch policy/rulesets/Actions state, capture observation interval and ETag/updated_at where exposed; no general atomic snapshot is assumed.
- If workflow run state changes between observations, record each observed status and do not overwrite history.

### 7.3 Render consistency

- Capture workspace/service/group IDs and service updated_at/config revision where exposed.
- Capture linked group IDs before and after direct/group environment inventories.
- Re-read service linkage and group updated_at after collecting env key names.
- Capture deploy identity/status before and after health or service-state checks.
- If service linkage, group revision or deploy state changes during collection, mark the affected record S2 interval-observation or PARTIAL; do not merge inconsistent pages into a single current-state claim.
- If provider offers no immutable revision/ETag, do not claim S1.

### 7.4 Supabase consistency

- Capture project_ref and project/database identity before metadata queries.
- Record migration history response digest and query-set version.
- Run catalog/security metadata queries in a read-only transaction where supported.
- Record query start/end and transaction isolation/read-only state.
- Recompute schema fingerprint after the metadata query set when safe and authorized; if it changes, mark schema snapshot drift.
- If no consistent snapshot is available across Management API and SQL metadata calls, represent them as interval observations and do not claim one atomic provider snapshot.
- Migration history and schema fingerprint are separate anchors; neither is a remote SQL checksum.

## 8. Cross-run isolation and export intake

- One run_id owns all pages and page receipts.
- A new run cannot import old cursors or append to an earlier export.
- A failed run can be retained for diagnostics only after secret-safe projection; it cannot be promoted to COMPLETE by adding a later page.
- A fresh run must repeat the complete logical acquisition scope.
- Export intake begins in quarantine with file type, byte size and archive bounds.
- Scan before parsing; reject archive traversal, symlink escape, decompression bombs and unexpected nested files.
- Parse strict UTF-8/JSON only after byte/type limits and duplicate-key controls.
- Project allowlisted fields into a sanitized evidence record; do not persist raw provider response bodies by default.
- Redaction receipt binds original artifact digest, sanitized artifact digest, scanner/policy version and detector counts without storing matched values.
- Retention period for raw quarantine material is OPEN and requires owner/privacy approval; default recommendation is ephemeral processing and deletion after receipt creation.

## 9. Failure-atomic artifact publication

A package is published only after all its evidence records, page receipts, redaction receipts, provenance references and digests validate.

Publication sequence:
1. Build package in a private temporary staging area.
2. Validate every page/record/artifact reference and expected count.
3. Reconcile run_id, endpoint scopes, cursor chains and snapshot anchors.
4. Run secret/data minimization scan over the complete package.
5. Canonicalize sanitized records and compute digests.
6. Verify manifest closure and schema bundle.
7. Write final manifest and verifier receipt.
8. Atomically publish the package pointer only after all checks pass.
9. If any step fails, do not replace the last accepted package pointer; retain a bounded diagnostic failure receipt only.

Never publish a mixture of current and stale records. Never overwrite an accepted package in place. Use immutable package IDs and content-addressed files.

## 10. State machine and final decision

Run state:
- CREATED
- ACQUIRING
- RETRY_WAIT
- VALIDATING
- REDACTING
- FINALIZING
- COMPLETE
- PARTIAL
- FAILED
- CANCELLED

Transition rules:
- CREATED → ACQUIRING only after scope and permission plan validation.
- ACQUIRING → RETRY_WAIT only for classified retryable failures.
- RETRY_WAIT → ACQUIRING only after provider reset/Retry-After and retry budget checks.
- ACQUIRING → VALIDATING only after every endpoint receipt is terminal.
- VALIDATING → REDACTING only after structural/provider checks pass.
- REDACTING → FINALIZING only after all required scans and review gates pass.
- FINALIZING → COMPLETE only after package closure and all mandatory claim prerequisites pass.
- Any terminal state is immutable; a retry starts a new run.
- Cancellation produces CANCELLED and never a COMPLETE package.

A PARTIAL package may be retained for audit diagnostics, but it cannot satisfy a COMPLETE gate.

## 11. Proposed finding codes

- PAG001 — missing/invalid pagination continuation metadata.
- PAG002 — repeated cursor or non-progressing page.
- PAG003 — duplicate item identity across pages.
- PAG004 — effective page-size uncertainty or silent truncation risk.
- PAG005 — failed page/retry budget exhausted.
- PAG006 — cursor reused across run/scope/endpoint.
- PAG007 — pagination receipt says complete but terminal state is unproven.
- PAG008 — response truncated or parser size limit reached.
- SNP001 — provider anchor changed during acquisition.
- SNP002 — no provider snapshot token; interval observation only.
- SNP003 — pages from different runs mixed.
- SNP004 — before/after resource linkage differs.
- SNP005 — Git ref moved while immutable commit snapshot remained pinned.
- SNP006 — database schema fingerprint changed during query interval.
- PUB001 — incomplete package attempted to replace accepted package.
- PUB002 — raw/unredacted artifact reached publication stage.
- PUB003 — stale or invalidated record included in current package.
- PUB004 — package manifest has dangling or mismatched artifact digest.

## 12. Acceptance test catalogue

Future tests only; no fixtures or tests created.

### Pagination
- GitHub next-link absent on documented single response;
- GitHub per_page above endpoint max silently reduced;
- GitHub Link header next URL host/path mismatch rejected;
- GitHub next URL repeats;
- stable order with insertion/deletion during paging;
- Render cursor taken from last item only;
- Render cursor repeated or empty page returns cursor;
- Render page contains duplicate resource ID;
- Supabase endpoint is single response and not incorrectly forced into cursor mode;
- response body exceeds byte cap.

### Retry
- Retry-After honored exactly;
- GitHub primary reset respected;
- GitHub secondary limit without Retry-After waits minimum and backs off;
- Render 403 insufficient scope is not retried as 429;
- Supabase 429 respects X-RateLimit-Reset;
- retry budget exhausted produces PARTIAL/FAILED;
- retries never mix different run IDs.

### Snapshot
- Git branch moves but pinned commit/tree remain stable;
- Git tree truncated blocks source completeness;
- Render service links to a different environment group mid-run;
- Render deploy changes state during observation;
- Supabase schema fingerprint changes during query window;
- Management API migration history and SQL catalog observation have different times and are not presented as atomic;
- source anchor mismatch invalidates dependent records.

### Publication
- secret detected after projection blocks publication;
- one missing page blocks COMPLETE;
- one dangling artifact digest blocks publication;
- final write failure leaves previous accepted package pointer unchanged;
- cancellation cannot transition to COMPLETE;
- PARTIAL package is never promoted by appending pages from a later run.

## 13. Open decisions and blockers

1. Provider endpoint-specific page limits and cursor/Link contracts must be pinned in endpoint registry.
2. GitHub ETag/conditional-request policy and stable sorting must be decided per endpoint.
3. Render endpoint response envelopes and cursor terminal semantics need versioned OpenAPI fixtures.
4. Supabase single-response limits and future pagination behavior need endpoint-specific verification.
5. Exact retry caps/duration must be measured against approved read-only acquisition scopes.
6. Snapshot anchor fields and freshness TTLs remain claim-specific owner decisions.
7. Quarantine retention and deletion evidence need privacy approval.
8. Atomic publication target and filesystem/object-store semantics remain implementation decisions.
9. No provider credentials or resource access is authorized by this protocol.

## 14. Current state and change boundary

- Documentation-only pagination, consistency and publication protocol.
- No GitHub, Render or Supabase account resource queried.
- No provider export, cursor, credential, environment value, database row or secret accessed.
- No schema, parser, scanner, test, fixture, dependency, lockfile, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Research references

- GitHub REST pagination: Link headers, per_page behavior and continuation: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
- GitHub REST best practices: stable sort, conditional requests and avoiding unstable page movement: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- GitHub REST rate limits: primary/secondary limits, Retry-After and exponential backoff: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- Render API pagination: cursor belongs to each returned item; next request uses last item's cursor; limit maximum 100: https://api-docs.render.com/reference/pagination
- Render service list: cursor/limit and 401/403/429 response classes: https://api-docs.render.com/reference/list-services
- Render direct service environment variables: linked environment-group variables are excluded: https://api-docs.render.com/reference/get-env-vars-for-service
- Supabase Management API authentication and rate limits: https://supabase.com/docs/reference/api/introduction
- Supabase migration history: documented version/name response: https://supabase.com/docs/reference/api/v1-list-migration-history

## 16. Next batch

**Batch 557 — D-01 G1-A Provider Snapshot Identity, Freshness, Drift and Contradiction Adjudication.**

- Define snapshot identity for immutable Git objects and mutable GitHub/Render/Supabase resources.
- Formalize freshness windows, clock uncertainty and stale/contradictory evidence handling.
- Specify source anchor precedence and before/after drift reconciliation.
- Define claim-specific coherence requirements across provider evidence.
- Documentation-only; no provider access, exports, credentials, schemas or implementation changes.
