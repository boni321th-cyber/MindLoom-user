# PR0 Semantic Validator Adversarial Fixtures, Mutation Testing and False-Status Prevention — Batch 292

**Document ID:** MINDLOOM-ARCH-297  
**Research batch:** 292  
**Status:** IN_RESEARCH / DRAFT — semantic test design; no fixtures, validator or tests created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 280, 283, 291 and 296

---

## 1. Executive result

The semantic validator must be tested against deliberately inconsistent record graphs, not only valid source snapshots.

The central safety rule is:

**The report's own report_status field is never trusted. Status is derived from validated findings and invariant outcomes.**

A forged or stale COMPLETE label must not bypass unresolved candidates, parity gaps, dangling references, source-span corruption, invalidated descendants or digest failures.

This batch defines one-mutation-at-a-time fixtures for SEM001–SEM025 and a status-precedence matrix. Fixtures are parser/validator contract inputs, not fake engine implementations or learner data.

## 2. Semantic fixture model

Each fixture contains:
- fixture_id;
- base snapshot ID;
- one semantic mutation;
- affected record/node/edge IDs;
- expected finding code(s);
- expected invariant result;
- expected derived status;
- expected dependent checks marked NOT_EVALUATED;
- explanation of the invalidated proof.

Fixtures should be constructed from the manually reviewed baseline gold graph. A mutation must change one semantic condition only, so the finding can be attributed to a single cause.

## 3. SEM001–SEM025 adversarial fixture catalogue

| Finding | Positive control | Adversarial mutation | Expected result |
|---|---|---|---|
| SEM001 duplicate subject ID | 25 unique factory keys | add second factory with same canonical subject ID | PARTIAL; duplicate subject finding |
| SEM002 alias target missing | alias points to known factory | alias target changed to unknown subject | PARTIAL |
| SEM003 alias cycle | direct alias → canonical target | alias A→B and B→A | PARTIAL; cycle surfaced |
| SEM004 duplicate capability identity | unique subject/capability pair | duplicate direct/shared capability for same owner | PARTIAL |
| SEM005 inherited owner unresolved | direct supported base inheritance | remove base class edge or change factory class | PARTIAL |
| SEM006 handler unresolved | unique function Name | delete/duplicate/rebind handler function | PARTIAL |
| SEM007 required field missing | router includes all capability required fields | remove one required field from router union | PARTIAL |
| SEM008 required/optional overlap | disjoint sets | move same field into both sets | PARTIAL |
| SEM009 router target missing | route target exists | change capability ID to unknown | PARTIAL |
| SEM010 validator policy missing | routed capability has validator policy | remove validator ID for a routed capability | PARTIAL |
| SEM011 validator ID orphan | validator ID maps to a known target | add unrelated validator ID | PARTIAL |
| SEM012 API accepted subject unmapped | every request subject maps to canonical/special value | add request value with no mapping | PARTIAL |
| SEM013 persistence mismatch | canonical subject persists as itself | map a canonical subject to another ID | PARTIAL |
| SEM014 test reference target missing | test case points to known capability | change subject/capability to unknown pair | PARTIAL |
| SEM015 regression template count mismatch | 8 templates total 200 | change one literal range bound | PARTIAL |
| SEM016 proof edge endpoint missing | both endpoint nodes exist | delete one referenced node | FAILED if graph is internally corrupted |
| SEM017 source provenance missing | resolved record traces to blob/span | remove source locator from a resolved record | FAILED |
| SEM018 count reconciliation mismatch | counts equal actual record sets | increment declared count without adding record | FAILED if report payload contradicts its own arrays |
| SEM019 historical baseline drift | current source equals baseline | add valid new capability and source evidence | PARTIAL pending review/baseline decision |
| SEM020 status derivation contradiction | derived status matches report status | report says COMPLETE with unresolved required finding | FAILED |
| SEM021 invalidated descendant reused | descendants rebuilt after source change | reuse prior proof node after dependency SHA changes | FAILED |
| SEM022 proof graph cycle | DAG topological order exists | add edge that creates dependency cycle | FAILED |
| SEM023 source span out of bounds | span within raw blob | end offset exceeds blob length | FAILED |
| SEM024 duplicate record/edge/finding ID | unique IDs | duplicate node/edge/finding identity | FAILED |
| SEM025 unsupported relationship semantics | known relationship type/rule | introduce unknown edge type or unsupported ownership relation | PARTIAL or FAILED if report schema/proof integrity is invalid |

A positive control must pass for each row. A negative fixture that only checks for "some error" is insufficient; it must assert the exact code and status.

## 4. Status derivation engine

The status is derived in a single deterministic function from:
- source integrity state;
- parser/worker integrity state;
- candidate classification state;
- semantic invariant states;
- schema validation state;
- JCS/digest state;
- artifact publication state.

It must not read or trust a user-supplied status without verifying the predicates.

### 4.1 Severity model

| Severity | Examples | Derived status |
|---|---|---|
| FATAL_INTEGRITY | source hash mismatch, worker protocol violation, schema/JCS mismatch, invalidated proof reuse, proof dependency cycle | FAILED |
| SOURCE_CONTRADICTION | alias cycle, duplicate source declaration, router/validator parity gap, unknown required target | PARTIAL |
| UNSUPPORTED | dynamic syntax, unresolved binding, resource ceiling without crash | PARTIAL |
| WARNING | optional source not needed, non-required benchmark skipped | may remain COMPLETE |
| PASS | invariant satisfied | no downgrade |

Unknown finding codes or unknown severity values are not ignored. If the code is outside the pinned semantic-validator registry, status is FAILED due to validator/schema version mismatch.

