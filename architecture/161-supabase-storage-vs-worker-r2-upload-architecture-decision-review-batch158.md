# 161 — Supabase Storage vs Worker+R2 Upload Architecture Decision Review (Batch 158)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 158 — initial durable upload-path decision review  
**Document ID:** MINDLOOM-UPLOAD-DECISION-161  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-doc comparison; no live account inspection  
**Parent documents:** 151–160  
**Scope:** Supabase Storage upload authorization semantics, RLS timing, signed/resumable upload behavior, Worker+R2 binding alternative, free quotas, and conditional initial-pilot selection.  
**Change type:** Documentation only. No bucket, Worker, token, API, database, policy, code, dependency, test, merge or deployment changed.

---

## 0. Executive decision

The two strongest $0-constrained upload candidates are now:

**Option A — Supabase Storage + Supabase Auth/RLS**
- fewer moving parts;
- native user/tenant authorization through Storage RLS;
- Free plan upload ceiling 50 MB per file and 1 GB total Storage;
- standard upload policies are checked at start and completion;
- resumable upload policies are checked on each upload request and at completion;
- Free database backup and Storage-object backup limitations remain.

**Option B — Cloudflare Worker + R2 binding + Supabase Postgres registry**
- 10 GB-month Standard storage allowance and free Internet egress;
- no R2 credentials or presigned URLs in the browser;
- Worker can stream request body to R2 and enforce an application size cap;
- Free Worker constraints: 10 ms CPU/request, 128 MB memory, 100,000 requests/day, 50 subrequests/request; Free zone request body maximum 100 MB;
- additional Worker deployment, authentication, domain, account activation and backup complexity.

**Conditional recommendation for an initial controlled pilot:** prefer Supabase Storage if the actual MindLoom project has sufficient unused 1 GB quota, private bucket/RLS policies can be validated, and a 25 MB application file cap is sufficient. Use the authenticated user's JWT for standard/resumable uploads rather than broad service-role bypass or long-lived signed URLs. Do not enable overwrite/upsert.

This is not a final provider selection. Actual project plan, usage, policies, backup state and data volume remain UNKNOWN.

## 1. Supabase Storage authorization semantics

### 1.1 Standard uploads

Supabase's current upload FAQ states that, when using a user access token:
- Storage policies are checked at the start of the upload;
- policies are checked again at completion;
- if the policy changes during the upload and the user is no longer authorized, the upload fails.

Supabase recommends standard uploads for smaller files (around 6 MB or less); for larger files, use resumable uploads.

Sources:
- https://supabase.com/docs/guides/storage/uploads/faq
- https://supabase.com/docs/guides/storage/uploads/standard-uploads

### 1.2 Resumable uploads

For resumable uploads:
- policies are checked on each POST, PATCH and DELETE request and at completion;
- the resumable upload URL is valid up to 24 hours;
- a new upload URL is created for each upload;
- two clients uploading to the same upload URL are serialized; one succeeds and the other receives a 409 conflict;
- uploading to the same path with different upload URLs defaults to first successful completion; `x-upsert: true` changes this to last completion wins;
- incomplete/abandoned partial uploads are cleaned by Supabase's automated cleanup tasks.

This is a useful authorization property for larger learner uploads because access policy is re-evaluated during the transfer, not only when the URL is created.

Source: https://supabase.com/docs/guides/storage/uploads/resumable-uploads

### 1.3 Signed upload URLs

Supabase signed upload URLs:
- are valid for two hours;
- allow upload without a user session after the URL has been created;
- check Storage policies when the URL is created, not when the client uploads;
- cannot be individually revoked;
- can be invalidated in bulk by rotating/revoking the Storage URL-signing key;
- can complete after nominal expiry if the final request was initiated and verified before expiry;
- only allow overwrite when `upsert: true` was specified at URL creation.

For sensitive learner uploads, a signed URL is a bearer token with a policy time-of-check/time-of-use gap. Do not assume it is one-time use; the public documentation establishes the two-hour validity and overwrite behavior, not a one-use guarantee.

Sources:
- https://supabase.com/docs/guides/storage/uploads/faq
- https://supabase.com/docs/guides/storage/uploads/standard-uploads
- https://supabase.com/docs/guides/storage/security/signing-keys

### 1.4 Service-role key behavior

Supabase documents that a secret key or legacy service-role key bypasses RLS. Therefore:
- never put a service-role key in the browser;
- prefer the user's authenticated JWT for direct Storage uploads;
- if a trusted server creates upload intents or signed URLs with a privileged key, it must first verify the user and derive owner/tenant itself;
- do not treat a service-role upload as user-authorized merely because the client supplied a user ID.

Source: https://supabase.com/docs/guides/storage/uploads/faq

