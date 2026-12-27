# D-03 Canonical Capability ID Grammar Conflict Audit and Resolution Gate — Batch 301

**Document ID:** MINDLOOM-ARCH-306  
**Research batch:** 301  
**Status:** IN_RESEARCH / DRAFT — source-document contradiction identified; no owner decision or implementation  
**Parent:** Documents 226, 238, 266, 304 and 305

---

## 1. Executive finding

A material contradiction exists in the current D-03 recommended default. The canonical owner decision record (Document 238), the final decision pack (Document 266) and the supplementary impact brief (Document 305) state one literal ID form, while the canonical identity specification (Document 226) illustrates a different literal form.

This must be resolved before D-03 is approved or any canonical IDs are generated. It is not safe to assume that the two strings are equivalent.

## 2. Exact conflicting evidence

### Document 238 — canonical owner decision register
D-03 default is written as:
- subject: subject:<subject_id>:<capability_id>
- shared: shared:shared:<capability_id>

The note says final syntax must be consistent with Document 226.

### Document 266 — final decision pack
Repeats the same D-03 default:
- subject: subject:<subject_id>:<capability_id>
- shared: shared:shared:<capability_id>

It explicitly says final grammar follows Document 226.

### Document 305 — supplementary decision impact brief
Repeats the same D-03 default and refers to Document 226 as the source of truth.

### Document 226 — canonical capability identity specification
Its concrete CapabilityRef examples are:
- subject: physics:linear_kinematics
- shared: shared:safe_arithmetic

Its rules state canonical IDs are lowercase and scope-qualified. It does not use the additional literal subject: or shared: prefix shown in Documents 238/266/305.

## 3. Why the difference matters

These are not interchangeable string formats:

| Form | Example | Parsing consequence |
|---|---|---|
| Document 226 subject example | physics:linear_kinematics | first segment is subject ID |
| Documents 238/266/305 subject default | subject:physics:linear_kinematics | first segment is a scope marker; subject is second segment |
| Document 226 shared example | shared:safe_arithmetic | two segments |
| Documents 238/266/305 shared default | shared:shared:safe_arithmetic | three segments |

Choosing the wrong grammar would affect:
- canonical CapabilityRef serialization;
- Python catalog/registry keys;
- router and validator projections;
- API request/response payloads;
- persisted lesson/execution records;
- TypeScript types and client comparisons;
- alias migrations and backwards compatibility;
- stable semantic IDs and JCS digest vectors;
- parser record identity and parity reports.

A parser cannot normalize this contradiction away because it is a product-level identity decision, not a whitespace or casing issue.

## 4. Current evidence boundary

Document 226 is the detailed canonical identity specification and includes concrete subject/shared examples. Documents 238 and 266 are the canonical owner decision and decision-pack documents. Document 305 is supplementary decision support.

The evidence supports the conclusion that the written documents disagree. It does not authorize the researcher to amend the owner default or choose a final ID grammar on the owner's behalf.

## 5. Technical options for owner consideration

### Option A — Use Document 226's two-segment canonical IDs
- Subject: <subject_id>:<capability_id>
- Shared: shared:<capability_id>
- Keep scope, subject_id and capability_id as explicit structured fields in CapabilityRef.

Advantages:
- matches the existing detailed identity examples;
- avoids redundant scope token in the canonical string;
- shorter and unambiguous when parsed with the structured scope fields.

Risks:
- a consumer parsing only the string must know that the first segment is a subject ID except for the reserved shared namespace;
- subject registry must prohibit a subject named shared.

### Option B — Use explicit three-segment scope-prefixed IDs
- Subject: subject:<subject_id>:<capability_id>
- Shared: shared:shared:<capability_id> (or revise this to a consistent shared:<capability_id> form).

Advantages:
- explicit scope token for subject IDs;
- easier generic parsing if every scope is represented uniformly.

Risks:
- the shared form as currently written is redundant and awkward;
- conflicts with Document 226's concrete examples;
- requires updating the detailed identity specification and every dependent example.

### Option C — Use a structured tuple as identity and treat canonical_id as a serialization
- Identity tuple: (scope, subject_id|null, capability_id).
- Canonical string is generated from one explicitly approved serialization grammar.
- Structured fields remain authoritative; string is a deterministic external representation.

Advantages:
- separates semantic identity from textual syntax;
- can make parsing/validation unambiguous and future-proof.

Risks:
- still requires owner approval of the string serialization;
- all consumers must avoid reconstructing IDs independently.

## 6. Recommended resolution process

1. Owner confirms whether Option A, B or C is preferred, or writes another exact grammar.
2. Amend Document 238's D-03 default and note to match the approved grammar.
3. Amend Document 226's examples/rules if the owner selects a different grammar.
4. Amend Document 266 and Document 305 summaries to match the canonical decision record.
5. Add exact positive/negative grammar vectors for subject IDs, shared IDs, aliases, malformed segment counts, reserved words, case, Unicode and duplicate identities.
6. Update the canonical ID schema and JCS golden vectors only after approval.
7. Record D-03 as APPROVED or REVISED with rationale and timestamp; do not infer approval from this research note.

## 7. Proposed grammar test vectors — design only

The following are examples for future validation, not approved IDs:

| Case | Candidate string | Expected test question |
|---|---|---|
| Subject | physics:linear_kinematics | Does approved grammar accept this? |
| Shared | shared:safe_arithmetic | Does approved grammar accept this? |
| Extra scope segment | subject:physics:linear_kinematics | Is this intentionally supported or rejected? |
| Redundant shared scope | shared:shared:safe_arithmetic | Is this intentionally supported or rejected? |
| Empty segment | physics: | Must reject |
| Uppercase segment | Physics:linear_kinematics | Must reject or normalize under explicit policy |
| Extra segment | physics:math:linear_kinematics | Must reject unless hierarchical subject namespaces are approved |
| Reserved shared subject | shared:some_capability | Must be disambiguated by structured scope, not string guesswork |

No code or tests were created from these vectors.

## 8. Required downstream updates after owner choice

| Artifact | Required update |
|---|---|
| Document 238 | Canonical D-03 decision record |
| Document 226 | Canonical CapabilityRef grammar/examples |
| Document 266 | Final decision pack and dependency map |
| Document 305 | Decision impact brief |
| Master plan / README | Cross-reference and approval state |
| Future PR0 schema | Canonical ID grammar field/constraints |
| Future PR0 parser | Semantic record key and validation vectors |
| Future PR1+ contracts | Python/API/TypeScript/persistence compatibility |

## 9. Current status

- D-03: PENDING — explicit grammar conflict identified.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No canonical ID was generated, migrated or rewritten.
- No owner decision document was changed.

## 10. Next batch

**Batch 302 — D-01 Canonical Capability Contract Source Audit: CapabilitySpec and Pydantic Model Coverage.**

- Reconcile the D-01 recommendation against actual CapabilitySpec fields and the 58 capability declarations.
- Identify which input/output models exist, are referenced, or are absent based on source evidence.
- Separate model presence from strictness, schema validity and runtime validation.
- Define an evidence checklist for choosing CapabilitySpec plus Pydantic v2 versus an alternative schema source.
- Documentation-only; no models, schemas, code, tests or dependencies created.
