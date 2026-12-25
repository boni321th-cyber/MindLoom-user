# 138 — Consolidated Pilot Owner Decision Brief & PR-0 Contract Freeze Checklist (Batch 135)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 135 — Consolidated owner decisions and pre-implementation freeze  
**Document ID:** MINDLOOM-PILOT-OWNER-DECISION-BRIEF-138  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — decision package only; no owner approvals recorded  
**Parents:** 40, 46, 69, 72, 87, 128–137  
**Scope:** consolidate the domain, numeric, schema, route, output and rollout decisions required before implementing the two pilot contracts; reconcile exact decimal evidence with the existing float handler; define the PR-0 exit gate.  
**Change type:** Documentation only. No code, tests, dependencies, lockfiles, database, merge or deployment changed.

---

## 0. Executive decision

The two-pilot implementation must remain blocked until the project owner and relevant subject-matter reviewers explicitly approve a coherent contract.

The decision set is not one yes/no question. It contains four distinct layers:

1. **Physics domain contract:** which kinematics inputs are supported, what their numeric/unit/sign meaning is, and what physical assumptions are allowed.
2. **Numeric evidence contract:** how original Bangla/English numeric tokens, exact decimal values, unit conversions, precision and uncertainty survive normalization.
3. **Capability schema/output contract:** exact Pydantic input/output models, adapter behavior, decimal-string representation and learner-visible result semantics.
4. **Operational release contract:** exact dependency lock, independent oracles, resource/serialization limits, route reachability, rollout, rollback and canary approval.

A decision in one layer does not approve another. In particular:
- approving a Pydantic model does not approve physical input bounds;
- approving a numeric formula does not prove an independent oracle exists;
- approving an output schema does not prove the learner can see the complete result;
- a successful CI test does not prove target-image resource readiness;
- a merge approval does not imply deployment approval.

**Current result:** PR-0 is not ready to exit. No owner decision is recorded as APPROVED in the source decision register.

---

## 1. Canonical-source reconciliation — no competing numeric representations

### 1.1 Canonical evidence pipeline

The correct numeric path is:

```text
Original learner question
  ↓
Server-owned Unicode/numeric lexer
  ├─ raw_number_text
  ├─ raw_unit_text
  ├─ exact source spans
  └─ lexical precision metadata
  ↓
LLM may propose token IDs / semantic roles only
  ↓
Server verifies spans, dimensions, units, semantic preconditions
  ↓
QuantityEvidence
  ├─ exact canonical_value_text
  ├─ exact rational SI value
  ├─ unit_id + conversion_rule_id
  ├─ semantic_rule_id
  └─ grounding_state
  ↓
Strict Pydantic capability input model
  ↓
Versioned numeric adapter
  ├─ exact source value retained in evidence
  ├─ D01 magnitude/exponent check
  ├─ float representability check for current v1 handler
  ├─ underflow/overflow rejection
  └─ normalized float payload only at legacy handler boundary
  ↓
Current float-only PhysicsEngine
  ↓
Output model + independent oracle + release policy
```

### 1.2 Exact value versus current handler float

Canonical documents 40 and 46 establish:
- raw numeric lexeme and lexical precision must be preserved;
- exact nominal value and exact unit conversion are maintained before float conversion;
- the current float-only handler must reject nonzero values that underflow to zero and values that overflow to infinity;
- a future exact-rational handler requires a separate capability/contract version and independent evidence.

Therefore:
- Pydantic does not replace QuantityEvidence;
- a Python float is not the source of truth for the learner's written number;
- the legacy handler's float input is a compatibility boundary only;
- do not label the current implementation exact-rational;
- do not discard exact canonical evidence after conversion.

This resolves the apparent conflict between the candidate JSON-number schema and D03's exact-decimal recommendation.

### 1.3 JSON Schema/Pydantic projection

