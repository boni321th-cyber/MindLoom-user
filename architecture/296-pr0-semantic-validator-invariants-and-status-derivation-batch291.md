# PR0 Semantic Validator Invariants, Cross-Record Referential Integrity and Status Derivation — Batch 291

**Document ID:** MINDLOOM-ARCH-296  
**Research batch:** 291  
**Status:** IN_RESEARCH / DRAFT — semantic validation specification; no validator code or tests created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 252, 266, 274–295

---

## 1. Executive result

The semantic validator is the deterministic layer that proves relationships between individually valid source-derived records.

It must validate:
- source manifest integrity;
- canonical subject registry and aliases;
- direct/shared/inherited/global capability inventories;
- handler bindings;
- router exposure;
- validator policy;
- API request/persistence mapping;
- test references and regression templates;
- proof graph integrity;
- all counts, source spans and report status.

A structurally valid JSON document is not automatically a semantically valid CCM.

The semantic validator must never invoke an engine, handler, router, API route or test. It consumes only the extracted record graph and pinned source evidence.

## 2. Validation phases and dependency order

| Phase | Invariants | Depends on |
|---:|---|---|
| S0 | source commit/tree/blob/path integrity | Git/source manifest |
| S1 | subject factory/alias identity | EX01/EX02 |
| S2 | direct/shared/global capability identity | EX03/EX04/EX06 |
| S3 | inherited capability expansion and subject ownership | EX05/P2 |
| S4 | router entry/subject/field consistency | EX07/EX08 |
| S5 | validator ID/branch consistency | EX09/EX10 |
| S6 | API request and persistence mapping | EX11/EX12 |
| S7 | test references and regression templates | EX13–EX17 |
| S8 | proof graph and relationship integrity | all upstream phases |
| S9 | count reconciliation and report status | all prior phases |
| S10 | structural schema, JCS and digest | final report projection |

An upstream phase failure marks dependent checks NOT_EVALUATED. It must not generate misleading secondary zero-count findings.

## 3. S0 — Source manifest invariants

Required:
- one exact commit SHA and tree SHA;
- every required path exists exactly once;
- path normalization is deterministic and repository-relative;
- every tree entry has an expected regular-file mode;
- symlinks/submodules are rejected unless separately approved;
- blob ID and raw SHA-256 match exact source bytes;
- source file size is within configured limit;
- source manifest contains no duplicate path or blob identity collision;
- manifest path-set digest matches the declared list;
- source spans are within raw blob byte bounds.

If any required file is missing or its hash mismatches, status is FAILED. If a required file has valid bytes but a syntax error, status is PARTIAL as defined in Batch 280.

## 4. S1 — Subject registry and aliases

### 4.1 Subject factories
Baseline expectations:
- 25 subject factory keys;
- unique canonical subject IDs;
- unique module mapping per subject;
- each subject maps to one unique engine class/factory declaration;
- every factory key conforms to the canonical subject ID grammar.

### 4.2 Aliases
Baseline expectation:
- 19 literal alias entries.

Rules:
- every alias target exists in canonical subject factory keys;
- no alias key collides with another alias key;
- no alias cycle;
- no alias chain is required beyond one direct target;
- no alias silently replaces a canonical subject;
- case/whitespace variants are not normalized at report time;
- all alias values are literal and source-bound.

An alias cycle or invalid target is a source semantic error and makes the report PARTIAL, not a parser-process failure.

## 5. S2 — Capability inventory and handler integrity

### 5.1 Baseline inventory classes

| Record kind | Expected |
|---|---:|
| Direct subject declarations | 27 |
| Shared discipline registrations | 31 |
| Subject-specific direct + shared declarations | 58 |
| Inherited base templates | 2 |
| Inherited subject expansions | 50 |
| Global shared callable tools | 3 |
| Raw registration rows = 27 + 31 + 50 + 3 | 111 |

