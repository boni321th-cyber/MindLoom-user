# D-01 Output Verification Receipt, Evidence Provenance and Display-Gate Contract — Batch 397

**Document ID:** MINDLOOM-ARCH-402  
**Research batch:** 397  
**Status:** IN_RESEARCH / DRAFT — verification/provenance/display design; no verifier or UI code created  
**Parent:** Documents 386–401  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

Output schema validation, semantic validation, deterministic recomputation, independent oracle verification, authoritative evidence provenance and learner display permission are different decisions.

Current OutputValidator receipts explicitly set independent_truth_verification=false for every branch. Some deterministic outputs are recomputed in a separate code path, but safe_arithmetic recomputes through the same SafeMathExecutor, symbolic_math only checks that a verification string exists, and graph_engine checks structure only. The current needs_review state still has display_allowed=true.

This batch defines:
- a versioned verification receipt;
- evidence provenance distinct from factual verification;
- A0–A3 assurance interpretation;
- independent-oracle requirements;
- display decisions that do not equate ok=true with verified truth;
- contract-family verification profiles for all 111 identities.

## 2. Verification layers

| Layer | Question answered | Does not prove |
|---|---|---|
| O0 Output schema | Is the handler result structurally valid for the declared output model? | numerical/factual correctness |
| O1 Semantic consistency | Are output fields internally consistent and compatible with input assumptions? | independent truth |
| O2 Deterministic recomputation | Does a separate calculation path reproduce selected values? | independence if code/library/conventions are shared |
| O3 Independent oracle | Does a genuinely independent implementation/reference agree within justified tolerance? | real-world input validity or all domain assumptions |
| O4 Authoritative evidence | Is the result supported by an attributable, current and relevant authoritative source? | truth if source is wrong/outdated or interpretation is disputed |
| O5 Qualified human review | Has an appropriately qualified reviewer examined the relevant evidence/assumptions? | universal certainty or replacement for professional judgment |

A result may pass O0 and fail O3. A retrieval record may pass provenance checks without proving the generated answer is correct.

## 3. Assurance levels

| Level | Meaning | Minimum evidence |
|---|---|---|
| A0 | bounded deterministic/structural check | schema + deterministic invariants; no independent truth claim |
| A1 | independent computational verification | separate oracle implementation, pinned version, fixtures, tolerance and edge cases |
| A2 | authoritative domain evidence | relevant authoritative source(s), provenance/hash/locator, freshness and scope check |
| A3 | elevated human/qualified review | qualified reviewer, review scope, rationale, date and release condition |

An identity may require more than one level. A0 does not become A1 merely because the same formula is run twice.

## 4. Verification receipt model

Each execution should emit an immutable receipt:

| Field | Purpose |
|---|---|
| receipt_id | opaque stable execution receipt ID |
| contract_id/version | exact identity and contract version |
| registry_snapshot_digest | pinned registry |
| runtime_build_fingerprint | exact code/dependency build |
| input_model_ref/schema_digest | validated input contract |
| input_digest_ref | privacy-reviewed keyed digest or redacted summary |
| output_model_ref/schema_digest | validated output contract |
| output_digest | digest of normalized, validated output |
| semantic_validator_ref/version | semantic validation result |
| output_validator_ref/version | output schema/structure result |
| oracle_ref/version | independent computation/reference if run |
| oracle_independence_class | same implementation, separate implementation, external reference, human |
| assurance_level | A0/A1/A2/A3 requirement and achieved level |
| verification_status | NOT_RUN, PASS, FAIL, INDETERMINATE, REVIEW_REQUIRED |
| comparison_method | exact, tolerance, interval, property or evidence match |
| tolerance | explicit numeric tolerance where applicable |
| assumptions | explicit assumptions and conventions |
| provenance_refs | source/citation/reference IDs and digests |
| reviewer_ref | pseudonymous approved reviewer reference if applicable |
| display_decision | DISPLAY_VERIFIED, DISPLAY_WITH_WARNING, DISPLAY_RETRIEVAL_ONLY, HUMAN_REVIEW, WITHHOLD |
| display_reason_codes | stable reason codes |
| timestamps | start/completion and evidence review timestamps |
| receipt_digest | canonical digest after D-06 approval |

Raw learner input/output is not stored in the receipt by default. Any input correlation uses a privacy-reviewed keyed digest, not a plain SHA-256 of low-entropy content.

## 5. Independence classification

