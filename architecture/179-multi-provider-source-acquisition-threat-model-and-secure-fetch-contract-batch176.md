# Multi-Provider Source Acquisition Threat Model & Secure Fetch Contract

**Document ID:** MINDLOOM-ARCH-VERIFY-179  
**Research batch:** 176  
**Status:** IN_RESEARCH / DRAFT — threat model and secure-fetch contract; no acquisition service implemented  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 166–168, 175–178; OWASP SSRF and RAG security guidance  
**Scope:** Define safe provider discovery/fetch, redirect/DNS/SSRF controls, bounded responses, immutable source snapshots, rights-aware caching, provider quotas and RAG prompt-injection isolation.

## 1. Executive decision

MindLoom must not build a general “fetch any URL” endpoint for evidence acquisition.

The preferred interface accepts a **provider ID + provider-native query/resource ID + operation**, not an arbitrary URL. A provider adapter constructs the URL from a versioned profile. If a future feature must accept a user-supplied URL, it enters a separate hardened URL-resolution gateway and is denied by default until the entire redirect/DNS/egress policy is satisfied.

The current Wikipedia retriever has a fixed provider host, bounded query/extract and timeout, but it uses urllib's default redirect behavior and has no explicit connection-time DNS/IP pinning or redirect-hop audit. Its API endpoint is hard-coded to two hosts, and no application call sites were found. This is a dormant partial component, not a production general-purpose fetcher.

**Non-negotiable:** do not weaken SSRF, parser isolation, rights, response-size or rate-limit controls to make acquisition fit a free Render API process. If a safe isolated runtime is not available, keep the acquisition feature disabled.

## 2. Threat model

### 2.1 Assets

- private learner documents and source uploads;
- Supabase credentials, provider API keys and service-role tokens;
- internal API/database/metadata endpoints and network services;
- canonical source snapshots, evidence spans and rights records;
- tenant-specific/private evidence and retrieval indexes;
- lesson claims, verification runs and release decisions;
- provider quotas, compute budget and service availability;
- source attribution and license compliance.

### 2.2 Trust boundaries

1. Browser/user prompt and uploaded documents.
2. API request validation and authentication.
3. Provider adapter and query planner.
4. DNS resolver and outbound egress connection.
5. External provider/API/web server.
6. Raw response/snapshot storage.
7. Parser/OCR sandbox.
8. Canonical evidence/rights registry.
9. Derived RAG/FTS/vector projections.
10. Lesson generator and downstream board/voice/UI.

Every boundary needs explicit input validation, identity, resource limits and audit events. A trusted provider can still return compromised, poisoned, stale or malformed content.

### 2.3 Threat actors and failure modes

| Threat | Entry path | Impact |
|---|---|---|
| SSRF / internal service access | Arbitrary URL, redirect, DNS rebinding, parser external reference | Internal data exposure, credential theft, internal service requests |
| URL parser confusion | Userinfo, backslash, encoded host, IDN/punycode, alternate IP form | Allowlist bypass and connection to unintended host |
| Cross-origin redirect | Trusted provider redirects to untrusted/private host | SSRF and credential forwarding |
| DNS rebinding | Approved hostname resolves to public IP during validation, private IP at connect | Bypass destination checks |
| API key leakage | Redirect or malformed provider URL | Provider credential compromise |
| Resource exhaustion | Large body, slow response, compressed/decompression bomb, many pages | CPU/RAM/connection exhaustion and quota burn |
| Provider abuse | Repeated queries, retries, unbounded pagination | Rate-limit bans and denial of service |
| Source poisoning | Malicious/compromised provider content or uploaded document | False lesson claims or prompt injection |
| Rights violation | Full-text cache, embeddings, TTS or export outside permitted use | Copyright/database-right exposure |
| Stale evidence | Cached old version or unprocessed revocation | Wrong or legally outdated lesson |
| Cross-tenant leakage | Shared cache key omits tenant/rights scope | Private source disclosure |
| Provenance corruption | ETag or URL treated as permanent source identity | Wrong version cited or invalid claim evidence |

## 3. Secure request contract

