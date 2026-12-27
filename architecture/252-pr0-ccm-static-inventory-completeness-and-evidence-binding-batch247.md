# PR0 Report-Only CCM Static Inventory Completeness and Evidence-Binding Audit — Batch 247

**Document ID:** MINDLOOM-ARCH-252  
**Research batch:** 247  
**Status:** IN_RESEARCH / DRAFT — acceptance design only; no generator/report/test executed  
**Parent:** Document 251 (contradiction register), Document 238 (owner approval record)  
**Source baseline last recorded:** `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`  
**Documentation branch:** `docs/mindloom-architecture-plan`

---

## 1. Executive result

The PR0 report-only Capability Coverage Manifest (CCM) has a statically reconciled source shape. The report must preserve separate count semantics and must never convert declarations, test references or structural validator checks into correctness/production claims.

### Exact expected inventory

| Record class | Expected count | Meaning |
|---|---:|---|
| Canonical subject manifests | 25 | GlobalCore subject factories |
| GlobalCore explicit aliases | 19 | Exact alias map |
| Inherited retrieval registrations | 50 | domain_query + knowledge_search for each subject |
| Subject-specific capability declarations | 58 | 27 direct + 31 discipline-shared |
| Raw subject-scoped registration rows | 108 | 50 inherited + 58 local |
| Global shared callable registrations | 3 | safe_arithmetic, symbolic_math, graph_engine |
| **Total raw registration rows** | **111** | 108 subject-scoped + 3 global shared |
| Candidate normalized behavior identities | 86 | Only if D-02 alias decision is approved |
| Direct test case definitions | 55 | Unique subject:capability pairs; not pass evidence |
| Missing direct test references | 3 | Chemistry molecule/equilibrium; Statistics one-sample t |
| Router domain_query entries | 25 | One per canonical subject |
| Router knowledge_search entries | 22 | Mathematics, Physics and Chemistry omitted |
| Router custom subject capability pairs | 22 | 21 unique IDs because Bangla/English share text_profile |
| **Total router capability entries** | **69** | 25 + 22 + 22 |
| Router allowed subject values | 28 | 25 canonical + math + science + general |
| Validator subject allowlist entries | 19 | domain_query + 18 subject IDs |
| Separate shared validator branches | 3 | safe_arithmetic, symbolic_math, graph_engine |

The 86 behavior count is a proposed normalized view only. Current code exposes 111 raw registration IDs; no normalization is authorized until D-02 is explicitly approved.

## 2. Evidence sources and exact source semantics

### 2.1 Subject manifests and registration rows

- `src/engines/global_core.py` defines 25 canonical subject factories and 19 exact aliases.
- `SourceGroundedSubjectEngine` contributes two declarations to each subject: `domain_query` and `knowledge_search`. These are two registration rows but currently point to the same `_search_knowledge` handler.
- The 25 subject engines add 58 local subject-specific declarations: 27 direct handler declarations plus 31 registrations from the shared cross-discipline registration function.
- The subject-scoped raw total is therefore 50 inherited + 58 local = 108.
- `EngineRegistry.build_default_registry()` contributes three global shared callables, once each.
- Total raw rows are 108 + 3 = 111.

**Counting rule:** do not count the three shared global tools once per subject catalogue. The report generator must enumerate subject rows with `include_shared=False` and add one separate global shared registry snapshot.

### 2.2 Alias records

The 19 alias keys in `GlobalCore._ALIASES` are:

| Alias | Canonical subject |
|---|---|
| math | mathematics |
| geo | geography |
| environment | geography |
| computer/ict | ict |
| song | music |
| songs | music |
| business | business_management |
| management | business_management |
| accounting | accounting_finance |
| finance | accounting_finance |
| sociology | sociology_anthropology |
| anthropology | sociology_anthropology |
| politics | political_science |
| philosophy | philosophy_ethics |
| ethics | philosophy_ethics |
| health | health_sports_science |
| sports science | health_sports_science |
| arts | arts_design |
| design | arts_design |

Only `math` appears as a noncanonical alias in QuestionRouter's `_ALLOWED_SUBJECTS`. Therefore 18 aliases are not accepted by the current router subject allowlist. Do not claim GlobalCore alias support means every HTTP/router boundary accepts those aliases.

