# 112 — Language-Aware Pronunciation Normalization & Source-Span Alignment Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 109  
**Document ID:** MINDLOOM-SPEECH-NORMALIZATION-112  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level pronunciation/alignment audit; no audio generated  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** prepare_text symbol replacement, language awareness, short/long provider consistency, mathematical/unit pronunciation, source-span preservation and word-boundary mapping.  
**Change type:** Documentation only. No code, tests, audio, dependency, database, merge or deployment changed.

---

## 0. Executive conclusion

A concrete pronunciation normalization contract gap exists.

Current VoiceEngine.prepare_text:
- converts the input to a string and strips it;
- globally replaces a small set of mathematical symbols with Bengali words;
- globally replaces two Bengali spellings of "বিয়োগ" with "বিয়োগ";
- returns only a transformed string;
- does not return source-to-speech span mapping;
- does not consider the selected language.

The same Bengali word replacements are applied to English narration. For example, an English formula such as "a + b" becomes "a যোগ b" before it is sent to the en-US Edge voice. This can cause English narration to pronounce Bengali operator words with an English voice.

A second inconsistency:
- short Bengali text (up to PIPER_MAX_TEXT_CHARS) goes to Piper using the original source text;
- long Bengali text uses the transformed clean text in the chunked Piper path;
- Edge and Gemini paths also receive transformed clean text.

Therefore the same mathematical expression can be spoken differently depending on language and narration length.

A third issue:
- provider word boundaries are mapped back to source tokens by normalized text equality;
- symbol replacements create spoken words (e.g. "সমান") that do not textually match source symbols (e.g. "=");
- these events receive null source spans and alignment_complete becomes false;
- no explicit mapping preserves the origin of each transformed speech token.

**Required architecture:** replace global string substitution with a language-aware SpeechTextPlan that retains source spans, speech spans, semantic token IDs, language tags and board-fragment links. Keep visual notation, semantic math, and spoken wording as separate representations.

---

## 1. Current source behavior

Source: src/engines/voice_engine.py.

### 1.1 Current symbol table

The current mapping includes:
- "=" → Bengali "সমান";
- "+" → Bengali "যোগ";
- "×" → Bengali "গুণ";
- "÷" → Bengali "ভাগ";
- Unicode minus "−" → Bengali "বিয়োগ";
- superscript "²" → Bengali "বর্গ".

The pronunciation table contains two Bengali spelling variants of "বিয়োগ" mapped to "বিয়োগ".

### 1.2 Global replacement

prepare_text applies every symbol replacement with Python str.replace, regardless of language, math context, unit context or whether the symbol is part of code/plain text.

It does not:
- parse multi-character operators before single-character operators;
- distinguish hyphen from subtraction;
- distinguish equality from assignment/comparison;
- distinguish multiplication from scientific notation;
- handle ASCII hyphen-minus as subtraction;
- handle slash in units/fractions;
- handle superscripts beyond ²;
- handle subscripts/Greek letters;
- preserve source spans for inserted words;
- segment mixed Bangla-English language spans.

### 1.3 Provider path inconsistency

generate_voice_with_alignment:
- computes clean = prepare_text(source);
- if Bengali and short, calls _generate_piper_with_alignment(source) with the original source;
- for long Bengali, chunked Piper receives clean;
- Edge-TTS receives clean;
- Gemini TTS receives clean.

The short/long Bengali threshold is environment-configurable, default 900 characters. This means crossing the length threshold can change how symbols are pronounced even though the lesson content is identical.

---

## 2. Concrete failure examples

