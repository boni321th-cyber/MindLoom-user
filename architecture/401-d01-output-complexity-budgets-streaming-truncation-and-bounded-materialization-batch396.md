# D-01 Output Complexity Budgets, Streaming/Truncation Semantics and Bounded Materialization Design — Batch 396

**Document ID:** MINDLOOM-ARCH-401  
**Research batch:** 396  
**Status:** IN_RESEARCH / DRAFT — output budget and materialization design; no implementation/tests created  
**Parent:** Documents 395–400  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

Every output contract needs a budget independent of its input schema. A small input can generate a very large output, and a bounded input list does not prove bounded output memory or serialization.

The current source has no total serialized output-byte budget. OutputValidator applies generic per-field limits (depth 8, dict 256 keys, string 2,000,000 chars, list 10,000 items), but these are not aligned with all handler maxima.

Confirmed output risks:
- descriptive_statistics: modes can reach 100,000 entries;
- frequency_table: table can reach 100,000 entries;
- categorical_crosstab: up to 10,000 row categories × 10,000 column categories = 100,000,000 dense cells;
- DNA sequence analysis: three output sequence strings can each reach 2,000,000 characters;
- knowledge retrieval: up to 30 matches, with in-memory passage text up to 200,000 characters per match;
- python_static_analysis: findings may grow with AST nodes up to 20,000; no findings cap is applied;
- graph_engine: up to 11 staged steps can repeat 240-point xs/ys arrays; _valid_step checks finite/equal arrays but not an explicit point/step/byte cap.

All output budgets remain UNMEASURED until target-runtime profiling. This document does not invent a safe byte or memory number.

## 2. Output budget model

Each contract receives an immutable OutputBudget record:

| Field | Meaning |
|---|---|
| max_serialized_utf8_bytes | maximum complete JSON response bytes |
| max_string_chars | maximum individual string characters |
| max_string_utf8_bytes | maximum individual string bytes |
| max_array_items | maximum items in any declared array |
| max_matrix_cells | maximum total cells in a dense matrix |
| max_nested_depth | maximum object/array nesting |
| max_object_properties | maximum keys in an object |
| max_graph_points | maximum plotted numeric points |
| max_graph_steps | maximum lesson step count |
| max_retrieval_matches | maximum returned evidence matches |
| max_passage_text_bytes | maximum total passage text bytes |
| max_findings | maximum static-analysis finding objects |
| max_generated_intermediate_bytes | estimated maximum in-memory result before serialization |
| max_serialization_wall_ms | serialization budget |
| truncation_policy | REJECT, PAGINATE, SPARSE, PREVIEW or STREAM |
| completeness_semantics | whether a truncated/partial response can be used as a complete result |

Budget values must be measured for the actual deployment runtime and dependency versions. A schema-level list max is not a substitute for a total serialized-byte cap.

## 3. Output complexity inventory

| Capability | Source maximum | Worst-case output shape | Existing validator compatibility |
|---|---|---|---|
| descriptive_statistics | 100,000 input values | modes[] may contain 100,000 values when all frequencies tie | generic validator list cap 10,000 blocks larger result |
| frequency_table | 100,000 input values | table[] may contain 100,000 unique values | generic validator list cap 10,000 blocks larger result |
| categorical_crosstab | 10,000 input records | up to 10,000 rows × 10,000 columns, plus row/column category arrays and percentage maps | not currently allowlisted; dense result would exceed 256-key object cap and create huge allocation |
| dna_sequence_analysis | 2,000,000 normalized bases | complement, reverse_complement and rna_transcript each up to 2,000,000 chars | per-string cap 2,000,000 permits each, but total bytes are unbounded |
| domain_query/knowledge_search | up to 30 returned matches; in-memory passage text up to 200,000 chars each | up to 6,000,000 characters of passage text plus sources/reviews/citations | per-string cap permits each, but total bytes are unbounded |
| python_static_analysis | 20,000 AST nodes | findings[] may approach AST call count; no explicit findings cap | not allowlisted; if enabled, list may exceed 10,000 |
| graph_engine | 240 sample points per graph state; up to 11 steps by current step construction | repeated xs/ys arrays and graph metadata per step | special graph validator checks finite/equal arrays but no explicit point/step/byte cap |
| cronbach_alpha | 10,000 × 200 input cells | item_variances up to 200 values | output is bounded relative to input |
| spherical_polygon_area | up to 10,000 coordinates | output is scalar summary | output small; input/compute budget remains important |
| probability_distribution | vector length up to 10,000 | scalar/vector output up to 10,000 values | generic list cap aligned at 10,000 but total bytes still needed |
| boolean/propositional truth tables | up to 8 variables | at most 256 rows | output structurally bounded |
| palette_contrast_audit | up to 50 foreground colors | up to 50 result objects | output bounded |
| chronology_audit | up to 500 events | up to 500 sorted events and duplicate list | output bounded by nested text limits |
| session_training_load | up to 500 sessions | up to 500 session result objects | output bounded |
| crosstab records | 10,000 input records | dense Cartesian output expansion | critical output-complexity mismatch |

