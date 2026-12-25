# 132 — CCM Artifact Layout, Deterministic Generation, Schema Parity Gates & Python Lock Strategy (Batch 129)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 129 — Contract artifact and reproducible build design  
**Document ID:** MINDLOOM-CCM-ARTIFACT-LOCK-CI-132  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — artifact/build design only  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 118–131  
**Scope:** define a single-source-of-truth CCM artifact layout, generated runtime validators/JSON Schemas, deterministic build and CI parity checks, RFC 8785 implementation constraints, and a reproducible Python 3.12 dependency lock strategy for Vercel/Render.  
**Change type:** Documentation only. No code, dependency, lockfile, workflow, database, merge or deployment changed. No tests were run.

---

## 0. Executive decision

Adopt this direction:

1. **Canonical source:** versioned JSON CCM records plus separately versioned input/output schemas and rule/profile records.
2. **Static adapter registry:** manifest adapter IDs resolve only through a code-owned allowlist. Never import arbitrary module paths supplied by a manifest.
3. **Generated runtime contract:** build-time generator produces Pydantic v2 validators/dispatch metadata and JSON Schema 2020-12 projections from the same CCM source.
4. **Canonical digest:** RFC 8785 JCS over a deterministic root manifest that references content digests of every schema/profile. Exact arbitrary-precision values are strings.
5. **Runtime execution:** schema validation at router proposal and authoritative GlobalCore/EngineRegistry boundaries; output validation before release.
6. **Reproducible Python runtime:** use pip-tools as a build-time tool to compile exact Python 3.12 pins/hashes. Keep optional dependency groups separate; do not install all scientific libraries in the API process.

This is a proposed migration. It is not authorization to create files, modify dependencies or change runtime code.

---

## 1. Canonical artifact layout

Proposed repository layout:

```text
contracts/
  ccm/
    v1/
      manifest.json
      capabilities/
        astronomy/kepler_orbital_period.json
        bangla/text_profile.json
        biology/dna_sequence_analysis.json
        chemistry/molecule_analysis.json
        ...
      shared-tools/
        safe_arithmetic.json
        symbolic_math.json
        graph_engine.json
      retrieval-routes/
        subject-domain-query.json
        subject-knowledge-search.json
      schemas/
        physics/linear_kinematics.input.v1.schema.json
        physics/linear_kinematics.output.v1.schema.json
        ict/base_conversion.input.v1.schema.json
        ict/base_conversion.output.v2.schema.json
      rules/
        finite-number.json
        si-quantity-normalization.json
        base-digit-grammar.json
      profiles/
        validation/
        oracle/
        dependency/
        resource/
        release/
      fixtures/
        physics/linear_kinematics/
        ict/base_conversion/
      golden/
        jcs-v1-vectors.json

src/
  generated/
    ccm_manifest.py
    capability_contracts.py
    capability_schema_index.json
    manifest_digest.txt

architecture/
  ...
```

The exact directory names may be adjusted before implementation, but the separation must remain.

### 1.1 Three capability categories remain separate

Do not report one ambiguous total.

- **58 domain capability entries:** 27 direct + 31 shared-helper wrappers.
- **3 shared global tools:** safe_arithmetic, symbolic_math, graph_engine.
- **50 retrieval declarations:** domain_query and knowledge_search across 25 subjects (aliases/routing declarations, not 50 new deterministic algorithms).

The manifest root should have separate arrays:
- `domain_capabilities`;
- `shared_tools`;
- `retrieval_routes`.

### 1.2 One record per capability

Each record references:
- namespaced capability ID;
- subject ownership;
- capability and contract versions;
- input/output schema IDs and digests;
- adapter registry key;
- normalization and semantic rule IDs;
- validation/oracle/dependency/resource/release profile IDs;
- route policy;
- migration/admission state.

The record must not contain:
- executable Python source;
- arbitrary import strings to be loaded dynamically;
- environment secrets;
- runtime CPU/RSS counters;
- learner text or payload;
- mutable readiness state.

### 1.3 Adapter resolution is code-owned

A manifest may say:
`adapter_id = "physics.linear_kinematics.v1"`

The application maps that identifier through a static registry:
- adapter ID exists;
- expected subject/capability matches;
- handler callable is registered;
- adapter digest matches the build;
- dependency policy is known.

Never execute `importlib.import_module(manifest["module_path"])` or `getattr(module, manifest["callable"])` using untrusted/dynamically mutable manifest strings.

---

## 2. Single source of truth and generated artifacts

### 2.1 Canonical CCM field descriptors

