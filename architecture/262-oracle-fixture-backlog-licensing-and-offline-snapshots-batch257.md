# 58-Capability Oracle Fixture Backlog, Dataset Licensing and Offline Reference Snapshot Plan — Batch 257

**Document ID:** MINDLOOM-ARCH-262  
**Research batch:** 257  
**Status:** IN_RESEARCH / DRAFT — source/license research and fixture plan; no data downloaded or tests changed  
**Parent:** Document 261  
**Constraint:** free/local-first; no paid runtime APIs; no unlicensed data redistribution

---

## 1. Executive result

The next quality step is not to add more arbitrary tests. It is to create a small, auditable, offline fixture set whose expected values have clear provenance and a lawful reuse basis.

Key licensing findings:
- NCBI says it does not impose restrictions on molecular database data, but submitter/country rights may still apply to individual records.
- PubChem has contributor-level data provenance and warns that licensing can restrict bulk download for some sources. A PubChem record is not automatically one blanket license.
- Universal Dependencies has mixed treebank licenses; every treebank must be checked individually.
- BanglaNLG is CC BY-NC-SA 4.0, so it is not suitable for bundling into a commercial MindLoom product without separate permission.
- ScienceQA is CC BY-NC-SA, likewise not a default commercial fixture source.
- BDNC/BdTreebankGold provides valuable Bangla resources, but the reviewed pages do not establish a blanket redistribution license; status remains UNKNOWN until the corpus provider confirms it.
- IFRS states that reproducing or distributing IFRS Standards requires permission/licensing; cite the standard and create original formula fixtures rather than copying the standard text.
- MIDI 1.0 core specification is publicly described, but detailed specification access is gated for some materials; do not copy/redistribute the full specification without checking terms.
- NIST public information is generally reusable unless specifically marked copyrighted; source-specific disclaimers still apply.
- NASA scientific data license depends on the dataset's metadata; NASA-led mission data may be CC0 when no restrictive notice exists, but third-party data require separate rights checks.
- RDKit is BSD-licensed; SymPy is New BSD; SciPy is BSD; Z3 is MIT. Open Babel is GPL-2.0 and needs a separate distribution/integration review before being considered as a MindLoom dependency.

**Policy:** no dataset or benchmark is bundled until the exact artifact, source, version, license, commercial-use permission, attribution and redistribution terms are recorded.

## 2. Dataset and software licensing status

| Source | Observed license/terms | MindLoom fixture status |
|---|---|---|
| NCBI molecular databases / GenBank | NCBI states it places no restrictions on molecular data it hosts, but submitter/country rights may exist | CONDITIONAL; check per record/source and retain provenance |
| PubChem | free to use; contributor-specific licenses may restrict bulk downloads and reuse | CONDITIONAL; record source-level provenance and license |
| NIST information / Chemistry WebBook | NIST public information generally reusable unless marked copyrighted; specific product/data disclaimers apply | CONDITIONAL; cite and check each data product |
| NASA science data | dataset-specific license; NASA-led mission data may be CC0 absent restrictive notice; third-party data vary | CONDITIONAL; inspect dataset metadata |
| Universal Dependencies | mixed treebank licenses; some CC BY-SA, some CC BY-NC-SA or other terms | CONDITIONAL; individual treebank LICENSE.txt required |
| UD Bengali-BRU | treebank metadata identifies CC BY-SA 4.0 | POTENTIAL; attribution/share-alike and source README must be preserved |
| UD Bengali-PUD | treebank metadata identifies CC BY-SA 4.0 | POTENTIAL; attribution/share-alike and source README must be preserved |
| Bangladesh National Corpus / BdTreebankGold | corpus pages describe data/annotation but reviewed page did not establish a blanket reuse license | UNKNOWN; request/verify provider license before copying |
| BanglaNLG | CC BY-NC-SA 4.0 | BLOCKED for commercial bundling unless permission/license changes |
| ScienceQA | CC BY-NC-SA | BLOCKED for commercial bundling unless permission/license changes |
| TutorBench | benchmark paper found; dataset license not established in this review | UNKNOWN; do not bundle until repository license verified |
| EduEVAL-DB | paper describes dataset; license not established in this review | UNKNOWN; do not bundle until repository license verified |
| IFRS Standards | IFRS Foundation copyright; reproduction/distribution requires permission or license | BLOCKED for copying standard text; cite and use original fixtures |
| MIDI detailed specification | access/download terms may be restricted to members for some detailed material | UNKNOWN/RESTRICTED; do not redistribute PDF |
| W3C WCAG 2.2 | public W3C specification; use official reference and follow W3C document-license terms | POTENTIAL; cite version and avoid copying large passages |
| RDKit | BSD | SOFTWARE-OK subject to dependency/build review |
| SciPy | BSD | SOFTWARE-OK subject to dependency/build review |
| SymPy | New BSD | SOFTWARE-OK subject to dependency/build review |
| Z3 | MIT | SOFTWARE-OK subject to dependency/build review |
| Open Babel | GPL-2.0 | LEGAL REVIEW before integration/distribution |
| Cantera | license must be checked against exact pinned release/source before adoption | UNKNOWN pending release-specific license check |
| Biopython | license must be checked against exact pinned release/source before adoption | UNKNOWN pending release-specific license check |
| GeographicLib / PROJ | verify exact package/release license before adding as a dependency | UNKNOWN pending release-specific license check |
| ngspice / Xyce / PySpice | verify each package, solver and bundled component license separately | UNKNOWN pending release-specific license check |