## 4. Bounded materialization rules

### 4.1 Categorical cross-tabulation

Current algorithm:
1. collects distinct row categories;
2. collects distinct column categories;
3. for each row, creates a cell entry for every column;
4. creates a row percentage entry for every column.

Worst case is 100 million count cells plus 100 million percentage cells.

Required V1 strategy:
- pass 1 counts distinct row/column categories and total possible cells before building output;
- compute R × C using exact integers;
- if dense matrix exceeds the measured max_matrix_cells, do not materialize it;
- either return output_complexity_exceeded or use a separately versioned sparse representation;
- sparse output stores only nonzero cells as bounded records {row_category,column_category,count};
- include full row/column category lists, total_records, returned_cell_count and representation="sparse";
- never silently omit zero cells without declaring sparse semantics;
- preserve deterministic category ordering;
- enforce max_serialized_utf8_bytes before display.

Do not add an arbitrary matrix threshold before profiling. The limit is an admission value derived from measured memory/latency and response constraints.

### 4.2 Frequency table

Current handler builds all sorted unique values after Counter. A 100,000-value input can yield 100,000 table rows.

Possible policies:
- REJECT: if unique_count exceeds measured output budget, return output_complexity_exceeded before list materialization;
- PAGINATE: return a stable sorted page, total_unique_count, returned_count, complete=false and continuation cursor;
- STREAM: only after client support and cancellation semantics exist.

Never return only the first 10,000 rows while reporting total as if complete. The table order is numeric ascending; continuation must preserve that order.

### 4.3 Descriptive statistics modes

The Python statistics.multimode result can contain all values when every value is tied for maximum frequency. The output list can therefore be as large as the input vector.

Options:
- reject before serializing if mode count exceeds the approved max;
- return a separately versioned summary variant with mode_count and an explicitly truncated preview;
- provide a continuation mechanism only if the UI can clearly label the result incomplete.

A truncated mode list must never be presented as the complete set of modes.

### 4.4 DNA sequence transformations

For input length n, the current handler materializes three strings of length n:
- complement;
- reverse_complement;
- rna_transcript.

Maximum sequence input is 2,000,000 characters, so the three transformed strings alone can represent approximately 6,000,000 characters before JSON escaping and metadata.

Possible V1 policies:
- lower the accepted sequence length based on measured response/memory budget;
- make transform output explicit opt-in with a separate request/response version;
- return length/count/GC summary by default and expose sequence transformations as bounded chunks;
- return content hashes and chunk metadata only if a separate fetch API exists.

Do not silently truncate any sequence and label it a complete reverse complement/transcript.

### 4.5 Knowledge retrieval passages

The current in-memory passage ingestion permits passage text up to 200,000 characters. Retrieval returns up to 30 matches after combining shared RAG and in-memory results.