The two inherited templates are source declarations; the 50 inherited expansions are subject-qualified records. Do not count the two templates as additional raw registration rows.

### 5.2 Identity rules
- Subject capability identity is the tuple (canonical_subject_id, capability_id).
- Global shared tool identity is a separate namespace.
- Capability IDs must be unique within their owner namespace.
- Duplicate capability identity across two direct/shared declarations is a semantic conflict.
- Inherited rows must be generated only from the two approved base templates and the exact inheritance proof.
- Each row must retain source locators for both template and subject inheritance path.

### 5.3 Handler rules
- Every resolved handler symbol has exactly one source definition/import binding under the approved grammar.
- A handler must not be inferred from its description or capability name.
- A loader lambda that is unsupported remains unresolved.
- The semantic validator does not prove that a handler is callable at runtime.
- Optional dependency readiness is not inferred from import syntax.

### 5.4 Required fields
- required_fields arrays contain unique strings;
- field names satisfy the approved field-name grammar;
- no duplicate fields;
- no empty field unless explicitly permitted;
- CapabilitySpec and EngineCapability constructor values match the declared dataclass field schema;
- router field contracts must be compatible with capability required fields.

Field compatibility rule:
- every CapabilitySpec required field must be present in the router's required_fields ∪ optional_fields set when that capability is routed;
- router required_fields and optional_fields must be disjoint;
- router may expose extra optional fields only if the capability input contract permits them or the exact route rule explicitly documents them;
- any unsupported field mapping is PARTIAL, not silently dropped.

## 6. S3 — Inheritance and shared registration ownership

For each of the 25 subject factories:
- engine class exists as a unique source declaration;
- inheritance chain to SourceGroundedSubjectEngine is exact and supported;
- no unsupported intermediate base;
- no override disables or shadows inherited capability declaration;
- constructor's first super subject ID is a literal canonical ID;
- subject ID is normalized fixed-point;
- register_discipline_capabilities(self) occurs after super initialization;
- no reassignment of self.subject_id occurs before registration.

For the 11 shared-subject engine modules:
- shared helper registration call is unique;
- subject key selected from engine.subject_id is statically proven;
- every shared tuple is attached to the intended subject;
- all 31 rows resolve to one unique handler function.

If the subject identity chain cannot be proven, affected shared rows are unresolved and status is PARTIAL.

## 7. S4 — QuestionRouter invariants

Baseline expectations:
- 69 router capability entries;
- 28 allowed subject values.

Rules:
- each router entry has unique (subject, capability) key;
- every subject is a canonical subject or an explicitly approved special value;
- every capability target resolves to a subject capability or global shared tool;
- required_fields and optional_fields are string arrays;
- no duplicate field within either array;
- required and optional sets are disjoint;
- all capability-required fields are represented in the router contract;
- no unknown route target;
- no duplicate route key after alias resolution;
- aliases do not create ambiguous duplicate entries.

Router entries may intentionally expose only a subset of declared capabilities. The validator must not require every declaration to be routed; it must require every route to resolve to a valid declaration.

## 8. S5 — OutputValidator invariants

Baseline expectations:
- 19 subject-specific validator IDs;
- 3 global shared validator branches.

Rules:
- every validator ID is unique;
- every validator ID resolves to a capability record or an explicitly documented internal-only validation target;
- every router-exposed capability has a validator policy unless a reviewed exemption exists;
- validator branches are separate from subject-specific IDs;
- no branch is silently treated as a subject capability.

Known baseline parity findings from prior source audit:
- six router-exposed capability IDs have no matching validator allowlist entry: ohms_law, kepler_orbital_period, Bangla text_profile, English text_profile, midi_pitch_frequency and one_sample_t_test;
- two IDs appear in the validator allowlist but are not explicit router choices: frequency_table and pearson_correlation.

These are source parity findings, not assumptions about API failure. They must remain visible and make the baseline PARTIAL until a later approved implementation resolves them.

