# MindLoom Lesson Output Quality Gate

Status: research-backed design; implementation not yet started.

Branch: `quality/lesson-output-quality-gate`

## 1. Why this batch exists

The real capture runs (GitHub Actions 52909457298 and 52910250792) proved that the normal MindLoom `/api/lesson` path can produce benchmarkable artifacts and that Piper/Edge-TTS can synthesize identical narration. They also exposed quality defects that a JSON/schema validator cannot detect:

- repeated or incomplete mathematical explanations;
- unnatural Bengali word formation/pronunciation spellings;
- redundant and scientifically misleading Biology explanations;
- differences between visible board content and spoken narration;
- provisional script-based language labels being mistaken for actual language quality.

These records remain pending human review. They must not be scored or inserted into the canonical corpus.

## 2. Evidence from repository audit

The current `AIEngine._normalize` validates the structural contract (say/draw/sequence, field lengths, graph safety, and exact concatenation of sequence.write into draw.content). It does not validate Bengali grammar, repeated explanations, conceptual correctness, subject correctness, or whether say/pronounce/explain faithfully teach the displayed board.

`AIEngine._verify_grounded` runs only when reference notes are present. It checks quote presence and some lexical/numeric support; it is not an independent science or mathematics oracle.

The capture helper currently sets both `visible_text` and `spoken_text` to the concatenated narration. That loses the distinction required by the corpus schema: visible text must be extracted from the actual lesson title and per-step board content, while spoken text must remain the ordered say/pronounce/explain narration. This is a provenance/data-model defect and should be corrected before more benchmark captures.

The current route reports `engine_names` and execution status; an execution status of `executed` is not proof that the subject result was independently validated. Do not label an engine execution as verification.

## 3. Research findings that shape the design

1. **TTS quality is multidimensional, not one MOS score.** “Beyond Naturalness: Probing Automated Text-To-Speech Evaluators on Linguistically Grounded Dimensions” (2026) reports that MOS predictors can collapse toward acoustic quality and Audio-LLM judges detect only selected dimensions. The study uses trained linguist annotations across ten dimensions. MindLoom must keep pronunciation, intelligibility, prosody, lexical stress, language consistency and content fidelity separate; automated scores cannot replace native-speaker review.
   - https://scispace.com/papers/beyond-naturalness-probing-automated-text-to-speech-gudo65nr9m94

2. **Complex text exposes failures hidden by simple sentences.** “Complex-Text Robustness Evaluation and Failure Diagnosis for Low-Resource Multilingual Text-to-Speech” (2026) tests numbers/dates, named entities, long text, code-switching and punctuation; it uses CER, language-ID accuracy and duration-abnormality diagnostics, plus manual failure inspection. Its evaluated languages are not Bangla, so transfer the evaluation method, not its language-specific results.
   - https://scispace.com/papers/complex-text-robustness-evaluation-and-failure-diagnosis-for-pfdfn6hc6xjj

3. **Bangla TTS needs both objective and native-listener evaluation.** “Bangla TTS Performance Evaluation: A Benchmark Study on Synthesized Speech Quality and Intelligibility” (2026) describes MCD, Mel-MSE, PER, WER, SNR and real-time factor alongside native Bangla MOS/intelligibility assessment. Do not use acoustic metrics as a substitute for linguistic review.
   - https://scispace.com/papers/bangla-tts-performance-evaluation-a-benchmark-study-on-gbtol1dx0oap

4. **STEM content needs deterministic checks where possible.** “Automating Quality Control: A Framework for Evaluating ChatGPT-Generated Calculus Exercises in Engineering Education” (2026) combines SymPy/Wolfram symbolic checks with expert scoring for relevance and cognitive alignment, plus clarity and safety checks. “Don't Trust: Verify” (2024) demonstrates formal verification/autoformalization for quantitative reasoning. MindLoom should use the existing subject engines and installed libraries as independent oracles where applicable, not add a second LLM and call it ground truth.
   - https://scispace.com/papers/automating-quality-control-a-framework-for-evaluating-zshfd5sruzpp
   - https://scispace.com/papers/don-t-trust-verify-grounding-llm-quantitative-reasoning-with-55ilycgxgd

5. **Pedagogical correctness is broader than factual correctness.** EduEVAL-DB (2026) uses teacher-reviewed risk dimensions including factual correctness, explanatory depth, relevance, learner-level fit and bias. “The Socratic Trap” (2026) shows that fluent, authoritative explanations can still contain hidden conceptual flaws under adversarial prompting. These support a separate pedagogy/correctness review; they do not justify relying on an LLM-as-judge alone.
   - https://scispace.com/papers/edueval-db-a-role-based-dataset-for-pedagogical-risk-jmdn0wppvf9u
   - https://scispace.com/papers/the-socratic-trap-benchmarking-the-capacity-of-large-disbim7k8se3

## 4. Proposed quality-gate layers

### Layer A — Artifact integrity and provenance (deterministic)

