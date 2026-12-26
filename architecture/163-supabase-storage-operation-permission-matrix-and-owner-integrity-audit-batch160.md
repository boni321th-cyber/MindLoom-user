# 163 — Supabase Storage Operation Permission Matrix & Owner Integrity Audit (Batch 160)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 160 — operation-by-operation Storage authorization and ownership audit  
**Document ID:** MINDLOOM-STORAGE-PERMISSIONS-163  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official documentation audit; live project not inspected  
**Parent documents:** 153–162  
**Scope:** Exact Storage API operation-to-Postgres permission mapping, signed URL authority, RLS operation helpers, owner_id lifecycle, copy/move behavior under versioning, upload size policy and security test design.  
**Change type:** Documentation only. No SQL, policy, bucket, object, token, code, dependency, test, merge or deployment changed.

---

## 0. Executive conclusion

Supabase Storage authorization is not a simple upload/read/delete model. Each SDK method maps to one or more SQL privileges and a distinct operation name. Some operations require multiple grants.

For MindLoom:
- Keep learner clients limited to immutable-path upload.
- Distinguish list, authenticated download, info, signed URL creation, signed upload URL creation, copy and move.
- Avoid service-role/API-key-only object creation when owner-based RLS is expected: an object created without a user JWT receives owner_id = NULL.
- Do not treat Storage move as a neutral rename when versioning is enabled. It may be implemented as copy + delete and can leave the new object with owner_id = NULL when the request has no user JWT.
- Signed URL creation is a privileged capability. The resulting URL skips subsequent RLS checks until expiry; an individual signed URL cannot be revoked.

This batch documents the exact method/permission matrix and security acceptance criteria. It does not inspect or change the actual MindLoom project.

## 1. Exact Storage object operation matrix

| Application operation | SDK method | Required SQL privileges on storage.objects | Operation name |
|---|---|---|---|
| New upload | upload() | INSERT | storage.object.upload |
| Upload over existing path (upsert=true) | upload() | SELECT + INSERT + UPDATE | storage.object.upload |
| Replace existing file | update() | SELECT + UPDATE | storage.object.upload_update |
| Authenticated download | download() | SELECT | storage.object.get_authenticated |
| Transformed image download | download({ transform }) | SELECT | storage.render.image_authenticated |
| Object info | info() | SELECT | object.get_authenticated_info |
| List objects | list() | SELECT | storage.object.list |
| Paginated list | listV2() | SELECT | storage.object.list_v2 |
| Create signed download URL | createSignedUrl() | SELECT | storage.object.sign |
| Create multiple signed URLs | createSignedUrls() | SELECT | storage.object.sign_many |
| Create signed upload URL | createSignedUploadUrl() | INSERT | storage.object.sign_upload_url |
| Signed upload URL with upsert | createSignedUploadUrl() | SELECT + INSERT + UPDATE | storage.object.sign_upload_url |
| Upload using signed URL | uploadToSignedUrl() | No new object policy check | storage.object.upload_signed |
| Copy object | copy() | SELECT source + INSERT destination | storage.object.copy |
| Copy over existing object | copy() | SELECT + INSERT + UPDATE | storage.object.copy |
| Move object | move() | SELECT + UPDATE | storage.object.move |
| Delete objects | remove() | SELECT + DELETE | storage.object.delete_many |

Additional rules:
- File operations need policies on storage.objects, not storage.buckets.
- Public bucket download and info requests bypass object RLS; listing remains policy-controlled.
- Image transformations on public buckets still need a matching SELECT policy.
- Uploading to a signed upload URL skips the object policy check at upload time because authorization was checked when the URL was created.
- Bucket management methods use separate storage.buckets privileges. Ordinary learners must not receive bucket create/update/delete/empty permissions.

Source: https://supabase.com/docs/guides/storage/security/permissions

## 2. Why broad grants are dangerous

### 2.1 Upsert expands write authority

A new object upload needs INSERT. Uploading over an existing path with upsert=true needs SELECT, INSERT and UPDATE. Granting UPDATE merely to make retries work materially expands authority.