A software license and a dataset license are separate records. A BSD/MIT library does not make the data it reads redistributable.

## 3. Offline snapshot architecture

Use a four-part reference layout only after owner approval:

- references/manifests/ — source identity, license, version, retrieval metadata and digest;
- references/raw/ — only raw files whose license explicitly permits local redistribution;
- references/fixtures/ — small normalized test fixtures with provenance;
- references/derived/ — independently computed expected values and derivation notes.

The directory structure is a proposal only; no files or folders were created.

### 3.1 Reference manifest

Each reference snapshot should include:
- reference_id;
- domain/subject/capability;
- title and source organization;
- canonical source URL;
- source record/locator;
- source version/release/edition;
- retrieved_at;
- original publication/update date;
- exact license identifier and URL;
- commercial_use_allowed;
- redistribution_allowed;
- derivative_allowed;
- attribution text;
- share_alike obligations;
- privacy/consent restrictions;
- source file SHA-256;
- normalized fixture SHA-256;
- transformation script/version;
- units/conventions;
- review status and reviewer;
- refresh_due date or refresh trigger.

If license is unknown, fixture_status=blocked and raw data must not be committed.

### 3.2 Snapshot rules

1. CI reads pinned local fixtures only; no live web calls.
2. Every fixture has a stable ID and digest.
3. Source data and normalized fixture are hashed separately.
4. Never silently overwrite an existing fixture; a new source release creates a new version.
5. A refresh produces a diff report and human review.
6. Expected outputs are not regenerated automatically from the handler.
7. Do not use learner data, private student records, health records or personal data.
8. Do not include non-commercial datasets in a commercial product build.
9. Do not bundle copyrighted standards, books, paid reference tables or full MIDI/IFRS documents.
10. If a reference cannot be redistributed, store only metadata, citation, source locator and a manually verified expected value where lawful.

### 3.3 Offline determinism

- no HTTP during unit/CI tests;
- fixed source snapshot version;
- pinned parser/normalizer;
- stable locale/time zone;
- explicit random seed for sampled fixtures;
- deterministic sorting;
- no current-time-derived expected values;
- exact expected output digest;
- source refresh occurs in a separate reviewed process, not test execution.

## 4. Fixture backlog — 25 subject engines