Required policy:
- set a per-match excerpt cap and total passage-text budget;
- retain title, locator, document hash, reviewer and review timestamp;
- include original passage length and truncation indicator;
- use stable passage ID/document hash for continuation or source retrieval;
- no evidence text beyond the approved source policy;
- no full-document concatenation into LLM prompt without a separate context budget.

If full passage text is needed, use an explicit retrieval continuation path rather than silently exceeding the lesson response budget.

### 4.6 Python static analysis findings

Current source caps AST nodes at 20,000 but appends a finding for each sensitive API call without a separate finding count cap.

Required:
- count all findings while traversing;
- materialize only up to the approved max_findings;
- include total_finding_count and findings_truncated;
- stable sort by source line/rule/API;
- preserve severity counts across all findings even if detail list is truncated;
- do not claim complete findings if details are truncated;
- keep source line/column and API names, not source code snippets by default.

### 4.7 Graph lesson output

Current graph construction samples 240 points and graph_lesson_steps can emit an initial step, up to six table steps, curve, optional roots, optional vertex and final exploration step.

Required V1/V2 options:
- keep one shared graph data object and let steps reference graph_id instead of repeating xs/ys arrays;
- cap total points and step count;
- cap total serialized bytes;
- validate every point is finite and inside the declared domain/range;
- preserve the graph parser security blocker independently;
- if streaming steps, the UI must receive an explicit completion marker and cancellation behavior.

The current graph output is not ready for an unbounded JSON response.

## 5. Truncation and pagination semantics

Every potentially truncated output must include:
- complete: boolean;
- truncated: boolean;
- total_count or total_cells;
- returned_count;
- representation: dense/sparse/page/preview;
- ordering rule;
- truncation_reason;
- continuation token only if a stable continuation service exists;
- schema/output version.

Rules:
- A partial output must never set complete=true.
- If truncation changes a mathematical conclusion or hides a required value, return an error rather than a preview.
- If pagination is supported, the cursor binds the contract version, input digest, sort order and snapshot; it must not fetch a different result set mid-pagination.
- If the underlying result is not stable/idempotent, pagination is not permitted without snapshotting.
- Do not use a generic list truncation helper for all capabilities; each capability needs an explicit policy.
- The lesson generator must be told whether it received a complete result or a preview.

## 6. Streaming design boundary

Streaming is not automatically safer than bounded materialization. It can still consume unbounded compute and can send partial data before a later failure.

If streaming is introduced:
- define an explicit media type/protocol and version;
- stream bounded records, not arbitrary Python objects;
- include a start envelope, typed chunks, completion/error terminal record;
- bind every chunk to one registry snapshot and execution receipt;
- support cancellation and backpressure;
- cap total stream bytes, duration and chunk count;
- do not expose unverified chunks as final results;
- ensure the frontend handles interrupted streams and incomplete results;
- keep a separate final verification/display decision.

Current frontend/API response compatibility must be audited before selecting streaming. No streaming endpoint is approved in this batch.

## 7. Output budget measurement protocol

For every large-output identity:
1. freeze source commit and dependency lock;
2. create boundary fixtures at minimum, typical, and maximum accepted input cardinality;
3. measure handler intermediate memory before serialization;
4. measure JSON serialized UTF-8 bytes;
5. measure serialization CPU/wall time;
6. measure peak RSS in an isolated process;
7. measure OutputValidator cost and response transfer;
8. test cancellation and failure at the maximum boundary;
9. repeat under concurrent requests at the expected free-tier concurrency envelope;
10. choose budget below measured failure threshold with documented safety margin.

Report:
- input bytes;
- input element/cell count;
- output element/cell count;
- output bytes;
- peak RSS delta;
- CPU/wall time;
- Python/package versions;
- worker concurrency;
- completeness/truncation status.

Do not infer resource budgets from source limits alone.

## 8. OutputValidator alignment

The current generic structure limits are not a universal capability output budget. The registry must hold per-contract OutputBudget refs, and OutputValidator must resolve the same budget from the same snapshot.

