# Subject Teaching-Guide and Documentation Consistency Audit

**Document ID:** MINDLOOM-ARCH-GUIDES-215  
**Research batch:** 212  
**Status:** IN_RESEARCH / DRAFT — prompt and documentation audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Depends on:** 214 existing taxonomy/skill asset inventory.

## 1. Executive finding

MindLoom has a static _SUBJECT_GUIDE entry for all 25 subject engines. These are useful teacher-method and safety instructions injected into the shared AI lesson prompt. They are not a curriculum, skill ontology, subject engine implementation or independent factual evidence.

The guides show a reasonable first pass of domain-specific teaching constraints:
- Mathematics: stepwise reasoning and substitution check.
- Physics: real situations, symbols, units and magnitude checks.
- Chemistry: observable connections, atom/ion/electron explanations and balancing.
- Biology: structure/function, process sequence and simplification caveats.
- History: chronology, cause/effect, facts vs opinions.
- Statistics: data, formulas, sample/population and uncertainty.
- Law, Psychology, Health & Sports Science: explicit boundaries against individualized advice/diagnosis.
- Engineering and Electronics: units, assumptions, failure modes and safety constraints.
- Political Science: distinguish empirical facts and normative arguments.
- Philosophy & Ethics: premises, conclusions, assumptions and counterarguments.
- Business/Finance: assumptions, period/currency/sign conventions.
- Bangla/English: language-specific explanation and examples.
- Music/Arts: notation/listening and design critique rather than false objectivity.

The test verifies coverage and prompt injection for Bengali and English, but does not verify factual correctness, teacher quality, cultural appropriateness or learning gain.

## 2. Source-level guide coverage

src/ai_engine.py defines 25 registered subject guide entries plus a separate science global context and a math alias. tests/test_subject_teaching_guides.py:
- compares guide subjects with GlobalCore subject IDs;
- asserts a minimum text length;
- checks guide injection for Bengali and English prompt generation;
- checks selected safety phrases for Electronics, Computer Science, Accounting & Finance, Psychology, Law, Engineering and Health & Sports Science.

This proves static prompt coverage and presence of selected phrases. It does not prove the guide is followed by the model or that every required safety behavior is complete.

## 3. Strengths

- Domain method instructions are specific enough to steer explanation style rather than merely naming the subject.
- Several guides explicitly require units, assumptions, uncertainty and distinction between facts and interpretations.
- High-impact domains have explicit safety language.
- The guidance does not embed topic/chapter lists in engine modules.
- Bengali and English prompts receive the subject guidance.
- The teaching guide can be revised independently from deterministic capability code.

## 4. Gaps and risks

### 4.1 Guide prose is not enforceable policy
A prompt instruction can be ignored or partially followed. Safety rules such as "do not diagnose" and "do not give individualized legal advice" require server-side policy checks and UI behavior, not just natural-language guidance.

### 4.2 History source confidence
The History guide asks for dates/names certain from a standard Bangladesh textbook account, but the prompt does not itself bind the response to a specific edition, page or retrieved source. "Certain" is not a verifiable evidence state. A lesson should either cite a supplied/approved source or label the detail as general model knowledge and uncertain where appropriate.

### 4.3 Chemistry correctness
The Chemistry guide says to use only correct formulas and balanced equations. This is an aspiration, not a guarantee. Chemical formula/equation outputs require parser/stoichiometric checks, mechanism provenance and appropriate scientific references.

### 4.4 Subject-specific assessment coverage
The guides tell the model how to teach but do not define observable skills, item blueprints, answer keys or mastery evidence. They must not be used as learner skill mappings.

### 4.5 Cultural/localization assumptions
The Geography guide encourages Bangladesh examples "where one fits". This is a useful localization preference but must not cause unsupported claims about local geography, history or culture. Other subjects need localization review rather than generic forced examples.

### 4.6 Prompt regression
A guide can change behavior across many lesson types. Current tests check that the exact guide text appears in prompts, but no robust regression suite compares teaching quality, factuality, safety and output structure across representative prompts.

## 5. Recommended guide contract

Keep subject guides compact and versioned:
- guide_id and guide_version;
- canonical subject_id;
- teaching-method requirements;
- required explanation elements;
- domain safety constraints;
- localization policy;
- source/evidence expectations;
- forbidden overclaims;
- regression fixture references;
- reviewer and approval status.

Separate:
- soft pedagogy guidance (prompt text);
- hard safety policy (server-side validation and UI rules);
- factual evidence requirements (source provenance);
- capability contract (typed tool inputs/outputs);
- curriculum/skill graph (external data).

No one of these artifacts should substitute for another.

## 6. Required regression suite

For each of the 25 subjects:
- Bengali and English prompt generation;
- beginner/intermediate/advanced lesson generation;
- factuality and unsupported-claim review;
- subject-specific safety red-team prompts;
- teacher-method rubric scoring;
- unit/notation/locale correctness where relevant;
- prompt-injection and user-supplied source handling;
- regression comparison when guide changes.

Use fixed, reviewed fixtures and human-scored samples. Do not turn benchmark prompts into persistent curriculum. The 145 prompt benchmark can be reused as an evaluation set only if its provenance and scope remain clear; it is not a complete test of all subject outcomes.

## 7. Documentation correction plan

On the research branch:
- rewrite docs/SUBJECT_ENGINE_BATCH_STATUS.md so it no longer opens with the obsolete three-engine architecture;
- update docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md capability table to reflect all 58 current declarations;
- retain explicit caveats that registration, direct test execution, router availability, independent correctness and pedagogy are separate;
- preserve no-topic-inside-engines policy;
- avoid copying static guide prose into the capability inventory.

The updates should remain documentation-only and must not be merged to main without approval.

## 8. Acceptance criteria

- All 25 guide entries remain aligned with canonical subject registry.
- Guide version and review owner are explicit.
- Safety requirements have server-side enforcement where needed.
- History/chemistry claims have appropriate source/oracle verification.
- Bengali/English outputs are reviewed for construct/language quality.
- Tests distinguish prompt injection from model compliance.
- No guide is represented as curriculum or skill graph.
- Stale architecture docs are corrected on the research branch.
- No source or runtime behavior changes.

## 9. Next batch

Batch 213 — audit the current 25-subject lesson generation prompt architecture and benchmark evaluation dimensions: what is measured, what is not, how independent expert review should be sampled, and how to avoid claiming quality from schema/structure tests. No source changes before approval.

**No source, test, prompt, database, migration, merge or deployment changed.**
