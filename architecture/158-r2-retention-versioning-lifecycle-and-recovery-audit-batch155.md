# 158 — R2 Retention, Versioning, Lifecycle & Recovery Audit (Batch 155)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 155 — object retention and recovery semantics  
**Document ID:** MINDLOOM-R2-RETENTION-158  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-doc review only; no R2 account/bucket inspection  
**Parent documents:** 147–157  
**Scope:** R2 S3 versioning compatibility, bucket locks, lifecycle cleanup, incomplete multipart uploads, consistency, access logs, deletion and independent backup boundaries.  
**Change type:** Documentation only. No account, bucket, lock, lifecycle rule, object, API token, database, code, dependency, test, merge or deployment changed.

---

## 0. Executive conclusion

R2's high durability and strong consistency do not provide the same features as object versioning, independent backup, retention governance or a complete audit log.

This batch establishes five important design constraints:

1. **Do not assume S3 object versioning exists in R2.** R2's S3 compatibility page marks `GetBucketVersioning` and `PutBucketVersioning` as unimplemented. The standard S3 Object Lock API is also listed as unsupported.
2. **R2 Bucket Lock is a separate Cloudflare-specific feature.** It can prevent overwrites and deletions for a period, until a date or indefinitely. It is not the same as S3 versioning or a backup copy.
3. **Bucket locks override lifecycle deletion.** A global or overly broad lock can make cleanup and user deletion impossible until retention ends. A bucket cannot be emptied while lock rules remain configured.
4. **Lifecycle rules are not immediate deletion.** Objects are typically removed within 24 hours of their expiration timestamp. A custom lifecycle replacement can remove the default seven-day incomplete-multipart-abort rule if that rule is omitted.
5. **R2 Data Access Logs are best-effort, not a complete audit trail.** They are asynchronous, may be delayed or omitted, and exclude requests with HTTP status 400 or higher.

**Architecture consequence:** use immutable server-generated object keys, explicit Postgres retention/deletion state, narrow prefix-scoped locks only where justified, explicit lifecycle rules, application-level append-only audit events and an independent backup copy. Do not treat R2 as the only recovery mechanism.

## 1. S3 compatibility gaps: versioning and Object Lock

Cloudflare's S3 API compatibility page lists:
- `GetBucketVersioning`: unsupported;
- `PutBucketVersioning`: unsupported;
- S3 Object Lock configuration and object-lock headers: unsupported.

This means ordinary S3 SDK code cannot safely assume AWS S3 versioning or S3 Object Lock semantics when pointed at R2.

Sources:
- https://developers.cloudflare.com/r2/api/s3/api/
- https://developers.cloudflare.com/r2/get-started/s3/

### 1.1 Consequence for MindLoom

Do not design:
- "overwrite source key, then restore prior S3 version";
- "turn on S3 bucket versioning and retain old versions";
- "use S3 Object Lock headers on PutObject";
- "depend on S3 version IDs for audit lineage".

Instead:
- every accepted source version gets a new server-generated immutable key;
- a Postgres source-version record binds the key to SHA-256, size, source identity and rights state;
- old source versions are retained/deleted by an explicit policy;
- if rollback is required, the registry points to a prior immutable object, not a prior S3 version ID.

## 2. Cloudflare-specific Bucket Lock

R2 Bucket Lock is configured through the Cloudflare dashboard, CLI or Cloudflare API—not the S3 Object Lock API.

Current documented behavior:
- up to 1,000 lock rules per bucket;
- each rule matches a key prefix and specifies a retention period;
- rules may retain objects for a duration, until a date or indefinitely;
- rules apply to existing and newly created objects matching the prefix;
- once a rule update succeeds, overwrite and deletion of protected objects are blocked;
- lifecycle rules cannot delete locked objects;
- the strictest applicable retention rule takes precedence;
- a bucket cannot be emptied while any bucket-lock rules are configured.

Sources:
- https://developers.cloudflare.com/r2/buckets/bucket-locks/
- https://developers.cloudflare.com/r2/api/s3/api/

### 2.1 Retention versus deletion rights

A global indefinite lock is unsafe as a default for MindLoom because:
- a learner may request deletion of a personal upload;
- a source may be found to violate copyright or license terms;
- an ingestion may have captured private data accidentally;
- a source may need removal after a legal or security review;
- storage quota may need to be reclaimed.

A lock may legally or operationally prevent deletion until the retention period ends. Do not enable global or indefinite locks without a documented retention requirement and an explicit exception/deletion process.

