# 154 — Supabase Free-Tier & R2 Durable Storage Feasibility Assessment (Batch 151)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 151 — durable source storage and zero-cost quota feasibility  
**Document ID:** MINDLOOM-STORAGE-FEASIBILITY-154  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-plan research and repository architecture assessment; no connected-account inspection  
**Parent documents:** 147–153, especially 151–153  
**Scope:** Supabase Free plan database/storage quotas, pause and backup semantics, Cloudflare R2 Standard free allowance, source-of-truth separation, object lifecycle, recovery and $0 feasibility.  
**Change type:** Documentation only. No code, SQL, migration, Storage bucket, Cloudflare resource, test, dependency, account setting, merge or deployment changed.

> Public plan documentation is not evidence of the user's actual organization plan, live usage, bucket configuration or project state. All account-specific values remain UNKNOWN until an authorized read-only inspection.

---

## 0. Executive decision

Batch 150 established that the repository's Render Free blueprint has an ephemeral filesystem and cannot provide durable local SQLite RAG storage. This batch evaluates the next possible data plane without assuming that the connected Supabase account is on the Free plan or that its quotas are unused.

**Provisional direction for a $0-constrained design:**
- Supabase Postgres is the candidate system of record for structured metadata, source/edition identity, ownership, rights, review decisions, claim links and outbox state.
- A private object store is the candidate owner of original document bytes and immutable binary artifacts.
- Cloudflare R2 Standard is a viable candidate for source blobs within its published free monthly allowance, but it introduces a second provider and does not supply Postgres transactions, user RLS or a registry.
- Any search/RAG index is a derived, rebuildable projection. It must not become the only copy of source truth.
- Free-plan use can be appropriate for a prototype or controlled pilot, but public documentation alone does not establish production availability, backup recovery, data residency, support, or quota headroom.

**No provider is selected or approved in this document.** A read-only inspection of the actual Supabase organization/project and Cloudflare account is still required before a decision.

## 1. Supabase Free plan: current public limits

Official Supabase billing documentation currently lists the following Free quotas:

| Resource | Published Free allowance | Architecture consequence |
|---|---:|---|
| Database size | 500 MB per project | Keep registry metadata compact; do not assume room for large full-text corpora and embeddings |
| File Storage | 1 GB | Suitable for a small controlled file pilot, not an unlimited learner-upload repository |
| Egress | 5 GB in billing quota table | Must budget source downloads and retrieval responses conservatively |
| Monthly active users | 50,000 | This is an Auth quota, not a guarantee of database throughput |
| Edge Function invocations | 500,000 | Not a substitute for an independently measured parser/worker runtime |
| Compute | Shared CPU, 500 MB RAM in current public Free-plan descriptions | Native PDF/OCR/embedding work should not be placed in the database process |
| Global upload file-size limit | 50 MB maximum on Free | Enforce a lower application-level limit if parsing and storage budgets require it |
| Active Free projects | 2 | Organization-level project capacity is constrained |
| Inactivity pause | Low-activity Free projects may pause after 7 days | The application must tolerate database unavailability and resume/recovery delay |

Sources:
- https://supabase.com/pricing
- https://supabase.com/docs/guides/platform/billing-on-supabase
- https://supabase.com/docs/guides/storage/uploads/file-limits
- https://supabase.com/docs/guides/platform/free-project-pausing
- https://supabase.com/kb/faqs/platform/database-only-cost

### 1.1 Database quota is not the same as physical disk capacity

Supabase's database-size guide makes an important distinction:
- the Free plan has a 500 MB database-size quota for billing/fair-use purposes;
- a Free project has a fixed 2 GB physical disk, without autoscaling;
- at 95% physical disk usage, the database can enter read-only mode;
- if the disk fills, Postgres can shut down;
- WAL consumes disk in addition to table/index data and can grow rapidly during bulk writes, deletes and index builds;
- a new project may already use approximately 40–60 MB for installed extensions, schemas and default Postgres data.

The 500 MB database quota does not itself trigger the 95% physical-disk read-only behavior. These are separate constraints. Do not treat the 2 GB disk as permission to use 2 GB of billable database data.

Source: https://supabase.com/docs/guides/platform/database-size

### 1.2 Documentation discrepancy: egress allowance