### 3.1 Provider-native request

A request should contain only:
- provider_profile_id and provider_profile_version;
- provider-native resource ID or bounded query fields;
- requested operation (metadata lookup, retrieve allowed excerpt, fetch permitted source);
- subject/capability/claim context;
- authenticated actor/tenant context;
- maximum result count and response budget bounded by server policy.

It must not contain:
- arbitrary scheme/host/port;
- user-supplied redirect target;
- caller-controlled Authorization/Cookie headers;
- arbitrary file://, ftp://, gopher:// or data: schemes;
- unvalidated callback/webhook URL;
- model-generated raw URL that bypasses provider resolution.

The provider adapter validates all query fields, builds a fixed HTTPS URL and uses a provider-specific path/API contract. Query text is data, not an instruction to the network client.

### 3.2 If arbitrary URLs are ever required

Treat this as a separate high-risk capability. OWASP recommends avoiding complete user-controlled URLs where possible; validate exact host allowlists and enforce destination IP policy at connection time. A second DNS lookup after validation can defeat the first check.

Minimum controls:
- HTTPS only, port 443 unless a provider profile explicitly requires another port;
- reject URL userinfo, fragments, control characters, backslashes, ambiguous percent-encoding and parser disagreement;
- normalize hostname to lowercase ASCII/IDNA and compare exact host equality, never substring/suffix matching;
- reject IP literals unless an explicit provider profile authorizes the exact address;
- resolve both A and AAAA records and reject loopback, private, link-local, multicast, unspecified, reserved, metadata-service and other non-global destinations;
- pin the outbound connection to the validated IP while preserving original hostname for Host, SNI and certificate verification;
- revalidate DNS and destination on every retry and every redirect;
- deny redirects by default; if required, permit only a short provider-specific set of same-provider hosts and re-run all checks at each hop;
- never forward credentials/cookies across origins;
- enforce egress firewall rules as a second layer, blocking internal, metadata and control-plane networks;
- disable protocol handlers other than HTTPS.

A DNS pre-check without connection pinning is insufficient. A hostname allowlist without destination IP enforcement is insufficient.

## 4. Redirect and DNS contract

### 4.1 Redirect handling

- Default maximum redirects: zero.
- Provider profiles may opt into a bounded redirect policy only when the destination hosts are enumerated and reviewed.
- Every redirect response is logged with origin host, target host, status and policy decision.
- Cross-origin redirects strip all credentials and are rejected unless a specific provider contract explicitly requires them and a security review approves it.
- Redirects to IP literals, non-HTTPS schemes, private/special IPs, unapproved ports or hosts are rejected.
- No automatic redirect from a trusted API endpoint to a file host is accepted without an explicit profile.
- A final page canonical URL in JSON does not prove that the HTTP request's actual redirect chain was safe.

### 4.2 DNS resolution

- Use a controlled resolver with explicit A/AAAA handling.
- Resolve once under the policy, validate every returned address and pin the connection to an approved result.
- Revalidate at every redirect/retry/fallback.
- Treat DNS timeout, SERVFAIL, NXDOMAIN, empty answer and inconsistent records as acquisition failure, not as permission to fall back to a generic resolver.
- Monitor allowlisted provider host changes and alert on private/link-local/multicast destinations.
- Use network egress blocks to prevent accidental access even if application validation fails.

OWASP SSRF guidance discusses DNS rebinding, exact domain allowlisting, IP validation and connection pinning. Reference: [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).

## 5. Response and parser resource budgets

Budgets are per provider/profile and per operation. No single global limit is assumed for all content types.

Required controls:
- connect timeout, read timeout and overall wall-clock deadline;
- maximum redirects and request count;
- response byte cap enforced while streaming, not only from Content-Length;
- maximum compressed bytes, decompressed bytes and decompression ratio;
- maximum JSON depth, object count, string length and array length;
- maximum page/result count and pagination budget;
- bounded concurrency and queue depth;
- CPU/RAM/process/time limits for parsers;
- cancellation and cleanup after timeout;
- explicit error class without returning raw upstream exception or secret-bearing URL to the learner.

