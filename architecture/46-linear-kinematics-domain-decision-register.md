# 46 — Linear Kinematics Domain Decision Register & Approval Boundaries

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Domain Semantics and Owner Decision Register  
**Document ID:** MINDLOOM-KINEMATICS-DECISIONS-046  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — decision options and recommendations; no owner decision recorded  
**Parent documents:** 00–36, especially 27–32 and 35  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No code, test, dependency, database, merge or deployment changed.

---

## 0. Purpose and decision principle

The first linear-kinematics vertical slice cannot be finalized until its physical scope, quantity semantics, precision and learner-facing release behavior are explicit.

This register separates:
- **Owner/domain decisions:** choices that change the educational contract or product behavior and require approval.
- **Engineering invariants:** correctness/security rules that should be enforced regardless of preference.
- **Evidence-gated parameters:** numeric values that must be derived from benchmarks, curriculum scope or reviewed error analysis rather than guessed.

No decision below is marked approved. Recommendations are proposals only.

---

## 1. Decision summary

| ID | Decision | Class | Recommended direction | Current status |
|---|---|---|---|---|
| D01 | Educational input magnitude/exponent bounds | Owner + evidence | School-level first-slice profile, with documented range and out-of-range clarification | OPEN |
| D02 | Accepted input numeric types | Engineering invariant + owner scope | JSON numbers only; reject bool/string/null/NaN/Infinity | PROPOSED |
| D03 | Decimal-intent preservation | Owner/product | Preserve raw decimal lexeme through normalization; convert once to handler float | OPEN |
| D04 | Unit coverage | Owner/domain | Small exact-rational table; no dynamic unit parser | OPEN |
| D05 | One-dimensional sign convention | Owner/domain | Positive axis follows initial motion only when direction is established; otherwise clarify | OPEN |
| D06 | From-rest semantic zero | Domain review | Accept English phrase; Bangla alias only after reviewer approval | PARTIAL |
| D07 | Constant velocity/speed distinction | Engineering invariant | Constant velocity under fixed direction may imply a=0; constant speed alone must not | PROPOSED |
| D08 | Average velocity at t=0 | Engineering invariant | null, not zero | PROPOSED |
| D09 | Signed zero | Owner/product + engineering | Preserve canonical numeric meaning; normalize display to 0 unless sign is pedagogically relevant | OPEN |
| D10 | Oracle run policy | Owner/architecture | Independent CI corpus always; exact reference check per request if overhead is measured acceptable | OPEN |
| D11 | Provisional result display | Owner/product + safety invariant | Permit only after full schema/internal checks and mandatory disclosure | OPEN |
| D12 | Guest evidence retention | Owner/privacy | No raw learner content by default; only aggregate privacy-safe telemetry if approved | OPEN |
| D13 | Persistence failure policy | Owner/product + engineering | Never claim saved/auditable if evidence write fails | OPEN |
| D14 | Lesson claim linkage | Architecture | Structured field references for computation claims; no free-form numeric upgrades | PROPOSED |
| D15 | First-slice equation coverage | Owner + architecture | Staged solver: stabilize (u,a,t) forward kernel, then add unique branches, then quadratic/algebraic branches | OPEN |
| D16 | Multiple-root and branch selection | Owner + pedagogy | Use explicit learner constraints; if multiple admissible roots remain, show both and ask | OPEN |
| D17 | Piecewise constant-acceleration support | Owner + architecture | Exclude from narrow first slice; add bounded segment composer as a later Physics capability | OPEN |
| D18 | Numeric source binding and extraction trust | Owner + architecture | Server tokenizes first; LLM proposes token IDs/roles; server validates spans, units, dimensions and semantics | OPEN |
| D19 | Locale and mixed-script numeric policy | Owner + language/architecture | Controlled Bengali/Latin digit support; validate grouping profiles; reject mixed-script tokens and ambiguous parses | OPEN |
| D20 | Bilingual Physics semantic lexicon and alias scope | Owner + Physics/Bangla reviewers | Reviewed bilingual lexicon with scalar/vector types, exact unit aliases and direction-aware deceleration semantics | OPEN |
| D21 | Strict semantic quantity typing and coercion | Owner + architecture | No implicit semantic coercion; only explicit server-owned, evidenced conversions | OPEN |
| D22 | Independent oracle threshold | Owner + verification architecture | Separate exact implementation, independent algebraic invariants, source/unit validation and offline oracle fixtures | OPEN |
| D23 | Precision and uncertainty semantics | Owner + Physics/measurement reviewer | Preserve exact nominal value and lexical precision; uncertainty only when explicit or justified | OPEN |
| D24 | Constant-acceleration assumption policy | Owner + Physics/pedagogy | Explicit or reviewed curriculum-profile assumption; otherwise ask or label conditional | OPEN |
| D25 | First-slice frame, axis and classical-regime policy | Owner + Physics/architecture | One-dimensional fixed axis, reviewed inertial/ground frame, non-relativistic regime; clarify ambiguity | OPEN |
| D26 | Curriculum source acceptance policy | Owner + curriculum governance | Official PDF plus human page-image verification for verified curriculum claims; OCR/secondary sources remain provisional | OPEN |

---

## 2. Owner/domain decisions

### D01 — Educational input magnitude and exponent bounds

**Why it matters:** finite values can still be physically absurd for the intended learner level, lose precision after float conversion, or overflow in derived expressions.