**MindLoom default:** upsert=false; use a new server-generated object key for every upload intent and source revision.

### 2.2 Delete needs SELECT and DELETE

The remove() API needs both SELECT and DELETE. A DELETE-only policy is not sufficient for the documented Storage operation.

Do not give learner clients DELETE on their whole namespace merely to support cancel/retry. Represent cancellation in the upload-intent state; use controlled cleanup for abandoned partial uploads.

### 2.3 Copy/move are not neutral metadata operations

Copy requires source SELECT and destination INSERT. Copying over an existing object also requires UPDATE.

Move requires SELECT and UPDATE. If versioning is enabled on either source or destination bucket, a move is performed as copy plus deletion, so source DELETE is also required.

Avoid generic copy/move grants to learners. A trusted finalization process should own promotion between quarantine and approved namespaces.

## 3. Signed URLs are delegated authority

### 3.1 Signed download URLs

Creating a signed URL requires SELECT on the object. Once created:
- the URL grants access until it expires;
- the request using the URL skips RLS;
- changing the user's RLS membership after URL creation does not invalidate it;
- a single URL cannot be revoked independently;
- rotating/revoking the signing key invalidates URLs signed by that key, with a broad blast radius.

### 3.2 Signed upload URLs

Creating a signed upload URL requires INSERT. If created with upsert, it also needs SELECT and UPDATE.

Once created:
- upload using the URL skips the policy check;
- signed upload URL validity is two hours;
- later policy changes do not stop the upload;
- a signed resumable upload checks the signing key for subsequent chunks, so rotating the key can stop subsequent requests;
- an upload may complete after nominal expiry if its final request started and was verified before expiry.

**MindLoom rule:** avoid signed upload URLs for private learner files unless a client limitation requires them. If used, make the path immutable, disable upsert, use the shortest supported expiry and record URL issuance in the upload-intent ledger. Treat signing-key rotation as global emergency revocation, not a per-user revoke operation.

Sources:
- https://supabase.com/docs/guides/storage/uploads/faq
- https://supabase.com/docs/guides/storage/security/permissions
- https://supabase.com/docs/guides/storage/security/url-signing-keys

## 4. Owner integrity: JWT and service-role edge cases

Supabase documents:
- for a signed-in user's JWT, Storage owner is derived from the JWT sub claim;
- permanent and anonymous authenticated users can be object owners;
- API-key-only requests without a signed-in user's JWT create objects with owner_id = NULL;
- Dashboard-created objects have no user owner;
- a copy initiated by a signed-in user makes that user the owner of the copy;
- ownership itself is not an access-control policy; RLS must compare owner_id or trusted membership.

### 4.1 Service-role uploads can break owner-based policies

A server upload using only a service-role/secret API key bypasses RLS and has no user JWT. The object may therefore have null owner_id. If MindLoom assumes every learner object has owner_id equal to the learner, server-created objects will violate that invariant.

Model server-created/system objects explicitly:
- keep created_by_principal and owner_user_id in the canonical application registry;
- record whether Storage owner_id is user-derived or null/system-created;
- do not treat Storage owner_id as the sole source of tenant ownership;
- only trusted server code may write system objects, after explicit application-level authorization.

Source: https://supabase.com/docs/guides/storage/security/ownership

## 5. Versioning changes move/restore semantics

With versioning enabled:
- overwrite with upsert keeps the earlier object as a noncurrent version;
- delete without a version ID adds a delete marker;
- RLS applies to every version;
- a SELECT policy granting current-object access also grants noncurrent-version access unless it adds archived_at IS NULL;
- restoring a version uses copy/move-like operations and needs source-read/destination-write permissions.

A critical owner edge:
- when a user moves an object, the initiating user becomes the owner;
- a move made without a user JWT keeps the old owner only when both buckets have versioning DISABLED;
- if either bucket has versioning ENABLED or SUSPENDED, the new object receives owner_id = NULL.

