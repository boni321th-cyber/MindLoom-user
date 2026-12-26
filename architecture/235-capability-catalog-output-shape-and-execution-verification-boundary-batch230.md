# Capability Catalogue Output-Shape Reconciliation & Execution Verification Boundary

**Document ID:** MINDLOOM-ARCH-CATALOG-235  
**Research batch:** 230  
**Status:** IN_RESEARCH / DRAFT — static source/output-shape reconciliation; no runtime report generated  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 231–234.

## 1. Executive finding

The current capability_catalog implementation matches the 111-raw-registration count model:
- each subject manifest is fetched one subject at a time through GlobalCore.capability_manifest;
- each subject row is qualified as subject_id:capability_id;
- two inherited retrieval declarations exist for every subject;
- local declarations contribute 58 additional subject-specific rows;
- shared declarations are added from EngineRegistry only when include_shared=True;
- the catalogue reports declarations_only and explicitly states that typed schemas/resource enforcement are absent.

The source implementation supports the proposed report-only read path. However, **the catalogue was not executed in this environment**. The report counts remain statically reconciled from source; they are not a fresh runtime observation. No output JSON or manifest hashes were generated.

## 2. Exact current catalogue behavior

### 2.1 Subject declarations
_subject_declarations(subject) is cached with lru_cache(maxsize=25). It:
- creates a new GlobalCore;
- calls capability_manifest(subject);
- uses the canonical subject returned by GlobalCore;
- converts each capability manifest row into a qualified ID subject:capability;
- preserves name, scope, subject, version, description, state and adapter_binding;
- maps required_fields to an object schema required list;
- explicitly sets field_types=not_declared;
- sets output schema type=not_declared;
- sets execution current_target=in_process, lazy_handler=true, resource_profile=unmeasured, timeout_policy=not_enforced;
- sets verification status=not_assessed_by_catalog.

The manifest method constructs a subject engine to read declarations but does not populate GlobalCore._instances or invoke the capability loader.

### 2.2 Shared declarations
_shared_declarations() builds the default EngineRegistry and lists callable entries only. It returns three shared-qualified IDs:
- shared:safe_arithmetic;
- shared:symbolic_math;
- shared:graph_engine.

The registry creates handler closures with helper imports inside the handler functions. Building the registry does not call those handlers.

### 2.3 Output envelope
capability_catalog returns:
- ok=true;
- status=declarations_only;
- schema_version=1.0;
- canonical subject;
- subject_engine_version;
- manifest_hash;
- capabilities array;
- capability_count;
- evidence_limits.

It does not return:
- a global 25-subject inventory;
- alias records;
- router policy;
- validator policy;
- CI run status;
- oracle evidence;
- resource benchmark results;
- owner approval;
- production readiness.

These must be separate report sections. Do not misrepresent the existing catalogue response as the complete CCM report.

## 3. Count reconciliation

| Record class | Expected source count | How obtained |
|---|---:|---|
| Subject records | 25 | GlobalCore subject factory keys |
| Inherited retrieval registrations | 50 | two declarations in SourceGroundedSubjectEngine × 25 |
| Local subject-specific declarations | 58 | 27 in 14 modules + 31 shared-discipline registrations in 11 modules |
| Subject-scoped catalogue rows | 108 | 50 + 58 |
| Shared callable rows | 3 | EngineRegistry.build_default_registry |
| Raw catalogue rows with shared | 111 | 108 + 3 |
| Alias records | 19 | GlobalCore._ALIASES |
| Direct test case definitions | 55 | cases block in test_subject_engine_capability_matrix.py |
| Router capability entries | 69 | 25 domain_query + 22 knowledge_search + 22 custom |
| Validator subject allowlist entries | 19 | domain_query + 18 custom IDs |

The 86 behavior-identity proposal is not the current catalogue output. It requires the owner-approved decision that domain_query aliases knowledge_search. Until that decision is approved, the report must show 111 raw registration IDs and mark the candidate normalization as pending.

## 4. Manifest-only safety: source evidence vs runtime proof

