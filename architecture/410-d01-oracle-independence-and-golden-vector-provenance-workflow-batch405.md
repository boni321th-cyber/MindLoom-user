# D-01 Oracle Implementation Independence Audit and Golden-Vector Provenance Workflow — Batch 405

**Document ID:** MINDLOOM-ARCH-410  
**Research batch:** 405  
**Status:** IN_RESEARCH / DRAFT — oracle authorship and fixture provenance protocol; no oracle or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 402–409  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A golden vector is not independent merely because it is stored in a fixture file. Its expected value must have a traceable derivation that does not depend on the production handler output.

This batch defines:
- independent oracle implementation workflow and code ownership;
- golden-vector provenance and review;
- property-based and metamorphic testing boundaries;
- fixture lifecycle, versioning and anti-leakage controls;
- acceptance requirements for the initial base-conversion and MIDI-frequency evidence packages.

No oracle code, fixture, test, dependency or CI workflow is created.

## 2. Evidence artifact types

| Artifact | Purpose | Can independently establish correctness? |
|---|---|---:|
| Golden vector | reviewed input + expected result + derivation | yes, for the exact case and scope |
| Property | invariant expected to hold over a defined input domain | supports broad testing; not a complete oracle alone |
| Metamorphic relation | relation between multiple inputs/outputs | supports consistency; not absolute truth alone |
| Differential result | compares handler against a separate implementation/reference | yes only if independence is reviewed |
| Fuzz/adversarial case | probes parser/resource/error behavior | establishes robustness findings, not mathematical truth by itself |
| Benchmark profile | measures runtime/memory/output under a defined environment | no correctness claim |
| Human review | qualified evaluation of assumptions, source authority or subjective quality | A3 or scoped A2 evidence |
| Snapshot/source digest | binds evidence to exact artifact | integrity/provenance only, not correctness |

A passing property can coexist with a wrong implementation if the property is too weak or shares the same mistaken assumptions. A golden vector can also be wrong if its derivation is not reviewed.

## 3. Oracle authorship protocol

### 3.1 Separation before coding

For each capability:
1. Freeze the semantic contract, conventions, units and supported domain.
2. Record the production handler author and source hash.
3. Assign an oracle author independent from the handler implementation for A1.
4. Select a distinct algorithm/reference and list shared libraries/data.
5. Assign a reviewer who did not author the handler or the golden expected values.
6. Define failure modes and edge-case classes before writing the oracle.
7. Create the oracle in a separately identifiable module/package or reference environment.
8. Pin oracle source/artifact digest and dependency lock.
9. Review the oracle against hand-derived examples and independent references.
10. Only then compare production output with oracle output.

The oracle author may inspect the semantic contract and input/output schema. They must not copy production implementation code, expected output snapshots, helper formulas or internal test fixture values as the source of expected truth.

### 3.2 Prohibited shortcuts

- Copy production handler into a test helper and call it an oracle.
- Generate expected fixture JSON by running the handler.
- Use the same handler output as a seed for a second model/LLM to produce expected output.
- Wrap the same SciPy/SymPy/RDKit/Cantera call and label the wrapper independent.
- Translate the production formula line-by-line without recording shared derivation.
- Tune tolerances after seeing mismatches.
- Delete failing examples or overwrite expected values without a new provenance record.
- Treat an LLM's self-critique or a second prompt as independent verification.
- Infer correctness from code coverage, test count or a successful execution status.

## 4. Golden-vector record schema

Each vector is a versioned evidence artifact:

| Field | Required | Description |
|---|---:|---|
| vector_id | yes | immutable unique identifier |
| contract_id/version | yes | exact capability identity and contract version |
| input_schema_digest | yes | exact input model/schema |
| input_fixture | yes | normalized synthetic input, or protected reference |
| expected_output | yes | independently derived expected result |
| expected_output_digest | yes | digest of canonical expected representation |
| derivation_method | yes | hand calculation, exact algorithm, authoritative table, independent implementation |
| derivation_steps | yes | human-auditable derivation or executable oracle reference |
| source_refs | conditional | authoritative source, standard, page/section/table or dataset |
| source_digest/version | conditional | exact source revision or artifact digest |
| assumptions | yes | units, constants, rounding, sample/date/coordinate conventions |
| edge_class | yes | nominal, boundary, invalid, overflow, underflow, adversarial, regression |
| expected_error | conditional | stable error code for invalid input |
| reviewer_ref | yes | independent reviewer |
| review_outcome | yes | APPROVED, REJECTED, NEEDS_REVISION |
| created_by | yes | vector author |
| created_at | yes | UTC timestamp |
| supersedes | no | previous vector version |
| privacy_class | yes | SYNTHETIC, PUBLIC_REFERENCE, RESTRICTED_REFERENCE |
| vector_digest | yes | canonical record digest after D-06 approval |

The fixture must not contain real learner data. If a public reference dataset has license or redistribution constraints, store only permitted locators and digests; do not copy restricted data into the repository.

## 5. Golden-vector provenance workflow