For the current float-only v1 pilot:
- the generated JSON Schema may express finite numeric field shape and time minimum;
- a code-owned Pydantic validator must accept the exact intended numeric types and reject bool/string/null;
- raw lexeme capture occurs before Pydantic at the lexer/parser/evidence layer;
- non-finite JSON constants and duplicate keys are rejected by the strict transport parser;
- D01-approved magnitude/exponent checks happen before float conversion;
- semantic field binding and unit normalization are not Pydantic's responsibility.

No model may silently coerce a learner's numeric string into a physical value.

---

## 2. Physics decision register — exact owner questions

All IDs below are from the canonical domain register (document 46). The recommendations are proposals, not approvals.

| Decision | Exact owner choice required | Recommended direction | Blocking effect |
|---|---|---|---|
| D01 — magnitude/exponent | What field-specific numeric ranges, exponent, token digits, bit-growth and output budgets are valid for the selected solver? | Versioned profile; separate lexical, input, derived, intermediate and resource limits. Set no endpoint before D15 and target evidence. | No final schema/production admission |
| D02 — input types | Are normalized inputs JSON numeric values only? | Yes: JSON integer/decimal numbers; reject bool, strings, null, NaN/Infinity. Preserve raw token separately. | Strict model acceptance |
| D03 — decimal intent | Is exact original decimal/rational nominal value retained? | Yes; preserve source lexeme and exact canonical rational, then convert once only for legacy float handler. | Numeric evidence contract |
| D04 — units | Which source units/aliases are supported? | Small, reviewed exact-rational allowlist; canonical SI internally; ambiguous aliases ask for clarification. | Unit-normalizer release |
| D05 — sign axis | How is positive direction selected? | One-dimensional signed axis; only infer positive along initial motion when direction is established; otherwise clarify. | Signed input interpretation |
| D09 — signed zero | How are explicit -0 and underflow-to-zero distinguished? | Exact mathematical zero plus source-sign metadata; nonzero-to-zero float underflow is rejected. Display policy remains separate. | Numeric conversion |
| D10 — oracle cadence | Is oracle CI always required? Is a per-request oracle acceptable? | Independent CI corpus always; per-request reference only if measured latency/cost allows. | Verification profile |
| D11 — provisional display | May internally checked but not independently proven results be shown? | Only with explicit provisional disclosure and full schema/internal checks; never label verified. | Learner release policy |
| D15 — solver coverage | Fixed forward kernel, full any-three solver, or staged solver? | Staged: first stabilize (u,a,t)→(v,s), then unique branches, then quadratic branches after root evidence. | D01 depends on this |
| D16 — roots | How are multiple admissible roots selected? | Use explicit learner constraints; if more than one remains, show both and ask. | Future quadratic branches |
| D17 — piecewise motion | Is piecewise acceleration in first slice? | No; separate later bounded capability with continuity checks. | First-slice scope |
| D18 — source binding | Who assigns numeric tokens to u/a/t? | Server tokenizes first; model proposes token IDs/roles; server validates source spans, dimensions, units and semantics. | No verified natural-language calculation without it |
| D19 — locale | Which Bengali/Latin digits and grouping formats are allowed? | Controlled Bengali/Latin digit support; reject mixed-script tokens and ambiguous grouping. | Lexer release |
| D20 — bilingual lexicon | Which Bangla/English physics terms/aliases are accepted? | Reviewer-approved lexicon with scalar/vector and direction semantics. | Semantic parser |
| D21 — semantic coercion | Can semantic values be inferred/coerced? | No implicit coercion; only explicit, server-owned and evidenced semantic rules. | Payload grounding |
| D22 — oracle threshold | What independent evidence is required per result? | Separate exact implementation, algebraic invariants, source/unit checks and offline oracle corpus. | Verification/admission |
| D23 — precision/uncertainty | How are exact value, lexical precision, uncertainty and rounding treated? | Preserve exact nominal + lexical precision; uncertainty only if explicit or justified by reviewed convention. | Display/output policy |
| D24 — constant acceleration | When may constant acceleration be assumed? | Explicit or reviewed curriculum-profile assumption; otherwise ask or label conditional. | Model validity |
| D25 — frame/regime | Which reference frame, axis and physical regime? | One-dimensional fixed axis, reviewed inertial/ground frame and non-relativistic scope; clarify ambiguity. | Domain validity |
| D26 — curriculum evidence | What proves curriculum-specific claims? | Official PDF plus human page-image verification; OCR/secondary sources remain provisional. | Curriculum claims only |

