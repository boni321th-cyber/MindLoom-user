# PR0 Parser Test Strategy, Adversarial Corpus Design and CI Acceptance Evidence — Batch 329

**Document ID:** MINDLOOM-ARCH-334  
**Research batch:** 329  
**Status:** IN_RESEARCH / DRAFT — test strategy and fixture provenance; no tests created or run  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main baseline:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 274–283 and 328–333

---

## 1. Executive result

PR0 test evidence must establish that the parser accurately inventories the pinned source, rejects nearby unsupported syntax, preserves provenance and never executes application code.

The suite must not use dummy "success" fixtures or generated examples as substitutes for real source coverage.

Three fixture populations must remain separate:

1. **Pinned-source gold fixtures:** small, source-span-bound excerpts from the actual repository snapshot, manually reviewed independently of parser output.
2. **Synthetic adversarial fixtures:** minimal source snippets derived by applying one controlled mutation to a supported grammar pattern.
3. **Resource/safety fixtures:** deliberately malformed, oversized, deeply nested or hostile inputs used only to prove bounded failure and non-execution.

The parser's correctness oracle is the manually reviewed source record and proof graph, not an application handler's returned value. Mathematical/domain correctness belongs to the separate capability assurance suite and must not be mixed into PR0.

This batch also corrects an identifier-count ambiguity from Batch 276: the broad candidate detector IDs occupy four reserved ranges, but only **33 detector rules are defined**, not 48. The gaps are reserved IDs, not missing tests or implied rules.

No test, fixture, parser, workflow, dependency or application code was created or run.

## 2. Corrected detector inventory count

Batch 276 defines these detector IDs:

| Range | Defined IDs | Count |
|---|---|---:|
| Declaration/registration | CD001–CD011 | 11 |
| Router/validator/API | CD020–CD025 | 6 |
| Test execution/template | CD030–CD036 | 7 |
| Mutation/dynamic hints | CD040–CD048 | 9 |
| **Total defined** | Four disjoint ranges | **33** |

Reserved gaps:
- CD012–CD019;
- CD026–CD029;
- CD037–CD039.

The phrase "CD001–CD048" means the overall identifier span only. It must not be interpreted as 48 defined rules. New rules require an explicit versioned detector registry entry and tests.

## 3. Test evidence layers

| Layer | Test target | Required evidence |
|---|---|---|
| T0 | Source acquisition and manifest | pinned commit/tree, path/mode/object inventory, SHA checks |
| T1 | AST parsing and traversal | syntax handling, stable traversal, byte spans, node counts |
| T2 | Broad candidate discovery | CD detector coverage and zero silent candidate omissions |
| T3 | Exact extractors | EX01–EX18 positive/negative grammar tests |
| T4 | Binding/proof resolver | BND001–BND020 and proof receipt checks |
| T5 | Cross-file reconciliation | factories, aliases, declarations, inheritance, router, validator, API and tests |
| T6 | Evidence ledger validation | record schema, edge graph, status transition and orphan checks |
| T7 | Determinism/replay | fresh processes, hash-seed variation, stable semantic output |
| T8 | Isolation/security | no imports, calls, network, secrets or source writes |
| T9 | Resource limits | file/node/depth/candidate/graph/time/memory/output bounds |
| T10 | CI/artifact acceptance | exact commit/workflow/run/artifact receipt and redaction |

A pass at one layer does not imply a pass at another. For example, a parser can correctly parse one file while missing an entire source directory.

## 4. Pinned-source gold fixture corpus

### 4.1 Source snapshot

All gold fixtures must be derived from:
- repository boni321th-cyber/MindLoom-user;
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- root tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875;
- exact source blob SHA and raw SHA-256.

If main advances, the gold corpus remains a historical corpus for this commit. A new snapshot requires a new fixture review or an explicit source-span/semantic-equivalence migration.

### 4.2 Fixture selection

