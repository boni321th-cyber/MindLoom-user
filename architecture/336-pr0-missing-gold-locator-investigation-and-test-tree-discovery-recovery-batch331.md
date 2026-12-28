# PR0 Missing Gold Locator Investigation and Full Test-Tree Discovery Recovery — Batch 331

**Document ID:** MINDLOOM-ARCH-336  
**Research batch:** 331  
**Status:** IN_RESEARCH / DRAFT — two source locators recovered; full tree remains PARTIAL  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 258, 259, 270, 284 and 335

---

## 1. Executive result

This batch resolves the two missing extractor source locators from Batch 330.

- **EX14 — regression-template generator:** located at tests/test_engine_regression_200.py, blob SHA 274753439b426dd227dc758f7b29ca58cb1c562c, 240 lines.
- **EX16 — metamorphic test references:** located at tests/test_engine_metamorphic_properties.py, blob SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa, 149 lines.

Both files were fetched directly from the exact pinned commit. The returned Git blob SHAs match the earlier exact-commit CI/source audit in Document 258. This is direct source evidence, not a filename guess.

The full Git tree is **not** recovered. The connector's code-search operation returned zero results even for known existing identifiers and filenames; directory-path fetch attempts failed; the available commit response did not expose a recursive tree listing. Therefore EX18, full test-file-set completeness, and other tree-dependent detectors remain PARTIAL.

### Important correction

Batch 330 incorrectly left EX14 and EX16 pending because it reviewed the limited source-span subset without reconciling the earlier Batch 253 exact-commit CI evidence. Document 258 already recorded both exact test paths and blob SHAs. This batch corrects the evidence register and preserves the reason for the earlier miss; it does not silently rewrite history.

## 2. Source acquisition receipt

| Field | EX14 | EX16 |
|---|---|---|
| Path | tests/test_engine_regression_200.py | tests/test_engine_metamorphic_properties.py |
| Commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 | same |
| Root tree | 60c7a46e0a10fffacf5b85f347ea25ff51f5c875 | same |
| Git blob SHA | 274753439b426dd227dc758f7b29ca58cb1c562c | 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa |
| Raw line count | 240 | 149 |
| Acquisition | GitHub fetch_file at immutable commit | GitHub fetch_file at immutable commit |
| Blob match to Document 258 | exact | exact |
| Runtime execution | none | none |

The raw bytes are identified by immutable Git blob SHA. No local clone, archive download, runtime test execution or import was performed.

## 3. EX14 — regression-template source grammar

### 3.1 Exact source anchors

| Element | Lines | Purpose |
|---|---:|---|
| _successful_case | 17–25 | Returns a unittest method closure that calls GlobalCore.route and invokes a verifier |
| EngineRegression200Tests | 28–30 | Test class and setUp |
| _register | 38–46 | Builds method name, duplicate-checks and installs generated method with setattr |
| Cash conversion cycle template | 50–76 | 25 cases |
| Palette contrast template | 77–99 | 25 cases |
| Inventory turnover template | 100–121 | 25 cases |
| Thermal expansion template | 122–140 | 25 cases |
| Propositional argument validity template | 141–168 | 25 cases |
| Voter turnout template | 169–194 | 25 cases |
| Z-score standardization template | 195–216 | 25 cases |
| Gini coefficient template | 217–237 | 25 cases |
| Main guard | 238–240 | unittest.main entry point |

There are exactly eight top-level for i in range(25) loops. Each loop contains exactly one call to _register. The eight groups contribute 8 × 25 = 200 dynamically installed unittest methods.

### 3.2 Template catalogue

| Template ID | Source span | Subject | Capability | Expansion |
|---|---:|---|---|---:|
| EX14-T01 | 50–76 | accounting_finance | cash_conversion_cycle | 25 |
| EX14-T02 | 77–99 | arts_design | palette_contrast_audit | 25 |
| EX14-T03 | 100–121 | business_management | inventory_turnover | 25 |
| EX14-T04 | 122–140 | engineering | thermal_expansion | 25 |
| EX14-T05 | 141–168 | philosophy_ethics | propositional_argument_validity | 25 |
| EX14-T06 | 169–194 | political_science | voter_turnout | 25 |
| EX14-T07 | 195–216 | psychology | z_score_standardization | 25 |
| EX14-T08 | 217–237 | sociology_anthropology | gini_coefficient | 25 |

The eight subject/capability pairs are literal call arguments at their respective _register calls. The loop bound is the literal integer 25.

### 3.3 Exact static interpretation

The parser may record:
- the loop source span and its literal range bound;
- the one _register call in the loop;
- literal subject and capability arguments;
- the template's source-derived identity;
- the expansion count 25;
- the method-name f-string expression as an unevaluated AST expression;
- the payload and verifier expressions as source spans only.

