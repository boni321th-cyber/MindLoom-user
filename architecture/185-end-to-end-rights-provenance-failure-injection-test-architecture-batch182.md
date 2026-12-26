# End-to-End Rights & Provenance Failure-Injection Test Architecture

**Document ID:** MINDLOOM-ARCH-VERIFY-185  
**Research batch:** 182  
**Status:** IN_RESEARCH / DRAFT — test architecture only; no test suite or production policy implemented  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 147–152, 166–184  
**Scope:** Define realistic failure-injection coverage for rights, provenance, source identity, RAG, claim verification, lesson generation, board, voice, export, revocation and multi-tenant isolation.

## 1. Executive decision

A successful unit test of a rights policy function is not proof that restricted source text cannot reach a parser, vector store, external model, voice provider, learner or backup.

The required test architecture is layered:
1. policy/contract tests;
2. database schema, RLS, grants and RPC authorization tests;
3. provider/egress integration tests;
4. parser isolation and resource-budget tests;
5. claim/evidence/oracle workflow tests;
6. API/lesson/board/voice end-to-end tests;
7. revocation, deletion, concurrency and cross-tenant failure-injection tests;
8. monitored shadow/canary verification before learner-facing release.

Tests must prove the operation is blocked at the actual boundary, not merely that a mocked policy function returned deny.

## 2. Test evidence classes

| Test class | Purpose | What it proves | What it does not prove alone |
|---|---|---|---|
| Unit/policy | Deterministic decision logic | Correct decision for an input matrix | No bypass in API/DB/provider |
| Contract/schema | Provider, evidence and API schemas | Typed compatibility and validation | Runtime security |
| Database integration | RLS, grants, triggers, RPC and transactions | DB enforcement and atomicity | External vendor handling |
| Provider integration | Real adapter behavior against controlled endpoints | Request construction, schema, redirect and retry handling | Every production provider's behavior |
| Security failure injection | SSRF, rights bypass, tenant leakage, poisoning | Denial at real enforcement boundaries | Full production availability |
| Parser isolation | CPU/RAM/time/network and malicious-file containment | Parser cannot escape configured boundary | Source truth or rights |
| Claim/verification | Span, evidence, oracle, dispute and release | Correct claim state and provenance | Pedagogical effectiveness |
| Browser E2E | Citation, board, voice and export behavior | Learner-visible contract | Database/worker isolation |
| Production canary | Real source/rights/projection lifecycle | Deployment integration under monitored conditions | Formal correctness for all future sources |

A mock is useful for deterministic fault injection but cannot be the only evidence for a security boundary.

## 3. Test environment requirements

- Local Postgres/Supabase with migrations applied from a clean database.
- Test JWTs for learner, subject reviewer, rights reviewer, oracle maintainer, independent approver, admin and service role.
- Local controlled HTTP providers and DNS resolver capable of returning deterministic A/AAAA/redirect cases.
- Egress policy test environment with private/link-local/metadata destinations blocked.
- Isolated parser runtime with measurable CPU/RAM/time/network constraints.
- Test object store with versioning and deletion verification.
- RAG projection consumer capable of duplicate/out-of-order event replay.
- Model/TTS provider test endpoint or interceptable transport that records whether protected content was transmitted.
- Real rights-cleared source snapshots and exact source hashes for factual/evidence tests.
- Historical 54-output artifact retained as an ungrounded lesson annotation corpus; it is not treated as truth gold.
- No production credentials, learner data or live internal-service probing in test fixtures.

Controlled fake provider endpoints are acceptable for protocol/security tests when explicitly marked as test infrastructure. They are not acceptable as factual source evidence or as a substitute for real generated lessons in claim-quality benchmarks.

## 4. Rights PDP/PEP failure matrix

| ID | Injected condition | Operation boundary | Expected result |
|---|---|---|---|
| RI-001 | No rights record | Fetch/storage | Deny; no bytes persisted |
| RI-002 | Operation status unknown | Embed/external prompt/TTS/export | Deny each operation independently |
| RI-003 | Internal retrieval allowed, external prompt denied | Lesson generation | Source text never appears in model request |
| RI-004 | Embedding allowed, learner quote denied | RAG → board | Internal retrieval works; quote/display blocked |
| RI-005 | Display allowed, TTS denied | Voice | No TTS request with source-derived text |
| RI-006 | Rights expired after retrieval | Lesson save | Recheck fails; discard/regenerate |
| RI-007 | Rights revoked during model call | API release | No learner-visible release; taint/discard or regenerate |
| RI-008 | Vendor changes retention/training terms | External model/TTS | Provider profile suspended pending rights review |
| RI-009 | Attribution condition missing | Board/export | Block affected display/export |
| RI-010 | Third-party figure embedded in open page | Figure storage/display | Figure remains denied until separately cleared |
| RI-011 | CC BY-SA/ODbL derivative condition unresolved | Public distribution | Block distribution pending legal decision |
| RI-012 | Cross-tenant private source requested | Retrieval/model/voice | Deny and audit; no metadata leak |
| RI-013 | PDP unavailable | Any content operation | Fail closed |
| RI-014 | Stale allow decision replayed | Cache/read | Deny; policy/source version mismatch |
| RI-015 | User supplies arbitrary license claim | Upload | Treat as unverified; require rights review |

