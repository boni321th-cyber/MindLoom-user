# Live 25-subject lesson sequence benchmark

## Purpose

This is a real-provider evaluation of the shared AIEngine.generate_lesson path. It is not a simulation of 25 independent subject engines. The 25 subject names are request contexts; the report explicitly records that the subject-specific engine was not executed by this benchmark.

## Coverage

- 215 prompts in the full live Groq corpus; the default workflow pilot selects one core question per subject (25 requests total).
- Set `cases_per_subject=2` to retain the first core question plus the final Bengali notation/number/unit stress case for each subject (50 total); set `cases_per_subject=0` in workflow dispatch to select all 215 prompts.
- 25 registered subject contexts.
- 11 prompts each for the original ten contexts and 7 prompts each for the additional fifteen.
- In the full corpus, English and Bengali output are both exercised across every subject; the selected pilot's exact language counts are recorded in `language_distribution`.
- One Bengali-output stress prompt per subject targets notation, formulae, numerals, units, technical terms or domain-specific reading.
- Prompts are ephemeral evaluation inputs; they are not added to curriculum, knowledge files or learner records.
- Requests run sequentially to avoid a benchmark itself creating a burst of provider concurrency.

## Mechanical pass criteria

For every lesson and step, the report checks:

1. The lesson has exactly 8 beginner, 6 intermediate or 5 advanced steps, and the final step contains one practice question.
2. Each step has 1–4 ordered units; a multi-token board line must have at least two units.
3. Each write unit contains at most three tokens, so a full board line cannot be revealed as one oversized unit.
4. Every unit has non-empty bounded write, pronounce and explain strings; explain is not a verbatim copy of write or pronounce.
5. A single written token spoken as one word may use the deterministic one-to-one mapping. If write or pronounce has multiple words, a valid explicit semantic reveal map is required.
6. Joining write units reconstructs the step's board content after whitespace normalization.

A unit may omit `reveal` only when one written token is spoken as exactly one word and deterministic one-to-one alignment is unambiguous. Every multi-token write or multi-word pronunciation requires an explicit semantic `reveal` map from spoken word(s) to board fragments. Missing required maps and supplied invalid maps both fail the step contract. The report counts valid, missing and invalid maps separately from lesson-generation pass rate.

A live case passes only if generation returns a lesson and every step passes the sequence checks. The default 25-case pilot exits non-zero if any selected case fails; set `cases_per_subject=2` to add each subject's Bengali notation/unit stress case (50 total), or `0` to run the full 215-case corpus. It uploads the JSON report even when the benchmark fails. The report also captures each attempted Groq model and its outcome, so a later fallback model cannot hide a rejected first-model response. A lesson is not counted as complete unless both the exact level/recap/practice structure and the granular board-writing contract pass.

## What this does not prove

- A non-empty pronunciation string is not proof that a Bangladeshi learner would hear the correct pronunciation.
- A non-echo explanation is not proof of semantic correctness or good pedagogy.
- Reconstructing board text does not prove the board's claims are true.
- The shared lesson generator benchmark does not prove each registered subject engine was called or independently capable.
- It does not measure student learning gain or audio timestamp error.

The report therefore leaves human review pending. Bangladeshi educators must rate Nabanita and Pradeep separately for Bangla pronunciation, stress, prosody, pacing, code-switching and formula/unit reading. Subject specialists must review claims and explanations. Mathematics and science claims should be checked against independent oracles where suitable.

## Run

Use GitHub Actions → MindLoom core tests → Run workflow. The repository must have GROQ_API_KEY configured as an Actions secret. By default the workflow selects two prompts per subject (the first core question and the final Bengali notation/unit stress case). Set `cases_per_subject=0` for the full corpus, or provide a smaller positive value for a bounded pilot. The benchmark runs on manual workflow_dispatch or a push to a `quality/**` or `work/**` branch whose commit message includes `[run-subject-benchmark]`; ordinary pull-request CI does not spend provider quota.

Artifact name: mindloom-subject-topic-benchmark.

## Voice outage isolation

Voice synthesis is a separate API request from lesson generation. Regression tests verify that a generated lesson remains readable when voice-job creation fails: the text-only path reveals one board unit and its explanation at a time, while the voice endpoint returns an explicit 503 with a learner-facing message. This test is separate from the live Groq benchmark.


## Model-aware budgets, quota scheduling and resumable checkpoints

The benchmark now uses a per-model output-token budget rather than sending the same level budget to every model. Defaults were raised after run 52914126512 showed universal truncation under the previous caps. The prompt uses compact aliases and requires explicit semantic reveal maps only where a deterministic one-to-one mapping would be unsafe. Current defaults are:

| Model | Beginner | Intermediate | Advanced |
|---|---:|---:|---:|
| openai/gpt-oss-120b | 3,500 | 3,300 | 3,000 |
| openai/gpt-oss-20b | 3,000 | 2,800 | 2,500 |
| qwen/qwen3.8-27b | 900 | 900 | 900 |

Qwen's per-request cap is 900 tokens (hard ceiling 1,000) to stay below the account's observed output-token/minute limit. When a response ends with `finish_reason=length`, MindLoom continues the same JSON in at most two additional 900-token requests; each continuation passes through the same 60-second provider pacer and shared TPM envelope. This allows up to 2,700 output tokens without sending a single oversized request. If the model restarts the JSON instead of continuing at the cursor, the newer fragment replaces the partial response; suffix/prefix overlaps are de-duplicated. Fragment lengths and continuation modes are recorded without persisting raw output fragments. Qwen additionally receives a compact-output instruction (one board token and one sequence unit per step, while preserving the full required step count and spoken teaching sentence); an identical repeated fragment is detected by content hash and stops further continuation immediately. If the continuation remains incomplete, the lesson fails closed. The prompt now asks for compact JSON aliases (`s/d/q`, `w/p/e`, optional `r`) which the server normalizes back to the same canonical lesson shape; no teaching-sequence requirements are removed. These are request caps, not a guarantee that a model will finish within the cap. A truncated response remains a failed contract case; validation is not weakened. Operators may override known model budgets with the Actions repository variable `MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS`, containing a JSON object keyed by the exact model IDs. Only known model IDs and integer values from 256 through each model's hard output ceiling are accepted.

Requests remain strictly sequential (concurrency 1), with a 60-second minimum between live lesson requests to stay below the observed account TPM ceiling. Groq documents organization-level RPM/RPD/TPM/TPD limits and optional separate ITPM/OTPM limits; its Free-plan table lists 8K TPM and 200K TPD for GPT-OSS and Qwen, but the account's Limits page is authoritative: https://console.groq.com/docs/rate-limits. GPT-OSS uses `reasoning_effort=low` and Qwen uses `reasoning_effort=none`; Groq documents these model-specific settings at https://console.groq.com/docs/reasoning. This reserves more of each bounded completion budget for the actual lesson rather than optional hidden reasoning. The benchmark job has a six-hour timeout. Output-truncated attempts stop the same-request model fallback chain; a model is blocked for the remainder of the run after two full-budget truncations. Daily-quota exhaustion still permits fallback to another model because the rejected daily-quota request does not consume the completion budget. The lesson generator classifies provider failures without persisting raw exception messages. Daily-token quota failures block that model for the rest of the run while allowing fallback to other available models. Minute rate limits use the provider's `Retry-After` header when present. The runner waits only when that value is within the configured safe wait budget (default 60 seconds); if the header is absent, too long, or repeated retries are exhausted, the run stops as **incomplete** rather than guessing a delay or burning quota. A run that stops incomplete exits with code 2; a completed run with any invalid lesson exits with code 1; only all expected valid cases exits with code 0.

When a parsed model response fails the lesson contract, diagnostics mode records only bounded structure metadata (field names, step/unit counts, token/word counts and board-reconstruction status); it does not retain rejected spoken or board text. This distinguishes schema-shape failures from output truncation without placing raw generated content in benchmark artifacts. When the exact step count is present and at most four steps are invalid, the correction retry now sends only those invalid steps plus adjacent-step context and requires indexed step repairs; valid steps are preserved. Invalid JSON or a mismatched total step count still uses the bounded full-regeneration fallback.

The JSON checkpoint is an evaluation cache, not student lesson history. It stores benchmark case inputs, generated benchmark outputs, validation assessments and bounded provider-attempt metadata. It does not store API keys, raw provider exception text, student identity or learner progress. Writes are atomic after each completed case. On resume, only cases that passed the strict teaching-sequence contract are reused; failed, truncated, unavailable and malformed cases are retried. Thus the previous run's 53 passing cases can be preserved, while its 162 non-passing/incomplete cases are attempted again.

### Resume an earlier GitHub Actions run

Use **Run workflow** and enter the previous run ID in `resume_run_id`. The workflow downloads the prior `mindloom-subject-topic-benchmark` artifact and seeds the new run from its report. For a controlled pilot, provide a comma-separated subject list in `subjects` (for example `mathematics,biology,physics,bangla,computer_science`); leave it blank to run the full 25-subject corpus. Resume reuses only cases that passed the strict contract. The first earlier checkpoint used run ID `50836246532`; check its schema and prompt-version compatibility before reusing it. The workflow uploads both the human-readable report and the machine-resumable checkpoint, even if the benchmark exits non-zero.

