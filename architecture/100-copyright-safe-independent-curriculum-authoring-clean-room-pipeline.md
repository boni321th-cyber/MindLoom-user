
# 100 — Copyright-Safe Independent Curriculum Authoring: Facts, Formulas, Expression & Clean-Room Lesson Pipeline

**Batch:** 97 — rights-aware independent learning-content architecture  
**Status:** IN_RESEARCH / DRAFT — international copyright principles and Bangladesh-law cross-check; legal counsel review required  
**Scope:** TRIPS Article 9(2)/10(2), WIPO idea-expression guidance, Bangladesh Copyright Act 2023 database and reproduction rights, NCTB source use, independent lesson generation, clean-room authoring and provenance.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive decision

MindLoom can build a high-quality curriculum-aligned teaching system without copying the expressive wording and page layout of a textbook. The safe architecture must distinguish:

1. **Underlying ideas, facts, scientific principles, mathematical concepts and methods** — copyright generally does not protect these as such.
2. **The textbook's expression** — prose, diagrams, illustrations, worked-example narrative, translation, and original selection/arrangement may be protected.
3. **The technical acts used to obtain and process the source** — downloading, OCR, electronic storage, chunking, embeddings, retrieval and prompt submission may independently involve reproduction or other rights, even if the final lesson is original.

The WTO TRIPS Agreement Article 9(2) states that copyright protection extends to expressions, not ideas, procedures, methods of operation or mathematical concepts as such. Article 10(2) separately protects compilations of data where their selection or arrangement is an intellectual creation, without extending that protection to the underlying data/material itself.

Official source:
- https://www.wto.org/english/docs_e/legal_e/trips_e.htm

WIPO explains the same idea-expression distinction and notes that written instructions/sketches explaining a method can be protected even though the underlying method is not:
- https://www.wipo.int/en/web/copyright/protection
- https://www.wipo.int/en/web/copyright/faq-copyright

**Critical limitation:** independently authoring the final lesson does not automatically legalise an unlicensed source-ingestion process. The source access/OCR/storage rights gate remains separate.

## 1. Legal principle and Bangladesh cross-check

### 1.1 TRIPS Article 9(2): expression versus idea

Bangladesh is a WTO Member. TRIPS Article 9(2) provides the international baseline that copyright protects expression, not ideas, procedures, methods of operation or mathematical concepts as such.

This supports independent use of:
- physical laws and mathematical relationships;
- algebraic identities and standard equations;
- scientific facts and measured values;
- units and conversion rules;
- general methods of solving a problem;
- independently calculated answers.

It does not grant permission to copy the textbook's:
- explanation paragraphs;
- distinctive problem narratives;
- original diagrams and illustrations;
- page design and visual composition;
- translation/adaptation;
- original selection or arrangement of material.

Source:
- https://www.wto.org/english/docs_e/legal_e/trips_e.htm#article9

### 1.2 TRIPS Article 10(2): compilation and selection/arrangement

TRIPS Article 10(2) protects data/material compilations where selection or arrangement constitutes an intellectual creation. The protection does not extend to the underlying data/material.

Bangladesh Copyright Act 2023 section 2(16) defines a database as an original collection arranged systematically or methodically in which the author's own intellectual expression is present and which can be used electronically or otherwise.

Implications:
- raw formulae and facts are not protected merely because they appear in a book;
- an original chapter selection, table arrangement, curated sequence, explanatory grouping or database compilation may be protected;
- MindLoom should not assume that copying an entire textbook's topic/example sequence is risk-free merely because individual scientific facts are unprotected;
- independently construct a curriculum ontology from authorised curriculum outcomes, standard subject taxonomy and MindLoom's own pedagogical design.

Sources:
- https://www.wto.org/english/docs_e/legal_e/trips_e.htm#article10
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en

### 1.3 Bangladesh Copyright Act 2023 still governs the technical source operations

Section 2(7) includes reproduction and material storage in electronic/digital form, translation and adaptation in copyright rights. Section 3(1)(b) includes retrievable digital/electronic availability within publication.

Therefore the distinction is:

| Question | Legal treatment |
|---|---|
| Can MindLoom independently teach the equation \(v^2=u^2+2as\)? | The mathematical concept itself is not protected as such; the lesson's expression must be original |
| Can MindLoom calculate a result from user-supplied values? | The mathematical result is a fact/calculation; avoid copying the textbook's distinctive explanation |
| Can MindLoom copy the textbook's worked-example paragraph? | Potentially reproduces protected expression |
| Can MindLoom copy/trace the textbook diagram? | Potentially reproduces protected artistic expression |
| Can MindLoom OCR and persist the whole page to build RAG? | Separate reproduction/storage question; requires licence or counsel-approved legal basis |
| Can MindLoom produce a new translation of a textbook paragraph? | Translation/adaptation rights may apply |
| Can MindLoom store a topic/page locator? | Lower risk than copying expression, but review metadata/database and contract terms |
| Can MindLoom replicate the full chapter selection/order? | Could implicate original selection/arrangement/database rights |

No row is a definitive legal opinion; the exact facts, licence and current Bangladeshi rules matter.

