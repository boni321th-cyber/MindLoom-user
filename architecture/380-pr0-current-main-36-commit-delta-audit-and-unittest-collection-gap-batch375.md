# PR0 Current-Main 36-Commit Delta Audit and Unittest Collection Gap — Batch 375

**Document ID:** MINDLOOM-ARCH-380  
**Research batch:** 375  
**Status:** IN_RESEARCH / DRAFT — static Git delta and test collection audit; no tests executed  
**Previous source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Current source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Current Git tree:** a14be715cb0614d1564bf00812a373df8ab0809e  
**Delta:** 36 commits ahead, 0 behind, 11 changed files  
**Parent:** Documents 370–379

---

## 1. Executive result

The main branch advanced 36 commits after the source baseline used by Batches 360–374. The change set is concentrated in AI lesson-generation/token-budget behavior, provider diagnostics, tests and the optional dependency-audit workflow.

The current source inventory is now:
- 227 Git tree entries;
- 209 blobs and 18 directories;
- 65 test_*.py modules;
- no symlinks, submodules or case-folded path collisions;
- only regular file mode 100644;
- .env.example remains the only tracked environment template; exact .env is absent.

A critical CI collection gap was found:
- tests/test_ai_engine_generation_retry.py contains six module-level test functions and no unittest.TestCase class;
- tests/test_model_output_budgets.py adds four module-level pytest-style functions using the monkeypatch fixture and no unittest.TestCase class;
- the current default unit workflow runs python -m unittest discover -s tests -v, not pytest;
- unittest imports those modules but does not collect top-level test functions;
- therefore these ten functions are not executed by the default unit-test workflow.

This means the previous "64 test modules" inventory is stale, and a module count alone overstates the tests actually collected by unittest. The default workflow needs a deliberate test-framework/collection reconciliation before PR0 can claim complete test coverage.

## 2. Exact source delta

Comparison:
- base: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- head: 9fc8cbb210a758fcd88481487e007f64ad81f6ac;
- ahead_by: 36;
- behind_by: 0;
- changed paths: 11.

| Path | Change | Delta summary |
|---|---|---|
| .github/workflows/engine-dependency-audit.yml | Modified | Contract audit now matrices Python 3.12/3.13; optional smoke has six Python/group combinations |
| api/index.py | Modified | Adds completion_budget and estimated_prompt_tokens to server-side attempt diagnostics |
| src/ai_engine.py | Modified | Reworks lesson prompt, step/sequence contract, output budgets, prompt-aware completion fitting and truncation retry behavior |
| src/ai_provider_policy.py | Modified | Adds model output ceilings, prompt-size budget fitting and provider retry-after classification |
| tests/test_ai_engine_generation_retry.py | Modified | Adds truncation test and updates prompt assertions; remains module-level pytest-style functions |
| tests/test_ai_engine_model_policy.py | Modified | Adds model budget, retry-after and prompt-aware budget unittest methods |
| tests/test_ai_engine_writing_quality.py | Modified | Updates prompt assertion for one board unit per step |
| tests/test_ai_model_compat.py | Modified | Updates Qwen output budget expectation |
| tests/test_benchmark_checkpoint.py | Modified | Updates Qwen budget bound expectation |
| tests/test_engine_lesson_context.py | Modified | Updates expected model budget values |
| tests/test_model_output_budgets.py | Added | Four top-level pytest-style functions; not collected by current unittest workflow |

The 36 commits are not 36 independent architecture changes; they form a concentrated AI generation budget/prompt adjustment series plus test and workflow updates.

## 3. Updated repository/test inventory

| Metric | Previous pinned baseline | Current main |
|---|---:|---:|
| Git tree entries | 226 | 227 |
| Blob files | 208 | 209 |
| Directories | 18 | 18 |
| test_*.py modules | 64 | 65 |
| Support modules | 3 | 3 |
| Symlinks | 0 | 0 |
| Submodules | 0 | 0 |
| Case-fold path collisions | 0 | 0 |
| Exact .env file | 0 | 0 |
| Truncated recursive tree | false | false |

The new module is tests/test_model_output_budgets.py. Fixture counts from Batch 372 remain unchanged because the new file does not create TestClient or TemporaryDirectory fixtures.

## 4. Critical unittest collection gap

### 4.1 Existing module-level functions

tests/test_ai_engine_generation_retry.py has six top-level functions:
- test_lesson_generation_retries_once_when_schema_validation_fails;
- test_truncated_output_does_not_repeat_the_large_prompt_or_raise_its_budget;
- test_bengali_lesson_prompt_requires_teacher_style_reasoning_not_symbol_reading;
- test_lesson_normalizer_rejects_raw_equations_in_spoken_fields;
- test_lesson_normalizer_accepts_verbalized_math_in_spoken_fields;
- test_lesson_normalizer_rejects_latin_variables_inside_bengali_speech.

There is no unittest.TestCase subclass in that module.

### 4.2 Newly added module-level functions

