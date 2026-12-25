# 103 — Explicit Capability Adapter Binding Contract & Static Audit Replacement Design

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 100  
**Document ID:** MINDLOOM-ADAPTER-BINDING-103  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — contract design; no code changes  
**Parent documents:** 06, 07, 08, 13, 16, 24, 25, 102  
**Repository:** boni321th-cyber/MindLoom-user  
**Source reviewed:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** replace bytecode-based adapter identity inference with explicit lazy metadata; define stable handler references, dependency/fallback contracts and CI proof boundaries.  
**Change type:** Documentation only. No application code, tests, dependency, database, merge or deployment changed.

---

## 0. Executive conclusion

The new main-branch adapter_binding field is a positive observability improvement, but its value is currently inferred from a loader's Python code object rather than declared by the capability owner.

The resolver scans:
- loader.__code__.co_names;
- engine attributes;
- loader globals;
- default arguments;
- closure cells.

It returns the first callable it finds. This is a heuristic, not a stable implementation identity.

Example risk:
- loader = lambda: handler_factory(actual_handler)
- co_names may expose handler_factory before actual_handler;
- resolver can report the factory as the adapter binding, even though the factory returns a different callable.

Other problematic loader forms include decorators, functools.partial, callable objects without __code__, nested factories, imported aliases, wrappers and closures. A non-empty value is not proof of correct resolution.

**Recommendation:** adapter identity must be an explicit immutable field in CapabilitySpec or a typed CapabilityBinding object. The audit script must consume that declaration and must not infer implementation identity from bytecode.

---

## 1. Current source contract

Current main:
- CapabilitySpec contains capability_id, description, loader, required_fields and version.
- loader is a zero-argument callable returning a handler.
- capability_manifest computes adapter_binding by calling _resolve_adapter_binding(spec.loader).
- capability_catalog exposes adapter_binding.
- audit_engine_dependencies.py maps selected exact adapter strings to package dependencies.
- validate_inventory fails if any binding is unresolved.

The current test checks:
- all 25 subject engines are present;
- no adapter_binding is unresolved;
- eight known adapter functions map to expected package distributions;
- requirement files/specifiers exist;
- execution-test bindings are statically found for selected examples.

It does not prove that every adapter_binding is the final callable returned by the loader.

---

## 2. Proposed canonical types

### 2.1 Stable adapter reference

Every registered capability must declare:
- adapter_id: stable logical identity, e.g. chemistry.rdkit.molecule_analysis;
- implementation_ref: reviewed module + qualified callable identity, e.g. src.engines.chemistry_engine.ChemistryEngine._rdkit;
- adapter_version: version of the adapter contract, independent of subject engine version;
- loader: actual lazy callable that returns the implementation.

The implementation_ref is metadata only. The runtime must never import arbitrary modules dynamically from a user-controlled string.

### 2.2 CapabilitySpec proposal

Conceptual shape:

```python
@dataclass(frozen=True)
class CapabilitySpec:
    capability_id: str
    description: str
    loader: CapabilityLoader
    adapter_id: str
    implementation_ref: str
    adapter_version: str
    required_fields: tuple[str, ...]
    input_schema_ref: str
    output_schema_ref: str
    version: str
```

This is a design sketch, not code to paste. Existing constructor call sites and backwards compatibility must be audited before any implementation.

### 2.3 Alternative: CapabilityBinding object

If multiple capabilities share one handler or a handler has several execution paths, use a typed binding object:

- adapter_id;
- implementation_ref;
- loader;
- package_requirements;
- fallback_policy;
- output_schema_ref;
- execution_target;
- resource_profile_ref;
- verification_profile_ref.

CapabilitySpec then references one CapabilityBinding. Avoid duplicating the same dependency and fallback metadata on every capability when a reviewed adapter is intentionally shared.

---

## 3. Separate identity dimensions

Do not conflate the following:

| Identity | Meaning | Example |
|---|---|---|
| capability_id | learner/domain operation | chemistry:molecule_analysis |
| adapter_id | implementation adapter | chemistry.rdkit.smiles |
| implementation_ref | exact code symbol | ChemistryEngine._rdkit |
| handler_digest | source artifact digest | SHA-256 of reviewed implementation |
| adapter_version | adapter behavior contract | 1.0.0 |
| capability_version | capability public behavior | 1.0.0 |
| schema_version | input/output data contract | chemistry.molecule.v1 |
| dependency_version | installed package version | exact RDKit version |
| image_digest | target runtime artifact | immutable container/image digest |
| oracle_profile_id | independent correctness corpus | chemistry.molecule.oracle.v1 |

A capability can route through an adapter without importing it at registration time. A package can be installed without the adapter being wired. An adapter can be wired without independent correctness evidence.

---

## 4. Dependency and fallback contract

Package requirements should be explicit and adapter-scoped rather than inferred from subject-level optional groups.

Each package requirement needs:
- distribution name;
- import module;
- version specifier/lock reference;
- activation mode;
- native/system dependency requirements;
- target OS/Python/architecture compatibility;
- readiness probe;
- failure policy.

Activation modes:
- REQUIRED_ON_EXECUTION: capability is unavailable if dependency cannot load.
- OPTIONAL_ENRICHMENT: base result remains valid, enrichment status is explicitly absent.
- PRIMARY_WITH_FALLBACK: fallback is declared and must produce the same output schema.
- WORKER_ONLY: dependency exists only in an isolated worker image.
- DECLARED_NOT_INTEGRATED: inventory-only; never eligible for runtime admission.

Fallback contract:
- one stable output schema regardless of solver;
- solver name/version is provenance metadata;
- same independent oracle corpus runs against every supported path;
- fallback is never silently selected if it changes semantics or loses required fields;
- failure codes remain stable across dependency-present/absent environments.

Chemistry examples:
- RDKit: REQUIRED_ON_EXECUTION for molecule_analysis.
- ChemPy: PRIMARY_WITH_FALLBACK only if SymPy fallback has equivalent accepted grammar, output schema and correctness.
- Cantera: REQUIRED_ON_EXECUTION, WORKER_ONLY recommended until hard native resource isolation exists.
- SciPy: REQUIRED_ON_EXECUTION for statistical inferential capabilities; no silent formula substitute unless separately validated.

---

## 5. Registry-time validation

At engine construction/manifest time, validate metadata only:
1. adapter_id is non-empty, normalized and stable.
2. implementation_ref follows a strict module/qualified-name grammar.
3. adapter_version is valid semantic version.
4. schema refs resolve to registered schema IDs.
5. dependency requirements map to known package contracts.
6. fallback policy is declared where applicable.
7. no capability uses a user-controlled import path.
8. loader remains lazy and does not import optional packages during manifest enumeration.

Do not invoke every loader just to build the manifest. That would defeat lazy loading and may fail when optional packages are absent.

At execution time:
1. resolve capability from registry;
2. validate input against the declared schema;
3. check dependency readiness in the intended execution target;
4. load the adapter lazily;
5. assert the returned object is callable;
6. execute within its approved resource boundary;
7. validate output schema and byte budget;
8. record adapter/dependency/image digests in evidence.

---

## 6. Audit-script replacement

Current script audit_engine_dependencies.py performs useful static analysis, but should consume explicit metadata.

New output states should be distinct:

### Declaration
- adapter_declared;
- implementation_ref_declared;
- input_schema_declared;
- output_schema_declared;
- dependency_contract_declared;
- fallback_contract_declared.

### Source linkage
- implementation_ref_exists;
- handler_digest_computed;
- dependency_import_callsite_found;
- loader_laziness_static_check.

### Runtime readiness
- package_discoverable;
- package_importable;
- native_library_loadable;
- model_or_mechanism_present;
- adapter_smoke_passed;
- target_image_verified.

