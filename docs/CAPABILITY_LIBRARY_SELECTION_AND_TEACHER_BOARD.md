# Capability-level library selection and teacher board rhythm

## Why this change was needed

The old `/api/health/libraries` response was a package inventory only. It could say
that a distribution was discoverable, but it could not tell which real engine
capability imports it. The task planner also described a selected capability,
but did not expose the adapter package selected by that capability.

The lesson player already reveals complete spoken words on browser speech
boundary events. However, the lesson prompt did not strictly require one
vocabulary word, its pronunciation and its meaning to be completed before the
next word appeared. A general prompt asking for a natural teacher voice was
not enough.

## Capability-to-library policy

`src/engines/capability_library_policy.py` maps only packages that are actually
used by the named capability implementation. It uses `find_spec` for
lightweight discoverability checks and never imports, downloads or installs a
package. The subject engine remains responsible for lazy importing the adapter
only when its capability executes.

Current mapped adapters include:

| Subject capability | Package | Why it is selected |
|---|---|---|
| Mathematics: `linear_algebra`, `symbolic_calculus` | SymPy | Exact matrix and symbolic operations |
| Mathematics: `numerical_ode` | SciPy | Numerical initial-value ODE solving |
| Chemistry: `molecule_analysis` | RDKit | Molecular graph and descriptors |
| Chemistry: `reaction_balance` | ChemPy | Stoichiometric reaction balancing |
| Chemistry: `chemical_equilibrium` | Cantera | Gas-phase thermochemical equilibrium |
| Biology: `dna_translation`, `dna_sequence_analysis` | Biopython | Genetic-code translation and sequence operations |
| Physics: `unit_conversion` | Pint | Unit conversion and dimensionality |
| Statistics: `one_sample_t_test`, `hypothesis_test`, `probability_distribution` | SciPy | Statistical tests and distribution functions |
| Statistics: `ordinary_least_squares` | statsmodels | OLS inference and diagnostics |
| Astronomy: `celestial_coordinate_transform` | Astropy | Coordinate-frame transformations |
| Astronomy: `tle_satellite_observation` | Skyfield | TLE propagation and topocentric observation |
| Geography: `planar_polygon_topology` | Shapely | Planar polygon topology |
| Geography: `ellipsoidal_geodesic_distance`, `ellipsoidal_polygon_area` | GeographicLib | WGS84 ellipsoidal geodesics and polygon area |
| Electronics: `rc_low_pass_response` | SciPy | Ideal RC low-pass frequency response |
| English: `text_profile` (only with explicit supported model) | spaCy | Optional NLP tokens/entities; standard-library fallback otherwise |
| English: `word_pronunciation` | pronouncing / CMUdict | General American dictionary variants; ARPAbet converted to IPA |
| Bangla: `word_pronunciation` | Epitran | Bengali orthography-to-IPA; defaults to `ben-Beng-east` |
| Music: `music_chord_analysis` | music21 | Note spelling and chord analysis |
| Computer Science: `sql_static_analysis` | SQLGlot | SQL dialect parsing and AST inspection |

The DNA sequence-analysis adapter has a bounded standard-library fallback;
its policy therefore marks Biopython optional. DNA translation requires
Biopython. SQL static analysis parses SQL only and never executes it. A
capability without a mapped external package is not automatically missing a
library: standard-library algorithms can be the correct implementation
(e.g. Python AST analysis, number-base conversion, MIDI equal-temperament
frequency calculation and basic descriptive statistics).

The policy deliberately does not claim that all 25 subject engines use all
libraries in the catalogue. Only verified capability-to-import relationships
are listed. New mappings require inspection of the actual handler and tests.

## Runtime reporting and execution

- `library_readiness(subject)` now reports both package inventory and
  `capability_integrations`, including the package, purpose, worker location,
  whether it is required, and whether it is discoverable in this runtime.
- `ExecutionOrchestrator` attaches `library_selection` to the exact subject
  capability execution. The lesson context therefore carries the selected
  adapter status alongside the computation result.
- A missing required package is reported as unavailable by the capability
  handler; no silent substitution with an unrelated library is allowed.
- Optional fallback status is explicit. Package discoverability and successful
  execution are not accuracy certification.
- No automatic package installation occurs. Optional packages belong in the
  appropriate isolated worker dependency profile.

## Teacher-style board sequence

`AIEngine` now adds an explicit board-rhythm instruction to every lesson:
write one small concept or calculation transformation, say it, explain why it
matters, then move to the next item.

For English/Bangla vocabulary and pronunciation requests, the lesson contract
is stricter: every step contains exactly one target word. The board must show
the word alone on line one, pronunciation on line two, meaning on line three,
and may add one example on line four. The spoken explanation says the word,
pronounces it slowly, then explains its meaning before the next step starts.
IPA is used only when the model is confident; otherwise it must label an
approximate pronunciation rather than invent phonetics.