tests/test_model_output_budgets.py has four top-level functions:
- test_qwen_budget_never_exceeds_observed_1000_otpm(monkeypatch);
- test_model_budgets_are_lower_for_more_concise_levels(monkeypatch);
- test_environment_override_cannot_exceed_model_hard_ceiling(monkeypatch);
- test_invalid_and_boolean_overrides_are_ignored(monkeypatch).

These are pytest-style tests because they require pytest's monkeypatch fixture. There is no unittest.TestCase subclass.

### 4.3 Current workflow behavior

The current .github/workflows/mindloom-tests.yml unit job:
- uses Python 3.12;
- installs requirements.txt, science-core, pypdf and httpx;
- imports api.index;
- runs python -m unittest discover -s tests -v.

Python unittest discovery loads TestCase subclasses and their test methods. It does not collect bare module-level functions named test_*. Therefore:
- the two modules may be imported;
- the ten module-level functions are not invoked by unittest;
- the four monkeypatch tests are not run by the current workflow;
- no pytest command or pytest fixture execution appears in this unit job.

This is a confirmed static test-runner mismatch, not a runtime test result. Python 3.12 unittest discovery documentation describes TestCase-based module loading: https://docs.python.org/3.12/library/unittest.html

### 4.4 Required resolution before claiming full coverage

Choose one explicit strategy in a separately approved implementation batch:
1. convert the ten functions to unittest.TestCase methods and replace pytest monkeypatch fixture use with unittest.mock.patch; or
2. add a pinned pytest runner and explicitly execute pytest for those modules, while retaining unittest for the rest; or
3. migrate the complete suite to one test framework after a full compatibility audit.

Do not assume both frameworks are installed, do not rely on silent module import, and do not claim all 65 modules' tests executed until the test IDs/results prove it.

## 5. AI lesson-generation delta

### 5.1 Prompt and step policy

Current src/ai_engine.py changes:
- beginner/intermediate/advanced step ranges are now 6–8, 5–7 and 4–6;
- token defaults are 4096, 3584 and 3072;
- _level_rules now says use exactly the lower step count;
- the user prompt is substantially shorter and task-intent-specific;
- it asks for one sequence board unit per step;
- say is requested as one concise 8–14-word sentence;
- pronounce is requested at no more than eight words;
- explain is requested as one short sentence at no more than twelve words;
- lesson generation no longer repeats the same prompt with a larger budget after finish_reason=length; it moves to the next model.

### 5.2 Prompt/validator mismatch

The current prompt and local normalizer are not identical contracts:
- prompt says exactly one sequence unit per step;
- correction prompt says 1–3 sequence units;
- _normalize accepts 1–4 units;
- _normalize checks character ceilings, but does not enforce the prompt's 8–14-word say, eight-word pronounce or twelve-word explain limits;
- _normalize does not enforce exact per-level step counts; it only requires at least three and caps at fourteen.

These mismatches may allow outputs that contradict the prompt while still passing local validation. They need an independent output-contract audit; no source change is made here.

### 5.3 Pedagogy compatibility note

The new one-unit-per-step contract is more concise than the previous multi-unit sequence model. It may conflict with the product requirement for synchronized word/phrase-level board writing and pronunciation. This is a product-contract decision, not a runtime sandbox rule. It must be reviewed against the desired LessonPlayer teaching behavior before being accepted as the permanent contract.

### 5.4 Redundant prompt construction

The same intent_guidance dictionary is assigned twice consecutively in _build_prompt. The second assignment overwrites the first with identical values. This is redundant dead code, not an observed functional failure, but it should be included in the next approved cleanup review.

## 6. Provider budget and error-classification delta

### 6.1 Model ceilings

Current hard per-request completion ceilings:
- openai/gpt-oss-120b: 1800;
- openai/gpt-oss-20b: 1500;
- qwen/qwen3.8-27b: 1000.

Per-level defaults are below or equal to these ceilings. MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS overrides are accepted only for known model IDs, integer values, and values between 256 and the hard ceiling; booleans are rejected.

### 6.2 Prompt-aware fitting

fit_completion_budget:
- defaults TPM envelope to 5500;
- defaults reserve to 700;
- reads MINDLOOM_GROQ_TPM_BUDGET and MINDLOOM_GROQ_TPM_RESERVE;
- estimates prompt tokens as ceil(character_count / 2.5);
- returns zero if fewer than 256 completion tokens remain;
- never returns more than the configured model completion cap.

This is a character heuristic, not a model tokenizer. It requires calibration against real tokenizer counts for Bengali/English mixed prompts before its estimate is treated as an accurate token count. The configured per-model hard ceiling remains the primary per-request cap.

### 6.3 Retry-After finite-value edge case

classify_provider_error converts the Retry-After header to float and accepts any value >= 0. Positive infinity satisfies that comparison. The downstream user-facing retry formatter filters non-finite values, but the attempt diagnostic can still contain infinity and Python json.dumps may serialize it as non-standard JSON Infinity.

Required future fix:
- require math.isfinite(retry_after);
- impose a documented upper bound;
- represent invalid/non-finite values as None;
- add positive-infinity, NaN, negative and extremely large header cases.

