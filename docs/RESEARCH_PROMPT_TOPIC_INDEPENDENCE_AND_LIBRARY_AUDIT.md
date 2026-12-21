# Research brief: remove hardcoded learning content and unnecessary code, then integrate libraries by capability

## Objective

Research and implement a genuinely topic-independent, capability-driven learning platform. A learner may ask about any topic in natural language. Subject engines must provide reusable domain capabilities rather than carrying fixed topic banks, chapters, lesson scripts, sample answers or curriculum content.

## Non-negotiable constraints

1. Do not add topics, chapters, sample lessons, fixed answers or curriculum seeds to engine source code, prompts, registries or runtime defaults.
2. User-provided topics may be used as runtime inputs and evaluation cases. Test fixtures must remain test-only and must not leak into production knowledge or prompts.
3. Preserve generic capability contracts and operation identifiers when they are used by routing, handlers, tests, API contracts or clients. A capability name such as `linear_algebra` or `ohms_law` is not automatically a hardcoded lesson topic.
4. Remove duplicate, dead, unreachable, obsolete or redundant code only after tracing imports, callers, route registration, dynamic references, tests, migrations and deployment configuration.
5. Add a library only when research shows it materially improves a real capability. Prefer maintained, free/open-source and compatible options. Do not add libraries merely to increase dependency count.
6. A library integration must execute real functionality and validate its result. Package installation, import success, `find_spec()`, metadata mapping or mocked calls alone are not proof of integration.
7. Load optional dependencies lazily at the capability boundary. Keep the base API light; select browser-side libraries for browser work and backend libraries for backend computation. Heavy/native/GPU workloads require explicit resource and deployment analysis.
8. Never invent numerical, scientific, linguistic or factual outputs when a required adapter/library is unavailable or fails. Return an explicit, bounded unavailable/verification state or use a genuinely verified alternative.
9. Preserve existing security, authentication, guest access, data ownership, quotas, API compatibility and production safety.
10. No merge or production deployment without explicit user approval.

## Research work required before editing

### A. Repository and topic-content audit
- Build a complete inventory of all 25 subject engines, GlobalCore, routers, prompt builders, lesson generators, knowledge/retrieval modules, UI, API routes, tests, scripts, fixtures and deployment manifests.
- Search for hardcoded topic/chapter/lesson dictionaries, fixed sample content, canned explanations, curriculum arrays, seeded knowledge and topic-specific prompt branches.
- Classify each finding as production content, generic capability contract, test-only input, user-facing example, or documentation.
- Trace every suspected production item to its callers and runtime path. Do not delete based on keyword matches alone.
- Produce a file/line evidence table and a proposed removal list with compatibility risks.

### B. Dead and duplicate code audit
- Build import/call graphs and inspect dynamic imports, reflection, plugin registries, route wiring and test discovery.
- Identify exact duplicate logic, unused wrappers, unreachable branches, obsolete files and duplicated dependency declarations.
- Check whether apparently duplicated capability names are compatibility contracts before changing them.
- For every proposed deletion, record evidence that no supported runtime path depends on it and identify regression tests.

### C. Capability and library research
- Extract each engine's actual capability manifest and map each capability to its implementation path, input/output contract, current library, runtime location and verification method.
- Research candidate libraries using authoritative upstream documentation, maintenance status, licence, Python/Node/browser compatibility, supported platforms, dependency size, native binaries, memory/CPU use, security posture and free-tier feasibility.
- Compare standard-library/browser-native implementations against third-party packages. Choose the simplest option that meets accuracy and quality needs.
- Distinguish package discovery, adapter availability, successful execution, independent correctness verification and production deployment availability as separate states.
- Do not force one library into unrelated capabilities. Use lazy loading and bounded worker contracts where appropriate.

### D. Teaching and language experience
- Check the real lesson-generation and rendering pipeline against teacher-style sequencing.
- For vocabulary/pronunciation requests, enforce one word at a time: write one word, show its verified pronunciation and meaning, speak/explain that same word, then proceed to the next word.
- Do not read the whole board as a robotic text dump. The spoken explanation should be natural, calm and pedagogical; the written board and speech must remain synchronized.
- Never invent IPA or claim pronunciation accuracy without a trusted reference or human audio review.
- Evaluate other subjects too: explanations should unfold in meaningful teaching moves, not generic slide-like lists.

### E. Verification plan
- Add real regression tests for every approved change.
- Use independent mathematical/scientific/language references or invariants where applicable; avoid self-validating mocks.
- Test missing-library, import failure, runtime failure, invalid input, timeout and resource-limit paths.
- Test all affected subject-engine public routes, router/GlobalCore integration and API compatibility.
- Run CI and report exact workflow status. Separate unit tests, browser automation, real-device audio, human review and production smoke tests.
- Update capability evidence matrix and documentation only with evidence from completed runs.

## Required deliverables

1. Full hardcoded-content audit with file/line references and classification.
2. Dead/duplicate-code audit with caller evidence and safe deletion candidates.
3. Capability-to-library matrix, including rationale, alternatives, licence, runtime, lazy-loading plan and independent oracle.
4. Ordered implementation plan with risks, dependencies and acceptance criteria.
5. Small, reviewable implementation batches with regression tests.
6. Updated README and focused technical docs.
7. Final evidence report listing changed files, removed code, libraries added/declined, test commands/results, unresolved gaps and explicit non-claims.

## Acceptance criteria

- No production engine contains fixed topic/lesson/curriculum content.
- Generic capabilities remain intact and topic inputs are supplied at runtime.
- Every deleted item has caller/dependency evidence and regression coverage.
- Every added library is used by a real capability and its output is independently checked.
- Optional dependencies remain lazy and the base runtime does not acquire unnecessary heavy packages.
- Failures are explicit; no dummy fallback or fabricated success.
- All 25 engines are included in the audit, even when a capability is not yet verified.
- No deployment or merge occurs without explicit approval.

## Suggested research sequence

1. Inventory and trace the entire repository.
2. Classify topic-like strings and suspected dead code.
3. Map capabilities to actual handlers and current dependencies.
4. Research only the gaps where a library could materially help.
5. Produce the evidence-backed plan and get approval for risky changes.
6. Implement the smallest batch, run independent tests, inspect CI.
7. Repeat until the audit and evidence matrix are complete.
