# 160 — Deterministic Documentation Drift Check Design (Batch 157)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 157 — documentation drift detection design  
**Document ID:** MINDLOOM-DOC-DRIFT-CHECK-160  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — standard-library-only design; no script or workflow changed  
**Parents:** 159 — Documentation Authority, Source-of-Truth & Drift Register  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only.

---

## 0. Decision

MindLoom should add one small, offline, standard-library-only documentation drift checker after the canonical capability declaration is stable enough to parse.

The checker must derive facts from source and compare them with documentation. It must not become another hand-maintained registry, run arbitrary application code, import optional scientific libraries, call external services, or claim that a documentation match proves production readiness.

**Recommended location:** scripts/check_docs_drift.py  
**Recommended test location:** tests/test_docs_drift.py  
**Runtime:** Python standard library only: ast, json, pathlib, re, sys, dataclasses if useful.

The script should initially be read-only and produce deterministic diagnostics. It must not rewrite docs automatically in the first version.

---

## 1. What the checker should validate

### D-01 — Document register integrity

Read architecture/document-register.json and verify:
- JSON parses and schema_version is supported;
- every registered path exists;
- every path is unique;
- each document has a role and status;
- implementation snapshots include a full 40-character audited commit SHA;
- normative contracts are not assigned an implementation-readiness status;
- links in the architecture README/master plan to documents 154–160 resolve.

The checker should not require every historical document to have a current main SHA. Historical documents may intentionally retain their original baseline.

### D-02 — Subject registration count

Parse src/engines/global_core.py with Python AST and locate the literal _ENGINE_MODULES dictionary.

Derive:
- subject engine key count;
- duplicate keys (where represented);
- module target names.

Compare the derived count with the number recorded in the current subject status document and document register. Do not import GlobalCore or instantiate all engines just to count keys.

### D-03 — Direct capability declarations

Parse the subject engine modules for CapabilitySpec declarations and collect literal capability IDs. Dynamic or computed IDs must be reported as “not statically counted”, not guessed.

The parser must distinguish:
- direct subject declarations;
- inherited shared domain_query / knowledge_search;
- helper-registered cross-discipline declarations;
- global shared EngineRegistry tools.

Do not count inherited shared retrieval capabilities as direct domain-specific tools.

### D-04 — Cross-discipline helper inventory

Parse src/engines/cross_discipline_capabilities.py and locate the literal capability map inside register_discipline_capabilities().

Derive:
- subject keys;
- capability IDs per subject;
- total helper capability IDs;
- duplicate IDs within or across subjects.

The initial audit expects the code shape to be statically inspectable. If a future refactor moves declarations to generated metadata, update the parser and source contract in the same PR.

### D-05 — Manifest/test parity

Parse tests/test_subject_engine_capability_matrix.py and collect the subject/capability pairs actually exercised by its test cases.

Compare:
- declared capability IDs;
- deterministic test pairs;
- duplicate test cases;
- untested declared capabilities;
- test cases referencing undeclared capabilities.

Do not infer “oracle verified” from a route test. Oracle/property/reference evidence must be recorded separately per capability.

The current source has 58 subject-capability declaration pairs (57 unique ID strings) and 55 primary matrix test pairs; the checker must derive both. The checker must derive both from source/test definitions and report exact differences.

### D-06 — Router and validator parity

Parse:
- QuestionRouter._ENGINE_CONTRACTS;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES;
- the canonical engine declarations.

Report:
- declared but not router-recognized;
- router-recognized but not declared;
- declared but not validator-allowed;
- validator-allowed but not declared;
- shared helper capabilities omitted from a policy table.

This report is a drift warning, not permission to automatically add every capability to the router or validator. Some capabilities may intentionally be unavailable to the learner-facing route until a release policy exists.

### D-07 — Benchmark prompt count

Parse tests/subject_topic_benchmark.py AST literals:
- TOPIC_CASES;
- ADDITIONAL_SUBJECT_CASES;
- SEQUENCE_STRESS_CASES.

Reproduce the exact merge/override semantics used by the benchmark. Derive expected_total from the merged prompt collections plus stress cases.

Compare the derived count with:
- docs/LIVE_LESSON_BENCHMARK.md current expected count;
- the latest generated benchmark report only when the report is available in the same checkout/artifact.

Do not assume a benchmark has been run because the script contains prompts.

### D-08 — Documentation links and stale phrases

Validate:
- relative Markdown links in architecture/README.md;
- links from architecture/00-architecture-plan.md to the latest research docs;
- registered document paths;
- a small, explicit list of prohibited stale status phrases, such as “only Mathematics, Physics and Chemistry have dedicated engines” in a current-status file.

Do not scan all prose for generic words such as “production”, “verified” or “current” and fail on every occurrence. Use targeted checks with documented exceptions to avoid false positives.

---

## 2. Architecture and parser safety

### 2.1 AST only; do not import application modules

The checker must not import GlobalCore, subject engine modules, VoiceEngine, Supabase clients or optional scientific packages. Importing code can:
- trigger native dependencies;
- load model/provider clients;
- execute module-level side effects;
- change cache/state;
- make a documentation check dependent on secrets or network.

