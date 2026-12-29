# PR0 Owner Decision Register Reconciliation and Architecture Approval Readiness Audit — Batch 376

**Document ID:** MINDLOOM-ARCH-381  
**Research batch:** 376  
**Status:** IN_RESEARCH / DRAFT — decision/scope reconciliation only; no owner decision recorded  
**Pinned application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 226, 238, 266, 306, 319, 320, 327 and 380

---

## 1. Executive result

The canonical owner record and final decision pack were re-fetched and reconciled against the later PR0 handoff documents.

**All D-01–D-14 remain PENDING. Architecture remains NOT FROZEN. PR0 implementation remains NOT AUTHORIZED.** No owner approval is inferred from the ongoing instruction to continue research or update documentation.

Two material issues must be resolved before an implementation request:

1. **D-03 has an unresolved canonical-ID grammar contradiction.** Document 226 gives subject IDs such as physics:linear_kinematics and shared IDs such as shared:safe_arithmetic. Documents 238/266/305 recommend subject:physics:linear_kinematics and shared:shared:safe_arithmetic. Document 306 records the conflict and offers Options A/B/C; no option is approved.
2. **PR0 scope has expanded in later research documents.** Documents 238/266 define the first implementation package as a report-only Capability Coverage Manifest (CCM) generator and import/determinism tests. Documents 360–380 define a much broader parent supervisor, source materializer, OCI sandbox, runtime test probe, telemetry and artifact-publication system. The later work is valuable research, but it is not automatically included in the original PR0 authorization boundary.

Recommended resolution: preserve PR0-CCM as the original report-only package, and treat the sandbox/runtime verification infrastructure as a separate PR0-Verification workstream requiring its own explicit scope and implementation authorization. This is a recommendation for owner review, not an approved scope change.

## 2. Canonical approval evidence

| Artifact | Verified source | Current status / implication |
|---|---|---|
| Document 238 — Owner Architecture Approval Record | Blob SHA e8a35e49d93acfe0df0ff4a887bf870079ff1929 | Canonical owner record; all 14 rows PENDING; approver/date/freeze commit absent |
| Document 266 — Final Decision Pack | Blob SHA b75d24a1e86d6e590295058adab5ff06c95e56a1 | READY FOR OWNER DECISION, NOT APPROVED / NOT FROZEN |
| Document 226 — Canonical Capability Identity and Routeability Remediation | Blob SHA 84963b0c1c8c2b231d601fb41c63a690e150b710 | Detailed identity and CCM remediation specification; contains two-segment canonical-ID examples |
| Document 306 — D-03 ID Grammar Conflict Audit | Blob SHA 1eaef334bff7d6c512f4089228fb8b036b4afcb9 | Explicitly records unresolved A/B/C grammar options |
| Document 319 — D-14 Approval Boundary Audit | Blob SHA 817d5a57c9bff83d04a9eeaeb68aaa2124d5d549 | Research, architecture, implementation, CI, PR, merge, deploy, DB and secrets approvals are non-transitive |
| Document 320 — PR0 Handoff Checklist | Blob SHA 291acf83bc5bef9861f36f0563e7c42e92d0d000 | Static-only first slice; owner decisions and exact scope must be reconciled first |
| Document 327 — Source Manifest Handoff and Decision Dependency Map | Blob SHA f364ac61aa6e3b632eaf2c34245606a18a8a7383 | Defines decisions that may be deferred only under explicit raw, local-only PR0 authorization |
| Document 380 — PR0 Final Evidence and Go/No-Go Handoff | Blob SHA cbd487c402eb5ed475649893effa2fd998626e43 | Consolidates runtime-probe gates; no implementation/runtime authorization |

The canonical approval record is Document 238. Supporting decision packs and audit documents do not replace it and must not independently change owner statuses.

## 3. D-01–D-14 reconciliation matrix

The table below distinguishes whether a decision is necessary to report raw source facts from whether it is necessary to make a canonical product/contract decision.