The parser must not:
- execute the loop;
- call _register or _successful_case;
- construct the 200 unittest methods;
- evaluate the f-string;
- evaluate payload expressions or verifier closures;
- instantiate GlobalCore or call route;
- invoke hasattr, setattr or any application behavior;
- claim the 200 runtime-generated methods were individually present as source AST function definitions.

The distinction is essential: the file contains eight static templates, while 200 test methods are created dynamically when Python imports the module. The extractor reports eight templates and a represented expansion count of 200; it does not synthesize 200 source records.

### 3.4 Grammar refinement required

Earlier PR0 descriptions treated a regression template as a loop containing a single registration call, but did not fully model the surrounding loop body. The actual body includes assignments, nested verifier function definitions, literal payload dictionaries, and the single _register call.

Therefore EX14 must use a bounded template grammar:
1. top-level For;
2. iterator exactly range(<literal integer>);
3. one simple loop target;
4. body may contain a bounded set of straight-line assignments, literal containers, nested FunctionDef verifier declarations and approved expressions;
5. exactly one _register call in the loop body;
6. subject and capability arguments are literal strings;
7. no nested loop, branch, try, with, match, await, dynamic iterator or additional registration call;
8. no evaluation of expressions or closures.

This is a grammar refinement, not permission for a general-purpose interpreter. Any additional statement form is surfaced as unsupported until explicitly reviewed.

### 3.5 Registration helper proof

The _register helper:
- constructs method_name = "test_" + name;
- checks for duplicate method names;
- calls setattr(EngineRegression200Tests, method_name, _successful_case(...)).

This establishes why the 200 tests are dynamically installed, but the parser must treat these as unexecuted source expressions. EX14's static result is the eight loop templates and their literal multiplicity, not the runtime class after import.

## 4. EX16 — metamorphic test source grammar

### 4.1 Exact source anchors

| Method | Source lines | Invariant |
|---|---:|---|
| test_cash_conversion_is_invariant_when_all_balances_and_flows_scale | 25–40 | Scaling balances and flows by a common factor preserves day-based cycle components |
| test_palette_contrast_is_symmetric_when_foreground_and_background_swap | 41–56 | Contrast ratio and WCAG pass flags are symmetric under foreground/background swap |
| test_inventory_turnover_is_invariant_under_common_scale | 57–70 | Common scaling of COGS and inventory preserves turnover and days; average inventory scales |
| test_thermal_expansion_scales_linearly_with_original_length | 71–83 | Length change and final length scale linearly with original length |
| test_argument_validity_is_invariant_to_premise_order_and_duplication | 84–103 | Permuting or duplicating a premise preserves validity classification |
| test_voter_turnout_is_invariant_when_all_counts_scale | 104–115 | Scaling eligible/cast/invalid counts preserves turnout percentages and scales valid ballots |
| test_z_scores_are_invariant_to_translation_and_positive_scale | 116–126 | Translation and positive scaling preserve z-scores |
| test_gini_is_invariant_to_permutation_and_positive_scale | 127–145 | Permutation and positive scaling preserve the Gini coefficient |

The class begins at line 13; setUp and the run_tool helper occupy lines 14–23. The helper forwards the three parameters unchanged to self.core.route. The main guard is lines 147–149.

### 4.2 Static extraction boundary

The parser may record:
- eight method definitions;
- exact method names and source spans;
- the subject/capability literal arguments passed to run_tool;
- the transformed-input relation visible in each method;
- the asserted invariant family;
- whether the test uses a loop, permutation list, scale factors or translation values.

The parser must not:
- execute a test method;
- call run_tool or GlobalCore.route;
- calculate any expected/actual result;
- infer mathematical correctness from the test name;
- treat the eight properties as eight independent absolute oracles;
- generalize the invariant beyond the finite input transformations present in the source.

The eight tests are metamorphic regression evidence, not an external oracle receipt.

### 4.3 Candidate and extractor mapping

- EX16 emits eight test-method references, not eight new capability declarations.
- CD034 discovers the eight test method definitions.
- CD030/CD031 discover the route-forwarding helper and relevant calls under the supported test scope.
- EX15's shared helper extraction remains distinct from the EX16 metamorphic-method catalogue.
- The run_tool helper in this file is a separate helper binding; it should not be conflated with run_tool in test_cross_discipline_capabilities.py merely because the method names match.

## 5. Cross-check with earlier exact-commit evidence

Document 258 records:
- tests/test_engine_regression_200.py with blob SHA 274753439b426dd227dc758f7b29ca58cb1c562c;
- tests/test_engine_metamorphic_properties.py with blob SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa;
- eight regression groups with 25 cases each;
- eight metamorphic properties;
- the same eight subject/capability families.

