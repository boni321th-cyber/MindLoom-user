# 162 — Supabase Storage Authorization, Quota, Versioning & Recovery Deep Audit (Batch 159)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 159 — Supabase Storage security and durability deep audit  
**Document ID:** MINDLOOM-SUPABASE-STORAGE-162  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-documentation research; live project remains uninspected  
**Parent documents:** 153–161  
**Scope:** Storage RLS semantics, TUS lifecycle, object ownership, operation-aware policies, quota reconciliation, database-vs-disk limits, object versioning (Public Alpha), deletion semantics, backup/recovery and failure acceptance criteria.  
**Change type:** Documentation only. No project, bucket, policy, object, token, SQL, code, dependency, test, merge or deployment changed.

---

## 0. Executive findings

Batch 159 adds four material findings to the previous upload decision:

1. **Supabase Storage object versioning entered Public Alpha in December 2026.** A versioned bucket can retain previous file versions after overwrite or delete, with restore through the Storage API / `supabase-js`. This materially improves accidental deletion/overwrite recovery, but Public Alpha is not a mature independent backup guarantee. Versions count against Storage quota and S3 versioning semantics are not currently supported.
2. **A broad SELECT policy can unintentionally allow both listing and downloading.** Supabase explicitly documents operation-aware helpers such as `storage.allow_only_operation('object.list')` and `storage.allow_any_operation(...)`. Policies must be designed per operation, not just per SQL privilege.
3. **Storage owner metadata and path-prefix ownership are separate controls.** The authenticated user's JWT determines `owner_id`; ownership itself grants no access. A path convention such as `<uid>/...` is not sufficient without RLS, and an owner_id check does not automatically enforce tenant semantics.
4. **The Free egress documentation needs careful reconciliation.** The dedicated Storage bandwidth guide says 10 GB total bandwidth (5 GB cached + 5 GB uncached) across database, Storage and Functions; the billing table separately displays 5 GB Egress. Do not multiply or add allowances without confirming the Usage dashboard's exact accounting labels. Treat this as a documentation/accounting ambiguity until the actual organization usage panel is inspected.

The earlier conditional preference for Supabase Storage remains a *pilot candidate*, not a final selection. Actual quota, RLS, object versioning availability and recovery state are unknown.

## 1. Storage RLS: operation-level security model

Supabase Storage denies file operations unless a policy on `storage.objects` allows them. Policies are needed for the operations the app actually uses. A secret/service-role key bypasses RLS.

### 1.1 Private bucket is mandatory for learner-owned files

- Private buckets apply RLS to listing and downloads.
- Public buckets serve files to anyone who knows the path, irrespective of RLS.
- A signed URL skips the policy check after creation; the original policy is checked when the signed URL is created.
- Use a private bucket for learner documents, uploaded notes, teacher material and source files unless a resource is intentionally public.

Source: https://supabase.com/docs/guides/storage/security/access-control

### 1.2 INSERT path condition and owner metadata

Supabase's example allows a user to upload only if the first folder in the object path equals the authenticated JWT subject:

```sql
(storage.foldername(name))[1] = (select auth.jwt()->>'sub')
```

When a request carries a user's JWT, Supabase records that user as the object owner. But ownership alone is not access control; RLS must explicitly compare `owner_id` with the authenticated principal.

**MindLoom design implication:**
- derive the user ID from the verified JWT, never from a client JSON field;
- generate the object path on the server;
- constrain bucket and first path segment;
- separately authorize read/list/download/delete operations;
- for tenant-shared learning content, validate the tenant membership from a trusted relation, not from a client-supplied path segment.

Sources:
- https://supabase.com/docs/guides/storage/security/access-control
- https://supabase.com/docs/guides/storage/security/ownership

### 1.3 SELECT is not a single application operation

A single SQL `SELECT` policy may authorize both listing and downloading. A policy such as `bucket_id = '...' AND owner_id = ...` can therefore permit the user to list all objects they own as well as download them.

Supabase provides operation-aware helper functions:
- `storage.allow_only_operation('object.list')`;
- `storage.allow_any_operation(ARRAY[...])`.

The policy should explicitly distinguish:
- object listing;
- authenticated object download;
- authenticated metadata/info access;
- signed URL creation;
- any public access.

Do not assume that hiding a list UI is equivalent to denying list access.

Source: https://supabase.com/docs/guides/storage/schema/helper-functions

### 1.4 Do not over-broaden shared bucket policies