| Class | Description | Can count as independent oracle? |
|---|---|---:|
| I0_SAME_HANDLER | handler calls itself or reuses same result | no |
| I1_SAME_IMPLEMENTATION | validator invokes same executor/library/algorithm | no |
| I2_SEPARATE_CODE_PATH | separate code in same application, same formula/conventions | limited cross-check only; not automatically A1 |
| I3_INDEPENDENT_IMPLEMENTATION | separately implemented algorithm with pinned provenance | yes, if reviewed |
| I4_EXTERNAL_REFERENCE | authoritative external reference/dataset or independently maintained library | yes, if applicable and versioned |
| I5_QUALIFIED_HUMAN | qualified reviewer and documented scope | A3 evidence |

Current examples:
- safe_arithmetic: I1_SAME_IMPLEMENTATION because OutputValidator calls SafeMathExecutor again.
- symbolic_math: no actual root recomputation; presence of a verification string is not an oracle.
- kinematics/projectile/work/market/elasticity/great-circle/base conversion: separate recomputation code exists, but same application and conventions; conservatively I2 cross-check, not A1 without independent review.
- graph_engine: structure only, no mathematical oracle.
- statistics: SciPy output plus source-reported version; an independent R/reference/hand fixture is still needed.
- Chemistry: RDKit/ChemPy/Cantera acceptance is not itself an independent authoritative chemistry verification.
- retrieval: passage hash and human approval prove integrity/review provenance, not factual truth of every sentence.

## 6. Evidence provenance record

Every authoritative evidence reference should carry:
- evidence_id;
- source_type;
- source_title;
- publisher/authority;
- source_uri or controlled locator;
- document_sha256/content_digest;
- edition/version;
- publication_date or effective_date if known;
- retrieval_timestamp;
- passage/page/section locator;
- reviewer_status;
- reviewer_ref;
- reviewed_at;
- source_scope and subject;
- exact claim(s) supported;
- freshness policy;
- superseded/withdrawn status.

Current SourceGroundedSubjectEngine output includes passage id/text, source metadata, content hash for in-memory passages, review status/reviewer/rationale/time, retrieval overlap/coverage or shared RAG method/rank, and citation passage/document hashes.

Gaps:
- shared RAG source shape may differ from in-memory source shape;
- retrieved passage text may be large;
- reviewer approval is not a factual truth guarantee;
- retrieval overlap score is not semantic entailment;
- coverage describes retrieval scope, not source authority;
- no universal source freshness/withdrawal policy is enforced.

## 7. Display decision contract

| Decision | Meaning | Display behavior |
|---|---|---|
| DISPLAY_VERIFIED | required verification levels passed | show result with source/method/assumption metadata |
| DISPLAY_WITH_WARNING | only approved lower assurance level passed | show clearly labelled calculated/approximate/unverified result |
| DISPLAY_RETRIEVAL_ONLY | source passages available, but answer correctness not established | show passages/citations, not unsupported generated factual synthesis |
| HUMAN_REVIEW | qualified review required before release | withhold final result; show safe review-required status |
| WITHHOLD | validation/verification/security/policy failure | do not display result |

Display permission must be derived from the decision, not independently set by handler ok.

Special statuses:
- handler ok=true is not display authorization.
- OutputValidator needs_review currently sets display_allowed=true; V1 must explicitly decide whether this is DISPLAY_WITH_WARNING or HUMAN_REVIEW.
- domain_query status=no_approved_evidence maps to DISPLAY_RETRIEVAL_ONLY or WITHHOLD, never DISPLAY_VERIFIED.
- domain_query status=evidence_found still requires claim-level evidence alignment before generated factual claims are labelled verified.
- python_static_analysis valid_syntax=false with ok=true means the analyzer successfully reported invalid syntax; it does not mean the learner program is valid or safe.
- truncated/preview output cannot be DISPLAY_VERIFIED as a complete result unless the displayed claim is proven independent of omitted data.

## 8. Contract-family verification profile

### 8.1 Inherited base — 50 identities

Both domain_query and knowledge_search across 25 subjects require:
- passage integrity/hash;
- reviewer provenance;
- source locator and subject scope;
- claim-level evidence alignment for generated answers.

Display policy: DISPLAY_RETRIEVAL_ONLY until answer synthesis has its own evidence verification. No approved evidence means no factual answer.

### 8.2 Direct custom — 27 identities

