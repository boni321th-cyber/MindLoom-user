# 18 — Architecture Owner Decision Brief: Runtime, Ingestion, Voice & Deployment

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Owner Decision Preparation  
**Document ID:** MINDLOOM-OWNER-DECISIONS-018  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — recommendations prepared; no decision approved  
**Parent documents:** 00–17 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** unresolved high-impact architecture decisions C06, C09–C12, C14, C16–C19, parser/native execution isolation and D14 source-content rights.  
**Change type:** Documentation only. No application code, dependencies, tests, database, merge or deployment changed.

> This brief narrows the unresolved choices. The recommended options are research recommendations, not owner-approved architecture decisions or implementation authorization.

---

## 0. Executive recommendation

The lowest-risk path that preserves a lean/free-tier-first architecture is:

1. Make capability health derive from the existing canonical catalogue and actual handler readiness; do not add another registry.
2. Keep learner knowledge upload optional and initially simple. Establish one authenticated ingestion path and provenance/review state; do not expand into a new vector/RAG platform now.
3. Treat voice as a separately admitted execution workload. First prove whether a bounded supervised subprocess fits the actual API memory/CPU quota; do not leave timed-out daemon threads running.
4. Use the already-connected durable application database/storage as the knowledge source of truth if the owner confirms the current Supabase topology; do not rely on local Render SQLite for durable multi-instance state.
5. Use process isolation for untrusted parser/native workloads where hard termination is required; do not create a worker fleet until benchmark evidence shows which workloads need one.
6. Prove whether legacy LessonPlayer is reachable. Retire duplicate rendering code if it has no supported consumer; otherwise remove unsafe HTML sinks and pin external scripts.
7. Split CI into base API and optional-worker environments, with exact dependency locks and target-image probes.
8. Prefer a clear Vercel frontend + Render FastAPI backend topology only if that matches the owner's actual connected production services; record one authoritative API origin and secret ownership.

---

## 1. Decision status register

All decisions are currently NEEDS_OWNER_CONFIRMATION.

| Decision ID | Question | Recommended direction | Main trade-off |
|---|---|---|---|
| D01 / C06 | How should capability health and route contracts be derived? | Canonical catalogue + live handler/dependency readiness + one generated route/output contract; no new registry | Requires careful aggregation and contract migration |
| D02 / C09 | What is the canonical learner document-ingestion path? | One optional upload boundary; text/PDF/DOCX adapters; OCR deferred | Limited initial formats, but simpler and safer |
| D03 / C10 | How should voice jobs execute on a free-tier API? | Supervised bounded subprocess only if measured quota permits; otherwise restrict/disable heavy synthesis | Process overhead and limited concurrency |
| D04 / C11 | Where should knowledge files/chunks persist? | Existing durable Supabase Storage/Postgres if confirmed; no local SQLite as source of truth | RLS/schema/storage design and quotas |
| D05 | Which tasks require hard process isolation? | AST, SymPy parser, RDKit, Cantera, PDF/OCR in killable processes where untrusted/heavy | Serialization/process startup cost |
| D06 / C12 | What is the fate of legacy LessonPlayer? | Prove callsites; retire if unused, otherwise secure and consolidate | Requires complete consumer proof |
| D07 / C14 | How should CI represent deployment dependency sets? | Separate base API and optional-worker jobs with locked environments | More CI job definitions |
| D08 / C16 | What is the authoritative production topology? | Candidate: Vercel frontend + Render API; confirm actual traffic and ownership | Two hosting surfaces and environment coordination |
| D09 | Should OCR be active in the first upload release? | No; defer OCR until a real isolated worker and language-pack readiness exist | Scanned documents unavailable initially |
| D10 | How should claim verification integrate? | Reuse existing claim_evidence_auditor; build adapters around it, not a duplicate verifier | Existing primitive still needs coverage/integration |
| D11 / C17 | How do all intended capabilities become learner-facing? | Generate route and output validation contracts from the canonical capability manifest, but expose only schema/oracle/resource-ready capabilities | More contract work before UI coverage; avoids unverified capability exposure |
| D12 / C18 | How should verification/release status reach the learner and persisted lesson? | Server-computed evidence state, post-generation disclosure validation, explicit UI status and privacy-minimized evidence record | Requires response/schema/UI/persistence changes; avoids relying on model prose alone |
| D13 / C19 | How should router grounding and global-tool descriptions stay truthful? | QuantityEvidence with source spans/units, deterministic normalization and prompt descriptions generated from actually registered tools | More extraction metadata and tests; prevents wrong field/unit assignment and false tool claims |
| D14 / C20 | What is the permitted source-content strategy for NCTB and third-party educational material? | Conservative interim block on full OCR/RAG/translation/display/training absent operation-specific permission; pursue chain-of-title and a written licence | Limits source ingestion until legal permission is proven; avoids assuming free download or educational purpose grants reuse rights |

