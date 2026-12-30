# D-01 G1-A Evidence Acquisition Adapter and Read-Only Provider Snapshot Contract — Batch 510

**Document ID:** MINDLOOM-ARCH-515  
**Research batch:** 510  
**Status:** IN_RESEARCH / DRAFT — acquisition contract; no adapter or provider request created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–514  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The isolated verifier in Batch 508 must not hold provider credentials or fetch arbitrary URLs. Evidence acquisition therefore belongs in a separate, narrowly privileged adapter that retrieves exact read-only GitHub/CI resources, captures provider metadata and stages immutable bytes for offline verification.

The adapter is not an approval authority and cannot create branches, commits, pull requests, workflow runs, cancellations or deployments. Its only purpose is to collect evidence.

The key consistency rule is to resolve mutable branch names to immutable commit/tree/blob identities first, then acquire source artifacts by immutable identity. A branch name such as main is a moving pointer, not a stable evidence snapshot.

## 2. Trust boundary and component split

Recommended flow:

1. **Request planner:** accepts an explicit allowlisted evidence request tied to repository, stage and baseline.
2. **Read-only acquisition adapter:** calls only approved provider GET endpoints.
3. **Snapshot manifest builder:** records provider response metadata and exact object identities.
4. **Immutable staging store:** stores raw response/artifact bytes by digest.
5. **Offline verifier:** consumes staged bytes and trusted expected digests; has no provider credentials/network.
6. **Review report:** identifies acquired, missing, inaccessible, stale and mismatched evidence.

The adapter and verifier must have separate credentials and runtime permissions. The verifier must never inherit the adapter token through environment variables, shared process state or mounted secret files.

## 3. Acquisition capability allowlist

### 3.1 Allowed capability classes

- repository metadata read;
- branch/ref read;
- commit/tree/blob read;
- exact file content read by pinned commit/path;
- workflow definition read;
- workflow run and run-attempt metadata read;
- check-run/job metadata read where needed;
- provider rate-limit metadata read;
- provider response headers and request identifiers capture.

### 3.2 Prohibited capability classes

- create/update/delete Git refs;
- create commits or file contents;
- create/update pull requests or reviews;
- dispatch or rerun workflows;
- cancel workflows;
- modify repository settings, secrets, variables or environments;
- merge or deploy;
- write comments/issues;
- change permissions or tokens.

A token's actual permission scope must be verified from the provider configuration. The adapter must not rely only on its own code path to claim read-only authority.

## 4. Immutable repository snapshot protocol

### 4.1 Resolve the moving ref

For a requested branch:
1. read the exact branch ref;
2. capture full ref name and target commit SHA;
3. read the commit object;
4. capture tree SHA and parent commit(s);
5. record retrieval timestamp, response headers, ETag and provider request ID where available;
6. bind the snapshot to the commit SHA, not to the branch name.

### 4.2 Detect ref movement

- If the branch ref changes between initial and final checks, mark the branch observation MOVED_DURING_ACQUISITION.
- Continue only with immutable commit/tree/blob identities already captured.
- If the required evidence depends on "current main", re-read the branch ref after acquisition and compare with the initial SHA.
- If initial and final SHA differ, the package cannot claim a stable current-main snapshot; mark STALE/INCOMPLETE and restart acquisition from the new SHA only under a new package version.
- Never silently combine files from different commits.

### 4.3 Tree and blob acquisition

- Resolve all required paths from one pinned tree SHA.
- Record path, mode, object type and blob SHA.
- Fetch blob content by blob identity where supported.
- Verify raw bytes against the expected Git blob identity using the repository's Git object hashing rules, not a generic SHA-256 assumption.
- Also record SHA-256 or another approved artifact digest for evidence-package integrity.
- Symlinks and submodules must be recorded as such; do not follow them as ordinary files without explicit scope.
- A truncated or partial tree listing is not complete evidence.

## 5. CI/workflow snapshot protocol

For every test receipt, capture:
- repository identity;
- workflow ID/path and workflow definition identity;
- run ID and attempt number;
- event type;
- head branch and exact head SHA;
- base SHA where relevant;
- created/started/completed timestamps;
- status and conclusion;
- check/job IDs and names;
- rerun relationships if applicable;
- artifact identifiers and digests where retained;
- provider response metadata.

If the provider does not expose a required field, mark it unavailable. Do not infer the workflow SHA from the repository's current default branch or infer the run attempt from a status label.

A green run for a different head SHA, workflow version or test definition is historical evidence, not proof for the current baseline.

## 6. Pagination and completeness

- Follow provider-supplied pagination links/headers; do not construct next-page URLs by guessing endpoint rules.
- Record every page URL/locator, response status, ETag, page count and retrieval time.
- Verify that the terminal page was reached.
- If pagination stops due to rate limit, timeout, permission error or partial response, mark the collection INCOMPLETE.
- Use stable sort/filter parameters across pages where supported.
- Avoid relying on mutable sort orders that can shift items between pages during collection.
- Deduplicate records by immutable provider ID and verify no duplicate ID has conflicting content.
- For any endpoint that returns a truncated tree/list, use the provider's recommended alternate retrieval route or mark incomplete.

GitHub's REST API documentation specifies pagination through response Link headers. The adapter must follow those links rather than assume page numbering or construct URLs manually.

## 7. Conditional requests and rate-limit behavior

