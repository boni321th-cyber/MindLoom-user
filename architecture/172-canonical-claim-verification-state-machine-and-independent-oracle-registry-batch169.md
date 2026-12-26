# Canonical Claim Verification State Machine & Independent Oracle Registry

**Document ID:** MINDLOOM-ARCH-VERIFY-172  
**Research batch:** 169  
**Status:** IN_RESEARCH / DRAFT — source-derived architecture and standards research; not an approved production verification policy  
**Source baseline:** `main` at `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Parent documents:** 05, 09, 13, 14, 16, 17, 21, 147–171  
**Scope:** Define claim lifecycle, verification states, evidence relations, oracle independence, registry schema, risk-based release gates, and 25-subject verification profiles. No application implementation.

## 1. Executive decision

MindLoom needs a **claim-level verification system**, not a document-level approved flag, one confidence score, or a generic “AI checked” label.

The previous batches established:
- 25 Subject Engines share one source-grounded retrieval base;
- the current RAG path returns reviewed passages and provenance, but does not pass a typed evidence bundle into the lesson generator's `reference` channel;
- current source auditors primarily check URL allowlists, hashes, freshness metadata and lexical overlap;
- the lesson path does not demonstrate invocation of the claim auditors/verifiers;
- deterministic output recomputation exists for a limited set of capabilities, but there is no canonical independently versioned oracle registry;
- reviewer-entered text in SQLite RAG review is not authenticated identity.

**Architecture decision:** separate four independent questions for every candidate claim:

1. **What is being asserted?** Claim type, scope, units, jurisdiction, population, time and assumptions.
2. **What evidence supports it?** Immutable source/evidence references and provenance.
3. **How was it checked?** A named verification method, oracle identity/version, input/output identity and result.
4. **May it be shown?** Risk-based release decision, audience and limitations.

A source can be authentic while its claim is false; a claim can match a source while the source is wrong; a calculation can be reproducible while its inputs are invalid; a reviewer can be authorized while making an incorrect judgement. These states must not collapse into one boolean.

## 2. Evidence basis and limits

### 2.1 Provenance is a graph, not a trust score

W3C PROV-DM models provenance through entities, activities and agents, including derivation and responsibility. MindLoom should use that conceptual separation: source document, extracted chunk, claim, verification run, oracle, reviewer and released lesson are distinct entities connected by explicit relations. Provenance supports quality/trust assessment; it does not certify truth.  
Reference: [W3C PROV-DM Recommendation](https://www.w3.org/TR/prov-dm/).

### 2.2 Independent verification is meaningful only when independence is real

NIST's IV&V definition emphasizes objective review, analysis and testing by a third party. For MindLoom, a second call to the same implementation, a second prompt to the same model, or a wrapper around the same dependency is not an independent oracle.  
Reference: [NIST CSRC — Independent Verification & Validation](https://csrc.nist.gov/glossary/term/independent_verification_and_validation/).

### 2.3 Evidence certainty is claim- and outcome-specific

GRADE assesses certainty for each outcome and considers risk of bias, inconsistency, indirectness, imprecision and dissemination bias. It is a healthcare evidence methodology, not a universal scoring rubric for every MindLoom subject. Its transferable design lesson is to expose the dimensions and rationale, not turn unrelated evidence types into one numeric score.  
References: [GRADE overview](https://book.gradepro.org/guideline/overview-of-the-grade-approach), [CDC ACIP GRADE criteria](https://www.cdc.gov/acip-grade-handbook/hcp/chapter-7-grade-criteria-determining-certainty-of-evidence/).

### 2.4 Domain reference data is versioned and conditional

For example, JPL Horizons results depend on requested object, time span, observer, coordinate frame and query parameters. An oracle result without those conditions is not reproducible evidence.  
References: [JPL Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html), [Horizons System manual](https://ssd.jpl.nasa.gov/horizons/manual.html).

## 3. Current repository gap baseline

The following are source findings, not assumptions about intended behavior:

| Existing component | What it demonstrably does | What it does not establish |
|---|---|---|
| `ClaimEvidenceAuditor` | Extracts candidate sentences; checks a narrow HTTPS host allowlist, content hash, token overlap and missing numeric values | Entailment, source authority for a claim, contradiction resolution, independent truth verification, invocation in lesson release |
| `EvidenceVerifier` | Checks allowed host, content hash, caller-provided age and lexical overlap | Trusted timestamp derivation, semantic support, domain correctness, current source authority |
| `rag_reasoning.compare_evidence` | Flags selected numeric/negation overlap patterns | General contradiction detection, temporal/jurisdiction resolution, causal or scientific validation |
| `EngineOutputValidator` | Structural checks and independent recomputation for a limited set of deterministic operations | A universal oracle registry or verification of all 58 capability outputs |
| `diagnostic_reasoning` | Validates hypothesis schema and returns provisional labels | Proof that hypotheses or explanations are factually correct |
| `SourceGroundedSubjectEngine` | Returns reviewed passages, citations and provenance from shared RAG | Claim-level evidence binding and a lesson release gate |
| `api/index.py::_create_lesson` | Executes subject retrieval and passes serialized engine context | A typed RAG evidence handoff to `generate_lesson(reference=...)` |

The current auditor's Wikipedia-only allowlist is a source-policy implementation constraint, not a valid global authority policy for 25 disciplines. The `age_days` input in the inspected verifier is caller-supplied; freshness must be computed from trusted source timestamps and policy time, with unknown dates remaining unknown.

## 4. Claim data model

A claim is an atomic, reviewable proposition or a bounded pedagogical statement. Do not split every sentence blindly: preserve linked clauses, conditions, units and qualifiers where removing them changes meaning.

### 4.1 Required claim record

| Field | Meaning |
|---|---|
| `claim_id` | Stable opaque ID for this exact claim version |
| `claim_version` | Monotonic version; edits create a new version, not silent mutation |
| `lesson_id`, `step_id`, `span` | Exact learner-visible location |
| `subject_id` | One canonical subject ID or explicit cross-subject scope |
| `claim_type` | Enumerated type from §4.2 |
| `claim_text` | Exact text presented to the learner |
| `normalized_claim` | Derived comparison form; never replaces original text |
| `conditions` | Units, model assumptions, population, time, jurisdiction, edition, boundary conditions |
| `risk_tier` | Derived by policy, with reason codes |
| `evidence_links[]` | Stable evidence IDs and support/refute/qualify relations |
| `verification_runs[]` | Immutable run IDs and outcomes |
| `status_dimensions` | Separate states from §5 |
| `release_decision` | Audience-specific decision and policy version |
| `created_at`, `created_by` | Authenticated generation actor and timestamp |

### 4.2 Claim types

- `empirical_factual`: observable or historical-world proposition.
- `normative_rule`: law, regulation, standard, policy or formal convention.
- `mathematical`: theorem, identity, derivation or numerical result.
- `computational`: output from an algorithm, program or model.
- `measurement`: value with instrument, method, units and uncertainty.
- `definition_or_taxonomy`: terminology or classification with version/context.
- `interpretive`: historical, literary, philosophical or social interpretation.
- `causal_or_predictive`: causal effect, forecast or model-dependent prediction.
- `procedural`: instructions whose safety depends on context and prerequisites.
- `opinion_or_value`: explicitly attributed perspective, not a factual assertion.
- `hypothetical_or_generated`: invented example, scenario or creative content.
- `learner_supplied`: student-provided statement, not automatically endorsed by MindLoom.

A lesson may contain multiple claim types. Classification uncertainty must remain explicit and route to the more conservative policy where release risk differs.

## 5. Independent state dimensions

Do not use one `verified: true/false` field. Store these dimensions separately:

| Dimension | Allowed states | Meaning |
|---|---|---|
| Claim lifecycle | `candidate`, `normalized`, `classified`, `superseded`, `withdrawn` | Editorial lifecycle only |
| Evidence coverage | `none`, `linked`, `partial`, `adequate_for_scope`, `conflicting` | Whether evidence links exist and cover the requested scope |
| Source integrity | `unknown`, `passed`, `failed`, `revoked` | Hash, origin, signature and retrieval integrity checks |
| Source applicability | `unknown`, `applicable`, `partially_applicable`, `not_applicable`, `stale` | Time, jurisdiction, population, edition and conditions |
| Verification outcome | `not_run`, `passed`, `failed`, `inconclusive`, `not_applicable`, `independent_review_required` | Result of a named method |
| Dispute state | `none`, `open`, `resolved_with_rationale`, `unresolved` | Competing evidence or oracle disagreement |
| Release decision | `blocked`, `qualified_release`, `release`, `human_review_required` | Audience- and risk-specific policy result |

**Important:** `passed` in source integrity does not set verification outcome to passed. Human review approval does not set factual verification to passed. A retrieval score cannot populate evidence coverage as adequate without claim-specific assessment.

## 6. Claim verification state machine

The state machine is event-sourced. Each transition records actor, policy version, timestamp, input entity hashes, reason code and prior event ID. A transition is rejected if its preconditions are not met.

```text
candidate
  -> normalized
  -> classified
  -> evidence_assessed
       |-- no evidence ----------------> unsupported / qualified or blocked
       |-- partial evidence ----------> partially_supported
       |-- conflicting evidence ------> disputed
       |-- adequate evidence ---------> verification_pending
                                           |-- oracle passes ----------> verified_for_scope
                                           |-- oracle fails ----------> contradicted
                                           |-- oracle inconclusive ----> unresolved
                                           |-- no valid oracle --------> expert_review_required