1. **Contract freeze:** publish semantic contract ID/version and assumptions.
2. **Reference selection:** identify the authoritative standard, independent derivation or hand-computation path.
3. **Independent derivation:** create expected value without executing the production handler.
4. **Independent review:** reviewer checks derivation, units, edge class and reference.
5. **Fixture serialization:** store exact input/expected output, metadata and digest.
6. **Reproducibility check:** regenerate expected value from the independent derivation in a pinned environment.
7. **Anti-leakage review:** confirm no production output or copied handler test snapshot was used.
8. **Differential run:** compare handler and oracle only after fixture approval.
9. **Failure preservation:** failing vector remains immutable; correction creates a new vector or superseding record.
10. **Gate update:** evidence ledger receives the new receipt; readiness is recomputed.

The fixture corpus is a reviewed source of expected truth for the defined contract, not a mutable cache of the latest handler behavior.

## 6. Golden-vector coverage design

For every contract, the fixture set must cover:

- nominal valid inputs;
- minimum and maximum accepted values;
- just-outside-boundary values;
- zero, negative and sign-boundary behavior where meaningful;
- empty, singleton and duplicate inputs where meaningful;
- malformed types, booleans-as-numbers and coercion boundaries;
- non-finite values and overflow/underflow;
- precision/rounding and unit-conversion boundaries;
- cross-field constraints;
- invalid and unsupported domain assumptions;
- maximum permitted input and output sizes;
- deterministic ordering and serialization;
- explicit partial/truncated output behavior;
- regression cases from previously discovered failures.

A single happy-path vector is never sufficient for A1.

## 7. Property-based testing protocol

Property-based testing is useful when a contract has strong mathematical invariants. It must be based on independently justified properties, not properties inferred from the handler's current behavior.

Rules:
- define the property and valid input domain before generating cases;
- document why the property is mathematically/domain valid;
- use bounded strategies that respect the input schema and resource limits;
- separate valid-domain properties from invalid-input robustness properties;
- record framework version, strategy version, seed/replay metadata and test environment;
- preserve minimized counterexamples as permanent regression vectors after independent review;
- never rely on one random seed as the complete coverage argument;
- use deterministic examples for critical boundaries in addition to generated inputs;
- property tests do not replace independent oracle comparison for outputs whose correctness is not implied by the invariant.

