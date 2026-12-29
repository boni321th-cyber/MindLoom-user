# D-01 Evidence Independence, Reviewer Separation and Contradictory-Result Adjudication Protocol — Batch 403

**Document ID:** MINDLOOM-ARCH-408  
**Research batch:** 403  
**Status:** IN_RESEARCH / DRAFT — independence and adjudication policy; no oracle or review workflow implemented  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 390, 397, 402, 405 and 407  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A verification result is only as independent as its implementation, assumptions, reference data, test vectors and reviewer process. Calling a second function, importing another library, or asking another LLM does not automatically create an independent oracle.

This batch establishes:
- an independence assessment across implementation, algorithm, data, environment and reviewer dimensions;
- a separation-of-duties model for evidence producer, oracle author, reviewer, adjudicator and owner;
- an oracle selection and challenge protocol;
- rules for contradictory oracle/source/reviewer results;
- conflict-of-interest and reviewer-scope controls;
- a final adjudication state that cannot silently convert disagreement into PASS.

No oracle, test fixture, reviewer workflow or runtime policy is implemented by this document.

## 2. Independence is multidimensional

Document 402's I0–I5 classes remain useful as a high-level label, but an I3/I4 label alone can conceal correlated assumptions. Every A1/A2 evidence claim must include a structured independence profile.

| Dimension | Question | Independence risk |
|---|---|---|
| Implementation | Is the oracle separately implemented from the production handler? | same function, shared helper, copy/paste implementation |
| Algorithm | Does it use a materially different derivation or algorithm? | same formula rearranged in another function |
| Library | Does it rely on the same numerical/parser library or internal routine? | two wrappers over the same backend |
| Data | Are reference values independently sourced? | copied fixtures from the handler output |
| Conventions | Are units, rounding, interpolation, coordinate frames and assumptions independently specified? | both implementations share the same mistaken convention |
| Environment | Are runtime, dependency and precision modes independent enough to expose defects? | same package version, same floating-point behavior |
| Reviewer | Did a reviewer independently inspect the method and expected result? | author approves their own output |
| Failure modes | Can the oracle detect the production handler's likely failure class? | both fail on the same edge case |

An oracle profile must identify shared dependencies and common assumptions. Independence is not a binary assertion made by the implementer.

## 3. Independence classes and permitted claims

| Class | Description | A1 eligibility | Notes |
|---|---|---:|---|
| I0_SAME_HANDLER | same handler/result reused | no | no verification independence |
| I1_SAME_IMPLEMENTATION | same executor/library/function recomputed | no | deterministic consistency only |
| I2_SEPARATE_CODE_PATH | different code path, same algorithm/conventions/dependencies | not by itself | useful regression cross-check |
| I3_INDEPENDENT_IMPLEMENTATION | separately authored implementation with documented algorithm and review | conditional | must inspect shared dependencies and conventions |
| I4_EXTERNAL_REFERENCE | separately maintained authoritative library/dataset/standard | conditional | must establish applicability, version, scope and provenance |
| I5_QUALIFIED_HUMAN | qualified independent reviewer | A3 evidence | reviewer scope and rationale are mandatory |

A1 can be satisfied by I3 or I4 only after an independence review and a domain-specific comparison plan. A2 requires authoritative source evidence, not merely a package with a well-known name. A3 requires a qualified reviewer; a human click on an automated report is not A3.

For high-consequence domains, multiple independent sources may be required by policy. The required number and type must be set before running the evaluation, not chosen after seeing which source agrees.

## 4. Independence profile schema

Every oracle record must include:

| Field | Required | Meaning |
|---|---:|---|
| oracle_id/version | yes | stable oracle identity and version |
| oracle_type | yes | HAND_CALCULATION, INDEPENDENT_IMPLEMENTATION, EXTERNAL_LIBRARY, AUTHORITATIVE_DATASET, QUALIFIED_REVIEW |
| implementation_owner | yes | author/team or provider |
| implementation_digest | conditional | source/artifact digest |
| algorithm_description | yes | concise independent derivation |
| algorithm_reference | conditional | publication/specification/source |
| dependency_set | yes | libraries and versions |
| shared_dependencies | yes | dependencies shared with production handler |
| data_provenance | conditional | source, edition, digest and locator |
| convention_profile | yes | units, precision, rounding, sign, interpolation, coordinate and domain assumptions |
| environment_fingerprint | conditional | runtime, architecture and numeric settings |
| failure_modes_targeted | yes | known handler defect classes the oracle should detect |
| independence_dimensions | yes | assessment per dimension in Section 2 |
| reviewer_ref | yes | independent reviewer |
| reviewer_scope | yes | relevant domain/technical qualifications |
| outcome | yes | PASS/FAIL/INDETERMINATE/CONFLICT |
| evidence_ref | yes | immutable run or review evidence |
| limitations | yes | what the oracle cannot establish |

A missing independence profile means the evidence is not eligible for A1.

## 5. Common correlated-error patterns

### 5.1 Implementation coupling
- validator imports and calls the same handler;
- "oracle" wraps the same library routine used by the handler;
- expected fixtures are generated from production outputs;
- shared helper contains the formula and both paths call it.

Response: classify I0/I1 or I2; do not claim A1.

### 5.2 Algorithmic coupling
- two libraries implement the same formula with identical assumptions;
- both use the same approximation, rounding convention or default constants;
- a reference script is translated line-for-line from production code.

Response: record shared derivation and add a genuinely different derivation, hand-calculated vectors or authoritative standard.

### 5.3 Data coupling
- test fixture values copied from the handler's sample output;
- reference dataset derived from the same source data;
- oracle uses a cached answer produced by the same model.

Response: trace the provenance chain; reject as independent if source independence cannot be shown.

### 5.4 Human/AI coupling
- same developer writes handler, expected values and approves test;
- same LLM prompt generates handler and oracle implementation;
- reviewer only checks that tests pass without inspecting assumptions;
- reviewer has financial, schedule or ownership incentive to approve.

Response: independent reviewer must examine derivation, fixture provenance and limitations; LLM-generated oracle is not a qualified independent reference by itself.

## 6. Oracle selection protocol

For each capability:
1. Freeze the semantic definition and conventions before oracle implementation.
2. List likely production failure modes and edge cases.
3. Select an oracle strategy that can detect those failure modes.
4. Record shared dependencies and assumptions.
5. Create golden vectors independently from production output.
6. Include hand-calculated cases for simple formulas and boundary cases.
7. Add randomized/property-based cases only where a sound invariant exists.
8. Define comparison method and tolerance before observing results.
9. Run production handler and oracle separately in pinned environments.
10. Have an independent reviewer inspect the oracle profile and result.
11. Record PASS/FAIL/INDETERMINATE/CONFLICT without rewriting expected values to fit output.

### 6.1 Domain-specific oracle strategy

| Capability family | Preferred independent evidence | Key correlated-error risks |
|---|---|---|
| Integer/base conversion, truth tables, allocation algorithms | hand-calculated vectors, separately implemented reference, exhaustive small-domain enumeration | shared parser/operator semantics, tie-breaking assumptions |
| Mathematics/symbolic algebra | exact rational arithmetic, substitution, polynomial identity checks, independent CAS or proof checker | same CAS backend, incomplete root set, domain restrictions |
| Physics/engineering | dimensionally checked equations, independent formula derivation, authoritative constants/material tables, qualified review where safety relevant | unit conventions, idealization assumptions, shared constants |
| Statistics | independently implemented formulas, R/hand references, pinned statistical package, explicit sample/population/interpolation conventions | same SciPy backend, hidden assumptions, multiple testing |
| Chemistry/biology | domain reference data, independent conservation/sequence checks, pinned databases, qualified review for interpretation | shared RDKit/ChemPy/Cantera data or conventions, model interpretation |
| Geography/astronomy | independent geodesic/orbital implementation and authoritative constants/ephemerides | same Earth radius, coordinate order, epoch/time scale |
| Language/music/arts | deterministic lexical/frequency rules where applicable; benchmarked human-labelled corpus for quality claims | shared tokenizer/model, subjective criteria, dataset leakage |
| Law/health/psychology | current authoritative primary sources and qualified domain review | stale jurisdiction/guideline, reviewer scope mismatch, inappropriate individual advice |
| Retrieval | source hash/locator/freshness plus claim-level evidence review | retrieval score mistaken for entailment; copied/withdrawn source |

