# D-01 G1 Evidence Receipt Adversarial Mutation Catalogue and Golden-Vector Protocol — Batch 471

**Document ID:** MINDLOOM-ARCH-476  
**Research batch:** 471  
**Status:** IN_RESEARCH / DRAFT — adversarial receipt-validation design; no fixtures, schema or tests created  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 463–475  
**Approval:** G1-A/B/C remain PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 470 defines semantic receipt rules. This batch challenges those rules with one-defect-at-a-time mutations and defines byte-level golden vectors for a deliberately named Python-only canonical receipt profile.

The protocol must prove that:
- a receipt cannot claim a different source tree, branch or approval;
- a receipt cannot hide a failing/skipped/uncollected required case;
- test result counts cannot be forged by inconsistent totals or booleans;
- artifact digests cannot be silently changed;
- duplicate and supersession state cannot be rewritten;
- Unicode, key order and JSON encoding are deterministic;
- a SHA-256 digest is not misrepresented as an authorship signature or JCS proof.

All examples are design vectors only. No JSON fixture files, parser, schema, tests or CI changes were created.

## 2. Canonicalization profile decision

For this G1 Python-only receipt format, define:

**Profile ID:** `G1-PYJSON-CANON-v1`

This is a named deterministic Python JSON serialization profile. It is **not RFC 8785/JCS** and must never be labelled as JCS.

### 2.1 Exact serialization contract

- Python implementation: CPython 3.12.x; exact patch version recorded in receipt.
- Input: one JSON-compatible object with string keys only.
- Duplicate keys: rejected during strict input parsing before object construction.
- Floating-point values: prohibited in receipt payloads; use bounded integers or decimal strings.
- Integers: signed 64-bit range only.
- Booleans: accepted only in boolean schema fields; never accepted as integer counts.
- Strings: valid Unicode scalar values; lone surrogate code points rejected.
- Unicode normalization: none. Exact code points are preserved; visually equivalent strings with different code points intentionally hash differently.
- Serialization call contract:
  `json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)`
- Encoding: strict UTF-8.
- Digest: SHA-256 over exact UTF-8 canonical bytes.
- Trailing newline: not included.
- Object keys: sorted by Python Unicode string ordering.
- Arrays: original order preserved.
- Unknown fields: rejected by schema before digest acceptance.

If a later cross-language receipt consumer requires JCS, that is a separately versioned profile with conformance vectors and implementation review. Do not silently relabel or migrate v1 digests.

## 3. Golden canonicalization vectors

The following vectors are the exact expected output for `G1-PYJSON-CANON-v1`.

| ID | Input object (semantic form) | Canonical UTF-8 JSON | Byte length | SHA-256 |
|---|---|---|---:|---|
| GV-01 | `{"b":2,"a":"x"}` | `{"a":"x","b":2}` | 15 | `768ca668c0f84dd39bf269e25c9a3f0af4812e41026b6fead9a2666078ef16f6` |
| GV-02 | `{"z":false,"a":null,"n":0}` | `{"a":null,"n":0,"z":false}` | 26 | `317b6e0b2b62b47ae934f4bf1e413720fb538483f6465ce213dc71bcd00ff98f` |
| GV-03 | `{"text":"বাংলা","stage":"G1-A"}` | `{"stage":"G1-A","text":"বাংলা"}` | 41 | `4273f54f01491670d5253210e962bd0a874923c2fbefa7118152b2a0bb12a545` |
| GV-04 | `{"items":[1,true,null],"status":"PASS"}` | `{"items":[1,true,null],"status":"PASS"}` | 39 | `412e94cbd141c420c3770a1af1cf3d0104ccea87464b77fd5d1018ad16f1128b` |

The expected hashes above were calculated from the exact serialization options in Section 2.1. A future validator implementation must independently recompute them from literal objects and compare exact bytes, byte length and digest.

### 3.1 Required rejection vectors

| ID | Input | Expected result |
|---|---|---|
| GV-R01 | `{"a":1,"a":2}` | reject duplicate key before canonicalization (RCP002) |
| GV-R02 | object with a non-string key | reject schema/type (RCP001) |
| GV-R03 | `{"count": true}` where count is integer | reject bool-as-int (RCP001/RCP013) |
| GV-R04 | `{"duration": 1.25}` | reject float in receipt profile (RCP001) |
| GV-R05 | `{"value": NaN}` | reject invalid JSON/non-finite number (RCP002) |
| GV-R06 | string containing a lone surrogate | reject invalid Unicode scalar value (RCP001) |
| GV-R07 | unknown field at closed schema boundary | reject additional property (RCP001) |
| GV-R08 | same Bengali text represented by a different Unicode code-point sequence | produce a different digest; do not normalize silently |