Options:
- **A. Fixed forward-kernel profile:** bounds for the exact direct input fields selected by D15, plus separate derived-output and intermediate budgets.
- **B. Curriculum-wide equation-solver profile:** bounds for all supported u, v, a, t and s input combinations, including discriminant/root and branch budgets.
- **C. No explicit bounds:** rejected; finite-only validation does not define safe educational scope.

Recommendation: use versioned capability/curriculum profiles with separate lexical, per-field, derived-result and arithmetic-resource budgets. Do not set physical endpoints until D15 fixes the supported input combinations and target-runtime evidence establishes safe resource limits. A narrow generic “school values are small” cap is not supported by the source corpus.

Owner/domain approval required for actual numeric endpoints. Do not invent values in code.

### D03 — Decimal-intent preservation

Options:
- **A. Preserve exact decimal lexeme and exact rational nominal value:** retain the original token and precision metadata; normalize to exact rational SI Quantity before calculation.
- **B. Accept parsed binary float only:** rejected; the original decimal intent cannot be reconstructed.
- **C. Use Decimal as the authoritative production value:** possible for decimal arithmetic, but recurring rational unit factors and algebraic roots still require rational/interval representations.

Recommendation: A. The handler receives a typed exact Quantity, not a float. Decimal is an input/display tool where appropriate, not the universal authoritative representation. Keep lexical precision separate from measurement uncertainty.

Owner approval required because this defines what a learner's decimal input means.

### D04 — Unit coverage

Options:
- **A. SI-only:** smallest parser surface; every non-SI unit requires clarification.
- **B. Small exact-rational set:** m/s, km/h, cm/s; m/s², cm/s²; seconds, minutes, hours.
- **C. Broad dynamic units:** requires a larger unit registry and more language ambiguity handling.

Recommendation: B, as proposed in docs 30 and 32. Use exact rational factors and a closed allowlist; no Pint dependency for this small slice. Defer mph and uncommon acceleration units.

Owner/domain approval required for supported units and Bangla aliases. Until approval, only canonical SI units should be treated as production-accepted.

### D05 — One-dimensional sign convention

Options:
- **A. Positive axis follows initial motion:** enables a safe conditional interpretation of slowing down/speeding up when initial direction is known.
- **B. Require explicit signed acceleration:** safest but asks more clarification questions.
- **C. Infer sign from deceleration word alone:** rejected; sign depends on direction/axis.

Recommendation: A with strict preconditions:
- direction/axis must be established and remain fixed throughout the interval;
- reference frame and origin must be declared or established by a reviewed profile;
- explicit signed values override semantic inference;
- if motion direction is unknown or multidimensional, clarify;
- lesson states the chosen axis convention;
- deceleration magnitude is nonnegative and signed acceleration points opposite to velocity;
- derive signed acceleration from a deceleration phrase only when velocity direction and axis are known;
- negative acceleration is not synonymous with deceleration;
- Bangla মন্দন/সমমন্দন must not map to a<0 without direction context.

Owner/domain approval required because this changes the learner's physical model.

### D06 — Bangla aliases and semantic phrases

Candidate aliases exist in docs 30/32/83 and require a Bangla language/domain reviewer. The lexicon must preserve distinctions among দ্রুতি/speed, বেগ/velocity, দূরত্ব/distance, সরণ/displacement, আদিবেগ/initial velocity, শেষবেগ/final velocity, ত্বরণ/acceleration and মন্দন/deceleration. English FROM_REST_ZERO_V1 may be accepted after Physics review. Bangla phrases such as স্থির অবস্থা থেকে and প্রথমে স্থির ছিল remain REVIEW until adjudicated.

Owner/domain review required. A parser must not silently treat unreviewed aliases as accepted.

### D09 — Signed zero

Options:
- **A. Preserve -0.0 in machine evidence, display as 0 unless sign has physical meaning.**
- **B. Normalize all -0.0 to +0.0 before storage.**
- **C. Preserve signed zero in display.**

Recommendation: A, refined by doc 87. Preserve the raw source lexeme and negative-zero sign metadata; canonical exact rational value is zero; do not infer direction from it; display 0 unless a reviewed numerical context requires signed zero.

Owner approval required for learner display; engineering should never silently lose source sign evidence.

### D10 — Oracle execution frequency

Options:
- **A. CI corpus only:** runtime does same-formula/internal checks; production requests remain provisional until deployment evidence is current.
- **B. CI corpus + independent exact runtime oracle:** each request is checked by a separate Fraction/Decimal implementation after handler output.
- **C. Runtime oracle only:** rejected; no complete corpus evidence or version-wide assurance.

Recommendation: B if target-runtime overhead and numeric bounds are measured acceptable; otherwise A with an explicit provisional label and deployment evidence tied to the exact code/schema/corpus tuple.

Owner/architecture approval required. The oracle must never be called independent merely because it is in a different function.

### D11 — Provisional result display

Options:
- **A. Block all calculations until independent oracle exists.**
- **B. Allow provisional calculation after schema + internal checks, with a mandatory visible disclosure.**
- **C. Display silently if the model writes a disclaimer:** rejected; model output is not a reliable enforcement mechanism.

Recommendation: B for educational usefulness, but only after full input/output schema validation and server-side post-generation disclosure checks. The UI must show a stable server-generated status; it cannot infer status from prose.

Owner/product approval required for UX policy. Engineering invariant: a provisional result must never be labelled verified.

### D12 — Guest evidence retention

Options:
- **A. No per-request guest evidence persistence:** retain no raw question or calculation payload; use privacy-safe aggregate operational metrics only if approved.
- **B. Minimal short-lived evidence digest:** only after explicit retention purpose, retention period and privacy review.
- **C. Persist full guest lesson/evidence:** not recommended by default.