The existing retriever reads at most 1,000,001 bytes and rejects responses above 1 MB; it uses an 8-second urllib timeout and 7,000-character extracts. These are useful local bounds but do not replace total wall-clock, DNS/redirect, decompression and connection controls.

### 5.1 Content-type and file controls

- Do not trust Content-Type alone; compare extension, declared MIME, magic bytes and parser structure.
- Do not execute HTML, JavaScript, SVG, macros, embedded objects, scripts or external references.
- Disable XML external entities and external network resolution.
- For archives, cap entry count, total uncompressed size, per-entry size and compression ratio; reject nested archives unless separately reviewed.
- PDFs and office files enter the isolated parser architecture from batches 163–165; never parse untrusted documents in the public Render Free API process.
- Parser success means only that bytes were decoded; it does not mean the source is authentic, accurate, licensed or approved.

## 6. Immutable source snapshot identity

A URL is a locator, not a stable source identity. ETag and Last-Modified are cache validators, not proof of source authorship or truth.

For each permitted snapshot, record:
- provider profile ID/version;
- canonical source ID and canonical URL;
- edition/revision/version identifier;
- retrieved_at timestamp;
- publisher-provided published/updated/effective timestamps where available;
- raw byte digest and normalized extracted-content digest;
- content type, byte length and parser/extractor version;
- request parameters that materially affect output (language, locale, query, observer, date, frame, dataset filters);
- HTTP status, ETag/Last-Modified and redirect chain digest;
- rights record and allowed operation decision;
- source authority/applicability review status;
- tenant/scope and access classification;
- immutable source locator and exact page/section/record locator.

A content change creates a new snapshot version. Never overwrite the old digest or move an old citation to a new edition silently.

### 6.1 Freshness semantics

Keep distinct:
- retrieved_at — when MindLoom fetched the content;
- published_at — when publisher released it;
- updated_at/revision_timestamp — publisher's revision time;
- effective_from/effective_to — when a law/standard/policy applies;
- dataset_vintage — reference-data release period;
- checked_at — when MindLoom revalidated status.

Unknown dates remain unknown. Do not infer publication time from HTTP Last-Modified or retrieval time. Freshness policy is claim-type and subject specific.

## 7. Rights-aware caching

Cache only if the exact source terms permit the required retention and reuse.

Cache key must include:
- provider profile/version;
- canonical source ID and edition/revision;
- query/parameter digest when response varies by query;
- language/locale;
- tenant/access scope where private;
- rights record/version and operation class;
- content parser/version and normalized output digest.

Controls:
- metadata cache and content cache have separate retention policies;
- no full-text or embedding cache when rights are unknown or prohibited;
- cross-tenant sharing only when both rights and privacy policy explicitly permit it;
- cache hit must re-check rights status, source revocation and freshness policy;
- rights expiry/revocation triggers purge or quarantine according to the license and retention policy;
- a stale cache entry cannot be used to release a new lesson claim;
- deletion and revocation must propagate through the existing projection_outbox;
- do not treat cache presence as approval or source truth.

## 8. Provider quotas and $0 runtime policy

- Prefer official APIs and provider-supplied identifiers over HTML scraping.
- Maintain a token bucket or equivalent per provider/account and per tenant.
- Use concurrency limits, bounded pagination, Retry-After, exponential backoff with jitter and circuit breakers.
- Stop retrying when the provider's retry window exceeds the configured budget.
- Deduplicate equivalent queries and reuse permitted snapshots.
- Track daily request, byte and compute budgets; no unbounded retry or fan-out.
- Provider quota failure is a source_unavailable result, not a reason to bypass the source policy.
- Keep user-facing lesson generation functional without external retrieval; report that approved evidence is unavailable rather than inventing a citation.
- On Render Free, do not introduce a background fetch/parser worker that the platform plan does not provide. If the safe acquisition architecture needs a separate worker and no approved free runtime exists, defer the capability rather than moving parsing or arbitrary fetches into the API.

## 9. RAG prompt-injection and corpus-poisoning controls

