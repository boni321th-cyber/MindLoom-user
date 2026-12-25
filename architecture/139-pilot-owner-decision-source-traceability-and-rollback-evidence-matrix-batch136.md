# 139 — Pilot Owner-Decision-to-Source Traceability & Rollback Evidence Matrix (Batch 136)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 136 — Decision/source/evidence traceability audit  
**Document ID:** MINDLOOM-PILOT-DECISION-TRACEABILITY-139  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — traceability and rollback design only  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 40, 46, 72, 87, 125–138  
**Scope:** map each mandatory Physics/ICT/CCM owner decision to its current source state, authoritative enforcement point, required independent evidence, implementation artifact and rollback trigger.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

The decision package in document 138 is now traceable to current source and proposed implementation boundaries.

**Key result:** the current code has only a small portion of the required enforcement path. The source does not yet implement the canonical numeric evidence chain, strict typed capability schemas, static output adapters, independent oracles, large-result delivery or controlled per-capability schema rollout.

The most important current-state gaps are:

- QuestionRouter verifies that model-proposed numbers appear somewhere in the question, but does not prove that each token is assigned to the correct physical field/unit.
- The Physics handler accepts numeric strings through `float(value)`; it has no D01 magnitude/exponent envelope.
- No production exact-rational unit normalizer is present in the audited path.
- The current Physics output validator repeats the handler's float formulas; it is not an independent oracle.
- The current ICT output validator repeats the production conversion primitives.
- The base-conversion result can be dropped by the 6,000-character teacher-context cap and can fail JSON serialization due to the CPython 4,300-digit guard.
- Explicit subject selection overrides direct capability proposals.
- No exact dependency lock, complete target-image evidence, resource profiles or production admission exist.

This matrix is a source-to-evidence map, not an implementation approval.

---

## 1. Traceability status vocabulary

| Status | Meaning |
|---|---|
| PRESENT | Current source implements the required behavior and a matching test/evidence exists |
| PARTIAL | Some related behavior exists, but the full decision requirement is not satisfied |
| ABSENT | No source enforcement point was found in the audited main snapshot |
| PROPOSED | Architecture documents define a candidate; runtime implementation is absent |
| OPEN | Owner choice or evidence remains unresolved |
| NOT_APPLICABLE_FIRST_SLICE | Explicitly excluded from the first approved scope; must not be advertised |
| BLOCKED | A dependent decision/evidence gate prevents safe enforcement |

A test reference is not automatically PRESENT. A second code path is not automatically an independent oracle. A schema declaration is not proof that the actual route uses it.

---

## 2. Physics domain decisions — source and evidence traceability

