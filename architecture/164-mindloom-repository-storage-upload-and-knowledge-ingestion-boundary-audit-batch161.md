# 164 — MindLoom Repository Storage Upload & Knowledge Ingestion Boundary Audit (Batch 161)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 161 — repository evidence audit of Supabase and knowledge ingestion boundaries  
**Document ID:** MINDLOOM-REPO-STORAGE-164  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only GitHub source audit  
**Source branch audited:** main  
**Source branch head:** 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Documentation branch:** docs/mindloom-architecture-plan  
**Scope:** Browser Supabase client, API Supabase request wrapper, service-role usage, RLS migration, local PDF and Markdown ingestion, documentation claims, and missing production upload lifecycle.  
**Change type:** Documentation only. No application source, SQL, test, dependency, account, bucket, policy, database, merge or deployment changed.

---

## 0. Executive conclusion

The read-only repository audit found a critical distinction:

**MindLoom currently has Supabase Auth/database integration and local knowledge-ingestion utilities, but the inspected source branch does not establish a production Supabase Storage upload pipeline.**

Evidence:
- Browser client in lib/supabase.ts is configured with the public publishable key and PKCE session persistence.
- API request wrapper in api/index.py supports authenticated user JWT requests and server-only service-role/secret-key requests for PostgREST/Auth.
- Existing RLS migration hardens student-data tables, but the inspected migration does not define Storage bucket or storage.objects policies.
- PDFKnowledgeIngestion reads a local filesystem path and extracts text with pypdf; it does not upload or persist binary objects.
- UniversalKnowledgeIngestion reads local Markdown/text under a repository knowledge directory; it does not upload files or write to Supabase Storage.
- The docs explicitly say PDF/OCR, DOCX and web crawling are not included in the universal ingestion path; OCR is only an optional callback, not a configured production provider.
- API source search found no Storage REST endpoint, Storage SDK upload, signed upload URL or bucket binding in api/index.py.

This means the previous architecture discussions about Supabase Storage and Worker+R2 are future design choices, not descriptions of a feature already implemented. The upload UI/API and persistent binary lifecycle must not be represented as existing.

## 1. Source snapshot and scope

Audited source branch: main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

Files read:
- lib/supabase.ts
- api/index.py
- src/engines/pdf_knowledge_ingestion.py
- src/engines/universal_knowledge_ingestion.py
- docs/UNIVERSAL_KNOWLEDGE_INGESTION.md
- docs/PDF_OCR_INGESTION.md
- supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql
- tests/test_supabase_api_key_headers.py

Repository tree scan found these related paths:
- docs/PDF_OCR_INGESTION.md
- docs/UNIVERSAL_KNOWLEDGE_INGESTION.md
- lib/supabase.ts
- src/engines/pdf_knowledge_ingestion.py
- src/engines/universal_knowledge_ingestion.py
- Supabase migrations and tests listed above.

This is a source snapshot audit, not a live Supabase account audit. No production environment variables or secret values were read.

## 2. Browser Supabase client

File: lib/supabase.ts

Source facts:
- file is marked use client;
- imports createClient and SupabaseClient from @supabase/supabase-js;
- reads NEXT_PUBLIC_SUPABASE_URL;
- reads NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
- returns null if either is absent;
- singleton client uses persistSession=true, autoRefreshToken=true, detectSessionInUrl=true, flowType=pkce.

Implications:
- the browser receives only the publishable key, which is expected for client-side Supabase usage;
- the browser client is a natural candidate for user-JWT Storage uploads with RLS, if/when a Storage workflow is implemented;
- the source does not prove that a Storage bucket exists or that the client currently calls Storage;
- PKCE session persistence is not by itself evidence of a secure upload-intent lifecycle;
- no upload path, object-key generation, file-size check, MIME validation, TUS client configuration, or Storage RLS policy is defined here.

## 3. API Supabase request wrapper