Retrieved content is untrusted data even when it comes from an approved provider. A reputable provider may host user-generated material or compromised content.

Required controls:
- store source content separately from policy/system instructions;
- delimit retrieved content and explicitly label it untrusted;
- never allow a retrieved passage to change system role, authorization, provider selection or tool permissions;
- scan for suspicious instructions and hidden Unicode, but do not rely on pattern filters alone;
- bound retrieved chunks and context size;
- attach provenance to each chunk and each claim;
- keep source evidence, model reasoning and deterministic calculation results in separate typed channels;
- do not let retrieval output trigger external tools or privileged actions without independent policy authorization;
- audit query → retrieved snapshot → evidence span → claim → model output → release decision.

OWASP's RAG security guidance treats document poisoning as a pipeline-wide risk from ingestion through generation; retrieved content must remain data, not command. References: [OWASP RAG Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html), [OWASP LLM Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/).

## 10. Security test matrix

The future acquisition implementation must include real integration tests for:

| Test family | Required negative cases | Expected result |
|---|---|---|
| Host allowlist | Subdomain lookalike, suffix match, userinfo, punycode confusion | Reject |
| URL parser | Backslash, encoded host, mixed case, alternate IP notation, embedded credentials | Reject or canonicalize only by one unambiguous policy |
| DNS | A/AAAA private address, rebinding between lookup/connect, timeout, SERVFAIL, no usable answer | Reject/fail closed |
| Redirect | Cross-origin, scheme downgrade, private target, credential-bearing redirect | Reject; no credential forwarding |
| TLS | Invalid certificate, hostname mismatch, expired certificate | Reject |
| Egress | Loopback, RFC1918, link-local, cloud metadata, internal DNS/service | Network and app layer deny |
| Response size | Missing/false Content-Length, streamed oversized body, slow-loris response | Abort at budget |
| Decompression | High compression ratio, nested archive, too many entries | Reject/quarantine |
| Content type | HTML served as PDF, PDF signature mismatch, malformed JSON/XML | Reject/quarantine |
| Provider limits | 429, Retry-After, 5xx, repeated quota failure | Bounded backoff/circuit-break |
| Rights | Unknown license, TTS prohibited, no caching, revoked permission | Deny operation |
| Cache | Cross-tenant key collision, stale revision, revoked rights, old UPSERT after REVOKE | No data leak/resurrection |
| Poisoning | Hidden instructions, zero-width text, adversarial PDF/HTML content | Preserve as untrusted; no tool/action authority |
| Provenance | ETag changed, same URL new revision, different query response | New snapshot identity |
| Audit | Secret-bearing URL/provider token | Redact logs and learner errors |

No fake network responses alone can prove SSRF safety. Use local controlled test servers/resolvers and an egress policy test environment; do not test against production internal services.

## 11. Integration gates

1. Choose provider-native API adapters and owner-approved source profiles.
2. Complete rights operation matrix before fetching or retaining content.
3. Implement a dedicated egress/fetch boundary with DNS pinning and redirect policy.
4. Implement immutable snapshot identity and rights-aware cache invalidation.
5. Integrate isolated parsing only in a runtime with proven resource/network boundaries.
6. Insert approved source/evidence records into the existing canonical registry.
7. Publish to RAG only through the transactional outbox.
8. Pass typed evidence manifests to the lesson generator separately from computation context.
9. Add source, claim and release provenance to learner output.
10. Run security, rights, quota, revocation and multi-tenant tests.
11. Enable only after explicit legal/security/product approval.

## 12. Final status

**IN_RESEARCH / DRAFT.** This batch defines the secure-fetch boundary and threat model for a future multi-provider source pack. The current retriever is bounded and host-fixed but lacks explicit redirect/DNS connection pinning and is not integrated into the lesson API. No arbitrary URL fetch endpoint should be added.

No code, tests, dependencies, source catalog, SQL, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 177 — provider adapter contract and source snapshot/revision lifecycle state machine, including API versioning, provider outage behavior, duplicate detection, revalidation and revocation propagation. Keep it research-only until the security and rights gates are approved.