---

## 2. D01 — Capability health and registry ownership

### Current evidence

- GlobalCore owns the 25 Subject Engine factory map and routes subject capabilities.
- The actual /api/lesson path uses QuestionRouter → TaskPlanner → ExecutionOrchestrator → GlobalCore/EngineRegistry → EngineOutputValidator.
- Only 16 of the 58 domain capability IDs are both directly routeable and present in the output-validator allowlist; six routeable IDs are blocked, five direct IDs and all 31 shared-helper IDs are not in QuestionRouter contracts.
- The 22 knowledge_search route contracts are absent from the output-validator allowlist; the 25 domain_query contracts are allowlisted.
- CapabilityCatalog aggregates namespaced subject/shared declarations and hashes the catalogue.
- EngineRegistry has three callable shared tools: safe_arithmetic, symbolic_math and graph_engine.
- GlobalCore.health currently returns eight static shared-capability labels; those labels are not registry-derived.
- The target architecture already requires one canonical capability contract and one execution plane.

### Options

**A. Keep static health labels**

- Lowest implementation cost.
- Continues to report capabilities that may not be registered/importable.
- Not acceptable as production readiness evidence.

**B. Derive health from existing catalogue and runtime providers**

- CapabilityCatalog remains the declaration source.
- GlobalCore reports Subject Engine factory availability.
- EngineRegistry (or its future execution-adapter role) reports actual callable shared handlers.
- Dependency probes and worker status are attached as separate readiness fields.
- Does not create another registry.

**C. Replace all registries immediately with a new unified registry**

- Could simplify future code.
- High migration risk; duplicates the existing catalogue/registry responsibilities and may break subject routing.

**Recommendation:** B, extended with one generated contract surface. Keep identity/declarations in CapabilityCatalog; generate the QuestionRouter input contract and EngineOutputValidator output contract from reviewed per-capability schemas; keep handler resolution behind the existing execution plane; treat health as a read model. Do not add every capability to the router until its schema, oracle, dependency and resource gates pass. A larger registry refactor is not justified until call graphs and ownership are approved.

**Acceptance evidence:** health output must distinguish declared, registered, handler-importable, dependency-ready, authorized, worker-available and production-eligible.

---

## 3. D02 and D09 — Optional document upload and OCR scope

### Current evidence

- UniversalKnowledgeIngestion supports local TXT/Markdown files with a 2 MB limit and chunking.
- PDFKnowledgeIngestion supports local PDFs with a 25 MiB limit, 500-page cap and optional OCR callback.
- RAGKnowledgeBase supports PDF/TXT/Markdown/DOCX, up to 50 MiB, 1,000 pages and 25 million extracted characters; it stores chunks in local SQLite.
- No public upload endpoint was found in the inspected FastAPI route surface.
- No configured OCR provider or Tesseract binary readiness was established.
- The user-facing product does not need a complex knowledge-retrieval pipeline to make basic optional file upload useful.

### Options

