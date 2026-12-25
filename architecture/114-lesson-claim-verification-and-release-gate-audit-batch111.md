# 114 — Lesson Claim Verification, Source Status & Release-Gate Integration Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 111  
**Document ID:** MINDLOOM-CLAIM-RELEASE-114  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source call-graph and verification semantics audit; no lesson generated  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** trace ClaimEvidenceAuditor usage, AIEngine note-grounding checks, API lesson release, learner-visible evidence status and independent correctness gates.  
**Change type:** Documentation only. No code, test, lesson generation, dependency, database, merge or deployment changed.

---

## 0. Executive conclusion

The current architecture documentation describes claim-level evidence and risk-tiered lesson release, but the current main lesson path does not implement that release contract.

Three distinct mechanisms exist:

1. **AIEngine._normalize:** validates lesson structure and write-fragment consistency.
2. **AIEngine._verify_grounded:** if local reference text exists, checks source quote presence, number presence and approximate board-word overlap.
3. **ClaimEvidenceAuditor:** a standalone module that checks source URL/hash integrity and lexical text overlap; it explicitly does not verify truth.

The current lesson route:
- does not import or invoke ClaimEvidenceAuditor;
- accepts a structurally valid lesson after AIEngine generation;
- accepts ungrounded output when no reference exists, with internal flags _source_supported=false and _grounded=false;
- returns the lesson from the API;
- frontend source contains no read/use of source_supported or _grounded, so the learner does not see the unverified status.

This is a critical gap between architecture intent and current runtime behavior.

The ClaimEvidenceAuditor must not be treated as an independent correctness oracle. Its own docstring says it never labels natural-language claims as true; it only checks lexical overlap after source integrity checks.

---

## 1. Actual lesson generation path

Sources:
- src/ai_engine.py;
- api/index.py;
- src/engines/claim_evidence_auditor.py;
- app/page.tsx.

Observed call path:
1. POST /api/lesson validates request/auth/rate limits.
2. _create_lesson creates AIEngine.
3. AIEngine.generate_lesson builds the lesson prompt and calls configured Groq model(s).
4. Model JSON is parsed and passed through _normalize.
5. _normalize enforces structural lesson and sequence constraints.
6. If a reference exists, _verify_grounded checks it.
7. If no reference exists, the lesson can still be returned as ungrounded.
8. API checks the lesson is a dict and has at least three steps.
9. API returns the lesson.
10. Frontend renders it without reading _source_supported or _grounded.

No ClaimEvidenceAuditor invocation appears in the inspected API/AIEngine call path.

---

## 2. What _verify_grounded actually proves

Source: src/ai_engine.py, AIEngine._verify_grounded.

It:
- normalizes reference text;
- extracts numeric tokens from reference and lesson say/draw text;
- checks each non-exempt step has a source quote;
- checks the normalized quote appears inside reference text;
- checks lesson say/draw numbers are present in the reference;
- checks a rough proportion of board words share first-four-character stems with reference words.

It does not prove:
- semantic entailment;
- correct interpretation of the quoted passage;
- no negation inversion;
- causal direction;
- units or dimensional correctness;
- equation transformation correctness;
- source authority/curriculum relevance;
- claim truth;
- independent calculation correctness;
- correctness of pronounce/explain content;
- completeness of all factual claims.

The word-stem overlap is a heuristic. It can accept unrelated words sharing a prefix and reject valid synonyms/inflections. Numeric extraction does not implement the canonical Bengali/English numeric grammar and can conflate grouping/decimal punctuation.

The function is a local-note grounding heuristic, not a claim verifier.

---

## 3. What ClaimEvidenceAuditor actually proves

Source: src/engines/claim_evidence_auditor.py.

The module:
- extracts sentence-sized candidate claims from paragraph/warning/list/table blocks;
- accepts sources only from en.wikipedia.org and bn.wikipedia.org over HTTPS;
- verifies a supplied SHA-256 digest for source content;
- calculates lexical term overlap;
- checks whether numeric strings in a claim appear in the source;
- returns text_overlap_candidate or not_sufficiently_supported_by_retrieved_text;
- explicitly sets independent_truth_verification=false;
- returns a warning that overlap cannot establish entailment, context, causality or factual truth.

