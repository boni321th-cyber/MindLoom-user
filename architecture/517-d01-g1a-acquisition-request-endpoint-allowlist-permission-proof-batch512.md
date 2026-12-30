# D-01 G1-A Evidence Acquisition Request Schema, Endpoint Allowlist and Permission Proof — Batch 512

**Document ID:** MINDLOOM-ARCH-517  
**Research batch:** 512  
**Status:** IN_RESEARCH / DRAFT — request/permission contract; no token inspected or adapter created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–516  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 510 defined a read-only provider acquisition adapter; Batch 511 defined cross-source consistency. This batch specifies the typed request that the adapter accepts, the endpoint/method allowlist, and how read-only permission claims must be proven.

A GET-only code path does not prove the credential itself is read-only. Conversely, a read-only token does not make an adapter safe if it can follow arbitrary URLs or invoke mutative endpoints. Both controls are required:
1. capability-restricted credential permissions;
2. application-level endpoint/method/host allowlisting.

No token was inspected, permission was changed, endpoint called or adapter created in this batch.

## 2. Acquisition request contract

A request is immutable and scoped to one repository and one evidence purpose.

Required fields:
- request_schema_version;
- request_id;
- repository_id;
- canonical_repository_name;
- stage_id;
- evidence_purpose;
- requested_resource_classes;
- expected_base_commit_sha;
- expected_scope_digest;
- requested_paths (explicit allowlist; empty only where no file paths are needed);
- requested_workflow_ids/paths (explicit allowlist where CI evidence is needed);
- requested_run_ids/attempts (when known);
- api_version;
- maximum_response_bytes;
- maximum_artifact_count;
- pagination_policy;
- request_expiry;
- requester_actor_reference;
- request_digest.

Optional fields:
- expected_branch_ref;
- prior_snapshot_session_id;
- conditional_etag;
- prior_verified_artifact_digests;
- explicit external reference IDs.

The request must not contain:
- arbitrary free-form URL;
- arbitrary HTTP method;
- raw token or authorization header;
- shell command;
- callback URL;
- write/dispatch/cancel action;
- unbounded page count or response size.

## 3. Resource-class enum

| Class | Resource | Expected identity |
|---|---|---|
| REPO_METADATA | repository identity/default branch metadata | repository ID |
| REF | exact branch/tag ref | full ref + target SHA |
| COMMIT | Git commit object | commit SHA |
| TREE | Git tree | tree SHA |
| BLOB | source/test/workflow file blob | blob SHA + path/mode |
| WORKFLOW | workflow definition metadata | workflow ID/path |
| WORKFLOW_RUN | run metadata | run ID + attempt + head SHA |
| WORKFLOW_JOB | job metadata | job ID + run ID |
| CHECK_RUN | check metadata | check-run ID + head SHA |
| RATE_LIMIT | provider quota state | response headers/resource bucket |

A request may ask only for resource classes required by its evidence purpose. Unknown classes fail closed.

## 4. Endpoint/method allowlist

### 4.1 Method and host rules

- HTTP method must be GET.
- Host must be the exact approved GitHub API origin for the configured provider.
- Redirects may be followed only after validating the redirect host against the same allowlist; cross-host redirects are rejected unless explicitly approved.
- URL path must match a registered endpoint template for the requested resource class.
- Query parameters must be from a per-endpoint allowlist.
- No caller-supplied absolute URL is accepted.
- No arbitrary pagination URL is trusted without validating origin, path family and query scope.

### 4.2 Candidate endpoint families

| Resource class | Candidate GET endpoint family | Permission class |
|---|---|---|
| REPO_METADATA | /repos/{owner}/{repo} | Metadata: read |
| REF | /repos/{owner}/{repo}/git/ref/{ref} | Contents: read |
| COMMIT | /repos/{owner}/{repo}/git/commits/{commit_sha} | Contents: read |
| TREE | /repos/{owner}/{repo}/git/trees/{tree_sha} | Contents: read |
| BLOB | /repos/{owner}/{repo}/git/blobs/{file_sha} | Contents: read |
| WORKFLOW | /repos/{owner}/{repo}/actions/workflows and /actions/workflows/{workflow_id} | Actions: read |
| WORKFLOW_RUN | /repos/{owner}/{repo}/actions/runs/{run_id} and run-attempt endpoint | Actions: read |
| WORKFLOW_JOB | /repos/{owner}/{repo}/actions/runs/{run_id}/jobs | Actions: read |
| CHECK_RUN | /repos/{owner}/{repo}/check-runs/{check_run_id} | Checks: read where required |
| RATE_LIMIT | /rate_limit | provider-defined read |

These are candidate endpoint families, not an assertion that every credential type grants identical access. At implementation time, each endpoint must be checked against current GitHub documentation for required fine-grained permissions and response shape.

### 4.3 Explicitly denied endpoint families

