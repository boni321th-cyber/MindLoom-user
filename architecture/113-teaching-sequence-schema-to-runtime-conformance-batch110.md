# 113 — Teaching Sequence Schema-to-Runtime Conformance Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 110  
**Document ID:** MINDLOOM-TEACHING-SEQUENCE-CONFORMANCE-113  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — prompt/schema/runtime/test audit; no lesson generation run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** compare AIEngine prompt, _normalize validation, frontend timeline construction, board reveal logic, legacy lesson_pipeline and existing contract tests.  
**Change type:** Documentation only. No code, lesson generation, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

MindLoom has a meaningful structured teaching sequence contract:
- every step has say, draw and sequence;
- each sequence item has write, pronounce and explain;
- write fragments must reproduce the board content after whitespace normalization;
- raw mathematical notation is prohibited in spoken fields;
- missing/invalid sequence content causes lesson normalization failure.

However, the current runtime does not implement the sequence's stated teaching order at the same granularity.

The prompt describes:
1. write one small board unit;
2. speak its natural pronunciation;
3. explain its meaning/reasoning;
4. only then move to the next unit.

The frontend timeline combines pronounce and explain into one narration segment. The board-writing animation then reveals the associated write string over the combined segment's total duration using character-progress interpolation. Consequently:
- the board can continue appearing while the explanation is being spoken;
- no explicit mapping connects each spoken word to its corresponding board fragment;
- the UI does not prove that a symbol appears at the word that names it.

Two additional contract mismatches:
- AIEngine prompt says sequence length 1–8; _normalize accepts 1–12.
- The validator checks that write strings reconstruct draw.content, but does not verify that pronounce semantically corresponds to write.

This is a source-level conformance gap. No real lesson output or audio was generated in this audit.

---

## 1. Prompt contract

Source: src/ai_engine.py, _build_prompt.

The prompt requires:
- exactly one say, draw and sequence per step;
- sequence of 1–8 meaningful small board units;
- each unit contains write, pronounce and explain;
- write is a short consecutive fragment of draw.content;
- joining write values with spaces reproduces draw.content;
- pronounce is natural speech for the written unit, not raw formula notation;
- explain gives 2–3 short spoken sentences about meaning/reasoning;
- teaching order is write the unit, say its natural spoken form, explain its meaning, then move to the next unit.

This is a clear pedagogical contract and should remain the canonical authoring intent.

---

## 2. Server normalization contract

Source: src/ai_engine.py, AIEngine._normalize.

Validation currently checks:
- lesson is an object with a steps list;
- say is non-empty and contains no raw math notation;
- draw is a supported type with non-empty content;
- graph expressions are accepted if _clean_expr is None OR _clean_expr(expr) is not None;
- sequence is a list with 1–12 items;
- every unit is an object;
- write is non-empty and <=120 chars;
- pronounce is non-empty and <=240 chars;
- explain is non-empty and <=360 chars;
- pronounce/explain contain no raw math notation;
- concatenated write values reproduce draw.content after whitespace normalization;
- normalized lesson has between _MIN_STEPS and _MAX_STEPS.

Positive:
- malformed or incomplete sequences are rejected rather than silently fabricated;
- exact board text is tied to ordered write fragments;
- sequence fields have per-field length bounds.

### 2.1 Prompt/validator length mismatch

Prompt: 1–8 units.
Validator: 1–12 units.

This means a model output with 9–12 units can pass the validator even though it violates the prompt contract. Conversely, if the prompt changes without validator update, the runtime may accept a different schema than intended.

Recommendation: one shared versioned sequence schema owns min/max unit count and field lengths; prompt values are generated from that contract or checked in CI for parity.

### 2.2 Semantic relation is not validated

The validator verifies:
- write reconstructs draw content;
- pronounce and explain are present;
- raw math notation is absent from speech.

It does not prove:
- pronounce actually verbalizes write;
- explain describes the correct mathematical/domain meaning;
- every symbol is pronounced;
- a unit is not skipped;
- sequence order is pedagogically correct.

This is expected to require a separate semantic/claim validation layer, not just JSON schema.

### 2.3 Graph validation remains fail-open

The current expression check uses _clean_expr is None OR _clean_expr(expr) is not None. If the graph sanitizer import is unavailable, the expression is treated as valid rather than downgraded/rejected. This is the previously identified fail-open behavior and remains open in current main.

---

## 3. Frontend timeline transformation

Source: app/lesson-audio.mjs, buildTeachingTimeline.

For each sequence item:
- read pronounce;
- read explain;
- join them into one spoken segment with punctuation;
- attach the whole write string to that segment;
- store one unitIndex for the combined segment.

Conceptually:

- sequence unit: write="x = 5", pronounce="এক্স সমান পাঁচ", explain="এখানে অজানা মানটি বোঝানো হয়েছে।"
- runtime audio segment: "এক্স সমান পাঁচ। এখানে অজানা মানটি বোঝানো হয়েছে।"
- write="x = 5" is attached to the entire combined segment.

The runtime no longer has distinct phase objects for:
- board write;
- spoken pronunciation;
- explanation.

It has one combined pronounce segment.

### 3.1 Consequence

The board reveal algorithm sees the word boundaries for both pronounce and explain. Its overall segment progress spans from the first pronunciation word to the last explanation word. Therefore the board string can continue being written while the explanation is playing.

This does not follow the prompt's explicit order if "write the unit, speak its natural form, then explain" is interpreted as the board unit being complete by the end of its pronunciation and before the explanation begins.

### 3.2 Required runtime representation