## 2. Quota and file-size comparison

| Dimension | Supabase Storage Free | Cloudflare R2 + Worker Free |
|---|---:|---:|
| Storage allowance | 1 GB | 10 GB-month Standard |
| Egress | Supabase quota applies; plan docs need dashboard confirmation | Free Internet egress |
| Maximum inbound file/request | 50 MB global Free Storage file-size limit | 100 MB request body on Free Cloudflare zone |
| Runtime CPU | Storage service managed | 10 ms CPU per Worker request |
| Runtime memory | Storage service managed | 128 MB per Worker isolate |
| Daily request cap | Not a Storage-specific request cap in the public quota table | 100,000 Worker requests/day/account |
| Authorization | Supabase Auth + RLS | Worker must verify user/tenant itself |
| Direct upload | Standard or TUS resumable; signed URL optional | Worker receives and streams body into R2 binding |
| RLS integration | Native Storage RLS | No Supabase Storage RLS; Worker owns authorization |
| Object-store activation | Included in Supabase project plan | R2 must be enabled/purchased before R2 API token creation; account activation conditions UNKNOWN |
| Backup | DB backup excludes Storage objects; Free lacks automatic daily DB backup | Independent object backup must be designed |

Sources:
- https://supabase.com/docs/guides/platform/billing-on-supabase
- https://supabase.com/docs/guides/storage/uploads/file-limits
- https://developers.cloudflare.com/r2/pricing/
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/r2/api/tokens/

## 3. Candidate Supabase Storage design for initial pilot

This is a design candidate, not a bucket or policy change.

### 3.1 Admission contract