Recommendation: A initially. Guest lesson is public and not attached to a learner profile; do not quietly create a new long-term guest audit store.

Owner/privacy approval required before any guest evidence retention.

### D13 — Persistence failure policy

Options:
- **A. Fail the lesson request if evidence persistence fails.**
- **B. Allow display as provisional but return saved=false and persistence_state=failed.**
- **C. Return success and silently drop evidence:** rejected.

Recommendation: B if learner access is more important than persistence, while ensuring the API never claims saved/auditable. If the product requires every verified lesson to be auditable, use A for VERIFIED_WITHIN_SCOPE.

Owner/product approval required. Engineering invariant: never report saved=true unless the write succeeded.

---

### D15 — First-slice equation coverage

**Why it matters:** the current handler accepts only `(u,a,t)` and returns `(v,s)`. The NCTB Boi 2027 page transcription says its equation solver accepts any three of the five standard quantities `u,v,a,t,s`. These are materially different product contracts.

Options:
- **A. Fixed forward kernel:** support only `(u,a,t) → (v,s)`, matching the current handler source. Clearly disclose unsupported input combinations.
- **B. Full any-three solver:** support all ten combinations of three known quantities, including quadratic/algebraic roots, multiple branches, singular and inconsistent cases.
- **C. Staged solver:** stabilize the current forward kernel first; add unique non-quadratic combinations next; add quadratic/algebraic branches only after exact-root or certified-interval verification is ready.

Recommendation: C. Do not advertise “any three quantities” until all ten combinations, degeneracies and branch outcomes have independent evidence. This keeps the first release verifiable while preserving a curriculum-aligned expansion path.

Owner approval required. No choice is recorded.

Evidence:
- current `physics_engine.py` accepts `initial_velocity_m_s`, `acceleration_m_s2`, `time_s` and derives v/s;
- NCTB Boi equations page contains a third-party interactive solver widget, not proven printed textbook text: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/equations-of-motion;
- the NCTB Boi sample page says its displayed answers are the site's own;
- doc 73 enumerates the ten triples and their singular/quadratic branches; doc 74 records source provenance and official PDF verification limits.

**Dependency:** D01 physical magnitude bounds cannot be finalized until D15 is resolved. Under option A, D01 direct-input bounds apply to u/a/t; v/s are derived-output bounds. Under B/C, all five quantities and algebraic-root/intermediate budgets must be covered.

### D16 — Multiple-root and branch-selection policy

**Why it matters:** quadratic kinematics can produce two physically admissible positive times for the same signed displacement. The earliest root is not always the intended event; a later root may represent a return after the turning point.

Options:
- **A. Always choose earliest nonnegative root:** rejected as a universal policy; it fails return-time questions.
- **B. Always display all roots:** safe but ignores explicit learner constraints such as “first reaches” or “after turning back”.
- **C. Use explicit learner constraints; if multiple admissible roots remain, show both and ask:** recommended.
- **D. Let the LLM choose the most plausible root:** rejected; generated prose must not decide a verified numerical branch.

Engineering invariants:
- never silently discard an admissible root;
- use exact/certified root ordering and sign classification;
- distinguish signed displacement from total path distance;
- do not infer first/return branch from formula order;
- treat piecewise acceleration as separate time segments with continuity checks.

Owner approval required. No choice is recorded.

Evidence:
- OpenStax notes that quadratic time equations can have two solutions and that both may be meaningful in some problems: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
- OpenStax defines displacement as change in position and distance travelled as total path length: https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
- doc 76 provides the exact two-positive-root example and branch semantics.

**Dependency:** D16 is required before enabling quadratic branches under D15. D01 physical bounds for root-producing capabilities depend on D15/D16.

### D17 — Piecewise constant-acceleration support

**Why it matters:** some educational problems contain separate acceleration and braking phases. Treating the entire journey as one constant-acceleration interval produces incorrect results.

Options:
- **A. Exclude piecewise motion from the first slice:** current single-interval contract only; clarify or route such questions.
- **B. Add a bounded segment composer:** ordered constant-acceleration segments with position/velocity continuity, path-distance aggregation and event handling.
- **C. Add arbitrary time-varying acceleration:** requires a separate ODE/numerical integration capability and is not a small extension of B.

Recommendation: A for the narrow first release; B as a separately validated Physics capability; C as a future scientific runtime.

Engineering invariants if B is approved:
- position and velocity continuous at ordinary segment boundaries;
- acceleration may change at boundaries;
- no silent gaps/overlaps or invented zero-acceleration intervals;
- no velocity jumps without a separate impulse/event model;
- segment path distance and displacement remain distinct;
- target-position roots are solved and deduplicated across boundaries.

Owner approval required. No choice is recorded.

Evidence:
- OpenStax states that strongly changing acceleration should be modelled in separate parts, each with its own constant acceleration: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
- doc 77 decomposes the NCTB Boi bus-question candidate into two exact segments; the source's displayed solution is third-party and page-image verification remains pending.

**Dependency:** D01 field/range budgets and D16 branch policy must cover each segment and cumulative event set if B is selected.

### D18 — Numeric source binding and extraction trust

**Why it matters:** the current QuestionRouter asks the LLM to create numeric engine payloads and checks only whether each number appears somewhere in the original question. It does not prove the source token was assigned to the correct field or unit. The engine then converts values to float, and the validator repeats the same float formulas.