The oracle method must fit the exact claim. A numerical oracle cannot verify a legal interpretation, and a human reviewer cannot substitute for exhaustive truth-table enumeration.

## 7. Reviewer separation and role model

Roles:
- **Handler author:** implements production capability; may explain intended semantics but cannot independently approve the oracle.
- **Oracle author:** builds or selects reference implementation/data; should not be the sole handler author.
- **Evidence producer:** runs tests/profiles and submits immutable records; automation may fill this role.
- **Technical reviewer:** checks schema, implementation independence, fixtures, comparison and source binding.
- **Domain reviewer:** checks domain assumptions, authoritative sources, scope and limitations.
- **Adjudicator:** resolves contradictory evidence using a documented process; must not silently edit the evidence.
- **Owner/approver:** decides whether the exact contract/version may progress to a release stage.

Separation rules:
- one person may hold multiple roles only for low-risk A0 checks with documented rationale;
- A1 requires reviewer independence from handler implementation and expected-vector creation;
- A2 requires a reviewer competent to assess source authority and applicability;
- A3 requires qualified review within the specific domain and scope;
- the owner may approve release only after evidence review; owner approval does not change a failed oracle into PASS;
- an automation account is a producer, never the sole adjudicator or owner.

## 8. Reviewer qualification, scope and conflict of interest

A reviewer record includes:
- reviewer_ref (pseudonymous in general reporting);
- qualification type and verification method;
- domain/subdomain scope;
- jurisdiction/standard scope where applicable;
- experience/authority evidence reference;
- review date and expiry/revalidation policy;
- conflict-of-interest declaration;
- relationship to handler author/oracle author;
- decision rationale and limitations.

Conflict classes:
- COI0 none identified;
- COI1 same team but separate author/reviewer;
- COI2 shared ownership or material schedule incentive;
- COI3 direct authorship/financial interest/approval authority over the work.

COI2 requires a second independent reviewer. COI3 disqualifies the reviewer from sole approval. Do not collect unnecessary sensitive personal information about reviewers; store only the qualification and conflict facts needed for the decision.

Reviewer qualification expires when scope changes materially, a source/standard is superseded, or the reviewer withdraws approval. No generic multi-year expiry should be invented; each qualification class requires an owner-approved freshness rule.

## 9. Contradictory result classification

A contradiction occurs when:
- independent oracles disagree beyond predeclared tolerance;
- authoritative sources conflict or differ in effective date/jurisdiction;
- technical and domain reviewers reach incompatible conclusions;
- handler and oracle agree numerically but assumptions differ;
- a result passes one convention and fails another;
- source evidence is withdrawn after a receipt was issued.

Conflict states:

| State | Meaning | Display/readiness effect |
|---|---|---|
| NO_CONFLICT | required evidence agrees within approved scope | normal gate evaluation |
| CONFLICT_OPEN | disagreement detected and not adjudicated | G5 FAIL/INDETERMINATE; withhold verified result |
| CONFLICT_TRIAGED | disagreement classified and owners assigned | remains non-PASS |
| CONFLICT_RESOLVED | documented resolution identifies applicable convention/source and new evidence | new evidence run required |
| CONFLICT_UNRESOLVABLE | reliable resolution unavailable | remain blocked or restricted warning/retrieval-only under explicit policy |
| CONFLICT_REVOKED | prior approval invalidated by newly discovered contradiction | revoke downstream eligibility and receipts |

Never average conflicting results unless the domain method explicitly defines a statistically valid aggregation. Never select the source that agrees with the handler merely because it agrees.

## 10. Adjudication workflow