## 2. Example: kinematics without copying the textbook's expression

The standard constant-acceleration equation:
\[
v^2=u^2+2as
\]
is a mathematical/physical relationship. It can be taught through MindLoom's own explanation, diagram, assumptions and newly written examples.

A clean-room fact specification could contain:
- concept: constant-acceleration kinematics;
- variables: initial velocity \(u\), final velocity \(v\), acceleration \(a\), displacement \(s\);
- equation: \(v^2=u^2+2as\);
- model assumptions: one-dimensional motion, constant acceleration, consistent signed axis;
- dimensional check: both sides have units of velocity squared;
- domain caveats: equation does not describe arbitrary variable-acceleration motion without further modelling.

The authoring system then creates:
- a new teacher-style explanation;
- an independently designed board sequence;
- a new diagram from first principles;
- a fresh example with a different scenario and independently selected values;
- an independent numerical oracle and unit/sign checks.

It must not copy the textbook's exact prose, distinctive story, image, worked-example layout or unique explanatory sequence. The underlying equation and general method remain available to teach.

### 2.1 Example fact specification versus copied expression

| Source item | Clean-room fact record | Do not retain/copy without permission |
|---|---|---|
| Equation | Formula and variable meanings | Textbook paragraph introducing the equation |
| Unit conversion | Conversion factor and exact value | Distinctive prose/table layout |
| Worked example | Input values, assumptions, independently checked answer | Full question narrative and solution wording |
| Diagram | Abstract geometry/axes/relations | Scanned or traced illustration |
| Learning outcome | Independently written skill statement | Verbatim full objective sentence |
| Topic sequence | Concept prerequisites and dependency relations | Entire original selection/arrangement if protectable |

A factual record must remain minimal and must not become a disguised copy of the source page.

## 3. Clean-room lesson-authoring pipeline

### Gate 0 — source rights approval

Before any automated download/OCR/extraction:
- verify source work, edition and rightsholder;
- check whether the planned operation is licensed;
- attach permission/exception evidence;
- enforce retention and vendor constraints;
- deny if rights status is UNKNOWN.

This gate is independent of lesson originality.

### Gate 1 — authorised source review

If source review is permitted:
- inspect only the authorised pages/sections;
- do not ingest more pages than the licence allows;
- record PDF hash, page pointer and review scope;
- do not store full page images/OCR unless the licence permits;
- use an authorised human reviewer where OCR or image access is not covered.

### Gate 2 — minimal fact/claim extraction

Extract only what is needed to understand and verify the underlying subject:
- scientific/mathematical facts;
- equations and variable definitions;
- units and conversion factors;
- model assumptions;
- numeric inputs and calculated results;
- prerequisite relations;
- uncertainty or source conflict;
- source edition and page locator.

Do not copy narrative paragraphs, captions, diagram artwork, question wording or long text excerpts into the fact record.

### Gate 3 — expression quarantine

The fact record is separated from the source expression:
- source OCR/page image is not passed to the lesson writer;
- raw source expression is not stored in the general lesson corpus;
- source image/text remains in a restricted licensed-review vault only if permission allows;
- the writer receives the factual specification and approved learning outcome, not the textbook page.

This is an authorship-risk control, not a legal cure for an unlicensed OCR process.

### Gate 4 — independent lesson authoring

The lesson writer creates:
- original teacher language;
- original analogy and explanation;
- original example context and numbers;
- original diagram/visual composition;
- original board-operation sequence;
- original Bangla/English wording;
- original voice script.

Avoid distinctive phrase patterns, narrative structure and page composition from the source.

### Gate 5 — independent scientific verification

The content is checked independently:
- formula oracle;
- dimensional analysis;
- boundary and sign tests;
- independent numerical computation;
- domain assumption review;
- curriculum scope review;
- source-conflict resolution.

Correctness verification is separate from copyright review.

### Gate 6 — expression similarity and provenance review

Use similarity checks to flag:
- long exact phrase matches;
- distinctive sentence structure;
- copied numerical question narratives;
- near-identical diagram layout;
- source-specific ordering of explanatory steps.

Similarity tooling is only a screening control. A low similarity score does not prove lawful use, and a high score does not by itself prove infringement. Human review and licence evidence remain necessary.

### Gate 7 — rights-aware release

Before release:
- source rights status must permit the source-processing operations actually used;
- generated lesson must pass originality and accuracy review;
- attribution requirements must be met;
- third-party diagrams/images must have separate rights evidence;
- source claim provenance and edition must be retained;
- takedown/deletion controls must be available.

## 4. Data model separation

Maintain three distinct records.

### 4.1 Source locator record

Contains:
- source_id;
- publisher/rightsholder;
- work title;
- edition/language;
- source file hash;
- official URL;
- printed page/PDF page;
- access date;
- licence/rights case ID.

No page text or image is required for a locator record.

### 4.2 Factual claim record

Contains:
- claim_id;
- concept_id;
- claim_type;
- formula or factual statement;
- variable/unit definitions;
- assumptions;
- independent oracle record;
- confidence;
- source locator references;
- source conflict state;
- reviewer records.

