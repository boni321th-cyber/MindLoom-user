# Architecture Completion Checklist & Evidence-Based Finalization Gate

**Document ID:** MINDLOOM-ARCH-FINAL-197  
**Research batch:** 194  
**Status:** IN_RESEARCH / DRAFT — completion audit and closeout sequence; no implementation  
**Research branch:** docs/mindloom-architecture-plan  
**Code baseline:** main source tree at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa; main currently has only documentation cleanup commits after that code baseline  
**Parent documents:** 00-architecture-plan, 166–196  
**Purpose:** Stop architecture research from expanding indefinitely. Define the exact evidence and decisions required to declare the architecture complete, then produce one integrated final blueprint and implementation sequence.

## 1. Executive decision

The architecture is not yet ready to be declared final. The research now covers major foundations—25-engine orchestration, capability inventory, independent oracles, resource budgets, file/RAG ingestion, claim/evidence provenance, lesson/voice synchronization, persistence, rights, CI and load testing—but important cross-layer decisions remain open.

**Architecture completion is a documentation/design gate, not a code-completion gate.** It means:
- every major subsystem has a stable responsibility and interface;
- all 25 subjects and their capability scope are accounted for;
- runtime/dependency/resource limits are explicit;
- evidence, rights, safety and release behavior are end-to-end consistent;
- guest/auth, lesson save/progress, board and voice lifecycles are unambiguous;
- the $0 operating envelope and impossible scale targets are stated honestly;
- test/evaluation gates exist for every architecture claim;
- no unresolved critical contradiction remains between documents;
- the implementation roadmap is ordered and has measurable exit criteria.

After this gate, the final architecture package can be frozen. Implementation still requires separate explicit approval.

## 2. Research areas covered

| Area | Current research/documentation state | What remains before architecture freeze |
|---|---|---|
| Global Core / 25 subject engines | Orchestration and registry audited; 25 subjects present | Final canonical route/capability matrix and generated router/validator policy |
| Capability inventory | 58 active on main + 19 historical candidates reconciled | Owner decision on 4 P0 gaps and 15 other candidates |
| Capability contracts | Versioning, schemas, resource/evidence/oracle metadata designed | Choose schema source of truth and freeze contract fields |
| Independent correctness | Oracle matrix for all 58; current stronger regression only 8 | Approve oracle plan and verification levels for every capability |
| Dependencies | Optional package profiles and adapter CI audited | Per-platform wheel/resource/cold-start evidence and exact lock policy |
| Runtime / free tier | Render Free parser/worker constraints researched | Explicit B0/B1 enablement and B2/B3 deferred-worker policy |
| File ingestion / optional knowledge | Shared RAG byte-ingestion and SQLite behavior audited | Decide whether/when to add browser upload API, durable storage and reviewer auth |
| RAG / source evidence | Rights and source provenance requirements designed | Decide source registry and whether retrieval is enabled in lesson flow |
| Lesson generation | API/router/AIEngine path and lesson structure tests audited | Freeze lesson output/TeachingBeat schema and final-claim validation path |
| Claim/evidence/release | Claim sidecar, receipts, extraction and final audit designed | Approve claim taxonomy, release states and gold-set ownership |
| Board / voice | Existing word boundaries, audio clock and writing timeline audited | Exact write-to-speech mapping, transform maps, guest policy and job durability |
| Persistence / sessions | learning_sessions, guest and voice job persistence audited | Approve revision/sidecar transaction model and deletion/retention rules |
| Security / rights | RLS, service-role, source/TTS rights and revocation boundaries designed | Security review of RPC/RLS/Storage policies before implementation |
| Personalization / learner model | General requirement known | BKT+FSRS state model, explainability, privacy, mastery/forgetting and evaluation not yet fully audited |
| Subject taxonomy / dynamic discovery | 25 subject IDs known; engines remain topic-independent | Complete external taxonomy and dynamic discovery contract; no topics inside engines |
| Visual/scientific learning | Library stack and lazy-dependency direction documented | Final capability-to-visual adapter and browser resource budget matrix |
| Observability | Metrics/trace contract proposed | Minimal implementation profile and operational owner |
| Load / scale | 100–10,000 test stages designed | Capacity targets and cost budget; 10k active AI/voice is not feasible on Render Free |
| CI / quality gates | 655 unit tests + 2 E2E; optional adapter smoke pass | Route/validator parity, oracle artifacts, claim gold set, load workflow |
| Production deployment | Guest/auth and Render topology reviewed | Deployment/rollback runbook and explicit non-production load environment |

## 3. Critical open decision register

The following decisions block a final architecture freeze. They must be resolved in documents before any implementation batch begins.