Keep separate segments:
- WRITE_EVENT: visual fragment reveal/draw event;
- PRONOUNCE_SEGMENT: speech text tied to the written fragment;
- EXPLAIN_SEGMENT: spoken reasoning after the fragment has been introduced.

For word-level sync, WRITE_EVENT must reference the specific PRONOUNCE token span, not the full combined segment duration.

---

## 4. Board fragment synchronization

The previous Batch 107 audit established:
- revealedBoardByStep computes progress from firstStart to lastEnd of a segment;
- uses write.length to reveal a proportional character prefix;
- does not map each spoken word to a board fragment.

Combining pronounce+explain makes this worse:
- lastEnd now includes the explanation;
- the write string may continue revealing throughout explanation;
- exact word timestamps are not enough without a fragment map.

Required:
- write_fragments with stable IDs;
- reveal_events mapping fragment IDs to spoken token spans;
- phase order constraints;
- board fragment complete before explanation begins where pedagogically required;
- no character-count interpolation as a substitute for token mapping.

---

## 5. Legacy lesson_pipeline discrepancy

Source: src/engines/lesson_pipeline.py.

The legacy prepare_lesson_step function accepts a different shape:
- say;
- text;
- optional more.say/lines;
- generated audio;
- handwriting.text/audio.

This is not the current say/draw/sequence contract. No active call site was found in the inspected API/GlobalCore/Next.js paths for this helper. Treat it as legacy/unwired until an explicit call graph proves otherwise.

Recommendation:
- mark the helper legacy and prevent new lesson code from using it;
- if it remains supported, define an adapter into the canonical TeachingSequence schema;
- do not maintain two competing lesson output contracts.

---

## 6. Existing test coverage

Source: tests/test_teaching_sequence_contract.py.

Tests verify:
- ordered write/pronounce/explain fields are preserved;
- sequence write fragments reproduce draw content;
- missing pronunciation/explanation is rejected;
- unknown draw type is rejected;
- missing sequence is rejected.

These are useful structural tests.

Missing:
- prompt max 8 vs validator max 12 parity test;
- pronounce semantically corresponds to write;
- explain semantically corresponds to the concept;
- board write completes before explanation begins;
- write fragment appears at its matching spoken token;
- multiple spoken words map to multiple symbols;
- one phrase maps to one fragment;
- graph sanitizer missing fails closed;
- real audio timing and browser synchronization.

The current test fixtures are hand-authored synthetic contract examples, not an independent teaching-quality oracle.

---

## 7. Canonical TeachingSequence proposal

The sequence should preserve three explicit phases and a reveal map.

Conceptual structure:
- unit_id;
- write_fragments[] (fragment_id, exact text, order);
- pronounce (language-tagged speech segment);
- explain (separate language-tagged reasoning segment);
- reveal_events[] (fragment_id, spoken token span, trigger);
- semantic_claim_refs[];
- prerequisite_unit_ids[];
- source/draw span;
- schema_version.

Validation:
1. concatenated fragments reproduce draw content;
2. every fragment has exactly one reveal event or an explicit grouped event;
3. every reveal event points to a valid spoken token span;
4. pronounce text is free of raw notation but preserves all semantic content;
5. explain does not introduce unsupported claims;
6. explanation phase starts after required reveal/pronunciation events;
7. sequence order is deterministic;
8. field lengths and unit counts are read from one schema version.

The LLM may propose the content/mapping, but server-side validation owns structural integrity and evidence references.

---

## 8. Recommended correction order

### Stage A — contract parity
- unify prompt and validator limits;
- define a versioned JSON schema for TeachingStep and TeachingSequenceUnit;
- mark legacy lesson_pipeline as deprecated/unwired.

### Stage B — phase separation
- stop concatenating pronounce and explain into one timeline segment;
- model write/reveal, pronounce and explain as distinct phases;
- preserve current backward compatibility for stored lessons.

### Stage C — explicit fragment mapping
- add write_fragments and reveal_events;
- validate source spans and board fragment IDs;
- drive each reveal from its corresponding word boundary.

### Stage D — semantic quality
- independent checks that pronounce covers the written unit;
- claim/meaning checks for explain;
- domain-specific validation of mathematical symbols/units;
- real learner evaluation and human review for ambiguous cases.

Do not rewrite the entire lesson engine. Make the phase model explicit and migrate one lesson type at a time.

---

## 9. Readiness state

| Area | State |
|---|---|
| Structured say/draw/sequence output | IMPLEMENTED |
| Write fragments reproduce draw content | IMPLEMENTED |
| Sequence field validation | IMPLEMENTED |
| Prompt/validator unit-count parity | MISMATCH (1–8 vs 1–12) |
| Pronounce-to-write semantic validation | NOT IMPLEMENTED |
| Explain claim correctness validation | SEPARATE LAYER REQUIRED |
| Separate write/pronounce/explain runtime phases | NOT IMPLEMENTED |
| Word-to-board fragment reveal mapping | NOT IMPLEMENTED |
| Board complete before explanation | NOT GUARANTEED |
| Legacy lesson_pipeline contract | LEGACY/UNWIRED IN INSPECTED PATHS |
| Graph sanitizer fail-closed | NOT IMPLEMENTED |
| Real audio/board timing evaluation | NOT RUN |

**Final status:** IN_RESEARCH / DRAFT. The server validates a useful structured sequence, but the frontend collapses pronounce+explain into one segment and reveals the board over the combined duration. The next architecture correction should separate phases and add explicit spoken-token-to-board-fragment events.
