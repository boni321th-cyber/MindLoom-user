# 25-Subject Evidence Policy Matrix & Claim Verification Requirements

**Document ID:** MINDLOOM-ARCH-EVIDENCE-171  
**Research batch:** 168  
**Status:** IN_RESEARCH / DRAFT — subject-level policy proposal grounded in official standards/reference sources; not an approved production release policy  
**Source baseline:** main SHA `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Scope:** Define minimum evidence and verification classes across all 25 engines. This is a policy matrix, not a curriculum/topic catalogue and not a claim that every listed source is already integrated.

## 1. Executive decision

A single evidence score or source ranking cannot safely govern 25 different disciplines. MindLoom needs one common evidence envelope and state machine, with subject-specific rules for source authority, freshness, reproducibility, independent checks and expert review.

Evidence must be selected by the **claim type and decision risk**, not by a global website ranking. A government source can be authoritative for an official statistic but not necessarily for a causal scientific claim; a peer-reviewed article can be relevant research but not the current legal rule; a standards document can define a normative requirement but not prove a device passed it.

The policy separates:
- source authority and provenance;
- method quality / risk of bias;
- reproducibility or independent oracle;
- temporal and jurisdictional applicability;
- rights to ingest, quote, transform and display;
- human/expert review;
- claim-level support and uncertainty.

No retrieved source, hash, citation, human approval or model self-critique alone proves truth.

## 2. Cross-subject evidence classes

| Class | Meaning | Typical use | Does not prove |
|---|---|---|---|
| A — Normative authority | Current law, regulation, formal standard, official specification or governing rule | Legal obligations, accounting rules, engineering standards, accessibility conformance | That a particular implementation complies |
| B — Official primary record/data | Government, regulator, scientific agency, original archival record, official dataset or instrument record | Statistics, astronomy, geography, historical records, official election data | Interpretation, causation or completeness |
| C — Peer-reviewed research / systematic synthesis | Research articles, systematic reviews, meta-analysis, consensus assessment | Scientific explanations, social/behavioral claims, health evidence | Universal applicability or absence of bias |
| D — Validated reference resource | Maintained scientific database, reference material, curated corpus, validated instrument | Constants, spectra, terminology, language reference, psychometric instrument | Freshness or validity outside its documented scope |
| E — Primary artifact / original work | Original text, score, artwork, dataset, code, contract or source document | Humanities, arts, language, software, business records | Authorial intent, authenticity or legal status without provenance |
| F — Secondary explanation | Textbook, reputable teaching resource, expert commentary | Pedagogical explanation and synthesis | Primary-source authority |
| G — Unverified contribution | Learner upload, forum post, unsourced webpage, model output | Discovery leads, hypotheses, user-provided context | Established fact |

Classes are contextual, not a universal linear hierarchy. For example, a primary historical document is evidence of what that document says; it may not be reliable evidence that the described event occurred exactly as written.

## 3. Minimum claim verification modes

1. **Deterministic recomputation:** independent implementation/oracle for mathematical and computational outputs; record input and output identity.
2. **Property / metamorphic verification:** invariants, dimensional consistency, conservation laws, monotonicity, symmetry or round-trip properties where applicable.
3. **Reference-data comparison:** compare to independently maintained reference datasets with version, units, uncertainty and provenance.
4. **Source triangulation:** independent sources with known dependencies; do not count syndicated copies as independent corroboration.
5. **Primary-record inspection:** exact law/standard/archival record/data release, including version and effective date.
6. **Instrument / method validation:** validity, reliability, calibration, sampling and population fit.
7. **Expert review:** domain-qualified review with scope and rationale; required where correctness cannot be established computationally.
8. **Learner outcome evaluation:** measure comprehension, transfer and retention; never substitute this for factual correctness.

A result may require multiple modes. Example: a chemistry calculation needs formula/method correctness and validated input data; a clinical recommendation requires systematic evidence, local context and professional boundaries; a legal statement needs current jurisdiction-specific authority.

## 4. 25-subject policy matrix

| # | Subject | Preferred source evidence (task-dependent) | Independent verification / oracle | Freshness, scope and mandatory caveats |
|---:|---|---|---|---|
| 1 | Mathematics | Definitions/proofs from authoritative textbooks or scholarly sources; formal specifications for conventions; exact problem inputs | SymPy/SciPy/Z3 or independent exact arithmetic; substitution, proof checker, property/metamorphic tests; oracle must be separately implemented | State assumptions, domains, units and numerical tolerances. Symbolic agreement is not proof if both paths share the same flawed parser or formula. |
| 2 | Physics | Peer-reviewed research, metrology institutes, standards, instrument datasets and established reference texts | Dimensional analysis, limiting cases, conservation laws, independent numerical solver and NIST/SI reference values | Record frame, boundary conditions, constants/version, uncertainty and model validity range. |
| 3 | Chemistry | IUPAC recommendations/Color Books, curated chemical databases, NIST Chemistry WebBook, peer-reviewed experimental data | Stoichiometric atom/charge balance; independent thermodynamic calculation; structure validation; compare reference spectra/constants with provenance | Distinguish idealized textbook chemistry from measured conditions; include temperature, pressure, solvent, phase, purity and uncertainty. IUPAC Gold Book entries may be superseded, so verify current recommendations. |
| 4 | Biology | Primary peer-reviewed studies, curated sequence/protein databases, taxonomic authorities, public health/scientific agencies | Sequence alignment/reference database checks, phylogenetic/method checks, reproducible statistical analysis and expert review | Taxonomy and genomic annotations change; species/strain, assembly, accession, date, sample and ethical limits must be explicit. |
| 5 | Statistics | Official statistical methodology, peer-reviewed methods, primary datasets and validated software documentation | Independent calculation in R/SciPy/statsmodels; hand-check formulas; simulation, residual and assumption diagnostics | State sampling frame, missingness, estimator, uncertainty, test assumptions, multiple testing and causal limits. |
| 6 | Geography | National mapping agencies, geodetic authorities, official census/environmental data, peer-reviewed geospatial datasets | Coordinate/reference-system checks, geodesic oracle, topology validation, area/distance independent computation | Preserve CRS, datum, scale, resolution, boundary vintage, time and uncertainty; do not mix incompatible geographic units. |
| 7 | History | Original archives, contemporaneous records, official catalogues, archaeology reports, scholarly monographs and peer-reviewed historiography | Cross-source corroboration, provenance/authenticity assessment, chronology consistency and specialist review | Distinguish primary source from later interpretation; record creator, date, archive, translation, bias and historiographical dispute. |
| 8 | Economics | Official national accounts, central-bank/regulator datasets, original research, transparent methods and current policy documents | Recompute equations/statistics; sensitivity analysis; compare independent datasets and model assumptions | Identify country, currency, price base, seasonality, period, population, causal identification and model limitations. |
| 9 | ICT | Current official standards/specifications, vendor documentation for product behavior, regulator guidance and reproducible experiments | Protocol conformance tests, known vectors, interoperability tests and independent calculations | Vendor documentation is authoritative only for that vendor/version; record product/version, protocol revision and configuration. |
| 10 | English | Reputable dictionaries, grammar references, style guides, licensed corpora and original texts | Corpus concordance, independent grammar examples, source-text comparison and qualified language review | Register, dialect, region, historical period and audience matter; corpus frequency is descriptive, not a universal grammar rule. |
| 11 | Bangla | Bangla Academy and other recognized lexicons/grammar references, primary literary texts, curated corpora and scholarly linguistic research | Orthographic/grammar checks against versioned references, corpus examples and native-language expert review | Preserve regional variation, সাধু/চলিত register, transliteration policy, Unicode normalization and context-dependent meaning. |
| 12 | Astronomy | NASA/JPL ephemerides and mission data, IAU conventions, peer-reviewed observations and instrument archives | Independent orbital/coordinate computation, unit/frame checks and comparison with JPL Horizons or versioned reference data | Time scale, epoch, observer location, coordinate frame, aberration, model version and observational uncertainty are mandatory. |
| 13 | Electronics | Current IEC/IEEE standards, component manufacturer datasheets, NIST metrology and measured circuit data | Circuit simulation plus hand analysis, KCL/KVL, power/thermal bounds and measured reference values | Datasheet revision, tolerance, temperature, frequency, load, topology and safety class must be explicit. Simulation does not certify hardware safety. |
| 14 | Music | Original score/recording, composer/performer metadata, musicological scholarship, instrument specifications and licensed corpora | Pitch/rhythm/harmony analysis with independently defined conventions; compare notation/audio alignment and expert listening | Tuning system, temperament, key/context, meter, performance variation, arrangement and copyright/licensing must be explicit. |
| 15 | Computer Science | Language/runtime specifications, official standards, original code, peer-reviewed algorithms and security advisories | Independent test vectors, compiler/runtime execution, formal methods, complexity proof and differential testing | State language/compiler/runtime version, platform, threat model, input bounds and nondeterminism. A passing unit test does not prove security. |
| 16 | Business Management | Company filings, contracts, regulator records, audited reports, primary operational data and peer-reviewed management research | Recompute unit economics/financial ratios; sensitivity/scenario analysis; reconcile to audited records | Separate actual from forecast, assumptions from facts, nominal from real, and company-specific from generalizable claims. |
| 17 | Accounting & Finance | Current IFRS/IASB or applicable local GAAP, regulator filings, audited financial statements and official market data | Reconcile statements, independently recompute ratios/cash flows, test accounting identities and compare to source disclosures | Jurisdiction, reporting framework, effective date, currency, consolidation, restatement and standard licence must be tracked. IFRS content integration may require a licence. |
| 18 | Psychology | Peer-reviewed research, validated instruments, AERA/APA/NCME testing standards, ethical guidance and original study data | Psychometric validity/reliability analysis, replication/meta-analysis and qualified professional review | Population, language, norms, construct validity, reliability, consent and test currency matter. Do not diagnose or infer traits from weak proxies. |
| 19 | Sociology & Anthropology | Peer-reviewed ethnography, primary fieldwork, official census/survey data, curated social datasets and community-authored sources | Reproducible qualitative coding, inter-rater agreement, statistical replication and reflexive expert review | Sampling, positionality, consent, cultural context, translation, privacy and non-generalizability must be explicit. |
| 20 | Political Science | Official constitutions/laws, election commission records, government datasets, primary speeches/documents and peer-reviewed research | Recompute electoral rules/results; compare independent datasets; identify causal design and source dependencies | Jurisdiction, date, electoral system, contested status, methodology and politically sensitive framing must be explicit. |
| 21 | Philosophy & Ethics | Original primary texts, reliable critical editions/translations, peer-reviewed scholarship and formal logic references | Formal validity checks for symbolic arguments; premise/conclusion trace; competing interpretations reviewed by scholars | Logical validity does not establish sound premises; distinguish normative conclusion, descriptive fact and interpretive disagreement. |
| 22 | Law | Current official statutes, regulations, court judgments, gazettes and regulator guidance for the exact jurisdiction | Citation/section validation, effective-date and amendment chain, precedent status, jurisdiction and qualified legal review | Jurisdiction and date are mandatory. Clearly distinguish law from commentary; do not present general education as legal advice. |
| 23 | Engineering | Applicable current standards, manufacturer specifications, material data, validated engineering texts and measured project inputs | Independent calculation, simulation, safety factors, sensitivity and code/standard conformance review | State design code/version, load cases, boundary conditions, material grade, uncertainty and licensed professional sign-off where required. |
| 24 | Health & Sports Science | WHO/public health guidance, systematic reviews, clinical practice guidelines, validated sport-science methods and primary studies | GRADE-like certainty assessment for health recommendations; reproducible calculations, validated measurement and expert review | Distinguish educational information from diagnosis/treatment; population, age, contraindications, date, local context and uncertainty mandatory. |
| 25 | Arts & Design | Original artifacts, artist/creator records, material/process references, peer-reviewed design research and current accessibility standards | Measurable checks where possible (e.g. WCAG contrast), reproducible geometry/color calculations and expert critique for aesthetic judgments | Separate objective accessibility/usability checks from subjective taste; record medium, viewing conditions, color profile, audience and rights. |

## 5. Minimum subject-specific verification gates

### 5.1 Exact / computational disciplines
Mathematics, Statistics, Physics, Chemistry, Astronomy, Electronics, Geography and computational Engineering tasks should declare:
- canonical input schema and units;
- independent oracle or explicitly weaker property check;
- precision/tolerance and singular/degenerate input behavior;
- reference-data version and uncertainty where external constants are used;
- worst-case CPU/memory and output bounds.

### 5.2 Empirical and life/social sciences
Biology, Psychology, Sociology & Anthropology, Economics, Political Science, Health & Sports Science and empirical History tasks should declare:
- population, sample and sampling frame;
- study design, confounders and risk of bias;
- operational definitions and measurement validity;
- ethics/consent/privacy and dataset licensing;
- uncertainty and limits to generalization;
- whether claims are descriptive, predictive or causal.

### 5.3 Normative / interpretive disciplines
Law, Accounting & Finance, Business Management, Philosophy & Ethics, ICT standards and parts of Engineering should declare:
- jurisdiction/standard/framework and exact version/effective date;
- authoritative text and amendment/revision chain;
- interpretive assumptions and dissenting views;
- whether the result is explanation, calculation, compliance check or professional advice;
- mandatory expert sign-off boundary.

### 5.4 Language, arts and music
English, Bangla, Music and Arts & Design should declare:
- corpus/edition/recording/artifact provenance;
- language/register/dialect, notation/tuning or medium conventions;
- objective measurable checks separately from expert or aesthetic judgment;
- rights and permitted quotation/transformation;
- reviewer expertise and audience/context.

## 6. Evidence freshness and revocation policy

Freshness is not one global TTL. Use claim-specific invalidation triggers:

- **Law / regulations / standards / accounting rules:** re-check current version and effective date before presenting as current; superseded sources remain historical evidence only.
- **Health / psychology practice guidance:** require guideline version, publication/update date, population fit and explicit evidence certainty; stale guidance cannot silently remain current.
- **Astronomy / weather-like physical data / market/economic data:** store observation/ephemeris time, time scale, data release and query parameters.
- **Statistics / census / geography:** store release vintage, geographic boundaries and revision history.
- **Biology / chemistry databases:** store accession/database release and organism/compound identifiers.
- **History / humanities:** preserve original date and archive metadata; later discoveries update interpretation but do not rewrite original records.
- **Language / arts / music:** edition, corpus or recording version; variation is often contextual rather than simply stale.

Revocation must invalidate retrieval eligibility and cached contexts. It must not erase legally required audit records, but deleted/restricted content must not remain available through embeddings, search indexes, logs or lesson caches beyond the documented deletion window.

## 7. Cross-subject verification anti-patterns

Reject these as evidence:
- the same model generating and grading its own answer;
- one library checking itself using the same implementation or formula;
- duplicated/syndicated webpages counted as independent sources;
- a high lexical overlap score presented as entailment;
- a source citation without exact claim/locator mapping;
- source authority inferred from domain name alone;
- a recent date used as a proxy for authority;
- human approval without authenticated identity, role and scope;
- a test that only asserts the function did not crash;
- a model confidence score used as truth probability;
- a single universal numeric quality score across different evidence classes.

## 8. External reference anchors

These are initial authoritative anchors, not a closed list or automatic allowlist:

- NIST Metrology describes traceability as an unbroken calibration chain to specified measurement standards and provides reference materials/data and uncertainty resources: https://www.nist.gov/topics/metrology
- IUPAC Color Books identify expert-ratified terminology/nomenclature references; the Gold Book itself warns some entries may be superseded, so current recommendations must be checked: https://iupac.org/what-we-do/books/color-books/ and https://goldbook.iupac.org/
- NIST Chemistry WebBook distributes Standard Reference Data for chemical species, reactions and physical properties: https://webbook.nist.gov/
- NASA/JPL Horizons provides configurable ephemerides; query parameters, observer, time and reference frame must be preserved: https://ssd.jpl.nasa.gov/horizons/ and https://ssd.jpl.nasa.gov/horizons/manual.html
- WHO guideline development uses systematic evidence review and GRADE certainty assessment; applicability and local contextualization remain necessary: https://www.who.int/publications/i/item/9789289060028 and https://www.who.int/our-work/science-division/quality-assurance-norms-and-standards
- AERA/APA/NCME Standards for Educational and Psychological Testing provide a recognized framework for validity, reliability and fairness: https://www.apa.org/science/programs/testing/standards.aspx
- APA ethics guidance requires assessment instruments to be appropriate for the intended use and population, and validity/reliability limitations to be disclosed: https://www.apa.org/ethics/code/index
- IPCC describes multi-stage review and calibrated confidence language reflecting evidence and scientific agreement: https://www.ipcc.ch/about/preparingreports/
- IFRS Foundation provides issued standards and notes licensing conditions for product/service integration: https://www.ifrs.org/issued-standards/ and https://www.ifrs.org/issued-standards/list-of-standards/
- IEEE Standards Association maintains standards and revision/withdrawal information for engineering and computing: https://standards.ieee.org/standard/
- ISO provides a current standards catalogue and revision information: https://www.iso.org/standards.html

## 9. Acceptance criteria

This matrix is ready for architecture approval only after:
1. each subject policy is reviewed by a suitably qualified domain reviewer;
2. Bangladesh-specific law, curriculum, standards and source context are added where MindLoom targets Bangladesh learners;
3. exact source classes and permitted-use/licensing rules are attached to the canonical evidence schema;
4. each capability declares its required verification mode and no unsupported universal pass score is used;
5. the system can preserve source/version/uncertainty and claim-to-evidence links end-to-end;
6. high-risk domains have explicit non-advice and human-review boundaries;
7. independent-oracle coverage is mapped to actual capability handlers, not only subject labels.

## 10. Next batch

**Batch 169 — Canonical Claim Verification State Machine & Independent Oracle Registry.**

Define evidence/claim states, transitions, allowed promotion actors, revocation, dispute handling and oracle independence criteria. Reconcile with existing ClaimEvidenceAuditor, EvidenceVerifier, curriculum registry and lesson release contracts; do not create another parallel state machine.

No code, dependencies, tests, database, storage, account, merge or deployment changed in Batch 168.