```

This is a conceptual transition path; the independent state dimensions in §5 remain authoritative. For example, a claim may be `verified_for_scope` and later become `stale` when the source's effective date expires, without rewriting the historical verification run.

### 6.1 Transition guards

- `candidate → normalized`: preserve original text; record normalization version; no semantic deletion of negation, units, dates or Bangla diacritics.
- `normalized → classified`: assign claim type, subject scope, risk tier and required verification profile; uncertain classification is not silently accepted.
- `classified → evidence_assessed`: attach stable source/chunk IDs, source relation, exact locator and applicability dimensions.
- `evidence_assessed → verification_pending`: required evidence coverage is adequate for the claim type and risk tier; rights and tenant eligibility have already passed.
- `verification_pending → verified_for_scope`: required independent oracle or qualified reviewer passes; all inputs, versions and tolerances are reproducible.
- Any state → `disputed`: material conflict appears; preserve all competing evidence and do not choose a winner by source count alone.
- Any prior state → `stale` / `revoked`: source version, legal effective date, data correction or source-rights status changes; retain historical result and trigger re-evaluation.
- Any prior state → `withdrawn`: claim is removed from current output; preserve audit history and downstream impact links.

### 6.2 No automatic truth promotion

No LLM self-critique, retrieval rank, token overlap, source count, checksum, parser success, document-level approval or schema-valid response may independently promote a claim to `verified_for_scope`.

A model may propose candidate claim/evidence links and identify likely contradictions. A deterministic policy engine or authorized human must decide whether the required verification evidence exists.

## 7. Independent Oracle Registry

An oracle is a versioned, reproducible verification method with declared scope. It may be executable code, an authoritative reference dataset, a formal proof checker, a measurement standard or a qualified expert review protocol.

### 7.1 Registry schema

| Field | Requirement |
|---|---|
| `oracle_id`, `oracle_version` | Immutable identity/version |
| `subject_ids[]`, `capability_ids[]`, `claim_types[]` | Explicit applicability |
| `method_kind` | `independent_implementation`, `reference_dataset`, `formal_proof`, `property_suite`, `expert_protocol`, `primary_record_check` |
| `implementation_digest` | Code/container or method artifact digest |
| `dependency_fingerprint` | Transitive dependency names/versions and shared lineage |
| `independence_class` | A–E model below, with rationale |
| `input_schema_digest`, `output_schema_digest` | Strict typed contracts |
| `domain_bounds` | Valid input range, assumptions, exclusions and known failure modes |
| `units_and_conventions` | Unit system, frame, jurisdiction, edition or other required context |
| `tolerance_policy` | Exact equality or justified absolute/relative/ULP/interval tolerance |
| `reference_version` | Dataset/standard/release version and retrieval date |
| `test_suite_digest` | Test vectors, edge cases, properties and expected results |
| `owner`, `reviewer` | Accountable technical owner and independent reviewer |
| `last_validated_at`, `expiry_or_review_due` | Freshness and revalidation schedule |
| `status` | `candidate`, `validated`, `suspended`, `retired` |

### 7.2 Independence classes

| Class | Definition | Can satisfy an independent-check requirement alone? |
|---|---|---|
| A — Independent implementation | Separately implemented method with materially independent code path, assumptions reviewed and no shared defect-prone core | Yes, if validated and scope matches |
| B — Independent authoritative reference | Independently maintained reference data/standard/primary record with provenance and applicability checked | Yes for claims that the reference can actually establish |
| C — Independent property/proof | Formal proof, invariant, conservation law, dimensional/property test or metamorphic relation independent of the expected-value fixture | Sometimes; only for properties it establishes |
| D — Correlated differential check | Different library/API but shared algorithm, upstream dataset, parser or dependency lineage | No, not alone; useful corroboration |
| E — Self-check / same-path replay | Same implementation rerun, same-model critique, wrapper around same handler or generated expected value | No; diagnostic only |

Independence is a documented relationship, not a label a developer can self-assign. Two oracles that share source data or a critical parser may fail together. Record known common-mode dependencies and do not count correlated checks as two independent votes.

### 7.3 Oracle execution record

Each run must capture:
- `verification_run_id`, `oracle_id/version`, `policy_version`;
- exact input JSON digest and schema digest;
- exact output digest and normalized comparison result;
- reference data/standard version and retrieval timestamp;
- runtime, platform, dependency fingerprint and random seed where applicable;
- tolerance and unit-conversion details;
- status, warnings, failure classification and reproducibility instructions;
- actor/service identity and immutable audit event reference.

Never store secrets or unnecessary personal data in the oracle record. A passing run only supports claims within its declared domain and conditions.

## 8. Oracle selection and release policy

1. Resolve claim type, subject, risk tier, audience and scope before selecting an oracle.
2. Require the strongest applicable verification mode; do not substitute an easier test merely because the required reference is unavailable.
3. Verify source rights, integrity, applicability, freshness and tenant scope before use.
4. Prefer exact arithmetic/formal proof for exact claims; independent recomputation and property checks for numerical outputs; versioned authoritative datasets for reference facts; primary records and qualified review for legal/historical claims; validated instruments and professional review for high-risk health/psychology claims.
5. If two independent checks disagree, mark disputed/inconclusive. Do not majority-vote without an explicit method and dependency analysis.
6. If required oracle or source is unavailable, record `unresolved` or `expert_review_required`; do not silently downgrade the gate.
7. Release decisions are audience-specific. A low-risk explanatory note may be released with an explicit qualification, while a safety-critical instruction or legal/clinical recommendation may remain blocked.
8. Revalidate when source version, law/effective date, instrument calibration, software version, model assumptions or claim text changes.

### 8.1 Risk tiers

- **R0 — Creative/illustrative:** fictional examples, analogies and opinions explicitly labelled; factual claims embedded inside still require their own policy.
- **R1 — Low-risk descriptive:** ordinary definitions and non-actionable explanations; require source or bounded verification appropriate to claim type.
- **R2 — Consequential academic/technical:** numerical answers, exam-critical statements, engineering calculations, financial examples; require an independent check or source triangulation.
- **R3 — High-impact:** health, psychological assessment, legal rights, safety, public policy/election claims and real-world engineering decisions; require current authoritative evidence, qualified human review and strict scope/limitations. Some advice must be blocked rather than merely caveated.

Risk is based on likely harm and actionability, not subject name alone. A harmless music-theory statement may be R1; an electrical safety instruction in Electronics/Engineering is R3.

## 9. Minimum 25-subject oracle profile

This is a minimum policy profile, not a claim that these oracles are integrated or already available. Each profile must be refined per capability and claim.

| # | Subject | Minimum verification path | Independence / scope trap |
|---:|---|---|---|
| 1 | Mathematics | Exact arithmetic/proof where possible; separate SymPy/SciPy/Z3 or hand-derived reference; substitution and property tests | Two wrappers using the same symbolic engine are correlated |
| 2 | Physics | Independent equation recomputation, dimensional analysis, limiting cases, conservation checks, versioned constants | Same formula copied into two modules is not independent |
| 3 | Chemistry | Atom/charge/mass balance; independent thermodynamic/stoichiometric method; curated NIST/IUPAC reference with conditions | Chemical database identity does not validate reaction conditions or measured values |
| 4 | Biology | Versioned sequence/taxonomy references, independent alignment/statistical checks, expert review for interpretation | Same upstream sequence/annotation dataset is shared evidence |
| 5 | Statistics | Independent R/SciPy/statsmodels calculations, simulation, residual/assumption diagnostics | Same formula and same dataset cannot expose sampling or model bias |
| 6 | Geography | CRS/datum-aware independent geodesic/area computation; official boundary/data vintage | Same coordinate transformation library can create common-mode error |
| 7 | History | Primary-source provenance, chronology triangulation, archive/edition and qualified historiographical review | More copies of one source are not independent corroboration |
| 8 | Economics | Recompute identities/estimates, sensitivity analysis, official data release and method review | Different portals may repackage the same national accounts data |
| 9 | ICT | Versioned standards, protocol test vectors, interoperability/conformance tests | Vendor documentation proves vendor behavior only for stated version/configuration |
| 10 | English | Versioned dictionaries/grammar references, corpus evidence and language expert review | Frequency is not a universal grammatical rule |
| 11 | Bangla | Recognized lexicons/orthography, versioned corpora, native-language expert review | Dialect/register and Unicode normalization can change the claim |
| 12 | Astronomy | Independent ephemeris calculation or JPL Horizons reference; explicit epoch, time scale, observer and frame | Same DE ephemeris source queried twice is not independent |
| 13 | Electronics | Independent circuit analysis, KCL/KVL/power checks, datasheet revision and measured reference | Simulation and hand calculation must not share an unnoticed model assumption |
| 14 | Music | Notation/audio alignment, pitch/rhythm conventions, score provenance and expert listening | Tuning/temperament/performance context must be fixed |
| 15 | Computer Science | Independent test vectors, compiler/runtime behavior, formal methods, differential tests and complexity reasoning | Tests passing on one interpreter do not prove security or portability |
| 16 | Business Management | Recompute metrics, reconcile audited records, sensitivity/scenario checks | Forecasts and actuals must remain separate |
| 17 | Accounting & Finance | Applicable GAAP/IFRS/local rules by effective date; independently reconcile statements and calculations | Licensing, jurisdiction, restatement and reporting period are mandatory |
| 18 | Psychology | Validated instrument version, psychometric evidence, population/language norms and qualified review | A score alone cannot diagnose or generalize to another population |
| 19 | Sociology & Anthropology | Sampling/method audit, reproducible quantitative analysis, qualitative coding and inter-rater review | Positionality, consent and context cannot be reduced to a numeric oracle |
| 20 | Political Science | Primary legal/election records, independently recomputed allocation/results and source-dependency analysis | Official record is authoritative for its own published result, not causal interpretation |
| 21 | Philosophy & Ethics | Explicit premises, formal validity/counterexample checks where formalizable, attributed interpretation | Formal validity does not establish premise truth or settle value disagreement |
| 22 | Law | Current jurisdiction-specific primary legislation/case/official rules; qualified legal review | Secondary commentary and stale consolidated texts cannot establish current law |
| 23 | Engineering | Independent calculations, applicable standards, safety factors, material/datasheet data and qualified sign-off | Educational model outputs are not certification or design approval |
| 24 | Health & Sports Science | Validated measurement/instrument, current systematic evidence, population-specific review and professional boundary | General population averages do not establish individual diagnosis or safe prescription |
| 25 | Arts & Design | Exact colour/geometry/accessibility computation where measurable; original-artifact provenance and expert critique for qualitative claims | Subjective quality must not be falsely labelled objectively verified |

## 10. Required acceptance tests before implementation approval

The future implementation batch must prove all of the following with real, non-placeholder tests:

1. Every factual lesson claim has a stable claim ID and exact lesson span; no claim is silently dropped during lesson editing.
2. Evidence links preserve exact document/chunk version, source locator, tenant and subject association.
3. Source integrity, rights, reviewer identity, factual verification and freshness cannot promote one another implicitly.
4. An unauthorized reviewer cannot approve, reject, withdraw or supersede a source/claim, including through direct store methods.
5. A hash-valid but false/irrelevant source cannot automatically mark a claim verified.
6. A lexical-overlap match with contradictory negation, wrong units, wrong population, stale edition or different jurisdiction remains unsupported/disputed.
7. Same-implementation replay and same-model self-critique are classified E, not independent verification.
8. Shared dependencies/data are recorded so correlated oracles do not satisfy two-independent-check policies.
9. Numerical tolerances are explicit, unit-aware, reproducible and tested at boundary/ill-conditioned inputs.
10. Missing oracle, timeout, stale reference, storage outage and oracle disagreement fail closed according to risk tier.
11. Claim citations survive API serialization, lesson generation, board/voice segmentation, editing, persistence and learner-visible rendering.
12. Retraction or source-version change marks dependent claims for re-evaluation without deleting historical audit records.
13. All 25 subjects have at least one policy-profile test; this does not imply every capability is verified.
14. R3 claims cannot be released solely through model generation or an unqualified user-entered reviewer name.
15. Tests use independent expected values/reference artifacts; no expected output is generated by the implementation under test.

## 11. Open decisions and implementation gates

| Decision | Current status | Evidence required before approval |
|---|---|---|
| Claim granularity: sentence vs atomic proposition | OPEN | Real lesson samples in Bangla/English, tables, equations, diagrams and voice segments |
| Event-store implementation | OPEN | Compare append-only Postgres events vs immutable object/audit store; retention and query cost |
| Reviewer identity/role source | OPEN | Supabase Auth identity, server-side role membership, audit and revocation design |
| Oracle registry persistence | OPEN | Schema, ownership, code/reference digests, review workflow and lifecycle |
| Subject policy ownership | OPEN | 25 subject owners/reviewers and change-control process |
| Claim-to-step citation UI | OPEN | Accessible compact citations, board/voice synchronization and learner correction |
| Verification SLA/freshness intervals | OPEN | Per-claim source type and risk-specific review intervals |
| Automatic semantic entailment | NOT APPROVED | Benchmark precision/recall, multilingual adversarial evaluation and human override controls |
| Single confidence score | REJECTED | Preserve multidimensional evidence and explicit uncertainty |

**No implementation is authorized by this document.** The next architecture batch should turn this state machine and registry into a storage-neutral relational/event schema and transition authorization matrix, then run a source-level collision/compatibility audit against the existing curriculum evidence registry (documents 147–152) before any migration or code change.

## 12. References

- W3C, [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/).
- NIST CSRC, [Independent Verification & Validation](https://csrc.nist.gov/glossary/term/independent_verification_and_validation/).
- NIST, [Recommended Minimum Standards for Vendor or Developer Verification](https://www.nist.gov/itl/executive-order-14028-improving-nations-cybersecurity/software-supply-chain-security-guidance-2).
- GRADE Working Group, [Overview of the GRADE approach](https://book.gradepro.org/guideline/overview-of-the-grade-approach).
- CDC, [ACIP GRADE Handbook — certainty criteria](https://www.cdc.gov/acip-grade-handbook/hcp/chapter-7-grade-criteria-determining-certainty-of-evidence/).
- NASA/JPL, [Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) and [Horizons System Manual](https://ssd.jpl.nasa.gov/horizons/manual.html).

---
**Batch 169 conclusion:** MindLoom must verify claims in scope, through explicit methods and independently described oracles, while preserving provenance and uncertainty. A citation, approved document, matching text, passing schema or self-check is not a verified fact.
