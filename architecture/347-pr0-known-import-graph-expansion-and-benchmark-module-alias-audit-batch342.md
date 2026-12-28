# PR0 Known Import Graph Expansion, Namespace/Package Alias Collision and Test Benchmark Module De-duplication Policy — Batch 342

**Document ID:** MINDLOOM-ARCH-347  
**Research batch:** 342  
**Status:** PARTIAL — known import graph expanded; repository-wide path and runtime identity remain unverified  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 337–346

---

## 1. Executive result

This batch completes the known-path import expansion for the 63 historical CI test modules and resolves one new optional dependency manifest referenced directly by source code.

- Nine production modules discovered in Batch 341 were inspected; no additional local Python import targets were found in their source import screen.
- learning_analytics.py imports pandas, pyBKT and river lazily; source code explicitly points to requirements-optional/learning-science.txt.
- That exact manifest was fetched at the pinned commit. It declares pyBKT and river, but does not directly declare pandas.
- The optional adapter CI matrix does not include a learning-science group. tests/test_learning_analytics.py patches fake pandas/pyBKT/river modules into sys.modules, so its unit tests do not prove those real dependencies import successfully.
- The benchmark source tests/subject_topic_benchmark.py is imported under both tests.subject_topic_benchmark and bare subject_topic_benchmark in the main unittest discovery context. This is a likely same-process duplicate module identity for one source path.
- Known-path closure expands from 148 to **149 paths: 128 Python files and 21 non-Python files**.

## 2. New manifest path

| Path | Blob SHA | Content |
|---|---|---|
| requirements-optional/learning-science.txt | bee0fa6109d5e0f16f4fb3826cde8af3784e5ac8 | pyBKT>=1.5,<2; river>=0.21,<1 |

The manifest comments specify a learning-science worker using consented interaction history and state that pyBKT requires actual student response sequences, not fabricated records.

This exact manifest path is a new non-Python source-scope path. The optional-manifest set now has four confirmed paths:
- science-core.txt;
- chemistry.txt;
- language-nlp.txt;
- learning-science.txt.

This is the set of manifests directly referenced by the inspected workflows/source. It is not proof that the optional directory contains no other files.

## 3. Nine new production module import review

| Module | Import observations | New local target |
|---|---|---|
| claim_evidence_auditor.py | future annotations, hashlib, re, urllib.parse | none |
| knowledge_retriever.py | future annotations, hashlib, re, pathlib, typing | none |
| pdf_knowledge_ingestion.py | future annotations, hashlib, pathlib, typing; lazy pypdf/io | none |
| evidence_verifier.py | future annotations, hashlib, re, urllib.parse | none |
| trusted_source_retriever.py | future annotations, hashlib, json, re, time, datetime, urllib | none |
| universal_knowledge_ingestion.py | future annotations, hashlib, re, pathlib, typing | none |
| handwriting_engine.py | json | none |
| lesson_player.py | json | none |
| learning_analytics.py | math, collections, typing; lazy pandas, pyBKT, river | none |

No additional local source target was identified from these nine modules in the line-based import screen. This is not a full AST proof and does not exclude dynamic imports or unenumerated paths.

## 4. Learning analytics dependency contract

### 4.1 Source behavior

learning_analytics.py:
- imports pandas and pyBKT.models.Model inside the cohort mastery fitting function;
- converts ImportError/ModuleNotFoundError into LearningAnalyticsUnavailable;
- imports river.drift inside OnlineResponseDriftMonitor initialization;
- converts missing river into LearningAnalyticsUnavailable;
- requires explicit consent before cohort fitting and before each online update;
- expects actual learner response sequences, not fabricated records.

### 4.2 Manifest alignment

requirements-optional/learning-science.txt declares:
- pyBKT>=1.5,<2;
- river>=0.21,<1.

It does not directly declare pandas. pyBKT may bring pandas as a transitive dependency, but the manifest does not pin pandas explicitly. The dependency graph should record:
- pyBKT: DECLARED_AND_SOURCE_WIRED;
- river: DECLARED_AND_SOURCE_WIRED;
- pandas: SOURCE_IMPORT_WITHOUT_DIRECT_MANIFEST_PIN (transitive installation not proven by this file).

### 4.3 CI coverage gap

The engine-dependency-audit workflow's optional adapter matrix includes science-core, chemistry and language-nlp only. It does not include learning-science.

tests/test_learning_analytics.py installs FakeFrame, FakeModel and FakeADWIN by patching sys.modules. These are controlled test doubles and are useful for testing input/consent/error-handling behavior, but they do not prove:
- real pandas installation/import;
- real pyBKT model fitting;
- real river ADWIN import/behavior;
- Python 3.12/3.13 compatibility;
- worker resource bounds on real cohorts.

No learning-science test or benchmark was run in this batch.

## 5. Network-bound trusted-source retriever

trusted_source_retriever.py imports urllib.request.Request/urlopen at module scope and defines an injectable opener. The source limits retrieval to en.wikipedia.org and bn.wikipedia.org and has explicit query/extract/timeout bounds.