### 2.2 Candidate prefix policy

If R2 is selected, the following is a conceptual policy, not a bucket configuration:

| Prefix | Lock policy | Lifecycle policy | Rationale |
|---|---|---|---|
| `staging/` | No lock | Short expiry, e.g. 1 day | Temporary uploads must be cleanable |
| `quarantine/` | No indefinite lock | Explicit short review/expiry workflow | Rejected/malicious content must be removable |
| `approved-source/` | Only narrow time-bound lock if rights/retention policy requires | No auto-delete before registry review | Approved immutable source versions |
| `user-private/` | No global indefinite lock | Owner-controlled deletion/retention | Personal data must remain deletable |
| `backup/` | Separate backup retention policy | Expiry only after verified newer backup and retention review | Recovery copies |

The registry must remain authoritative for source rights, retention, deletion request and legal hold state. Object-store prefix alone is not an authorization model.

## 3. Lifecycle rules and multipart cleanup

Cloudflare R2 lifecycle rules can:
- delete objects after a configured age;
- transition objects from Standard to Infrequent Access;
- abort incomplete multipart uploads.

Current behavior:
- objects are typically removed within 24 hours of the `x-amz-expiration` value;
- existing objects may take longer to transition after lifecycle configuration changes;
- once deleted, an object is no longer billable;
- new buckets have a default rule to abort incomplete multipart uploads after seven days;
- a lifecycle configuration can have up to 1,000 rules;
- replacing lifecycle rules via the Cloudflare API is destructive: rules omitted from the replacement are removed, including the default multipart-abort rule.

Sources:
- https://developers.cloudflare.com/r2/buckets/object-lifecycles/
- https://developers.cloudflare.com/r2/objects/upload-objects/
- https://developers.cloudflare.com/api/r2/buckets/lifecycle/methods/replace/

### 3.1 Lifecycle replacement hazard

A future script that sends a lifecycle configuration containing only `staging/` expiration can unintentionally remove the default incomplete multipart abort rule. This may leave incomplete uploads behind and consume storage until explicitly aborted or a correct lifecycle rule is restored.

Required control:
- read the current lifecycle configuration before changes;
- build the full desired configuration, not a partial patch;
- preserve or explicitly re-add the seven-day incomplete multipart abort rule;
- review every prefix before enabling expiration;
- treat lifecycle configuration replacement as a destructive administrative operation;
- verify the resulting rules after change.

No lifecycle rule should be created during this research.

### 3.2 Deletion is not instant

A lifecycle expiration timestamp is not proof that the object is already gone. For a user deletion request:
1. mark the source/object as deletion-pending in Postgres;
2. call the object delete API;
3. verify the object no longer exists;
4. invalidate retrieval projections and download URL issuance;
5. record the deletion confirmation;
6. use lifecycle only as a secondary cleanup mechanism.

If a Bucket Lock applies, the delete may be blocked. Report that conflict rather than marking deletion complete.

## 4. Storage classes and free-tier implications

R2 Standard:
- no minimum storage duration;
- no retrieval processing fee;
- no egress fee;
- eligible for the published 10 GB-month Free allowance.

R2 Infrequent Access:
- 30-day minimum storage duration;
- retrieval processing fee;
- objects deleted, moved or replaced before the minimum duration still incur the 30-day minimum storage charge;
- not included in the Standard free tier.

Source: https://developers.cloudflare.com/r2/buckets/storage-classes/

For MindLoom's $0-constrained pilot:
- use Standard only unless a measured workload proves a different class is better;
- do not transition learner uploads to Infrequent Access just to reduce the storage rate;
- staging objects are short-lived, so Infrequent Access is especially unsuitable;
- include retained and locked objects in the quota forecast.

## 5. Consistency, caching and deletion

R2 documents strong consistency for object writes, metadata updates, deletion and object listing. A direct S3 API or Workers API request sees the current object state.

However, when a custom domain is configured with Cloudflare cache:
- a deleted object may remain available from cache;
- an overwritten object may continue serving the old cached bytes until TTL/eviction/purge;
- cached 404 responses can delay visibility of a newly uploaded object.

Source: https://developers.cloudflare.com/r2/reference/consistency/

For private MindLoom source documents:
- use the private S3 API/Workers access path, not a public custom domain;
- do not cache private objects as public assets;
- authorize every download before issuing a short-lived presigned GET;
- do not mark deletion complete based on a cached HTTP response;
- use object-store HEAD/GET via the authenticated backend and verify the registry state.

## 6. Data Access Logs are not the audit ledger