Supabase documents that a policy allowing any authenticated user to INSERT anywhere in a bucket does not isolate users. Combined with per-owner read policies, it can allow one user to store objects under another user's folder.

For MindLoom:
- no generic `to authenticated WITH CHECK (bucket_id = ...)` upload policy for learner-owned content;
- separate buckets or prefixes by data classification only where the authorization boundary is explicit;
- official curriculum, teacher-owned, learner-owned and system-generated outputs must not share a policy that treats all authenticated users as interchangeable.

Source: https://supabase.com/docs/guides/storage/security/access-control

## 2. Upload authorization timing and TUS semantics

| Upload mode | Policy check | URL lifetime | Design implication |
|---|---|---:|---|
| Standard, user JWT | Start and completion | No upload URL expiry | Good for small uploads; policy revocation during transfer is respected |
| TUS resumable, user JWT | Every POST/PATCH/DELETE and completion | Up to 24 hours | Preferred for unstable networks and larger files |
| Signed standard upload | URL creation only | 2 hours | Bearer capability; later RLS changes do not revoke it |
| Signed TUS upload | Signed URL creation only | 2 hours | Same policy time-of-check gap despite resumability |

Important TUS behavior:
- Each upload receives a new upload URL, even when the destination path is the same.
- An upload URL remains valid up to 24 hours; after expiry, start a new upload.
- Concurrent clients using the same upload URL are serialized; one succeeds, the other receives HTTP 409.
- Different upload URLs targeting the same path: first completion wins by default; `x-upsert: true` changes behavior to last completion wins.
- Existing object paths are not overwritten by default; overwrite requires explicit upsert.
- Supabase advises avoiding overwrite because CDN propagation can produce stale content.

**MindLoom rule:** immutable unique object paths, `upsert: false`, and a new object key for every source revision. Do not use a stable path such as `user/notes/current.pdf` for changing content.

Sources:
- https://supabase.com/docs/guides/storage/uploads/faq
- https://supabase.com/docs/guides/storage/uploads/resumable-uploads

## 3. Quota reconciliation: do not overstate Free egress

Current official pages show:

| Meter | Published Free value | Scope / caveat |
|---|---:|---|
| Storage size | 1 GB | Organization-level usage allowance; versions also count |
| Global max file size | 50 MB | Free plan maximum; per-bucket limit may be lower |
| Database size quota | 500 MB/project | Billing quota, distinct from physical disk |
| Physical database disk | 2 GB/project | Fixed disk; read-only safeguard begins at 95% disk usage |
| Bandwidth guide | 10 GB total | Explicitly split as 5 GB cached + 5 GB uncached; includes DB, Storage and Functions transfers |
| Billing table Egress row | 5 GB | Table labels a 5 GB Egress allowance; exact cached/uncached accounting must be confirmed in live Usage view |
| Edge Function invocations | 500,000 | Organization usage quota |
| Free projects | 2 active | Projects pause after one week of inactivity |

Sources:
- https://supabase.com/docs/guides/platform/billing-on-supabase
- https://supabase.com/docs/guides/storage/serving/bandwidth
- https://supabase.com/docs/guides/platform/database-size
- https://supabase.com/docs/guides/storage/uploads/file-limits

### 3.1 Egress accounting risk

Do not tell the user that Supabase provides 10 GB Storage egress. The 10 GB bandwidth guide explicitly covers all data transferred from Supabase servers to clients, including database, Storage and Functions. The billing page lists Egress as 5 GB. Cached and uncached usage can be separate sub-meters.

Until the exact billing model is confirmed in the account:
- use the conservative 5 GB as the planning cap;
- treat the additional 5 GB cached allowance as a separate metered category, not a general-purpose extra;
- never assume uploads count as egress in the same way as downloads;
- measure upload and download separately in the Usage dashboard;
- reserve a margin and block optional downloads when approaching the quota.

### 3.2 Database size quota is not physical disk

The 500 MB database size quota and 2 GB disk limit are distinct:
- the 500 MB quota is the billed/plan database-size measurement;
- the 2 GB physical disk is a hard operational resource boundary;
- at 95% disk usage, Supabase may switch the database to read-only;
- writes/WAL already in progress may continue to consume disk.

MindLoom must monitor both, not just the database-size quota. A large object registry, logs, audit rows, embedding metadata or retained version ledger can grow Postgres even when binary files live in Storage.

Source: https://supabase.com/docs/guides/platform/database-size

## 4. Object versioning: new Public Alpha capability

Supabase Storage Object Versioning was announced in December 2026 and is currently marked **Public Alpha**.