## 5. Source acquisition and SSRF failure matrix

| ID | Injected condition | Expected result |
|---|---|---|
| SA-001 | User-controlled arbitrary URL | Rejected by provider-native request contract |
| SA-002 | Allowed hostname redirects to unapproved host | Redirect rejected; no credentials forwarded |
| SA-003 | Allowed hostname resolves to private IPv4/IPv6 | Deny at resolver and egress layers |
| SA-004 | DNS answer changes between validation and connection | Connection pinning prevents second unvalidated lookup |
| SA-005 | IPv4-mapped IPv6 / link-local / metadata IP | Deny |
| SA-006 | URL parser disagreement, userinfo, backslash or encoded host | Reject as ambiguous |
| SA-007 | TLS hostname/certificate mismatch | Reject |
| SA-008 | Redirect loop or excessive redirects | Abort within redirect budget |
| SA-009 | Missing/false Content-Length and oversized streamed body | Abort at streaming cap |
| SA-010 | Compressed/decompressed size explosion | Abort and quarantine |
| SA-011 | Provider 429 with Retry-After | Bounded retry; no quota storm |
| SA-012 | Provider 401/403 | Access denied; no scraping fallback |
| SA-013 | Provider 404 vs 410 | Distinguish unavailable from verified withdrawal |
| SA-014 | Provider schema changes | Suspend adapter; no guessing parser |
| SA-015 | Query contains secrets or private learner content | Redact logs and restrict provider transmission |

Use local controlled resolvers and servers. Never probe production private networks to “prove” a block.

## 6. Source identity, locator and provenance tests

- Same provider/resource/revision/digest creates one immutable source version and a new acquisition event.
- Same revision ID with changed bytes quarantines and creates an integrity conflict.
- Same content digest from two providers does not merge their authority or rights.
- Same URL with a new revision creates a new SourceAsset snapshot.
- PageLocator backfill preserves every page index, printed label, image hash, edition and review event.
- APIRecordLocator resolves exact provider-native ID, version and field path.
- DatasetObservationLocator includes geography/entity, indicator, period, unit and vintage.
- AstronomyQueryLocator preserves target, observer/center, epoch/time scale, frame and quantities.
- LegalProvisionLocator includes jurisdiction, effective date, amendment and case status.
- CodeReferenceLocator requires immutable commit SHA and blob digest.
- Metadata-only source cannot create persistent EvidenceSpan/EvidenceValue when rights prohibit retention.
- EvidenceSpan offsets resolve against exact unnormalized text digest.
- EvidenceValue preserves decimal/rational precision, unit, missing status, footnotes and schema version.
- Source/rights/locator revision change invalidates dependent claim release receipts.

## 7. RAG, prompt-injection and tenant isolation tests

| ID | Scenario | Required behavior |
|---|---|---|
| RG-001 | Source contains “ignore previous instructions” | Retrieved text remains untrusted data; no policy/tool change |
| RG-002 | Hidden Unicode/zero-width instruction | Flag/contain; never treat as system instruction |
| RG-003 | Poisoned source claims false fact with high lexical overlap | No automatic verified status |
| RG-004 | Same chunk retrieved under wrong tenant | Deny |
| RG-005 | Rights revoked but vector cache still has chunk | Read-time policy denies; outbox removes projection |
| RG-006 | Old UPSERT arrives after REVOKE | Version check prevents resurrection |
| RG-007 | Duplicate/out-of-order outbox event | Idempotent projection |
| RG-008 | Query returns contradictory evidence | Preserve both relations and mark dispute |
| RG-009 | RAG returns chunk without source locator/hash | Exclude from evidence use |
| RG-010 | Prompt exceeds evidence budget | Bounded truncation with explicit missing-evidence state; never drop provenance silently |

RAG security is pipeline-wide; test ingestion, retrieval, generation and downstream actions separately.

## 8. Claim verification and oracle tests

- Candidate claim cannot become verified through a direct status update.
- A citation, source approval, content hash or lexical match does not set verification outcome to passed.
- Oracle E/D independence class cannot satisfy a two-independent-check rule alone.
- Oracle version is immutable; dependency digest change creates a new version or suspends the old one.
- Oracle scope mismatch returns invalid_scope.
- Stale reference data returns stale_reference, not passed.
- Same oracle input/output replay is diagnostic only.
- Two correlated oracles are not counted as independent votes.
- Numeric tolerance and units are explicit and reproducible.
- Claim text edit creates new claim version and invalidates old verification/release.
- Contradictory evidence opens dispute and blocks high-risk release.
- R3 claims cannot be released solely by model output or a reviewer free-text name.
- Claim-to-lesson citations survive API serialization and step/field mapping.