File: api/index.py

Observed behavior:
- _sb_request() selects a server-side secret/service-role key only when service=True;
- user-scoped requests use a supplied bearer token;
- API configuration prefers server-only SUPABASE_URL / SUPABASE_PUBLISHABLE_KEY, with NEXT_PUBLIC fallbacks;
- _require_user() validates the bearer token through Supabase Auth user endpoint;
- service=True is used for privileged PostgREST operations in existing API paths;
- the API health response can report whether admin data configuration exists.

Security interpretation:
- the service-role/secret key is server-side in this source path; do not move it to NEXT_PUBLIC variables;
- the existing tests specifically verify that the secret key is not sent as a Bearer JWT and that a student JWT is used as Authorization bearer for user-scoped requests;
- the wrapper is a generic PostgREST/Auth HTTP client, not evidence of a Storage client;
- no upload-intent endpoint, Storage API endpoint, signed URL generation endpoint, R2 binding or TUS session manager was found in the inspected API file.

Important distinction: a generic server-side service-role key can bypass database RLS for PostgREST operations. If it is ever used for Storage uploads, objects created without a user JWT may have null Storage owner_id. The application registry must then carry user/tenant ownership explicitly.

## 4. Existing RLS migration is not a Storage policy migration

File: supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql

Observed:
- revokes table privileges in public schema from anon/authenticated;
- grants selected columns/tables to authenticated;
- grants broad public-schema table access to service_role;
- adds own-row policies for activity_events, student_profiles and learning_sessions;
- does not create a Storage bucket;
- does not create policies on storage.objects;
- does not create policies on storage.buckets;
- does not configure bucket privacy, MIME restrictions or file-size limits.

Implications:
- current student-data RLS hardening must not be mistaken for Storage object access control;
- if a Storage bucket is introduced, its RLS policies need a separate reviewed migration;
- policy review must include list/download/info/sign/upload/upsert/copy/move/delete operation distinctions from Batch 160;
- broad service_role privileges on public schema are not a justification for browser use or a substitute for application authorization.

## 5. PDF ingestion implementation facts

File: src/engines/pdf_knowledge_ingestion.py

Source-confirmed limits:
- maximum PDF input: 25 MiB;
- maximum pages: 500;
- maximum extracted text per page: 20,000 characters;
- minimum usable text threshold: 24 characters;
- requires .pdf suffix and PDF magic prefix %PDF-;
- rejects symlink and missing paths;
- rejects encrypted PDF;
- pypdf is imported inside ingest() and parsed from a complete in-memory bytes object;
- OCR callback is optional and not configured by default;
- pages with insufficient embedded text become ocr_required if no callback is supplied;
- each OCR page exception is isolated and marked ocr_failed;
- result is ingested_not_verified when usable pages exist.

Critical resource implication:
- the 25 MiB file cap is not a memory cap; the implementation reads the full file into raw bytes, then wraps it in BytesIO and constructs a PdfReader. Parser allocations may add further memory.
- page count and extracted character caps do not fully bound PDF object graph complexity, decompression, image dimensions, embedded streams or OCR cost.
- 500 pages × 20,000 chars is a theoretical 10 million extracted characters before downstream copies/serialization.
- no CPU/RSS benchmark was performed in this audit.
- this local-path utility is not an isolated upload worker or production parser service.

## 6. Universal Markdown/text ingestion facts

File: src/engines/universal_knowledge_ingestion.py

Source-confirmed limits:
- suffix allowlist: .md and .txt;
- maximum file bytes: 2,000,000;
- maximum chunk size: 2,400 characters;
- minimum chunk size: 80 characters;
- path traversal and symlink components are rejected;
- reads UTF-8 with BOM support;
- hashes source bytes and chunk text;
- derives chunk identity from source digest, index and heading;
- parses a small custom front-matter subset;
- review_state is metadata-driven and does not prove reviewer identity;
- lexical retrieval returns candidate chunks only and explicitly does not prove relevance or truth;
- default knowledge root is local repository knowledge directory.