## 4. Adversarial receipt mutation catalogue

Each mutation changes one semantic condition. Expected finding codes are from RCP001–RCP024 in Document 475.

### 4.1 Approval and stage mutations

| ID | Mutation | Expected finding |
|---|---|---|
| RM-001 | remove approval_id | RCP003 |
| RM-002 | approval receipt names G1-A but result says G1-B | RCP003 |
| RM-003 | approval status is PENDING_OWNER_APPROVAL | RCP003 |
| RM-004 | approval was revoked after the run | RCP003 |
| RM-005 | base_main_sha differs from approval | RCP004 |
| RM-006 | approval path list includes a file outside stage allowlist | RCP008 |
| RM-007 | G1-A receipt includes api/index.py | RCP008 |
| RM-008 | G1-B receipt includes assessment test file | RCP008 |

### 4.2 Branch/source mutations

| ID | Mutation | Expected finding |
|---|---|---|
| RM-009 | implementation branch is docs/mindloom-architecture-plan | RCP006 |
| RM-010 | branch does not descend from approved main SHA | RCP005 |
| RM-011 | branch_head_after is unrelated commit | RCP005 |
| RM-012 | source_tree_sha does not match after-commit tree | RCP007 |
| RM-013 | source blob map contains old blob SHA after file changed | RCP007 |
| RM-014 | changed_paths contains an unapproved file | RCP008 |
| RM-015 | diff bytes change but diff_sha256 remains old | RCP009 |
| RM-016 | diff digest computed from rendered/normalized diff instead of exact binary diff | RCP009 |

### 4.3 Command, runtime and environment mutations

| ID | Mutation | Expected finding |
|---|---|---|
| RM-017 | exact argv absent; only a prose label is recorded | RCP010 |
| RM-018 | Python version missing | RCP010 |
| RM-019 | parent environment says root-only while science-core packages are installed | RCP011 |
| RM-020 | optional-import child receipt reuses parent interpreter package inventory | RCP011 |
| RM-021 | provider credential-present flag is true | RCP016 |
| RM-022 | test receipt records live Supabase access | RCP016 |
| RM-023 | secret value appears in environment field or log artifact | RCP021 |
| RM-024 | workflow_dispatch receipt includes live topic benchmark but claims no-provider run | RCP016/RCP023 |

### 4.4 Test inventory and count mutations

| ID | Mutation | Expected finding |
|---|---|---|
| RM-025 | one required NRM case missing from G1-A inventory | RCP012 |
| RM-026 | same canonical case silently mapped to two test methods | RCP012 |
| RM-027 | test method exists but has no canonical case ID | RCP012 |
| RM-028 | discovered_test_methods differs from discovered suite count | RCP013 |
| RM-029 | tests_run differs from unittest result object | RCP013 |
| RM-030 | count field uses boolean true instead of integer 1 | RCP013 |
| RM-031 | failures/errors/skips exceed tests_run | RCP013 |
| RM-032 | required case is skipped | RCP014 |
| RM-033 | expected failure used for required G1 case | RCP014 |
| RM-034 | unexpected success is present | RCP015 |
| RM-035 | loader error exists while exit code is zero | RCP015 |
| RM-036 | exit code is nonzero but receipt status says PASS | RCP013/RCP015 |

### 4.5 Artifact and receipt lifecycle mutations

| ID | Mutation | Expected finding |
|---|---|---|
| RM-037 | stdout artifact is missing | RCP017 |
| RM-038 | artifact bytes differ from recorded digest | RCP017 |
| RM-039 | same receipt_id reused with different receipt digest | RCP018 |
| RM-040 | supersedes_receipt_id points to itself | RCP019 |
| RM-041 | supersession chain contains a cycle | RCP019 |
| RM-042 | older receipt reused after relevant source SHA changes | RCP003/RCP007 |
| RM-043 | reviewer signed old digest but receipt content changed | RCP022 |
| RM-044 | workflow run SHA differs from receipt branch_head_after | RCP023 |
| RM-045 | receipt claims JCS while profile is G1-PYJSON-CANON-v1 | RCP024 |
| RM-046 | canonical receipt bytes do not match stored receipt_sha256 | RCP009/RCP017 |

