# D-01 Cross-Capability Shared Dependency, Oracle Reuse and Evidence Scope Isolation Audit — Batch 407

**Document ID:** MINDLOOM-ARCH-412  
**Research batch:** 407  
**Status:** IN_RESEARCH / DRAFT — dependency and evidence-reuse analysis; no dependency or oracle changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 390–411  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

MindLoom can reuse low-level primitives and infrastructure, but it must not reuse correctness evidence merely because two capabilities share a package, model shape or formula helper.

This batch distinguishes:
- shared runtime dependency;
- shared source helper;
- shared schema primitive;
- shared oracle implementation;
- shared reference dataset;
- shared policy/validator;
- shared infrastructure component.

Each type has a different blast radius and evidence invalidation rule.

The critical conclusion: **reuse the smallest verified primitive, not the entire capability contract or its correctness receipt.** Subject-specific semantics, units, authorization, evidence, assumptions and output meaning remain identity-scoped.

## 2. Dependency graph vocabulary

Every dependency edge must declare a type:

| Edge type | Example | What changes invalidate |
|---|---|---|
| SOURCE_CALL | capability handler calls helper | handler behavior evidence for descendants |
| PACKAGE_RUNTIME | handler imports SciPy/RDKit/Cantera | environment/security/resource evidence for consumers |
| SCHEMA_PRIMITIVE | models share finite-number primitive | schema evidence only where primitive behavior is used |
| ORACLE_CALL | oracle uses a shared independent helper | independence profile and affected oracle receipts |
| REFERENCE_DATA | multiple identities use same constants/table | provenance/freshness and affected comparison receipts |
| POLICY_USE | route/display/admission policy shared | policy and route/display gate evidence |
| INFRASTRUCTURE | registry, output validator, worker, cache | route/output/operations evidence for all dependent identities |
| REVIEW_SCOPE | one reviewer decision covers a defined family | only identities explicitly within reviewer scope |
| BUILD_ENVIRONMENT | runtime image/dependency lock shared | build/resource/security receipts for affected environment |

Every edge needs:
- from/to IDs;
- edge type;
- source/evidence locator;
- version/digest;
- whether the dependency is required or optional;
- invalidation rule;
- owner/reviewer.

No implicit dependency edges based only on similar names.

## 3. Shared dependency map from current architecture evidence

### 3.1 Common contract infrastructure

| Shared component | Known scope | Risk | Evidence invalidation |
|---|---|---|---|
| Pydantic v2 schema/runtime | proposed input/output model layer across all 111 identities | coercion/serialization/version behavior can affect every model | model/schema/runtime receipts for consumers; no semantic oracle invalidation unless serialized contract changes |
| Canonical contract registry/snapshot | all 111 identities | stale/mixed snapshots, identity collision, route policy drift | registry, route, planner, orchestrator and activation receipts |
| QuestionRouter static map | current custom and inherited route selection | 36/58 custom identities absent; knowledge_search absent for three subjects | route parity for all identities depending on the map |
| EngineOutputValidator | current output allowlist | all 31 shared custom IDs and all 25 knowledge_search identities absent; validator only covers a subset | output gate for every consumer of validator behavior |
| ExecutionOrchestrator/GlobalCore direct methods | subject/global execution paths | direct method can bypass typed route/verification/display policy | G2/G6/G8 evidence for all reachable identities |
| AIEngine → graph_spec import path | main API import path | NumPy/SymPy may load at API startup, affecting cold start and memory for requests not using symbolic/graph capability | process startup/resource profile and build environment for the API service |
| Lesson output/display projection | all generated lessons | unverified outputs may be upgraded or mislabeled | G6/display evidence for all lesson consumers |
| Output serialization/budget policy | all 111 outputs | byte/cardinality mismatch, truncation and memory amplification | G4/G3 for every affected identity |

These are architecture-level dependencies. Exact code edges and consumer sets must be re-fetched from the current pinned source before implementation.

### 3.2 Scientific/optional package families

| Dependency family | Known or proposed consumers | Reuse boundary | Required control |
|---|---|---|---|
| NumPy | graph_spec/API cold import; scientific handlers where source imports it | numeric arrays are not a shared semantic contract | import boundary, version pin, memory profile and no startup load unless required |
| SymPy | linear_equation, reaction_balance fallback and graph_spec startup path | symbolic expression semantics differ per capability | bounded grammar, no untrusted eval/exec, exact solver/oracle and lazy load |
| SciPy | Statistics families and selected numerical routines | same SciPy function does not make independent oracle | pinned version, explicit defaults, separate R/hand reference and family-level receipts |
| RDKit | chemistry.molecule_analysis | molecular parse/descriptor library only | lazy import, atom/parser/resource limits, chemistry reference and security profile |
| ChemPy | chemistry.reaction_balance | formula/reaction helper | exact conservation oracle and solver limits; do not reuse ChemPy output as sole truth |
| Cantera | chemistry.chemical_equilibrium | mechanism-based solver | mechanism/species/temperature/pressure/composition bounds and qualified review; remains blocked |
| spaCy | optional English text_profile path | tokenizer/model-specific counts only | model/package provenance, optional fallback benchmark and no proficiency claim |
| RAG/external retrieval | all 50 inherited domain_query/knowledge_search identities | source data and retrieval pipeline are subject-scoped | source access control, hash/freshness, privacy, claim alignment and revocation |