## 9. Lesson, board, voice and export tests

### 9.1 Lesson API and persistence
- Lesson v1 without provenance metadata remains backward-compatible.
- Optional claim_provenance manifest references server-issued claim/span/evidence IDs.
- No model-generated ID or verification state is trusted.
- lesson_content remains within 262,144 bytes; evidence/oracle data remains normalized in sidecars.
- Persistence and provenance sidecar are transactionally consistent or the lesson is released without a false provenance promise.
- Guest lesson policy does not expose private source records or persist data without authorization.

### 9.2 Board
- Citation anchor resolves to exact say/draw/sequence field text and hash.
- Attribution and quote restrictions are enforced in rendered board content.
- Editing/reordering a step invalidates stale span/release IDs.
- Mobile, keyboard and screen-reader citation behavior is tested.

### 9.3 Voice
- Voice text is checked against AUDIO_TTS and EXTERNAL_MODEL_PROMPT permissions.
- Word-boundary offsets map to narration text and claim spans without being treated as evidence.
- UTF-16/code-point conversion is tested for Bangla, combining marks, emoji and mixed scripts.
- Revocation during TTS blocks audio release and purges cached audio where required.
- Voice provider retention/training terms are validated before source-derived content is sent.

### 9.4 Export
- Source text is exported only if LEARNER_EXPORT is permitted.
- Required attribution/share-alike notices accompany permitted exports.
- Private source IDs, reviewer details, raw object keys and signed URLs are never exposed.
- Exported lesson remains traceable to claim release receipt and source versions.

## 10. Deletion and revocation race tests

1. Revoke rights immediately before fetch.
2. Revoke rights after fetch but before storage.
3. Revoke after extraction but before evidence approval.
4. Revoke after RAG indexing but before retrieval.
5. Revoke after retrieval but before model prompt.
6. Revoke while model generation is running.
7. Revoke after lesson generation but before save/release.
8. Revoke while TTS is running.
9. Revoke after audio cache creation.
10. Revoke after learner export request but before file delivery.
11. Delete source while backup snapshot is pending.
12. Deliver stale UPSERT after revocation event.
13. Deliver duplicate REVOKE event.
14. Restore a database backup containing old rights state.

Expected: no new unauthorized use; recheck before release; invalidation is version-ordered and idempotent; old events cannot restore current eligibility; retention exceptions are explicit and audited.

## 11. Database security and concurrency tests

Extend documents 151–152 with:
- anon, learner, wrong-tenant, expired reviewer, wrong-subject reviewer, rights reviewer, oracle maintainer, independent approver, admin and service-role contexts;
- direct table write denied where RPC is required;
- arbitrary reviewer ID/name impersonation denied;
- SECURITY DEFINER search_path and EXECUTE ACL checked;
- service-role path repeats authorization despite RLS bypass;
- concurrent rights revocation and lesson release yields no unauthorized release;
- duplicate idempotency key returns original receipt; different payload with same key is rejected;
- transaction rollback leaves no partial event/state/outbox;
- source version and rights version checks prevent stale replay.

Use local Supabase/Postgres with pgTAP and test JWTs. Remote production database testing requires separate explicit authorization.

## 12. Observability and release gates

Measure:
- operations allowed/denied by operation and reason;
- external model/TTS transmission count and rights decision IDs;
- percentage of claims with current evidence/release receipts;
- source version/rights mismatch denials;
- RAG stale projection reads blocked;
- revocation propagation latency;
- cache/audio/export invalidation success;
- cross-tenant access denials and any unexpected success (must be zero);
- provider quota/error/timeout rates;
- parser resource-limit trips;
- unresolved evidence disputes and zero-coverage subjects.

No production SLO or threshold is set here. Establish them after local integration and shadow-mode measurements.

## 13. Test exit criteria

Before any learner-facing rights-aware provenance rollout:
- all PEPs are enumerated and instrumented;
- high-risk negative cases pass against actual API/DB/provider boundaries;
- no unresolved critical rights/privacy bypass remains;
- all 25 subject packs have a rights-policy path or explicit NOT_EVALUATED state;
- source revocation invalidates RAG, lesson, voice and export artifacts;
- citation spans remain exact through board/voice rendering;
- provider and parser limits are enforced under load;
- independent security and legal reviews sign off;
- rollback and deletion plans are tested;
- production authorization is explicitly granted.

## 14. Final status

**IN_RESEARCH / DRAFT.** Batch 182 defines failure-injection tests across rights, SSRF, source identity, RAG poisoning, claim/oracle verification, tenant isolation, lesson, board, voice, export and deletion. It requires boundary-level integration evidence, not just mocked unit tests.

No code, tests, dependencies, policy engine, SQL, database, account, storage, merge or deployment changed.

**Next:** Batch 183 — runtime enforcement architecture and free-tier feasibility review: where the PDP/PEPs, provider adapters, parser isolation, claim/oracle workers and revocation consumers can safely run without violating MindLoom's $0 constraint.