### 4.2 Precedence

1. Any FATAL_INTEGRITY → FAILED.
2. Else any required invariant PARTIAL/UNRESOLVED/NOT_EVALUATED → PARTIAL.
3. Else all required invariants PASS and all final digests/artifacts PASS → COMPLETE.
4. Else → FAILED due to missing status derivation rule.

PARTIAL never overrides FAILED. Warnings never override PARTIAL or FAILED.

## 5. False-COMPLETE adversarial cases

Mandatory cases:
- report_status=COMPLETE but one required candidate is R4 DYNAMIC_UNRESOLVED;
- report_status=COMPLETE but candidate_count does not equal terminal classification sum;
- report_status=COMPLETE but one required file is NOT_EVALUATED;
- report_status=COMPLETE but one router target is missing;
- report_status=COMPLETE but one routed capability lacks validator policy;
- report_status=COMPLETE but API accepts an unmapped subject;
- report_status=COMPLETE but one test reference is dangling;
- report_status=COMPLETE but one proof edge endpoint is missing;
- report_status=COMPLETE but source span is outside blob bounds;
- report_status=COMPLETE but source blob hash differs;
- report_status=COMPLETE but JCS digest differs;
- report_status=COMPLETE but artifact upload failed;
- report_status=COMPLETE but report uses an unknown schema version;
- report_status=COMPLETE but baseline drift has not been reviewed;
- report_status=COMPLETE but semantic validator skipped due an upstream error.

Expected:
- status is recomputed;
- supplied COMPLETE is rejected;
- exact finding is emitted;
- required CI gate fails for PARTIAL/FAILED;
- no publishable CCM artifact is produced.

## 6. Cross-phase dependency tests

- If source integrity fails, AST/semantic checks are NOT_EVALUATED, not zero.
- If a subject factory is unresolved, alias and inherited capability checks depending on it are NOT_EVALUATED.
- If CapabilitySpec schema is unresolved, direct declaration constructor binding is NOT_EVALUATED.
- If subject ID propagation fails, shared registration ownership is unresolved.
- If capability declaration is unresolved, router/validator/test references to it are dangling or NOT_EVALUATED according to evidence.
- If router map parse fails, router/validator parity is NOT_EVALUATED.
- If schema validation fails, semantic status may be diagnostic only; no final CCM digest.
- If JCS fails, artifact publication is blocked.
- If artifact upload fails, the CI gate fails even if the report content is COMPLETE.

Do not create cascaded missing-record findings when the upstream record was not evaluated. Preserve dependency causes.

## 7. Mutation fixture protocol

### Source-level mutations
- change one literal subject ID;
- add one duplicate alias;
- change one handler symbol;
- change one tuple field;
- alter one required router field;
- remove one validator ID;
- alter one API accepted subject;
- alter one persistence target;
- change one test capability target;
- change one regression range bound.

### Graph-level mutations
- duplicate a record ID;
- delete a referenced node;
- add a cycle;
- change one edge type;
- move a source span beyond blob size;
- replace one source blob hash;
- retain one invalidated descendant;
- alter one invariant count;
- change one report status without changing underlying findings.

### Receipt/digest mutations
- alter report digest;
- alter schema version;
- alter parser config digest;
- alter artifact member hash;
- alter workflow commit/run identity;
- omit artifact ID after upload.

Each mutation is tested independently and has one expected primary finding. Secondary dependent checks should be NOT_EVALUATED where appropriate.

## 8. Deterministic semantic error aggregation

Semantic findings are sorted by:
1. severity rank;
2. invariant ID;
3. normalized source path;
4. source start byte offset;
5. finding code;
6. affected record ID.

Human-readable messages are generated from stable finding templates and bounded parameters. Do not embed arbitrary source lines, object reprs or library error messages into canonical findings.

If finding output is capped:
- report total count if safely counted;
- otherwise report lower-bound count and truncated=true;
- never mark COMPLETE when required findings are truncated;
- keep per-code counts and affected record IDs.

## 9. Independent gold review

- Reviewer A builds the expected semantic relationships from the pinned raw source spans.
- Reviewer B compares the semantic validator output to the gold relationships.
- The parser output cannot be the only source used to create gold.
- Every SEM001–SEM025 code has at least one positive and one negative fixture.
- Status derivation is tested separately from individual invariant rules.
- Baseline parity findings are checked against exact source spans.
- Any disagreement is recorded as a gold dispute and prevents COMPLETE until resolved.

## 10. Acceptance criteria

- [ ] SEM001–SEM025 each have positive and negative fixtures.
- [ ] All fixtures assert exact finding code and status.
- [ ] Status is derived, never trusted from report input.
- [ ] FAILED overrides PARTIAL; PARTIAL overrides COMPLETE.
- [ ] No required NOT_EVALUATED invariant can pass.
- [ ] Unknown finding code/severity blocks.
- [ ] Source contradiction vs report-integrity failure is distinguished.
- [ ] No cascaded false missing-record findings after upstream failure.
- [ ] All count/edge/span/digest mutations are detected.
- [ ] Error ordering and truncation are deterministic.
- [ ] Independent source-span gold review is required.

## 11. Next batch

**Batch 293 — PR0 Canonical Report Field-Level Contract and Record Identity Schema.**

- Define exact field-level JSON structures for source files, candidates, capability records, relationships, findings, invariants and proof receipts.
- Define semantic IDs vs source locator IDs vs proof IDs.
- Specify optional/required fields, null/omission policy and stable key grammar.
- Bind schema fields to EX01–EX18 extractor outputs.
- Documentation-only; no schema or implementation files created.