| Subject/capability | Minimum verification target | Important display limitation |
|---|---|---|
| astronomy.kepler_orbital_period | A1 independent orbital-period formula/constants | disclose AU/solar-mass assumptions |
| bangla.text_profile | A0 deterministic lexical counts | not language proficiency scoring |
| biology.dna_sequence_analysis | A1 independent sequence/count/complement/GC fixtures | not diagnosis or biological interpretation |
| chemistry.molecule_analysis | A1 structure/formula/molar-mass fixtures plus chemistry reference for formula conventions | RDKit parse is not authoritative chemical truth |
| chemistry.reaction_balance | A1 atom/charge conservation with independent solver/hand fixtures | ChemPy/SymPy backend provenance required |
| chemistry.chemical_equilibrium | A2 mechanism/source review and solver validation | remains BLOCKED until mechanism/species/resource limits approved |
| economics.market_equilibrium | A1 independent algebraic calculation | assumptions and units visible |
| economics.price_elasticity | A1 midpoint/arc formula fixtures | interpretation depends on market context |
| electronics.ohms_law | A1 independent equation recomputation | all-key/two-non-null contract and sign conventions |
| english.text_profile | A0 deterministic counts; model provenance if spaCy | not writing proficiency/meaning evaluation |
| geography.great_circle_distance | A1 independent spherical distance/bearing fixtures | spherical Earth, not ellipsoidal geodesic |
| geography.spherical_polygon_area | A1 independent spherical polygon/antimeridian fixtures | coordinate ordering and spherical approximation |
| ict.base_conversion | A1 independent integer conversion oracle | exact base/digit policy |
| ict.truth_table | A1 independent truth table enumeration | operator/arity disclosed |
| ict.boolean_expression_truth_table | A1 independent parser/evaluator fixtures | grammar subset only |
| mathematics.linear_equation | A1 independent root substitution/known polynomial fixtures | verification string alone is insufficient |
| music.midi_pitch_frequency | A1 independent MIDI frequency formula | A440 tuning convention disclosed |
| physics.projectile_motion | A1 independent kinematics formula and boundary fixtures | ideal projectile assumptions |
| physics.linear_kinematics | A1 independent equation fixtures | constant acceleration assumption |
| physics.work_and_energy | A1 independent work/kinetic-energy formulas | force/displacement angle convention |
| statistics.descriptive_statistics | A1 independent quartile/variance/modes fixtures | interpolation and sample/population conventions |
| statistics.frequency_table | A1 independent count/order fixtures | exact float equality and output cap |
| statistics.pearson_correlation | A1 independent correlation/covariance fixtures | correlation does not imply causation |
| statistics.probability_distribution | A1 pinned SciPy plus independent R/hand reference where available | family/operation/parameter/version recorded |
| statistics.hypothesis_test | A1 pinned SciPy plus independent reference; A2 assumptions review where needed | assumptions/multiple testing not established by handler |
| statistics.one_sample_t_test | A1 independent t/CI/effect-size fixtures | sampling assumptions and practical significance disclosed |
| computer_science.python_static_analysis | A0 syntax/structure consistency; A2 security review only for narrowly stated findings | never security certification or code execution |

### 8.3 Shared custom — 31 identities

| Subject group | Capabilities | Minimum verification/display policy |
|---|---|---|
| accounting_finance | financial_ratios, straight_line_depreciation, cash_conversion_cycle | A1 formula fixtures; unspecified currency/aligned-period assumptions; educational only |
| arts_design | color_contrast, hsl_color_harmony, palette_contrast_audit | A1 WCAG/reference formula fixtures; state standard/threshold/color-space |
| business_management | break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover | A1 arithmetic/financial formula fixtures; currency/period/discount assumptions; no financial advice |
| engineering | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion | A1 independent mechanics formulas; A2 qualified review before safety-critical use |
| health_sports_science | session_training_load, weekly_training_load_summary | A1 calculation fixtures; descriptive arbitrary units only; no diagnosis/injury prediction |
| history | chronology_audit, timeline_interval_analysis | A0 date/order structure; A2 authoritative sources for historical claims |
| law | legal_citation_completeness, irac_structure_check | A0 structural checks; A2/A3 legal authority/qualified review for legal claims; not legal advice |
| philosophy_ethics | argument_structure, propositional_truth_table, propositional_argument_validity | A1 truth-table/counterexample oracle; prose structure is not proof of soundness |
| political_science | dhondt_seat_allocation, largest_remainder_allocation, voter_turnout | A1 exact integer algorithm; A2 official election data for factual use |
| psychology | likert_scale_score, cronbach_alpha, z_score_standardization | A1 scoring/statistical fixtures; no diagnosis or clinical interpretation |
| sociology_anthropology | categorical_crosstab, shannon_diversity, gini_coefficient | A1 calculation fixtures; A2 source/sampling validity for population claims |