Options:
- **A. Keep LLM-generated numeric payload plus number-presence check:** rejected for verified calculations.
- **B. Server tokenizes the original question; LLM proposes server-issued token IDs and semantic roles; server validates source spans, units, dimensions and field semantics; exact QuantityEvidence is constructed:** recommended.
- **C. Require structured numeric entry for every calculation:** reliable but too restrictive as the default.
- **D. Use two LLM extractors and compare their outputs:** not an independent correctness proof.

Recommendation: B, with C as a fallback when ambiguity remains. A verified calculation must not depend solely on model-generated numbers.

Engineering invariants:
- model output cannot introduce a numeric value not tied to a source token ID;
- server owns raw lexeme parsing, unit conversion and exact SI value;
- source spans are bound to the exact original question;
- field-role ambiguity triggers clarification;
- the engine receives typed QuantityEvidence, not unverified floats;
- validator verifies the source evidence and exact calculation independently.

Owner approval required. No choice is recorded.

Evidence:
- main `question_router.py` parses LLM JSON with default `json.loads`, then uses a Counter of normalized numbers to check occurrence in the question;
- current numeric regex does not preserve all scientific-notation, grouping, leading-decimal or Unicode-minus forms;
- main `physics_engine.py` converts payload values to float;
- main `output_validator.py` recomputes the same formulas from the same float payload and reports `independent_truth_verification=false`;
- doc 81 records the full source trace and proposed QuantityEvidence contract.

**Dependency:** D18 is required before D01 numeric token budgets can be finalized and before D04 unit conversions can be treated as source-grounded.

### D19 — Locale and mixed-script numeric policy

**Why it matters:** Bangla and English use different digit systems and grouping patterns. The current numeric grounding regex does not preserve all supported forms and can lose Unicode minus semantics.

Options:
- **A. Strict locale-only:** bn-BD uses Bengali digits and 3-2 grouping; en uses Latin digits and 3-3 grouping.
- **B. Bangla-first with Latin-digit support:** bn-BD accepts both digit sets but only Bangla grouping.
- **C. Controlled dual-profile acceptance:** accept Bengali and Latin digits; validate Bangla and English grouping patterns explicitly; preserve script/grouping metadata; reject mixed-script tokens and ambiguous parses.
- **D. Accept all Unicode decimal digits and strip separators:** rejected.

Recommendation: C, with strict per-token script consistency and no ambiguous interpretation. The locale parser must preserve the original lexeme and source offsets, normalize only approved digits/signs/separators, and keep scientific notation as one token.

Owner approval required. No choice is recorded.

Evidence:
- Unicode CLDR 49 (released 2026-10-22) identifies Bangla default/native numbering system as beng and Bengali digits ০১২৩৪৫৬৭৮৯;
- CLDR 49 Bangla standard grouping pattern is #,##,##0.###, while English is #,##0.###;
- doc 82 records the exact source files, grammar, Unicode sign policy and adversarial cases.

**Dependency:** D19 is required before D18 source tokenization can be finalized and before D01 coefficient/exponent limits are approved for Bangla/English input.

### D20 — Bilingual Physics semantic lexicon and alias scope

**Why it matters:** Bangla and English kinematics terms are not simple word-for-word synonyms. দ্রুতি/speed is scalar, বেগ/velocity is vector, দূরত্ব/distance is path length, সরণ/displacement is signed change in position, and মন্দন/deceleration is direction-relative.

Options:
- **A. Canonical vocabulary only:** strict technical Bangla/English terms and unambiguous SI symbols.
- **B. Reviewed bilingual lexicon:** canonical terms plus source-tagged aliases from CLDR, BOU/NCTB materials and teacher-reviewed variants, with explicit ambiguity behavior.
- **C. Open-ended LLM interpretation:** rejected for verified calculations.

Recommendation: B, with D05's sign/axis rules and D04's exact unit registry. CLDR display names are candidate aliases, not automatically safe parser inputs. Compact textbook notation such as ms⁻¹ requires source-profile review because ms can mean millisecond.

Owner approval required. No choice is recorded.

Engineering invariants:
- scalar speed and vector velocity are different types;
- path distance and signed displacement are different types;
- deceleration magnitude is nonnegative and must be related to velocity direction before producing signed acceleration;
- aliases are versioned, locale/source tagged and reviewed;
- ambiguous terms trigger clarification rather than an LLM guess.

Evidence:
- BOU HSC Physics Unit 2 uses আদিবেগ/প্রাথমিক বেগ, শেষবেগ and সমমন্দন/negative slope in a specified graph context;
- Bangladesh Teachers Portal distinguishes দ্রুতি as scalar and বেগ as vector;
- CLDR 49 provides localized Bangla unit display names for m/s, m/s², km/h, mph, second, minute, gram and g-force;
- doc 83 records the source-backed candidate lexicon.

**Dependency:** D20 is required before D18 semantic field binding and D04 unit alias approval can be finalized.

### D21 — Strict semantic quantity typing and coercion

**Why it matters:** dimensions alone cannot distinguish speed from velocity, distance from displacement, or deceleration magnitude from signed acceleration. The current capability registry/catalogue declares field names but not field types.

Options:
- **A. Strict semantic typing:** no implicit coercion; explicit server-owned conversions only when evidence is complete.
- **B. Contextual automatic coercion:** infer interchangeable quantities from surrounding language without a deterministic rule.
- **C. LLM-directed coercion:** rejected for verified calculations.

Recommendation: A. Every Quantity has both an SI dimension vector and a semantic kind. Frame, axis, sign domain, temporal role and evidence references are enforced before execution.

Owner approval required. No choice is recorded.