This utility:
- is local filesystem ingestion, not remote upload;
- does not persist binary objects in Supabase Storage;
- does not provide object lifecycle, owner/tenant enforcement, resumable upload, signed URLs or cleanup;
- does not prove teacher review or content rights.

Potential code-level issue for later separate review: the chunk splitter slices paragraphs at fixed character offsets and does not preserve sentence/token boundaries. This is a quality concern for retrieval/chunking, not a Storage security issue and should be handled in the appropriate knowledge-engine batch.

## 7. Documentation reconciliation

docs/UNIVERSAL_KNOWLEDGE_INGESTION.md says:
- local Markdown and UTF-8 text only;
- PDF/OCR/DOCX/web crawling not included;
- lexical retrieval is not wired into live answer path.

docs/PDF_OCR_INGESTION.md says:
- PDF extraction is page-aware;
- OCR callback is optional;
- no OCR provider/language pack/binary is assumed in production;
- extraction is not factual verification or teacher approval.

These claims are consistent with the inspected code. They do not describe a browser upload workflow.

## 8. Current implementation vs target architecture

| Capability | Repository evidence | Status |
|---|---|---|
| Browser Supabase Auth client | lib/supabase.ts | Present |
| Server-side PostgREST/Auth wrapper | api/index.py | Present |
| Student-data RLS hardening | public-schema migration | Present |
| Storage bucket creation/config | Not found in audited paths | Not established |
| storage.objects RLS policies | Not found in audited migration | Not established |
| Browser upload UI | Not found in audited paths | Not established |
| Standard Storage upload | Not found in audited paths | Not established |
| TUS resumable upload | Not found in audited paths | Not established |
| Signed upload URL endpoint | Not found in audited paths | Not established |
| Upload intent registry | Not found in audited paths | Not established |
| Quarantine/finalization | Not found in audited paths | Not established |
| Binary object checksum registry | PDF utility hashes local file only | Partial local capability |
| Parser isolation / worker boundary | Not established by inspected code | Not established |
| Independent object backup | Not established | Not established |
| OCR provider integration | Optional callback only | Not production-ready |
| Teacher review identity proof | Metadata only | Not established |

## 9. Consequences for architecture decision

The previous recommendation “Supabase Storage is the simpler first pilot” is only a provider candidate. It is not an implementation recommendation until these gaps are designed.

Before adding upload support, MindLoom needs:
1. upload-intent lifecycle and owner/tenant authorization;
2. bucket classification and private-by-default policy;
3. exact Storage operation grants;
4. standard vs TUS selection and retry/idempotency semantics;
5. quarantine and finalization protocol;
6. file signature/MIME verification;
7. parser resource limits and isolated execution;
8. durable registry of object key, hash, size, source version, owner and review status;
9. independent object backup and restore;
10. deletion/retention and orphan reconciliation.

Do not add a direct upload feature before the upload intent, ownership and finalization state machine exists.

## 10. Next sequence

1. Inspect the complete browser and API call graph for knowledge upload references across the repository, not just the files audited here.
2. Audit whether any deployment environment has a Storage bucket or credentials configured; use read-only account access only after the official Supabase app is connected.
3. Define the upload-intent state machine and its DB consistency model before writing endpoints.
4. Design a server-generated immutable object path and user-JWT RLS policy.
5. Define the post-upload verification/quarantine worker boundary and parser budgets.
6. Define deletion, backup, restore and orphan-reconciliation flows.
7. Only then prepare an implementation plan; no code changes until explicitly authorized.

**Final status:** IN_RESEARCH / DRAFT. The inspected main branch has Auth/PostgREST integration and local ingestion utilities, but no established Supabase Storage upload pipeline in the audited files. No code, SQL, bucket, policy, test, account, merge or deployment changed.