### 2.3 Router records

The router snapshot contains:
- 25 `domain_query` entries;
- 22 `knowledge_search` entries;
- 22 custom subject/capability pairs.

The 22 custom pairs are:
- mathematics: linear_equation;
- physics: projectile_motion, linear_kinematics, work_and_energy;
- chemistry: molecule_analysis, reaction_balance, chemical_equilibrium;
- biology: dna_sequence_analysis;
- geography: great_circle_distance, spherical_polygon_area;
- ict: base_conversion, truth_table, boolean_expression_truth_table;
- economics: market_equilibrium, price_elasticity;
- statistics: descriptive_statistics, one_sample_t_test;
- electronics: ohms_law;
- astronomy: kepler_orbital_period;
- english: text_profile;
- bangla: text_profile;
- music: midi_pitch_frequency.

The 36 remaining subject-specific declarations are not explicit custom router choices. This is not automatically a defect for every capability: Document 207 classifies structured-input-only, internal-only and blocked capabilities. The report must compare route presence against the approved disposition, not assume all 58 should be LLM-selectable.

### 2.4 Validator records

The validator snapshot has 19 allowlist names:
- domain_query;
- dna_sequence_analysis;
- great_circle_distance;
- spherical_polygon_area;
- molecule_analysis;
- reaction_balance;
- chemical_equilibrium;
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- linear_equation;
- base_conversion;
- truth_table;
- boolean_expression_truth_table;
- descriptive_statistics;
- frequency_table;
- pearson_correlation;
- market_equilibrium;
- price_elasticity.

There are three separate shared branches for safe_arithmetic, symbolic_math and graph_engine. These are not part of the 19 subject allowlist records.

The report must separately identify:
- six router-exposed subject/capability pairs with no validator allowlist policy;
- two validator-only IDs not present in router custom contracts;
- knowledge_search absent from validator;
- all 31 discipline-shared handlers absent from router contracts and validator allowlist.

## 3. Report record model

The report-only artifact should contain the following top-level record groups. This is a proposed output contract, not an implementation schema.

### 3.1 Provenance envelope
- report_schema_version;
- generator_version;
- repository_full_name;
- source_commit;
- source_tree_digest;
- generated_at (excluded from digest);
- source_file_records;
- report_digest (JCS + SHA-256 over canonical payload).

### 3.2 SubjectRecord (25)
Fields:
- canonical_subject_id;
- source_module_path;
- source_file_sha256;
- factory/module binding;
- manifest_result_status;
- engine_version;
- declaration_count;
- raw registration IDs;
- runtime_cache_before/after;
- import/side-effect evidence state.

A SubjectRecord is not a subject-quality or curriculum-completeness claim.

### 3.3 AliasRecord (19)
Fields:
- alias;
- canonical_subject_id;
- source file and line range;
- accepted_by_global_core;
- accepted_by_question_router;
- accepted_by_api_request_schema;
- normalization collision check.

### 3.4 RegistrationRecord (111)
Fields:
- raw_registration_id;
- scope: subject | global_shared;
- subject_id where applicable;
- capability_id;
- handler binding metadata;
- registration origin: inherited | direct | discipline_shared | global_shared;
- source path/SHA/line range;
- required field names;
- version/state/description;
- alias_of only if owner-approved;
- schema state;
- resource state;
- verification state.

Do not synthesize missing input types, output fields, units, resource budgets or oracle receipts.

### 3.5 RouterPolicyRecord (69)
Fields:
- subject_id;
- capability_id;
- policy kind: domain_query | knowledge_search | custom;
- required/optional field names;
- source line range;
- grounded value policy;
- matching registration ID;
- disposition from Document 207;
- mismatch status.

### 3.6 AllowedSubjectRecord (28)
Fields:
- exact value;
- canonical subject or global subject;
- alias classification;
- accepted at router boundary;
- accepted at API boundary;
- source line range.

### 3.7 ValidatorPolicyRecord (19 + 3 shared branches)
Fields:
- capability identity;
- allowlist or shared branch;
- structural policy;
- semantic recomputation policy;
- release decision;
- display_allowed behavior;
- independent_oracle status;
- matching router policy;
- missing/extra parity finding.