Tests verify those exact limitations.

This is a useful source-integrity/overlap signal. It is not:
- a mathematical oracle;
- a scientific correctness verifier;
- an entailment engine;
- a textbook/curriculum source resolver;
- a human review substitute.

The allowed-host list currently excludes official textbooks, scientific primary sources, standards bodies, government sources and approved local course material. It is not suitable as the universal evidence layer for 25 subjects.

---

## 4. API release and learner disclosure gap

Current AIEngine behavior:
- if reference exists and heuristic grounding passes, lesson gets _source_supported=true;
- lesson always gets _grounded=false;
- if reference is absent, lesson may still be generated with _source_supported=false and _grounded=false;
- no independent oracle status is attached.

Current API:
- returns the lesson after structural validation;
- removes generation diagnostics but retains internal source flags in the lesson object;
- no claim-level release envelope is attached.

Current frontend:
- no read of source_supported;
- no read of _grounded;
- no visible source/evidence status notice found.

Consequence:
- a lesson based on unverified model knowledge can be rendered like a supported lesson;
- local-note overlap can be mistaken for full factual correctness by downstream consumers even though _grounded is false;
- the learner has no visible indication that source evidence was absent or only weakly checked.

The correct solution is not to block every lesson. It is to preserve and visibly communicate the exact evidence state, with stricter release gates for high-risk claim types.

---

## 5. Required canonical claim/evidence model

Each lesson claim should carry:
- claim_id;
- source span in say/draw/pronounce/explain;
- claim_type;
- risk_tier;
- subject/capability context;
- evidence_refs;
- independent_oracle_ref where applicable;
- verification_status;
- verifier_id/version;
- limitations/assumptions;
- learner_disclosure_state.

Claim types:
- deterministic_calculation;
- mathematical_identity/transformation;
- empirical_scientific_fact;
- historical/civic/economic fact;
- definition/terminology;
- interpretive/opinion;
- instructional recommendation;
- safety/medical/legal/financial high-risk statement.

Evidence states must remain distinct:
- NO_EVIDENCE;
- SOURCE_INTEGRITY_VERIFIED;
- TEXT_OVERLAP_CANDIDATE;
- SEMANTIC_SUPPORT_REVIEWED;
- INDEPENDENT_ORACLE_PASSED;
- HUMAN_REVIEWED;
- CONFLICTING_EVIDENCE;
- REJECTED;
- UNKNOWN.

Never convert TEXT_OVERLAP_CANDIDATE into VERIFIED.

---

## 6. Independent verification paths

### 6.1 Deterministic calculations

For math/statistics/science calculations:
- compare to an independent oracle;
- verify dimensional consistency;
- preserve exact rational/decimal input;
- test edge cases and numerical tolerances;
- record exact handler digest and oracle version.

### 6.2 Mathematical transformations

- parse expression into canonical symbolic form;
- verify equivalence with independent symbolic engine or exact algebra;
- check domain restrictions and excluded values;
- verify each transformation step, not only final answer.

### 6.3 Empirical facts

- cite approved source with exact source span and revision;
- verify source authority and date;
- compare claim to source semantically;
- detect negation, quantifier, causal and unit mismatches;
- require human/domain review for high-risk curriculum claims.

### 6.4 Interpretation

- label interpretation as interpretation;
- cite supporting material if present;
- do not represent it as an objectively verified fact.

### 6.5 High-risk domains

Legal, health, finance and safety claims require stricter policy and potentially refusal/qualified educational context. A text-overlap score is not a safe release gate.

---

## 7. Risk-tiered release policy proposal