Required parity:
- handler maximum accepted output shape <= contract output schema;
- output schema max <= OutputBudget;
- OutputValidator max <= or equal to approved contract limits;
- API serializer max >= approved response limit but <= deployment safety limit;
- frontend renderer max <= response limit;
- truncation representation is consistent across all layers.

If any layer has a lower cap than the handler contract, either lower the admitted input budget or implement an explicit output variant. Do not let a later validator reject a result that the admission policy knowingly allowed to be produced.

## 9. Proposed output policy by capability

| Capability family | Policy candidate | Status |
|---|---|---|
| descriptive_statistics | REJECT or explicit modes preview when mode list exceeds budget | owner decision |
| frequency_table | PAGINATE or reject by unique_count | owner decision |
| categorical_crosstab | sparse representation after preflight cell count; reject if sparse output still exceeds budget | blocker |
| DNA sequence | summary default + opt-in bounded chunks or lower max input | owner decision |
| knowledge retrieval | bounded excerpts + source continuation | owner decision |
| Python static analysis | bounded findings with total count/truncated flag | owner decision |
| graph lesson | shared graph payload referenced by steps; explicit point/step/byte caps | blocker |
| truth tables | fixed max 256 rows; no truncation required |
| probability vector operations | cap at 10,000 and output byte limit; preserve scalar/vector semantics | pending measurement |
| chronology/session/party/Likert | existing max cardinality with byte limit | pending measurement |

## 10. Findings

| ID | Severity | Finding |
|---|---|---|
| BUD396-01 | BLOCKER | no total serialized output-byte budget across 111 identities |
| BUD396-02 | BLOCKER | categorical_crosstab dense output can reach 100 million cells |
| BUD396-03 | HIGH | frequency_table can produce 100k rows while validator caps list at 10k |
| BUD396-04 | HIGH | descriptive_statistics modes can exceed validator list cap |
| BUD396-05 | HIGH | DNA transformations can produce ~6m characters before JSON overhead |
| BUD396-06 | HIGH | knowledge retrieval can return up to 30 large passage texts |
| BUD396-07 | HIGH | Python static-analysis findings have no separate list cap |
| BUD396-08 | HIGH | graph steps repeat 240-point arrays and have no total byte/point cap in validator |
| BUD396-09 | HIGH | no generic pagination/streaming completion protocol exists |
| BUD396-10 | HIGH | admission, handler, output validator and frontend limits are not tied to one OutputBudget record |

## 11. Acceptance gates

- [ ] Every 111 identity has an OutputBudget reference.
- [ ] Budget values are measured, not guessed.
- [ ] Total UTF-8 output bytes and intermediate memory are bounded.
- [ ] crosstab precomputes cell cardinality before dense materialization.
- [ ] frequency table cannot silently truncate.
- [ ] modes cannot silently truncate.
- [ ] DNA output size is predicted before materialization.
- [ ] RAG excerpts are bounded and retain source provenance.
- [ ] Python static-analysis findings have a total count and detail cap.
- [ ] Graph points/steps/bytes are bounded and do not repeat large arrays unnecessarily.
- [ ] Streaming protocol has completion/error/cancellation/backpressure semantics before use.
- [ ] OutputValidator and frontend use the same approved budget.
- [ ] Partial/truncated results cannot be represented as complete.
- [ ] The lesson generator receives explicit completeness metadata.

## 12. Status and next batch

D-01 remains PENDING. Large-output complexity is now quantified from source limits, and the current validator/handler mismatches are documented. Safe numeric output thresholds remain UNMEASURED and must be established through isolated resource tests before approval. No code, output models, streaming endpoint, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 397 — D-01 Output Verification Receipt, Evidence Provenance and Display-Gate Contract.**

- Define how output schema validation, deterministic recomputation, external oracle evidence and human review combine.
- Specify evidence/provenance receipts for every output family.
- Define display_allowed semantics and no-evidence/needs-review behavior.
- Bind verification receipts to output digest, input digest, registry snapshot and runtime build.
- Documentation-only; no verifier or UI code created.