| Decision | Current source state | Authoritative enforcement point | Required evidence before release | Rollback/stop trigger |
|---|---|---|---|---|
| D01 magnitude/exponent | ABSENT; handler only checks finite values and t>=0 | Numeric preflight before float adapter; Pydantic structural model; D01 profile registry | exact token length/exponent, rational bit growth, float representability, operation DAG, near-boundary fixtures, target CPU/RSS/output profile | Any out-of-profile input reaches handler; overflow/underflow; budget breach → disable capability |
| D02 numeric types | PARTIAL; handler rejects bool but `float(value)` accepts numeric strings | Strict parser + Pydantic model at authoritative subject boundary | JSON integer/decimal accepted; bool/string/null/NaN/Infinity rejected; JSON Schema/Pydantic/runtime parity | Coercion or mode-dependent acceptance → remain SHADOW |
| D03 exact decimal intent | ABSENT in current execution path; no canonical QuantityEvidence receipt is wired into this handler | Server numeric lexer → QuantityEvidence → exact rational normalizer → checked float bridge | preserve raw lexeme, precision metadata, exact rational SI value, conversion receipt; compare exact source against handler float | Exact source is lost or float underflow/rounding exceeds policy → block |
| D04 unit registry | ABSENT in current Physics handler; candidate factors only documented | Static exact-rational unit registry and normalizer | reviewed unit IDs/factors, alias tests, compound-unit ambiguity tests, dimension checks | Unknown/ambiguous unit silently normalized → block and clarify |
| D05 sign/axis semantics | ABSENT; handler accepts signed u/a without interpreting direction | Semantic resolver and FieldAssignment before Pydantic input | signed-axis fixtures, direction-ambiguous cases, deceleration vs negative acceleration corpus | LLM or handler infers sign without source/semantic evidence → block |
| D09 signed zero | PARTIAL; Python float can retain -0.0, but source sign and underflow are not distinguished | Numeric lexer/evidence + float conversion adapter | explicit -0, -0.0, nonzero-underflow, display normalization fixtures | Nonzero token becomes 0.0 and is accepted as zero → block |
| D10 oracle cadence | PROPOSED; tests exist but no independent per-run oracle | Offline CI oracle always; optional runtime oracle only after measurement | oracle runtime/latency cost, deterministic corpus and reproducible expected values | Oracle unavailable or version mismatch → no verified claim |
| D11 provisional display | PARTIAL; output validator has release decisions, but final policy is not owner-approved | OutputValidator + LearnerReleaseEnvelope + frontend status projection | UI disclosure, failure/provisional status tests, no success claim on blocked result | Provisional output shown as verified → kill switch |
| D15 equation coverage | PRESENT only for current forward kernel; owner scope remains OPEN | CapabilitySpec/model and Physics adapter | exact (u,a,t) forward fixtures; explicitly reject unsupported combinations; future matrix separately verified | Any-three solver claim without all branch evidence → withdraw claim |
| D16 root selection | NOT_APPLICABLE_FIRST_SLICE if D15-C approved | Future quadratic solver branch policy | two-root, no-root, one-root, boundary, ambiguity and learner-constraint corpus | Arbitrary root selected by LLM or first-root default → disable branch |
| D17 piecewise motion | NOT_APPLICABLE_FIRST_SLICE | Future bounded segment composer | continuity, event composition, cumulative resource limits and independent trajectory oracle | Segments merged into false constant acceleration → disable capability |
| D18 source token binding | ABSENT/PARTIAL; current router checks number occurrence, not field assignment | Server lexer + token-ID FieldAssignment verifier before model validation | source-span integrity, token-to-field binding, unit/dimension evidence, duplicate token assignment tests | Any payload value not grounded to exact source evidence → no handler call |
| D19 locale grammar | PARTIAL; router maps Bengali digits for numeric grounding but no full grouping/mixed-script policy | Versioned Bangla/English numeric lexer | Bengali/Latin digits, mixed scripts, comma grouping, decimal separator, exponent and Unicode sign corpus | Ambiguous locale token accepted silently → clarification |
| D20 bilingual lexicon | ABSENT in execution path; architecture catalogue only | Reviewed bilingual Physics semantic lexicon | Bangla/English synonyms, vector/scalar distinctions, unit aliases and negative-acceleration semantics | Unreviewed alias changes field/sign meaning → reject |
| D21 semantic coercion | ABSENT; handler float coercion and model proposal are permissive | Server-owned semantic rule registry + strict model | no implicit speed→velocity, distance→displacement or deceleration magnitude→signed acceleration coercion | Unapproved semantic transformation → block |
| D22 oracle threshold | PARTIAL; internal recomputation exists but is common-mode | Independent exact Fraction/Decimal oracle plus invariants and source/unit checks | exact expected vectors, metamorphic tests, oracle independence review, tolerance policy | Shared primitive/algorithm mistaken for independent oracle → downgrade status |
| D23 precision/uncertainty | ABSENT in current handler/output; D23 OPEN | QuantityEvidence precision metadata + measurement uncertainty model + presentation policy | exact nominal value, lexical significant figures, uncertainty type, propagation and display rounding corpus | LLM invents uncertainty or rounds before verification → block display |
| D24 constant-acceleration validity | PARTIAL; handler labels assumption but does not verify it | Domain validity gate before capability execution | explicit or approved curriculum assumption, non-constant acceleration clarification cases | Lesson implies model applies without assumption evidence → conditional explanation/clarify |
| D25 frame/regime | ABSENT in current handler | Physical-model validity gate | fixed-axis, inertial frame, low-speed/classical regime and relative-motion ambiguity fixtures | Unsupported frame/regime silently assumed → clarify |
| D26 curriculum provenance | Separate governance path; not required for general physics calculation | Source registry + human page-image review + claim release gate | official edition/hash/page, human reviewer, rights status and exact curriculum claim | Unverified OCR/secondary source represented as official curriculum fact → block curriculum claim |