A deterministic validator rejects a vocabulary step if it contains multiple
headwords, lacks a pronunciation or meaning line, or does not say the target
word. This check runs in both streamed and non-streamed lesson generation.
It does not attempt to judge accent quality or phonetic correctness; those
still need human listening review.

## Verification

- `tests/test_capability_library_policy.py` checks selected, missing,
  optional-fallback and unmapped capability cases.
- `tests/test_library_readiness.py` checks the capability integration report.
- `tests/test_teacher_board_rhythm.py` checks the prompt instructions and
  rejects malformed word/pronunciation board entries.
- Browser speech boundary behavior remains covered by
  `e2e/production-lesson.spec.ts` and `web/tests/lesson-voice.test.mjs`.

This is a focused improvement, not a claim that every library or every lesson
is now fully integrated. The next audit should expand the verified mapping
across the remaining subject engines and test each actual handler against
independent domain references.

A selected package's status is propagated into the bounded lesson computation
context. Failed package-backed executions are retained there as failure
metadata, including the package and a bounded error name. The lesson prompt
explicitly forbids inventing a numerical result when the selected capability
failed, when a required package is unavailable, or when an installed package
cannot be imported at runtime.

## Board and narration are now separate channels

The production board previously rendered `say` (the spoken narration) as its
main paragraph and treated `draw.content` as a secondary formula block. That
made the board behave like subtitles rather than a teacher's writing surface.
The production UI now writes `draw.content` / `draw.expression` on the board
and keeps `say` in a separate optional voice-caption area.

Browser speech word-boundary events are mapped monotonically onto the board's
whitespace-delimited writing units. When browser speech is unavailable, the
fallback writes one complete board word/token at a time; it no longer types
one character at a time. For a vocabulary step, the board therefore writes
the target word, pronunciation and meaning while the corresponding spoken
explanation progresses. Neural MP3 time updates provide approximate timing,
not phoneme-level alignment; human listening QA remains necessary for exact
pronunciation timing and accent quality.

The vocabulary board validator expects explicit `উচ্চারণ:` / `Pronunciation:`
and `অর্থ:` / `Meaning:` labels. The prompt now states these exact labels
so the generated board contract and deterministic validator agree.

## Real pronunciation adapters

A separate optional profile, `requirements-optional/language-pronunciation.txt`,
installs the pronunciation packages only in the language worker:

- English `word_pronunciation` uses `pronouncing` backed by the CMU
  Pronouncing Dictionary. It preserves multiple dictionary variants and
  converts the CMU ARPAbet phonemes and stress markers to IPA. This is
  General American, not a claim about every English accent or an audio
  pronunciation assessment.
- Bangla `word_pronunciation` uses Epitran's `ben-Beng-east` mapping by
  default, with explicit `ben-Beng` and `ben-Beng-red` alternatives. It
  produces rule-based IPA from Bengali orthography. It is not a speech
  recording, dialect recognizer, or human-verified pronunciation.

The router now has an ordered-list `word_pronunciation` contract for both
English and Bangla; one word is represented as a one-item list and multiple
requested words preserve the student's order. The language board lesson uses the returned IPA from the
engine context rather than inventing an IPA string. English has a known CMUdict
fixture oracle. Bangla remains `external_reference_required` until Epitran
outputs are compared word-by-word against an independent Bangladesh Standard
Bengali IPA reference; package execution alone does not certify correctness.

The dedicated `language-pronunciation` CI job installs both real packages and
tests their actual engine dispatch. The standard API worker does not install
these optional packages by default.

## Stronger word → pronunciation → meaning contract

The original vocabulary validator checked that the board contained a headword, a pronunciation-labelled line and a meaning-labelled line, and that the headword appeared somewhere in narration. That was not enough to prove the teacher actually spoke the pronunciation and meaning.

The validator now enforces this exact board order: (1) one headword alone, (2) its `উচ্চারণ:` / `Pronunciation:` line, (3) its `অর্থ:` / `Meaning:` line, and optionally (4) one example. The spoken narration must mention the same headword and contain explicit pronunciation and meaning cues. Malformed streamed steps are rejected before being sent to the player; non-streamed lessons are rejected before display. Regression tests cover missing spoken pronunciation, missing spoken meaning and reversed board order.

This remains a structural contract, not proof that the IPA or actual spoken audio is phonetically correct. CMUdict/Epitran results must still be supplied by the selected language capability, and human listening QA is required for naturalness and exact sound.

## Pronunciation stress correction found by the real-library CI job

The CMUdict adapter was importing real dictionary entries, but its ARPAbet-to-IPA conversion placed primary/secondary stress immediately before the stressed vowel. IPA stress belongs before the stressed syllable, including its onset consonants. The converter now buffers consonants between vowels and emits the stress marker before that onset. The independent fixture `HH AH0 L OW1` therefore yields `həˈloʊ`, and `P ER1 M IH0 T` yields `ˈpɝmɪt`. This is a real pronunciation-quality correction; package discovery alone would not have caught it.
