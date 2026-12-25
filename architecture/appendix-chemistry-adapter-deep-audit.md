# Supplemental Appendix — Chemistry Adapter Deep Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-CHEMISTRY-ADAPTER-AUDIT  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source and dependency-contract audit  
**Scope:** molecule_analysis (RDKit), reaction_balance (ChemPy/SymPy), chemical_equilibrium (Cantera), target deployment readiness, independent correctness, resource and isolation requirements.  
**Change type:** Documentation only. No code, dependency, test, database, merge or deployment changed.

---

## 0. Executive assessment

The three Chemistry capabilities are not ready for production admission.

| Capability | Current execution path | Main blocker | Readiness |
|---|---|---|---|
| molecule_analysis | RDKit lazy import; SMILES parse; formula/mass/count | string length is the only parser bound; atom/graph complexity and native CPU/RSS unmeasured | UNVERIFIED |
| reaction_balance | ChemPy preferred; SymPy fallback | validation differs by solver; ChemPy bypasses fallback formula limits; underdetermined output can be symbolic; output shape differs | UNVERIFIED |
| chemical_equilibrium | Cantera lazy import; allowlisted mechanism; TP equilibrium | composition string unbounded; mechanism/version readiness unverified; no hard wall-clock/OS resource isolation | UNVERIFIED |

The optional chemistry dependency file is not installed by the committed Render build command. Render installs requirements.txt only, while RDKit, ChemPy and Cantera are declared in requirements-optional/chemistry.txt. library_readiness.py uses find_spec, which proves discoverability only, not successful native import or target-image readiness.

---

## 1. Dependency and deployment evidence

### 1.1 Optional dependency declaration

Source: [requirements-optional/chemistry.txt](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/requirements-optional/chemistry.txt)

- chempy >=0.9,<1
- cantera >=3.0,<4
- rdkit >=2024.3

These are ranges, not immutable exact versions. RDKit has no upper bound in this file. The comment itself recognizes native components and asks for OS/Python wheel and licence validation.

### 1.2 Runtime readiness probe

