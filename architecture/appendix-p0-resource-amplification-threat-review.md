# Supplemental Appendix — P0 Resource Amplification Threat Review

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-P0-RESOURCE-AMPLIFICATION  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level threat analysis; no benchmark executed  
**Scope:** capabilities and subsystems where accepted input size can amplify into disproportionate CPU, memory, output bytes, cache growth or non-terminating work.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive summary

The first-pass 58-capability audit exposed a class of risk that ordinary per-field limits do not catch: **bounded input does not imply bounded output or bounded resource use**.

The most severe cases are:
1. categorical_crosstab: up to 10,000 input records can lead to a dense row×column product of up to 100 million cells per output map.
2. hypothesis_test: 100 groups × 100,000 observations per group yields a theoretical aggregate of 10 million observations.
3. dna_sequence_analysis: 2 million bases generate multiple full-length derived strings and a multi-megabyte result.
4. frequency_table/descriptive_statistics: up to 100,000 output categories/modes.
5. Python static analysis: findings are not separately capped; AST node cap is 20,000 and depth is measured but not enforced.
6. Voice: output is capped only after synthesis; 10 MiB raw audio expands to roughly 13.3 MiB base64, with multiple memory copies and unbounded local cache.
7. PDF/RAG: 25 million extracted characters and 50 MiB documents can expand substantially in memory; OCR is not integrated.
8. Chemistry native adapters: input length does not bound native parser/solver complexity; no process-level hard termination or target-image resource profile.

No actual memory sizes or CPU times are assigned. Those require isolated benchmarks.

---

## 1. Categorical crosstab — O(R×C) output amplification

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L339-L353)

Current bounds:
- records: 1–10,000;
- each record contributes one row-category/column-category pair;
- distinct row categories R can reach 10,000;
- distinct column categories C can reach 10,000.

The handler creates dense cells and row_percentages maps for every row across every distinct column category. Therefore:
- input observations N <=10,000;
- output matrix dimensions R×C can reach 100,000,000;
- two dense maps are built per row;
- sparse data can cause huge zero-filled output.

Asymptotic cost is O(N + R×C), not O(N). A 10,000-record sparse input with all-unique row and column labels is enough to trigger the worst shape.

**Required architecture correction**
- Prefer sparse output: row totals plus only nonzero category pairs.
- If a dense table is required for display, precompute R×C and reject before allocation when it exceeds a benchmark-approved cell budget.
- Add output-byte cap before JSON serialization.
- Add category cardinality and normalized-label collision rules.
- Keep row/column ordering deterministic.

**Required tests**
- 10,000 records with 10,000 unique row and column labels must be rejected before dense allocation or return bounded sparse output.
- Dense small matrix must match an independent contingency-table oracle.
- Include whitespace-normalized category collisions, empty categories, zero cells and row percentages.
- Assert result size is bounded by nonzero records plus category metadata.

**Admission:** disabled until sparse representation or pre-allocation product cap exists.

---

## 2. Hypothesis tests — aggregate list limit is not an aggregate budget

**Source:** [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L313-L466)

Current source limits:
- one sample: up to100,000 values;
- independent/paired groups: per-sample maximum100,000;
- ANOVA/Kruskal: 2–100 groups;
- no aggregate element-count limit across groups.

The theoretical nested maximum is 100×100,000 = 10,000,000 observations. The current code's per-list validator does not prevent that aggregate.

**Required architecture correction**
- Add max_total_observations across all groups.
- Add max_input_bytes and max_output_bytes at the capability boundary.
- Use a single normalized numeric matrix, not repeated conversions.
- Make public API request size and internal handler limits separate fields.
- Reject before allocating all group arrays if aggregate limits are exceeded.

**Required tests**
- Aggregate count just below/at/above approved cap.
- 100 groups with small samples.
- 100 groups with per-group max values in isolated worker only after a safe cap is approved.
- Confirm validation rejects before SciPy is imported or called.
- Independent oracle checks statistic, df, p-value and CI.

**Admission:** disabled for multi-group cases until aggregate cap and resource benchmark exist.

---

## 3. DNA sequence — multi-copy output amplification