The current billing guide lists 5 GB egress for Free, while the Storage bandwidth guide describes 10 GB total bandwidth as 5 GB cached plus 5 GB uncached. These are differently described usage views and must not be silently combined into a single larger application budget.

Conservative architecture rule:
- use 5 GB/month as the provisional planning ceiling until the live dashboard's usage metric and quota definition are inspected;
- record cached and uncached traffic separately;
- include database, Storage, Functions and signed-object downloads where applicable;
- do not use a free-tier quota figure as a measured application capacity.

Sources:
- https://supabase.com/docs/guides/platform/billing-on-supabase
- https://supabase.com/docs/guides/storage/serving/bandwidth

### 1.3 Upload size and parser admission are separate limits

The Free plan's 50 MB global file limit is a provider ceiling, not a safe parser limit. Supabase recommends standard upload for files up to about 6 MB and resumable upload for larger files. MindLoom must apply its own stricter limits for:
- accepted MIME and file signatures;
- compressed and decompressed size;
- page count and extracted character count;
- image dimensions and pixel count;
- parser CPU, memory and wall-time;
- tenant storage quota;
- duplicate hash and idempotency;
- malware/content scanning and quarantine state.

A 50 MB upload can expand substantially when parsed or decompressed. The application-level admission limit must be derived from isolated parser measurements, not copied from the provider's maximum.

Sources:
- https://supabase.com/docs/guides/storage/uploads/file-limits
- https://supabase.com/docs/guides/storage/uploads/standard-uploads

## 2. Free-plan durability and recovery constraints

### 2.1 Database backups

Supabase's current backup guide says:
- automatic daily database backups are available on Pro, Team and Enterprise;
- Free projects should regularly export data with Supabase CLI `db dump` and maintain off-site backups;
- database backups do not include the binary objects stored through the Storage API;
- restoring database metadata does not restore Storage objects deleted after the backup.

Therefore, a database dump alone is not a complete MindLoom source-registry backup. The backup manifest must bind the database snapshot to a separately verified object inventory and content hashes.

Sources:
- https://supabase.com/docs/guides/platform/backups
- https://supabase.com/kb/faqs/platform/free-plan-backups

### 2.2 Inactivity pause

Supabase states that Free projects with insufficient user database activity over a seven-day period may be paused. A paused project can be restored through the dashboard for up to one year; this is a recovery window, not a production availability guarantee.

Architecture implications:
- the API must handle a paused/unavailable database as a recoverable dependency outage;
- no lesson request may interpret a missing database as an empty approved knowledge base;
- no source review, ownership or rights decision may be accepted from a local in-memory fallback;
- health status must distinguish database unavailable, database paused/unknown, read-only and healthy;
- resume procedures must be documented and tested outside production;
- do not generate artificial user traffic solely to disguise the platform's inactivity policy.

Source: https://supabase.com/docs/guides/platform/free-project-pausing

### 2.3 Recovery objectives

No RPO/RTO value is assumed. The architecture must define these with the owner before release.

At minimum, measure and record:
- last successful database export time and digest;
- last successful object inventory and digest;
- age of the oldest restorable database backup;
- object-store recovery and listing verification;
- maximum acknowledged-but-not-durable ingestion window;
- time to restore database metadata and reconcile object references;
- time to rebuild derived search projections;
- user-visible degraded behavior during recovery.

A successful `db dump` command is not proof that the dump is restorable. Recovery evidence requires a clean restore into an isolated target and row/object/hash reconciliation.

## 3. Cloudflare R2 Standard: public free allowance

Cloudflare's current R2 pricing documentation publishes the following monthly Standard-storage free tier:

| Resource | Free allowance |
|---|---:|
| Stored data | 10 GB-month |
| Class A operations | 1 million requests/month |
| Class B operations | 10 million requests/month |
| Internet egress | Free |

Important conditions:
- the free tier applies to Standard storage, not Infrequent Access;
- requests and storage are metered monthly;
- usage beyond free allowance is billable;
- Cloudflare announced a Standard storage price change effective 2027 for paid overage; this does not change the published free allowance;
- R2 implements an S3-compatible API, but not every S3 operation/feature is identical;
- presigned URLs provide temporary access to a specific object and operation, but anyone holding a valid URL can use it until expiry.

Sources:
- https://developers.cloudflare.com/r2/pricing/
- https://developers.cloudflare.com/r2/api/s3/api/
- https://developers.cloudflare.com/r2/api/s3/presigned-urls/
- https://developers.cloudflare.com/r2/reference/durability/