Source: [library_readiness.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/library_readiness.py#L8-L22) and [probe implementation](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/library_readiness.py#L130-L170)

- Chemistry maps chempy, cantera and rdkit module names.
- The probe uses importlib.util.find_spec.
- Status is inventory_only.
- It does not import the package, load native libraries, instantiate a parser/solver, verify mechanism files, or run a known-vector smoke test.

### 1.3 Render target

Source: [render.yaml](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/render.yaml)

- Build installs requirements.txt only.
- No chemistry worker service is declared.
- Therefore the committed deployment configuration does not establish RDKit/ChemPy/Cantera availability in the API image.
- No target Render image import test was run during this audit.

**Decision:** Chemistry readiness must be verified against the exact target image and exact dependency versions. Do not infer it from optional requirements or find_spec.

---

## 2. molecule_analysis — RDKit adapter

### 2.1 Actual source path

Source: [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py#L8-L19)

1. Handler reads smiles and coerces it to string.
2. It strips whitespace and checks non-empty, max 10,000 characters.
3. Imports rdkit.Chem and Descriptors inside the handler.
4. Calls Chem.MolFromSmiles(smiles) using library defaults.
5. If parsing returns None, returns invalid_smiles.
6. Calculates canonical SMILES, molecular formula, Descriptors.MolWt, GetNumAtoms and GetNumBonds.

### 2.2 Library contract facts

Official RDKit documentation describes MolFromSmiles as constructing a molecule from SMILES, returning a Mol or None, with sanitization enabled by default in the simple overload. It also exposes SmilesParserParams for parser behavior:
- [RDKit MolFromSmiles API](https://www.rdkit.org/docs/source/rdkit.Chem.rdmolfiles.html)
- [RDKit Python getting started](https://www.rdkit.org/docs/GettingStartedInPython.html)

The current handler uses default parser settings; it does not explicitly version or record parser flags.

### 2.3 Correctness and semantic gaps

1. **Atom count ambiguity:** GetNumAtoms reports atoms represented in the molecular graph; implicit hydrogens are not necessarily separate graph atoms. The same output also returns a formula that includes implicit hydrogen counts. A user may interpret atom_count as total atoms and compare it with formula atom totals. Rename/define it as graph_atom_count, and expose explicit/implicit hydrogen counts or formula_atom_count separately.
2. **Molar mass semantics:** Descriptors.MolWt is an average molecular weight calculation, not an exact monoisotopic mass. The output label molar_mass_g_mol is acceptable only if the educational explanation names the isotope-abundance convention.
3. **Canonicalization policy:** canonical SMILES should specify whether isomeric stereochemistry and atom-map behavior are preserved. Record RDKit version and canonicalization settings.
4. **Sanitization:** default sanitization is currently implicit. Make it an explicit, versioned adapter policy and test invalid valence, aromaticity and kekulization failures.
5. **No independent oracle suite:** no curated SMILES/reference formula/mass tests were found beyond the common success matrix.

### 2.4 Complexity and resource risks

The 10,000-character bound does not tightly bound molecular graph complexity:
- ring closures, branches, stereochemistry and large atom counts can create different parser/canonicalization costs;
- parsing and sanitization execute native RDKit code;
- post-parse atom limits alone do not prevent parse-time allocation;
- no CPU/RSS/wall-time benchmark or hard process kill exists.

Required controls:
- retain a conservative raw byte/character limit;
- use explicit parser parameters and reject unsupported CXSMILES/name extensions unless intentionally supported;
- enforce atom/bond/fragment limits after parse;
- run native parsing in a bounded process/worker with OS memory and CPU limits;
- measure worst-case valid and invalid SMILES on the exact Linux target image;
- cap output bytes and canonical SMILES length.

### 2.5 Independent oracle plan

Curate a versioned fixture set containing:
- small organic molecules with known formula and average molar mass;
- aromatic, charged, isotopic, stereochemical and disconnected structures;
- implicit vs explicit hydrogen cases;
- invalid valence and malformed ring closure;
- very large/high-branching adversarial but syntactically valid SMILES.

For each fixture compare formula and mass with an independent authoritative source (e.g. PubChem record/reference dataset), and compare atom/bond semantics with an independently counted graph. Do not use RDKit to calculate the expected value for a production RDKit test.

---

## 3. reaction_balance — ChemPy/SymPy adapter

### 3.1 Actual source path

Source: [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py#L20-L133)

- Required reactants/products are list/tuple, non-empty, combined species count <=24.
- Formula entries are string-coerced, non-empty and unique.
- The handler tries ChemPy first.
- If ChemPy imports, it calls balance_stoichiometry(reactants, products) directly.
- Only if ChemPy is unavailable does it call the internal SymPy fallback.
- The fallback parser enforces formula length <=120, nesting depth <=32 and subscript multiplier <=100,000.
- The fallback constructs a stoichiometric matrix, obtains a SymPy nullspace and normalizes one solution to integer coefficients.

### 3.2 Critical validation bypass

The fallback's formula grammar and limits are not applied before the preferred ChemPy call. Therefore the same request has different accepted-input bounds depending on which optional dependency happens to be installed.

This violates deterministic capability behavior and means the fallback parser limits are not actual admission limits.

**Required correction:** one canonical formula parser/validator must run before solver selection. Both solver paths must receive the same normalized element-count representation, not raw user formula strings.

### 3.3 Underdetermined reaction semantics

Official ChemPy documentation states balance_stoichiometry accepts underdetermined systems by default (underdetermined=True), can reject them with False, or choose a minimal positive-integer solution with None. Underdetermined solutions may contain symbolic parameters:
- [ChemPy balance_stoichiometry API](https://bjodah.github.io/chempy/latest/chempy.html#chempy.chemistry.balance_stoichiometry)
- [ChemPy implementation and parameter semantics](https://bjodah.github.io/chempy/latest/_modules/chempy/chemistry.html)

The current handler does not pass an explicit underdetermined policy. Consequently, a reaction with multiple valid solutions can return symbolic coefficients instead of one integer vector. These values may not be JSON-native and may serialize inconsistently.

Owner/chemistry-domain decision required:
- reject underdetermined systems and explain why; or
- return a canonical positive-integer solution while clearly marking non-uniqueness; or
- return a structured nullspace/family representation.

Do not silently present one arbitrary coefficient vector as the unique balanced reaction.

### 3.4 Output schema instability

ChemPy path returns reactants/products/tool. SymPy fallback returns additional coefficients/elements/verification fields. Consumers therefore receive a different output contract depending on installed packages.

Required correction:
- one versioned output schema;
- solver name/version as provenance metadata only;
- normalized integer coefficient representation or explicit parametric representation;
- independently computed atom-balance residuals;
- common error/status codes.

### 3.5 Formula grammar differences

The internal fallback parser is intentionally narrow and does not implement the full chemistry formula language (e.g. charge/isotope/hydrate conventions). ChemPy's Substance parser supports richer formula semantics, including charged species and custom composition models.

Do not let package availability silently change the accepted chemistry language. Publish one explicit supported formula grammar and reject unsupported forms consistently.

### 3.6 Complexity and correctness risks

- Up to24 species, but no maximum number of distinct elements or coefficient bit length.
- Formula multipliers can be 100,000 on fallback; nested multiplication can create large coefficients.
- SymPy nullspace and ChemPy stoichiometry use symbolic linear algebra; no CPU/RSS/wall-clock measurements.
- No independent atom-conservation test across both solver paths.
- No target-image ChemPy/SymPy readiness evidence.

### 3.7 Independent oracle plan

Build a small independent integer stoichiometry verifier:
1. parse canonical formula into element-count maps;
2. construct the element×species matrix;
3. verify every returned coefficient vector has strictly positive integer coefficients;
4. multiply and compare left/right element totals exactly;
5. test underdetermined systems and record solution-space dimension;
6. cross-check ChemPy and SymPy paths against the same expected fixtures.

Curated cases must include simple reactions, polyatomic groups, charges if supported, duplicate species rejection, no-solution systems, underdetermined systems, and coefficient growth boundaries.

---

## 4. chemical_equilibrium — Cantera adapter

### 4.1 Actual source path

Source: [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py#L135-L156)

- Imports Cantera lazily.
- Mechanism is allowlisted: gri30.yaml, h2o2.yaml, air.yaml.
- Temperature and pressure reject bool, convert to float, must be finite and positive.
- Composition is string-coerced and must be non-empty.
- Builds ct.Solution(mechanism), sets gas.TPX and calls gas.equilibrate("TP").
- Returns temperature, pressure and mole_fractions filtered to values >1e-10.

### 4.2 Solver iteration controls

Cantera 3.2.0 documents equilibrate(XY, solver='auto', rtol=1e-9, max_steps=1000, max_iter=100, ...). For TP, max_steps is the relevant iteration bound; max_iter is primarily relevant to other property pairs:
- [Cantera equilibrate API](https://cantera.org/stable/python/thermo.html)

The current code relies on library defaults rather than specifying them in the capability contract. These iteration limits do not provide an OS wall-clock or memory kill boundary.

Required correction:
- make solver, rtol, max_steps and log level explicit/versioned;
- keep max_steps within an approved bound;
- execute in a supervised process with wall-clock, CPU and memory limits;
- return convergence/solver provenance and a structured failure state.

### 4.3 Input and physical-domain gaps

- Composition string has no length bound or explicit species-count bound.
- Temperature and pressure have no approved physical upper/lower domain beyond positive finite.
- Composition semantics (mole fractions, units, normalization and duplicate species) are delegated to Cantera parser behavior.
- The allowlisted mechanism reduces mechanism-selection risk but does not validate whether the chosen mechanism is scientifically appropriate for the lesson.
- No mechanism data checksum/version is included in the output.

### 4.4 Output correctness

- Mole fractions <=1e-10 are omitted.
- The returned mole-fraction map may therefore sum to slightly less than 1. The response should include omitted_fraction or a documented reporting threshold and total_returned_mole_fraction.
- No elemental conservation residual is returned.
- No convergence indicator, equilibrium solver used, mechanism version or Cantera version is included.
- The result is a thermodynamic equilibrium state for the chosen mechanism/model, not a universal real-world prediction.

### 4.5 Independent oracle plan

Create a versioned reference dataset with mechanism name/version, initial composition, T, P, expected equilibrium mole fractions, elemental balances and thermodynamic assumptions. Compare selected states against independent published thermochemical reference data or a separately validated solver. Include:
- all three allowlisted mechanisms;
- trace-species filtering behavior;
- zero/very-small species;
- composition normalization and duplicate names;
- near-boundary temperatures/pressures;
- solver non-convergence and timeout cases.

Do not use the same Cantera installation and same mechanism call as both production result and oracle.

---

## 5. Cross-adapter contract that should be shared

All three Chemistry capabilities should produce a common provenance envelope:

- capability_id and capability_version;
- adapter_id and adapter_version;
- dependency name/version;
- target image digest;
- parser/solver configuration digest;
- input digest;
- normalized input summary;
- output schema version;
- validation status;
- solver status/convergence;
- resource budget and measured runtime;
- independent oracle status and residuals;
- limitations/assumptions IDs.

The payload itself should not contain secrets or arbitrary filesystem paths.

---

## 6. Runtime admission and deployment plan

### Stage 1 — dependency reproducibility
- Pin tested Python and OS target.
- Pin exact RDKit, ChemPy, SymPy and Cantera versions in a chemistry-specific lock/constraints file.
- Build a separate chemistry worker image; do not add all chemistry native packages to the API base image.
- Verify import, native extension load, mechanism data access and one smoke case in the exact target image.

### Stage 2 — canonical input validation
- Normalize all formulas before solver selection.
- Define formula grammar, species count, distinct element count, coefficient magnitude and output size limits.
- Define SMILES parser parameters, maximum atoms/bonds/fragments and supported syntax.
- Define Cantera composition grammar, maximum string length, species whitelist and physical domain.

### Stage 3 — independent correctness
- Implement independent molecule reference fixtures.
- Implement independent atom-conservation verifier for reaction_balance.
- Implement mechanism-pinned equilibrium reference corpus.
- Run the same oracle corpus against every supported dependency path.

### Stage 4 — resource isolation
- Benchmark cold/warm and pathological valid/invalid inputs on the target worker.
- Measure CPU, peak RSS, wall-clock p50/p95/p99, output bytes and concurrent throughput.
- Execute RDKit/Cantera/SymPy heavy operations in supervised processes with hard termination and OS memory/CPU limits.
- Do not rely on Python thread cancellation for native work.

### Stage 5 — staged admission
- Initially keep all three capabilities disabled in public routing.
- Enable shadow evaluation only after schema/oracle tests pass.
- Canary one capability at a time.
- Require target-image readiness, oracle parity and resource budgets before production admission.

---

## 7. Decisions still requiring evidence or owner approval

1. Should underdetermined reactions be rejected, or should the capability return a canonical representative plus a non-uniqueness marker?
2. What exact formula grammar is supported (charges, isotopes, hydrates, nested groups)?
3. What molecule atom/bond/fragment ceilings are acceptable after benchmarking?
4. Which Cantera mechanism versions are licensed, pinned and scientifically approved?
5. What physical T/P and composition limits are valid for each mechanism?
6. What response semantics are required when trace mole fractions are filtered?
7. Which worker/runtime can enforce native process termination and memory limits on the free-tier deployment target?

No numerical resource budgets are invented here. No Chemistry capability is production-admitted by this audit.


### Target Render verification limitation

The Render workspace connected in this session is not the MindLoom deployment workspace. No service, environment variable, metric or deploy in that separate workspace was inspected or changed. Target-image package readiness therefore remains UNVERIFIED; conclusions here are based on the repository's committed Render configuration and source code only.