| Source text | Current transformation | Risk |
|---|---|---|
| English: "a + b" | "a যোগ b" | Bengali operator word sent to English voice |
| English: "x = 5" | "x সমান 5" | Mixed-language pronunciation under en-US voice |
| Bangla: "v = u + at" | "v সমান u যোগ at" | English variables remain unexpanded; operator words Bengali |
| "x >= 5" | "x > সমান 5" | Comparison operator is not parsed as one semantic token |
| "x == 5" | "x সমান সমান 5" | Equality/comparison semantics distorted |
| "a-b" | unchanged ASCII hyphen-minus | Subtraction may be spoken as punctuation/hyphen |
| "m/s²" | "m/sবর্গ" | Unit quotient and exponent are not normalized semantically |
| "x³" | unchanged superscript 3 | Inconsistent power pronunciation |
| "1.2×10⁻³" | only × replaced; superscript minus may be replaced separately | Scientific notation is not treated as one expression |
| Python code "x += 1" | plus sign replaced; equals sign replaced | Code narration semantics can be corrupted |
| short Bangla "x = 5" | Piper receives raw source | Provider may pronounce raw symbol unexpectedly |
| long Bangla "x = 5" | Piper receives transformed text | Different pronunciation after chunk threshold |

These are source-level consequences of the transformation rules. No audio recording was generated to judge the exact phonetic result.

---

## 3. Source-span alignment failure

Current _map_word_boundaries:
- tokenizes the original source with whitespace splitting;
- normalizes each source/provider token using NFKC, casefold and non-word removal;
- greedily matches provider boundary text to the next source token;
- assigns source_start/source_end only on normalized text equality;
- leaves unmatched provider events with null spans;
- declares alignment complete only if every source token is matched.

When a symbol is expanded to a spoken word:
- source token "=" normalizes to an empty string;
- provider token "সমান" normalizes to "সমান";
- the two cannot match.

This is not an edge case; it is the intended result of pronunciation expansion. The current mapper has no explicit provenance link from the generated speech token back to the original symbol.

A similar issue occurs with:
- "×" → "গুণ";
- "÷" → "ভাগ";
- "−" → "বিয়োগ";
- "²" → "বর্গ".

The UI then falls back to estimated timing for those source spans. This prevents a false exact match but does not provide the requested exact word-to-board mapping.

---

## 4. Proposed canonical SpeechTextPlan

Do not represent speech normalization as a single transformed string. Use a structured plan.

Each source segment should carry:
- segment_id;
- source_text;
- source_start/source_end;
- visual_text (unchanged board/caption source);
- semantic_token_type;
- canonical_semantic_value;
- speech_text;
- speech_language (BCP 47 tag);
- speech_start/speech_end;
- pronunciation_rule_id/version;
- board_fragment_ids;
- alignment_policy;
- normalization_status.

Each generated speech token should carry:
- speech_token_id;
- speech_text;
- speech_language;
- source_span(s);
- semantic_token_id;
- board_fragment_id(s);
- exact/estimated alignment state.

A spoken word can map to one source symbol or several source characters. A single source expression can expand into several spoken words. The mapping must be explicit and deterministic.

The TTS provider returns timing for speech_token_id/span. The alignment mapper then transfers timing through the explicit map to original source spans and board fragments. It must not rely on lexical equality between transformed speech words and source symbols.

---

## 5. Language-aware pronunciation policy

### 5.1 Language spans

- Bangla text uses bn-BD pronunciation rules.
- English technical terms use en pronunciation rules where the lesson authoring plan marks them as English.
- Mixed sentences may contain multiple language spans.
- Do not choose the entire narration language merely because one Bengali character appears.
- Provider switching at arbitrary word boundaries can harm prosody; segment at phrase boundaries or use a validated bilingual voice.
- The source plan must retain language tags and timing across chunk boundaries.

### 5.2 Semantic operator parsing

Operators should be parsed into semantic tokens before pronunciation:
- equality;
- assignment;
- addition;
- subtraction;
- unary negative;
- multiplication;
- division;
- exponent;
- inequality;
- approximate equality;
- fraction;
- unit quotient;
- scientific notation.

Pronunciation is then selected by language and context. Do not replace characters globally.

### 5.3 Unit pronunciation

Examples:
- m/s² should become a language-specific "metre per second squared" phrase;
- km/h should be spoken as kilometre per hour;
- negative velocity should distinguish negative sign from subtraction;
- decimal points and grouping separators need numeric grammar, not generic punctuation replacement.

The unit parser and numeric evidence pipeline should provide canonical quantity IDs to speech planning. Do not duplicate unit parsing in VoiceEngine.

### 5.4 Code and plain-text safety