| ID | Decision | Evidence-based default recommendation | Freeze condition |
|---|---|---|---|
| D01 | Canonical capability inventory | Keep 58 active-main separate from 19 historical candidates; retain four user-priority gaps as required backlog | Owner signs keep/defer/retire state for all 19 |
| D02 | Four priority capabilities | Retain Math linear_algebra, numerical_ode, symbolic_calculus and Statistics ordinary_least_squares in target scope | Oracle/dependency/resource profile accepted |
| D03 | Other 15 historical candidates | Keep visible; restore only where subject value, independent oracle and $0 runtime are viable | Each has explicit active/deferred/replaced/retired decision |
| D04 | Router/validator parity | One canonical capability contract generates router, planner and validator policy | All active IDs route or are explicitly blocked; no duplicated hardcoded ID lists |
| D05 | Contract schema source | CapabilitySpec-attached typed contract with deterministic catalogue projection; avoid a second registry source of truth | Schema/version/digest/alias policy frozen |
| D06 | Search aliases | One canonical source_search/knowledge_search identity; domain_query is compatibility alias | All call sites and migration map known |
| D07 | Math naming and statistics overlap | Rename polynomial solver truthfully; keep one_sample_t_test only as a distinct wrapper contract | Input/output semantics and backward compatibility frozen |
| D08 | Knowledge upload | Optional, narrow, user-owned uploads; do not enable arbitrary PDF/DOCX parsing on Render Free | Format, storage, size, rights, review and parser runtime approved |
| D09 | Source/RAG integration | Keep optional and separate from general teaching; no unsupported source claims | Source authority, rights, retrieval and claim links approved |
| D10 | Lesson claim verification | Final lesson is re-audited; LLM extraction/NLI are triage only | Claim types, gold corpus, oracles and release states approved |
| D11 | Board/voice alignment | Preserve audio-clock timeline; exact mapping only where provider spans and transform maps exist | Exact/partial/coarse fallback and TeachingBeat schema frozen |
| D12 | Voice job durability | Process-local BackgroundTasks is not a durable worker; keep bounded ephemeral mode or approve a real worker | Job recovery, audio storage, expiry and rights approved |
| D13 | Guest voice | Current guest lessons are text-only; voice remains authenticated unless explicit rate/privacy design is approved | Guest TTS decision and abuse budget approved |
| D14 | Learner model | Explainable BKT+FSRS is a separate architecture track; no hidden high-stakes profiling | State schema, evidence, opt-out, privacy and learning evaluation approved |
| D15 | Subject taxonomy | Taxonomy/dynamic topic discovery is an external knowledge structure; engines receive topics as inputs only | Complete 25-subject hierarchy and discovery interface frozen |
| D16 | Runtime tiers | B0/B1 only on measured Render Free envelope; B2/B3 require worker or offline runtime | Resource profiles and worker/cost decision approved |
| D17 | Scale target | Separate idle connections from active AI/TTS; do not claim 10k active on Render Free | Target concurrency and funded topology approved |
| D18 | Observability | Structured privacy-safe logs and bounded metrics first; no per-request DB telemetry | Trace fields, retention, dashboards and alert thresholds approved |
| D19 | Release/security | Rights, RLS, revocation and release receipts are channel-specific | Threat model and RLS/Storage/RPC review approved |

## 4. Non-negotiable architecture invariants

1. All 25 subject engines remain sector-level and topic-independent.
2. No topic/chapter/subtopic catalogue is hardcoded inside an engine.
3. GlobalCore is the only subject-engine orchestration boundary.
4. One canonical capability contract feeds catalogue, router, planner, validator and executor.
5. No capability is called verified from execution success or output shape alone.
6. Every numerical/scientific capability has an independent oracle or an explicit blocked/unverified status.
7. Every source-derived learner claim links to exact evidence and an operation-specific rights decision.
8. Final lesson claims are re-audited after generation.
9. The board and voice reference the same immutable lesson revision and content digest.
10. Exact word sync is shown only when exact alignment exists; estimated/coarse fallback is labelled honestly.
11. Save Lesson and Save Progress are separate operations.
12. Guest content is not attached to an account without explicit save.
13. Rights/source revocation blocks future reads immediately.
14. B2/B3 work never executes in-process on the current Render Free API.
15. No service-role secret reaches the browser.
16. No fake/dummy implementation, fixture-only correctness claim or fabricated benchmark result.
17. Test coverage, correctness coverage, teaching quality, voice quality and learning gain remain separate metrics.
18. Production claims are tied to a dated code commit, dependency lock and reproducible test artifact.

## 5. Architecture freeze checklist

The architecture may be marked ARCHITECTURE_COMPLETE only when all boxes are satisfied:

### A. Scope and subject coverage
- [ ] 25 subject IDs and their sector-level responsibilities are frozen.
- [ ] 58 active capabilities and 19 historical candidates have explicit lifecycle states.
- [ ] Four P0 priority gaps and 15 other candidate decisions are resolved.
- [ ] Shared tools and aliases are counted separately from subject-specific capabilities.
- [ ] No engine contains topic/chapter lists.

### B. Interfaces and contracts
- [ ] CapabilityContract schema and SemVer rules are frozen.
- [ ] Input/output schemas, dependencies, resource budgets, rights and oracle fields are defined.
- [ ] Router/planner/validator/executor all consume the same catalogue.
- [ ] Lesson/claim/evidence/release schemas are frozen.
- [ ] TeachingBeat and voice alignment contracts are frozen.
- [ ] API compatibility and guest/auth boundaries are documented.

### C. Runtime and cost
- [ ] B0–B4 resource classes and runtime profiles are explicit.
- [ ] Render Free supported scope is narrow and evidence-based.
- [ ] Parser/voice background jobs have honest durability semantics.
- [ ] Heavy libraries are optional/lazy and have platform-specific readiness evidence.
- [ ] $0 limits and any paid-resource requirements are clearly separated.
- [ ] 100–10,000 concurrency targets are classified by workload and environment.

### D. Safety, rights and privacy
- [ ] File/source trust boundary, rights operations and parser isolation are documented.
- [ ] RLS/service-role/storage policy is documented.
- [ ] Claim verification and channel-specific release rules are documented.
- [ ] Source revocation, audio invalidation, deletion and retention are documented.
- [ ] High-risk human review and learner privacy are explicit.

### E. Evaluation and operations
- [ ] 58-capability oracle matrix has a verification plan for every capability.
- [ ] 25-subject lesson/teaching matrix is complete.
- [ ] Claim extraction/evidence gold-set plan is complete for Bangla, English and code-mixed outputs.
- [ ] Board/voice E2E and native-speaker review plan is complete.
- [ ] API, persistence, RLS, revocation, fault and load test matrices are complete.
- [ ] Observability fields, metrics and alert ownership are defined.
- [ ] Implementation batches and rollback criteria are sequenced.

### F. Document integrity
- [ ] Master plan and architecture README agree on version/status.
- [ ] Every decision links to supporting research and current source evidence.
- [ ] Stale findings are marked with source commit/date.
- [ ] No contradictory or duplicated contract definitions remain.
- [ ] Final architecture blueprint includes diagrams and cross-layer data flows.
- [ ] Final risk register and open-decision log are attached.

## 6. Fast closeout sequence — remaining architecture work

The architecture should not expand into unrelated research after this sequence. Close the known gaps in dependency order:

1. **Batch 195 — Scope and product decisions:** finalize D01–D03, D06–D07, D08–D09 and D15. Freeze 25-subject taxonomy boundary and active/candidate capability inventory.
2. **Batch 196 — Core runtime and provider architecture:** finalize D04–D05, D16–D18; define router/validator source of truth, provider abstraction, resource tiers and free-tier limits.
3. **Batch 197 — Learning and pedagogy architecture:** audit and finalize BKT+FSRS learner model, lesson objective/sequence/assessment, anti-crutch safeguards and teacher-style board schema.
4. **Batch 198 — Evidence, rights and multimodal architecture:** finalize claim verification, upload/source policy, board/voice alignment, guest voice decision, persistence, revocation and retention.
5. **Batch 199 — Integrated final blueprint:** merge the decisions into one architecture document with component diagrams, sequence diagrams, schemas, deployment topology, failure paths and test gates.
6. **Batch 200 — Independent consistency audit:** re-read every architecture document against the final blueprint; resolve duplicate/contradictory fields; verify all 25 subjects and 58+ candidate records are accounted for.
7. **Batch 201 — Architecture sign-off package:** produce final frozen architecture version, implementation roadmap, risk register, acceptance criteria and explicit list of decisions requiring user approval.

After Batch 201, stop architecture expansion and present the completed architecture package for approval. Do not begin source implementation, branch merge or deployment until the user explicitly authorizes it.

## 7. Current overall status

<badge color="warning">NOT YET ARCHITECTURE COMPLETE</badge>

Research is extensive but several critical decisions remain open. The correct next action is not to start coding and not to claim the architecture is final. It is to close the seven-batch sequence above, keeping every decision evidence-backed and avoiding new scope unless it is required to resolve a listed blocker.

No code, tests, database, API, model, prompt, dependency, worker, service, branch merge or deployment changed.

**Next:** Batch 195 — resolve scope/product decisions and freeze the 25-subject taxonomy boundary plus the canonical active/candidate capability inventory.