Use actual source examples for:
- EX01 GlobalCore factory comprehension;
- EX02 aliases and global-AI subjects;
- EX03 direct CapabilitySpec declarations;
- EX04 shared registration dictionary, tuple loop and default-bound lambda;
- EX05 subject inheritance and constructor propagation;
- EX06 EngineRegistry definitions and registration loop;
- EX07 router contracts;
- EX08 allowed-subject set;
- EX09 subject-engine capability map;
- EX10 validator branches;
- EX11 LessonRequest subject schema;
- EX12 API persistence mapping;
- EX13 direct matrix execution calls;
- EX14 regression registration templates;
- EX15 shared helper test methods;
- EX16 metamorphic tests;
- EX17 optional-adapter tests;
- EX18 imports and aliases.

For each extractor:
- at least one real positive fixture;
- at least one real negative/near-match fixture where the source provides one;
- one manually authored synthetic negative fixture if the baseline has no natural near-match;
- source-span and expected-output review independent from parser execution.

A fixture should contain only the smallest source excerpt needed to test the grammar. It must retain the exact source path, original blob hash and source byte range.

### 4.3 Gold record review

Reviewer A inventories the expected record directly from the pinned source without using parser output. Reviewer B checks the parser output against the source and the gold record. Any disagreement becomes a documented dispute.

Gold records include:
- fixture ID;
- source path and blob SHA;
- raw SHA-256;
- start/end byte offsets;
- AST node types;
- extractor and detector IDs;
- expected record fields;
- expected binding/proof edges;
- expected terminal classification;
- reviewer and review state.

Parser output must never be used as the sole source for constructing its own expected output.

## 5. Baseline inventory reconciliation tests

The source-derived gold inventory from Batch 275 must be independently reconciled:

| Population | Expected source-derived count |
|---|---:|
| GlobalCore subject factories | 25 |
| GlobalCore aliases | 19 |
| Direct CapabilitySpec declarations | 27 |
| Shared registration declarations | 31 |
| Inherited subject expansions | 50 |
| Global shared tools | 3 |
| Raw subject/shared registration rows | 111 |
| Router entries | 69 |
| Router allowed-subject values | 28 |
| Validator subject-specific IDs | 19 |
| Validator shared branches | 3 |
| Direct capability-matrix references | 55 |
| Regression templates | 8 |
| Regression cases represented by templates | 200 |
| Shared-handler test methods | 36 |
| Metamorphic test references | 8 |

Do not sum these populations into one total. Aliases, inherited expansions, templates and generated test cases are distinct record types.

Expected counts are baseline assertions, not parser input constants. If source changes, a mismatch must be surfaced as source drift and reviewed; the parser must not force the output to match the old count.

## 6. Candidate detector coverage

Every defined detector rule CD001–CD011, CD020–CD025, CD030–CD036 and CD040–CD048 must have:
- a positive candidate example;
- a negative example;
- expected candidate source span;
- expected extractor link or hint type;
- expected terminal classification;
- explicit false-positive/noise behavior.

Special requirements:
- CD036 must not treat a string literal or test name as proof of execution without call-context evidence.
- CD040–CD048 hints must not be silently discarded.
- multiple detectors matching one AST node must produce one deduplicated candidate with multiple detector IDs.
- unsupported syntax must remain in the candidate ledger.
- detector changes invalidate the candidate cache and require a complete candidate sweep over the pinned source snapshot.

## 7. Exact extractor test matrix