The full API process can load NumPy/SymPy through AIEngine → graph_spec before a learner chooses a capability. Therefore a capability's "lazy dependency" profile does not prove the application cold-start path is light. Keep process-level and handler-level dependency profiles separate.

## 4. Shared source-helper blast radius

### 4.1 Inherited base retrieval — 50 identities
All 25 subject engines inherit domain_query and knowledge_search through SourceGroundedSubjectEngine. A change to:
- base retrieval handler;
- query normalization;
- source permission filtering;
- passage shape/hash;
- review metadata;
- ranking/overlap calculation;
- source freshness logic;

may affect all 50 identities. A reviewer receipt for one subject does not cover another subject's source corpus, authorization or scope unless explicitly enumerated.

### 4.2 Shared custom registration — 31 identities
All 31 shared-handler capabilities are created through shared registration machinery. A defect in tuple field mapping, lambda capture, subject ID propagation, default version, registration order or loader creation can affect all 31 identities. However, the 31 handlers have different formulas, inputs and domain assumptions. A shared registration test does not prove handler correctness.

### 4.3 Global registry tools — 3 identities
safe_arithmetic, symbolic_math and graph_engine share EngineRegistry registration/execution/validation infrastructure. A registry defect may affect all three; a symbolic parser defect does not automatically affect arithmetic if their dependency graph is separate.

## 5. Oracle reuse policy

### 5.1 Safe reuse candidates

A primitive oracle may be reused only when the underlying mathematical/semantic operation is identical and all of these are proven:
- same input domain and normalization;
- same units, precision and rounding;
- same output semantics;
- same edge cases and error behavior;
- same convention/version;
- oracle remains independent from every production handler it verifies;
- shared helper source and dependencies are included in the independence profile;
- reviewer explicitly approves each consuming identity.

Examples:
- finite-number validator primitive;
- strict ISO calendar-date parser;
- exact integer conversion primitive;
- RGB/hex parser;
- rational arithmetic primitive;
- common unit-conversion table, if authority/version is explicit.

Reusing the same independent primitive does not mean one test receipt automatically verifies every consumer. Each identity needs its own wrapper/contract fixtures and receipt.

### 5.2 Unsafe evidence reuse

Do not reuse:
- a handler's shared helper as the independent oracle for that handler;
- the same production SciPy call as the oracle for multiple statistics handlers;
- a source review for one jurisdiction as legal approval for another;
- one subject's retrieval corpus approval for another subject;
- one engineering formula review as a safety certification for all engineering capabilities;
- a common schema primitive's PASS as proof of cross-field semantic correctness;
- a sibling capability's golden vectors without an equivalence proof.

### 5.3 Oracle independence when one oracle serves multiple handlers

If one independently implemented oracle verifies two production handlers, evaluate the oracle's independence against each handler separately. The oracle may be independent from handler A but not handler B if B calls the same helper/library or shares the same implementation lineage.

Maintain a many-to-many map:
- oracle_id → capability_id(s);
- production handler source digest → oracle dependency overlap;
- fixture_set_id → exact semantic scope;
- reviewer approval → enumerated contract IDs.

## 6. Schema primitive reuse versus contract reuse

| Reusable primitive | Not automatically reusable |
|---|---|
| strict finite float | physical quantity with unit/sign assumptions |
| bounded text | Bangla/English tokenizer semantics or legal text interpretation |
| numeric vector | Statistics sample/missing-value convention |
| date value | historical chronology/source truth |
| coordinate pair | Earth radius, coordinate frame, geodesic model |
| RGB color | WCAG version, alpha compositing, palette audit policy |
| positive integer | number of parties, seats, samples or atoms |
| source reference metadata | subject corpus authorization/freshness/claim alignment |
| matrix dimensions | crosstab cardinality and sparse/dense output semantics |

A reusable primitive must define type strictness, bool exclusion, finite checks, normalization, byte limits and serialization. Each capability then defines its own semantic validator and policy.

## 7. Dependency change and evidence invalidation matrix

