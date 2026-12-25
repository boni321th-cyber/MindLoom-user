# 62 — Numeric Evidence Cross-Document Consistency & Decision Closure Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-NUMERIC-EVIDENCE-CONSISTENCY-062  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — reconciliation only; no owner decision inferred  
**Parent documents:** 30, 32, 34, 38, 40, 42, 50, 51, 59, 60, 61  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** reconcile QuantityEvidence naming, locale grammar, unit allowlist, numeric precision, semantic sign rules, source revision and implementation gates across the current vertical-slice research package.  
**Change type:** Documentation only. No code, tests, dependencies, data, database, merge or deployment changed.

---

## 0. Executive result

The numeric-input research package now has enough detail to move toward a single implementation contract, but it is not yet approved.

The review found four distinct evidence layers that must remain separate:
1. **Lexical evidence:** exact number/unit characters and source spans.
2. **Semantic evidence:** which quantity each mention represents and whether a semantic rule is required.
3. **Normalization evidence:** locale parsing, dimension mapping and exact rational conversion.
4. **Numerical execution evidence:** exact handler input, independent oracle result and learner-visible release state.

No layer can substitute for another. In particular, a parser pass does not prove semantic field assignment, a valid unit conversion does not prove the physical model is appropriate, and an oracle pass does not prove the lesson prose is consistent.

---

## 1. Canonical field-name reconciliation

| Concept | Early draft names | Canonical name in document 40 | Decision |
|---|---|---|---|
| Source span start | start_char / start_offset | start_codepoint | Use canonical only |
| Source span end | end_char / end_offset | end_codepoint | Use canonical only |
| Quantity source ID | quantity_id / mention_id | mention_id | Use canonical only |
| Original numeric text | raw_value / raw_number | raw_number_text | Use canonical only |
| Normalized numeric text | normalized_value | normalized_number_text | Use canonical only |
| Unit registry version | unit_version | unit_registry_version | Use canonical only |
| Parser evidence | grounding_state | parse_status on mention; grounding_state on assignment | Keep stage-specific |
| Request identity | client request UUID | request_id is server-generated correlation | Never conflate with idempotency_key |
| Release status | ready_with_checks / needs_review | canonical release/display state enums in doc 40 | Use doc 40 only |

Document 34 remains historical/superseded. New schemas must not copy its start_char/end_char fields.

---

## 2. Unit allowlist reconciliation

Three documents serve different purposes:
- Document 32 proposes a minimal first-slice table.
- Document 60 researches a wider locale-aware candidate registry and exact conversion factors.
- Document 42 presents the owner decision recommendation.

They must not be treated as three simultaneous allowlists.

### 2.1 Owner decision proposal (D04)

The current approval brief recommends:
- velocity: m/s, km/h, cm/s;
- acceleration: m/s², cm/s²;
- time: seconds, minutes, hours.

It defers mph, ft/s, km/h², km/h/s and other uncommon units. No Pint dependency is recommended for this first slice.

### 2.2 Extended research-only candidates

Document 60 researches:
- international mph;
- ft/s;
- km/h/s;
- km/h²;
- mph/s;
- length units and named standard-gravity notation.

These are useful future candidates, but must remain disabled unless D04 is explicitly amended and the parser corpus is extended.

### 2.3 Interim rule

Until D04 is approved:
- canonical SI units only;
- non-SI units trigger a concise clarification;
- do not use a candidate conversion merely because its factor is mathematically exact;
- do not let the LLM choose a conversion factor.

This preserves a stable first implementation scope.

---

## 3. Numeric grammar reconciliation

### 3.1 Locale profile

Document 60 provides CLDR-backed evidence for Bangla decimal/grouping behavior. Document 61 adds the adversarial policy.

Candidate grammar:
- bn: decimal point; comma grouping with primary 3/secondary 2;
- en: one explicitly selected English locale, not generic English;
- mixed: per-token script/locale evidence; no silent global locale guess;
- unknown: parse only unambiguous ungrouped forms.

### 3.2 Accepted vs deferred forms

| Form | Current research recommendation | Owner decision |
|---|---|---|
| Bengali digits | Support | D06 |
| ASCII digits in Bangla question | Support | D06 |
| Mixed Bengali/ASCII digits within one token | Reject in v1 | D06 |
| Decimal point | Support | D06 |
| Bengali/Indian 3+2 grouping | Support under bn profile | D06 |
| Western 3-digit grouping | Support only under selected en profile | D06 |
| Unicode minus U+2212 | Support only in attached numeric sign position | D06 |
| Leading decimal .5 | Defer pending approval | D06 |
| E scientific notation | Candidate support with bounded exponent | D06/D01 |
| Multiplication scientific notation ×10ⁿ | Defer until separate corpus passes | D06 |
| Fractions and ratios | Defer | D06 |
| Arbitrary comma decimal | Reject/clarify unless a locale profile explicitly supports it | D06 |
| No-space number+unit | Defer | D04/D06 |

A malformed grouped token must never be split into multiple smaller numbers.

### 3.3 Resource limits

Document 61 correctly leaves token length, coefficient digits, exponent digits, exponent magnitude and token count as UNKNOWN until:
- the 6,000-character request envelope is considered;
- the curriculum profile is selected;
- the adversarial corpus is fixed;
- exact Decimal/Fraction construction is benchmarked.

