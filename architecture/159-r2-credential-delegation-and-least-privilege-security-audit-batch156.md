# 159 — R2 Credential Delegation & Least-Privilege Security Audit (Batch 156)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 156 — R2 token and temporary-credential security  
**Document ID:** MINDLOOM-R2-CREDENTIAL-159  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-doc review only; no account/token inspection  
**Parent documents:** 154–158  
**Scope:** R2 account/user API tokens, bucket-scoped permissions, temporary credentials, action/prefix/object scoping, credential rotation, data-plane/control-plane separation and direct-upload safety.  
**Change type:** Documentation only. No Cloudflare account, R2 token, credential, bucket, worker, API, code, dependency, test, database, merge or deployment changed.

---

## 0. Executive conclusion

R2 has a stronger least-privilege delegation mechanism than a long-lived bucket-wide writer token: **temporary S3 credentials can be scoped to one bucket, a set of allowed operations and optionally exact object keys or prefixes.**

Cloudflare documents that:
- temporary credentials are bearer credentials and expire automatically;
- they cannot exceed their parent token's permissions;
- they can be restricted to one bucket and selected object paths;
- action-level scoping (e.g. only `PutObject`) is currently supported through local signing, not the Temporary Credentials API;
- a temporary credential can be issued for a single object and a short TTL;
- the parent secret must remain in a trusted backend/Worker and must never be shipped to the client.

This can reduce the blast radius of direct uploads compared with a bucket-wide `Object Read & Write` token or a reusable presigned PUT URL. It does **not** by itself enforce maximum byte size, validate file content, or guarantee a one-time upload. Pair it with exact-object path scope, `PutObject` only, a short TTL, conditional `If-None-Match: *` writes, and server-controlled finalization.

**Important activation constraint:** Cloudflare's R2 authentication documentation says R2 must be purchased/enabled before an R2 API token can be generated. The published free allowance does not prove that the account has already activated R2 or that no billing setup is required. Confirm the actual account prerequisites before selecting R2 for a strict $0 design.

## 1. R2 API tokens: account vs user

Cloudflare documents two parent-token identities:

| Parent token | Binding | Implication |
|---|---|---|
| Account API token | Tied to the Cloudflare account; can be used by authorized systems/users; valid until revoked or preset expiry | Better service identity candidate when correctly scoped |
| User API token | Tied to an individual Cloudflare user; inherits that user's permissions; becomes inactive if the user is removed | Creates dependency on a human account lifecycle |

Cloudflare shows the Access Key ID and Secret Access Key after creation; the secret cannot be viewed again later. Do not paste either value into ChatGPT, GitHub issues, documentation or logs.

Source: https://developers.cloudflare.com/r2/api/tokens/

### 1.1 Parent-token permission levels

| Permission | Documented scope |
|---|---|
| Admin Read & Write | Create/list/delete buckets, edit bucket configuration, read/write/list objects and data catalog |
| Admin Read only | List buckets, view configuration, read/list objects and data catalog |
| Object Read & Write | Read/write/list objects in specific buckets |
| Object Read only | Read/list objects in specific buckets |

Object-level permissions can be scoped to a set of buckets and are supported by the S3-compatible API, not the Cloudflare REST API.

**Runtime rule:** never use Admin Read & Write as the ordinary application data-plane credential. Bucket creation, lifecycle, lock and configuration management belong to a separate, tightly controlled deployment/control-plane identity.

## 2. Temporary credentials: narrower delegation

Cloudflare's temporary-credential model provides:
- one bucket per temporary credential;
- selected operations via either a preset scope or an explicit `actions` list;
- optional path restrictions by prefix or exact object key;
- a TTL from 1 second up to 7 days;
- a session token in addition to access key and secret;
- automatic expiry;
- no privilege beyond the parent token.

Sources:
- https://developers.cloudflare.com/r2/api/s3/temporary-credentials/
- https://developers.cloudflare.com/r2/api/tokens/

### 2.1 Scope vs explicit actions

Preset scopes include:
- `object-read-only`: read and list objects;
- `object-read-write`: read, write and list objects;
- `admin-read-only`: read/list objects and view bucket configuration;
- `admin-read-write`: read/write/list objects and edit bucket configuration.

Explicit action lists can be narrower. Documented actions include:
- Read: `HeadObject`, `GetObject`, `GetBucketLocation`, `ListObjectsV1`, `ListObjectsV2`, `ListMultipartUploads`, `ListParts`;
- Write: `PutObject`, `DeleteObject`, `DeleteObjects`, `CopyObject`;
- Multipart: `CreateMultipartUpload`, `UploadPart`, `UploadPartCopy`, `AbortMultipartUpload`, `CompleteMultipartUpload`.