| ID | Recommended default in Document 238/266 | Needed for raw static inventory? | May be deferred in a strictly local raw inventory? | Must be approved before |
|---|---|---|---|---|
| D-01 | CapabilitySpec plus referenced Pydantic v2 input/output models as canonical contract | No, if only current declarations/fields are reported | Yes; report missing schemas and observed fields only | Creating typed contract models or canonical CCM schema projections |
| D-02 | knowledge_search canonical; domain_query compatibility alias | No; preserve both raw declarations | Yes; do not merge names or claim behavior aliasing | Canonical retrieval routing, alias migration and behavior changes |
| D-03 | subject:<subject_id>:<capability_id> and shared:shared:<capability_id> | No, if records use source-bound raw IDs | Only with explicit raw-identity treatment; canonical IDs stay unresolved | Generating canonical IDs, persistence keys, API/TypeScript identity |
| D-04 | Versioned exact SubjectRegistry; exact aliases only | No, for literal source extraction | Yes; preserve exact observed strings without normalization | Changing cross-layer subject resolution/aliases |
| D-05 | JSON Schema Draft 2020-12 and OpenAPI 3.1.2 | No, for parser/report-internal schema | Yes; keep report schema separate from HTTP API schemas | Generating/altering capability or HTTP API schemas |
| D-06 | RFC 8785 JCS followed by SHA-256 | No, for raw source blob SHA-256 | Only with noncanonical diagnostic JSON/hash explicitly labelled; no canonical digest claim | Canonical CCM/report digest and cross-language integrity |
| D-07 | Raw body byte cap, duplicate-key/non-finite rejection and strict bounded parsing | No | Yes; do not touch API ingress | API request-boundary changes |
| D-08 | Explicit subject constrains owner; preserve valid same-subject grounded capability | No | Yes; record current behavior and discrepancy only | Router/planner/API route behavior changes |
| D-09 | Per-capability LLM_SELECTABLE / STRUCTURED_INPUT_ONLY / INTERNAL_ONLY / BLOCKED | No, for raw declarations | Yes; inventory existing routing state without promoting capabilities | Final routing dispositions and learner-facing activation |
| D-10 | Contract-generated validator policy, fail closed | No, for extracting current lists | Yes; report existing router/validator lists and parity only | Generated validator/runtime enforcement |
| D-11 | Dependency readiness plus measured/enforced resource budget | No, for a parser that never loads/executes engines | Yes; parser's own resource limits still mandatory | Engine execution/admission changes |
| D-12 | Physics linear_kinematics, then ICT base_conversion pilots | No | Yes; do not activate pilots or claim oracle readiness | Pilot implementation/activation |
| D-13 | Report-only → shadow schema → shadow routing → canary → parity → retire | No, for local report generation | Yes; no workflow, shadow or production rollout | CI integration and learner-facing rollout |
| D-14 | Separate explicit approval for architecture, implementation, merge and deployment | Yes, as a governance boundary | No | Every implementation, CI/security change, PR creation, merge, DB migration and deployment |

### 3.1 Interpretation

A decision being deferrable for raw source inventory does not mean:
- the recommended default is approved;
- the unresolved product choice may be guessed;
- the report may emit canonical IDs or policy claims;
- the architecture is frozen;
- implementation is automatically authorized.

A deferred decision must remain visibly unresolved in every dependent report and handoff.

D-14 is not deferrable. Any implementation action still requires a separate explicit implementation authorization tied to exact repository, commit, branch, path scope, commands, tests and permitted side effects.

## 4. D-03 canonical identity contradiction

### 4.1 Exact source evidence

Document 226 gives these CapabilityRef examples:

| Scope | canonical_id example | Structured fields |
|---|---|---|
| Subject | physics:linear_kinematics | scope=subject, subject_id=physics, capability_id=linear_kinematics |
| Shared | shared:safe_arithmetic | scope=shared, subject_id=null, capability_id=safe_arithmetic |

Document 238 and Document 266 give these recommended strings:

| Scope | recommended string |
|---|---|
| Subject | subject:physics:linear_kinematics |
| Shared | shared:shared:safe_arithmetic |

Document 306 records that these strings are not interchangeable. It presents:
- Option A: use Document 226's two-segment IDs;
- Option B: use explicit three-segment scope-prefixed IDs;
- Option C: use the structured tuple (scope, subject_id|null, capability_id) as semantic identity and define canonical_id as an approved serialization.

No option is selected here.

### 4.2 Additional precision

Document 231's report schema already stores scope, subject_id, capability_id and canonical_id_candidate as separate fields. That structure supports a raw inventory without guessing the final canonical string.

For the static inventory:
- record exact source declaration ID;
- record subject/shared scope separately;
- record subject_id and bare capability_id separately;
- retain source file/symbol/span and raw source digest;
- set canonical_id_candidate to unresolved while D-03 is pending;
- do not rewrite current source identifiers or generate persistence keys.

### 4.3 Required owner resolution

The owner must select Option A, B, C or an exact alternative. Then:
1. update Document 238's D-03 row;
2. update Document 226's canonical grammar if required;
3. align Documents 266 and 305;
4. define reserved subject namespace and collision rules;
5. define exact parser vectors for valid/invalid segment counts, reserved values, aliases, case and Unicode;
6. update schema/digest golden vectors only after approval.

Until then D-03 remains PENDING.

## 5. PR0 scope reconciliation

### 5.1 Original PR0 scope

Documents 238 and 266 describe the first implementation package as:
- report-only Capability Coverage Manifest generator;
- static declaration/inventory extraction;
- import guard and determinism/safety tests;
- offline/local or CI validation only after its scope is authorized;
- no learner-facing runtime behavior changes.

Document 226's Stage 0 likewise specifies report-only source inventory and explicitly says no runtime behavior changes.