Evidence:
- main EngineRegistry declares input/output field names and checks missing fields only;
- main DemandDrivenSubjectEngine CapabilitySpec declares required fields only;
- main capability_catalog explicitly reports field_types=not_declared, output type=not_declared, resource_profile=unmeasured and timeout_policy=not_enforced;
- docs 83–85 define the bilingual semantics and typed contract.

**Dependency:** D21 is required before D18 QuantityEvidence can become a fully typed engine payload and before the first scientific CapabilityContract can be marked executable/verified.

### D22 — Independent oracle threshold

**Why it matters:** the current Physics handler and OutputValidator use the same float payload and repeat the same formulas. The validator itself records independent_truth_verification=false.

Options:
- **A. Same-formula recomputation with tolerance:** internal consistency only; not independent truth verification.
- **B. Separate exact implementation plus independent algebraic invariants, source/unit validation and offline oracle fixtures:** recommended.
- **C. External paid API for every request:** rejected as default due cost, availability and governance.
- **D. LLM self-check or second LLM check:** rejected as proof.

Recommendation: B. Keep the narrow production forward kernel standard-library-only where possible; use optional symbolic/Decimal tools in offline evaluation. Verification must separately pass source binding, unit conversion, semantic schema, model assumptions, arithmetic, output consistency, lesson claim linkage and resource budgets.

Owner approval required. No choice is recorded.

Evidence:
- current main OutputValidator repeats the handler's float formulas and returns independent_truth_verification=false;
- docs 81 and 85 define source/typed quantity contracts;
- doc 86 defines the oracle portfolio and common-mode controls.

**Dependency:** D22 is required before any capability may be labelled ORACLE_VERIFIED_WITHIN_SCOPE.

### D23 — Precision and uncertainty semantics

**Why it matters:** exact nominal value, lexical significant figures, measurement uncertainty and display rounding are different concepts. Decimal digits alone do not define a probability distribution or a standard uncertainty.

Options:
- **A. Treat every decimal as exact and discard precision metadata:** rejected; loses meaningful source information.
- **B. Preserve exact nominal value and lexical precision metadata; attach uncertainty only when explicit or justified by a reviewed measurement convention:** recommended.
- **C. Infer ±half of the last digit for every decimal:** rejected; overclaims source meaning.
- **D. Let the model infer uncertainty:** rejected.

Recommendation: B. For measured values, use a declared uncertainty type (absolute bound, standard uncertainty, combined uncertainty, expanded uncertainty with k, or coverage interval). Propagate uncertainty using sensitivity coefficients and covariance when applicable. For idealized textbook values, compute exact nominal results without fabricating measurement uncertainty.

Owner approval required. No choice is recorded.

Evidence:
- NIST TN 1297 states a measurement result is complete only with a quantitative uncertainty statement and defines propagation through sensitivity coefficients/covariance;
- GUM §7.2.6 recommends uncertainty reporting to at most two significant digits in usual cases and aligning the estimate's decimal place with the uncertainty;
- OpenStax distinguishes measured precision from exact/defined numbers and exact conversion factors;
- doc 87 defines the separate value/precision/uncertainty/display layers and kinematics propagation formulas.

**Dependencies:** D23 refines D03 decimal intent and D09 signed zero; it is required before final learner display/rounding policy.



### D15 refinement — ten-combination matrix under typed acceleration semantics

Doc 90 revalidates all ten constant-a combinations and records singular, degenerate and quadratic cases.

Additional invariants:
- the ten-combination matrix assumes constant acceleration over the full interval;
- average acceleration supports definition-only endpoint relations (e.g. u + ā + t → v), but does not determine displacement by itself;
- instantaneous acceleration at one time does not determine interval motion;
- only (u,a,s) and (v,a,s) require quadratic time-root branches;
- if both roots are nonnegative, do not silently select one;
- no “any three” promise until all ten typed contracts and branches pass independent verification.

Staged recommendation remains C: forward kernel, definition-only average-acceleration capabilities, unique non-quadratic combinations, then singular/quadratic branches.

### D24 — Constant-acceleration assumption policy

**Why it matters:** the current kinematic equations for displacement and endpoint-average velocity require constant acceleration. A supplied average or instantaneous acceleration value does not determine the full trajectory.

Options:
- **A. Explicit-only:** require explicit constant/uniform evidence for every calculation.
- **B. Explicit or reviewed curriculum-profile assumption:** allow a versioned educational profile to establish the assumption; otherwise ask or return a conditional result.
- **C. Assume every acceleration value is constant:** rejected.
- **D. Let the LLM infer the most plausible model:** rejected for verified results.

Recommendation: B. Model validity must be evidenced and visible. Average acceleration can determine endpoint velocity from u and elapsed time by definition, but does not determine displacement without a motion profile. Constant-a equations must not be used on average/instantaneous acceleration as if it were constant.

Owner approval required. No choice is recorded.

Evidence:
- OpenStax §3.3 defines average acceleration as Δv/Δt and instantaneous acceleration separately;
- OpenStax §3.4 conditions the constant-a equations on constant acceleration and recommends segmenting substantially changing acceleration;
- OpenStax §3.6 derives general velocity/position by integration of a(t);
- doc 88 includes a same-average-acceleration/different-displacement counterexample.

**Dependency:** D24 is required before D15 can enable any input combination whose result depends on constant acceleration.

### D25 — First-slice frame, axis and classical-regime policy

**Why it matters:** position and velocity depend on the reference frame; signed components depend on a fixed coordinate axis; the first solver is one-dimensional and Newtonian.

