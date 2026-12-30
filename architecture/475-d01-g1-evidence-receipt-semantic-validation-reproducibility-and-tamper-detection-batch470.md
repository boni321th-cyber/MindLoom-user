# D-01 G1 Evidence Receipt Semantic Validation, Reproducibility and Tamper-Detection Rules — Batch 470

**Document ID:** MINDLOOM-ARCH-475  
**Research batch:** 470  
**Status:** IN_RESEARCH / DRAFT — evidence validation protocol; no receipt generated and no tests executed  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 463–474  
**Approval:** G1-A/B/C remain PENDING OWNER APPROVAL

---

## 1. Executive result

A test receipt is trustworthy only when its claims reconcile with the exact source snapshot, branch ancestry, command, runtime, test inventory, result counts and retained artifacts. A JSON file containing a green status is not evidence by itself.

This batch defines:
- strict structural and semantic receipt validation;
- source/ref/branch consistency;
- test discovery and result-count equations;
- canonical case-ID mapping;
- log/artifact integrity and duplicate handling;
- stale/superseded receipt rules;
- reproducibility comparisons and reviewer sign-off.

The receipt must distinguish a baseline observation from a post-change stage result. A baseline can contain known failures and still be valid evidence; it cannot be marked PASS.

No receipt has been generated, no tests were executed and no implementation was performed.

## 2. Receipt lifecycle

| State | Meaning | Permitted transition |
|---|---|---|
| DRAFT | Receipt being assembled | VALIDATED or REJECTED |
| VALIDATED | Structural/semantic checks pass; source and artifacts verified | REVIEWED, STALE or SUPERSEDED |
| REVIEWED | Independent reviewer accepted evidence integrity and scope | STALE or SUPERSEDED |
| REJECTED | Structural, semantic or integrity failure | new receipt only |
| STALE | Source/runtime/approval baseline no longer matches | new receipt after revalidation |
| SUPERSEDED | Replaced by a newer receipt with explicit link | terminal |

A receipt must not self-promote to REVIEWED. The stage author and independent reviewer should be distinct people where practical; where the project has only one available reviewer, the receipt must state that independent review was unavailable and the stage cannot claim independent review complete.

## 3. Strict structural schema

A future machine-readable schema should use JSON Schema Draft 2020-12 and:
- require every field marked required in Document 474;
- set `additionalProperties: false` at each closed object boundary;
- use strict string/integer/boolean types (booleans must not be accepted as integers);
- reject duplicate JSON object keys before schema validation;
- reject NaN, Infinity, invalid UTF-8 and trailing non-JSON content;
- bound strings, arrays, log metadata and artifact counts;
- use enums for stage, status, dependency tier and receipt kind;
- validate SHA-256 fields as exactly 64 lowercase hexadecimal characters;
- validate Git object IDs using the repository's expected hash length/type;
- require UTC timestamps with explicit timezone;
- avoid arbitrary executable schema formats or custom remote references.

The schema is a contract for a future receipt artifact. It is not an authorization mechanism and must not be used to accept an unapproved stage.

## 4. Semantic consistency rules

### 4.1 Approval and stage identity

- `stage` must be one of G1-A, G1-B or G1-C.
- `approval_id` must resolve to a valid APPROVED_STAGE record for that exact stage.
- `base_main_sha` must equal the approval receipt's base SHA.
- `approved_paths` must equal the stage path allowlist in Document 473.
- `changed_paths` must be a subset of the approved path list.
- A G1-A receipt cannot include G1-B/C files; a G1-B receipt cannot include the G1-C assessment test file.
- A receipt cannot be VALIDATED if approval is missing, stale, rejected or revoked.

### 4.2 Branch and source identity

- `branch_head_before` must be the branch head at the beginning of the stage.
- `branch_head_after` must be the commit containing the stage diff.
- The before commit must be an ancestor of the after commit.
- The implementation branch must descend from the exact approved `base_main_sha`.
- `source_tree_sha` must equal the Git tree referenced by the recorded stage commit.
- Each `source_blobs[path]` entry must equal the blob ID found at that path in the source tree used by the run.
- Base and resulting blob IDs should be recorded separately when a path changed.
- The binary diff digest must be computed from the exact reviewed diff bytes, not from a rendered webpage or line-ending-normalized text.
- The branch must not be `docs/mindloom-architecture-plan`.
- If the source tree or approved blob IDs differ, the receipt is STALE or REJECTED, never VALIDATED.

### 4.3 Command and environment identity

- The command must include exact argv tokens, not only a human-readable command label.
- Record executable path, working directory, shell, Python implementation/version and relevant environment flags.
- Store only allowlisted environment variable names and safe booleans (e.g. credential-present=false); never store secret values.
- Record package versions and dependency manifest hashes.
- The dependency tier must match the actual environment: root + science-core, or a separate isolated child process for optional-import denial.
- A receipt cannot claim root-only execution if science-core packages were installed in the parent interpreter.
- A subprocess receipt must identify the parent test case and child interpreter version independently.