## 9. S6 — API request and persistence invariants

Baseline expectations:
- 27 accepted request subject values;
- 25 persisted canonical subject IDs.

Rules:
- every accepted request value maps to a canonical subject or an explicitly documented special value;
- every canonical subject has a request path;
- persistence map maps canonical IDs to themselves;
- unrecognized/special request values follow the exact source fallback rule;
- no accepted request subject is silently dropped;
- API schema pattern and persistence mapping must agree;
- no API subject is inferred from a capability ID or user prompt text.

The 27-vs-25 difference is not automatically an error; the exact two special values and their persistence behavior must be read from the source map. No assumption is made that they are both aliases or both general.

## 10. S7 — Test reference invariants

Baseline expectations:
- 55 direct capability matrix rows;
- 8 regression templates representing 200 generated test cases;
- 36 shared handler test methods;
- 8 metamorphic test references.

Rules:
- every direct matrix row has a valid subject and capability target;
- expected-success and expected-failure cases remain distinct;
- no duplicate case identity unless the test source explicitly documents repeated execution;
- regression template expansion count is derived from literal range bounds and template calls;
- 8 templates must represent 200 cases in the recorded baseline;
- generated tests are not materialized as fabricated source records;
- shared test helper references resolve through the exact one-level forwarding proof;
- metamorphic test names do not count as independent oracle evidence;
- optional adapter tests distinguish success, unavailable and skipped outcomes;
- test references prove invocation/coverage only, not numerical correctness.

Application unit-test count 655 is a separate CI evidence metric and must not be mixed with the 55 direct capability rows or 200 regression template expansions.

## 11. S8 — Proof graph invariants

- every graph node ID is unique;
- every edge ID is unique;
- all required edge endpoints exist;
- every resolved record has at least one source provenance path to a raw blob;
- every handler edge terminates at a source symbol node;
- every router/validator/API/test edge terminates at a known record or explicit unresolved target;
- proof dependency graph is acyclic;
- alias, inheritance and helper graphs are cycle-checked;
- no invalidated descendant is reused;
- every invariant lists exact input record IDs;
- every finding links to source/graph evidence;
- every source locator belongs to the pinned source manifest.

A cycle in the proof dependency graph is FAILED. A source-level alias/inheritance/helper cycle is PARTIAL if the parser remains trustworthy and the cycle is fully surfaced.

## 12. S9 — Count reconciliation

All counts must be derived from record sets, not copied from source comments or hard-coded expected values.

Required equations:
- direct_subject_declarations + shared_registrations = 58;
- inherited_base_templates = 2;
- inherited_subject_expansions = 50;
- subject-specific direct/shared declarations + inherited expansions + global tools = 111;
- router_entries = number of unique route keys;
- validator_subject_ids = number of unique subject validator IDs;
- regression_generated_cases = sum of literal template expansion counts;
- candidate_count = sum of terminal candidate classifications;
- total report records = sum of mutually exclusive record-kind counts.

Baseline expected values are source-snapshot assertions. If the source changes, the report must show the new derived count and a baseline drift finding. A legitimate code change must not be silently hidden by changing expected constants in the parser.

## 13. Baseline drift vs semantic failure

Use two independent comparisons:

### Source-derived semantic consistency
Checks whether the current source is internally coherent. This is the semantic validator's primary job.

### Historical baseline comparison
Compares the current source snapshot with main baseline 58b2f5a... and its recorded counts.

A count change is not automatically a parser failure. It is a BASELINE_DRIFT finding requiring review. If the source change is approved and the architecture contract updated, a new baseline can be recorded in a later owner-approved release.

The parser must not hard-code 25/58/111 as immutable forever. Those are verified baseline expectations, not permanent architecture constants.

## 14. Status derivation rules