Cloudflare currently documents explicit `actions` support via local signing only; the Temporary Credentials API currently supports preset scopes and path restrictions, with action support coming later.

### 2.2 Exact object and prefix restrictions

Temporary credentials can be restricted to:
- `prefixes: ["uploads/<tenant>/<intent>/"]`;
- `objects: ["staging/<random-object-id>"]`.

A credential can be limited to one exact object key, so a browser cannot list or access unrelated files if the only allowed action is `PutObject`.

Do not accept user-provided object keys or prefixes. The backend derives a tenant-scoped path from the verified principal and upload-intent UUID.

## 3. Candidate credential matrix

This is a proposed separation of duties; it is not a credential configuration or permission grant.

| Workload | Parent credential | Delegated credential | Allowed operation | Scope |
|---|---|---|---|---|
| Browser upload | Server-only bucket-scoped Object Read & Write parent | Temporary credential | `PutObject` only | Exact unique staging object; TTL minutes |
| Parser/verifier | Server-only Object Read & Write parent | None or temporary read credential | `HeadObject`, `GetObject` | Exact staging object |
| Finalizer | Server-only Object Read & Write parent | None | `CopyObject` / conditional write | New immutable final object key |
| Lesson retrieval/download | Separate Object Read Only parent | Temporary read credential or presigned GET | `GetObject` / `HeadObject` | Exact approved object key |
| Bucket configuration | Separate Cloudflare control-plane token with only required R2 configuration permission | Not delegated to API request | Lifecycle/lock/CORS config | Control plane only |
| Recovery/export job | Dedicated server-only backup credential | Time-limited as possible | Read/copy operations needed for backup | Backup scope only |

### 3.1 Direct upload with explicit action restriction

If the account and exact client support are validated, the strongest candidate for browser direct upload is:
- parent token: account-level, bucket-scoped `Object Read & Write`, server-only;
- temporary credential: exact one-object path, `actions: ["PutObject"]`, TTL around 2–5 minutes (proposed, not a provider default);
- request: signed `If-None-Match: *` conditional write, plus signed Content-Type;
- client has no List, Get, Delete, Copy, bucket configuration or parent-secret capability;
- server verifies uploaded object and promotes it to a new final key.

Because explicit `actions` are currently available through local signing only, signing code must run in a trusted backend or Worker. Never ship the parent secret access key to the browser.

This reduces the scope of the upload capability. It does not prove a maximum byte size. The upload size enforcement gap in Batch 154 remains open.

### 3.2 Temporary credentials are still bearer tokens

Anyone holding the complete access key, secret key and session token can perform the permitted operations until expiry. They must not be logged or stored in client analytics. Keep TTL short and scope exact object path.

## 4. Presigned URL vs temporary credentials

| Dimension | Presigned PUT URL | Temporary credentials |
|---|---|---|
| Granted operation | One S3 operation on one object | Multiple S3 operations within explicit scope |
| Path scope | One object key | One bucket plus exact objects/prefixes |
| Replay | Same URL reusable until expiry | Credential usable for allowed operations until expiry |
| Least privilege | Single operation but still reusable bearer URL | Explicit action list can restrict to PutObject only |
| HTML form POST | Not supported | Uses S3 client/SDK, not HTML form POST |
| Action restriction | URL signs one operation | Explicit action list, currently local signing only |
| Maximum byte size | Not established by public presigned PUT guide | Not established by temporary credential scope |
| Client integration | Simple fetch PUT | S3-compatible client with session token |
| Best candidate | One-off download/read | Direct upload needing exact path/action scope |

For MindLoom, temporary credentials with a one-object `PutObject` scope may provide a narrower upload capability than a reusable presigned URL, if browser compatibility, conditional writes and file-size enforcement are proven.

## 5. Conditional writes and replay

R2 supports conditional `PutObject` operations such as `If-None-Match: *`, evaluated atomically against the committed object state. When multiple clients attempt to create the same absent key with this condition, at most one succeeds while the object exists.

Source: https://developers.cloudflare.com/r2/api/s3/conditional-operations/