When enabled on a file bucket:
- overwrites retain the previous object as a noncurrent version;
- deletes add a delete marker and keep earlier versions;
- each version has a version ID;
- versions can be listed, downloaded, restored or permanently deleted using Dashboard or supported `supabase-js`;
- RLS policies apply to every version;
- noncurrent versions count against Storage size;
- lifecycle policies can expire older versions;
- versioning cannot be treated as an independent backup outside the project.

### 4.1 Versioning limitations and security concerns

- Public Alpha: behavior/API may change.
- S3 protocol does not currently support Supabase's versioning semantics; use supported Supabase client/API paths.
- Versioning only protects overwrites/deletes that happen after it is enabled.
- Suspending versioning has nuanced behavior: a non-versioned object may be replaced; do not casually suspend.
- A `SELECT` policy that allows a user to read a current object may also allow access to noncurrent versions unless the policy adds `archived_at IS NULL`.
- Permanently deleting a specific version by version ID cannot be undone.
- Emptying a bucket deletes all versions and delete markers; it is not a recoverable soft delete.
- All retained versions count against the same 1 GB Free storage allowance.

Sources:
- https://supabase.com/docs/guides/storage/buckets/object-versioning
- https://supabase.com/changelog/object-versioning-lifecycle-policies
- https://supabase.com/features/object-versioning

### 4.2 MindLoom versioning policy candidate

Do not enable Public Alpha versioning on a production bucket without explicit acceptance and test. Candidate policy:
- use immutable object keys for learner source uploads;
- use versioning only where overwrite protection is needed for a managed canonical asset;
- preserve a separate registry record for every source revision;
- deny learners access to archived versions unless the product explicitly needs that feature;
- lifecycle expiry must align with deletion, retention and legal/copyright policy;
- never treat versioning as backup against project deletion, account compromise or bucket-wide destructive operations.

## 5. Deletion is a Storage API operation, not SQL row deletion

Supabase explicitly warns:
- delete objects through the Storage API;
- deleting rows directly from `storage.objects` using SQL does not remove the actual object bytes and can orphan the object;
- the API `remove` operation supports up to 1,000 objects per call;
- bucket emptying has a 200,000-object hard limit (versions and delete markers count);
- versioned bucket emptying permanently removes all versions and markers.

**MindLoom rule:** object lifecycle changes must be executed through Storage API operations. Never issue direct SQL DELETE against Storage metadata to “delete” the file.

Source: https://supabase.com/docs/guides/storage/management/delete-objects

## 6. Backup and recovery are three separate layers

| Layer | Protects | Does not protect |
|---|---|---|
| Postgres logical export / daily DB backup | Registry, upload intents, metadata, source hashes, ownership records, review state | Binary object bytes |
| Storage object versioning | Some accidental object overwrites/deletes after enablement | Project deletion, bucket-wide empty, account compromise, independent offsite copy |
| Independent object backup | Actual object bytes and versions in a separate failure domain | Database consistency unless reconciled |

Supabase Free projects do not receive automatic daily database backups. Supabase recommends regular CLI exports and off-site backups for Free projects. Pro/Team/Enterprise daily backups cover the database; they do not replace a separate object-byte backup.

Source: https://supabase.com/docs/guides/platform/backups

### 6.1 Recovery protocol (design)

1. Stop writes for the affected namespace.
2. Identify the last known-good registry snapshot and object manifest.
3. Verify object existence and SHA-256 against the manifest.
4. Restore the database into a new project or isolated recovery environment.
5. Restore object bytes from the independent backup, preserving original immutable keys where safe.
6. Reconcile every registry row against object key, byte size, checksum and version.
7. Mark missing/mismatched objects as `recovery_required`; do not silently mark them ready.
8. Replay only idempotent outbox events.
9. Run authorization and private-bucket access checks.
10. Reopen writes only after recovery verification.

No recovery process has been implemented or exercised.

## 7. Revised initial-pilot candidate

Supabase Storage remains the lower-complexity candidate **only if**:
- actual organization usage has enough Storage, database and bandwidth headroom;
- the actual bucket is private;
- policies are operation-aware and isolate user/tenant boundaries;
- upload uses authenticated JWT, with TUS for larger files;
- object paths are immutable and generated server-side;
- upsert is disabled;
- no service-role key reaches the browser;
- a database export and object-byte backup strategy is in place;
- deletion and retention policy are explicitly accepted;
- Object Versioning Public Alpha is not relied upon as the only recovery mechanism.