R2 Data Access Logs provide per-request records for object operations, but Cloudflare documents that:
- delivery is asynchronous and best-effort;
- events may be delayed or omitted;
- only requests with status codes below 400 are included;
- failed requests with status 400 or higher are excluded;
- logs are not a complete record of bucket activity.

Source: https://developers.cloudflare.com/r2/buckets/data-access-logs/

Therefore:
- use R2 logs as supplemental operational evidence;
- do not use them as the only proof of who accessed/deleted/overwrote a source;
- maintain an application-level append-only audit event in Postgres for upload intent, verification, promotion, approval, download authorization, deletion request and deletion confirmation;
- correlate event IDs with object key, source-version ID, checksum and authenticated principal;
- never log presigned URL query strings or credentials.

## 7. Recovery model without native S3 versioning

R2's stated object durability is not a backup policy. A user error, compromised API token, wrong prefix delete or approved deletion can still remove the only application copy.

Candidate recovery design:
1. Immutable source key per version; no overwrite-in-place.
2. Postgres stores each source version and checksum; never mutate a historical source-version row into a new version.
3. Separate backup copy in a different failure/account boundary; a second prefix in the same bucket is not an independent backup.
4. Periodic object inventory and checksum reconciliation.
5. Database export includes registry metadata, not object bytes.
6. Restore drill creates a clean database, restores object inventory/copies, validates every registry reference and hash, then rebuilds the retrieval projection.
7. Keep backup retention and user deletion/legal obligations explicit; backup deletion may be delayed by the backup retention policy, but must be bounded and documented.
8. Do not rely on bucket locks to substitute for backup copies.

R2 Bucket Lock may protect an approved immutable object from overwrite/deletion during a justified retention window, but it does not provide a previous version after an earlier bad write and does not create a second copy.

## 8. Acceptance checks before R2 can be approved

These are future acceptance requirements; none was executed.

### Configuration
- S3 versioning calls are not used.
- No S3 Object Lock headers or API calls are assumed.
- Bucket Lock rules are read and documented before use.
- Staging/quarantine/user-private prefixes are excluded from long-term locks.
- Lifecycle configuration includes incomplete multipart abort rule.
- No public bucket/custom-domain access is enabled for private source data.

### Runtime
- A source version always receives a unique immutable object key.
- A client cannot write the final key.
- Presigned URL replay cannot alter a finalized object.
- Server verifies size, detected MIME and SHA-256 after upload.
- Delete requests respect registry retention/legal-hold state and confirm object absence.
- A cached object cannot bypass a revoked registry authorization.

### Recovery and audit
- R2 Data Access Logs are supplemental only.
- Application-level audit events are append-only and tied to a verified principal.
- Backup copy exists outside the primary R2 account/bucket failure boundary.
- Database + object restore and hash reconciliation are successfully demonstrated.
- Lifecycle and lock rules are included in recovery documentation.

## 9. Open questions

| Question | Current status |
|---|---|
| Does the user's Cloudflare account have R2 enabled? | UNKNOWN |
| What buckets, storage usage and operation usage exist? | UNKNOWN |
| Are Bucket Lock rules already configured? | UNKNOWN |
| Are lifecycle rules configured and does the seven-day multipart abort rule remain? | UNKNOWN |
| Is there an independent object backup? | UNKNOWN |
| Does MindLoom need time-bound retention or immediate user deletion? | Owner policy decision pending |
| Does any jurisdiction/data residency requirement constrain bucket location? | UNKNOWN |
| Can R2 direct PUT size be reliably capped in the intended browser client? | Must be tested |
| Are R2 Data Access Logs enabled and retained? | UNKNOWN |

## 10. Next sequence

1. Do not create a bucket or configure retention rules yet.
2. If the owner wants R2 considered, inspect the actual account/bucket metadata read-only.
3. Review existing lifecycle rules before any proposed change; never replace rules without preserving multipart-abort behavior.
4. Decide source retention and user-deletion obligations before considering Bucket Lock.
5. If version history is required, use immutable object keys plus registry version records and an independent backup copy; do not assume S3 versioning.
6. Build the acceptance test plan for URL replay, final-key immutability, deletion, lifecycle and restore.
7. Only after account inspection and owner approval may a non-production bucket be used to test the upload flow.

**Final status:** IN_RESEARCH / DRAFT. R2 lifecycle, bucket-lock and S3 compatibility limitations are documented. No R2 account/bucket, object, retention rule, lifecycle rule or upload was inspected or changed.