Candidate pattern:
1. Mint temporary credential for one random staging key and `PutObject` only.
2. Client uploads with `If-None-Match: *`.
3. First successful write creates the staging object.
4. A replay to the same key while it exists receives a precondition failure.
5. Client credential has no `DeleteObject`; it cannot remove the object and retry the conditional write.
6. Backend verifies staging object and copies to a separate immutable final key.
7. Backend never exposes final-key write credentials to the client.

Must still test:
- whether the exact SDK exposes the conditional header correctly;
- whether the header is included in the SigV4 signed request;
- whether the browser's CORS policy permits the header;
- whether temporary action-scoped credentials accept conditional `PutObject`;
- what happens after the staging object is deleted or a retry races finalization.

Do not treat this design as proven until tested in a non-production bucket.

## 6. Token rotation and operational safety

Cloudflare documents that rolling a parent token immediately invalidates the old Secret Access Key; existing S3 clients and temporary credentials derived from it fail until updated.

Cloudflare recommends zero-downtime rotation by:
1. creating a second token;
2. moving clients to the new token;
3. revoking the old token.

Source: https://developers.cloudflare.com/r2/api/tokens/

Required controls:
- separate dev/staging/production parent tokens;
- bucket-scoped object tokens;
- no Admin token in ordinary runtime;
- short-lived temporary credentials for client delegation;
- secret manager/environment variables only, never source code;
- token expiry/rotation owner and date;
- audit which service uses each token;
- revoke credentials after suspected exposure;
- test rotation before production.

## 7. Activation and zero-cost constraint

The current R2 authentication guide explicitly says that R2 must be purchased before an R2 API token can be generated.

This creates a gating question:
- Is R2 already enabled on the user's Cloudflare account?
- Does enabling/purchasing R2 require payment setup or acceptance of a paid billing relationship?
- Can the project stay within the free Standard allowance with a hard stop before overage?
- Does the user accept a service whose free usage is quota-limited but whose account activation may require billing configuration?

The public documentation establishes the API-token activation prerequisite, but does not prove the user's billing setup or whether activation requires a payment method in that account. Keep those values UNKNOWN.

## 8. Required acceptance tests before any R2 integration

These are acceptance criteria, not tests created or run:

1. Parent token is restricted to one bucket and cannot manage buckets.
2. Parent token secret never appears in client bundle, browser storage, API response or logs.
3. Temporary credential is bound to exactly one bucket.
4. Temporary credential is scoped to exact staging object key.
5. Temporary credential action list contains only `PutObject`.
6. Temporary credential expires at the configured TTL.
7. Temporary credential cannot list, read, delete, copy or write a different key.
8. `If-None-Match: *` is enforced on the upload request.
9. Replay of the same credential cannot overwrite the first accepted staging object.
10. Upload body cannot exceed the MindLoom application size cap.
11. Browser CORS permits only the exact production/test origin and required headers.
12. Content-Type mismatch is rejected, and magic-byte mismatch is rejected after upload.
13. Final object key is never writable by client credentials.
14. Parent token rotation can be performed without unintended outage.
15. Revoking parent token invalidates delegated credentials as documented.
16. R2 activation and quota hard-stop are verified before user-facing upload is enabled.

## 9. Open questions

| Question | Status |
|---|---|
| Is R2 already enabled/purchased on the user's account? | UNKNOWN |
| Is the user's account eligible for the free allowance and what billing setup is required? | UNKNOWN |
| Can a temporary credential be locally signed by a backend runtime available to MindLoom? | Technically documented; runtime feasibility UNKNOWN |
| Does the intended browser SDK send conditional `If-None-Match: *` correctly? | Must test |
| Can signed Content-Length or another reliable body cap be enforced? | UNKNOWN |
| Is a bucket-scoped account token already available? | UNKNOWN |
| Are any R2 tokens currently configured in Render/Vercel? | UNKNOWN |
| Which jurisdiction and endpoint would be used? | UNKNOWN |

## 10. Next sequence

1. Do not create or rotate any token during this research.
2. If R2 is considered, inspect account activation, plan and existing buckets read-only.
3. If owner approves a non-production experiment, create one bucket-scoped parent token with the minimum object permission, then test temporary credentials on a disposable staging bucket.
4. Test `PutObject`-only, exact-key path restriction, conditional writes, CORS and strict byte cap.
5. Keep control-plane bucket configuration credentials separate from runtime data-plane credentials.
6. Approve R2 only after the zero-cost activation and quota conditions are known.

**Final status:** IN_RESEARCH / DRAFT. Least-privilege R2 delegation is documented. No token, credential, bucket, upload, code, account setting or test was created or changed.