Hypothesis provides generated examples and shrinking of failing cases, and supports preserving explicit examples for repeatable regression coverage. Its example database is a development aid, not a substitute for versioned reviewed golden vectors. [Hypothesis for Researchers](https://hypothesis.works/articles/hypothesis-for-researchers/), [Hypothesis explicit examples and reproduction](https://hypothesis.readthedocs.io/_/downloads/en/hypothesis-python-4.57.1/pdf/).

## 8. Metamorphic testing protocol

A metamorphic relation describes how outputs should change when inputs are transformed.

Candidate relations (subject to semantic review):
- base conversion: parse(convert(n, base), base) recovers n for supported domains;
- MIDI frequency: octave shift changes frequency by the approved equal-temperament ratio;
- linear kinematics: unit conversion preserves the physical result;
- truth table: variable renaming permutes labels but preserves truth values under the same assignment mapping;
- Pearson correlation: translating either vector by a constant leaves correlation unchanged; positive scaling preserves sign/value under valid nonconstant inputs;
- z-score: translating all observations shifts the mean but preserves standardized scores; positive scaling preserves standardized scores when variance remains nonzero;
- great-circle distance: coordinate longitude wrap by 360 degrees preserves the point;
- propositional validity: renaming propositional variables preserves validity.

For every relation:
- state the domain and preconditions;
- specify exact or tolerance-based comparison;
- document whether relation is invariant, equivariant or monotonic;
- include counterexamples for excluded cases;
- do not assume a relation if the handler's conventions do not guarantee it.

Metamorphic tests can detect internal inconsistency but cannot prove the absolute output correct. For example, a base-conversion handler that always returns a consistently wrong digit mapping might satisfy a weak round-trip property if the parser shares the same bug.

## 9. Differential testing and independence audit

Every differential test pair must have:
- separate implementation ownership;
- distinct source/artifact digest;
- documented algorithm and shared dependencies;
- independently specified conventions;
- separate test data provenance;
- predeclared comparison method/tolerance;
- reviewer decision on I3/I4 status.

A different package name is not proof of independence. For statistics, compare SciPy with R or hand-derived small samples, but explicitly review test-family assumptions and defaults. SciPy documentation exposes options such as equal-variance assumptions, alternatives and NaN policy; those parameters must be frozen in the MindLoom contract rather than left implicit. [SciPy statistical functions](https://docs.scipy.org/doc/scipy/reference/stats.html), [SciPy independent-sample t-test assumptions](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html).

## 10. Initial evidence package A — ICT base conversion

### 10.1 Contract freeze required
- supported source and target bases;
- allowed digit alphabet and case policy;
- sign handling;
- zero and leading-zero canonicalization;
- whitespace policy;
- input length/bit-size bound;
- output length/byte bound;
- overflow behavior (arbitrary precision or explicit maximum);
- invalid digit/base error semantics.

### 10.2 Independent oracle
- separate arbitrary-precision integer parser and digit-emission algorithm;
- hand-calculated vectors for each supported base boundary;
- no call to the production conversion function or its helper;
- independent reviewer confirms the conversion algorithm and digit mapping.

### 10.3 Required vectors/properties
- zero in every supported base;
- positive/negative integers if sign is supported;
- smallest/largest allowed base;
- digit just inside/outside the base alphabet;
- large integer at and beyond the input bound;
- leading-zero and whitespace cases;
- round-trip parse(convert(n)) = n;
- canonicalization idempotence;
- conversion across base pairs.

Do not publish expected numeric outputs until a reviewer signs their independent derivation. The examples above are coverage classes, not asserted expected results.

## 11. Initial evidence package B — Music MIDI pitch frequency

### 11.1 Contract freeze required
- reference tuning frequency (for example A4=440 Hz only if owner approves);
- MIDI note-number domain;
- fractional note support or strict integer requirement;
- negative/extreme note policy;
- output precision and rounding;
- frequency positivity/finite constraints.

### 11.2 Independent oracle
- separately implemented equal-temperament formula with frozen reference note/frequency;
- independent hand derivation for anchor note and octave relationships;
- no import or call to production handler;
- reviewer checks exponent, semitone and reference conventions.

### 11.3 Required vectors/properties
- approved reference note;
- octave offsets;
- semitone offsets;
- minimum/maximum note boundaries;
- negative/fractional note behavior if supported;
- non-finite and extreme values;
- frequency monotonicity across increasing note number;
- octave ratio property;
- conversion precision and serialization stability.

Again, no expected frequency values are asserted here; each vector requires independent derivation and review.

## 12. Oracle fixture anti-leakage controls

A fixture corpus must be checked for:
- expected outputs copied from production logs;
- generated fixture values produced by the handler;
- hidden tests or public benchmark answers copied without license/provenance;
- training/test dataset overlap for language/model evaluation;
- duplicate vectors with cosmetic IDs but identical content;
- stale references and silently updated source tables;
- reviewer approving their own expected values;
- post-failure fixture edits that erase the mismatch.

Required metadata:
- origin of each expected value;
- author and reviewer;
- source/algorithm digest;
- contract/convention version;
- creation and supersession chain;
- public/restricted license classification.

## 13. Failure and correction lifecycle

When a vector fails:
1. preserve the original vector, handler output and oracle output;
2. create a failure record with contract/runtime/oracle/fixture digests;
3. classify handler defect, oracle defect, fixture error, convention ambiguity or environment drift;
4. independently reproduce the result;
5. correct the source of error, not merely the expected output;
6. issue a new vector/evidence record with supersession link;
7. rerun all affected golden, property and regression cases;
8. recompute G5 and downstream readiness.

A fixture may be withdrawn only with a reason and reviewer/owner approval. A test must not be made green by weakening the assertion after a failure without a new semantic decision.

## 14. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| GV405-01 | BLOCKER | expected outputs without independent derivation provenance cannot support A1 |
| GV405-02 | HIGH | production-output-generated fixtures create circular evidence |
| GV405-03 | HIGH | property tests require independently justified invariants and bounded generators |
| GV405-04 | HIGH | minimized counterexamples must be preserved as reviewed regression vectors |
| GV405-05 | HIGH | metamorphic consistency is not proof of absolute correctness |
| GV405-06 | HIGH | convention/default mismatches can make two correct libraries appear to disagree |
| GV405-07 | MEDIUM | public/restricted source licenses must be tracked before copying reference data |

## 15. Acceptance gates

- [ ] Every golden vector records independent derivation and provenance.
- [ ] Oracle author and handler author are separated for A1.
- [ ] Reviewer is independent from expected-value creation.
- [ ] No fixture expected value is copied from handler output.
- [ ] Contract conventions and tolerances are frozen before execution.
- [ ] Property generators are bounded and based on reviewed invariants.
- [ ] Metamorphic tests are not described as absolute correctness proof.
- [ ] Counterexamples are preserved immutably and linked to regression evidence.
- [ ] Public/reference dataset license and source digest are recorded.
- [ ] Initial base-conversion and MIDI packages have complete coverage definitions but no fabricated expected outputs.
- [ ] No oracle code, fixture, tests or CI changes created.

## 16. Status and next batch

D-01 remains PENDING. The independent oracle authorship, golden-vector provenance, property/metamorphic testing and anti-leakage protocol are specified. Base conversion and MIDI frequency have the first detailed evidence package definitions, but neither has an oracle implementation or approved fixture corpus.

No oracle code, fixtures, tests, dependencies, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 406 — D-01 Oracle Work-Package Execution Order, Coverage Exit Criteria and Evidence Debt Burn-Down.**

- Turn the 61 oracle strategies into dependency-aware work packages with explicit prerequisites.
- Define exit criteria for each family and how partial coverage remains visibly incomplete.
- Prioritize high-value deterministic contracts without skipping high-risk blockers.
- Define evidence-debt accounting and stop conditions.
- Documentation-only; no oracle or tests implemented.