### 2.1 Current source references

- `src/engines/question_router.py`: LLM proposal and numeric occurrence grounding; no full token-to-field evidence receipt.
- `src/engines/physics_engine.py`: float conversion, finite check, t>=0 and forward formula.
- `src/engines/output_validator.py`: second float calculation path; records checks but does not establish an independent exact oracle.
- `src/engines/demand_driven_subject_engine.py`: required-key check only; no Pydantic model or unknown-field enforcement.
- `src/engines/global_core.py`: subject dispatch; no typed input model in the current declaration.
- `src/ai_engine.py::format_engine_context`: bounded lesson-context projection.
- Canonical numeric evidence: documents 40, 46, 72 and 87.

---

## 3. ICT base-conversion decisions — source and evidence traceability

| Decision | Current source state | Authoritative enforcement point | Required evidence before release | Rollback/stop trigger |
|---|---|---|---|---|
| ICT-01 grammar | PARTIAL; source regex supports unsigned base-specific digits; surrounding whitespace stripped | Pydantic string model + one versioned pre-normalizer | ASCII whitespace, internal whitespace, sign, prefix, separator, case and empty-string corpus | Schema/handler trim mismatch → disable v2 |
| ICT-02 radix types | PARTIAL; handler parses stringified bases via int() | Strict integer enum model | 2/8/10/16 only; bool and string rejected; JSON Schema/Pydantic parity | String/bool radix accepted after ENFORCE → kill switch |
| ICT-03 maximum input | PARTIAL; current max 4,096 characters | Input model with base-dependent bounds and output-budget check | exact maximum per source radix, output length, Python integer conversion and target response profile | Decimal output exceeds safe conversion or response budget → reject before handler |
| ICT-04 decimal representation | Legacy `decimal:int`; v2 `decimal_text:str` proposed | Static output adapter and output model | exact equality, canonical decimal grammar, no float conversion, compatibility fixtures | v1/v2 mismatch → keep v1 |
| ICT-05 CPython decimal conversion | BLOCKED; `str(decimal)` fails at 4,933 digits under 4,300 default | Bounded decimal encoder or lower input ceiling | max-case test on exact Python 3.12 image, CPU/RSS/time/output bytes | Any use of global digit-limit disable or conversion error → stop |
| ICT-06 learner presentation | ABSENT for full capability result; app renders lesson steps only | Separate result renderer/artifact response | preview/full-state, copy/pagination, API response, accessibility and output completeness tests | Successful calculation not delivered to learner → no success claim |
| ICT-07 context truncation | PARTIAL; formatter returns empty string when JSON >6,000 chars | Teacher-context projection | bounded summary, explicit omission reason, no full long result in LLM prompt | Silent empty context while result marked successful → block release |
| ICT-08 output v1→v2 | BLOCKED; output validator expects `decimal:int` | Versioned adapter + consumer migration | full consumer inventory, shadow parity, rollback bundle | Any stale consumer expects old key after enforcement → rollback |
| ICT-09 independent oracle | PARTIAL; validator repeats int(value,base)+divmod | Independent digit accumulator and target encoder | all 16 radix pairs, invalid input, round-trip and max-case fixtures | Oracle shares production conversion primitive → no oracle pass |

### 3.1 Current source references

- `src/engines/ict_engine.py::_convert`: string coercion, 4,096-character limit, base-specific regex, Python arbitrary-precision int and repeated divmod.
- `src/engines/output_validator.py`: repeats the production conversion primitives and expects `decimal`.
- `src/ai_engine.py::format_engine_context`: JSON serializes complete result, maximum 6,000 characters, otherwise returns empty context.
- `api/index.py`: returns `engine_execution` beside lesson.
- `app/page.tsx`: frontend Lesson type does not model capability result and renders lesson steps only.
- Python 3.12 docs: default 4,300-digit integer→decimal-string conversion limit.

---

## 4. Architecture decision traceability