The CCM is the authority for:
- input names/types/required/null/default;
- field and aggregate bounds;
- enum/discriminator;
- nested object/list schemas;
- unit/dimension and normalization profile;
- cross-field rule IDs;
- output shape/nullability/byte limits;
- adapter identity/version;
- route/validation/oracle/dependency/resource/release profile references.

The handler remains the computation implementation, not a second schema authority.

### 2.2 Build-time generation

Generate from CCM:
1. Pydantic v2 input models / TypeAdapters;
2. output models / TypeAdapters;
3. JSON Schema 2020-12 projections;
4. capability registry metadata;
5. QuestionRouter allowed capability list/contracts;
6. TaskPlanner capability membership map;
7. EngineOutputValidator dispatch/profile map;
8. route/schema parity report;
9. manifest digest and referenced schema digest index.

Do not hand-maintain the same required/optional field lists in:
- CapabilitySpec;
- QuestionRouter._ENGINE_CONTRACTS;
- EngineRegistry.input_fields;
- EngineOutputValidator allowlists;
- capability_catalog.

During migration, compare old lists with generated CCM. Once parity is proven, remove duplicate sources.

### 2.3 Dynamic Pydantic generation

Pydantic v2 supports dynamic models via `create_model()`. A generator can map simple CCM field descriptors to typed model fields and model config.

Complex rules (e.g. exactly two of three fields, test-discriminated unions, quantity dimensions) should use a code-owned rule registry:
- CCM contains stable rule ID and parameters;
- runtime resolves rule ID through a static allowlist;
- generated model calls the rule implementation;
- no arbitrary Python expression is evaluated from CCM.

References:
- Pydantic dynamic models: https://docs.pydantic.dev/latest/examples/dynamic_models/
- Pydantic strict mode: https://docs.pydantic.dev/2.9/concepts/strict_mode/

### 2.4 Runtime validation choice

Prefer generated Pydantic validators for the Python API runtime:
- no additional general-purpose JSON Schema validator dependency is required just to validate Python handler payloads;
- strict types and custom rule functions are available;
- JSON Schema remains the language-neutral projection and external contract.

CI must validate that generated Pydantic models and JSON Schema accept/reject the same fixture corpus. Do not assume generated schemas are equivalent without parity tests.

For highly complex schemas, a small static adapter/rule class may be clearer than a giant dynamically generated model. The manifest still remains the source of field/union/rule metadata.

---

## 3. Deterministic build pipeline

### 3.1 Build steps

1. Read immutable CCM source records.
2. Validate root manifest schema.
3. Resolve all schema/profile references.
4. Verify every adapter ID exists in the static adapter registry.
5. Verify each of the 58 domain capability IDs maps to exactly one source declaration and handler.
6. Generate Pydantic models and JSON Schema projections.
7. Generate route/validator/subject maps.
8. Canonicalize root manifest and referenced artifacts using RFC 8785.
9. Compute digests.
10. Emit generated Python/index/report files.
11. Compare generated artifacts with committed generated outputs.
12. Fail CI if output is non-deterministic or stale.

Generated files are never edited manually. A source CCM change must regenerate all derived artifacts in the same pull request.

### 3.2 Build-time versus runtime

Build-time:
- schema generation;
- JSON Schema validation;
- Pydantic model code generation;
- digest generation;
- adapter registry completeness;
- parity reports.

Runtime:
- load pre-generated immutable manifest/schema index;
- validate request payload;
- normalize semantic quantities;
- admit execution;
- call static adapter;
- validate output;
- create receipts.

Avoid generating 58 Pydantic classes from scratch on every request. Cache immutable generated models by manifest digest at process startup.

### 3.3 Deterministic artifact checks

Given the same:
- CCM source files;
- generator version;
- Python lock;
- schema/rule registry;
- source commit;

the generated artifacts and manifest digest must be byte-for-byte identical.

CI should run generator twice in clean processes and compare:
- generated file hashes;
- manifest digest;
- schema IDs;
- schema digest map;
- route map.

---

## 4. RFC 8785 implementation constraints

RFC 8785 is suitable for language-neutral canonical JSON, but it is not equivalent to Python `json.dumps(sort_keys=True)`.

JCS requirements include:
- recursive object property sorting;
- UTF-16 code-unit ordering for property names;
- preserve array order;
- serialize strings according to ECMAScript JSON rules;
- serialize numbers using IEEE-754/ECMAScript-compatible formatting;
- reject NaN/Infinity;
- reject invalid Unicode such as lone surrogates.

References:
- RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
- RFC 8785 property sorting: https://www.rfc-editor.org/rfc/rfc8785.pdf#page=7