Do not use privileged server-side move across versioned buckets and then expect owner_id to remain unchanged. Maintain application-level owner identity in the registry, and verify Storage owner metadata after promotion.

Sources:
- https://supabase.com/docs/guides/storage/management/copy-move-objects
- https://supabase.com/docs/guides/storage/buckets/object-versioning
- https://supabase.com/docs/guides/storage/security/ownership

## 6. Operation-aware RLS design requirements

A policy should constrain both:
1. SQL privilege (INSERT, SELECT, UPDATE, DELETE); and
2. current Storage operation where multiple API methods share one SQL privilege.

Supabase provides storage.allow_only_operation('object.list') and storage.allow_any_operation([...]). The helper compares exact normalized operation names. Partial values such as object do not match object.list. If the operation is unset or the input is empty, allow_only_operation returns false.

A policy design must explicitly define:
- list permission;
- authenticated download permission;
- object info permission;
- signed download URL creation permission;
- signed upload URL creation permission;
- new upload permission;
- update/upsert permission;
- copy/move permission;
- delete permission.

Avoid one broad SELECT policy for every operation unless intended. Avoid granting UPDATE, DELETE or signing permissions merely because another operation shares a SQL privilege.

Source: https://supabase.com/docs/guides/storage/schema/helper-functions

## 7. Upload file-size controls: global + per-bucket

Supabase documents:
- Free plan global file-size limit cannot exceed 50 MB;
- Pro and higher can set the global maximum up to 500 GB;
- a per-bucket maximum can be lower than the global maximum;
- per-bucket MIME restrictions can also be configured;
- a per-bucket maximum cannot exceed the global maximum.

MindLoom needs layered limits:
1. platform global limit;
2. bucket-specific limit;
3. upload-intent byte cap per user/tenant;
4. server-side post-upload byte count and checksum verification;
5. parser-specific decompressed/page/object limits in isolated workers.

MIME and extension allowlists are not proof of content type. The server must inspect magic bytes and parse in a constrained worker. File size alone does not bound decompression bombs, PDF page count, archive expansion, image dimensions or parser CPU.

Source: https://supabase.com/docs/guides/storage/uploads/file-limits

## 8. Proposed MindLoom permission profile (not applied)

| Principal | New upload | List | Download | Info | Signed URL | Update/upsert | Copy/move | Delete | Bucket admin |
|---|---|---|---|---|---|---|---|---|---|
| Anonymous | Deny | Deny | Deny | Deny | Deny | Deny | Deny | Deny | Deny |
| Authenticated learner | Own immutable staging path only | Own only if required | Own only | Own only if required | Deny by default | Deny | Deny | Deny by default | Deny |
| Teacher | Explicit class/course paths only | Assigned scope only | Assigned scope only | Minimal | Deny by default | Deny | Deny | Deny | Deny |
| Reviewer | No direct client upload | Assigned quarantine only | Assigned quarantine only | Required metadata | No generic signing | No generic update | No generic move | No generic delete | Deny |
| Trusted ingestion service | Server-only staging/finalize operations | Narrow | Narrow | Narrow | No general signing | Controlled writes | Controlled promotion only | Retention/reconciliation only | Deny |
| Platform operator | No routine data access | Break-glass | Break-glass | Break-glass | Break-glass | Break-glass | Break-glass | Break-glass | Separate control-plane identity |

This matrix is a target design, not evidence of current implementation.

## 9. Expanded acceptance tests (not executed)

### Identity and owner metadata
1. Authenticated user upload: owner_id equals JWT subject.
2. No-JWT upload: owner_id is null; registry still identifies the source principal where allowed.
3. Service-role upload: verify null-owner behavior; no client secret exposure.
4. Dashboard upload: verify owner metadata does not imply learner ownership.
5. Copy as User A: copied object owner is User A.
6. Move as User A: resulting object owner is User A.
7. Move without JWT with both buckets versioning disabled: old owner is preserved per docs.
8. Move without JWT when either bucket is enabled/suspended: owner_id becomes null.
9. Registry owner/tenant matches independently verified application authorization.

