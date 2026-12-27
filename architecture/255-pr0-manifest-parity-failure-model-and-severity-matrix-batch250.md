# PR0 Static-versus-Runtime Manifest Parity Failure Model and Report Severity Matrix — Batch 250

**Document ID:** MINDLOOM-ARCH-255  
**Research batch:** 250  
**Status:** IN_RESEARCH / DRAFT — acceptance policy only; no generator/runtime parity run  
**Parent:** Document 254  
**Source baseline last recorded:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Purpose

Documents 252–254 define the CCM record inventory, static parser grammar and 25-engine source map. This batch defines what happens when source AST inventory, runtime manifest output, router/validator policy and test references disagree.

The report must not turn incomplete source access, unresolved dynamic declarations, stale commit evidence or unexecuted tests into a green status. It must separate:
- inventory completeness;
- source provenance;
- AST parse status;
- runtime manifest status;
- AST/manifest parity;
- router/validator parity;
- test definition and execution status;
- independent oracle status;
- resource admission status;
- owner approval;
- production readiness.

These are independent dimensions. A complete declaration inventory does not imply correctness, safe resource use or production readiness.

## 2. Current runtime manifest semantics

File: src/engines/demand_driven_subject_engine.py.

Observed CapabilitySpec fields:
- capability_id;
- description;
- loader;
- required_fields;
- version.

The dataclass does not contain typed input/output schema, units, semantic constraints, resource class, timeout, risk level, oracle policy or release policy.

The runtime capability_manifest:
- sorts _specs by capability ID;
- emits capability ID, state, version, description, required_fields and adapter_binding;
- computes state from disabled/loaded/available sets;
- resolves adapter_binding by inspecting loader code names, globals, defaults and closures without invoking the loader.

Important interpretation:
- the runtime manifest is a declaration snapshot, not a capability correctness test;
- adapter_binding is heuristic runtime metadata, not a security proof;
- state is process-instance state, not a durable deployment-readiness value;
- a fresh GlobalCore capability_manifest constructs a subject engine for declaration inspection but does not populate the GlobalCore instance cache or call capability loaders;
- manifest-only source enumeration has not yet been executed under a clean import/side-effect guard.

## 3. Parity comparison keys

### 3.1 Primary identity

The primary join key must be the current raw qualified registration identity:
- subject-scoped: subject_id + capability_id;
- global shared: shared scope + capability_id.

Do not normalize domain_query/knowledge_search or any other alias before D-02/D-03 owner approval.

### 3.2 Required exact comparisons

| Field | AST source | Runtime manifest | Acceptance |
|---|---|---|---|
| subject ID | constructor/factory literal | manifest subject | exact |
| capability ID | CapabilitySpec/shared tuple | capability_id | exact |
| version | explicit literal/default | version | exact after default resolution |
| required fields | literal tuple | list of names | exact set and order policy |
| declaration count | AST records | manifest rows | exact |
| inherited source | base declaration + factory mapping | inherited rows | exact ownership expansion |
| shared discipline source | helper tuple + engine registration call | subject manifest row | exact |
| global shared ID/version/fields | EngineCapability literal | registry list | exact |

### 3.3 Qualified comparisons

| Field | Why qualified | Required behavior |
|---|---|---|
| description | f-string may depend on constructor display name | compare rendered value only when all substitutions resolve statically; otherwise unresolved |
| loader/handler binding | lambda closure/alias may be dynamic | compare statically resolved handler name when possible; unresolved is not callable proof |
| adapter_binding | runtime introspection heuristic | record as runtime-only; never treat it as a stable identity |
| state | depends on disabled/loaded process state | compare only in a fresh manifest instance; classify loaded/disabled separately |
| resource profile | absent from CapabilitySpec | unknown/unmeasured, never infer |
| timeout policy | not enforced in current catalogue | unknown/not_enforced |
| oracle/release | not part of CapabilitySpec | unknown/not_assessed |

## 4. Severity model

Severity and evidence state are separate. A P0 finding can have source-confirmed evidence; an unexecuted test is unknown rather than failed.

### 4.1 P0 — hard report failure / release blocker

Use P0 when inventory integrity or safe release contract is contradicted.