Use ast.parse() and inspect literal dictionaries, function bodies and call arguments.

### 2.2 Fail closed on unknown syntax

If a declaration becomes dynamic:
- report the capability as not statically countable;
- return a non-zero status only if the canonical declaration contract requires static discoverability;
- do not silently skip it and report a smaller, apparently clean inventory.

Provide a bounded diagnostic with file path and line number.

### 2.3 Stable output

Output JSON or deterministic Markdown:
- source commit (from GITHUB_SHA or git rev-parse HEAD);
- registered engine count;
- direct capability IDs;
- shared helper IDs;
- tested capability pairs;
- route/validator gaps;
- benchmark expected count;
- missing docs links;
- errors/warnings.

Sort keys and IDs. Do not include environment secrets, learner data or provider output.

### 2.4 No automatic source edits

The first version only reports. It must not:
- rewrite documentation;
- auto-register missing capabilities;
- modify router/validator allowlists;
- change a capability's release status;
- add dependencies;
- call GitHub or Supabase APIs.

A human reviews the report and makes the smallest correction.

---

## 3. Suggested CLI contract

~~~powershell
python scripts/check_docs_drift.py
python scripts/check_docs_drift.py --format json --output docs-drift-report.json
python -m unittest tests.test_docs_drift -v
~~~

Exit codes:
- 0: no configured blocking drift; warnings may remain;
- 1: deterministic documentation/source mismatch;
- 2: checker could not parse required source or unsupported schema;
- 3: invalid register or missing required document.

Warnings and errors must be separately categorized. A missing optional report should not be treated as a benchmark failure.

---

## 4. Test strategy

Tests must use small source fixtures, not fabricated MindLoom capability data presented as real evidence.

Required parser tests:
1. parse a literal engine map;
2. detect duplicate engine/capability keys where Python syntax permits them;
3. collect direct CapabilitySpec literal IDs;
4. collect cross-discipline helper declarations;
5. exclude inherited domain_query/knowledge_search from direct counts;
6. parse nested test case structures and distinguish duplicate test calls;
7. detect dynamic/non-literal declarations and report them as unknown;
8. parse benchmark dicts with key overrides exactly;
9. validate register paths and duplicate entries;
10. resolve relative README links;
11. compare route and validator maps without mutating them;
12. fail safely on malformed Python/JSON.

No test should assert a hardcoded 25/58/55 as the implementation truth, and it must distinguish declaration pairs from unique ID strings. Instead, tests should verify that the parser accurately derives values from controlled source fixtures, and the report should compare derived values to documentation.

---

## 5. CI integration proposal

The current workflow runs Python tests, disposable-Postgres migration validation, browser voice tests and a Next.js build. The live model benchmark is workflow_dispatch-only.

Add a small docs-drift step to the ordinary deterministic CI path after the checker has its own tests:
1. checkout source;
2. setup Python 3.12;
3. run tests/test_docs_drift.py;
4. run scripts/check_docs_drift.py;
5. upload a compact report on failure or as an artifact.

Do not make live Groq benchmark, Supabase credentials, Render credentials or model downloads prerequisites for the documentation checker.

The existing workflow currently triggers PRs to main and selected push branches. If the architecture documentation branch should receive CI before merge, add the intended base branch explicitly rather than assuming the main-only workflow runs on PR #40.

---

## 6. What the checker cannot prove

The checker cannot prove:
- a handler is mathematically correct;
- an optional package imports successfully on Render;
- a model file/license is valid;
- an API route reaches a capability in production;
- a validator's allowlist is semantically safe;
- a source citation is authoritative;
- a lesson is pedagogically good;
- a voice sounds natural or synchronizes correctly;
- a learner learned or retained anything;
- Supabase or Render live configuration matches the repository.

Those require independent tests, environment inspection, human review and learner evidence.

---

## 7. Implementation order

1. Freeze the canonical manifest/declaration format; do not build a parser around a moving API.
2. Implement register/path/link checks first.
3. Add AST extraction for engine and cross-discipline declarations.
4. Add test-pair parity extraction.
5. Add router/validator diff report.
6. Add dynamic benchmark prompt count.
7. Add targeted stale-status phrase checks.
8. Integrate into deterministic CI only after parser tests pass.

Do not implement all checks in one large batch. Each parser feature should be independently reviewed and tested.

---

## 8. Acceptance criteria

- The checker uses only Python standard library.
- It never imports application engines or provider packages.
- It runs offline without API keys or database access.
- It derives counts from source/tests, not constants in the checker.
- Dynamic declarations are reported honestly.
- It distinguishes declaration, execution test, oracle verification and learner outcome.
- It detects broken document-register paths and README links.
- It never edits application code or documentation.
- Its own tests cover malformed and adversarial source fixtures.
- CI output is deterministic and tied to the commit SHA.

---

## 9. Current status

- Research design: COMPLETE for this document.
- Checker implementation: NOT STARTED.
- Parser tests: NOT STARTED.
- CI integration: NOT STARTED.
- Canonical manifest schema: STILL OPEN; the checker must wait for it where static declarations are insufficient.

**Final status: IN_RESEARCH / DRAFT.** This design should be implemented only after the canonical capability manifest contract is stable enough to parse.
