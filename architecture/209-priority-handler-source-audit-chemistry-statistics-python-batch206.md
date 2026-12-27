# Priority Handler Source Audit — Chemistry, Statistics and Python Static Analysis

Document ID: MINDLOOM-ARCH-HANDLER-AUDIT-209
Research batch: 206
Status: IN_RESEARCH / DRAFT — static source inspection only; no tests executed.
Source baseline: main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
Scope: three uncovered matrix declarations, Statistics distribution/test handlers, Python AST analysis, plus initial A3/regulated-domain registration review.

## 1. Executive findings

The first source-level handler audit found meaningful safeguards and several gaps requiring further evidence. The code is more than placeholder registration: Chemistry uses RDKit/ChemPy/SymPy/Cantera paths, Statistics uses bounded numerical validation and SciPy, and Python static analysis parses AST without executing learner code.

However, source-level guards do not prove deployment resource safety, complete schema validity, scientific correctness, or independent oracle coverage. This document deliberately does not call these capabilities production-ready.

## 2. Chemistry — three declarations missing from the 55-case direct matrix

### 2.1 molecule_analysis
Source: src/engines/chemistry_engine.py
- Lazy import of RDKit; SMILES length is capped at 10,000 characters.
- Invalid parser result is rejected; output includes canonical SMILES, formula, molar mass, atom and bond counts.
- Risks/open questions: no explicit atom-count limit before descriptor calculation; parser pathological-input behavior and peak memory are not measured; generic exception handling returns exception type only; stereochemistry and sanitization policy need documented expectations.
- Disposition: STRUCTURED_INPUT_ONLY, A1/A2. Before admission require strict byte limit, atom/bond caps after parse, cold/warm resource benchmark, stereochemistry fixtures, independent chemistry references and a reviewed parser failure policy.
- Missing from 55-case direct matrix; add real direct and oracle cases only after the above contract is reviewed.

### 2.2 reaction_balance
- ChemPy is imported lazily; reaction side lengths are bounded to a combined maximum of 24 entries.
- It rejects empty/duplicate formulas and uses a SymPy stoichiometric matrix fallback if ChemPy is unavailable.
- Internal formula parser has a 120-character formula limit and supports nested grouping.
- Risks/open questions: string coercion occurs before formula parsing; accepted element symbols/periodic-table validity must be verified; nullspace selection intentionally rejects ambiguous solutions; SymPy matrix size/complexity needs measured bounds; output verification string is not a separate verification receipt.
- Disposition: STRUCTURED_INPUT_ONLY, A1. Require formula grammar/schema, known-element validation, exact atom/charge conservation oracle, adversarial formula tests and solver resource limits.

### 2.3 chemical_equilibrium
- Cantera is imported lazily.
- Mechanism is restricted to three built-in identifiers: gri30.yaml, h2o2.yaml and air.yaml.
- Temperature and pressure are checked finite and positive; composition must be non-empty; Cantera performs TP equilibrium.
- Risks/open questions: composition is a free-form string; the code does not explicitly check that the species are compatible with the chosen mechanism before assigning TPX; physical unit convention for pressure is atm converted to Pa; no numeric upper/lower temperature/pressure limits; solver iteration/time/memory budget not enforced; broad exception handler hides detailed failure class.
- Disposition: BLOCKED pending scientific contract, composition parser/schema, mechanism-specific species validation, temperature/pressure domain bounds, Cantera solver limits, reference equilibria and resource measurement. No learner-facing numeric result until these gates pass.

## 3. Statistics — actual handler contracts are richer than the current catalogue

Source: src/engines/statistics_engine.py

### 3.1 shared numeric vector helper
- Requires list/tuple, defaults maximum 100,000, rejects booleans and non-finite values.
- Conversion to float may still raise on malformed objects; caller paths must consistently convert this into stable error responses.
- Numeric values are not unit-tagged; measurement scale and units are caller responsibility.
- Large 100,000-element input needs byte-level and memory limits at API admission, not just element count.

### 3.2 one_sample_t_test
- Minimum 2 and maximum 100,000 values; rejects boolean population mean; validates alternative and confidence level; lazily imports SciPy.
- Returns t statistic, p-value, df, confidence interval, effect-size context and interpretation warning.
- It is a genuine declaration missing from the 55-case direct execution matrix.
- Risks/open questions: sample independence, sampling design and distributional assumptions cannot be proven by the numeric routine; extreme magnitudes can overflow intermediate calculations; SciPy version must be pinned in the receipt; confidence-interval API compatibility needs dependency-version tests.
- Disposition: STRUCTURED_INPUT_ONLY, A1/A2. Add independent SciPy/R comparison only if production handler is compared against a separately executed implementation/configuration, not merely itself. Include constant sample, tiny n, extreme values and alternative-direction fixtures.