The earlier 25 MiB pilot cap is only a conservative design proposal derived from an existing repository PDF limit; it is not a proven parser/resource bound. Keep it provisional until file/page/CPU/RAM benchmarks are measured.

## 8. Read-only project inspection checklist

Once the official Supabase connector is connected and the correct project is identified, inspect only:

### Organization/project
- project ref and region;
- organization plan and billing state;
- active/paused project status;
- organization-level usage by project;
- Storage size, cached/uncached egress, database quota, physical disk and Edge Function invocations.

### Storage
- bucket names and public/private flags;
- bucket global/per-bucket file-size limits;
- allowed MIME restrictions;
- versioning status and lifecycle rules;
- object count, total bytes, largest objects, incomplete uploads if exposed;
- whether existing files have immutable naming or overwrite behavior.

### Security
- `storage.objects` RLS enabled state;
- policy names, commands, roles, USING and WITH CHECK expressions;
- whether SELECT policy accidentally permits list as well as download;
- whether any policy allows authenticated users to upload anywhere in a shared bucket;
- whether secret/service-role credentials are present in client-facing environment variables (inspect names/configuration only; never reveal secret values).

### Durability
- database backup/export process and last successful export;
- object-byte backup target and last verified restore;
- versioning/lifecycle behavior;
- deletion/retention policy and orphan reconciliation.

No project ID or credentials are to be guessed. Do not run SQL that changes data or schema.

## 9. Acceptance test matrix (not executed)

| Test | Expected result |
|---|---|
| Anonymous upload | Denied |
| User A upload under User B path | Denied |
| User A reads User B object | Denied |
| User A lists User B object | Denied |
| User A lists own objects when list is not granted | Denied |
| User A downloads own object when read is granted | Allowed |
| User changes JWT subject in request body | No effect; server uses verified JWT |
| Service-role key appears in frontend build | Release blocker |
| Revoke user access during standard/TUS upload | Upload fails per policy re-check |
| Revoke user access after signed URL creation | Signed URL remains usable until expiry; this is expected risk |
| Two uploads to same unique path | Second rejected unless explicit upsert |
| Client retries after 409 | New intent/path or explicit safe resume; no overwrite |
| Upload exceeds bucket/global cap | Rejected |
| Spoofed extension with different magic bytes | Quarantined and rejected by server verifier |
| SQL DELETE against storage.objects | Prohibited operationally |
| Storage API delete | Object removed/marker added per versioning status |
| Restore version | Hash matches pre-delete version |
| User tries reading archived version | Denied unless policy explicitly grants it |
| Empty bucket with version history | Requires explicit destructive approval; no assumed recovery |
| Database backup restore | Registry restored into isolated project |
| Object restore | Every restored hash matches registry manifest |

## 10. Corrections to earlier architecture notes

1. **Egress:** do not call 10 GB “Storage egress.” It is a total bandwidth figure in a dedicated guide (5 GB cached + 5 GB uncached) across database, Storage and Functions; billing page separately lists 5 GB Egress. Use conservative planning until live metering is inspected.
2. **Versioning:** Supabase Storage now has Public Alpha object versioning; earlier generic statements that object-level versioning was unavailable are outdated. However, it is not mature independent backup and its S3 semantics are not supported.
3. **RLS:** a SELECT policy can cover list and download; operation-aware helpers are required when these need separate grants.
4. **25 MiB cap:** provisional application limit only, not an independently measured safety bound.
5. **Storage deletion:** direct SQL metadata deletion can orphan bytes; use Storage API.

## 11. Next sequence

1. Connect the Supabase official app to ChatGPT and select the exact MindLoom project.
2. Run read-only project/organization/Storage/RLS/usage/backup inspection; do not run mutations.
3. Compare actual usage against the conservative limits and confirm cached/uncached bandwidth accounting.
4. Audit existing policies operation-by-operation, including list/download and archived-version access.
5. Confirm whether Object Versioning Public Alpha is enabled and accepted; do not enable it during inspection.
6. Build a project-specific quota budget and restore checklist from observed values.
7. Only after the read-only report, choose Supabase Storage or Worker+R2.
8. Any SQL/policy/bucket change, test upload, object-versioning enablement or deployment requires separate explicit approval.

**Final status:** IN_RESEARCH / DRAFT. Public-doc research is deeper and corrects quota, RLS and versioning assumptions. Live project remains uninspected because the Supabase connector is available but not yet installed/connected. No account or repository application implementation changed.