**A. Keep the current three ingestion implementations and expose all separately**

- Fast to expose existing classes.
- Duplicates file policy, provenance, review and storage semantics.
- Hard to audit and maintain.

**B. One optional upload boundary with format adapters**

- One authentication/authorization boundary.
- One file-size, MIME/signature, filename and quota policy.
- TXT/Markdown first; PDF/DOCX only through bounded parser adapters.
- Preserve page/section provenance.
- All extracted content starts untrusted/pending review.
- No automatic teacher_verified metadata from uploaded front matter.
- OCR deferred; scanned pages are reported as unsupported/OCR-required.
- No vector database or embedding worker in the first version.

**C. Full document intelligence platform now**

- Adds OCR, embeddings, vector search, document conversion, indexing and additional worker/storage systems.
- Highest complexity and resource cost; not justified by current evidence.

**Recommendation:** B, with a small initial format set. Keep upload optional and keep the first release focused on safe extraction, source provenance and explicit review. Do not create a second RAG pipeline or add vector infrastructure before a demonstrated learner need.

**Acceptance evidence:** one API path, one storage owner, one schema/review state, parser process boundary, quotas, exact target dependency probe and deletion/retention policy.

---

## 4. D03 — Voice execution under free-tier constraints

### Current evidence

- Voice endpoint caps input text at 12,000 characters and rate-limits requests.
- VoiceEngine uses provider selection, chunking and a process singleton.
- A daemon thread can outlive the request timeout.
- Cache and per-content lock eviction are not established.
- Voice job scheduling uses FastAPI BackgroundTasks in the API process.
- Render blueprint declares no dedicated worker service.
- The 10 MiB audio cap is applied after generation, and base64 expands response size.

### Options

**A. Keep BackgroundTasks and inner daemon threads**

- Minimal changes and no new infrastructure.
- Does not provide hard cancellation, durable execution or bounded process count.
- Not acceptable for untrusted or long-running production voice jobs.

**B. Supervised subprocess within the existing API service**

- A child process can be terminated and replaced after a hard deadline.
- Avoids adding a paid worker service.
- Still shares the API service's CPU/RAM and disk quota.
- Job loss on service restart remains possible unless state is reconciled.
- Requires measured model RSS and strict global concurrency admission.

**C. Dedicated durable worker service and queue**

- Strongest isolation, recovery and scaling boundary.
- Adds service/queue cost and operational complexity; may not fit current free-tier constraints.

**Recommendation:** B only as a measured interim design. Before enabling it, benchmark the Piper model's cold/warm RSS and synthesis time on the actual Render quota. If a bounded process cannot fit without destabilizing the API, disable the heavy local provider on that tier and use only an approved bounded external provider path. Do not silently leave background threads running.

**Acceptance evidence:** actual process kill, worker replacement, global concurrency cap, cache quota/eviction, stale job recovery, idempotency, output streaming cap and API health under voice load.

---

## 5. D04 — Durable knowledge storage

### Options

**A. Local SQLite file in Render service**

- Simple and low overhead.
- Current Render blueprint has no persistent disk declaration.
- Per-instance local files are not a shared multi-instance source of truth.
- Deploy/restart persistence is unproven.

**B. Existing Supabase Postgres and Storage**

- Can provide durable metadata, document ownership, review records and shared access.
- Existing account integration may reduce new service complexity.
- Requires careful RLS, service-role restrictions, per-user quotas, storage lifecycle and query/index design.
- Do not store large raw binary documents in ordinary relational rows; use object storage and keep metadata/chunks in the database.

**C. New vector database/object store stack**

- Enables semantic retrieval and independent scaling.
- Adds cost, dependency and operational complexity; not required for simple optional upload.

**Recommendation:** B if the owner confirms Supabase is the authoritative production data plane. Start with minimal document metadata and extracted text/chunks; retain lexical retrieval if needed. Do not add embeddings/vector DB in this architecture batch.