| Change | Must invalidate/recompute | Does not automatically invalidate |
|---|---|---|
| Handler source changes | G0, affected G1/G4/G5/G7; route/output if contract signature changes | unrelated identities with no source/dependency edge |
| Shared registration helper changes | G0/registration and route mapping for all 31 shared identities | each shared handler's independent oracle if handler semantics unchanged, subject to registry digest |
| Base retrieval helper changes | G0/G2/G5/G6 for all 50 inherited identities | custom deterministic calculators |
| Pydantic version/model behavior changes | G1/G4 serialization and affected runtime profiles for model consumers | independent formula derivation, unless model coercion changes inputs |
| SciPy version changes | dependency/runtime receipts and all SciPy-dependent G5 receipts | stdlib-only capability oracles |
| RDKit version changes | molecule-analysis dependency/oracle/resource/security receipts | ChemPy reaction balance unless a shared dependency edge exists |
| Cantera mechanism/data changes | chemical-equilibrium A2/A1 receipts and operating-range review | other chemistry handlers |
| Shared OutputValidator changes | G4/G6 for all validator consumers | handler mathematical oracle if no semantic contract changed |
| Router/registry policy changes | G2 for all affected route identities; G9 activation decision | oracle math receipts |
| AIEngine/graph_spec import change | API cold-start and process resource profiles | isolated handler-level oracle receipts unless runtime build binding requires re-run |
| Output budget policy changes | G3/G4 for affected identities | input semantic correctness |
| Oracle implementation/dependency changes | G5 for every identity using that oracle | production handler source evidence |
| Source corpus update/withdrawal | retrieval G5/G6 for all consumers of that source | deterministic calculator evidence |
| Reviewer scope/approval revoked | only identity receipts in that review scope; cascade to dependent approvals | unrelated reviewer scopes |

A registry snapshot digest change may require a new activation receipt for all identities because the registry is a global immutable snapshot. That does not mean every mathematical oracle must be rerun if its bound handler/schema/dependencies are unchanged; policy must distinguish snapshot binding from semantic evidence invalidation.

## 8. Shared dependency failure containment

When a shared component fails:
1. identify exact dependency node and consumers;
2. stop new admission for affected identities;
3. revoke or expire only evidence whose dependency edge is affected;
4. recompute descendant readiness;
5. disable affected flags and invalidate cached display receipts;
6. verify worker convergence;
7. preserve unrelated identities only when dependency graph proves isolation;
8. create new evidence after the dependency is corrected/pinned.

Do not assume a package-level CVE affects every identity equally; inspect whether the vulnerable code path is reachable. Conversely, do not assume a package is safe merely because a particular test did not import it.

## 9. Dependency/oracle inventory required before implementation

For each of the 111 identities, the future machine-readable registry must carry:
- direct imports and lazy import sites;
- transitive package dependencies;
- package version/lock digest;
- native/system library requirements;
- model/data artifact dependencies;
- shared helper source references;
- oracle/reference dependencies;
- resource profile class and measured profile ref;
- affected identities for each shared node.

This inventory must be generated from source/lockfiles and runtime measurement, then reviewed. A manually curated "library used" list is not enough.

## 10. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| DEP407-01 | BLOCKER | per-capability lazy dependency claims do not capture AIEngine cold-start NumPy/SymPy import path |
| DEP407-02 | HIGH | all 31 shared registrations share a helper blast radius but not shared semantic correctness |
| DEP407-03 | HIGH | all 50 inherited retrieval identities share base implementation but require subject-scoped evidence |
| DEP407-04 | HIGH | shared oracle code may be independent for one handler but correlated with another |
| DEP407-05 | HIGH | common schema primitive reuse does not prove capability-specific cross-field semantics |
| DEP407-06 | HIGH | package/model/source changes need dependency-aware evidence invalidation |
| DEP407-07 | MEDIUM | registry snapshot changes and mathematical oracle invalidation must remain separate concepts |

## 11. Acceptance gates

- [ ] Every dependency edge has a type, source, version and invalidation rule.
- [ ] Shared infrastructure, source helpers, packages, schema primitives and oracle reuse are distinguished.
- [ ] All 50 inherited and 31 shared-handler blast-radius groups are represented.
- [ ] Every oracle reuse is reviewed against each production handler separately.
- [ ] No sibling capability inherits another's verification receipt without equivalence proof.
- [ ] Handler-level and API process-level dependency profiles are separate.
- [ ] Package/source/policy changes invalidate only affected evidence descendants.
- [ ] Shared dependency failures stop all and only affected identities.
- [ ] Current-source dependency graph is reverified before implementation.
- [ ] No dependency, oracle, source or runtime change is made by this batch.

## 12. Status and next batch

D-01 remains PENDING. Shared dependency groups, oracle reuse boundaries, evidence scope isolation and blast-radius invalidation rules are specified. The current documents do not provide a complete freshly generated transitive dependency graph; that remains a source/lockfile audit task.

No dependency, oracle, fixture, test, source, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 408 — D-01 Runtime Dependency Graph Closure, Native/Model Artifact Provenance and Cold-Start Boundary Audit.**

- Reconcile direct/transitive package dependencies and import-time versus handler-time loading.
- Identify native/system libraries, model files, mechanism data and external services.
- Define exact source/lockfile/build evidence needed for dependency provenance.
- Reconcile API cold-start profile with per-capability lazy-loading claims.
- Documentation-only; no dependency installation or code changes.