| Tier | Claim type | Minimum evidence | Release behavior |
|---|---|---|---|
| T0 | formatting, non-factual presentation | schema validation | release |
| T1 | deterministic formula/calculation | independent oracle + domain checks | release with assumptions |
| T2 | empirical/curriculum fact | approved source + semantic support | release with citation/status |
| T3 | high-risk health/legal/financial/safety | authoritative source + strict domain review | restricted/qualified or reject |
| UNKNOWN | insufficient evidence | none | visible unverified label or ask for source |

A lesson may contain claims from multiple tiers. The release envelope must preserve per-claim status rather than assign one misleading global boolean.

---

## 8. Learner-facing disclosure contract

The UI should show concise, localized status:
- "গণনাটি স্বাধীনভাবে যাচাই করা হয়েছে" only when an oracle passed;
- "প্রদত্ত নোটের সঙ্গে মিলিয়ে দেখা হয়েছে; এটি পূর্ণ সত্যতা যাচাই নয়" for note-overlap/source check;
- "এই ব্যাখ্যার জন্য অনুমোদিত উৎস পাওয়া যায়নি; সাধারণ জ্ঞানভিত্তিক এবং স্বাধীনভাবে যাচাই করা হয়নি" when no approved source exists;
- conflicting source status when sources disagree.

Do not show technical enum names or internal hashes to the learner. Keep detailed provenance in diagnostics/audit records.

A source citation should identify the actual source and relevant passage. A source-overlap status is not a citation.

---

## 9. Integration design

The release pipeline should be:
1. generate structured lesson;
2. normalize and validate schema;
3. extract candidate claims from every prose/board/speech field;
4. classify claims and risk tier;
5. verify calculations with independent oracles;
6. verify source integrity and semantic support for factual claims;
7. collect conflicting/unknown claims;
8. apply risk-tier release policy;
9. attach claim-level evidence envelope;
10. render learner-visible disclosure;
11. persist only approved metadata under privacy policy.

ClaimEvidenceAuditor can remain as one source-integrity/lexical-overlap diagnostic. Rename its status labels if needed to prevent consumers from treating it as a fact verifier. It must not be the only verifier.

---

## 10. Required tests

1. Lesson with no source receives NO_EVIDENCE and visible learner disclosure.
2. Lesson with text overlap but false negation is not marked semantically verified.
3. Numeric value with wrong unit fails dimensional/oracle checks.
4. Formula transformation with invalid domain is rejected.
5. Local-note quote present but interpretation reversed is rejected.
6. ClaimEvidenceAuditor result cannot set independent_truth_verification=true.
7. Every factual claim in pronounce/explain is extracted, not only say/draw.
8. A lesson with mixed claim tiers receives per-claim states.
9. Conflicting sources produce CONFLICTING_EVIDENCE.
10. High-risk claims cannot be released from lexical overlap alone.
11. UI displays source/oracle state without exposing internal diagnostics.
12. API response cannot label _grounded=true unless the approved verifier policy passed.

---

## 11. Readiness state

| Area | Status |
|---|---|
| Structural lesson validation | IMPLEMENTED |
| Local note grounding heuristic | IMPLEMENTED |
| ClaimEvidenceAuditor source/hash/overlap signal | IMPLEMENTED, STANDALONE |
| ClaimEvidenceAuditor integrated in lesson path | NOT FOUND |
| Independent calculation oracle release gate | NOT IMPLEMENTED IN LESSON ROUTE |
| Semantic claim support | NOT IMPLEMENTED |
| Per-claim evidence envelope | NOT IMPLEMENTED |
| Risk-tier release gate | NOT IMPLEMENTED |
| Learner-visible unverified status | NOT IMPLEMENTED |
| Claim extraction from pronounce/explain | NOT IMPLEMENTED IN LESSON RELEASE |
| Live source/claim release verification | NOT RUN |

**Final status:** IN_RESEARCH / DRAFT. Current lesson generation is structurally validated and may use a local-note overlap heuristic, but claim-level verification and learner-visible evidence release are not integrated. ClaimEvidenceAuditor is not a truth oracle and is not called by the current lesson path.