### Operation separation
10. Learner can upload a new immutable key.
11. Learner cannot upsert an existing key.
12. Learner cannot call update.
13. Learner cannot list if listing is not required.
14. Learner cannot download another user's object.
15. Learner cannot create signed download URL unless explicitly granted.
16. Learner cannot create signed upload URL unless explicitly granted.
17. Learner cannot copy/move.
18. Learner cannot delete accepted source object.
19. Learner cannot create/update/delete/empty buckets.
20. Public bucket is never used for private learner documents.

### Signed URL
21. RLS revocation after signed URL creation does not revoke URL; expected documented behavior.
22. Signing-key rotation invalidates old URLs; verify affected application flows.
23. Signed upload URL cannot overwrite when upsert=false.
24. Signed upload URL path is unique and server-generated.
25. Signed TUS URL stops subsequent chunks after key rotation.

### Versioning
26. Current-version policy denies archived versions when archived_at IS NULL is required.
27. A policy without archived_at restriction exposes noncurrent versions; prohibit unless intended.
28. Version restore is allowed only to trusted reviewer/system process.
29. Permanent deletion of a specific version is break-glass and logged.
30. Bucket empty is treated as irreversible destructive operation.

### Limits and parser isolation
31. Upload at bucket cap succeeds; one byte above is rejected.
32. Global cap applies across buckets.
33. Wrong extension/content mismatch is quarantined.
34. Decompression/page/image dimensions beyond parser policy are rejected.
35. Upload retry creates a new intent or resumes the same TUS upload; never silently overwrites.
36. Partial upload cleanup and DB intent reconciliation converge after network failure.

No acceptance tests were executed.

## 10. Revised architecture recommendation

For the initial MindLoom pilot:
- private Storage bucket;
- user JWT for direct upload, not API-key-only upload;
- TUS for files above approximately 6 MB or unstable networks;
- unique server-generated immutable path per upload intent;
- upsert=false;
- no learner UPDATE, DELETE, copy, move or signed URL creation by default;
- separate explicit listing permission only if the UI needs it;
- server-side quarantine/finalization and object metadata verification;
- registry stores tenant/user identity independently of Storage owner_id;
- no dependency on Public Alpha versioning for source durability;
- independent object backup remains mandatory.

Do not approve the final policy until the actual project's policies, auth setup, buckets and client upload flows have been inspected.

## 11. Next sequence

1. Connect the official Supabase app to ChatGPT and select the correct MindLoom project.
2. Inspect existing storage.objects policies and bucket settings read-only.
3. Compare existing policies against the exact operation matrix in this document.
4. Inspect API code using service-role upload, copy/move, signed URL creation or upsert.
5. Record owner_id nullability and application-registry ownership consistency.
6. Design least-privilege policies for actual required client operations.
7. Only after separate approval, create a non-production bucket and test policy behavior.
8. Do not alter production policies, bucket settings or existing objects during inspection.

## 12. Sources

- Storage permissions: https://supabase.com/docs/guides/storage/security/permissions
- Access control: https://supabase.com/docs/guides/storage/security/access-control
- Helper functions: https://supabase.com/docs/guides/storage/schema/helper-functions
- Ownership: https://supabase.com/docs/guides/storage/security/ownership
- Copy/move: https://supabase.com/docs/guides/storage/management/copy-move-objects
- Upload FAQ: https://supabase.com/docs/guides/storage/uploads/faq
- Resumable uploads: https://supabase.com/docs/guides/storage/uploads/resumable-uploads
- Upload limits: https://supabase.com/docs/guides/storage/uploads/file-limits
- Object versioning: https://supabase.com/docs/guides/storage/buckets/object-versioning

**Final status:** IN_RESEARCH / DRAFT. Exact operation-to-permission mapping and owner_id edge cases are documented. No live project state was read and no code, SQL, bucket, policy, object, test, merge or deployment changed.