### 3.8 TestReferenceRecord (55)
Fields:
- subject_id;
- capability_id;
- test path/SHA/line range;
- test method name;
- test kind: direct_execution;
- test_defined=true;
- test_executed status: unknown unless exact-commit CI evidence is attached;
- oracle_kind/status: unknown unless independent oracle evidence exists.

The three missing test declarations must be emitted as explicit findings, not invented test references.

### 3.9 Findings and owner decision state
Each finding has:
- stable finding_id;
- severity;
- source records;
- description;
- evidence status;
- affected decision D-xx;
- affected PR package;
- owner status (pending/approved/revised);
- implementation status (not_authorized/not_started);
- resolution evidence reference.

## 4. Count assertions and non-double-counting rules

The generator must calculate counts from record arrays. Expected count constants may be used as acceptance assertions but must not be used to synthesize records.

Assertions:
1. subject_records = 25;
2. alias_records = 19;
3. inherited registrations = 50;
4. subject-specific registrations = 58;
5. subject-scoped raw registrations = 108;
6. global shared registrations = 3;
7. raw registration total = 111;
8. direct test references = 55 unique subject:capability pairs;
9. missing direct test findings = 3;
10. router domain_query = 25;
11. router knowledge_search = 22;
12. router custom pairs = 22;
13. router total = 69;
14. router allowed subject values = 28;
15. validator subject allowlist = 19;
16. shared validator branches = 3;
17. GlobalCore aliases absent from router allowed values = 18.

Non-double-counting:
- The 3 global shared callables are counted once, not repeated 25 times.
- `domain_query` and `knowledge_search` remain two raw rows per subject until D-02 is approved; candidate behavior collapse must be reported separately.
- English and Bangla `text_profile` are two subject-qualified pairs but one bare capability name.
- `shared validator branches` are not additional registration rows.
- The 55 test references are definitions, not executed test outcomes.
- A direct test case is not an oracle test unless it independently recomputes/compares expected results.
- A validator branch is not independent correctness evidence unless the oracle is independently implemented and versioned.

## 5. Static source extraction versus manifest enumeration

PR0 requires two complementary read-only inventory methods.

### Method A — manifest-only enumeration
Use the existing catalogue/GlobalCore manifest path for the 25 subjects:
- one subject at a time;
- `include_shared=False`;
- assert `declarations_only`;
- assert GlobalCore instance cache remains empty;
- assert no loader/handler is invoked;
- collect actual declared rows and their metadata.

Then enumerate the three global shared callable entries once from EngineRegistry.

This method observes the current runtime declaration API but still constructs subject engine objects. It is acceptable only after the clean-subprocess import/side-effect guard proves that constructors are safe and optional packages are not imported.

### Method B — static AST inventory
Parse source literals for:
- GlobalCore subject factories and aliases;
- direct CapabilitySpec declarations;
- shared discipline registration definitions and subject bindings;
- SourceGroundedSubjectEngine inherited declarations;
- EngineRegistry global shared tools;
- QuestionRouter contract and allowed-subject assignments;
- EngineOutputValidator allowlist and shared branches;
- test case tuples.

Rules:
- never execute a module to evaluate a dynamic declaration;
- accept only literal AST nodes or explicitly allowlisted simple registration patterns;
- preserve file path, SHA and exact line ranges;
- unresolved/dynamic expression becomes a finding, not a skipped row;
- compare AST inventory with manifest-only inventory; mismatches fail report acceptance.

**Why both:** runtime manifests prove what the application declares through its public manifest API; static AST records provide source provenance and prevent a report from hiding dynamic registration. Agreement between them is stronger than either alone.

## 6. Import and side-effect acceptance boundary

The generator must not:
- execute capability handlers;
- invoke optional scientific dependencies;
- call AI/TTS providers;
- access Supabase or any database;
- read provider secrets;
- make network requests;
- create/update/delete project files;
- mutate runtime engine caches;
- write learner/student data.

It may:
- read source files;
- parse AST;
- instantiate manifest-only subject engines only inside the instrumented clean subprocess;
- build the three callable registry metadata entries without invoking their handlers;
- write exactly one report artifact to an approved output location after all checks pass.

The existing import-guard test specification in Document 233 remains the acceptance authority. Source-level lazy imports alone do not prove runtime import safety.