### 8.4 Global tools — 3 identities

| Tool | Current verification state | Required display policy |
|---|---|---|
| safe_arithmetic | same SafeMathExecutor recomputation; I1, not independent | DISPLAY_WITH_WARNING after schema/semantic checks; no independent-oracle claim |
| symbolic_math | solver reports substitution verification; validator only checks string/shape | HUMAN_REVIEW or WITHHOLD until roots independently substituted |
| graph_engine | graph structure check only; parser/evaluator eval/exec blocker | WITHHOLD until security and mathematical verification gates pass |

## 9. Verification state machine

| State | Meaning |
|---|---|
| NOT_RUN | verification has not run |
| RUNNING | required checks executing under budget |
| PASS | all required verification levels passed |
| FAIL | oracle/evidence comparison failed |
| INDETERMINATE | reference unavailable or comparison inconclusive |
| REVIEW_REQUIRED | human/qualified review required |
| REVOKED | evidence/contract/reviewer approval revoked |

A failed verification cannot become PASS through retries until a different result appears. A new run requires a new receipt and an identified cause.

## 10. Receipt binding and integrity

The receipt binds:
- input/output model and schema digests;
- contract identity/version;
- registry snapshot digest;
- runtime build fingerprint;
- handler source hash;
- semantic validator result;
- output schema result;
- oracle/reference version;
- evidence source hashes/locators;
- comparison tolerance and assumptions;
- display decision.

If any bound digest changes, the receipt is not valid for the new artifact. Do not reuse verification for a different output, model version, contract version or runtime build.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| VER397-01 | BLOCKER | current validator marks independent_truth_verification=false for all paths |
| VER397-02 | HIGH | same-implementation recomputation is not an independent oracle |
| VER397-03 | HIGH | symbolic_math verification string is not independently checked |
| VER397-04 | HIGH | needs_review currently has display_allowed=true without a separate policy contract |
| VER397-05 | HIGH | no_approved_evidence returns ok=true and needs a retrieval-only display state |
| VER397-06 | HIGH | retrieval provenance does not prove generated answer entailment |
| VER397-07 | HIGH | evidence freshness/withdrawal and claim-to-source mapping are not universal |
| VER397-08 | HIGH | no immutable receipt binds input/output/schema/source/registry/build digests |
| VER397-09 | HIGH | professional-domain shared calculators need explicit non-advice/review display policies |
| VER397-10 | MEDIUM | deterministic recomputation checks lack pinned oracle/tolerance metadata |

## 12. Acceptance gates

- [ ] Every 111 identities has a verification policy and display policy.
- [ ] Every receipt binds input/output/schema/source/registry/build digests.
- [ ] Same-implementation checks are never labelled independent oracle.
- [ ] A1 requires separately reviewed implementation/reference and pinned version.
- [ ] A2 requires attributable authoritative evidence and freshness/scope.
- [ ] A3 requires qualified reviewer scope and decision.
- [ ] no_approved_evidence cannot be displayed as a factual answer.
- [ ] needs_review display behavior is explicit per contract.
- [ ] Failed/indeterminate verification follows the display policy.
- [ ] Truncated output cannot be labelled complete/verified.
- [ ] Evidence integrity and factual correctness are separate claims.
- [ ] All receipts are immutable and source/model/version bound.

## 13. Status and next batch

D-01 remains PENDING. Verification receipts, provenance fields, independence classes, A0–A3 requirements and display decisions are specified across all 111 identities. Current OutputValidator does not establish independent truth verification; the new policy must not overstate its checks.

**Next Batch 398 — D-01 End-to-End Contract Enforcement Placement, Request/Response Sequence and Bypass Analysis.**

- Map exact validation/verification gates to FastAPI, QuestionRouter, TaskPlanner, ExecutionOrchestrator, GlobalCore, EngineRegistry and UI.
- Identify every direct handler execution path and bypass.
- Define where typed input/output validation must run and which layer is authoritative.
- Define safe no-capability and fallback behavior without bypassing blocked contracts.
- Documentation-only; no middleware, models or runtime changes created.