### 2.1 Dependency order

The decision graph is not arbitrary:

1. **D15 before D01:** numeric endpoints depend on which variables can be direct inputs and which are derived.
2. **D19 before D18:** numeric tokenization must define locale/grouping before source-field binding.
3. **D20 and D04 before D18 completion:** unit aliases and semantic terms must be reviewed before binding source mentions.
4. **D03 + D09 + D23 together:** exact decimal, signed zero, precision and uncertainty cannot be designed independently.
5. **D24 + D25 before release:** the formula is valid only under the accepted motion/frame assumptions.
6. **D22 + D10 before independent-verification claims:** the oracle definition and execution cadence must be explicit.
7. **D26 only for curriculum-specific claims:** it does not block a general scientific explanation using independently verified physics, but it blocks claims that a statement is required/printed in a particular NCTB edition.

### 2.2 Recommended first-slice decision package

The recommended narrow first slice is:
- D15 option C (staged solver);
- current capability supports only (u,a,t)→(v,s);
- canonical SI inputs after approved deterministic unit normalization;
- one-dimensional constant acceleration under explicit/reviewed assumption;
- signed initial velocity and acceleration;
- nonnegative time;
- zero-time average velocity is null, not zero;
- exact source token/rational evidence retained;
- current float handler is used only after D01 representability checks;
- no piecewise motion, path distance, average speed or quadratic branch claims in this capability.

This is the recommended package for review, not an owner-approved contract.

---

## 3. ICT base-conversion decision register

These are capability-contract decisions, not Physics D01–D26 decisions.

| Decision | Exact owner choice required | Recommended direction | Blocking effect |
|---|---|---|---|
| ICT-01 input grammar | Are signs, prefixes, separators and whitespace accepted? | Non-negative digits only; fixed base-specific alphabet; one explicit surrounding-ASCII-whitespace rule; no internal whitespace or prefixes unless versioned. | Input model |
| ICT-02 radix types | Are bases strict integers? | Yes: only 2, 8, 10, 16; reject bool and numeric strings. | Pydantic parity |
| ICT-03 maximum input | Keep 4,096 characters or lower? | Do not retain 4,096 without safe decimal-output conversion evidence. | Output ceiling |
| ICT-04 decimal representation | Return Python int, decimal string or another exact format? | Versioned `decimal_text` string; never float. | Output v2 migration |
| ICT-05 CPython conversion | How is a 4,933-digit decimal string created? | Bounded conversion algorithm with isolated benchmark, or lower max hex input. Never disable process-global integer digit limit. | Maximum input remains blocked |
| ICT-06 long output presentation | How does a 16,384-digit result reach the learner? | Bounded preview in teacher prompt; full result in a separate copy/paginated artifact surface, or lower inline ceiling. | Learner-visible success |
| ICT-07 output truncation | Can the LLM receive a partial result? | Yes only as an explicitly labelled preview; never treat preview as canonical result. | Teacher-context contract |
| ICT-08 v1→v2 migration | When is `decimal:int` removed? | Shadow compare first; migrate all consumers; version and rollback the complete contract bundle. | Output enforcement |
| ICT-09 oracle | What proves conversion correctness? | Independent digit accumulator + independent target encoder + round trip for all 16 pairs. | Production admission |

### 3.1 Exact arithmetic facts already established

For a 4,096-character all-`F` hexadecimal input:
- integer is `16^4096 - 1`;
- decimal representation length is exactly 4,933 digits;
- binary representation length is exactly 16,384 digits.

CPython 3.12's default integer-to-decimal-string limit is 4,300 digits. The proposed `str(decimal)` adapter is therefore not safe at the full candidate maximum.

The 4,933/16,384 values are mathematical output-length facts, not resource measurements.

### 3.2 Recommendation