| Subject | Capability fixture backlog | Candidate source/reference | License/reuse gate |
|---|---|---|---|
| Mathematics | exact rational equations, no-solution/infinite-solution, symbolic substitutions | original hand-derived rational fixtures; Z3 MIT; SymPy New BSD | original fixtures are safe; pin solver licenses/versions |
| Physics | projectile/kinematics/work-energy closed forms, dimensional cases | original analytic fixtures; NIST CODATA values; SciPy BSD | NIST item-specific disclaimer and constants edition |
| Chemistry | SMILES/descriptors, atom/mass conservation, equilibrium reference species | NIST Chemistry WebBook; PubChem provenance; RDKit BSD; NASA CEA | PubChem per-source rights; no Open Babel GPL adoption without review |
| Biology | DNA/RNA/ambiguous bases, known reverse complement and translation | original synthetic sequences; NCBI GenBank/BLAST records | per-record submitter rights; no bulk copy without license audit |
| Geography | sphere/ellipsoid, antimeridian, polar and antipodal fixtures | original coordinate fixtures; NOAA geodetic data; PROJ/GeographicLib | exact datum/data/license pin |
| ICT | arbitrary-base round trip, truth tables, Boolean equivalence | Python int/JS BigInt; Z3 MIT; original formulas | code library license and exact version |
| Astronomy | Kepler periods, units, eccentricity/epoch boundaries | JPL Horizons/NAIF SPICE and NASA data | dataset-specific NASA license; store versioned query receipt |
| Electronics | Ohm's law and small resistor networks | hand-calculated circuits; ngspice/Xyce | verify simulator license and bundled components |
| Statistics | exact summary/frequency/Pearson/distribution/test fixtures | R stats and SciPy; synthetic datasets | package licenses, statistical convention and fixture provenance |
| Computer Science | safe AST syntax/complexity/alias cases | original synthetic source strings; Ruff/Pyflakes/Bandit | inspect tool licenses; no real learner code |
| English | word/sentence/tokenization and readability annotation | original sentences; permitted UD English treebanks | per-treebank license; do not assume UD is one license |
| Bangla | Bangla tokenization/profile, script variants and annotated POS/NER | original Bangla sentences; UD Bengali-BRU/PUD; BDNC | check each UD treebank; BDNC permission unknown; BanglaNLG NC-SA blocked |
| Music | MIDI note mapping, A4/440, octave and tuning boundaries | original numeric fixtures; MIDI 1.0 reference | do not redistribute detailed spec PDF |
| History | date/interval, source conflict and uncertain chronology | public-domain primary sources and official archive metadata | source-specific rights; record uncertainty and attribution |
| Business Management | break-even, unit economics, DCF, inventory turnover | original spreadsheet-derived fixtures and public financial statements | SEC/public filing reuse terms and company data provenance |
| Accounting & Finance | ratios, depreciation, cash conversion | original fixtures and audited/public statements; IFRS references | IFRS text cannot be copied without license |
| Psychology | Likert reversal/missingness, alpha, z-score | synthetic response matrices; permitted public datasets; R psych | do not reproduce copyrighted scale questions; privacy gate |
| Sociology & Anthropology | crosstab, Shannon, Gini and weighted cases | synthetic tables; licensed public census/survey datasets; R vegan/ineq | per-dataset license and privacy/aggregation checks |
| Political Science | D'Hondt/largest remainder/ties/turnout | synthetic election fixtures; official election commission data | jurisdiction and official data terms |
| Philosophy & Ethics | formal truth tables, counterexamples, expert argument rubric | synthetic propositional formulas; Z3 MIT; original human-reviewed arguments | human reviewer consent/attribution |
| Law | citation completeness and IRAC structure | synthetic citations; public court judgments/statutes | no Bluebook text reproduction; jurisdiction-specific review |
| Engineering | axial stress, beam deflection, thermal expansion | original mechanics fixtures; public material-property data; independent FEA | material data provenance; solver license |
| Health & Sports Science | RPE load and weekly summaries | synthetic training logs; published sports-science methods | no personal health data; expert review; non-diagnostic scope |
| Arts & Design | contrast ratio and color palette | original colors; W3C WCAG 2.2 | cite standard/version; subjective harmony requires expert review |

## 5. Priority fixture acquisition by capability

### P0 — exact, offline and low-cost
- Mathematics: rational equation fixtures and substitution checks.
- ICT: Python/JavaScript base-conversion parity and exhaustive truth tables for bounded variables.
- Philosophy: bounded truth-table validity fixtures with Z3 cross-check.
- Physics: hand-derived analytic projectile/kinematics cases plus dimensional analysis.
- Statistics: synthetic small datasets with R/SciPy convention matrix.
- Arts & Design: WCAG contrast pairs at, below and above thresholds.
- Political Science: small exact integer seat-allocation fixtures with explicit tie rules.

These can be created as original fixtures without copying a third-party dataset.

### P1 — reference data required
- Chemistry: small NIST/PubChem records with provenance and license.
- Biology: synthetic sequences plus selected NCBI references whose reuse rights are clear.
- Geography: official datum metadata and independently computed geodesic fixtures.
- Astronomy: JPL Horizons query snapshots with query settings and API version.
- Engineering: independent FEA outputs for a few elastic beam cases.
- Electronics: ngspice/Xyce outputs for small circuit cases.
- Language: manually annotated Bangla/English samples with consent and licensing.
- Psychology: validated scoring conventions and permitted public datasets.
- History/Law: primary-source records and qualified review.

### P2 — human/learner evidence
- History chronology conflict review;
- Law citation and IRAC review;
- Philosophy argument structure and ethics rubric;
- Bangla/English quality annotation;
- Arts/design harmony review;
- Health/sports science descriptive interpretation;
- MindLoom teaching quality and learner outcome study.

## 6. Commercial and redistribution blockers

### 6.1 Non-commercial datasets