## 7. Digest and evidence binding

- Report payload digest: RFC 8785 JCS then SHA-256.
- Source commit, source-file SHA values, schema version, generator version, policy snapshots, findings and evidence states are digest-bound.
- `generated_at`, local filesystem paths and volatile logs are excluded.
- Current capability catalogue `manifest_hash` remains a legacy per-subject declaration hash using Python json.dumps; do not relabel it as JCS.
- Python and TypeScript/Node must pass the Document 231 golden vectors.
- A digest proves integrity of the serialized payload, not source authenticity, owner approval or test correctness.

CI evidence:
- exact repository/source commit;
- workflow run and attempt;
- job and test command;
- runner/runtime versions;
- exit code and counts;
- artifact digest;
- timestamp.

Missing evidence remains `unknown`. A 55-case source test definition must never be shown as 55 passing tests.

## 8. PR0 acceptance checklist

PR0 is acceptable only when:
- [ ] Owner has explicitly approved all D-01..D-14 recommended defaults or recorded alternatives.
- [ ] Implementation branch is fresh from the refreshed main baseline.
- [ ] 25 manifest records are complete.
- [ ] 19 alias records are complete.
- [ ] 111 raw registration rows are present without duplication.
- [ ] 69 router entries and 28 allowed subject values are parsed from source.
- [ ] 19 validator entries and 3 shared branches are parsed from source.
- [ ] 55 unique direct test references and 3 missing test findings are present.
- [ ] AST inventory and manifest-only inventory agree.
- [ ] Clean-subprocess import guard passes.
- [ ] No handler, DB, network, secret, optional dependency or filesystem write is observed.
- [ ] JCS Python/TypeScript golden vectors pass.
- [ ] Two processes with different PYTHONHASHSEED produce the same digest.
- [ ] Every pass/unknown/unresolved label has exact-commit evidence or explicit status semantics.
- [ ] Report contains no production-ready, oracle-passed or resource-admitted claims without evidence.
- [ ] PR0 modifies no runtime code, API schema, frontend, database, dependency or deployment configuration.
- [ ] PR0 report and CI evidence are presented for a separate implementation review.

Current status: every item above remains unexecuted or unauthorized except static source-count reconciliation.

## 9. Open count risks to retain in report

1. The 86 behavior identity proposal depends on D-02 and must remain pending.
2. 18 of 19 GlobalCore aliases are not in QuestionRouter's allowed-subject set.
3. 36 of 58 subject-specific declarations are not explicit custom router choices; their approved disposition must determine whether this is correct.
4. Six router-exposed pairs are missing validator policy.
5. Two validator IDs are not router-selectable.
6. Three direct declarations lack a direct matrix case.
7. Three inherited retrieval names are missing from router only for Math/Physics/Chemistry; validator omits knowledge_search globally.
8. The impossible Ohm's-law payload contract must appear as a P0 finding.
9. 31 shared discipline tools are declared/callable but not selectable by the current question router.
10. Source code count alone does not prove all 25 engines are deployed to production or all API routes use GlobalCore.

## 10. Next batch

**Batch 248 — PR0 Static Parser Grammar and Source-Provenance Completeness Specification.**

- Define exact AST node patterns for the 25 subject factories, CapabilitySpec declarations, inherited registrations, shared discipline registry, global shared registry, router map, validator set and direct test tuples.
- Define source line-range and SHA capture rules and parser failure taxonomy.
- Specify how dynamic registration expressions become unresolved findings without evaluating them.
- Reconcile parser output against manifest-only inventory, including shared registrations and alias normalization.
- No generator/test implementation until explicit owner approval.

## 11. References

- Document 238 — 14-decision owner approval record; all pending.
- Document 231 — report-only CCM schema and RFC 8785 JCS digest protocol.
- Document 233 — clean-subprocess import guard and determinism test specification.
- Document 234 — exact 25-manifest and cross-layer count reconciliation.
- Document 235 — capability catalogue output shape and verification boundary.
- Document 243 — 58-capability resource-admission matrix.
- Document 251 — architecture contradiction register and freeze readiness.

No report was generated. No tests or import guard were run. No source, test, dependency, CI, API, database, migration, merge or deployment changes were made.