**Acceptance evidence:** RLS tests, storage ownership, durable migration/backup, multi-instance read/write, deletion propagation, quota and retention tests.

---

## 6. D05 — Parser/native execution isolation

| Workload | In-process option | Safer boundary | Recommendation |
|---|---|---|---|
| Python AST parsing | Low overhead; parser can exhaust stack/memory on hostile input | Killable subprocess with CPU/RSS/wall limit | Isolate before public untrusted-source admission |
| SymPy parse_expr / symbolic solving | Low overhead; eval-based parser and input-dependent symbolic cost | Restricted grammar plus supervised process | Fuzz and replace/validate parser; isolate until evidence supports safe in-process use |
| RDKit SMILES | Native library parser/sanitizer | Supervised process | Isolate and cap atom/bond/ring complexity |
| Cantera equilibrium | Native iterative solver | Supervised process | Isolate and set explicit convergence/iteration limits |
| PDF/DOCX parsing | Large untrusted binary/XML parser surface | Isolated parser worker | Do not parse arbitrary uploads in API process |
| OCR | CPU/model/binary heavy | Separate bounded worker | Defer until actual OCR need and resource profile exist |
| Small formula helpers | Standard-library bounded arithmetic | In-process with strict schema/resource caps | Keep in process after oracle and benchmark pass |

**Recommendation:** use a small number of supervised process adapters for high-risk classes, not one process pool for every operation and not a microservice per capability. Assign final placement only after benchmark results.

---

## 7. D06 — Legacy rendering and LessonPlayer ownership

### Current evidence

- Next.js frontend owns the active lesson page and uses KaTeX with trust=False for math rendering.
- lesson_player.py contains a separate HTML/JS template, a dynamic innerHTML table sink and a third-party JSXGraph CDN script without SRI.
- API imports inspected do not call LessonPlayer.generate_html; external consumers have not been exhaustively ruled out.

### Options

**A. Keep both renderers**

- Preserves compatibility but creates duplicate presentation behavior and security surface.

**B. Secure and consolidate the legacy renderer**

- Replace dynamic innerHTML with DOM construction/textContent.
- Pin or bundle JSXGraph with integrity policy/CSP.
- Keep only if a supported consumer exists.

**C. Prove it has no supported consumer and retire it**

- Removes duplicate code and the legacy HTML sink.
- Requires complete repository and external-callsite proof before deletion.

**Recommendation:** first perform a complete callsite and deployment-consumer proof. If no production consumer exists, mark it deprecated and remove it in a separately authorized cleanup. If active, secure the sink and consolidate the UI contract with Next.js rather than extending two renderers.

---

## 8. D07 — CI environment parity

### Current evidence

- Python CI installs base requirements plus science-core and pypdf.
- Render installs requirements.txt only.
- Frontend Playwright uses a real browser but mocks backend and Audio.
- Live topic benchmark is manual, sequential and does not execute Subject Engine capabilities.
- Python dependency ranges are not a fully hash-locked environment.

### Recommendation

Split the CI matrix:
1. base API job — exact Render base dependencies;
2. optional worker jobs — exact per-worker dependency groups;
3. independent oracle job — versioned fixture corpus;
4. parser security job — killable isolated processes;
5. resource benchmark job — target-equivalent CPU/RSS/latency;
6. browser unit and E2E jobs — clearly label mocked backend/audio vs real integration;
7. deployed smoke job — actual target image and route readiness.

Use a fully resolved Python lock per image and npm ci for reproducible frontend installation. Do not install every optional group into the base API job.

---

## 9. D08 — Deployment topology

### Candidate topologies

**A. Vercel frontend + Render FastAPI backend**
- Clear separation between Next.js UI and Python API.
- Aligns with the presence of both deployment descriptions.
- Requires one authoritative NEXT_PUBLIC_API_BASE_URL, CORS policy, secret ownership, health checks and environment mapping.