| CCM decision | Source/implementation owner | Required acceptance evidence | Rollback trigger |
|---|---|---|---|
| CCM-D39 exact dependency lock | `requirements.in`, generated `requirements.txt`, Render/CI build | clean Python 3.12 install, exact Pydantic/FastAPI/Starlette versions, hash verification | dependency drift or incompatible model behavior |
| CCM-D55/D60 explicit subject policy | `api/index.py::_create_lesson`, QuestionRouter, TaskPlanner | general, same-subject, cross-subject and explicit-subject route matrix | wrong subject capability executes |
| CCM-D61 kinematics output v1 | Physics output model + static adapter + OutputValidator | exact formula/assumption IDs, null-at-zero, finite outputs and oracle | unknown formula text or output mismatch |
| CCM-D62 ICT output v2 | ICT output model + decimal adapter + consumers | v1/v2 exact parity and all consumers migrated | stale consumer or decimal precision loss |
| CCM-D63 output ceilings | ICT input/output models and API response | 4,933/16,384 exact-boundary proof and Python 3.12 serialization | output size/serialization failure |
| CCM-D64 D01 dependency | Physics profile + numeric adapter | approved D01 + target-runtime evidence | unbounded input accepted |
| CCM-D72 JCS library | CapabilityCatalog and client digest implementation | seven golden vectors + adversarial Unicode/number vectors across Python/TS | digest mismatch |
| CCM-D82 telemetry retention | structured log policy / privacy review | access, retention, redaction and data-minimization review | raw learner data/secrets captured |
| CCM-D83 shadow threshold | shadow validator and dashboard | approved false-reject threshold/sample size and confidence | drift/false-reject threshold exceeded |
| CCM-D84 canary | rollout config | cohort, duration, stop conditions and rollback | SLO or correctness regression |
| CCM-D86 legacy expiry | per-capability lifecycle config | expiry date and removal criteria | legacy bypass persists beyond approval |
| CCM-D87 in-flight kill switch | worker/process boundary | cancellation and termination proof | in-flight work cannot be stopped |
| CCM-D88 ICT migration window | output schema and consumer release bundle | v1 consumer inventory and compatibility window | v1/v2 disagreement |
| CCM-D89 approval record | architecture decision register / PR description | owner, date, exact scope, evidence and rollback target | approval cannot be audited |

---

## 5. One authoritative enforcement point per stage

To avoid duplicate validation registries and inconsistent behavior, assign one authoritative owner per concern:

| Stage | Authoritative owner | Must not be duplicated in |
|---|---|---|
| Raw request bytes/strict JSON | ASGI strict transport boundary | Pydantic field validators |
| Original learner numeric tokens | server numeric lexer | LLM-generated numeric values |
| Physical field assignment | QuantityEvidence verifier | QuestionRouter string-presence heuristic |
| Unit conversion | exact-rational unit normalizer | individual subject handlers |
| Typed capability input | Pydantic model referenced by CapabilitySpec | static QuestionRouter field lists |
| Handler binding | static code-owned adapter registry | manifest-supplied import strings |
| Numeric v1 compatibility | checked exact→float adapter | handler-local ad hoc coercion |
| Capability computation | subject handler | output validator |
| Output shape | Pydantic output model + approved adapter | generic `dict[str, Any]` |
| Domain correctness | independent oracle profile | same handler formula duplicated |
| Release decision | existing LearnerReleaseEnvelope | generic `ok:true` |
| Teacher projection | bounded `format_engine_context` adapter | raw capability output serialization |
| Learner result presentation | versioned frontend/API result contract | LLM prose claiming full output |
| Immutable manifest/digests | CapabilityCatalog generation | hand-maintained JSON registry |
| Mutable readiness | per-run admission receipt | immutable manifest |

---

## 6. Evidence artifact requirements

Every passing decision must point to a versioned evidence record containing:

- decision_id;
- capability_id and contract version;
- source commit SHA;
- input/output schema digest;
- handler/adapter digest;
- rule IDs and versions;
- fixture corpus version/hash;
- oracle implementation/version/hash;
- dependency lock digest;
- Python/OS/image digest;
- environment and resource limits;
- test/benchmark run ID;
- pass/fail result;
- reviewer and review date;
- known limitations;
- rollback trigger and rollback target.

