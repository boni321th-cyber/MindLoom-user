# Lesson output verification

## Purpose
This layer adds deterministic review signals to normal MindLoom-generated lessons. It does not rewrite generated lesson text, overwrite source artifacts, or turn a parser or lexical match into a factual correctness score.

## Checks
- Repetition: normalized exact sentence duplicates and repeated 5–7-token phrases are flagged for editorial review. Repetition can be pedagogically useful, so no automatic deletion occurs.
- Mathematics: verify_math_equation delegates to the existing bounded AST-only SymbolicMathExecutor, which uses SymPy and verifies roots by substitution. Supported scope: one-variable polynomial equations of degree 1–4. Unsupported notation is needs_review, never a pass.
- Physics: verify_physics_kinematics independently recomputes one-dimensional constant-acceleration velocity and displacement from SI inputs. It does not establish that a natural-language explanation chose the right model or assumptions.
- Biology: audit_biology_sequence independently recomputes base counts, GC percentage and reverse complement for supplied DNA strings. This verifies sequence arithmetic only, not claims about photosynthesis, physiology, organisms or causal biology.
- Computer Science: audit_computer_science_source parses Python with AST and enforces source/node bounds. It never executes submitted code and does not certify algorithmic correctness, complexity, security or edge cases.
- Evidence retrieval: the existing ClaimEvidenceAuditor reports integrity-checked source overlap, not semantic entailment or truth. Biology and CS prose claims remain human/domain-review items until a claim-specific authoritative source and independent verification path exist.

## Admission and artifact policy
Every report is review_required unless an explicitly structured computation receives a bounded deterministic check. A subject-level pass cannot be inferred from one structured calculation. Original API-generated lesson JSON and audio remain immutable; corrections must be requested as a new normal /api/lesson generation, with a fresh timestamp and lesson digest, then compared as a separate artifact. No original capture is edited in place.

## Running checks
Run: python -m unittest tests.test_lesson_output_quality -v

Do not populate the reviewed voice corpus from these tests. Corpus admission still requires native Bengali listening review and subject-domain review.