**B. Render hosts frontend and API**
- Single hosting provider and potentially simpler same-origin routing.
- Requires a separate frontend build/start configuration and may not match the existing Vercel project.

**C. Vercel full-stack API plus Render API**
- Risks duplicate API implementations, conflicting auth and ambiguous source of truth.
- Avoid unless a specific endpoint requires a Vercel function.

**Recommendation:** A is the clearest candidate if the existing connected Vercel project is the frontend and Render is the authoritative Python API. This is not a statement about the current live traffic. Confirm service URLs, domains, API origin and secret ownership before making it the approved topology.

---

## 10. D10 — Claim verification ownership

### Current evidence

- claim_evidence_auditor.py is an existing conservative audit primitive.
- The lesson route does not yet use it as a complete final-artifact release gate.
- Architecture doc 05 defines claim extraction, evidence/provenance, independent oracles and risk-tiered release.

**Recommendation:** do not create a second claim-verification engine. Build a final-artifact adapter, subject-aware oracle planner and release gate around the existing auditor. Preserve the distinction between source retrieval, independent correctness and pedagogical quality.

---

## 11. Decision dependencies and safe order

Do not implement in arbitrary order. Recommended decision sequence:

1. Confirm Vercel/Render topology and data-plane owner.
2. Decide one canonical health/readiness source and execution-plane boundary.
3. Decide optional document upload scope and storage ownership.
4. Decide voice execution placement after target resource benchmark.
5. Decide parser/native isolation classes.
6. Confirm legacy renderer reachability and deprecation/removal path.
7. Freeze CI environments to match each runtime image.
8. Only then produce an implementation plan with file-level changes and acceptance tests.

Dependencies:
- storage decision depends on deployment topology and auth/RLS;
- ingestion decision depends on storage, parser isolation and review authorization;
- voice worker decision depends on resource benchmark and target quota;
- release gate depends on the evidence dashboard and canonical runtime admission;
- CI target-image parity depends on deployment topology.

---

## 12. Owner decision record template

For each D01–D10, the eventual decision record must contain:
- decision ID;
- selected option;
- rejected alternatives and reasons;
- constraints and non-goals;
- owner and approver;
- affected architecture documents;
- source files/paths affected;
- migration/rollback plan;
- acceptance evidence;
- explicit implementation authorization (yes/no);
- explicit deployment authorization (yes/no).

Current state for every decision: NEEDS_OWNER_CONFIRMATION. No option has been accepted.

---

## 13. Audit limitations and next batch

This document does not:
- select an option on behalf of the owner;
- modify source code, database, dependencies or CI;
- create workers, queues, storage or routes;
- run benchmarks or live deployment probes;
- authorize merge or deployment.

**Next batch:** convert the selected architecture recommendations into a file-level implementation sequence only after the owner confirms the relevant decisions. Until then, continue source research and keep all decisions marked unapproved.

**Current conclusion:** the minimum-complexity path is one canonical capability contract, optional/simple ingestion, bounded supervised execution only where measured, durable storage already available, and clear Vercel/Render ownership. All recommendations remain drafts pending explicit owner approval.


### Supplemental D11 — Learner-facing capability reachability

The current 58-row manifest is not the same as the learner-facing route surface. The API call-graph audit finds 16 direct capability IDs that are both routeable and output-allowlisted, six direct IDs that are routeable but validator-blocked, five direct IDs absent from QuestionRouter, and all 31 shared helpers absent from QuestionRouter. The route and output allowlists must be generated from the same reviewed schema, and Runtime Admission must be inserted before handler execution. This remains a decision, not an implementation authorization.


### Supplemental D12 — Final lesson release status

The current model prompt receives needs_review warnings and asks the model to disclose them, but ready_with_checks does not trigger the explicit disclaimer branch even though independent_truth_verification=false. There is no post-generation check that the disclaimer appears, the frontend does not render engine_execution validation metadata, and authenticated persistence stores lesson_content without the corresponding execution evidence. The ClaimEvidenceAuditor is not called by /api/lesson and is only a lexical overlap signal. Recommendation: make release status server-computed, enforce a post-generation disclosure contract, display it in the UI and persist the minimal evidence reference. This remains NEEDS_OWNER_CONFIRMATION.