Document 327 later clarifies that a strictly static, local-only raw inventory may defer selected product decisions if the owner explicitly accepts the deferral and the output remains raw/unresolved where required.

### 5.2 Later PR0 runtime-verification scope

Documents 360–380 introduce a broader operational system:
- source snapshot materializer;
- parent supervisor and credential separation;
- OCI runtime/sandbox policy;
- host capability preflight;
- seccomp, namespaces, cgroups and network denial;
- Python/OS telemetry;
- child test discovery/execution;
- TestResult event collection;
- failure/flaky attribution;
- cleanup and artifact publication;
- repeated-run reproducibility.

These are important security and verification controls, but they are not listed as the original PR0 implementation package in Documents 238/266. Document 380's expanded handoff is a proposal, not an owner-approved scope amendment.

### 5.3 Recommended package split

| Workstream | Scope | Relationship to original PR0 | Approval |
|---|---|---|---|
| PR0-CCM | Read-only CCM source inventory, static extraction, import guard, deterministic report and parser tests | Original PR0 intent | Separate exact implementation approval; architecture decision prerequisites/deferrals must be recorded |
| PR0-VERIFY | Parent source materializer, OCI sandbox, supervisor, runtime test probe, telemetry, result collector and artifact lifecycle | Additional verification infrastructure; not silently folded into PR0-CCM | Separate scope and implementation approval |
| PR1+ | Typed capability contracts, canonical runtime IDs, API/route/validator changes and staged activation | Product/runtime implementation after architecture decisions | Separate package approval |

This split prevents a report-only source inventory from being coupled to a complex sandbox implementation and prevents the sandbox work from silently expanding the original first implementation package.

The workstreams may share evidence schemas and source manifests, but neither inherits authorization from the other.

## 6. What may be reported before D-01–D-14 are approved

A strictly static raw inventory may report:
- source file/blob/span;
- literal subject IDs and aliases;
- raw CapabilitySpec fields and required_fields;
- handler symbol spelling and binding evidence;
- current router and validator declarations;
- current test references;
- exact source counts and discrepancies;
- unresolved schema, identity, routeability, assurance and resource states.

It must not:
- invent missing Pydantic models or JSON Schemas;
- normalize conflicting IDs into a guessed canonical form;
- collapse domain_query and knowledge_search into one behavior without approval;
- mark all declarations LLM-selectable;
- mark declarations production-ready from registration/test names;
- calculate a canonical cross-language digest while D-06 is unresolved;
- change API ingress, routing, validation, persistence or frontend behavior;
- execute handlers or instantiate engines merely to build the raw report.

## 7. Approval readiness checklist

| Check | Current result |
|---|---|
| Canonical owner record exists | YES — Document 238 |
| D-01–D-14 statuses explicitly recorded | YES — all PENDING |
| D-03 contradiction documented | YES — Document 306 |
| D-03 owner choice recorded | NO |
| Original PR0 scope described | YES — Documents 238/266/226 |
| Expanded sandbox scope described | YES — Documents 365–380 |
| Original vs expanded PR0 scope reconciled | THIS BATCH RECOMMENDS SPLIT; owner confirmation pending |
| D-01/D-02/D-04/D-05/D-06 deferral treatment for raw inventory specified | YES — Document 327 and this batch |
| D-14 non-transitive approval boundary documented | YES — Document 319 |
| Owner architecture approval recorded | NO |
| Architecture freeze commit recorded | NO |
| PR0-CCM implementation authorization recorded | NO |
| PR0-VERIFY implementation authorization recorded | NO |
| Runtime test execution authorization recorded | NO |
| Merge/deployment authorization recorded | NO |

## 8. Current status

- D-01–D-14: **PENDING**.
- D-03 grammar: **UNRESOLVED CONFLICT**.
- Architecture: **NOT FROZEN / NOT APPROVED**.
- PR0-CCM implementation: **NOT AUTHORIZED**.
- PR0-VERIFY implementation: **NOT AUTHORIZED**.
- Runtime test execution: **NOT AUTHORIZED**.
- Merge/deployment: **NOT AUTHORIZED**.

No owner decision, approval record, source file, schema, test, dependency, workflow, database, migration, merge or deployment was changed.

## 9. Next batch

**Batch 377 — D-03 Capability Identity Grammar: Cross-Layer Compatibility, Collision and Migration Proofs.**

- Compare Options A/B/C against Python catalog/registry, router/validator, API request/response, persistence, TypeScript and report schemas.
- Build positive/negative grammar vectors for subject, shared, aliases, reserved names, malformed segments and Unicode/case boundaries.
- Assess backwards compatibility for existing raw IDs and legacy retrieval aliases without choosing a canonical grammar.
- Define migration and rollback evidence required after an owner decision.
- Keep D-03 PENDING; documentation-only, no ID migration or implementation.
