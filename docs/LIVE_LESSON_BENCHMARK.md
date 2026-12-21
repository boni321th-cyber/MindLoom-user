# Live 25-subject lesson sequence benchmark

## Purpose

This is a real-provider evaluation of the shared AIEngine.generate_lesson path. It is not a simulation of 25 independent subject engines. The 25 subject names are request contexts; the report explicitly records that the subject-specific engine was not executed by this benchmark.

## Coverage

- 215 live Groq lesson requests.
- 25 registered subject contexts.
- 11 prompts each for the original ten contexts and 7 prompts each for the additional fifteen.
- English and Bengali output are both exercised across every subject.
- One Bengali-output stress prompt per subject targets notation, formulae, numerals, units, technical terms or domain-specific reading.
- Prompts are ephemeral evaluation inputs; they are not added to curriculum, knowledge files or learner records.
- Requests run sequentially to avoid a benchmark itself creating a burst of provider concurrency.

## Mechanical pass criteria

For every step, the report checks:

1. A sequence exists and contains 1–12 units.
2. Every unit has non-empty bounded write, pronounce and explain strings.
3. Joining write units reconstructs the step's board content after whitespace normalization.
4. explain is not a verbatim copy of either write or pronounce.
5. Each lesson has at least three steps.

A live case passes only if generation returns a lesson and every step passes the sequence checks. The workflow exits non-zero if any of the 215 cases fails. It uploads the JSON report even when the benchmark fails. The report also captures each attempted Groq model and its outcome, so a later fallback model cannot hide a rejected first-model response.

## What this does not prove

- A non-empty pronunciation string is not proof that a Bangladeshi learner would hear the correct pronunciation.
- A non-echo explanation is not proof of semantic correctness or good pedagogy.
- Reconstructing board text does not prove the board's claims are true.
- The shared lesson generator benchmark does not prove each registered subject engine was called or independently capable.
- It does not measure student learning gain or audio timestamp error.

The report therefore leaves human review pending. Bangladeshi educators must rate Nabanita and Pradeep separately for Bangla pronunciation, stress, prosody, pacing, code-switching and formula/unit reading. Subject specialists must review claims and explanations. Mathematics and science claims should be checked against independent oracles where suitable.

## Run

Use GitHub Actions → MindLoom core tests → Run workflow. The repository must have GROQ_API_KEY configured as an Actions secret. The benchmark job is intentionally workflow_dispatch-only, so ordinary pull-request CI does not spend provider quota.

Artifact name: mindloom-subject-topic-benchmark.

## Voice outage isolation

Voice synthesis is a separate API request from lesson generation. A regression test verifies that a generated lesson remains readable when the voice provider returns unavailable, while the voice endpoint returns an explicit 503 with a learner-facing message. This test is separate from the live Groq benchmark.