Do not use a generic “tests passed” statement without identifying the corpus and environment.

Do not store raw learner questions, exact values or payloads in ordinary telemetry. Use synthetic fixtures and source digests for the evidence corpus.

---

## 7. Implementation PR traceability

| PR | Required decisions | Required source changes | Exit evidence |
|---|---|---|---|
| PR-0 — decision freeze | D01–D26 subset + ICT-01–09 + CCM rollout decisions | docs only | all mandatory decisions approved/deferred; scope frozen |
| PR-1 — typed models | D02, D03 boundary, D04, D09, D19–D21, CCM-D61/62 | Pydantic models, CapabilitySpec metadata, static adapters | strict schema parity and no-handler-on-invalid |
| PR-2 — output/oracle | D10, D11, D22, D23, CCM-D61–63 | output adapters, OutputValidator, independent oracle | exact expected outputs and release-state parity |
| PR-3 — route/CCM | D18, D26 where relevant, CCM-D55/60, D72 | catalog, router, planner, GlobalCore, orchestrator | route ownership and digest parity |
| PR-4 — teacher/UI | D11, D23, ICT-06/07, CCM-D54/58 | context formatter, API response, frontend result surface | learner receives complete/explicitly previewed result |
| PR-5 — lock/rollout | D10, D22, CCM-D39, D82–89 | exact lock, CI, shadow/canary/rollback config | target-image correctness/resource and rollout proof |

A PR cannot silently absorb decisions from another row. Any scope expansion requires a new decision record.

---

## 8. Immediate research priorities

1. Correct the canonical decision register/index so all references consistently say 4,933 decimal digits (not 4,934).
2. Confirm whether the current 4,096-character ICT maximum is retained with a bounded decimal encoder or reduced.
3. Design the exact source-token → QuantityEvidence → Pydantic → checked float bridge, including nonzero-underflow and overflow behavior.
4. Map the approved unit registry to exact rule IDs and field dimensions.
5. Build the independent oracle implementation plan for both pilots; do not count existing output-validator recomputation as independent.
6. Complete the teacher-context/result-presentation contract for long output.
7. Freeze PR-0 decision status before any runtime implementation.

---

## 9. Exit state

| Area | Status |
|---|---|
| D01–D26 source mapping | FIRST-PASS COMPLETE |
| ICT-01–09 source mapping | FIRST-PASS COMPLETE |
| CCM decision mapping | FIRST-PASS COMPLETE |
| Authoritative enforcement owners | PROPOSED |
| Evidence artifact schema | SPECIFIED |
| Rollback triggers | SPECIFIED |
| Source implementation coverage | PARTIAL / ABSENT across major decisions |
| Independent oracle implementations | NOT BUILT |
| Target resource profiles | UNMEASURED |
| Owner decisions | NONE RECORDED |
| PR-0 exit | BLOCKED |
| Implementation approval | NOT GRANTED |
| Production admission | NONE |

**Final status:** IN_RESEARCH / DRAFT. This traceability audit closes the mapping from owner decisions to source enforcement, evidence and rollback. It does not approve the decisions or authorize implementation. No code, tests, dependencies, database, merge or deployment changed.

---

## 10. References

- [40 — Canonical Linear Kinematics Contract Baseline](40-linear-kinematics-canonical-contract-baseline.md)
- [46 — Linear Kinematics Domain Decision Register](46-linear-kinematics-domain-decision-register.md)
- [72 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order](72-exact-unit-conversion-rational-factor-growth-and-canonicalization-order.md)
- [87 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding](87-decimal-precision-significant-figures-measurement-uncertainty-and-rounding.md)
- [136 — Two-Pilot Pydantic Source-Parity Audit](136-two-pilot-pydantic-source-parity-and-file-level-implementation-plan-batch133.md)
- [137 — Pilot Output Consumer Call-Graph & Staged PR Acceptance Plan](137-pilot-output-consumer-callgraph-and-staged-pr-acceptance-plan-batch134.md)
- [138 — Consolidated Pilot Owner Decision Brief & PR-0 Freeze Checklist](138-consolidated-pilot-owner-decision-brief-and-pr0-freeze-checklist-batch135.md)
- Python 3.12 integer string conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
- RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