1. Require a valid Supabase user session.
2. Derive `owner_id` from the verified JWT; never trust a body-supplied owner ID.
3. Server creates an opaque upload intent in the canonical registry.
4. Server generates an immutable path, for example `private/<owner-id>/<upload-intent-id>/<random-object-id>`; do not use the original filename as the key.
5. Enforce an application-level maximum of 25 MiB for the first pilot (proposed conservative cap aligned with the existing PDF helper's 25 MiB file cap; this is not a measured parser budget).
6. Check per-user and global quota before granting upload.
7. Use a private bucket and RLS policies that bind the first path segment to the authenticated user; verify the exact policy against the actual project.
8. Use `upsert: false`; never overwrite an accepted source version in place.
9. For files around 6 MB or less, standard upload is the simpler path. For larger files up to the application cap, use TUS resumable upload with user JWT so policy is checked per chunk.
10. On completion, server verifies object metadata, byte count, content signature and checksum before marking the object quarantined.
11. Only after isolated parsing and source review can the registry release it to retrieval.

### 3.2 Why 25 MiB is only a provisional application cap

- Existing `PDFKnowledgeIngestion` has a 25 MiB file-size limit.
- Existing `RAGKnowledgeBase` allows 50 MiB, which may exceed Supabase's 50 MB global Free limit depending on unit interpretation and upload overhead.
- A file-size limit does not prove safe parser memory, page count, OCR CPU or decompressed output.
- The 25 MiB cap is a product admission proposal, not a benchmark-derived resource bound.
- The actual limit must be reduced if target-worker measurements show lower safe capacity.

## 4. RLS policy design requirements

No SQL policy is proposed or applied here. Before implementation, policies must establish:

- bucket is private;
- authenticated user can upload only to their own immutable path;
- authenticated user cannot list or read another user's objects;
- no user can write to shared official-curriculum prefixes;
- user cannot set review status, source rights, teacher approval or verified state;
- only a trusted review role can change review state through the canonical registry;
- user cannot delete official source objects or another user's objects;
- service-role bypass is confined to server-side code after authentication and explicit authorization;
- public and anon roles have no unintended access.

A path convention alone is not a security policy. Verify RLS and grants against the live project.

## 5. Supabase Storage signed/resumable upload choice

| Upload mode | Authorization timing | Expiry | Best fit | Main risk |
|---|---|---|---|---|
| Standard with user JWT | At start and completion | No upload token expiry | Small files | Not ideal for large/unstable network uploads |
| TUS resumable with user JWT | Every POST/PATCH/DELETE and completion | Up to 24 hours | Larger files | Partial upload and retry lifecycle must be handled |
| Signed upload URL | At URL creation only | 2 hours | Sharing upload capability without session | Bearer token, cannot revoke individually, policy changes do not invalidate it |
| Signed resumable upload | At signed URL creation | 2 hours for signed URL | Large upload without session | Same policy timing gap as signed URL |

**Preferred initial policy:** authenticated user JWT with TUS for larger uploads. Signed URLs are not the default for private learner documents unless a concrete client constraint requires them.

## 6. Worker + R2 binding remains the scale-out alternative

Choose Worker + R2 only if:
- Supabase Storage's 1 GB quota is demonstrably insufficient;
- R2 is already activated or activation is explicitly accepted within $0 constraints;
- the Worker domain route and 100 MB body cap are confirmed;
- authentication and registry checks fit within 10 ms CPU;
- the Worker is fail-closed;
- streaming body and quota enforcement pass real tests;
- independent backup is defined.

The Worker should perform only:
- JWT/principal verification;
- upload-intent and quota check;
- strict Content-Length validation;
- streaming write to private R2 staging key;
- conditional create and object-size verification;
- status update/outbox event.

Do not run PDF parsing, OCR, antivirus, decompression or embedding in the Worker.

## 7. Durability applies to both options

Neither option removes the need for separate binary backup:
- Supabase database backups do not include Storage objects.
- Supabase Free has no automatic daily database backup.
- R2's durability is not an independent backup and its S3 API does not provide bucket versioning.
- If using R2, bucket lock and lifecycle policy must be designed around user deletion/retention rights.
- If using Supabase Storage, export database metadata and separately copy/verify the object bytes.
- A backup is only proven after restore and object-hash reconciliation.

Source: https://supabase.com/docs/guides/platform/backups

## 8. Decision matrix

| Criterion | Supabase Storage | Worker + R2 |
|---|---|---|
| Initial complexity | Lower | Higher |
| Native auth/RLS | Stronger integration | Custom Worker authorization |
| Free storage headroom | 1 GB | 10 GB-month |
| File cap | 50 MB Free | 100 MB Free zone request limit |
| Client credential exposure | None for user JWT standard/TUS; signed URL is bearer | None with Worker binding |
| Upload streaming | TUS/resumable | Worker stream to R2 binding |
| CPU limits | Managed service | 10 ms Worker CPU |
| Egress | Plan quota | Free |
| Backup gap | Separate Storage copy | Separate R2 copy |
| Existing repo integration | Supabase Auth already used; Storage upload not yet integrated | No Worker or R2 code/config |
| Operational burden | Lower | Higher |
| Current status | Candidate | Candidate |

## 9. Conditional selection rule

**Select Supabase Storage for the first limited pilot if all are true:**
1. actual Free Storage usage leaves enough headroom within 1 GB;
2. actual Free database quota/disk and project pause behavior are acceptable;
3. private bucket and RLS policies can be validated;
4. 25 MiB application file cap meets initial use cases;
5. separate database and object backup/restore plan is accepted;
6. the user wants to minimize new infrastructure.

**Select Worker + R2 only if one or more of the following is true:**
1. 1 GB Supabase Storage quota is demonstrably too small;
2. R2 is already activated and accepted as a $0 option;
3. Worker domain/CPU/body limits are validated;
4. R2 streaming ingress passes security and resource benchmarks;
5. the operational complexity is justified by actual volume.

**Do not select either option based only on advertised free quotas.** The actual project and account state is the deciding evidence.

## 10. Open evidence

| Evidence | Status |
|---|---|
| Actual Supabase plan and remaining Storage quota | UNKNOWN |
| Existing bucket inventory and RLS policies | UNKNOWN |
| Supabase object backup/recovery | UNKNOWN |
| Actual learner upload volume and max file size | UNKNOWN |
| R2 activation and billing prerequisites | UNKNOWN |
| R2 account usage and bucket configuration | UNKNOWN |
| Worker route domain eligibility | UNKNOWN |
| Worker CPU under real auth + streaming | NOT MEASURED |
| Supabase TUS upload behavior in MindLoom client | NOT TESTED |
| Correct upload/review UI/API | ABSENT in inspected repository branch |

## 11. Next sequence

1. Obtain explicit authorization and connect the correct MindLoom Supabase project.
2. Run the read-only inventory protocol in doc156; inspect plan, usage, Storage buckets, RLS and backup state.
3. Confirm the actual required document types, size/page range and initial user quota from product requirements.
4. If Supabase Storage is sufficient, finalize a private bucket/RLS policy and upload lifecycle design; no R2 Worker is needed for the first pilot.
5. If Supabase Storage is insufficient, inspect R2 and Worker account/domain eligibility; run a non-production streaming benchmark only after explicit approval.
6. Only after the provider decision, update the canonical registry and implementation plan.
7. Do not expose upload/review UI or claim the feature exists until the complete authorized workflow is implemented and tested.

**Final status:** IN_RESEARCH / DRAFT. Supabase Storage is the lower-complexity initial-pilot candidate; Worker+R2 is the scale/egress candidate if account and runtime constraints justify it. No live account state is known and no implementation or account mutation occurred.