BanglaNLG and ScienceQA carry non-commercial restrictions. They may be useful for research review and benchmark design, but should not be placed in a commercial MindLoom product or commercial CI artifact unless a separate license/permission is obtained.

### 6.2 Mixed-license datasets

Universal Dependencies is not a single license. Each treebank repository must be inspected for LICENSE.txt and machine-readable README metadata. Some treebanks are CC BY-SA, while others are CC BY-NC-SA or use different terms.

### 6.3 Contributor-provenance datasets

PubChem and NCBI are useful sources, but record provenance and submitter rights must be checked. “Publicly accessible” is not identical to “redistributable without restriction.”

### 6.4 Copyrighted standards

- IFRS standards: do not copy full or substantial text into fixtures; create original calculations and cite the standard.
- MIDI detailed specification: do not mirror or redistribute the full PDF without verifying license/access terms.
- Other commercial textbooks, proprietary tests and paid datasets: not permitted as fixture sources without license.

## 7. Fixture refresh and review workflow

1. Select a capability and define the exact claim/expected output.
2. Select the authoritative/independent source and inspect license.
3. Record source version, date, attribution, permitted use and restrictions.
4. Acquire only the minimum necessary data.
5. Compute raw source SHA-256.
6. Normalize through a pinned script; record script SHA/version.
7. Compute normalized fixture SHA-256.
8. Independently derive expected outputs using a second implementation or human derivation.
9. Have a second reviewer inspect the fixture for high-assurance domains.
10. Add the fixture only after review; CI reads it offline.
11. When the source changes, create a new version and compare old/new outputs.
12. Do not rewrite expected values simply to make a failing test pass.

## 8. Open licensing questions to resolve before fixture adoption

- Exact license for each BDNC/BdTreebankGold subset.
- Exact license for TutorBench and EduEVAL-DB dataset artifacts, not only the papers.
- Exact license and data rights for Cantera reference mechanisms and NASA CEA datasets.
- Exact license for each R package/tool proposed as an oracle.
- Exact license for GeographicLib, PROJ, ngspice, Xyce, Biopython and any selected FEA solver release.
- MIDI detailed specification reproduction/access terms.
- Whether a chosen official court/election dataset permits redistribution of the exact records.
- Whether any public psychological instrument allows reproduction of questionnaire items.

Unknown licensing is a block, not implied permission.

## 9. Next batch

**Batch 258 — Offline Fixture Manifest Schema, Reference Snapshot Versioning and Refresh Controls.**

- Define the exact reference/fixture manifest schema and digest chain.
- Specify license-review gates and immutable snapshot lifecycle.
- Define how source updates trigger review without rewriting existing expected outputs.
- Map fixture size/retention policy to free-tier CI limits.
- Documentation-only; no data download or fixture files created.

## 10. Sources and licensing references

- [NCBI policies and molecular data reuse](https://www.ncbi.nlm.nih.gov/home/about/policies/).
- [PubChem download/licensing and provenance](https://pubchem.ncbi.nlm.nih.gov/docs/downloads).
- [Universal Dependencies treebank licensing](https://universaldependencies.org/contributing/licensing.html).
- [UD Bengali-BRU license metadata](https://github.com/UniversalDependencies/UD_Bengali-BRU).
- [UD Bengali-PUD license metadata](https://github.com/UniversalDependencies/UD_Bengali-PUD).
- [BanglaNLG license](https://github.com/csebuetnlp/BanglaNLG).
- [ScienceQA dataset and license](https://scienceqa.github.io/).
- [Bangladesh National Corpus](https://corpus.bangla.gov.bd/).
- [IFRS Foundation copyright/licensing](https://www.ifrs.org/use-around-the-world/adoption-and-copyright/).
- [MIDI 1.0 core specifications](https://midi.org/midi-1-0-core-specifications).
- [MIDI detailed specification access](https://midi.org/midi-1-0-detailed-specification).
- [NIST copyright and disclaimers](https://www.nist.gov/copyrights-disclaimers).
- [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/).
- [NASA science data licenses](https://science.data.nasa.gov/about/license).
- [JPL Horizons API and version policy](https://ssd-api.jpl.nasa.gov/doc/horizons.html).
- [RDKit BSD license](https://github.com/rdkit/rdkit).
- [SciPy BSD license](https://scipy.org/faq/).
- [SymPy New BSD license](https://github.com/sympy/sympy).
- [Z3 MIT license](https://github.com/Z3Prover/z3).
- [Open Babel GPL-2.0 license](https://github.com/openbabel/openbabel).

No datasets were downloaded. No fixture, dependency, test, source, CI, API, database, migration, merge or deployment changes were made.