- code snippets require code-aware narration, not equation symbol replacement;
- URLs, identifiers and file paths must not be corrupted;
- unknown symbols should be spoken using a safe fallback or left unchanged with a warning;
- user text must never create a pronunciation rule or executable expression.

---

## 6. Provider consistency

All providers must consume the same canonical SpeechTextPlan:
- Piper;
- Edge-TTS;
- Gemini TTS;
- future forced-alignment or speech providers.

Provider adapters may differ in:
- voice;
- audio codec;
- native timing metadata;
- supported language;
- alignment capability.

They must not independently reinterpret mathematical meaning or transform source text.

Short and long narration must use the same normalization and semantic token mapping. Chunking may change transport/execution, not the pronunciation meaning.

---

## 7. Required regression corpus

Use real, human-reviewed Bangla/English curriculum examples, not only synthetic operator strings.

Required categories:
1. Bangla-only algebra.
2. English-only algebra.
3. Bangla-English code-switching.
4. equality versus assignment.
5. comparison operators.
6. unary negative versus subtraction.
7. multiplication/division and unit quotients.
8. squared/cubed units.
9. decimal and grouped numbers.
10. scientific notation.
11. fractions and ratios.
12. Greek variables and subscripts.
13. code snippets and identifiers.
14. punctuation/abbreviations.
15. same text below/above the 900-character provider threshold.

For each case:
- preserve visual source;
- assert semantic tokenization;
- assert language spans;
- assert generated speech text;
- assert source-to-speech mapping;
- assert provider boundary mapping;
- assert board fragment reveal mapping;
- compare actual audio with human pronunciation reference.

---

## 8. Required tests

1. English "a + b" must never receive Bengali "যোগ" unless language span is bn-BD.
2. Bangla "a + b" must use the approved Bangla phrase.
3. "==" and ">=" are parsed before single-character operator replacements.
4. unary negative and subtraction are distinguished.
5. m/s² is parsed as one unit expression.
6. x³ and x² have consistent exponent handling.
7. short and long narration use identical speech text plan.
8. every inserted speech word maps to its original source span/semantic token.
9. provider boundaries map through token IDs, not text equality.
10. repeated words do not shift mappings.
11. mixed-language spans preserve phrase prosody and language tags.
12. alignment_complete is derived from all required source tokens/board fragments, not just raw provider token equality.

---

## 9. Implementation order

1. Freeze the current symbol table as legacy behavior; do not silently expand it.
2. Define semantic operator/numeric/unit token IDs shared with the canonical QuantityEvidence and board schema.
3. Create SpeechTextPlan and source-to-speech span mapping.
4. Add language-aware pronunciation profiles.
5. Migrate Piper, Edge and Gemini adapters to consume the same plan.
6. Map provider word boundaries through speech token IDs to source spans and board fragments.
7. Keep legacy plain-text lessons on a backward-compatible path.
8. Run the human-reviewed bilingual pronunciation/alignment corpus.
9. Only then remove global str.replace behavior.

Do not add a new heavy dependency just to normalize symbols. A deterministic parser/registry should own semantics; TTS providers only synthesize approved speech text.

---

## 10. Readiness state

| Area | Status |
|---|---|
| Basic Bengali symbol replacements | IMPLEMENTED |
| Language-aware symbol replacement | NOT IMPLEMENTED |
| English-safe operator pronunciation | NOT IMPLEMENTED |
| Semantic operator grammar | NOT IMPLEMENTED |
| Unit-aware pronunciation | NOT IMPLEMENTED |
| Numeric-aware pronunciation | NOT IMPLEMENTED |
| Source-to-speech mapping | NOT IMPLEMENTED |
| Symbol-to-provider-boundary mapping | LEXICAL MATCH ONLY |
| Short/long provider normalization consistency | NOT GUARANTEED |
| Mixed-language phrase routing | NOT IMPLEMENTED |
| Human-reviewed bilingual corpus | NOT FOUND |
| Real audio pronunciation benchmark | NOT RUN |

**Final status:** IN_RESEARCH / DRAFT. The current string-replacement normalizer is too small and language-agnostic for a 25-subject teaching system. A structured, language-aware SpeechTextPlan is required to preserve mathematical meaning and exact source alignment.