Examples:
- source commit does not match the requested baseline;
- required source file missing or SHA mismatch;
- Python syntax/AST parse failure in a required inventory file;
- duplicate subject factory, duplicate normalized alias, duplicate subject-qualified capability ID;
- alias target does not resolve to a canonical subject;
- AST and runtime manifest disagree on subject/capability ID, version or required fields;
- inherited rows do not expand to exactly two per subject;
- shared registration mapping and engine constructor subject disagree;
- raw registration count fails expected 111 without an explained source change;
- a capability marked LLM_SELECTABLE has no valid router contract;
- router-exposed capability has no validator policy;
- required/optional payload contract is impossible (e.g. current Ohm's-law contract);
- report omits an unresolved dynamic declaration without recording it;
- forbidden import, handler execution, DB/network/secret access or project write occurs during PR0 generation;
- JCS digest mismatch or cross-language golden-vector mismatch;
- report claims test/oracle/resource pass without exact evidence.

Effect:
- report status = failed;
- PR0 acceptance = rejected;
- no partial green report;
- no runtime/production readiness.

### 4.2 P1 — material unresolved architecture/verification gap

Use P1 when source inventory can be described but the route, evidence or validation contract is incomplete.

Examples:
- missing direct test reference;
- router/validator mismatch for a capability not approved as LLM-selectable;
- 18 GlobalCore aliases absent from router/API boundary;
- dead geo alias branch;
- unknown or unapproved routing disposition;
- missing independent oracle;
- missing resource measurement or enforced timeout;
- no claim/evidence binding in lesson schema;
- frontend does not display needs_review/release status;
- failed execution omitted from model context;
- retrieval result misclassified as computation;
- source quote verification omits spoken sequence fields.

Effect:
- report may be inventory-complete but architecture status remains blocked;
- no capability promoted to production-ready;
- owner decision or follow-up package required.

### 4.3 P2 — metadata or maintainability warning

Use P2 for non-safety metadata that does not alter primary identity or execution reachability.

Examples:
- description expression cannot be fully rendered statically but raw expression is preserved;
- adapter_binding unresolved while exact capability ID/version/required fields match;
- comments/docstrings differ from source implementation;
- noncanonical ordering in source while report output can deterministically sort;
- a source line range changed but source SHA and AST node remain valid.

Effect:
- report can be complete with explicit warning;
- warning remains visible and is not silently suppressed.

### 4.4 UNKNOWN — no evidence, not pass or fail

Use UNKNOWN when the necessary observation was not performed or is not available.

Examples:
- manifest runtime not executed;
- clean-subprocess import guard not run;
- test definition exists but exact-commit CI evidence is unavailable;
- independent oracle not run;
- CPU/RSS/latency/concurrency not measured;
- frontend rendering not exercised;
- source commit baseline not refreshed;
- database or production environment not inspected.

Effect:
- no pass claim;
- report can be complete as a source inventory but must state that runtime/CI/oracle/resource evidence is unknown.

## 5. Report-level status model

The report envelope should have independent fields:

| Field | Values | Meaning |
|---|---|---|
| inventory_status | complete / partial / failed | source record completeness |
| source_commit_status | verified / unverified / mismatch | exact source version binding |
| ast_parse_status | passed / partial / failed | static parser coverage |
| runtime_manifest_status | passed / unknown / failed | clean manifest-only observation |
| parity_status | passed / partial / failed / unknown | AST vs runtime comparison |
| routing_parity_status | passed / partial / failed / unknown | disposition vs router snapshot |
| validator_parity_status | passed / partial / failed / unknown | route vs validator policy |
| test_definition_status | complete / partial / unknown | references exist |
| ci_execution_status | passed / failed / partial / unknown | exact-commit test evidence |
| oracle_status | passed / failed / partial / unknown | independent correctness evidence |
| resource_status | admitted / blocked / unmeasured | measured enforced budget |
| owner_decision_status | pending / approved / revised | D-01–D-14 decision state |
| implementation_authorization | not_authorized / authorized | separate owner permission |
| production_readiness | always false for PR0 | report-only inventory cannot certify production |

No single boolean "ok" may collapse these dimensions.

## 6. Partial report semantics

A partial report is allowed only as a diagnostic artifact, never as accepted CCM inventory.

Required:
- inventory_status = partial;
- complete = false;
- include exact missing source paths/records;
- include source_commit_status;
- list unresolved AST expressions;
- record counts as observed partial counts, not expected counts;
- expected count deltas are findings;
- digest the partial payload using the same JCS envelope, including partial status and missing-source list;
- no production or execution claims;
- no "all 25 engines inventoried" statement.

Do not silently skip:
- missing subject modules;
- dynamic registration;
- inaccessible test files;
- unresolved handler names;
- parser errors;
- router/validator expressions the parser does not understand.

If a required source file is missing or has a commit/SHA mismatch, the complete report must fail. A partial report may still be generated for diagnosis, with no acceptance status.

## 7. Parity matrix decision table

| AST | Runtime manifest | Interpretation | Severity |
|---|---|---|---|
| present | present, exact identity/version/fields | declaration parity | pass |
| present | missing | constructor/registration not reflected at runtime | P0 |
| missing | present | dynamic/unparsed declaration or source mismatch | P0 unresolved |
| present, duplicate | runtime rejects duplicate | duplicate source registration | P0 |
| present, dynamic ID | runtime resolves value | dynamic registration outside approved grammar | P1/P0 depending on release exposure |
| present, same ID but different required fields | runtime differs | contract drift | P0 |
| present, same ID/version but description expression unresolved | runtime description available | metadata unresolved | P2 |
| present, handler binding unresolved | runtime adapter_binding available | identity unresolved, not proof of callable safety | P1 |
| inherited row present but owner mapping missing | runtime row appears | source ownership ambiguous | P0 inventory failure |
| runtime state loaded/disabled | fresh instance expected available | instance state contamination or test not isolated | P1 |
| runtime not run | AST complete | source inventory only | UNKNOWN |

## 8. Router and validator severity rules

- If approved disposition is LLM_SELECTABLE and no router contract exists: P0.
- If disposition is STRUCTURED_INPUT_ONLY and no free-text router contract exists: expected safe behavior; report as not LLM-selectable, not a defect.
- If disposition is INTERNAL_ONLY or BLOCKED and router exposes it: P0.
- If router exposes a capability but validator has no release policy: P0.
- If validator allows a capability absent from router: P1 reachability inconsistency; direct form invocation may be intended but must be documented.
- If inherited knowledge_search is router-selectable but validator has no policy: P0 for integrated path.
- If router contract and handler required/optional semantics cannot both be satisfied: P0.
- A structural validator pass is A0 only; it must never be relabelled A1 independent correctness.
- A same-formula secondary calculation is a correlated check, not an independent oracle.

## 9. CI/test evidence severity rules

- Test source tuple exists: test_defined=true, execution=unknown.
- Test run on a different commit: stale evidence, UNKNOWN.
- Exact-commit run has nonzero exit: failed.
- Exact-commit run has partial/skipped cases: partial.
- Exact-commit run passes direct smoke cases: direct execution passed only; no integrated/oracle claim.
- Independent oracle suite passes: record oracle identity/version, fixtures, tolerances and exact commit.
- No test result is inferred from a green workflow badge without matching run/attempt/job/commit/artifact evidence.
- The three missing direct cases remain missing until a real test is written and executed; do not create dummy placeholders.

## 10. Resource and production status rules

Resource status remains unmeasured until evidence includes:
- cold/warm wall time;
- peak RSS;
- input/output byte size;
- CPU time;
- concurrency profile;
- timeout behavior;
- cancellation behavior;
- dependency import cost;
- bounded failure behavior.

A B0/B1 static complexity label is not resource admission. A timeout field in a future schema is not enforcement. A capability is not production-ready until runtime admission is enforced and measured on the actual target host.

## 11. Source baseline refresh procedure

Before any future PR0 implementation:
1. Fetch current main branch commit SHA from GitHub.
2. Record repository, branch and commit.
3. Verify all 25 module SHAs and all shared/router/validator/API/test SHAs against that commit.
4. If any source differs from the last recorded baseline, rerun the static source map and count reconciliation.
5. Build an implementation branch from the exact refreshed main commit.
6. Ensure working tree is clean before report generation.
7. Bind the report digest to source commit and generator version.
8. Re-run all source parity checks on the implementation PR's exact commit.
9. Do not reuse stale line numbers or SHA values from Documents 234/254 if main has changed.

The last recorded baseline 58b2f5a... is historical evidence, not proof that current main still points to that commit. The current file SHA values from this research were fetched from main, but a branch-head commit SHA was not re-established in this batch.

## 12. PR0 acceptance outcome rule

PR0 may be accepted as a report-only inventory only if:
- inventory_status = complete;
- source_commit_status = verified;
- ast_parse_status = passed;
- runtime_manifest_status = passed;
- parity_status = passed;
- no P0 findings remain unresolved;
- all P1/P2/UNKNOWN findings are explicitly listed;
- exact-commit evidence is attached for every claim of execution/import/determinism pass;
- resource_status remains unmeasured and production_readiness remains false;
- owner_decision_status = approved;
- implementation_authorization is separately true.

If owner decisions are pending, the report can be prepared only after authorization, but PR0 cannot be merged or treated as approved. In the current state, D-01–D-14 remain pending and PR0 is not authorized.

## 13. Next batch

**Batch 251 — PR0 Final Evidence Artifact Schema and Cross-Process Determinism Receipt.**

- Define a final machine-readable JSON schema for the report envelope, record arrays, findings and evidence states.
- Specify cross-process run receipts, source commit binding, JCS canonical payload and digest exclusions.
- Separate report artifact from CI evidence bundle and owner approval record.
- Define exact acceptance output fields without implementing the generator.
- Documentation-only; no code/tests/import guard before explicit owner approval.

## 14. Source evidence

- DemandDrivenSubjectEngine / CapabilitySpec / capability_manifest — source file previously inspected; source SHA must be refreshed before implementation.
- GlobalCore and all 25 engine modules — source map in Document 254.
- Static parser grammar — Document 253.
- Report record/count model — Document 252.
- Clean-subprocess import guard specification — Document 233.
- Owner decision record — Document 238.
- Contradiction register — Document 251.

No report, parser, test or import guard was run. No source, dependency, CI, API, database, migration, merge or deployment changed.