Cloudflare describes R2 Standard as designed for 11-nines annual durability. This is a provider-stated durability design claim; it is not a substitute for application-level backups, deletion recovery, account security or a contractual availability guarantee.

## 4. Candidate data ownership model

This is a design candidate, not an approved provider decision.

| Data class | Authoritative owner | Secondary/rebuild policy |
|---|---|---|
| Source identity, edition, provenance, rights and review events | Supabase Postgres registry | Scheduled encrypted database export, restored and reconciled |
| Original PDF/DOCX/image bytes | Private object store (Supabase Storage or R2 after approval) | Separate object inventory, SHA-256 and independent backup copy |
| Extracted text/page artefacts | Versioned derived object or database record according to size and sensitivity | Rebuild from original bytes where rights and parser version permit |
| Claims, evidence spans and reviewer decisions | Supabase Postgres registry | Included in database export; append-only audit history |
| Retrieval chunks / lexical index / embeddings | Derived projection | Rebuildable from approved source records; never sole source of truth |
| Temporary parser/OCR files | Isolated worker scratch space | No durable ownership; expire after job completion |
| Learner-private uploads | User-scoped private object namespace plus owner-bound metadata | User deletion/retention rules; never merged into shared official curriculum corpus |

### 4.1 Why the current SQLite RAG store is not the durable owner

Batch 150 found that:
- the Render Free blueprint has no persistent disk;
- the RAG database path defaults to local `data/knowledge/mindloom_rag.sqlite3`;
- retrieval code is reachable through the Subject Engines;
- no production ingestion or public review route was found in the inspected API path;
- a local SQLite file on that deployment cannot be assumed to survive restart, redeploy or spin-down.

Do not solve this by adding another local cache or copying the SQLite database to each API instance. The durable source registry and derived retrieval index must have explicit, separate ownership.

## 5. Supabase Storage vs R2: decision matrix

| Dimension | Supabase Storage Free | Cloudflare R2 Standard Free |
|---|---|---|
| Published storage allowance | 1 GB | 10 GB-month |
| Max single-file limit | 50 MB global maximum on Free | S3-compatible object storage; application must enforce its own maximum |
| User authorization | Supabase Storage object RLS | Must be enforced by backend-issued scoped credentials/presigned URLs and registry authorization |
| Private access | Private buckets and time-limited signed URLs | Private bucket/object access with presigned URLs |
| Egress | Supabase quota applies | Internet egress free |
| DB transaction with registry | Same Supabase Postgres project for metadata, but binary storage still has separate lifecycle | Separate provider; no shared transaction with Supabase Postgres |
| Backup | Database backup does not include object bytes; Free has no automatic daily DB backup | Object backup/versioning policy must be designed separately |
| Operational complexity | Lower if app already uses Supabase Auth/Storage | Higher: second provider, credentials, object reconciliation and lifecycle |
| Portability | Supabase-specific Storage API and policy model | S3-compatible API, with documented compatibility differences |
| Main risk | Small free quota and Free-plan project pause/backup constraints | Cross-provider authorization/consistency and accidental public/presigned URL exposure |

### Provisional selection rule

- Prefer Supabase Storage for a small, private, user-owned upload pilot when the actual project has enough unused quota and minimizing operational complexity is more important than the 1 GB ceiling.
- Consider R2 for shared source binaries or backup copies when the 10 GB free allowance is valuable and the team accepts a separate object-store integration.
- Do not store private user files in a public bucket or public R2 endpoint.
- Do not use a service-role/secret key in the browser.
- Do not assume Storage object ownership metadata alone enforces authorization; policies must explicitly compare authenticated identity and object path/tenant.
- Do not make a final selection until actual quotas, region, policy configuration, rights and backup recovery have been inspected.

## 6. Cross-provider consistency contract

Supabase Postgres and R2 cannot participate in one atomic database transaction. The design must use a state machine and reconciliation, not pretend that an upload and database write are atomic.

Candidate lifecycle:

1. Create a server-owned upload intent with principal, tenant, object key, expected size, accepted media type, idempotency key and expiry.
2. Generate a short-lived, single-object upload authorization; never return broad account credentials.
3. Upload bytes directly to the private object store.
4. Verify object existence, exact byte count, checksum and metadata from the server side.
5. Mark the object `quarantined`; do not expose it to retrieval or teaching.
6. Run isolated file validation, malware/content checks and bounded extraction.
7. Persist source/edition/provenance/rights metadata and an outbox event transactionally in Postgres.
8. Project approved/releasable records into the derived retrieval index asynchronously and idempotently.
9. On failure, retain a diagnosable state; never silently treat an unverified object as approved.
10. Reconcile orphan objects, missing objects, expired upload intents and stale projection events on a scheduled basis.
11. Deletion uses a tombstone and explicit object deletion/confirmation; database deletion alone is not proof the binary disappeared.
12. Re-check user/tenant authorization before issuing a download URL.

The object key must be server-generated and immutable. A user-supplied filename is display metadata, not an authorization boundary or canonical storage path.

### 6.1 Required object metadata

At minimum:
- opaque object ID;
- tenant/user owner ID;
- provider, bucket and immutable object key;
- content SHA-256;
- byte count;
- declared and detected MIME type;
- original filename (display-only);
- upload intent and idempotency key;
- quarantine/scan state;
- source/edition or personal-upload classification;
- rights/retention/deletion state;
- created/verified/deleted timestamps;
- backup-copy state and last reconciliation result.

### 6.2 Backup completeness

A complete recovery set consists of:
1. database dump and schema/migration version;
2. object inventory manifest;
3. object bytes or a verified independent copy;
4. content hashes and byte counts;
5. registry-to-object reference map;
6. encryption/key recovery procedure;
7. restore-and-reconcile report.

Supabase's database backup does not include Storage object bytes. R2 storage durability does not provide an independent backup if the only copy is in that same R2 account. At least one recovery copy must be outside the failure/deletion boundary being protected.

## 7. Vector/RAG budget: do not spend the database quota prematurely

Supabase documents pgvector as a supported Postgres extension and currently documents up to 2,000 dimensions for `vector` in pgvector 0.7+. But extension support does not imply that a Free database has enough storage or RAM for a large embedding corpus.

For illustration only, raw float32 vector payload is approximately:
- 768 dimensions: 3,072 bytes/vector;
- 1,536 dimensions: 6,144 bytes/vector;
- 10,000 vectors × 1,536 dimensions: about 58.6 MiB raw vector values;
- 50,000 vectors × 1,536 dimensions: about 293 MiB raw vector values;
- 100,000 vectors × 1,536 dimensions: about 586 MiB raw vector values.

These are lower-bound payload estimates. They exclude Postgres row overhead, text chunks, metadata, TOAST, indexes, WAL, extension overhead and backup copies. A 100k × 1,536 float32 corpus therefore exceeds the 500 MB Free database quota before those additional costs.

Provisional rule:
- do not add embeddings or vector indexes to the initial registry migration;
- start with authoritative metadata and a compact, bounded lexical retrieval projection only if the product requires it;
- keep full source bytes outside the database;
- benchmark retrieval quality and storage usage before selecting embedding dimensions, chunk size or index type;
- keep the retrieval projection rebuildable and optional.

Sources:
- https://supabase.com/docs/guides/database/extensions/pgvector
- https://supabase.com/docs/guides/ai/vector-indexes
- https://supabase.com/docs/guides/platform/database-size

## 8. Risks and controls

| Risk | Required control |
|---|---|
| Free quota exhaustion creates unexpected bill or write failure | Per-user and global quotas; dashboard alerts; hard stop before free allowance; no implicit paid overage |
| Database disk/WAL exhaustion | Small batch writes; monitor both database quota and physical disk; avoid large index builds on live Free project |
| Free project pause | Explicit dependency-unavailable state, recovery runbook, no fake empty corpus |
| Missing DB automatic backups | Scheduled encrypted export, off-site object copy, restore drill and owner alert |
| Storage object not covered by DB backup | Separate object inventory, hash verification and independent binary backup |
| R2 presigned URL leakage | Short expiry, single object/operation, authorization before issuance, no URL logging |
| Cross-provider partial failure | Upload-intent state machine, outbox, idempotency, orphan reconciliation |
| Public bucket/object exposure | Private-by-default, deny-by-default policies, explicit owner/tenant authorization |
| Parser/decompression amplification | Quarantine, isolated process, measured file/page/expanded-byte/CPU/RSS limits |
| Search index drift | Projection version, idempotent rebuild, source hash binding, index-health state |
| Personal data mixed with official curriculum | Separate namespaces, ownership, retention, deletion and rights workflows |