Do not globally alter `sys.set_int_max_str_digits`. Choose between:
- bounded, tested integer-to-decimal conversion with a fixed output ceiling; or
- a lower maximum hexadecimal input length that remains within the target interpreter's approved decimal-string limit.

Until one choice is approved and tested, the 4,096-character maximum must not be declared production-safe.

---

## 4. Architecture/CCM decisions required for PR-0

These IDs are from the separate architecture decision namespace in document 135.

| ID | Decision | Required before |
|---|---|---|
| CCM-D39 | Exact Python 3.12 / Pydantic / FastAPI / Starlette lock | Reproducible implementation |
| CCM-D55 / D60 | Preserve a same-subject direct capability under explicit subject selection | Route behavior change |
| CCM-D61 | Kinematics output v1 with formula_ids/assumption_id | Kinematics output adapter |
| CCM-D62 | Base conversion output v2 decimal_text migration | ICT output adapter |
| CCM-D63 | 4,933/16,384 output ceilings and max-case test | ICT maximum input approval |
| CCM-D64 | Kinematics physical bounds depend on D01 | Kinematics production admission |
| CCM-D72 | Python/TypeScript JCS implementation library | Cross-language digest implementation |
| CCM-D82 | Shadow telemetry retention/access | Production shadow |
| CCM-D83 | Shadow false-reject threshold/sample size | Enforce gate |
| CCM-D84 | Canary cohort/duration | Canary |
| CCM-D86 | Legacy transition expiry | Schema enforcement |
| CCM-D87 | Kill switch semantics for in-flight work | Production admission |
| CCM-D88 | Base conversion v2 consumer migration window | Remove v1 output |
| CCM-D89 | Owner approval record format | PR-0 exit |

---

## 5. PR-0 — contract freeze checklist

PR-0 is a documentation/decision milestone, not an implementation PR.

### 5.1 Required decisions

- [ ] D01 and D15 jointly approved; input field/range ownership explicit.
- [ ] D02 numeric type policy approved.
- [ ] D03/D09/D23 exact value, signed-zero, precision and uncertainty policies reconciled.
- [ ] D04/D19/D20 unit and bilingual lexicon scope approved.
- [ ] D05/D18/D21 source-field/sign/semantic binding rules approved.
- [ ] D22/D10 independent oracle standard approved.
- [ ] D24/D25 motion-model assumptions approved.
- [ ] D11 learner-visible provisional/verified disclosure policy approved.
- [ ] ICT-01 through ICT-09 decisions approved or explicitly deferred with a smaller safe input contract.
- [ ] CCM-D39 exact dependency-lock policy approved.
- [ ] CCM-D55/D60 route behavior approved or explicitly excluded from pilot scope.
- [ ] CCM-D61/D62/D63 output versions and migration strategy approved.
- [ ] CCM-D82/D83/D84/D86/D87/D88 rollout/rollback decisions approved.

### 5.2 Required evidence before PR-1

- [ ] Main source commit frozen and recorded.
- [ ] Complete consumer/call-site map reviewed.
- [ ] QuantityEvidence-to-Pydantic-to-float adapter boundary agreed.
- [ ] No conflict between document 40 and document 136.
- [ ] Base conversion decimal-output approach proven under Python 3.12 default settings.
- [ ] Kinematics formula/assumption presentation mapping approved.
- [ ] Existing tests classified as regression, internal consistency or independent oracle.
- [ ] API response and learner-visible result semantics specified.
- [ ] Exact rollback bundle defined.
- [ ] PR-1 file scope and acceptance checklist approved.

### 5.3 PR-0 exit rule

PR-0 exits only when every mandatory decision is:
- APPROVED with owner/date/evidence; or
- explicitly DEFERRED with the affected capability/behavior disabled or narrowed.

An unresolved decision cannot be silently treated as an approval. A deferred D01 means kinematics cannot be production-admitted. A deferred ICT-05 means the advertised maximum input must be reduced or disabled. A deferred UI full-result decision means long output must be rejected/limited rather than silently dropped.

---