Options:
- **A. Narrow fixed-frame profile:** one-dimensional motion, one fixed axis, reviewed ground/inertial-frame assumption, classical speeds only; clarify when frame/axis is unclear.
- **B. Add explicit Galilean constant-velocity relative frames:** requires relative-frame transforms and separate tests.
- **C. Add accelerating/rotating frames and relativistic motion:** requires separate mathematical models and capabilities.

Recommendation: A for the first slice. B is a separately validated future capability; C is outside the current narrow solver.

Engineering invariants:
- frame_id is mandatory for frame-dependent quantities;
- axis_id and positive direction are fixed for the entire interval;
- position requires an origin; displacement requires axis/direction but not an absolute origin;
- relative-frame transformations must be explicit;
- one-dimensional handler rejects projectile, curved-path and rotational motion;
- no hard-coded relativistic speed cutoff without an approved approximation/error profile.

Owner approval required. No choice is recorded.

Evidence:
- OpenStax §3.1 defines position relative to a frame;
- OpenStax §4.5 defines relative velocity/acceleration and equality of accelerations for constant-velocity frame shifts;
- OpenStax §5.6 distinguishes inertial and accelerating/rotating frames;
- OpenStax §5.1 states Newtonian mechanics applies at speeds much less than c;
- doc 89 records the frame/axis/regime contract.

**Dependency:** D25 is required before D05 sign convention and D24 model assumptions can be treated as fully specified.

### D26 — Curriculum source acceptance policy

**Why it matters:** a secondary page labelled “2027” was previously treated as an NCTB 2027 source lead. The available official NCTB file metadata inspected in doc 91 identifies the 2026 Physics PDF; the secondary page's edition mapping is unresolved and the OCR dataset has zero human-verified items.

Options:
- **A. Official PDF + human page-image verification:** recommended for claims labelled as official curriculum requirements.
- **B. Official PDF OCR plus independent secondary corroboration:** provisional/draft only; never verified curriculum evidence.
- **C. Secondary transcription alone:** rejected for verified claims.
- **D. LLM confidence or text similarity:** rejected as source verification.

Recommendation: A for verified curriculum claims. B may be used for discovery with explicit provisional status. A curriculum claim must store edition, language, printed/PDF page, official file URL/hash, extraction method and human reviewer record.

Owner approval required. No choice is recorded.

Evidence:
- NCTB 2026 Physics file metadata is recorded in the inspected nctb-mcp dataset with official listing URL, file name, SHA-256, size and page count;
- that dataset explicitly marks OCR-extracted items verified=false and reports zero human-verified items;
- a secondary 2027 catalogue says its page still uses 2026 files pending a new official list;
- doc 91 reconciles the source chain and corrects docs 73/90.

**Dependency:** D26 is required before any curriculum-specific requirement or test corpus is labelled NCTB-verified.

## 3. Engineering invariants — no owner override

These should be enforced as correctness rules, not optional preferences:

1. Reject booleans as numeric values.
2. Reject strings/null/NaN/Infinity at the typed public input boundary.
3. Reject extra input keys unless the schema explicitly allows them.
4. Never infer a missing numeric value from model priors.
5. Preserve quantity source span, unit and field assignment evidence.
6. Never convert across dimensions.
7. Use exact rational factors for approved unit conversions.
8. Never infer deceleration sign without a known axis/direction convention.
9. Constant speed alone does not imply zero acceleration.
10. At t=0, average velocity is null under the proposed output contract.
11. Validate the complete output before domain numerical checks.
12. Validate every numerical output, including average velocity.
13. Never let generated lesson text upgrade server verification state.
14. No independent-oracle pass without version/digest binding.
15. A stale handler/schema/oracle tuple invalidates prior verification evidence.
16. Block malformed, non-finite, extra or oversized outputs.
17. Never display a blocked calculation as accepted.
18. Never claim saved=true after a failed persistence write.
19. Never let an explicit UI subject silently erase a compatible deterministic capability.
20. A successful handler call is not production readiness.

---

## 4. Evidence-gated parameters — do not guess

The following values cannot be finalized from architecture preference alone:

- maximum absolute initial velocity;
- maximum absolute acceleration;
- maximum elapsed time;
- maximum input decimal digits/significant digits;
- minimum positive time supported;
- allowed exponent range;
- maximum output bytes;
- CPU/memory/latency budget;
- numerical forward-error constants and underflow policy;
- maximum quantity mentions/source span length.

Required evidence:
- curriculum/domain scope;
- exact-rational oracle corpus;
- boundary and near-boundary tests;
- target Python runtime measurements;
- worst-case valid and invalid inputs;
- independent review of the floating-point error derivation.

Until measured/reviewed, these are UNKNOWN, not passing.

---

## 5. Recommended decision freeze order

1. Approve educational scope and magnitude bounds.
2. Approve SI-only vs exact-rational conversion table.
3. Approve one-dimensional sign convention and semantic aliases.
4. Approve decimal lexeme preservation and numeric conversion semantics.
5. Approve zero-time and signed-zero display rules.
6. Approve runtime/CI oracle policy.
7. Approve provisional display and disclosure policy.
8. Approve guest evidence retention and persistence-failure behavior.
9. Freeze schema, route, normalization and release policy versions.
10. Only then authorize implementation.

This order prevents code from embedding assumptions that later change the public contract.

---

## 6. Current recommendation set (not approved)

