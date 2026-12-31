# Subject-engine execution matrix

## Scope

This matrix tests real calls through `GlobalCore.route`, not just module
imports or subject registration. The test inputs are temporary fixtures and
are not stored as curriculum, source passages, or learner records.

## Implemented capability execution

The integration matrix now exercises 58 deterministic capability calls across
all 25 registered subject engines. The matrix includes the three new
Mathematics capabilities described below, alongside the existing cross-domain
and subject-specific tools:

- Mathematics: polynomial equation solving, bounded exact linear algebra, AST-restricted symbolic calculus and bounded scalar first-order numerical ODE.
- Accounting & Finance: financial ratios and straight-line depreciation.
- Arts & Design: WCAG contrast and HSL colour harmonies.
- Business & Management: break-even, simplified unit economics and discounted cash flow (NPV).
- Engineering: axial-member mechanics and simply supported beam response under a central point load.
- Health & Sports Science: session-RPE load and seven-day monotony/strain summaries.
- History: source-attributed chronology sorting and calendar interval arithmetic.
- Law: citation-field completeness and IRAC structure checks.
- Philosophy & Ethics: argument structure and bounded propositional truth tables.
- Political Science: D'Hondt and Hamilton largest-remainder seat allocation.
- Psychology: Likert scoring and Cronbach's alpha from supplied response matrices.
- Sociology & Anthropology: categorical cross-tabulation and Shannon diversity.

The additional domain handlers are implemented in
`src/engines/cross_discipline_capabilities.py` and registered by the relevant
subject engine. Their inputs are supplied at call time; no example topic,
historical event, legal authority, psychological instrument, learner data or
curriculum is bundled into engine state.

A passing call proves only that the deterministic handler produced a result
for its test fixture. It does not prove complete subject expertise, legal
validity, clinical interpretation, engineering design approval, causal
inference, historical truth or pedagogical quality. Each tool returns
scope-specific assumptions and limitations.

## Explicitly unimplemented capability behaviour

These eleven engines now have at least one dedicated domain-specific
deterministic capability. This does not mean they are complete sector-wide
expert systems. Any unregistered capability in any subject still returns
`build_required` with `approval_required`; no tool is invented at runtime.
Source retrieval without approved passages still returns no evidence.

## Subject routing and shared RAG execution (2026-12-31)

All 25 subject engines expose the shared `domain_query` capability. An
explicit subject selection in `POST /api/lesson` routes through
`TaskPlanner` and `ExecutionOrchestrator` to `GlobalCore.route` before
the shared lesson generator runs. The API integration regression iterates all
25 registered engines and verifies that the selected engine's domain query
appears in the teacher's validated engine context.

The shared persistent RAG store is initialized lazily and reused within the
process. Subject engines use subject-scoped retrieval; they do not create
separate database schemas or load subject-specific corpora. If no approved
passage matches, the engine returns `no_approved_evidence`; it does not
manufacture citations or silently approve uploaded material.

This verifies routing and bounded retrieval integration, not that every
subject has an adequate approved knowledge corpus or that generated teaching
is factually correct.

## Capability runtime admission

Each subject capability now declares a canonical `CapabilityResourceProfile`
through `CapabilitySpec`. The default guard bounds JSON input/output bytes,
nesting depth, node count and string length before/after handler execution.
Handlers also pass through a process-wide six-slot admission semaphore and a
per-capability two-slot semaphore. The limits are included in the capability
manifest and its hash; oversized inputs are rejected before lazy adapter loading.

These are process-local structural and concurrency limits, not hard CPU/RAM
budgets. Synchronous handler deadlines, cancellation propagation and process
isolation remain unimplemented and must not be inferred from the profile. The shared `EngineRegistry` callables now use the same process-wide and per-capability admission primitives. The opt-in `Capability resource profile` workflow measures the real matrix and oracle calls (wall/CPU time, Python allocation deltas, JSON sizes and coverage) and uploads an evidence artifact; native-library memory is explicitly outside `tracemalloc` coverage.


## How to run

```powershell
python -m unittest tests.test_subject_engine_capability_matrix -v
```

Optional scientific libraries remain optional and are loaded lazily by the
relevant capability. The matrix uses the deterministic reaction-balancing path
and SciPy-backed Statistics operations, which CI must provision through its
optional science dependencies.