Avoid storing the textbook's original prose. If a quote is required and licensed, store it in a separately permission-controlled evidence store.

### 4.3 Original lesson artifact

Contains:
- lesson_id;
- original explanation text;
- board-operation sequence;
- original diagram specification;
- original example data;
- voice script;
- authoring model/version;
- independent verification report;
- similarity-review report;
- source citations;
- rights approval IDs.

The original lesson artifact must not inherit a source licence unless the licence actually covers derivative/adapted outputs.

## 5. Source-derived content states

| State | Meaning | Release policy |
|---|---|---|
| FACT_CANDIDATE | Underlying fact/equation identified | Not learner-facing yet |
| SOURCE_LOCATED | Exact source edition/page identified | Not verified |
| SOURCE_ACCESS_AUTHORISED | OCR/review operation permitted | Processing allowed only within scope |
| FACT_INDEPENDENTLY_VERIFIED | Independent oracle/teacher confirms factual content | Candidate for authoring |
| ORIGINAL_LESSON_AUTHORED | New expression and visual sequence created | Candidate |
| EXPRESSION_REVIEWED | No obvious copying of protected source expression | Candidate |
| RIGHTS_REVIEWED | Source operations and rights layers approved | Candidate |
| GOLD_RELEASED | Accuracy, provenance, rights, pedagogy and owner gates pass | Learner-facing |

A lesson cannot reach GOLD_RELEASED merely because it is original. It also needs a lawful source-access path and rights review.

## 6. Anti-patterns to prohibit

1. OCR the whole NCTB PDF, store every page, then claim the generated answer is original.
2. Copy a paragraph into a prompt and ask the model to “rewrite it in different words”.
3. Reuse the same worked-example narrative with only changed numbers.
4. Trace the textbook diagram and change its colour.
5. Reproduce the full chapter order and examples while asserting that individual facts are unprotected.
6. Assume that educational purpose alone creates a permission.
7. Treat an attribution or citation as a substitute for a licence.
8. Treat the external dataset's CC BY licence as covering the underlying NCTB textbook.
9. Use a low text-similarity score as proof of lawful use.
10. Allow model providers to retain/train on source material without explicit operation-specific permission.

## 7. Special case: user-uploaded textbooks

A learner may upload a textbook PDF, but possession or upload does not establish ownership or permission to reproduce it.

For user-uploaded material:
- do not assume the user owns copyright;
- explain the platform's processing/retention controls;
- apply the same source rights policy;
- allow user-controlled private study only where the applicable legal basis and product policy support it;
- do not add uploaded content to global training or shared corpora by default;
- separate user-specific access from public/global retrieval.

Any personal-study exception must be established from the applicable Bangladesh law/rules; do not rely on a repealed Act's exception.

## 8. NCTB kinematics corpus application

For the current NCTB 2026 Physics chapter 2 work:
- keep the 2026 PDF OCR/page images outside the production knowledge corpus until rights approval;
- preserve only minimal bibliographic/page locator metadata after legal review;
- keep the 2018 and 2026 editions as separate source records;
- retain the car-braking 60 s/300 s discrepancy as a source conflict, not as a copied lesson;
- derive the kinematics formula, unit conversion and independent arithmetic from general scientific principles;
- create new worked examples and diagrams in MindLoom's own pedagogical style;
- cite NCTB edition/page locators for curriculum alignment without copying the original narrative;
- keep all source-processing and output rights decisions in separate ledgers.

## 9. Batch 97 exit gate

This batch:
- grounds idea-expression separation in TRIPS Article 9(2);
- distinguishes factual data from original selection/arrangement under TRIPS Article 10(2);
- cross-checks the Bangladesh Copyright Act 2023's electronic reproduction/storage and database provisions;
- distinguishes source-processing rights from output originality;
- defines a clean-room fact extraction and independent lesson authoring pipeline;
- defines separate source, fact and original lesson records;
- applies the pipeline to MindLoom's kinematics corpus;
- defines prohibited anti-patterns.

It does not:
- provide a legal opinion;
- author or publish actual lessons;
- authorise OCR/RAG or model training;
- obtain NCTB permission;
- change application code or tests.

**Final status:** IN_RESEARCH / DRAFT. MindLoom can design original lessons around public scientific principles and mathematical methods, but must not use the clean-room approach to bypass the separate legal requirements for source access, OCR, storage or AI processing. No code, tests, dependencies, database, merge or deployment changed.

## 10. References

1. WTO TRIPS Agreement, Article 9(2) and Article 10(2): https://www.wto.org/english/docs_e/legal_e/trips_e.htm
2. WIPO, What Can I Protect with a Copyright?: https://www.wipo.int/en/web/copyright/protection
3. WIPO, Copyright FAQ: https://www.wipo.int/en/web/copyright/faq-copyright
4. Bangladesh Copyright Act 2023, sections 2(7), 2(16), 3 and 14: https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en
5. DFDL, AI-Related Disputes in Asia, Series II, 2026: https://www.dfdl.com/wp-content/uploads/dlm_uploads/2026/10/SERIES-II-AI-Related-Disputes-in-Asia.pdf
6. MindLoom docs 95–99.