## 5. Mutation execution protocol

Future tests should:
1. create one valid baseline receipt object from a manually reviewed literal;
2. deep-copy it;
3. apply exactly one mutation;
4. validate the mutated receipt;
5. assert exact primary RCP code;
6. assert no PASS/REVIEWED state is produced;
7. verify the original fixture remains unchanged;
8. record the source span/field path of the mutation.

Do not combine two mutations in one fixture. A secondary finding may be recorded, but the primary expected code must be deterministic.

The mutation corpus must not include real tokens, production user data, provider responses, learner payloads or actual secret values.

## 6. Receipt state-machine tests

| Scenario | Expected state |
|---|---|
| New valid receipt, no prior ID | DRAFT → VALIDATED |
| Same ID, same digest | idempotent duplicate; no new state |
| Same ID, different digest | REJECTED / conflict |
| Validated receipt reviewed successfully | VALIDATED → REVIEWED |
| Source baseline changes | VALIDATED/REVIEWED → STALE |
| New receipt explicitly supersedes old | new VALIDATED; old SUPERSEDED |
| Supersession target missing | reject RCP019 |
| Supersession cycle | reject RCP019 |
| Reviewer identity absent | remain VALIDATED, not REVIEWED |
| Reviewer signs then artifact digest changes | invalidate review; RCP022 |
| Baseline receipt contains pre-existing failures | BASELINE_RECORDED, not PASS |
| Required case skipped | BLOCKED/REJECTED for stage PASS |

## 7. Golden receipt fixture design

A future minimal valid receipt fixture must include:
- one approved stage and matching approval receipt;
- one main base SHA and a synthetic but structurally valid branch ancestry relation;
- exact source-tree and source-blob map;
- one allowed changed path;
- exact command/argv and Python version;
- dependency tier and manifest digests;
- one canonical test case mapped to one collected test method;
- internally consistent counts and exit code;
- no provider credential, no live service access;
- stdout/stderr artifacts with recomputable digests;
- named canonicalization profile and receipt digest.

The fixture must be clearly marked SYNTHETIC_VALIDATOR_FIXTURE. It is not a real G1 approval, branch, test run or receipt. Do not use a real Git SHA from this project as a synthetic branch commit or claim the fixture describes an actual run.

## 8. Failure precedence

When multiple receipt defects exist, primary validation order is:

1. strict JSON/encoding/duplicate-key validation;
2. schema/type validation;
3. approval and stage identity;
4. base SHA and branch ancestry;
5. source tree/blob and changed-path allowlist;
6. command/runtime/dependency tier;
7. test inventory and count reconciliation;
8. provider/database isolation;
9. artifact integrity;
10. lifecycle/supersession;
11. canonical digest and reviewer-state verification.

The validator should retain secondary findings but report the earliest blocking category as primary. It must never downgrade a source, approval or artifact integrity failure to a warning-only result.

## 9. Reproducibility golden rules

- Golden canonical bytes must be exact UTF-8 bytes, not a rendered code block copied through a Markdown parser.
- Golden hashes must be computed from those bytes, with no newline appended.
- Key order must not affect canonical output.
- Array order must affect canonical output.
- Unicode code-point differences must affect canonical output.
- Invalid numeric/Unicode/duplicate-key inputs must fail closed.
- A receipt with identical semantic test outcomes but different timestamps/durations may be considered semantically equivalent; receipt digests will still differ.
- A changed source SHA always requires a new receipt.
- The expected digest is never rewritten solely to make a failing test pass.

## 10. Current state and next batch

- No receipt schema, fixture, validator or test has been created.
- No test has been executed.
- No implementation branch exists.
- G1-A/B/C remain PENDING OWNER APPROVAL.

**Next Batch 472 — D-01 G1 Evidence Receipt Cross-Run Reconciliation and Stage Acceptance Decision Matrix.**

- Define how baseline, focused, full-suite and CI receipts combine into one stage result.
- Specify disagreement resolution when local and CI outcomes differ.
- Define required test coverage and regression evidence per G1-A/B/C.
- Specify what evidence is sufficient for STAGE_ACCEPTED versus merely REVIEWED.
- Documentation-only; no receipt artifacts, schema, tests, CI or implementation changes.