## What this does not establish

- It does not test every input boundary for every handler; each capability
  still needs dedicated unit, property-based and reference-value tests.
- It does not measure factual accuracy of generated explanations.
- The live Groq teaching benchmark calls the shared AIEngine with 25 subject
  contexts and does not execute subject handlers; the separate API integration
  regression verifies explicit subject routing through GlobalCore.
- It does not establish production performance or learner learning gain.


## Edge-case hardening (2026-12-16)

A focused regression audit found three correctness gaps in implemented tools:

- Biology DNA analysis previously converted arbitrary input objects to strings.
  It now accepts text only, preventing lists/numbers/dictionaries from silently
  becoming pseudo-sequences. RNA U-to-T normalization and ambiguous N handling
  remain explicit.
- Music MIDI conversion previously truncated fractional note values via
  `int()` (for example, 69.5 could be reported as MIDI note 69). It now
  requires an exactly integer-valued finite note before range checking.
- Electronics Ohm's-law solving previously allowed zero or negative resistance
  to be derived from voltage/current pairs. The derived resistance must now be
  strictly positive, consistent with the declared passive-resistor model.

Regression tests cover malformed types, fractional and non-finite MIDI values,
RNA normalization, ambiguous bases and positive/invalid derived resistance.


## Strict input-contract regression batch (2026-12-16)

A further audit found that the Mathematics wrapper and the symbolic solver
silently converted non-text equations into strings. The ICT Boolean-expression
handler did the same for arbitrary objects. These conversions can obscure
caller bugs and create misleading error behavior. Both layers of the
Mathematics path now require an actual string, and the ICT expression parser
also requires text before tokenization. Valid equation solving and truth-table
evaluation remain covered by positive regression cases.

Tests: `tests/test_engine_input_contracts.py`. These checks use ephemeral
invalid values only and add no stored examples, topics or curriculum.


## Cross-engine contract and source-ingestion hardening (2026-12-16)

A shared-base audit found that passage ingestion and PDF-page ingestion were
silently stringifying arbitrary caller values. This could turn structured
objects or invalid page metadata into plausible-looking source records.
All 25 subject engines inherit the affected source-grounded lifecycle, so the
fix is shared rather than duplicated in each wrapper.

Changes:
- Source passage IDs, text, title, locator and optional provenance fields now
  require actual text values and have explicit size bounds.
- A single ingestion batch is capped at 1,000 passages; each passage text is
  capped at 200,000 characters.
- PDF ingestion rejects non-text titles, hashes, subjects and page content;
  boolean page numbers are rejected even though Python treats bool as int.
- Original filename provenance is now preserved in stored passage metadata.
- Capability declarations validate typed specs, normalized text IDs,
  descriptions, required-field tuples, duplicate fields and versions.
- Capability execution/planning rejects non-text capability IDs rather than
  stringifying arbitrary values. Registration remains lazy and unsupported
  capabilities still require an approved build proposal.

Tests cover all 25 engines' shared query contract and manifest, malformed source
records, PDF page boundaries, and strict capability metadata. Test passages
are ephemeral and never become seeded curriculum or learner data.


## Eleven-discipline capability batch (2026-12-16)

Added deterministic, input-driven tools for Accounting & Finance, Arts &
Design, Business & Management, Engineering, Health & Sports Science, History,
Law, Philosophy & Ethics, Political Science, Psychology, and Sociology &
Anthropology. The new test module checks reference values, boundaries,
malformed inputs, scope warnings, lazy registration and fail-closed unknown
capabilities. The full matrix now covers all 25 engines. These tools are
bounded computational aids, not claims of sector-wide expert coverage.


## Expanded domain capability batch (2026-12-17)

Eight additional deterministic capabilities were added:
straight-line depreciation, HSL colour harmony generation, discounted cash
flow (NPV), simply supported beam central-load response, propositional logic
truth tables, Hamilton largest-remainder seat allocation, Cronbach's alpha,
and Shannon diversity. Dedicated tests cover reference values, invalid
inputs, parser rejection of executable-looking strings, degenerate
psychometric matrices, and allocation boundaries.