No parser budget is approved yet.

---

## 4. Precision and significant-figure reconciliation

D03 concerns preservation of learner decimal intent, not a promise to infer measurement uncertainty.

Canonical policy proposal:
- preserve raw numeric lexeme and decimal scale metadata;
- create exact Decimal/Fraction values from the raw lexeme;
- apply unit conversions using exact rational factors;
- do not round intermediate values;
- convert to float once at the current handler boundary;
- bind the actual float input to the oracle evidence tuple;
- decide learner-facing rounding separately under curriculum/domain review.

Do not infer that 1.20 means a known standard uncertainty. It is evidence of written precision, not a complete measurement uncertainty model.

For a repeating conversion such as 60 km/h = 50/3 m/s:
- retain exact 50/3 internally;
- use the exact rational in oracle comparison;
- if the lesson displays 16.67 m/s, label it as rounded;
- do not use the rounded display value as the handler input.

D03 and D11 remain open.

---

## 5. Physical meaning and semantic-rule reconciliation

The unit dimension vector alone cannot distinguish speed from signed velocity. Both have L/T dimensions; their semantics differ.

For the first one-dimensional model:
- preserve explicit signed velocity/acceleration;
- do not infer direction from a magnitude alone;
- any positive-axis convention must be attached to the execution evidence;
- "slowing down" can imply acceleration opposite the initial velocity only when the direction convention and one-dimensional model are explicit;
- "constant speed" does not imply zero acceleration;
- "comes to rest" is a final-state condition and cannot be mapped to initial_velocity=0;
- "from rest" can map to initial velocity zero only after English Physics review; Bangla aliases require Bangla reviewer approval.

The semantic rule must carry source phrase span, rule ID/version and preconditions. It cannot be silently inserted as a default.

D05/D06 remain open.

---

## 6. Source revision and evidence freshness

Document 59 states that its source snapshot was inspected on main at a specific commit. Documents 40, 50, 51, 60 and 61 were authored/reconciled on the architecture research branch.

Before implementation:
1. refresh every source file used by the numeric pipeline against one exact target commit;
2. compare QuestionRouter, EngineRegistry, TaskPlanner, ExecutionOrchestrator, PhysicsEngine and EngineOutputValidator;
3. record blob SHA and commit SHA for every source;
4. verify the deployment branch/commit separately;
5. invalidate any oracle or parser evidence whose handler/schema/manifest digest differs.

A branch source audit is not proof of deployed behavior.

---

## 7. Approval decision map

| Decision | Canonical owner | Current recommendation | Status |
|---|---|---|---|
| D01 numeric/physical scope | Owner + Physics reviewer | Versioned curriculum/model profile; separate lexical, physical and numerical limits | OPEN |
| D03 decimal semantics | Owner + Physics reviewer | Preserve raw lexeme and exact rational conversion; round display only | OPEN |
| D04 unit scope | Owner + Physics reviewer | Small SI + km/h + cm/s + cm/s² + min/hour table | OPEN |
| D05 axis/sign convention | Owner + Physics reviewer | Preserve explicit sign; no inferred sign without explicit one-dimensional convention | OPEN |
| D06 locale/aliases/semantic phrases | Owner + Bangla reviewer | CLDR-based bn grammar; narrow aliases; ambiguity asks | OPEN |
| D09 signed zero | Owner | Preserve evidence sign; normalize display unless pedagogically meaningful | OPEN |
| D10 oracle policy | Owner + verification reviewer | Complete Fraction/Decimal CI corpus; runtime oracle only if measured | OPEN |
| D11 provisional display | Owner | Block numeric display until mandatory server disclosure exists | OPEN |
| D12 guest retention | Owner/privacy reviewer | No raw guest question/evidence persistence by default | OPEN |
| D13 persistence failure | Owner/product reviewer | Lesson can survive save failure with explicit status; verified history requires durable evidence | OPEN |

No recommendation in this table is an approval.

---

## 8. Remaining high-value research before approval

1. Reconcile official Bangladesh curriculum examples with the exact one-dimensional constant-acceleration model; do not use projectile/orbital values to set this capability's range.
2. Confirm Bangla unit vocabulary and colloquial aliases with a domain reviewer.
3. Build the parser adversarial corpus with dual labels; do not generate labels from the evaluated LLM.
4. Define the exact conversion table and rational factor tests.
5. Define output display rounding examples for measured vs exact values.
6. Complete the source-SHA refresh and target-runtime compatibility check.
7. Verify that the release envelope's canonical fields can carry QuantityEvidence, oracle evidence and learner notice without conflicting enum names.

---

## 9. Implementation readiness decision

**Current status: NOT READY FOR CODING.**

Reasons:
- D01/D03/D04/D05/D06/D09/D10/D11/D12/D13 remain open.
- The canonical schema is proposed but not owner-approved.
- The numeric grammar is researched but not implemented or adversarially tested.
- The target source revision must be refreshed.
- No target Render image/resource benchmark exists.
- No independent oracle implementation has been run against the exact handler digest.
- No post-generation numerical claim enforcement exists.

The next implementation gate is not another broad architecture rewrite. It is a finite approval package, then a small, reversible, single-capability implementation slice after explicit owner authorization.

**Audit statement:** documentation-only reconciliation. No code, tests, dependencies, database, merge or deployment changed.