### Correctness
- oracle_profile_declared;
- oracle_cases_present;
- oracle_suite_passed;
- independent_verification_approved.

### Operations
- benchmark_profile_present;
- worker_target_verified;
- timeout_enforced;
- hard_cancellation_verified;
- output_limit_enforced.

Do not collapse these into a single ready boolean.

---

## 7. Static analysis limitations and required tests

If any reflection remains, test it as a best-effort diagnostic only:
- lambda returning bound method;
- lambda returning global function;
- nested factory returning handler;
- functools.partial;
- decorated handler;
- callable object;
- closure with callable and non-callable captures;
- alias imported under a different name;
- factory with multiple callable references;
- loader that returns None/non-callable.

The canonical binding test should compare the explicit implementation_ref to a reviewed registration fixture, not infer it from bytecode.

A loader can be unit-tested in an isolated environment to verify it returns a callable, but do not invoke it during every manifest read or request planning.

---

## 8. CI design

### Job A — declaration audit
- Python version matches target API.
- Build all 25 manifests.
- Ensure every capability has explicit adapter_id, implementation_ref and schemas.
- Check stable uniqueness and dependency mappings.
- No optional packages installed.

### Job B — source linkage
- Resolve implementation_ref against source AST/import graph.
- Compute handler digest.
- Verify optional dependency import callsite is within the declared adapter.
- Report unresolved/dynamic paths as UNKNOWN, not pass.

### Job C — optional adapter matrix
- Run on Python 3.12 and the exact target OS/architecture first.
- Add Python 3.13 as forward compatibility.
- Install one optional group per isolated job.
- Force both primary and fallback paths.
- Record exact installed package versions.
- Do not treat a generic import test as a capability oracle.

### Job D — correctness
- Run independent oracle corpus against exact handler digest.
- Record case-level outcomes and tolerances.
- Fail on any unexpected mismatch.
- Keep smoke and oracle suites separate.

### Job E — target image
- Build the exact deployment image.
- Probe imports, native libraries, model/mechanism files and one admitted case.
- Store image digest and result.
- Do not infer target readiness from Ubuntu CI if Render image/runtime differs.

---

## 9. Backwards compatibility and migration

Do not rename all current fields in one risky change.

Proposed staged transition:
1. Add explicit adapter_id and implementation_ref as required fields for new capabilities.
2. For legacy CapabilitySpec call sites, temporary status is LEGACY_UNVERIFIED; do not silently auto-infer and promote.
3. Migrate a small set of known adapters first: SymPy, SciPy, RDKit, ChemPy, Cantera, spaCy.
4. Add exact mapping tests and target Python 3.12 smoke.
5. Migrate standard-library handlers.
6. Remove bytecode inference only after every capability has explicit metadata.
7. Keep capability behavior and output schemas unchanged during this metadata-only transition.

No implementation is authorized by this document.

---

## 10. Current main-branch implications

- The eight hard-coded package bindings in audit_engine_dependencies.py remain useful and should become reviewed adapter metadata.
- The current heuristic resolver is a temporary diagnostic, not a canonical contract.
- The catalogue's input_types/output_schema are correctly labelled not_declared; retain that until actual schemas exist.
- The inventory's execution_test_source_found remains static evidence, not CI pass or oracle status.
- Python 3.13 workflow should not be treated as target readiness while Render is Python 3.12.
- The dependency audit workflow run at main head 56bb17 was not established by the available commit-run lookup; the core test workflow did report success.

---

## 11. Exit criteria

This adapter-contract batch is complete as a design only when:
- stable identity dimensions are separated;
- explicit metadata shape is defined;
- dependency/fallback/readiness states are defined;
- static audit limitations are documented;
- CI jobs separate declaration, runtime, oracle and target-image evidence;
- backwards compatibility is planned.

It does not make any current adapter verified.

**Final status:** IN_RESEARCH / DRAFT. Replace bytecode-inferred adapter identity with explicit reviewed metadata before using the dependency catalogue as an authoritative implementation map.