### COMPLETE
All must hold:
- source manifest integrity PASS;
- all required source files parsed;
- all candidate nodes terminally classified;
- all required declarations and relationships resolved;
- all semantic invariants PASS;
- no unresolved required finding;
- no unclassified/not-evaluated required candidate;
- schema validation PASS;
- JCS canonicalization/digest PASS;
- proof graph valid;
- report/receipt/artifact integrity PASS.

### PARTIAL
No fatal source/parser/report-integrity failure exists, but one or more source-level conditions remain:
- unsupported syntax surfaced;
- required candidate unresolved;
- alias/subject/handler ambiguity;
- router/validator/API parity gap;
- baseline drift awaiting review;
- required file syntax error with valid source hash;
- resource ceiling reached without worker crash;
- required test reference unresolved.

A PARTIAL report is diagnostic-only and CI check fails.

### FAILED
Any of:
- source commit/tree/blob mismatch;
- required source path missing;
- parser process crash/timeout/memory breach;
- forbidden import/side effect;
- worker protocol violation;
- report duplicate IDs or internal graph integrity corruption;
- proof dependency graph cycle;
- JSON/schema failure;
- JCS mismatch;
- digest/artifact publication integrity failure.

FAILED diagnostics are non-publishable.

### Precedence
FAILED overrides PARTIAL; PARTIAL overrides COMPLETE. A lower-level warning cannot downgrade or hide a higher-severity state.

## 15. Semantic finding codes

- SEM001 — duplicate canonical subject ID.
- SEM002 — alias target missing.
- SEM003 — alias cycle.
- SEM004 — duplicate subject capability identity.
- SEM005 — inherited capability owner unresolved.
- SEM006 — handler symbol unresolved/ambiguous.
- SEM007 — required field missing from router contract.
- SEM008 — required/optional router field overlap.
- SEM009 — router target missing.
- SEM010 — validator policy missing for routed capability.
- SEM011 — validator ID orphan/target unresolved.
- SEM012 — API accepted subject not mapped.
- SEM013 — persistence mapping mismatch.
- SEM014 — test reference target missing.
- SEM015 — regression template count mismatch.
- SEM016 — proof edge endpoint missing.
- SEM017 — record source provenance missing.
- SEM018 — count reconciliation mismatch.
- SEM019 — historical baseline drift.
- SEM020 — status derivation contradiction.
- SEM021 — invalidated descendant reused.
- SEM022 — proof graph cycle.
- SEM023 — source span out of blob bounds.
- SEM024 — duplicate record/edge/finding identity.
- SEM025 — unsupported relationship semantics.

Each finding has:
- stable code;
- severity;
- source locator(s);
- affected record IDs;
- invariant ID;
- short deterministic explanation;
- report status effect.

## 16. Acceptance criteria

- [ ] Every invariant has a stable ID and version.
- [ ] All baseline record classes reconcile to 111 raw rows.
- [ ] Alias and inheritance cycles are detected.
- [ ] Handler and subject ownership edges are proven.
- [ ] Every router entry resolves.
- [ ] Known six missing-validator/two-orphan parity findings remain visible.
- [ ] API 27-vs-25 mapping is explicit, not guessed.
- [ ] All test references resolve or are explicitly unresolved.
- [ ] Test counts are not mixed with capability counts.
- [ ] Graph references and source provenance are complete.
- [ ] Baseline drift is separate from internal semantic inconsistency.
- [ ] COMPLETE/PARTIAL/FAILED derivation is deterministic and fail-closed.

## 17. Next batch

**Batch 292 — PR0 Semantic Validator Adversarial Fixtures, Mutation Testing and False-Status Prevention.**

- Define positive/negative semantic fixtures for every SEM001–SEM025 rule.
- Test status precedence and prevent false COMPLETE under unresolved/parity/missing evidence.
- Define mutation cases for record duplication, dangling edges, count drift and source span corruption.
- Specify independent gold review and deterministic error ordering.
- Documentation-only; no semantic validator, schemas, tests or source changes.