### 3.3 probability_distribution
- Explicit allowlist of 16 distribution families; explicit operation allowlist; distribution parameter names constrained; arguments limited to 10,000; numeric booleans rejected and values checked finite; SciPy import is lazy.
- Risks/open questions: parameter constraints vary by family and must be checked completely; operation/distribution compatibility needs a full cross-product matrix; scalar/vector output shape and null boundary semantics need schema; large numeric arguments can create memory/serialization cost; result conversion and error branches need exhaustive tests.
- Disposition: BLOCKED pending exact per-family schemas and independent reference fixtures. Do not expose a generic arbitrary SciPy attribute selector.

### 3.4 hypothesis_test
- Supports one-sample/independent/paired t, Mann–Whitney, Wilcoxon, one-way ANOVA, Kruskal–Wallis, Shapiro–Wilk, chi-square goodness-of-fit/independence, Fisher exact and exact binomial tests.
- Contains useful checks for sample sizes, paired lengths, contingency shape, integer counts and alternative values.
- Risks/open questions: multiple test families have different assumptions; tests for normality, independence and expected cell counts need policy; multiple-comparison correction is not shown in the inspected handler; exact test semantics and required fields vary by family; confidence interval availability varies by test.
- Disposition: BLOCKED pending family-specific schemas, assumption disclosure, effect-size/reporting contract and independent fixtures. Do not treat a single generic hypothesis_test ID as one simple calculator.

### 3.5 descriptive_statistics, frequency_table and pearson_correlation
- Numeric list bound and finite-value checks are shared.
- Quantiles use a documented (n-1)*p interpolation convention.
- Pearson requires equal vector lengths and computes population covariance in the inspected implementation.
- Need independent fixtures for quantile convention, constant vectors, covariance convention, repeated modes, large arrays and overflow.

## 4. Computer Science — Python static analysis

Source: src/engines/python_static_analysis.py and src/engines/computer_science_engine.py
- The analyzer uses Python AST; source is never imported or executed.
- Source limit: 100,000 characters; AST node limit: 20,000; maximum reported functions/classes: 200.
- It records imports, function/class metrics, complexity and a bounded list of sensitive API calls.
- It explicitly describes findings as review indicators, not proof of safety or unsafety.
- Risks/open questions: AST parsing can still consume CPU/memory before node count is checked; deeply nested parser input may stress interpreter recursion; source characters are not identical to encoded byte size; only known call-name patterns are detected, so aliases/indirection/dynamic behavior may evade detection; findings are not a security certification.
- Disposition: BLOCKED from any code execution or security-certification claim. STRUCTURED_INPUT_ONLY for static educational analysis after API byte limit, parser worker isolation, CPU/wall-time/memory controls, recursion tests and false-positive/false-negative evaluation.
- Explicitly forbid running learner code in the API process. This capability is static inspection only.

## 5. A3 subject registrations — scope boundary

The shared registration function provides:
- Law: citation completeness and IRAC structure checks;
- Health & Sports Science: session-RPE and weekly training load summaries;
- Psychology: Likert scoring and Cronbach alpha;
- Finance: ratio calculations.

These are deterministic supplied-input calculations. They do not validate legal authority, diagnose a condition, assess injury risk, or establish psychometric validity by themselves. Their output must state the descriptive scope and limitations. A3 does not mean the handler is inherently unsafe; it means product release needs elevated policy/review and restricted claims.

## 6. Immediate test requirements from this audit

1. Add no dummy cases. Create source-grounded tests for molecule_analysis, chemical_equilibrium and one_sample_t_test only after the missing schema decisions are recorded.
2. Chemistry: invalid SMILES, oversized source, excessive atom count, unknown species, nested/invalid formulas, duplicate formula, ambiguous reaction, incompatible mechanism species, thermodynamic extremes and Cantera unavailable.
3. Statistics: boolean/NaN/infinity, empty/singleton/constant samples, unequal paired arrays, huge values, unsupported distribution/operation, missing parameters, boundary quantiles and each hypothesis-test family.
4. Python AST: syntax errors, source bytes over limit, deep nesting, AST node overflow, long identifiers, alias-based dangerous calls and bounded report truncation.
5. For each failure, assert stable status/error and no traceback/secret leakage.
6. Run resource tests in an isolated worker/staging environment; static source inspection is not resource measurement.

## 7. Status and next work

This is a partial handler-level audit of priority files, not yet the full 58-handler review. Source files were inspected; tests were not executed. No code, test, dependency, database, migration, PR, merge or deployment changed.

Next Batch 207: continue the 58-capability source audit across the remaining 22+ engine implementations, prioritizing the shared 31-capability registration handlers and their edge cases, then reconcile each finding against the routing/schema/assurance register.