**Source:** [biology_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/biology_engine.py#L11-L60)

Current input maximum is 2,000,000 bases. The handler creates:
- normalized DNA sequence;
- complement;
- reverse complement;
- RNA transcript.

These are multiple full-length strings. The output serializes all derived strings. The cost is O(L) time and O(L) memory with a large constant; output bytes are several times the input size.

**Required architecture correction**
- Separate inline lesson analysis from full-sequence transformation.
- Return summary counts by default.
- Make full derived sequences opt-in and stream/page them or store as an artifact.
- Add input-byte, output-byte and total-result limits.
- Avoid duplicate full-length intermediate copies where possible.
- Keep exact source sequence digest and transformation version.

**Required tests**
- Max-length valid sequence in isolated process.
- Invalid alphabet and whitespace expansion.
- Complement/reverse-complement invariants.
- Output byte cap before API response/database persistence.

**Admission:** summary mode may be separately admitted after bounds; full sequence output remains blocked until output storage/streaming contract exists.

---

## 4. Statistics output rows — frequency and descriptive modes

Sources:
- [frequency_table](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L64-L77)
- [descriptive_statistics](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L32-L62)

Both accept up to100,000 values:
- frequency_table may emit 100,000 distinct rows;
- descriptive_statistics modes may contain up to100,000 values if all are equally frequent.

Current validation limits input count but does not separately cap distinct categories or output bytes.

**Required correction**
- Define max_distinct_categories and max_output_bytes.
- Offer a compact mode (top-N frequencies plus omitted-category count) for teaching UI.
- Keep full table export separate from inline lesson response.
- Define numeric equality/binning/precision semantics.

---

## 5. Python static analysis — findings amplification and depth

Source: [python_static_analysis.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/python_static_analysis.py#L1-L175)

Current limits:
- source length <=100,000 chars;
- AST nodes <=20,000;
- functions/classes summaries <=200 each;
- findings are not independently capped;
- maximum AST depth is measured, not enforced.

Therefore output can contain a large findings array even though function/class summaries are capped. The source-level node cap bounds count but not serialized bytes or per-finding context.

**Required correction**
- cap findings and per-finding context length;
- enforce a maximum AST depth or reject deeply nested syntax before analysis;
- define deterministic finding deduplication;
- output a truncated flag and total finding count;
- cap serialized output bytes.

---

## 6. Voice generation — output cap after expensive work

Sources:
- [voice_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/voice_engine.py)
- [api/index.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/api/index.py)

Current limits:
- text input <=12,000 characters at API model;
- audio generation and chunk accumulation occur before final raw audio size validation;
- API rejects raw audio above10 MiB only after generation;
- base64 expands 10 MiB to roughly13.3 MiB before JSON metadata and framework copies;
- local cache has no size/TTL eviction;
- keyed lock dictionary has no eviction;
- timeout returns from the caller but does not kill the worker thread.

**Required correction**
- define max audio duration and estimated output-byte budget before provider call;
- stream to a bounded temporary file rather than accumulating unbounded bytearray;
- reject/cancel when output exceeds budget while streaming;
- store audio as object/file artifact and return a short-lived URL or bounded chunk stream, not base64 JSONB;
- add cache TTL/quota and keyed-lock eviction;
- use supervised process/worker for hard cancellation.

---

## 7. PDF/RAG extraction — text expansion and duplicated buffers

Sources:
- [pdf_knowledge_ingestion.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/pdf_knowledge_ingestion.py)
- [rag_knowledge_base.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/rag_knowledge_base.py)

Current limits:
- PDFKnowledgeIngestion: 25 MiB source, 500 pages, 20,000 chars/page, 10M aggregate chars.
- RAGKnowledgeBase: 50 MiB document, 1,000 pages, 25M extracted chars.
- Extraction can materialize page text before truncation and then create chunks/metadata.
- OCR callback is not integrated; image-only pages are not OCR processed.

**Required correction**
- use streaming/page-at-a-time extraction;
- enforce total extracted bytes and per-page bytes before persistence;
- isolate parser and OCR workers;
- do not duplicate PDF extraction in multiple pipelines;
- store artifacts and chunk references rather than returning all text in API response.

---

## 8. Native Chemistry adapters — parser limits are not process limits

Sources:
- [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py)
- [RDKit MolFromSmiles docs](https://www.rdkit.org/docs/source/rdkit.Chem.rdmolfiles.html)
- [Cantera equilibrate docs](https://cantera.org/stable/python/thermo.html)

- RDKit SMILES string length<=10,000 does not establish maximum atom count or native parser cost.
- ChemPy path bypasses fallback formula parser limits.
- Cantera uses library defaults (including max_steps=1000) but no explicit wall-clock or OS memory kill boundary.
- No target image native import or resource benchmark exists.

**Required correction**
- common input parser and schema before solver selection;
- post-parse molecule graph limits;
- explicit Cantera solver options and composition bounds;
- separate supervised process with hard termination;
- versioned mechanism/model and oracle evidence.

---

## 9. Aggregate output and route limits

Handler input limits, lesson question limits, engine-context limits, database column limits and HTTP response limits are different contracts.

Every capability needs:
- max_input_bytes;
- max_total_items;
- max_output_items;
- max_output_bytes;
- max_context_bytes;
- max_persisted_bytes;
- streaming/artifact policy for large outputs.

Do not rely on a generic API request-size limit to protect internal handlers. Do not rely on a handler item-count limit to protect HTTP response size.

---

## 10. P0 remediation sequence

1. Block or sparse-encode categorical_crosstab before allocation.
2. Add aggregate observation cap to hypothesis_test.
3. Split DNA summary from full sequence output.
4. Add output row/byte caps to frequency_table and descriptive_statistics.
5. Cap Python static findings and enforce AST depth.
6. Add pre-generation voice output budget and bounded streaming.
7. Isolate PDF/RAG extraction and native Chemistry operations.
8. Add output-byte checks before serialization/persistence.
9. Re-run independent oracle suite after each change.
10. Benchmark only after safe limits exist.

No numerical memory/CPU budgets are assigned in this document. They must be measured on the exact target image after the P0 admission vulnerabilities are removed.