## 9. Live inspection required before provider selection

The following must be read-only and must not expose secrets or source content:

### Supabase
- exact organization and project identity;
- organization plan and active project count;
- database size quota and current usage;
- physical disk usage and read-only status;
- RAM/compute size and connection limits;
- Storage total usage, bucket inventory and per-bucket limits;
- egress and monthly active-user usage;
- RLS policies on application and Storage objects;
- default privileges, function ACLs and exposed schemas;
- backup/export availability and last successful off-site export;
- project pause status and last activity.

### Cloudflare R2, if the user has an account and wants it considered
- account identity only;
- R2 enabled status;
- bucket list and storage usage;
- Class A/Class B operation usage;
- lifecycle, public-access and object-lock/versioning configuration where available;
- current billing/spend settings;
- no object contents or secret values.

### Render
The previously connected Render workspace was identified as unrelated to the MindLoom deployment. Do not inspect or mutate that workspace. Live Render plan/branch/service verification remains blocked until the correct MindLoom workspace is explicitly connected or otherwise authorized.

## 10. Research conclusion and next sequence

**What is now established from public sources:**
- Supabase Free is constrained by a 500 MB database quota, 1 GB Storage quota, 50 MB maximum upload limit, inactivity pausing and no automatic daily DB backups.
- The physical 2 GB disk is a separate limit from the 500 MB database quota; WAL can exhaust disk independently.
- Supabase DB backups do not back up Storage object bytes.
- Cloudflare R2 Standard has a published 10 GB-month / 1M Class A / 10M Class B free allowance and free Internet egress.
- R2 can be accessed through an S3-compatible API and presigned URLs, but it is not a substitute for the registry's authorization and ownership model.
- Large embedding corpora can consume the Supabase Free database quota quickly; no vector deployment is justified without measured need.

**Still UNKNOWN:**
- the user's actual Supabase plan, usage, quotas, backups and policies;
- whether the project has sufficient unused Storage and database capacity;
- whether Cloudflare R2 is enabled or available in the user's account;
- whether any live Render override differs from the repository blueprint;
- actual data volume, growth rate, object count, download rate and restore objectives.

**Next batch:**
1. Obtain the user's explicit authorization and the correct connected Supabase project.
2. Perform a read-only metadata/quota/security inventory; do not read learner documents or secrets.
3. If R2 is to be considered, perform a read-only account/bucket/usage inventory.
4. Reconcile actual plan/usage against this public quota matrix.
5. Produce a cost-zero capacity forecast using actual data volume and request counts.
6. Choose one authoritative object store and specify a complete independent backup/restore drill.
7. Only then finalize the durable source-registry storage architecture.

No migration, code, dependency, database, bucket, account setting, test, merge or deployment was changed.

---

## 11. Official references

- Supabase billing and quotas: https://supabase.com/docs/guides/platform/billing-on-supabase
- Supabase database and disk size: https://supabase.com/docs/guides/platform/database-size
- Supabase Free project pausing: https://supabase.com/docs/guides/platform/free-project-pausing
- Supabase database backups: https://supabase.com/docs/guides/platform/backups
- Supabase Storage upload limits: https://supabase.com/docs/guides/storage/uploads/file-limits
- Supabase Storage access control: https://supabase.com/docs/guides/storage/security/access-control
- Supabase Storage ownership: https://supabase.com/docs/guides/storage/security/ownership
- Supabase pgvector: https://supabase.com/docs/guides/database/extensions/pgvector
- Supabase vector indexes: https://supabase.com/docs/guides/ai/vector-indexes
- Cloudflare R2 pricing: https://developers.cloudflare.com/r2/pricing/
- Cloudflare R2 S3 compatibility: https://developers.cloudflare.com/r2/api/s3/api/
- Cloudflare R2 presigned URLs: https://developers.cloudflare.com/r2/api/s3/presigned-urls/
- Cloudflare R2 durability: https://developers.cloudflare.com/r2/reference/durability/

**Final status:** IN_RESEARCH / DRAFT. Public free-tier feasibility and data-ownership trade-offs are documented; actual connected-account state and the final provider selection remain unknown. No implementation or account mutation occurred.