- POST, PUT, PATCH, DELETE, or any non-GET method;
- git refs create/update/delete;
- contents create/update/delete;
- commits/tree write operations;
- workflow dispatch, rerun or cancel;
- pull request create/update/merge;
- check-run creation/update;
- repository settings, secrets, variables and environment mutation;
- permission grants, token creation or installation changes.

The adapter should reject the request before any network call if it attempts a denied method or endpoint.

## 5. Permission proof

### 5.1 Required evidence

A read-only permission claim requires:
- credential type (GitHub App installation token, GitHub App user token, fine-grained PAT or other supported credential);
- repository selection/scope;
- configured permission manifest or token permission metadata;
- Contents permission at read-only level;
- Actions permission at read-only level if workflow evidence is needed;
- Checks permission at read-only level if check-run evidence is needed;
- Metadata read where required;
- absence of Contents/Actions/Checks write permissions and administration permissions;
- credential owner and expiry/rotation metadata;
- independent reviewer attestation of the permission configuration.

### 5.2 Proof limitations

- A code review showing only GET calls does not prove the token lacks write permissions.
- A token permission screen/manifest proves configured scope only if it is the actual credential used by the adapter.
- A token name such as "read-only" is not proof.
- A successful GET request does not prove the token cannot write.
- Do not probe write permissions by attempting a real mutative API call.
- If effective permissions cannot be established, classify PERMISSION_UNKNOWN and do not use the credential for acquisition.

### 5.3 Credential separation

- Acquisition token exists only in the acquisition runtime.
- Verifier runtime receives no token, secret file, environment variable or credential helper.
- Token is not copied into request manifest, logs, traces or exception output.
- Token rotation/revocation invalidates acquisition sessions that depend on it only when access to required evidence is no longer available; already acquired immutable bytes remain independently verifiable.
- Credential expiry is not the same as evidence expiry.

## 6. Request validation

Before network access:
1. validate request schema/version;
2. verify request digest;
3. verify requester is allowed to request this repository/stage;
4. verify repository ID/name consistency;
5. verify resource class is allowed for evidence_purpose;
6. verify all requested paths/workflows are within frozen scope;
7. verify expected commit SHA and scope digest;
8. validate request expiry and trusted time;
9. enforce count/byte/page budgets;
10. resolve each endpoint template from resource class;
11. verify method is GET and host is allowlisted;
12. verify effective credential permission evidence;
13. only then issue the first provider request.

If any gate fails, return a typed rejection without making a network request.

## 7. Pagination request rules

- Request parameters are stable and schema-controlled.
- Follow Link headers only after validating each URL.
- Enforce maximum page count and aggregate response bytes.
- Every page retains same repository, endpoint family, filter and sort semantics.
- Cursor/link loop detection prevents repeated page fetches.
- Missing next page, malformed Link header or unexpected host marks collection incomplete.
- A page fetched after request expiry is not added to the original session.
- A restart creates a new request/session identity.

## 8. Permission and endpoint findings

- PER001 — credential permission evidence missing.
- PER002 — credential includes write/administration permissions.
- PER003 — credential used by verifier runtime.
- PER004 — request contains arbitrary URL or method.
- PER005 — endpoint path not in resource-class allowlist.
- PER006 — redirect host not allowlisted.
- PER007 — query parameter not permitted.
- PER008 — requested resource outside repository/stage/scope.
- PER009 — request expired or trusted time unavailable.
- PER010 — resource class unknown or unsupported.
- PER011 — page count/response budget exceeded.
- PER012 — pagination link loop or cross-scope page.
- PER013 — denied endpoint/method attempted.
- PER014 — token or authorization header leaked.
- PER015 — current provider permission semantics not verified.

## 9. Future verification requirements

- [ ] Request schema rejects arbitrary URLs, methods and unbounded budgets.
- [ ] Each resource class maps only to registered GET endpoint templates.
- [ ] Host and redirect allowlist are enforced.
- [ ] Each endpoint permission is verified against current provider documentation.
- [ ] Effective credential permissions are independently attested.
- [ ] No write/dispatch/cancel permission is present.
- [ ] Adapter and verifier credentials are isolated.
- [ ] Unknown permission state prevents network access.
- [ ] Pagination URLs are validated and page budgets enforced.
- [ ] Request expiry is enforced before each provider call.
- [ ] Denied endpoint attempts are rejected before network access.
- [ ] No token inspection, permission change, adapter or provider request is performed in this batch.

## 10. Current state

- Documentation-only request and permission contract.
- No token was inspected, permission changed, adapter created or provider endpoint called.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 11. Next batch

**Batch 513 — D-01 G1-A Acquisition Adapter Error Taxonomy, Retry Budget and Snapshot Completeness Proof.**

- Define typed provider failure categories and retryability.
- Specify bounded retry/backoff and circuit-breaker behavior.
- Define exact completeness proofs for refs, trees, blobs, workflows, runs and pagination.
- Prevent retries from mixing data across snapshot sessions.
- Documentation-only; no adapter or provider request is created.
