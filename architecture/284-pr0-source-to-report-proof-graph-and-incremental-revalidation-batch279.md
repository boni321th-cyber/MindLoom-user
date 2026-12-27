# PR0 Source-to-Report Proof Graph, Dependency Ordering and Incremental Revalidation — Batch 279

**Document ID:** MINDLOOM-ARCH-284  
**Research batch:** 279  
**Status:** IN_RESEARCH / DRAFT — proof graph and invalidation design; no implementation created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 270–283

---

## 1. Executive result

PR0 should preserve an explicit, typed proof graph from immutable Git source bytes to every extracted declaration, relationship, invariant, finding and digest.

The graph is not a runtime call graph and not a claim of mathematical correctness. It is a deterministic evidence-dependency graph that lets a reviewer answer:
- which exact source blob supports this record;
- which AST node and extractor rule resolved it;
- which binding/constructor/loop proof linked it to a subject or handler;
- which router/validator/API/test records depend on it;
- which invariant or finding is affected if the source changes.

All dependencies are content-addressed. When a source or parser contract changes, every downstream proof node is invalidated. No stale records may be merged into a report for a new source snapshot.

## 2. Proof graph node types

| Node type | Identity basis | Purpose |
|---|---|---|
| COMMIT | full commit SHA | Immutable repository revision |
| TREE | tree SHA | Exact directory snapshot |
| TREE_ENTRY | path + mode + object ID | Git file/symlink/submodule identity |
| BLOB | Git blob SHA + raw SHA-256 | Exact source bytes |
| PARSER_CONFIG | parser/grammar/config digests | Parser contract |
| AST_NODE | blob SHA + byte span + node type | Exact syntax evidence |
| SCOPE | AST node locator + scope kind | Lexical boundary |
| BINDING | scope + name + definition locator | Name resolution evidence |
| CANDIDATE | AST locator + extractor/detector ID | Broad discovery evidence |
| RECORD | record kind + semantic key + locator set | Extracted declaration or test reference |
| RELATIONSHIP | edge kind + source/target IDs | Cross-file ownership/routing relation |
| INVARIANT | invariant ID + input record set | Count/parity/completeness result |
| FINDING | finding code + source locator + related IDs | Error/warning/information |
| REPORT_PROJECTION | schema version + selected evidence node IDs | Deterministic canonical report content |
| DIGEST | domain + canonical bytes hash | Integrity claim |
| EXECUTION_RECEIPT | report digest + run/toolchain identity | CI execution provenance |

Each node has:
- stable node ID;
- node type;
- source/evidence locator where applicable;
- content digest;
- status;
- parent/dependency IDs;
- creation rule version.

## 3. Proof graph edge types

| Edge | Meaning | Typical use |
|---|---|---|
| CONTAINS | Tree contains path / scope contains AST node | Git and AST hierarchy |
| HAS_BLOB | Tree entry references blob | Exact source bytes |
| PARSED_AS | Blob parsed into AST | Parser evidence |
| DEFINES | AST node defines binding/record | Assignment/function/class |
| BINDS | Binding resolves a name use | Symbol resolution |
| READS | AST node reads binding | Candidate dependency |
| MATCHES_PATTERN | Candidate matches extractor pattern | EX01–EX18 |
| DERIVES | Record value derived from source binding/tuple | Factory/shared rows |
| INHERITS | Class derives from base class | Inherited capability expansion |
| REGISTERS | Engine constructor registers shared helper | Shared subject map |
| HANDLES | Capability record points to handler symbol | Handler mapping |
| ROUTES_TO | Router entry references capability record | Router parity |
| VALIDATED_BY | Validator ID/branch references capability record | Validator parity |
| API_ACCEPTS | API request schema accepts subject | API contract |
| PERSISTS_AS | API input maps to persisted subject identity | Persistence mapping |
| TESTS | Test call references capability/route record | Test coverage |
| EXPANDS_TEMPLATE | Regression template represents N generated cases | Regression evidence |
| CONTRIBUTES_TO | Record contributes to invariant/report projection | Count/parity |
| INVALIDATES | Source/config change invalidates downstream proof | Incremental revalidation |
| REPORTS | Finding describes a node/edge/invariant | Finding linkage |

Every edge must include source locator, rule version and resolution status. Name similarity alone cannot create an edge.

## 4. Graph construction order

The graph is constructed in topological dependency order:

| Stage | Nodes/edges | Depends on |
|---:|---|---|
| 0 | COMMIT, TREE, TREE_ENTRY | Git object acquisition |
| 1 | BLOB | Exact tree entry and blob bytes |
| 2 | PARSER_CONFIG | Pinned Python/toolchain/extractor settings |
| 3 | AST_NODE | Verified blob + parser config |
| 4 | SCOPE | AST hierarchy |
| 5 | BINDING | Scope + assignment/import/definition nodes |
| 6 | CANDIDATE | AST node + broad detector rules |
| 7 | Literal records | Candidate + literal AST |
| 8 | Symbol records | Candidate + binding proof |
| 9 | Pattern records | Candidate + exact pattern + bounded binding chain |
| 10 | Cross-file relationships | Subject map, inherited/shared records, router/API/validator/test records |
| 11 | INVARIANT | Required record/relationship sets |
| 12 | FINDING | Candidate/record/relationship/invariant status |
| 13 | REPORT_PROJECTION | Complete selected evidence graph |
| 14 | DIGEST | JCS canonical projection + domain prefix |
| 15 | EXECUTION_RECEIPT | Digest + CI/toolchain evidence |

No later stage may create an upstream node retroactively without rebuilding affected descendants.

## 5. Extractor dependency graph

### EX01/EX02
- EX01 factory mapping depends on _ENGINE_MODULES literal binding.
- EX02 alias mapping depends on canonical subject factory keys.
- Subject alias validation depends on the complete factory map.

### EX03/EX04/EX05
- EX03 direct declarations depend on CapabilitySpec dataclass schema and local handler bindings.
- EX04 shared registrations depend on subject constructor IDs, SourceGrounded/DemandDriven propagation, literal tuple map, loop unpacking and handler function definitions.
- EX05 inherited expansions depend on base capability declarations, GlobalCore factory map and class inheritance edges.

### EX06
- Global shared tools depend on EngineCapability dataclass schema, local helper function bindings and exact registry definitions loop.

### EX07/EX08
- Router contract entries and allowed subjects are independent literal source records but parity checks depend on canonical subject/capability records.

### EX09/EX10
- Validator IDs and shared branches are independent source records; validator parity depends on declaration records.

### EX11/EX12
- API request subject pattern and persistence mapping are separate records; API parity depends on canonical subject registry.

### EX13–EX17
- Test execution references depend on source declarations, helper forwarding proofs and the complete test-source-set manifest.
- Regression templates depend on literal _register calls and literal range bounds.
- Optional adapter test evidence depends on test-source records and skip/success classification; it is not a capability correctness oracle.

## 6. Cycle detection

The evidence-dependency graph must be acyclic. Some domain relationships can contain cycles (for example, aliases A→B and B→A), but those are represented as source relationships and flagged, not used as proof dependencies.

Required checks:
- alias graph cycle detection;
- class inheritance cycle detection;
- binding alias cycle detection;
- helper forwarding cycle detection;
- report dependency DAG cycle detection.

Algorithm:
1. construct bounded adjacency lists with sorted node/edge IDs;
2. run deterministic Kahn topological sort;
3. if nodes remain, mark graph dependency cycle;
4. compute strongly connected components only for diagnostics, with explicit node/edge limits;
5. sort components and members before report serialization;
6. never arbitrarily break a cycle or choose a resolution order.

Cycles in alias/inheritance/helper graphs are blocking findings. A cycle in the evidence dependency graph is a parser/report integrity failure.

## 7. Incremental invalidation rules

A source/config change invalidates all descendants of the changed node.

| Changed input | Minimum invalidation set |
|---|---|
| Git commit/tree | entire report snapshot; all source manifests and descendants |
| One subject engine blob | its AST/scope/bindings/candidates/direct declarations/constructor edges; related subject factory and test references if affected |
| global_core.py | 25 factory map, 19 aliases, subject identities, inherited expansions, all subject-qualified relationships |
| source_grounded_subject_engine.py | two inherited templates and all 50 expansions; subject inheritance proofs |
| demand_driven_subject_engine.py | CapabilitySpec field contract, subject ID propagation, shared registration proof and inherited expansions |
| cross_discipline_capabilities.py | 31 shared registrations, handler bindings, 11 subject registration relationships and shared test references |
| engine_registry.py | three global tools and registry parity |
| question_router.py | 69 route entries, 28 allowed-subject values and router parity |
| output_validator.py | 19 validator IDs, 3 shared branches and validator parity |
| api/index.py | API request subject values, persistence mapping and API parity |
| one test module | that file's AST/candidates/test references and test coverage invariants |
| test-source set | all test-source manifest digest and test coverage projections |
| Python runtime/AST contract | every AST/scope/binding/candidate/record proof derived by parser |
| extractor config/grammar | all extractors whose grammar/config changed and their descendants |
| report schema | schema validation, report projection and digest; source extraction records can be reused only if schema-independent |
| JCS library/version | canonicalization and digest nodes; extraction records remain unchanged |
| audit dependency lock | execution receipt and canonicalization proof; parser output invalidated if runtime behavior could differ |
| CI workflow/toolchain | execution receipt; report content can be reused only if parser runtime/config and source are identical |