tests/test_trusted_sources.py injects a fake opener and fake response. The tests exercise deterministic response handling without requiring live network access.

Static parser requirements:
- record urllib as a standard-library import;
- record the URL/network operation as function behavior, not import-time network execution;
- do not call urlopen or any retrieval method;
- preserve the injectable opener binding;
- distinguish a test fake from a production network request.

## 6. Duplicate module identity: subject_topic_benchmark.py

### 6.1 Exact import sites

- tests/test_learning_benchmark.py imports tests.subject_topic_benchmark.
- tests/test_subject_topic_quality.py imports tests.subject_topic_benchmark and from tests import subject_topic_benchmark.
- tests/test_subject_topic_benchmark.py imports subject_topic_benchmark without the tests package prefix.
- .github/workflows/mindloom-tests.yml executes python tests/subject_topic_benchmark.py in the manual benchmark job.
- The benchmark module docstring also advertises python -m tests.subject_topic_benchmark.

### 6.2 Main discovery context

The main unit job uses unittest discover -s tests. The tests directory is the top-level directory and is on sys.path; repository root is also available to the python -m process.

Consequently:
- tests.subject_topic_benchmark resolves to tests/subject_topic_benchmark.py;
- subject_topic_benchmark can also resolve to tests/subject_topic_benchmark.py because tests is a search root.

Both spellings are imported by distinct test modules in the same discovery run. The likely result is that the same source path is loaded into two module objects under distinct sys.modules keys.

This is a static identity collision finding. No unittest discovery was run to observe runtime module objects.

### 6.3 Consequences and policy

Potential effects:
- duplicate module-level initialization;
- duplicated constants/function objects;
- separate module globals and caches;
- isinstance/class identity mismatch if classes are defined in the duplicated module;
- confusing coverage/profiling and test output attribution.

The static parser must:
- retain both module identity records;
- link them to one source path/blob;
- emit DUPLICATE_SOURCE_MODULE_IDENTITY_POSSIBLE;
- not merge module objects or claim actual simultaneous loading without runtime evidence;
- avoid executing the test suite to confirm the collision.

### 6.4 benchmark_checkpoint helper

tests/benchmark_checkpoint.py is imported by bare module name benchmark_checkpoint from:
- tests/subject_topic_benchmark.py;
- tests/test_benchmark_checkpoint.py.

No tests.benchmark_checkpoint spelling was observed in the known 63 modules. The helper therefore has one known module spelling in the main discovery/script contexts, though its runtime search-root dependency must remain explicit.

## 7. Dynamic import call findings in test code

- tests/test_rate_limiting.py: __import__("fastapi") creates an HTTPException for a mocked side effect.
- tests/test_gemini_voice_provider.py: __import__("pathlib") obtains Path for a cache-path assertion.

Both are AST Call nodes with literal target strings and should be recorded as DYNAMIC_IMPORT_LITERAL_TARGET with test source role.

They differ from malicious source-like strings in test payloads, which remain Constant nodes and must not be treated as executable imports.

## 8. Corrected known-path closure

Before Batch 342:
- 148 paths;
- 128 Python;
- 20 non-Python.

New path:
- requirements-optional/learning-science.txt (one non-Python path).

Current known closure:
- **149 paths**;
- **128 Python files**;
- **21 non-Python files**;
- 63 historical CI-named test modules.

The full repository tree and test*.py set remain unproven.

## 9. New findings

- DEP007 — learning-science manifest exists and is referenced by source error messages but is absent from the CI optional-adapter matrix.
- DEP008 — pandas is imported directly by learning analytics but is not directly pinned in the learning-science manifest.
- TEST023 — learning analytics tests use fake pandas/pyBKT/river modules; they do not prove real dependency readiness.
- MOD021 — tests/subject_topic_benchmark.py is imported under both package-qualified and bare module names in the main discovery context.
- MOD022 — duplicate source module identity can duplicate module globals and class identities.
- IMP024 — bare benchmark_checkpoint import is search-root dependent.
- NET001 — trusted source retrieval is a runtime network capability; the static parser must not call it.
- TEST024 — fake opener tests are deterministic and do not prove live source availability or factual authority.

## 10. Current status and authorization

- Nine additional production modules inspected; no new local Python targets found in their import screen.
- Learning-science manifest fetched and linked to source behavior.
- Learning analytics dependency readiness remains unproven; unit tests use fake modules.
- Same-path benchmark module alias collision documented.
- Known closure is 149 paths / 128 Python / 21 non-Python.
- All 63 historical CI-named test modules remain mapped; full Git tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependency, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 11. Next batch

**Batch 343 — PR0 Module Identity Collision Register, Alias Canonicalization and Runtime-Load Risk Classification.**

- Build a canonical alias register for every same-path/multiple-module-name candidate in the 149-path known closure.
- Separate proven aliases, search-path-dependent candidates and same-process duplicate-load risks.
- Define source-path canonicalization without merging distinct module identities.
- Map which imports are only test/benchmark tooling versus production dependencies.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