### 4.1 Number policy

JCS numbers are IEEE-754 double-precision JSON numbers. Therefore:
- do not place arbitrary-precision Python integers in manifest JSON numeric fields;
- represent big integer constants as canonical decimal strings;
- represent exact decimal/rational constants as strings or `{numerator,denominator}`;
- physical runtime payloads may contain finite JSON numbers, but preserve original decimal lexeme in QuantityEvidence when exact input precision matters;
- reject NaN/Infinity before canonicalization;
- test negative zero and exponent formatting explicitly.

### 4.2 Unicode policy

JCS does not perform NFC/NFKC normalization. It canonicalizes JSON serialization, not semantic text.

Therefore:
- do not normalize Bengali question text as part of manifest digest;
- manifest field IDs should be ASCII stable identifiers;
- payload values preserve exact normalized/semantic representation defined by their field profile;
- any Unicode normalization belongs to a versioned field-specific normalization profile;
- test Bengali strings and non-BMP code points across Python and TypeScript.

### 4.3 Digest composition

Use a root manifest with references to immutable content digests:
- manifest root digest;
- per-capability record digest;
- input schema digest;
- output schema digest;
- adapter digest;
- profile digests.

The root digest must include each referenced digest, so any schema/adapter/profile change changes the root identity.

Do not hash runtime readiness or queue state into the immutable manifest. Those belong in admission receipts.

---

## 5. Schema/source parity checks

Each capability needs source-to-schema assertions.

### 5.1 Registration parity

- every registered 58 domain capability has exactly one CCM record;
- no duplicate capability ID;
- each record's subject matches the source engine;
- each adapter ID resolves to one registered callable;
- each declared dependency profile matches the handler's actual import path;
- no manifest record references an unregistered handler;
- all shared helper wrappers point to the same shared implementation where intended (no duplicate copied algorithm).

### 5.2 Input parity

- required fields in CCM match declaration/handler;
- optional/default fields match handler defaults;
- nullability matches actual behavior;
- all accepted types are explicit;
- unknown-field policy is explicit;
- every source bound has a matching schema/runtime rule;
- every schema bound has source or approved design rationale;
- cross-field rules have stable rule IDs;
- field aliases have compatibility lifecycle.

### 5.3 Output parity

- every success return branch is represented;
- every failure branch maps to stable error code;
- optional/null fields match actual behavior;
- solver/operation-dependent variants use discriminated unions;
- nested item types are complete;
- output byte/item bounds exist;
- no handler emits undeclared keys;
- all output adapters preserve exactness and provenance.

### 5.4 Routing/validation parity

- QuestionRouter uses generated allowed capability contracts;
- TaskPlanner resolves exact CCM entry and version;
- GlobalCore revalidates subject capability payload;
- EngineRegistry revalidates shared global tools;
- EngineOutputValidator uses generated output schema/profile dispatch;
- explicit subject policy checks CCM ownership;
- no capability is selectable when its admission state is disabled;
- no capability is released based on `ok: true` alone.

---

## 6. Python dependency lock strategy

### 6.1 Current state

Main source:
- `.python-version = 3.12`;
- Render blueprint requests Python 3.12.0;
- root requirements.txt uses lower-bound ranges (FastAPI >=0.115, Pydantic >=2.9, etc.);
- no exact dependency lock was found;
- core CI runs Python 3.12;
- optional adapter audit currently runs Python 3.13.

This is not a reproducible target dependency set.

### 6.2 Proposed pip-tools approach

Use pip-tools as a development/build-time dependency compiler. It is not installed as an application runtime dependency.

Proposed source/lock layout:
- `requirements.in`: human-maintained base dependency constraints;
- `requirements.txt`: generated exact-pinned base lock with hashes (the filename Vercel expects);
- `requirements-optional/science-core.in`;
- `requirements-optional/science-core.txt`: generated exact lock including base dependencies;
- `requirements-optional/chemistry.in`;
- `requirements-optional/chemistry.txt`;
- equivalent per optional group only when a worker/service actually needs that group;
- a separately pinned tools lock for pip-tools/generator tools if needed.

Compile in the target Python 3.12 environment. Use `pip-compile --generate-hashes` and keep the compiler version pinned. pip-tools recommends compiling from the same environment/Python version used for resolution and supports hash generation.

Reference: https://pip-tools.readthedocs.io/en/stable/

### 6.3 Installation

For Render:
- install exact `requirements.txt`;
- optionally enforce hashes with `pip install --require-hashes -r requirements.txt`.