## 6. Implementation approval versus production approval

These are separate gates.

### Implementation approval

May authorize:
- static Pydantic model creation;
- code-owned adapter mapping;
- schema/CCM generation;
- shadow-only validators;
- tests and CI fixtures.

It does not authorize:
- public output migration;
- route behavior change;
- production enforcement;
- merge or deployment.

### Production approval

Requires:
- exact dependency lock;
- full source and consumer parity;
- strict parser/body boundary;
- all independent oracle fixtures passing;
- measured resource and response-size budgets;
- target-image readiness;
- cancellation/recovery proof where relevant;
- learner-visible output verified;
- privacy/telemetry policy approved;
- staging enforcement and rollback proof;
- separate canary and deploy approval.

No pilot is production-admitted by PR-0.

---

## 7. Recommended PR-0 freeze outcome

Recommended outcome for owner review:

1. Approve staged kinematics scope (D15-C) with only the existing forward kernel in the first release.
2. Keep D01 numeric endpoints open until source-token, exact-rational and target-runtime budget evidence is complete; no guessed “school-level” endpoints.
3. Preserve exact QuantityEvidence and lexical precision; use a checked float bridge only for the existing v1 handler.
4. Restrict units to a small approved exact-rational registry; unresolved aliases ask for clarification.
5. Require server-owned tokenization and field binding; LLM output is a proposal, never the source of numeric truth.
6. Use formula/assumption IDs canonically and a code-owned presentation projection for the teacher.
7. Keep base conversion v2 output as decimal text, but choose bounded conversion or lower input maximum before declaring the full 4,096-character contract.
8. Separate the 6,000-character teacher prompt projection from the full learner-visible conversion result.
9. Keep explicit-subject route repair as a separately approved behavior change.
10. Do not implement or deploy until the owner approves PR-0 and the relevant subject reviewers sign off.

This is the recommendation set. It is not recorded as an owner decision.

---

## 8. Exit state

| Area | Status |
|---|---|
| Domain decision register consolidated | YES |
| D01/D15 dependency | EXPLICIT; BOTH OPEN |
| D03/D09/D23 exact numeric semantics | RECONCILED; ALL OPEN |
| QuantityEvidence vs Pydantic boundary | CLARIFIED |
| Float-only v1 compatibility bridge | DOCUMENTED; NOT APPROVED |
| ICT grammar/output/presentation decisions | CONSOLIDATED; OPEN |
| CCM rollout decisions | CONSOLIDATED; OPEN |
| PR-0 checklist | DOCUMENTED |
| Owner approvals | NONE RECORDED |
| Implementation approval | NOT GRANTED |
| Production admission | NONE |
| Code/tests/dependencies/database/merge/deployment | UNCHANGED |

**Final status:** IN_RESEARCH / DRAFT. The two pilot designs now have one consolidated decision package and a concrete PR-0 gate. They remain blocked until explicit owner and subject-matter approvals are recorded. No code, tests, dependencies, database, merge or deployment changed.

---

## 9. Canonical references

- [46 — Linear Kinematics Domain Decision Register](46-linear-kinematics-domain-decision-register.md)
- [40 — Canonical Linear Kinematics Contract Baseline](40-linear-kinematics-canonical-contract-baseline.md)
- [72 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order](72-exact-unit-conversion-rational-factor-growth-and-canonicalization-order.md)
- [87 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding](87-decimal-precision-significant-figures-measurement-uncertainty-and-rounding.md)
- [136 — Two-Pilot Pydantic Source-Parity Audit](136-two-pilot-pydantic-source-parity-and-file-level-implementation-plan-batch133.md)
- [137 — Pilot Output Consumer Call-Graph & Staged PR Acceptance Plan](137-pilot-output-consumer-callgraph-and-staged-pr-acceptance-plan-batch134.md)
- Python 3.12 integer string conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
- Pydantic v2 strict validation: https://docs.pydantic.dev/2.9/concepts/strict_mode/
- RFC 8785 JCS: https://www.rfc-editor.org/rfc/rfc8785.html