### Supplemental D13 — Quantity grounding and global tool truthfulness

QuestionRouter currently verifies numeric presence but not number-to-field or unit association. It cannot deterministically convert non-SI units and cannot map “from rest” to zero. Its prompt also calls OCR/document/diagram global tools although only three callable EngineRegistry tools exist. Recommendation: use QuantityEvidence with source spans and units, deterministic unit normalization, reviewed semantic aliases, and derive global-tool descriptions from actual registrations. This remains NEEDS_OWNER_CONFIRMATION.


---

## Supplemental D14 — NCTB and third-party content rights / source-ingestion permission (Batch 98)

**Status:** NEEDS_OWNER_CONFIRMATION; no legal permission or licence has been obtained.

### Current evidence
- NCTB's 2026 Bangla/English Physics metadata records an “All rights reserved by the Publisher” statement.
- The 1983 NCTB Ordinance expressly vested Board-published textbook copyright in the Board; the 2018 NCTB Act repealed that Ordinance, refers to book covers in section 16(2), and transfers pre-existing rights/IP under section 22(2)(b). Post-2018 textbook ownership needs chain-of-title review.
- Copyright Act 2023 section 70(1) makes specified exceptions subject to purposes/conditions in rules. The searchable 2006 Rules text is made under the 2000 Act and contains no explicit educational/TDM exception; its mapping to the 2023 Act remains legally unresolved.
- No author/illustrator/translator contracts, copyright-register extract, licence or written NCTB permission has been obtained.
- An RTI route may be available for an eligible Bangladeshi citizen, subject to third-party IP/commercial-information exceptions.

### Options

**A. Conservative interim source policy (recommended)**
- Block full-text OCR/page-image persistence, full-text embeddings/RAG, translation/adaptation, public display and model training for NCTB/third-party protected content unless a valid licence or counsel-approved legal basis is attached.
- Use original MindLoom teaching explanations and minimal bibliographic/page locators only after legal review.
- Keep user uploads private and do not add them to shared/global corpora by default.

**B. Obtain an operation-specific licence**
- Request the exact rightsholder/chain-of-title for the 2026 Bangla and English Physics books.
- Ask NCTB/actual rightsholder to license OCR, storage, embeddings, RAG, prompt/provider processing, translation, audio/accessibility, public display, commercial use, retention and model training separately.
- Verify signatory authority and all text/diagram/translation rights layers.

**C. Rely on a section 70 exception**
- Only if Bangladesh IP counsel identifies the exact operative rule and confirms the exact digital/commercial operation is covered.
- Do not rely on the product's educational purpose or the PDF's free-download status alone.

**D. Use independently authored or clearly licensed/open sources**
- Build original lessons from general scientific facts, equations and methods.
- Use only source materials with clear reuse permissions for ingestion and display.

### Recommendation and owner decisions

Recommendation: adopt A immediately as an interim product guardrail; pursue B in parallel; consider C only after written legal advice; use D for content that needs full-text ingestion before NCTB permission is available.

Owner must confirm:
1. whether to adopt the interim block policy;
2. whether to authorize a direct NCTB rights inquiry;
3. whether to authorize an RTI request if the applicant is eligible under the Act;
4. which source classes may be used for ingestion, RAG and learner-facing display;
5. whether any future code implementation of G20 is authorized.

No letter, email or RTI request has been sent. No ingestion, RAG, translation, public display or model training has been enabled by this recommendation.

Related documents: 95, 96, 97, 98, 99, 100 and 101. The proposed source-rights gate is G20 in doc 16; it belongs within existing Shared Knowledge and Governance Control Plane responsibilities, not a new architecture layer.