### 6.4 Provider-message redaction

provider_message is capped at 240 characters and redacts patterns matching gsk_ and sk- tokens. This is not a general secret/content sanitizer. api.index prints the bounded provider_message in server logs. A provider error body could contain additional credentials, request fragments or sensitive text not matching those two patterns.

Required future review:
- prefer a strict provider error-field allowlist;
- avoid logging arbitrary provider message text unless it is sanitized;
- test additional credential formats and prompt/request leakage;
- keep provider details out of client responses.

## 7. Updated workflow delta

The engine dependency audit workflow now:
- runs contract-audit on Python 3.12 and 3.13;
- runs six optional adapter smoke combinations across Python 3.12/3.13 and science-core/chemistry/language-nlp;
- keeps a 10-minute contract-audit timeout and 25-minute optional adapter timeout;
- continues to install dependencies online before test commands;
- uses checkout/setup-python actions and concurrency cancel-in-progress.

The default mindloom-tests unit workflow remains Python 3.12 and unittest discovery. The new optional dependency matrix does not execute the two module-level test-function modules.

This workflow change is not a PR0 sandbox implementation. It still does not create a separate read-only/no-network test child.

## 8. PR0 architecture impact

The following previous findings remain valid for their original pinned source baseline, but must be revalidated against current main before implementation:
- test module count and test ID inventory;
- source tree/blob manifest;
- prompt/validator contracts;
- test fixture/nondeterminism inventory for changed test modules;
- dependency/workflow source SHA;
- current API/AIEngine import and environment behavior.

The source snapshot materializer must now pin:
- commit 9fc8cbb210a758fcd88481487e007f64ad81f6ac;
- tree a14be715cb0614d1564bf00812a373df8ab0809e;
- 227 entries / 209 blobs / 18 directories;
- 65 test modules and the exact three support modules.

Do not silently replace the previous source baseline in historical batch documents. Record the new baseline as a separate audit point and preserve old source-specific findings with their original commit identity.

## 9. Delta finding registry

- DELTA001 — source baseline advanced 36 commits without previous PR0 inventory refresh.
- DELTA002 — test module inventory increased from 64 to 65.
- DELTA003 — module-level pytest-style test functions are not collected by unittest.
- DELTA004 — six existing generation-retry functions are absent from default unittest execution.
- DELTA005 — four newly added model-budget functions are absent from default unittest execution.
- DELTA006 — prompt says one sequence unit but correction prompt/validator allow more.
- DELTA007 — prompt word-count limits are not enforced by _normalize.
- DELTA008 — exact level step count is not enforced by _normalize.
- DELTA009 — duplicated intent_guidance dictionary in _build_prompt.
- DELTA010 — character-based prompt-token estimate is not tokenizer-verified.
- DELTA011 — non-finite Retry-After can enter attempt diagnostics.
- DELTA012 — provider_message redaction only covers a narrow token pattern set.
- DELTA013 — optional dependency workflow matrix is not a hermetic PR0 child.
- DELTA014 — previous test/fixture counts need explicit current-main supersession.

## 10. Required corrections to PR0 documentation

The following historical documents should be updated with a clear current-main supersession note, while retaining their original pinned-baseline context:
- 375 (Batch 370): update 64 to 65 modules and distinguish module count from collected TestCase IDs;
- 376 (Batch 371): extend the nondeterminism inventory to the new module and note 10 functions not collected by unittest;
- 377 (Batch 372): update module scope to 65; fixture counts remain unchanged;
- 378 (Batch 373): update scope to 65 and include the collection gap in order/permutation readiness;
- Master Plan and README: set current research baseline to 9fc8cbb / a14be.

## 11. Acceptance gates

- [ ] Current commit/tree identity is recorded.
- [ ] All 36 commits and 11 changed files are accounted for.
- [ ] Current tree inventory is reconciled: 227 entries / 209 blobs / 18 directories.
- [ ] Current test module inventory is 65.
- [ ] All top-level test functions are reconciled with the actual CI test runner.
- [ ] Ten module-level test functions are explicitly marked not collected by current unittest workflow.
- [ ] Prompt/validator/correction-retry contracts are reconciled.
- [ ] New token-budget environment variables are included in deterministic environment policy.
- [ ] Retry-After finite-value handling and provider-message redaction are reviewed.
- [ ] Current dependency-audit workflow matrix is reflected in source evidence.
- [ ] Previous pinned-baseline docs remain historically accurate and are not silently rewritten.
- [ ] No test, source, workflow, dependency, runtime, database, migration, merge or deployment changes in this batch.

## 12. Next batch

**Batch 376 — PR0 Current-Main Test Collection Reconciliation and Source-Baseline Documentation Refresh.**

- Update Batches 370–373 with the current 65-module inventory and explicit unittest collection gap.
- Audit all test modules for top-level functions/classes and reconcile actual unittest-discovered TestCase IDs.
- Define a single authoritative test-runner contract for the future hermetic probe.
- Update master plan/README current baseline while preserving historical baseline notes.
- Documentation-only; no test execution or source changes.