### 4.4 Test inventory and case mapping

- Every required canonical case ID must map to at least one collected Python test method or an explicitly declared existing regression reference.
- Each Python test method must map to one or more canonical case IDs; no unmapped G1 test method is allowed.
- A canonical case ID must not be silently duplicated across two test methods. Shared coverage is allowed only when the traceability table explicitly declares the same case as a shared assertion.
- Test method names and canonical IDs are different namespaces and both must be recorded.
- Source-defined method count is not a collection count.
- `COMPAT-001` and `COMPAT-006` must retain the existing-E2E-only qualifier unless a separately approved frontend test is added.
- `REG-VOICE-001`, `REG-ENGINE-001` and `REG-SEQUENCE-001` are regression references, not newly implemented G1 tests.

## 5. Test-result count semantics

For Python unittest, record at least:
- `tests_run`;
- `discovered_test_methods`;
- `failures`;
- `errors`;
- `skipped`;
- `expected_failures`;
- `unexpected_successes`;
- `subtests_run` and `subtest_failures`, when used;
- `loader_errors`.

The validator must check:
- all counts are non-negative integers (not booleans);
- `discovered_test_methods` equals the number of test methods found in the executed suite before running;
- `tests_run` reconciles with the unittest result object;
- every failure/error has a test ID, canonical case ID (if applicable) and bounded diagnostic reference;
- no required canonical case is skipped;
- no G1 stage case is an expected failure;
- unexpected successes are always a failure;
- loader errors block the receipt;
- subTest case counts are not incorrectly added to method-level `tests_run`.

For a strict G1 stage PASS:
```
failures = 0
errors = 0
skipped_required = 0
expected_failures = 0
unexpected_successes = 0
loader_errors = 0
all_required_case_ids_collected = true
all_required_case_ids_passed = true
process_exit_code = 0
```

The `passed` count may be derived as `tests_run - failures - errors - skipped - expected_failures - unexpected_successes`, after verifying the runner's result semantics. Do not trust a caller-supplied passed count if it disagrees with the result object.

Baseline receipts use status BASELINE_RECORDED, not PASS, when known pre-existing failures are present. The exact failures must be retained for later comparison.

## 6. Canonical receipt integrity

### 6.1 Canonicalization

Use a named, versioned canonicalization algorithm for the receipt. The selected algorithm must be deterministic across supported receipt readers and must:
- sort object keys by the specified canonical rule;
- reject duplicate keys before canonicalization;
- reject non-finite numbers;
- encode valid UTF-8 deterministically;
- define number serialization and Unicode escaping;
- include the algorithm/version identifier in the receipt.

Do not label Python `json.dumps(sort_keys=True)` output RFC 8785/JCS. Document 464's fixture digest is a Python-JSON digest with explicit serialization options and is separate from receipt canonicalization.

If a conformant, already-approved JCS implementation is used, record the exact package/version and run the existing conformance vectors. Do not add a new dependency solely for this G1 receipt without separate approval. If no approved JCS implementation is available, use a separately named Python-only receipt canonicalization profile and make no cross-language/JCS claim.

### 6.2 Hash domains

Keep digest domains distinct:
- `source_blob_sha`: Git object identity for exact source bytes;
- `diff_sha256`: SHA-256 of exact binary diff bytes;
- `stdout_sha256` / `stderr_sha256`: exact captured stream bytes;
- `artifact_sha256`: exact retained artifact bytes;
- `receipt_sha256`: canonical receipt bytes under its named profile.

Never reuse one digest field for a different byte domain. Include domain labels in any aggregate digest construction.

### 6.3 Artifact verification

- Recompute every artifact digest after retrieval.
- Verify file size and media type against receipt metadata.
- Reject missing, truncated or mismatched logs.
- Keep raw stdout/stderr as separate artifacts; the receipt stores only safe references and digests.
- A missing artifact cannot be repaired by editing the digest field. Publish a new receipt with a supersession link.
- Do not place secret-bearing environment dumps or raw learner payloads in artifacts.

## 7. Duplicate, superseded and tampered receipts

| Condition | Required response |
|---|---|
| Same receipt ID and same receipt digest | idempotent duplicate; retain one canonical copy |
| Same receipt ID, different digest | integrity conflict; reject both as ambiguous pending review |
| New receipt intentionally replaces old | set `supersedes_receipt_id` and explain reason |
| Old receipt reused after source change | STALE |
| Artifact digest mismatch | REJECTED; preserve mismatch finding |
| Source SHA does not match branch tree | REJECTED |
| Test counts do not reconcile | REJECTED |
| Required case missing or skipped | BLOCKED/REJECTED for stage PASS |
| Log redaction alters bytes after digesting | reject; redact first, then digest final artifact |
| Receipt edited after reviewer sign-off | previous review invalidated; new receipt and review required |