Additional numerical hardening includes explicit zero-churn LTV status,
integer vote-count validation, WCAG AAA large-text threshold reporting and
finite-result checks for financial ratios. These remain bounded tools rather
than complete domain expertise.


Three further capabilities were added to the remaining Health & Sports Science,
History and Law engines: seven-day training-load monotony/strain, timeline
interval arithmetic, and IRAC section completeness. Their output is explicitly
descriptive/structural and does not diagnose, establish historical facts or
assess legal correctness.


## Eight additional quantitative and reasoning capabilities (2026-12-17)

The eight previously expanded disciplines now include one more bounded tool each:
- Accounting & Finance: cash-conversion-cycle component days from supplied average balances and period totals.
- Arts & Design: multi-foreground WCAG text-contrast audit against one supplied background.
- Business & Management: inventory turnover and days inventory outstanding.
- Engineering: one-dimensional linear thermal expansion/contraction.
- Philosophy & Ethics: truth-functional argument-validity testing with explicit counterexamples.
- Political Science: voter turnout and valid-ballot percentages from supplied counts.
- Psychology: population z-score standardization for a supplied observation set.
- Sociology & Anthropology: finite-population Gini coefficient for supplied nonnegative observations.

Each capability is deterministic and input-driven. Tests include reference values, malformed values and degenerate boundaries. Outputs remain descriptive or mathematical: they do not verify election data, establish legal/clinical conclusions, certify engineering designs, or explain social causes. No sample curriculum or learner records are stored.

The 2026-12-31 Mathematics expansion adds three calls to this executable matrix, bringing its total to 58 across all 25 engines.


## 200-case engine regression suite (2026-12-17)

Added `tests/test_engine_regression_200.py` with exactly 200 independently
discovered unittest methods (25 cases per capability) across eight deterministic
tools: cash-conversion-cycle calculations, palette contrast audit, inventory
turnover, thermal expansion, propositional argument validity, voter turnout,
z-score standardization and Gini coefficient.

Coverage uses independently calculated expected values, a single-colour
contrast oracle, formal-validity/counterexample assertions, zero-ballot
handling, and statistical centering/unit-variance invariants. Each case is a
separate test method, so CI reports failures individually. All inputs are
generated in memory; no chapters, sample curriculum, learner records or
persistent test datasets are created. These tests validate the covered
implementations and do not establish professional or sector-wide expertise.


## Metamorphic property tests (2026-12-17)

Added `tests/test_engine_metamorphic_properties.py` with 40 related-input checks across eight subject capabilities. These tests check mathematical invariants under scaling, translation, permutation, input-order changes and foreground/background swaps. This catches classes of defects that a single expected-value fixture can miss. All test data is generated in memory; no curriculum or learner records are created. These checks supplement, rather than replace, independent reference-value and expert review.

## Writing and voice integration coverage (2026-12-17)

Nine new deterministic tests in `tests/test_writing_voice_integration.py` exercise structured Bengali/English response blocks and the shared lesson pipeline that connects spoken narration to handwriting/board text. They verify separate audio for expanded explanations, preservation of written lesson content when audio generation fails, and rejection of malformed lesson payloads. A fake local provider is used for integration-contract tests; external Edge TTS audio quality, pronunciation, latency and real playback remain unverified. Existing voice reliability tests cover language selection, text normalization, SHA-256 cache identity/reuse, and provider failure handling.

The shared lesson pipeline now routes an explicit Bengali/English `voice_language` (or `language`) to the corresponding voice, defaults to Bengali for existing payloads, and lets expanded explanations inherit or override the parent language. Unsupported language labels are rejected. Automated tests validate routing and audio/board synchronization contracts, not perceptual voice quality.

## Browser lesson narration and board synchronization

The Next.js lesson player uses a tested pure mapping helper to pair the current step's speech text with its board content and infer Bengali/English browser speech locale. Speak, pause/resume, stop and restart controls are exposed; changing steps, generating a new lesson and unmounting cancel active speech. Unsupported speech APIs and runtime playback errors are surfaced. Nine Node built-in tests run via `npm run test:voice` in CI. This validates the mapping contract, not actual speaker output, browser-specific timing, voice availability or human-rated pronunciation. Browser speech synthesis remains a distinct path from backend Edge-TTS MP3 generation.