For Vercel:
- `requirements.txt` remains the exact pinned generated file expected by the Python builder;
- confirm the actual builder honors the chosen file and Python 3.12 version;
- exact pins prevent version drift even if the builder does not enable pip hash-checking mode;
- verify build logs report the expected package versions.

For CI:
- install the same exact base lock as production;
- run `pip check`;
- record `pip freeze`/lock digest as an artifact;
- use separate optional lock per isolated adapter job;
- do not install chemistry, OCR, vision, NLP or astronomy dependencies into the API job unless the API actually executes them.

### 6.4 Python 3.12 parity

Required:
- core CI Python 3.12;
- API target Python 3.12;
- Render Python 3.12;
- Vercel Python 3.12;
- optional native adapter smoke tests also run on Python 3.12 target;
- Python 3.13 can remain a separate forward-compatibility job, not the production readiness signal.

Do not independently pin a transitive Starlette version outside FastAPI's supported range. Lock and test the resolved FastAPI/Pydantic/Starlette set together.

### 6.5 Lock update policy

A dependency update PR must include:
- source constraint change;
- regenerated exact lock;
- lock diff;
- Python version and OS target;
- pip check;
- FastAPI/Starlette parser/body-limit tests;
- pilot schema tests;
- optional adapter import/readiness tests for affected groups;
- no unrelated package upgrades.

No lockfile should be generated from the docs branch without explicit implementation authorization.

---

## 7. Proposed CI jobs

Required PR checks:
1. CCM root/record schema validation.
2. Adapter registry completeness.
3. 58-ID source/manifest parity.
4. Input/output schema parity fixtures.
5. JSON Schema 2020-12 validation.
6. Pydantic strict model validation.
7. RFC 8785 golden vector parity in Python and TypeScript.
8. route/validator generated-map parity.
9. Python 3.12 locked dependency installation.
10. stale generated artifact check.

Manual/release checks:
- target Vercel/Render build parity;
- schema shadow mode;
- pilot route reachability;
- oracle evidence;
- CPU/RSS/latency/cancellation;
- owner approval.

---

## 8. Migration from current metadata

Do not delete current lists immediately.

1. Create report-only CCM from current declarations and handler mappings.
2. Compare against CapabilitySpec, EngineRegistry, QuestionRouter and EngineOutputValidator.
3. Resolve all field/default/union mismatches.
4. Generate pilot schemas only.
5. Run shadow validation with existing runtime behavior unchanged.
6. Add GlobalCore/EngineRegistry authoritative schema checks.
7. Generate all 58 records.
8. Switch router/planner/validator to generated metadata.
9. Remove duplicate lists after parity and rollback window.
10. Update dependency lock separately from schema rollout.

Keep 58 schema status, oracle status, resource status and route status independent.

---

## 9. Open decisions

- D68: use JSON CCM as canonical source rather than Pydantic classes as source.
- D69: build-time Pydantic model generation vs runtime dynamic create_model cache.
- D70: use pip-tools for exact base/optional locks.
- D71: whether root requirements.txt becomes generated lock from requirements.in.
- D72: exact JCS Python/TypeScript implementation libraries (must pass golden vectors).
- D73: where generated files live and whether they are committed.
- D74: whether CCM source and generated schemas are reviewed together in one PR.
- D75: exact optional group lock strategy for worker-only dependencies.

---

## 10. Exit state

| Area | Status |
|---|---|
| Canonical CCM artifact layout | PROPOSED |
| Single source of truth | PROPOSED |
| Static adapter registry | REQUIRED DESIGN |
| Pydantic generation | PROPOSED |
| JSON Schema projection | PROPOSED |
| JCS digest | PROPOSED; vectors specified |
| Source/schema parity CI | SPECIFIED |
| Python lock strategy | PROPOSED |
| Exact versions selected | NO |
| Lockfiles generated | NO |
| CCM artifacts created | NO |
| Tests run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. Artifact, generation, parity and lock strategy are documented; no code or dependency files changed.

---

## References

1. pip-tools documentation: https://pip-tools.readthedocs.io/en/stable/
2. pip-compile reference: https://pip-tools.readthedocs.io/en/stable/reference/pip-compile/
3. Pydantic dynamic models: https://docs.pydantic.dev/latest/examples/dynamic_models/
4. Pydantic strict mode: https://docs.pydantic.dev/2.9/concepts/strict_mode/
5. RFC 8785 JCS: https://www.rfc-editor.org/rfc/rfc8785.html
6. JSON Schema 2020-12: https://json-schema.org/draft/2020-12/json-schema-core
7. MindLoom main source commit `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