A Git commit or SHA-256 digest detects content changes relative to a recorded value; it does not prove who authored the receipt. Do not claim cryptographic authorship or trusted attestation unless a separately verified signature/attestation system exists.

## 8. Reproducibility and rerun comparison

Two runs are comparable only when:
- same source commit/tree and relevant blobs;
- same stage and approval;
- same command/argv and working directory;
- same Python implementation/version;
- same dependency manifest and relevant package versions;
- same dependency tier;
- same canonical fixture versions/digests;
- same test inventory and case mapping;
- same external-service isolation policy.

Expected deterministic equivalence:
- same canonical case IDs collected;
- same per-case pass/fail/skip/error outcomes;
- same assertion results;
- same process exit code;
- same semantic report projection.

Not required to be byte-identical:
- wall-clock duration;
- timestamps;
- worker thread IDs;
- log ordering where independent concurrent tests are intentionally nondeterministic;
- host-specific absolute executable paths.

If deterministic cases produce different outcomes under an otherwise identical environment, classify as REPRODUCIBILITY_FAILURE and stop stage acceptance. Do not average results or accept the green run while ignoring the failing run.

A new source commit requires a new receipt, even if only comments or formatting changed. The prior receipt remains valid for its original source snapshot, not the new one.

## 9. Independent review checklist

Reviewer must verify:
- [ ] approval receipt is valid for this stage and base SHA;
- [ ] implementation branch descends from approved main;
- [ ] changed path set is exactly within stage allowlist;
- [ ] source blobs/tree SHA match receipt;
- [ ] binary diff digest recomputes;
- [ ] command and runtime evidence are complete;
- [ ] dependency tier is accurate;
- [ ] canonical case IDs reconcile with collected methods;
- [ ] test count equations hold;
- [ ] no required case is skipped or expected-failure;
- [ ] no G1 test made a live provider/Supabase call;
- [ ] CI workflow job distinctions are correctly reported;
- [ ] stdout/stderr/artifact digests verify;
- [ ] no secrets or learner data are exposed;
- [ ] deterministic rerun differences are explained;
- [ ] reviewer did not rely only on a summary status.

Reviewer outcome:
- ACCEPT_EVIDENCE;
- REQUEST_CORRECTION;
- REJECT_EVIDENCE;
- INDEPENDENT_REVIEW_UNAVAILABLE.

The reviewer outcome is not stage owner approval, merge approval or deployment approval.

## 10. Failure-code registry

| Code | Meaning |
|---|---|
| RCP001 | Receipt schema invalid |
| RCP002 | Duplicate JSON key or invalid JSON |
| RCP003 | Approval missing/stale/wrong stage |
| RCP004 | Base SHA mismatch |
| RCP005 | Branch ancestry invalid |
| RCP006 | Documentation branch used as implementation base |
| RCP007 | Source tree/blob mismatch |
| RCP008 | Changed path outside stage allowlist |
| RCP009 | Diff digest mismatch |
| RCP010 | Command/runtime evidence incomplete |
| RCP011 | Dependency tier misreported |
| RCP012 | Test inventory/case mapping incomplete |
| RCP013 | Test count equation mismatch |
| RCP014 | Required test skipped/expected-failure |
| RCP015 | Loader error or unexpected success |
| RCP016 | Live provider/Supabase access detected |
| RCP017 | Missing or altered log/artifact |
| RCP018 | Receipt ID collision with different content |
| RCP019 | Supersession chain invalid |
| RCP020 | Deterministic rerun mismatch |
| RCP021 | Secret/learner data present in receipt/artifact |
| RCP022 | Reviewer sign-off invalidated by later edit |
| RCP023 | Workflow run/event metadata mismatch |
| RCP024 | JCS/canonicalization claim unsupported |

A receipt validator should report the earliest integrity failure and retain secondary findings for diagnostics. It must not convert an invalid receipt into a warning-only PASS.

## 11. Current state and next batch

- No G1 receipt exists.
- No implementation branch has been created.
- No test has been run by this research.
- No source, test, dependency, CI, frontend, database, PR, merge or deployment changes have occurred.
- G1-A/B/C remain PENDING OWNER APPROVAL.

**Next Batch 471 — D-01 G1 Evidence Receipt Adversarial Mutation Catalogue and Golden-Vector Protocol.**

- Define receipt mutations that challenge source/ref, count, case mapping, artifact digest, approval and redaction checks.
- Specify positive/negative receipt fixtures and exact expected RCP findings.
- Define golden vectors for canonical receipt serialization and digest verification.
- Test idempotency, supersession and stale receipt transitions at the design level.
- Documentation-only; no schema, fixture, parser, test, artifact, CI or implementation changes.