- Use ETag/If-None-Match or Last-Modified/If-Modified-Since for stable repeated GET requests when supported.
- A 304 means the representation has not changed relative to the supplied validator; it does not provide new body bytes. Reuse a previously verified immutable body only when its cached digest and identity still match.
- Capture rate-limit headers on each response.
- On Retry-After, wait at least the indicated duration.
- If remaining quota is zero, wait until the provider reset time.
- For secondary limits, use serial or bounded-low-concurrency requests, exponential backoff and a finite retry cap.
- Do not retry repeatedly through 403/429/5xx without classifying the failure.
- A 404 on private resources may reflect insufficient permission rather than absence; verify authorization before concluding the object does not exist.
- Never treat a rate-limit error as an empty result.

GitHub recommends avoiding excessive concurrent requests, using conditional requests and respecting Retry-After/reset guidance. These are acquisition constraints, not optional performance tuning.

## 8. Provider snapshot manifest

Each acquired resource descriptor records:
- provider name and API family;
- repository ID and canonical repository name;
- endpoint/resource class;
- exact resource locator;
- HTTP method (GET only);
- API version header;
- response status;
- provider request ID;
- ETag/Last-Modified where present;
- page/attempt identity;
- received_at and clock source;
- response byte length and digest;
- parsed immutable object identifiers;
- completeness state;
- permission context label (not token);
- acquisition adapter version.

Never store access tokens, authorization headers, cookies or secret request parameters in the manifest.

## 9. Snapshot consistency classes

| Class | Meaning | Can support current-baseline verification? |
|---|---|---:|
| IMMUTABLE_OBJECT | exact commit/tree/blob/run ID captured | yes, if linked to expected baseline |
| STABLE_REF_WINDOW | branch ref unchanged across acquisition window | yes, for the observed window only |
| MOVED_DURING_ACQUISITION | branch changed while collecting | no |
| PAGINATION_INCOMPLETE | not all pages acquired | no for completeness claims |
| PROVIDER_UNAVAILABLE | provider response unavailable | no |
| PERMISSION_UNKNOWN | 404/403 ambiguity unresolved | no |
| CONTENT_MISMATCH | fetched bytes differ from expected identity | no |
| PARTIAL_RESPONSE | body/metadata incomplete | no |
| HISTORICAL_SNAPSHOT | immutable object is valid but not current baseline | historical only |

A stable ref window is not a lock on the repository. It only records that two observations matched; the branch may move immediately afterward. Current authorization must still be checked at action time.

## 10. Adapter failure findings

- ACQ001 — attempted non-GET or mutative provider operation.
- ACQ002 — token permissions exceed read-only requirement.
- ACQ003 — branch ref moved during snapshot acquisition.
- ACQ004 — files collected from different commit/tree identities.
- ACQ005 — tree/list response truncated or incomplete.
- ACQ006 — pagination chain incomplete.
- ACQ007 — duplicate provider ID with conflicting content.
- ACQ008 — API version or endpoint identity not recorded.
- ACQ009 — response body digest mismatch.
- ACQ010 — ETag reused without a verified cached body.
- ACQ011 — rate-limit retry policy violated.
- ACQ012 — private-resource 404 misclassified as absence.
- ACQ013 — workflow run not bound to exact SHA/attempt.
- ACQ014 — external artifact reference inaccessible.
- ACQ015 — credential or authorization header leaked into evidence.
- ACQ016 — adapter attempted arbitrary URL or unapproved host.
- ACQ017 — mutable ref used as the sole artifact identity.
- ACQ018 — provider request metadata missing for a required resource.

## 11. Acquisition verification tests (future, not executed)

- [ ] Adapter can only issue GET requests.
- [ ] Credential permissions are read-only and least-privilege.
- [ ] Main ref is resolved to commit/tree before file acquisition.
- [ ] Ref movement during acquisition is detected.
- [ ] All files in a snapshot resolve from one tree.
- [ ] Raw bytes match Git object identity and evidence digest.
- [ ] Pagination follows response links and verifies terminal page.
- [ ] Partial/truncated lists never produce COMPLETE.
- [ ] ETag/304 cache reuse verifies prior body digest.
- [ ] Rate-limit responses obey provider retry headers and finite retry budget.
- [ ] Workflow/test evidence binds exact run attempt and head SHA.
- [ ] 404/403 ambiguity is not treated as proof of absence.
- [ ] No token/header/secret is written to evidence.
- [ ] Adapter cannot dispatch/cancel workflows or write repository state.

## 12. References

- GitHub REST API best practices: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- GitHub REST API pagination: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
- GitHub REST API rate limits: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- GitHub REST API Git references: https://docs.github.com/en/rest/git/refs

These references describe GitHub REST API behavior. They do not prove the current connected token permissions or the configuration of this repository.

## 13. Current state

- Documentation-only acquisition contract.
- No adapter, token, network request, snapshot or provider action was created.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 14. Next batch

**Batch 511 — D-01 G1-A Provider Evidence Snapshot Adversarial Tests and Cross-Source Consistency Rules.**

- Define adversarial cases for ref movement, pagination shifts, stale ETags, missing workflow attempts and inconsistent provider responses.
- Specify cross-source consistency checks between GitHub, CI, local event ledger and evidence package.
- Define snapshot restart and partial-package invalidation rules.
- Documentation-only; no acquisition adapter, network request, fixture or test is created.