No downstream node may survive an invalidated dependency merely because its semantic key still matches.

## 8. Full-run vs incremental-run policy

For the first PR0 implementation:
- always run the complete fixed source manifest and full test-source set;
- use the proof graph for explanation and invalidation, not to skip source scans;
- do not publish a partial report after an incremental subset scan;
- incremental reuse may be considered only after deterministic cache keys and invalidation tests are proven.

A future incremental mode must:
- key cache entries by raw blob SHA, Python runtime, parser version, extractor grammar and config digest;
- verify every cache artifact hash;
- invalidate all graph descendants;
- produce the same semantic projection as a clean full run;
- run a full clean comparison periodically and before release.

## 9. Content-addressed cache rules

Potential cache keys:
- AST parse cache: raw blob SHA + exact Python runtime + parse options;
- scope/binding cache: AST cache key + scope resolver version;
- candidate cache: AST/scope key + detector version;
- extractor cache: candidate key + extractor grammar/config;
- relationship cache: record IDs + relation rule version;
- invariant cache: sorted input node IDs + invariant version.

Never cache by file path alone, branch name, timestamp or mutable repository ref.

Do not cache:
- secret-bearing environment;
- runtime module objects;
- engine instances;
- capability loader callables;
- CI tokens or artifact URLs.

## 10. Proof graph completeness and report projection

Before REPORT_PROJECTION:
- every required source blob has a BLOB node;
- every parsed file has AST and scope nodes;
- every relevant candidate has terminal classification;
- every resolved record has at least one source locator;
- every cross-file relationship has both endpoints or an explicit unresolved target;
- every invariant lists exact input record IDs;
- every finding references exact source/graph nodes;
- no invalidated descendant remains in the current snapshot.

The canonical report projection contains stable node IDs, edge IDs, source locators, extractor/pattern versions, invariant outcomes and findings. Volatile execution metadata remains in the separate execution receipt.

## 11. Proof graph adversarial tests

- change one engine blob; only affected engine/direct declaration descendants change, plus any linked relationships;
- change GlobalCore; all subject factory/alias/inherited descendants invalidate;
- change shared helper; 31 shared rows and 11 subject edges invalidate;
- change test helper; only related test execution proofs invalidate;
- add/delete test file; test-source-set digest and all test coverage projections invalidate;
- change Python patch; AST and all parser descendants invalidate;
- change report schema; source AST/extraction nodes remain source-valid but report projection/digest revalidate;
- change JCS package; canonical bytes/digest and receipt revalidate; source record values remain unchanged;
- create alias cycle; cycle finding appears and dependent subject resolution becomes PARTIAL;
- create helper call cycle; interprocedural proof is unresolved and cycle finding emitted;
- create proof dependency cycle; report FAILED;
- verify clean full run and incremental run have identical semantic projections.

## 12. New finding codes

- GRF001 — proof dependency graph contains a cycle.
- GRF002 — alias graph contains a cycle.
- GRF003 — inheritance graph contains a cycle.
- GRF004 — helper forwarding graph contains a cycle.
- GRF005 — unresolved proof dependency.
- GRF006 — invalidated descendant reused in current report.
- GRF007 — cache key does not bind all required parser/source inputs.
- GRF008 — incremental projection differs from clean full run.
- GRF009 — required source/record has no source provenance path.
- GRF010 — invariant does not list its exact contributing records.

## 13. Open decisions

- Whether to include full AST node counts in report or only candidate/scope counts.
- Whether cache artifacts are worth retaining for a 33-file plus test-source scan; initial recommendation is no persistent cache.
- Maximum graph node/edge counts after measuring actual baseline.
- Whether cycle diagnostics use iterative SCC implementation or only report the unresolved remaining Kahn set.
- Owner approval for implementation remains pending.

## 14. Next batch

**Batch 280 — PR0 Error Recovery, Partial Reports and Failure-Atomic Artifact Publication.**

- Define file-level and extractor-level failure recovery.
- Specify when partial reports are retained for diagnostics versus rejected.
- Define atomic report/receipt artifact publication and no-stale-artifact behavior.
- Specify cancellation, timeout, crash and retry handling.
- Documentation-only; no parser, tests, workflow or artifact changes.