Source inspected:
- GlobalCore.capability_manifest creates an engine object and calls capability_manifest only.
- DemandDrivenSubjectEngine.capability_manifest resolves adapter binding metadata without invoking the loader.
- SourceGroundedSubjectEngine declares both retrieval names with lazy lambda loaders.
- RAGKnowledgeBase import is inside _search_knowledge, not module/constructor scope.
- RDKit/SymPy imports in Chemistry handlers are function-local.
- SciPy import in the one-sample t-test handler is function-local.
- EngineRegistry shared helper imports are function-local to the handler closures.

This supports the expectation that the catalogue is import-light and handler-free.

But no fresh subprocess execution was performed. Therefore the following remain unverified:
- actual imported module set;
- absence of optional packages in sys.modules;
- no file writes;
- no SQLite/RAG access;
- no network/provider access;
- GlobalCore runtime cache remains empty during enumeration;
- deterministic catalogue output across processes.

Do not mark these checks passed until the Batch 228 import-guard suite is implemented and executed.

## 5. Hash semantics

The current capability_catalog manifest_hash is SHA-256 of Python json.dumps(sort_keys=True, separators=(",", ":")) over:
- schema_version;
- canonical subject;
- engine_version;
- capabilities.

It is deterministic within the current Python projection but is **not RFC 8785 JCS**. It is not cross-language canonicalization evidence and does not include aliases, router policy, validator policy, CI evidence, or report-level source commit.

Keep the current manifest_hash as a legacy subject-local declaration hash. The report-only CCM report_digest must be a separate JCS+SHA-256 digest as designed in Document 231.

Do not silently rename or reinterpret the old hash.

## 6. Report assembly rules

- Call capability_catalog(subject, include_shared=False) for each of 25 subjects.
- Call capability_catalog("general") once to obtain shared declarations; global general is not a subject engine.
- Record aliases separately from capability rows.
- Parse router constants statically; do not import QuestionRouter/AIEngine.
- Parse validator constants/branches separately.
- Record all schema fields as missing/partial; never synthesize field types.
- Record resource profile as unmeasured and timeout not enforced.
- Record test definitions separately from test execution.
- Record oracle status separately from validator allowlist.
- Keep owner approval and production status pending.

## 7. Execution verification limitation

The available GitHub connector supports source-file and repository operations but does not provide a remote Python execution environment for this repository. The current session does not have an established checkout of commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 to execute capability_catalog or the import-guard tests.

Therefore:
- no catalogue invocation is claimed;
- no actual 111-row JSON is claimed;
- no fresh manifest_hash values are claimed;
- no import-guard pass is claimed;
- no tests were run.

A future authorized local/CI run must use the exact source commit, record environment and produce an artifact hash. Until then the count model is static source evidence only.

## 8. Acceptance criteria before report generation is called verified

1. Report-only generator is implemented on an approved isolated branch.
2. Clean-subprocess import guard passes for all 25 subjects.
3. Each subject catalogue response is successful and declarations_only.
4. Subject-scoped row count sums to 108.
5. General/shared call yields exactly three callable rows.
6. Total raw registration rows equal 111.
7. Aliases equal the 19 source mapping entries.
8. Router snapshot equals the exact 69 source entries and 28 allowed subject values.
9. Validator snapshot equals 19 allowlist entries plus three shared branches.
10. Direct test references equal 55 unique pairs; three declarations have no direct case.
11. JCS digest matches Python/TypeScript golden vectors.
12. No test pass/oracle/resource/production status is fabricated.
13. Exact source commit and CI evidence are bound to the artifact.

## 9. Status and next work

- Static source/output-shape reconciliation: completed.
- Catalogue execution: not performed.
- 111-row report: not generated.
- JCS digest: not generated.
- Import guard: not implemented or run.
- Owner decisions: pending.
- No source/test/dependency/CI/API/database/migration/merge/deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 231 — consolidate the report-only CCM source inventory, test evidence and decision-state schema into a final acceptance checklist; then decide whether the architecture research can be frozen pending owner approval. Do not implement the generator without explicit approval.