| Extractor | Positive proof | Required negative/near-match |
|---|---|---|
| EX01 | exact one-generator factory dict comprehension | extra generator/filter/computed map |
| EX02 | literal alias/global subject mapping | duplicate alias/reassignment |
| EX03 | direct constructor and exact fields | **kwargs, duplicate keyword, shadowed constructor |
| EX04 | literal tuple loop and default-bound lambda | reordered tuple, closure capture, mutation |
| EX05 | supported inheritance and constructor chain | unknown base, conditional registration, override |
| EX06 | literal EngineCapability list and register loop | dynamic list, wrong loop target, mutated list |
| EX07 | literal router contract mapping | dynamic values, duplicate keys, unsupported call |
| EX08 | exact allowed-subject set | set comprehension or mutation |
| EX09 | exact subject-capability mapping | dynamic nested values or mutation |
| EX10 | exact validator capability branches | unrelated nested condition or computed ID |
| EX11 | exact request field pattern | unsupported regex structure |
| EX12 | exact persistence IfExp/set | computed member or changed branch semantics |
| EX13 | direct route call or approved one-level helper | helper transforms/reorders args |
| EX14 | exact regression loop/template | computed range, multiple registrations, dynamic payload |
| EX15 | recognized shared test methods | method name without route call |
| EX16 | metamorphic test reference | unrelated property/test helper |
| EX17 | optional dependency test branch | generic skip mistaken for positive execution |
| EX18 | imports in required scope | dynamic import/wildcard import unresolved |

A negative fixture must prove the parser does not emit a false resolved record. "No exception" is not a sufficient assertion.

## 8. Adversarial corpus mapping

The following existing catalogues are the source of truth for adversarial coverage:
- A01–A80 from Document 283;
- BND001–BND020 from Documents 282–283;
- L01–L20 ledger schema vectors from Document 329;
- RCP001–RCP020 acquisition/replay vectors from Document 330;
- DIF001–DIF020 snapshot diff/invalidation vectors from Document 331;
- CACHE001–CACHE008, REP001–REP005 and RES001–RES010 from Document 332;
- ISO001–ISO020 from Document 333.

The corpus manifest must reference these IDs rather than copying the same test under multiple names. A test may cover more than one invariant, but each asserted invariant must be explicit.

## 9. Test fixtures: real source versus synthetic mutation

### 9.1 Real source fixtures

Purpose:
- prove the parser handles actual repository syntax;
- anchor expected values to pinned source bytes;
- verify source locations and cross-file binding.

Rules:
- use exact pinned source;
- retain raw blob hash and byte range;
- no modifications to the original excerpt;
- expected records reviewed independently;
- no runtime execution.

### 9.2 Synthetic adversarial fixtures

Purpose:
- isolate one unsupported or dangerous syntax mutation;
- prove the parser fails closed near an accepted pattern.

Rules:
- each fixture starts from a documented supported pattern;
- apply exactly one semantic mutation;
- record the mutation operation and expected finding;
- never label synthetic data as production evidence;
- no fake engine implementation, fake learner data or fabricated benchmark result;
- no mutation fixture is added to the source manifest.

### 9.3 Resource fixtures

Purpose:
- prove bounded failure for large/deep/pathological input.

Rules:
- fixture size/depth is declared;
- expected limit and error code are explicit;
- run in a disposable process;
- capture wall time/memory and exit status;
- never rely on a timeout alone to prove process termination.

## 10. Independent test oracle and false-positive/negative criteria

PR0 has a static-source oracle:
- manually reviewed source spans;
- exact grammar definition;
- expected binding/proof graph;
- independently maintained gold inventory.

Acceptance on the finite pinned baseline:
- false positive count = 0;
- false negative count = 0;
- unclassified candidate count = 0;
- unresolved required candidate count = 0 for COMPLETE;
- all unsupported required syntax remains visible and produces PARTIAL.

A parser can report PARTIAL without being defective when source syntax is genuinely dynamic. It is defective if it silently omits the candidate or falsely resolves it.

Do not use successful application handler execution as an oracle for source extraction. Do not claim a parser pass proves numerical capability correctness.

## 11. Test execution separation

| Context | Permitted work | Evidence trust |
|---|---|---|
| Local parser tests | standard-library unit tests, synthetic fixtures, pinned source gold corpus | local evidence receipt |
| Untrusted PR | no parser execution in first release; if later enabled, no secrets, no cache writes, isolated data-only parse | advisory only |
| Trusted main | parser run after separate CI approval; read-only token and isolated process | trusted-main CI receipt |
| Live benchmark | excluded from PR0 | separate model/provider evaluation |
| Production database | excluded from PR0 | separate DB approval and read-only evidence protocol |
| Runtime manifest import | excluded from pure static parser; separate guarded process only if separately approved | distinct evidence class |