For the first implementation candidate, the coherent recommended package is:
- school-level numeric profile with explicit reviewed bounds;
- JSON numeric input only at the handler boundary;
- preserve source decimal lexeme in QuantityEvidence;
- small exact-rational conversion table;
- positive axis follows initial direction only when established;
- from-rest semantic zero after reviewed alias approval;
- constant velocity only, not constant speed, can imply zero acceleration;
- average velocity null at t=0;
- preserve signed zero in evidence, normalize ordinary display;
- CI corpus plus per-request independent exact oracle if measured overhead is acceptable;
- provisional display only after full schema/internal checks and mandatory server-enforced disclosure;
- no raw guest evidence persistence by default;
- never claim saved/auditable if persistence fails.

This is a recommendation for owner review, not a recorded decision.

---

## 7. Open risk register

| Risk | Impact | Mitigation |
|---|---|---|
| Bounds chosen without curriculum review | Misleading or rejected legitimate questions | Owner/domain review + versioned policy |
| Unit aliases too broad | Wrong dimension/field assignment | Closed allowlist + labelled corpus |
| Deceleration sign inferred without axis | Wrong acceleration | Strict preconditions + clarification |
| Decimal token lost during parsing | Unclear numeric intent | Preserve lexeme in QuantityEvidence |
| Oracle tolerance too loose | Incorrect output accepted | Error derivation + exact vectors |
| Oracle tolerance too strict | Correct float output rejected | Forward-error envelope and target runtime tests |
| Provisional state hidden | Learner over-trust | Server-side release envelope + E2E tests |
| Guest data retained without purpose | Privacy harm | Default no raw guest persistence |
| Evidence write silently fails | Unverifiable saved lesson | Explicit persistence_state and saved flag |

---

## 8. Audit limitations and next batch

No owner decision was made in this document. No implementation, tests, database migration or deployment occurred.

**Next batch:** prepare the implementation-ready contract package for the first narrow slice, but keep it in review: canonical JSON/Pydantic field definitions, approved conversion-rule schema, release-envelope schema, error-code taxonomy and golden schema fixtures. Separate all still-open owner choices from code-level invariants. Do not start coding until the owner explicitly approves the decisions.

**Conclusion:** the main remaining blockers are no longer vague architecture questions. They are a finite set of explicit domain/product decisions and evidence-gated numeric parameters. Making them visible now prevents hidden assumptions from becoming production behavior.



## Addendum — Batch 66 zero-state and numeric admission evidence

The following clarifications do not close any owner decision:

- **D01:** include numeric token length, coefficient digits, exponent range, Fraction numerator/denominator bits, intermediate bits, output digits, CPU and memory in the evidence-gated budget. Do not invent endpoints.
- **D03:** preserve the original decimal lexeme and exact canonical value before the single handler-float conversion. Model-produced numeric values are not trusted input evidence.
- **D09:** distinguish explicit -0 (mathematical zero with source-sign metadata) from a nonzero input that underflows to -0.0. The latter must not be normalized to zero. Display normalization remains an owner decision.
- **Engineering invariant:** validate negative time on the exact source value before float conversion; detect nonzero-to-zero underflow and overflow before handler execution.
- **Engineering invariant:** at t=0, average velocity remains null/undefined; zero-duration semantics do not create a new release state.

D01, D03 and D09 remain OPEN. See document 69 for the canonical contract crosswalk.

## Addendum — Batch 70 equation coverage and D01 dependency

- **D01:** physical numeric endpoints are downstream of D15; do not finalize bounds before the accepted input triples are fixed.
- **D15:** first-slice solver coverage is an owner/product decision. Current source supports only (u,a,t)→(v,s); NCTB Boi's any-three solver is a website-added interactive feature, not an established textbook requirement.
- **Engineering invariant:** quadratic input combinations may produce zero, one or two admissible roots; the system must not silently select a branch.
- **Oracle invariant:** a Fraction-only rational oracle does not exactly represent irrational quadratic roots; algebraic or certified-interval evidence is required before claiming full any-three verification.
- **Scope invariant:** piecewise acceleration must not be collapsed into one constant-acceleration interval.

See docs 73–74 for the equation coverage audit and source-provenance correction. D01 and D15 remain OPEN.

## Addendum — Batch 73 quadratic branch and path-distance semantics

- **D16:** when two admissible roots remain, use explicit learner constraints; otherwise show both and ask. Do not always choose the earliest root.
- **Engineering invariant:** displacement is signed change in position; path distance is total accumulated length. They differ after a reversal.
- **Engineering invariant:** piecewise acceleration must be modelled as separate continuous segments, not averaged into one constant acceleration.
- **Dependency:** D15 quadratic branches require D16 branch-selection policy; D01 field limits must cover whichever branch and distance semantics are approved.

See doc 76. D01, D15 and D16 remain OPEN.

## Addendum — Batch 74 piecewise-motion semantics

- **D17:** piecewise constant-acceleration support is an owner/product decision. Recommendation: exclude from the narrow first slice and add a bounded segment composer later.
- **Engineering invariant:** segment position and velocity must remain continuous at ordinary boundaries; acceleration may change. Do not invent motion during gaps or silently accept velocity jumps.
- **Engineering invariant:** global displacement is the sum of signed segment displacements; path distance is the sum of per-segment path lengths.
- **Dependency:** if piecewise support is approved, D01 and D16 must cover per-segment values, turning points, branch candidates and cumulative resource budgets.

See doc 77. D01, D15, D16 and D17 remain OPEN.

## Addendum — Batch 78 numeric provenance

- **D18:** server-owned numeric tokenization and source binding is required for verified calculations. LLMs may propose token IDs/roles but cannot author numeric values or conversion factors.
- **Current-source gap:** number-presence grounding is not semantic field binding; the current validator repeats the same float formulas and explicitly reports no independent truth verification.
- **Dependency:** D18 precedes final D01 token/magnitude limits and D04 unit normalization.