- Extract `visible_text` from the exact lesson title and `draw.content` values.
- Extract `spoken_text` from the exact ordered `say`, `pronounce`, and `explain` values.
- Keep both strings distinct and hash the original complete lesson object.
- Verify requested subject, routed subject, model, API version, generator revision, execution status and timestamp are present.
- Record engine execution separately from independent verification.
- Reject incomplete/mismatched provenance; do not synthesize missing fields.

### Layer B — Structural and linguistic risk checks (deterministic, conservative)

- Keep the existing sequence-to-board exactness check.
- Detect exact repeated sentences/clauses and suspicious repeated n-grams; flag, do not silently rewrite.
- Detect empty, extremely short, truncated or malformed speech spans.
- Measure Bengali/Latin script proportions and code-switch spans without assuming that Latin text is wrong (technical terms, names, variables and units may be valid).
- Detect suspicious token shapes and number/formula patterns for human review.
- Do not claim script detection proves Bengali grammar, pronunciation or semantic language identity.
- Preserve source offsets; any normalization that changes spoken text must have a reversible source map.

### Layer C — Subject-specific independent checks

- Mathematics: parse and verify supported symbolic transformations with existing SymPy/Z3 or subject-engine oracle; verify numerical substitutions and final answers. Reject only when an oracle can establish a contradiction; unsupported forms remain `needs_review`.
- Physics: check dimensions/units and supported numerical calculations with existing Pint/SymPy adapters; do not infer conceptual truth from dimensional validity alone.
- Chemistry: validate supported formula/stoichiometry operations using existing chemistry adapters; cite external references or mark factual claims unverified.
- Biology and other descriptive subjects: use trusted course material or authoritative external references for claims; no generic string heuristic can establish scientific correctness. Keep unsupported claims pending review.
- Computer Science: execute or statically inspect supported code/algorithm traces in a bounded sandbox; test invariants and edge cases. Do not mark algorithm explanations correct from syntax alone.

No new heavy dependency is justified in this batch. Reuse existing subject engines and optional libraries lazily.

### Layer D — Pedagogical risk review

Assess each lesson separately for:
- factual/conceptual correctness;
- explanatory completeness and logical transitions;
- relevance to the student's question;
- learner-level suitability;
- one main idea per step;
- no unexplained jumps, contradictions, circular wording or answer leakage in practice questions;
- consistency between board and spoken explanation.

A model-based reviewer may propose flags but cannot clear a lesson by itself. Preserve review state and reasons; native Bengali/domain expert review is required for scored corpus admission.

### Layer E — Voice and alignment readiness

- Run provider synthesis only on unchanged narration.
- Track source-text hash per provider and verify identical hashes.
- Measure audio integrity, duration, latency/real-time factor and alignment coverage.
- Report language-switch windows and pronunciation-risk segments separately.
- Use native Bengali blind listening for pronunciation, intelligibility, code-switch fluency and teacher-like delivery.
- Keep each dimension independent; do not collapse into a single winner score until rating reliability and sample size are established.

## 5. Acceptance policy

- `accepted_for_smoke_test`: structurally valid and provenance-complete; may be sent to providers, but not scored.
- `pending_human_review`: no known deterministic contradiction, but language, pedagogy or factual claims are not verified.
- `rejected`: a deterministic contradiction, malformed provenance, broken board/narration contract or confirmed factual error exists.
- `reviewed_for_corpus`: requires native Bangladesh Bengali review and subject-domain review, plus recorded review metadata. Only this state can enter the frozen benchmark corpus.

Do not auto-promote from `pending_human_review` to `reviewed_for_corpus`. Do not repair the stored source narration after synthesis; create a new lesson artifact and new provenance hash if the generator changes.

## 6. Implementation order

1. Correct capture provenance: separate visible board text from spoken narration; add contract tests. (Implemented in `capture_mindloom_lessons.py` and `tests/test_voice_benchmark_capture.py`; CI run pending.)
2. Add deterministic repetition/structure risk flags without silently rewriting content.
3. Add Mathematics and Physics oracle checks only for already-supported representations; expose `verified`, `needs_review` or `rejected` distinctly.
4. Extend capture manifest to report each gate and reason while keeping original artifact immutable.
5. Re-run real MindLoom lesson generation for four subjects; compare outputs against the previous artifact.
6. Obtain native Bengali and subject-expert review before corpus admission.
7. Only after this, use reviewed narration for the TTS provider quality comparison.

## 7. Explicit non-goals

- No hand-written narration or synthetic benchmark records.
- No automatic Bengali rewriting or pronunciation spelling correction.
- No claim that an LLM judge, script ratio, TTS MOS, or provider success proves lesson quality.
- No fabricated independent oracle for Biology or descriptive subjects.
- No new heavyweight dependency without a measured capability gap.
- No change to production model order, TTS provider defaults, deployment or user-facing lesson behavior in the provenance-fix batch.