The general writing response contract now enforces actual text values for titles, prose, table headers/cells, list items and code-language labels, and a boolean type for `source_supported`. It rejects malformed values rather than coercing arbitrary objects into display strings. Negative tests cover these cases. This is structural validation only, not factual or pedagogical verification.

The injectable browser speech controller has regression coverage for voice selection, playback state transitions, completion, provider errors and late callbacks from canceled utterances. Late events from an older step must not reset the state or error status of the currently active step.

## Independent correctness oracle coverage (2026-12-31)

`tests/test_subject_engine_independent_oracles.py` contains 61 deterministic
tests: 59 distinct capability checks cover all 58 entries in this execution
matrix plus the separately exposed Statistics `one_sample_t_test`; two more
negative tests reject arbitrary code-execution payloads at the symbolic-calculus
and numerical-ODE parser boundaries. Each matrix capability now has at least
one independent expected-value or invariant oracle. This is not exhaustive
verification of every possible topic, external fact or generated lesson.

The Mathematics additions are deliberately bounded:
- `linear_algebra`: exact matrix rank, determinant, inverse and linear-system
  solutions for matrices up to 8x8; optional eigenvalues are limited to 5x5.
- `symbolic_calculus`: one-variable derivatives and integrals using SymPy
  behind a restricted AST allowlist; no `eval`, `exec` or SymPy string parser.
- `numerical_ode`: scalar first-order initial-value problems using SciPy
  `solve_ivp` RK45, with bounded expression syntax, input interval, tolerances,
  output samples and function-evaluation count. It is not a general system or
  stiff-ODE solver.

SymPy and SciPy remain optional and are imported only when these capabilities
are invoked. Computer Science now also exposes optional SQL AST static analysis through SQLGlot. The adapter applies a 10,000-character source limit, 40-level lexical nesting limit, 2,000-token limit, 10-statement limit and SQLGlot's parser-time 3,000-node cap. It does not execute SQL or open a database connection. SQLGlot is intentionally lenient and is not a database execution/validation engine; parser acceptance is not proof of SQL correctness or security. The optional adapter is tested separately from the 58 base capability-matrix calls.

### Implementation references

- SciPy `solve_ivp` initial-value solver and RK45 tolerance/step controls: https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html
- SymPy differentiation and integration APIs: https://docs.sympy.org/latest/tutorials/intro-tutorial/calculus.html
- Python AST expression node model used for the allowlist parser: https://docs.python.org/3/library/ast.html
- SQLGlot parser, dialect and AST API: https://sqlglot.com/sqlglot.html
- SQLGlot 30.41.0 PyPI metadata and pure-Python wheel: https://pypi.org/project/sqlglot/30.41.0/

### Optional SQL static-analysis adapter

Computer Science also declares `sql_static_analysis`, backed by SQLGlot from
`requirements-optional/computer-science.txt`. The package is pure Python and
has no runtime dependencies; it is not installed in the base API. The analyzer
reports statement/table/column shape, placeholders, and heuristic findings for
unbounded destructive statements, schema changes, multiple statements and
`SELECT *`. It never opens a database connection or executes SQL.

SQLGlot supports many SQL dialects and AST traversal, but explicitly documents
that its parser is intentionally lenient and that a successful parse does not
guarantee a target database will execute the query. MindLoom therefore reports
`parser_accepted`/static findings only and never claims database validation.
Before parsing, the adapter applies a 10,000-character source limit, a 40-level lexical nesting limit, a 2,000-token limit and a 10-statement limit. SQLGlot parsing is additionally capped at 3,000 AST nodes with `max_nodes`. The preflight scanner skips quoted strings, quoted identifiers, line/block comments and valid PostgreSQL dollar-quoted text so delimiters inside literals/comments do not inflate or bypass the bounds. The optional SQL regression suite (16 tests) runs under Python 3.12 and 3.13 in the engine-dependency audit workflow.

### SQL static-analysis design references

- SQLGlot parser API and its parser-time `max_nodes` option: https://sqlglot.com/sqlglot/parser.html
- SQLGlot parser API, including forwarding parser options through `sqlglot.parse`: https://sqlglot.com/
- SQLFluff security notes on bounding parse depth and parse-node counts: https://docs.sqlfluff.com/en/stable/usage/security.html