This batch independently re-fetches both files from the pinned commit and confirms exact blob SHA equality. This is a successful source locator recovery and a reproducible provenance cross-check.

The previous Batch 330 investigation missed these entries because it treated its currently fetched subset as the search boundary instead of reconciling the earlier CI coverage map. Future locator searches must search the complete architecture evidence history before concluding that a path is unknown.

## 6. Full-tree recovery: capability and limitations

### 6.1 Connector operations tested

| Operation | Observed result | What it establishes |
|---|---|---|
| Fetch known file by exact path + commit | succeeds | exact file content and blob SHA can be acquired |
| Fetch directory path tests / src/engines | fails | current file-fetch wrapper is not a usable directory listing route |
| GitHub code search for known GlobalCore, CapabilitySpec, README.md and known test filename | zero results | search endpoint is not useful for this repository in current connection; zero results do not prove absence |
| Fetch commit | returns commit metadata and compact diff | current response does not expose recursive tree entries |
| Get repository metadata | returns repository metadata; code-index availability is null | does not provide a source-tree listing |
| Public Git tree API through web open | inaccessible in current web session | no tree data acquired by that route |
| GitHub archive download | not completed | no archive bytes acquired |

Do not reinterpret failed listing/search attempts as evidence that a file or syntax does not exist.

### 6.2 What remains unproven

- Complete recursive path inventory at the pinned root tree.
- Complete tests/test_*.py set and its count.
- Complete Python source/test manifest for EX18.
- Whether additional regression-template or metamorphic files exist outside the two known modules.
- Real source positives for CD035, CD040–CD046 beyond the already fetched subset.
- Full path rename/copy history needed to rule out old/moved candidate filenames.

### 6.3 Safe tree-recovery fallback

Preferred acquisition sequence for a future authorized read-only pass:

1. Use GitHub Git Trees API GET /repos/{owner}/{repo}/git/trees/{tree_sha}?recursive=1 through a connector action that explicitly supports that endpoint; preserve truncated and pagination/limit semantics.
2. If unavailable, use a read-only local Git clone/fetch at the pinned commit and run git ls-tree -r --full-tree without checkout hooks, package installation or application execution.
3. Verify the acquired root tree SHA equals 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.
4. Record every path, mode, type and blob SHA; include submodule entries and LFS pointer detection.
5. Fetch only required blobs and hash-check them against the tree entries.
6. Build the complete tests/test_*.py manifest from tree paths, not search results.
7. If neither route is available, retain PARTIAL and state the exact missing capability. Do not guess or claim full coverage.

A future local clone must be read-only, pinned to the exact commit, and must not run checkout hooks, tests, application imports, setup scripts or package installers as part of acquisition.

## 7. Corrected extractor status

| Extractor | Before Batch 331 | After Batch 331 |
|---|---|---|
| EX14 regression-template generator | SOURCE_LOCATOR_PENDING | LOCATED — 8 loops / 200 represented methods |
| EX16 metamorphic test references | SOURCE_LOCATOR_PENDING | LOCATED — 8 method definitions |
| EX18 complete import inventory | PARTIAL | PARTIAL — full tree still required |

The source manifest remains PARTIAL. The two recovered files do not close the complete test-tree or Python source manifest.

## 8. Required corrections to prior architecture records

- Update Document 335 to mark EX14 and EX16 LOCATED, with exact paths, SHAs and spans from this batch.
- Update master plan and README status through Batch 331.
- Preserve the earlier Batch 330 statement as historical context but mark it superseded by this source recovery.
- Refine EX14 grammar in future parser spec: eight bounded top-level loops with straight-line payload/verifier construction and one _register call per loop; do not execute or materialize 200 methods.
- Do not claim the full Git tree, EX18, or CD035–CD046 source coverage is complete.

## 9. Current status and authorization

- EX14 and EX16 source locators are now verified at the pinned commit.
- EX18 and full source/test path manifest remain PARTIAL.
- No full Git tree was acquired.
- No parser, fixtures, tests, workflows, dependencies or application code were created or run.
- No database, migrations, CI, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 10. Next batch

**Batch 332 — PR0 Complete Test-Tree Manifest Recovery, Path-Set Reconciliation and EX18 Import Inventory Closure.**

- Obtain the pinned recursive Git tree through a supported read-only acquisition route, or formally document why it remains inaccessible.
- Produce a path/mode/type/blob inventory and derive the complete Python source/test set.
- Reconcile the 61-file minimum and overlapping 41/20/22 path groups without double counting.
- Complete EX18 import inventory and locate any additional test-template/property sources.
- Documentation-only; no parser, tests, fixtures, workflow, dependency, source, database, merge or deployment changes.