See doc 81. D01, D04, D15, D16, D17 and D18 remain OPEN.

## Addendum — Batch 79 locale numeric grammar

- **D19:** locale and mixed-script numeric policy. Recommendation: controlled Bengali/Latin digit support with validated Bangla/English grouping patterns, raw lexeme preservation and mixed-script rejection.
- **Engineering invariant:** no blind comma deletion, no broad NFKC of the full prompt, no sign loss, and no scientific exponent splitting.
- **Dependency:** D19 precedes final D18 tokenization and D01 numeric token budgets.

See doc 82. D01, D04, D15–D19 remain OPEN.

## Addendum — Batch 80 bilingual Physics semantics

- **D20:** reviewed bilingual Physics lexicon; preserve scalar/vector and distance/displacement distinctions; treat deceleration as direction-relative.
- **D05 refinement:** deceleration magnitude is nonnegative; signed acceleration is opposite velocity when slowing. Negative acceleration alone does not prove deceleration.
- **D06 refinement:** Bengali aliases for দ্রুতি, বেগ, দূরত্ব, সরণ, আদিবেগ, শেষবেগ, ত্বরণ and মন্দন require source-tagged Physics/Bangla review.

See doc 83. D01, D04, D05, D06, D15–D20 remain OPEN.

## Addendum — Batch 82 typed quantity and capability schema

- **D21:** strict semantic quantity typing; dimensions and semantic kinds are separate. No implicit coercion between speed/velocity, distance/displacement or deceleration/signed acceleration.
- **Source audit:** main capability catalogue and registries declare required field names but do not declare typed field schemas; the catalogue explicitly reports field_types=not_declared and resource_profile=unmeasured.
- **Architecture:** separate lifecycle registration from versioned scientific CapabilityContract; enforce structural schema and domain semantic validation before handlers.

See doc 85. D01, D04–D06, D15–D21 remain OPEN.

## Addendum — Batch 83 independent oracle threshold

- **D22:** independent verification requires a separate exact implementation, independent algebraic invariants, source/unit validation and offline oracle fixtures. Same-formula recomputation is only an internal cross-check.
- **Release invariant:** ORACLE_VERIFIED_WITHIN_SCOPE requires every mandatory verification dimension to pass with current schema/parser/unit/oracle versions.
- **Lesson invariant:** numerical teaching claims must reference canonical computation/result/evidence IDs; LLM prose cannot certify values.

See doc 86. D01, D04–D06, D15–D22 remain OPEN.

## Addendum — Batch 84 precision and uncertainty semantics

- **D23:** preserve exact nominal values and lexical precision metadata; do not infer measurement uncertainty from decimal digits alone.
- **D03 refinement:** exact rational Quantity is authoritative; do not convert to float as the canonical value.
- **D09 refinement:** preserve source negative-zero metadata, canonicalize exact value to zero, and do not infer direction from signed zero.
- **Measurement mode:** explicit uncertainty uses a typed uncertainty model and documented propagation; idealized textbook mode does not fabricate uncertainty.

See doc 87. D01, D03–D06, D09–D23 remain OPEN.

## Addendum — Batch 85 model validity

- **D24:** constant-acceleration assumption policy. Recommendation: explicit evidence or a reviewed, versioned curriculum profile; otherwise clarify or label conditional.
- **Typed quantity refinement:** acceleration includes temporal behavior (constant, average, instantaneous, piecewise, time-varying, unknown), not only dimension/sign.
- **Equation invariant:** average acceleration determines endpoint velocity over the interval, but does not determine displacement without the velocity-time profile.
- **D15 dependency:** every equation/input combination must declare its model assumption requirements before it is enabled.

See docs 85 and 88. D01, D03–D06, D09, D15–D24 remain OPEN.

## Addendum — Batch 86 frame, axis and classical-regime policy

- **D25:** first slice recommendation is one-dimensional, one fixed axis, reviewed inertial/ground frame, classical regime only.
- **D05 refinement:** axis and frame are part of the signed quantity contract; no axis changes mid-problem; origin is required for position.
- **Model gate:** relative-frame, non-inertial, curved/projectile/rotational and relativistic problems require separate capabilities or clarification.
- **No arbitrary cutoff:** do not invent a fixed fraction of c; use a versioned approximation/error profile if a numerical threshold is later required.

See doc 89. D01, D03–D06, D09, D15–D25 remain OPEN.

## Addendum — Batch 87 ten-combination solver matrix

- **D15 refinement:** all ten combinations are constant-a contracts; average acceleration may determine endpoint velocity but not displacement without a profile.
- **Branch rule:** only (u,a,s) and (v,a,s) require quadratic time roots; retain all admissible nonnegative branches unless learner intent selects one.
- **Release staging:** forward kernel → definition-only average-a capabilities → unique non-quadratic combinations → singular/quadratic branches.

See doc 90. D15 remains OPEN.

## Addendum — Batch 88 NCTB edition provenance

- **D26:** official curriculum claims require official PDF page-image review by a named human; OCR and secondary transcriptions remain provisional.
- **D15 refinement:** ten-combination mathematics is a model/equation analysis; the “any three quantities” NCTB requirement remains unverified against official page images.
- **D01 refinement:** the high-deceleration example from the 2027-labelled secondary page is not an approved physical input-bound source until official-page verification.
- **Source correction:** docs 73 and 90 now identify the 2027-labelled page as edition-unresolved and link to doc 91.

See doc 91. D01, D03–D06, D09, D15–D26 remain OPEN.