### Failure categories

The attempt record uses bounded categories such as `daily_quota_exhausted`, `minute_token_limit`, `rate_limit`, `request_rejected`, `output_truncated`, `invalid_json` and `provider_error`. A generated lesson that fails the sequence contract remains a failed case and is eligible for retry on resume. Structural success is still not proof of factual accuracy, pronunciation quality, semantic correctness, or learning gain.

### Controlled subject pilots

The live workflow accepts an optional comma-separated `subjects` input and a `cases_per_subject` limit. A three-case subject sample keeps the first beginner/intermediate prompts plus the final Bengali notation/unit stress case, covering all three levels while sharply reducing provider spend. For example, `--subjects mathematics,biology,physics,bangla,computer_science --cases-per-subject 3` runs 15 prompts across five subject contexts; omitting the limit runs every prompt for the selected subjects. Leaving subjects blank selects all 25 engines. The controlled push-triggered branch `quality/pilot-five-subjects` defaults to these five subjects and three cases per subject. The report records the selected contexts and per-subject case limit, and still distinguishes shared lesson generation from actual per-engine capability execution.

## Recorded live-run failure and remediation (2026-12-31)

Run [52914126512](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52914126512) attempted 90 of 215 cases before the quota-safe runner paused. All 90 attempted generations were rejected as output-truncated across the configured fallback models; no case passed the sequence contract. This is a failed/incomplete benchmark, not a teaching-quality score. The report showed that the previous completion caps were insufficient for the then-current structured lesson output. The model policy was subsequently changed to use low/none reasoning effort and larger completion budgets. The rerun [52980973762](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52980973762) completed incomplete after 10 attempted cases: 0 valid lessons, 8 GPT-OSS invalid-contract rejections, 2 Qwen output truncations, then daily quota exhaustion on both GPT-OSS models. It did not establish teaching quality.

## Second live-run result after completion-budget change (2026-12-31)

Run [52991760801](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52991760801) started the 215-case, 25-subject corpus but paused after two cases. Neither case produced a valid lesson. Both GPT-OSS models were blocked by the provider's daily token quota (the sanitized provider diagnostics reported approximately 199,869/200,000 and 198,318/200,000 tokens already used). Qwen then returned output-truncated responses at MindLoom's 1,000-token completion cap twice. The runner correctly paused rather than continuing to spend requests against exhausted models. The report contains 2 attempted cases, 0 generated lessons, 0 sequence-contract passes and 213 pending cases.

This run does **not** establish a teaching-quality score and does not prove the budget remediation successful: GPT-OSS was unavailable due daily quota, while Qwen's MindLoom-imposed 1,000-token cap was too small for the current full sequence contract. The single-request cap has since been reduced to 900 tokens, with up to two separately paced continuations, and the default workflow has been bounded to a 25-case pilot (one core question per subject). The next run must test the bounded 900-token continuation strategy against all 25 contexts. Run [52995168319](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52995168319) attempted two of the 25 pilot cases (one English Biology case and one Bengali Chemistry case), generated zero valid lessons, and paused with 23 pending. Both GPT-OSS models were daily-quota blocked; Qwen hit `output_truncated` twice after two continuation requests per case. This is not a completed teaching benchmark. The continuation code now detects restarted JSON fragments, removes overlapping text, and accepts a complete JSON object even if the provider reports a length stop; that refinement still needs a new live test. A fresh 25-case pilot is now triggered after the recorded quota retry window, using this revised continuation logic. Run [52999339432](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52999339432) again attempted two cases and produced zero valid lessons. GPT-OSS had already used 198,933/200,000 and 198,887/200,000 daily tokens (provider retry-after 283s and 818s). Qwen returned restarted fragments of 3,035 and 2,122 characters on both continuation attempts, so the duplicate-avoidance logic correctly replaced rather than concatenated them but could not complete the JSON. The current Qwen-specific compact one-board-token-per-step prompt and immediate stop on an identical repeated fragment are new remediation and still require live validation. The next automatic pilot uses one core question per subject (25 cases), with English/Bengali alternating across subjects; a two-case-per-subject run adds the Bengali stress case. Run [52993403717](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52993403717) then attempted zero cases: both GPT-OSS models were daily-quota blocked and the 3,000-token Qwen request was rejected by the account's minute-token limit. This is why the current code keeps Qwen requests at 900 tokens and continues JSON across paced requests; that continuation path still requires a fresh live result. Do not count the 213 pending cases as failures or silently treat the run as a completed 25-subject evaluation.