1. **Freeze:** preserve handler output, oracle outputs, source versions, assumptions and receipts.
2. **Classify:** numerical mismatch, convention mismatch, data-version mismatch, scope mismatch, implementation defect, source conflict or reviewer disagreement.
3. **Quarantine:** block verified display for the affected contract version; do not disable unrelated identities without dependency evidence.
4. **Independent reproduction:** a reviewer who did not author either implementation reproduces the comparison.
5. **Domain resolution:** qualified reviewer determines applicable conventions/source scope where domain-specific.
6. **Corrective action:** identify whether handler, oracle, schema, fixture, policy or source is wrong.
7. **New evidence:** rerun affected tests with a new evidence record and bind the corrective commit/version.
8. **Re-review:** independent reviewer approves the new evidence.
9. **Recompute gates:** old receipts remain historical; current readiness derives from the new evidence chain.
10. **Owner decision:** only after gates are current may the owner approve a new activation decision.

If the disagreement cannot be resolved, the contract remains BLOCKED or limited to a lower evidence/display mode explicitly permitted by policy. It must not be marked PASS.

## 11. Tolerance and convention governance

Tolerance is part of the contract, not a tuning knob adjusted after seeing mismatches.

Every numerical comparison specifies:
- exact or approximate comparison;
- absolute and relative tolerance where relevant;
- units and scale;
- rounding mode and significant digits;
- overflow/underflow behavior;
- NaN/infinity policy;
- integer exactness requirements;
- interval or uncertainty propagation;
- boundary inclusion rules;
- reason the tolerance is scientifically/numerically justified.

For exact integer, rational and symbolic cases, prefer exact comparison. For floating-point cases, use a domain- and scale-justified tolerance. A tolerance broad enough to hide meaningful errors is a verification failure.

## 12. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| IND403-01 | BLOCKER | same implementation/library path cannot be labelled an independent oracle |
| IND403-02 | HIGH | oracle profile must expose shared dependencies, algorithms, data and conventions |
| IND403-03 | HIGH | expected fixtures must not be generated from production handler output |
| IND403-04 | HIGH | A1/A2/A3 require distinct reviewer competencies and separation |
| IND403-05 | HIGH | contradictory evidence must withhold verified display pending adjudication |
| IND403-06 | HIGH | conflict resolution requires a new evidence run; old receipts remain immutable |
| IND403-07 | MEDIUM | reviewer qualification and conflict declarations need scoped freshness policies |
| IND403-08 | MEDIUM | tolerance must be frozen before oracle comparison |

## 13. Acceptance gates

- [ ] Every A1/A2/A3 claim has an independence profile.
- [ ] Shared implementation, algorithm, library, data and convention risks are documented.
- [ ] Expected fixtures have provenance independent of production output.
- [ ] Reviewer and producer roles are separated according to assurance level.
- [ ] Reviewer qualification and scope are recorded without unnecessary personal data.
- [ ] Conflicts create a non-PASS state and block verified display.
- [ ] Adjudication preserves original results and emits new evidence.
- [ ] Tolerance and assumptions are fixed before comparison.
- [ ] LLM-generated oracle code is not treated as independent evidence without review.
- [ ] No evidence or activation status can be upgraded by editing a boolean.
- [ ] No oracle, tests, reviewer workflow or runtime code created by this batch.

## 14. Status and next batch

D-01 remains PENDING. The independence dimensions, reviewer separation, conflict taxonomy and adjudication lifecycle are specified. No current oracle has been upgraded to A1 by this design, and no contract is enabled.

No source, oracle, fixtures, tests, dependencies, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 404 — D-01 Capability-Specific Oracle Evidence Plan and Cross-Oracle Coverage Matrix.**

- Map every direct, shared and global identity to concrete oracle types, source provenance and independent reviewer scope.
- Identify where exact arithmetic, external references, hand fixtures or qualified review are required.
- Separate existing source-backed tests from future oracle evidence.
- Define the first evidence work packages and unresolved oracle gaps.
- Documentation-only; no oracle implementation or tests.