The current main test workflow's application import and optional dependency installation must not be reused as proof of static parser isolation.

## 12. CI acceptance evidence receipt

If CI is separately authorized, capture:
- repository;
- exact commit SHA and root tree SHA;
- workflow path and workflow blob SHA;
- workflow run ID and event;
- trusted/untrusted trigger classification;
- runner OS/image;
- Python version;
- parser/detector/extractor/binding versions;
- command and environment allowlist identity;
- source-set status;
- test counts by layer;
- failed/skipped/blocked test IDs;
- process resource measurements;
- forbidden import/network/write counters;
- report and artifact SHA-256;
- artifact ID and retention;
- redaction status;
- final result and limitations.

No provider secret, service-role key, database URL, learner data or raw source dump may be included.

## 13. Acceptance thresholds

- [ ] All 18 extractors have source-bound positive coverage.
- [ ] All 18 extractors have negative/near-match coverage.
- [ ] All 33 defined candidate detector rules have positive and negative coverage.
- [ ] A01–A80 adversarial outcomes are represented.
- [ ] BND001–BND020 binding outcomes are represented.
- [ ] L01–L20 ledger validation vectors are represented.
- [ ] RCP001–RCP020 receipt/replay outcomes are represented.
- [ ] DIF001–DIF020 snapshot invalidation outcomes are represented.
- [ ] Cache/replay/resource vectors from Batch 327 are represented.
- [ ] ISO001–ISO020 isolation outcomes are represented.
- [ ] Gold inventory is independently reviewed.
- [ ] Baseline FP=0 and FN=0.
- [ ] No unclassified candidates or silent omissions.
- [ ] Deterministic replay passes across fresh processes/hash seeds.
- [ ] Resource limits are measured and enforced.
- [ ] No application imports, function calls, network, secrets or source writes.
- [ ] CI evidence is bound to exact commit/workflow/run/artifact identities.
- [ ] No new workflow or test code is created without separate implementation authorization.

## 14. Findings

- TEST001 — parser correctness must be established against manually reviewed, source-span-bound gold records.
- TEST002 — the defined detector registry contains 33 rules across four ID ranges, not 48 rules.
- TEST003 — EX01–EX18, CD detectors, A01–A80, BND001–BND020 and ledger/receipt/resource vectors are distinct test populations.
- TEST004 — real source fixtures, synthetic adversarial mutations and resource fixtures must remain separately labeled.
- TEST005 — parser tests must not execute application handlers or use handler outputs as extraction oracles.
- TEST006 — baseline FP/FN targets are zero; unresolved syntax must be visible and make the report PARTIAL.
- TEST007 — CI evidence is untrusted until trigger, token, cache, workflow and artifact provenance are verified.
- No test, fixture, parser, workflow, dependency, source, database, merge or deployment changes.

## 15. External technical references

- Python AST documentation: https://docs.python.org/3.14/library/ast.html
- GitHub Actions secure use: https://docs.github.com/en/actions/reference/security/secure-use
- GitHub Actions cache security: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
- GitHub Actions workflow permissions: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- GitHub workflow artifacts: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts

## 16. Next batch

**Batch 330 — PR0 Gold Fixture Source-Span Register and Manual Review Protocol.**

- Build a source-span fixture register for the 18 extractors and 33 defined detector rules using only pinned real repository code.
- Specify fixture minimization without changing source semantics or losing required context.
- Define independent reviewer sign-off and dispute resolution for every gold record.
- Reconcile exact fixture count only after all 33 detector rules and 18 extractors have source evidence.
- Documentation-only; no parser, fixtures, tests, workflow, dependencies, source, database, merge or deployment changes.
