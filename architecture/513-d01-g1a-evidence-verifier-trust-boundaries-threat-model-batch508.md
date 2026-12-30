# D-01 G1-A Evidence Verification Architecture, Trust Boundaries and Validator Threat Model — Batch 508

**Document ID:** MINDLOOM-ARCH-513  
**Research batch:** 508  
**Status:** IN_RESEARCH / DRAFT — threat-model specification; no validator or sandbox implemented  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–512  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Evidence verification is a security boundary, not a formatting utility. It consumes artifacts that may be malformed, stale, maliciously crafted, compromised at origin, or internally consistent but false.

This batch defines the trust boundaries and threat model for a future validator. The validator must be read-only, least-privilege, resource-bounded and isolated from application credentials. It must separately evaluate:
- byte integrity;
- producer authenticity;
- source provenance;
- current authorization;
- semantic truth;
- completeness and reviewability.

No single hash, signature, schema check or provider response establishes all six.

## 2. Assets and security objectives

### 2.1 Assets

- approval package and owner decision;
- immutable event history and state projection;
- repository/source baseline and blob identities;
- action intents and remote operation receipts;
- CI/test run receipts;
- evidence manifest and artifact bytes;
- digest chain and trusted checkpoints;
- redaction metadata and restricted originals;
- reviewer identities/decisions;
- verifier policy, schema bundle and rule-set versions;
- signing keys or external trust anchors if later adopted.

### 2.2 Security objectives

- prevent unauthorized stage/scope expansion;
- detect artifact alteration and broken provenance;
- prevent stale or revoked evidence from becoming current;
- prevent malicious artifacts from executing code during validation;
- prevent secret leakage through evidence/logs/reports;
- prevent resource exhaustion from hostile inputs;
- preserve enough evidence to reproduce a verification result;
- make trust assumptions and unverifiable claims explicit.

## 3. Trust boundaries

| Boundary | Untrusted input | Required control |
|---|---|---|
| TB01 Repository → verifier | source blobs, docs, test files | hash pinning, size limits, no execution |
| TB02 GitHub API → verifier | API responses, refs, run metadata | schema validation, exact identity checks, read-only token |
| TB03 CI provider → verifier | logs, artifacts, status payloads | treat as evidence claims, bind to workflow/ref/SHA |
| TB04 Operator → verifier | manually entered notes/decisions | actor role, provenance label, independent review |
| TB05 Artifact store → verifier | files, object metadata, external references | digest, size, media type and path checks |
| TB06 Verifier → report consumer | findings and PASS/FAIL status | signed/versioned policy metadata, no hidden skipped checks |
| TB07 Secret store → verifier | keys/credentials | ideally no secret access; separate signature-verification public keys only |
| TB08 Verifier runtime → host | parser/decoder libraries and OS | sandbox, resource limits, no network or shell |

The verifier should not have repository write permissions, branch permissions, CI dispatch permissions, database mutation permissions or production credentials.

## 4. Threat actors and failure sources

- T01 accidental operator error;
- T02 compromised repository contributor;
- T03 malicious pull-request author;
- T04 compromised CI runner or artifact producer;
- T05 compromised GitHub/CI token;
- T06 malicious or compromised storage administrator;
- T07 compromised verifier dependency;
- T08 replaying an old valid evidence package;
- T09 attacker attempting scope/approval escalation;
- T10 accidental clock, baseline or serialization mismatch;
- T11 insider attempting to rewrite evidence or hide a failed action;
- T12 denial-of-service actor supplying huge/deep/recursive malformed artifacts.

Threat modeling must also consider non-malicious provider outages, partial reads, eventual consistency and rate limits.

## 5. Threat catalogue

| ID | Threat | Impact | Required mitigation |
|---|---|---|---|
| THR01 | replay old approved package | stale authority reused | bind approval_id, expiry, baseline, state version and trusted current state |
| THR02 | mutate artifact and local digest together | false integrity assurance | independent trusted checkpoint/signature or explicit limitation |
| THR03 | substitute source blob | wrong code reviewed | verify commit/tree/blob SHA against pinned repository snapshot |
| THR04 | substitute workflow run | false test pass | bind repository/workflow/ref/SHA/run ID/attempt |
| THR05 | scope expansion in manifest | unauthorized file/action | compare to separately trusted frozen allowlist digest |
| THR06 | unknown enum defaults to allow | authorization bypass | reject unknown values |
| THR07 | duplicate JSON keys | parser ambiguity | reject duplicate keys before canonicalization |
| THR08 | canonicalization downgrade | digest mismatch bypass | pin algorithm/version; reject unsupported downgrade |
| THR09 | parser code execution | verifier compromise | data-only parsing; no import/eval/exec/subprocess |
| THR10 | archive/path traversal | read outside package root | normalized safe paths; reject absolute/traversal/symlink escape |
| THR11 | decompression bomb | CPU/memory exhaustion | compressed and expanded size limits, ratio and nesting limits |
| THR12 | deeply nested JSON | stack exhaustion | parser depth and token-count limits |
| THR13 | oversized source/log artifact | memory exhaustion | streaming reads and strict byte caps |
| THR14 | malicious media type | decoder exploit | allowlist formats; no active content rendering |
| THR15 | external reference SSRF | internal network access | disable arbitrary URL fetch; allowlist provider origins |
| THR16 | secret in evidence | credential disclosure | secret scanning, redaction, restricted access and incident response |
| THR17 | forged actor_reference | false owner attribution | bind to authenticated provider identity evidence; label limits |
| THR18 | local hash chain rewritten | hidden history edit | externally trusted checkpoint; do not overstate local hash chain |
| THR19 | verifier policy downgrade | weak checks silently accepted | pin policy version and minimum accepted version |
| THR20 | missing check omitted | false PASS | required-check inventory and completeness reconciliation |
| THR21 | report output injection | reviewer deception | escape untrusted strings and render plain text safely |
| THR22 | Unicode/path normalization collision | artifact substitution | canonical path rules and collision detection |
| THR23 | race during artifact fetch | mixed snapshot | immutable content-addressed artifact and manifest digest recheck |
| THR24 | compromised validator dependency | false PASS or exfiltration | pinned dependencies, minimal parser stack, independent verification |
| THR25 | time rollback/clock skew | expired approval accepted | trusted expiry source, monotonic sequence, unknown-time fail closed |
| THR26 | external provider inconsistency | wrong remote state | repeated exact read-back and provenance status |
| THR27 | reviewer privilege escalation | unauthorized acceptance | role/scope checks and immutable review decision |
| THR28 | log injection or secret leakage | sensitive data exposed | structured logging, redaction and bounded fields |
| THR29 | report digest copied from another package | evidence mix-up | bind report digest to exact package_id/manifest digest |
| THR30 | denial-of-service via many artifacts | verifier unavailable | count/size/time limits and bounded concurrency |

## 6. Validator architecture

Recommended pipeline:

1. **Input admission:** accept only package manifest and explicitly listed artifact references.
2. **Identity pinning:** resolve repository, approval and baseline identities from trusted inputs.
3. **Safe acquisition:** fetch only allowlisted origins and exact object IDs; otherwise use locally supplied bytes.
4. **Resource preflight:** enforce compressed/uncompressed bytes, artifact count, nesting, string length and time limits.
5. **Raw integrity:** verify byte length and content digest before parsing.
6. **Safe parsing:** strict data-only parsers; reject duplicate keys and unsupported formats.
7. **Schema validation:** exact schema version and fail-closed enums.
8. **Canonicalization:** deterministic canonical bytes and digest verification.
9. **Cross-artifact checks:** provenance, approval, baseline, scope, action and test linkage.
10. **Trust evaluation:** actor/checkpoint/signature status with explicit trust source.
11. **Privacy review:** detect prohibited secrets and unsafe export content.
12. **Report construction:** deterministic findings and PASS/FAIL/INCOMPLETE.
13. **Report integrity:** digest and optional detached signature/checkpoint.
14. **Safe export:** no active HTML/script, no secret-bearing URLs or unrestricted artifact links.

No stage may execute artifact-provided code or follow arbitrary references.

## 7. Safe artifact parsing

### 7.1 JSON
- reject duplicate keys;
- reject invalid UTF-8;
- reject non-finite numbers;
- enforce nesting, token, key and string-length limits;
- validate against exact schema before canonicalization;
- do not deserialize into executable object hooks.

### 7.2 Archives
- default: do not accept archives unless a required evidence type needs them;
- reject absolute paths, parent traversal, device files and symlink escapes;
- enforce file count, per-file size, total expanded size and compression ratio;
- extract into isolated temporary storage only if necessary;
- never execute extracted content.

### 7.3 Source files
- preserve and hash raw bytes;
- parse only if source inspection is required;
- do not import, compile or execute source;
- use a parser version pinned to the source language/runtime contract;
- enforce byte, line, token, AST node and nesting limits.

### 7.4 HTML, SVG and rich media
- treat as untrusted active content;
- do not render scripts, external references or embedded resources;
- prefer plain-text extraction or a safe static preview;
- do not load remote images/fonts from evidence artifacts.

## 8. Resource and isolation limits

The exact numerical limits must be measured against real package sizes before implementation. Do not invent arbitrary limits and call them production-safe.

Required limit dimensions:
- maximum manifest bytes;
- maximum artifact count;
- maximum per-artifact bytes;
- maximum aggregate bytes;
- maximum archive expansion ratio;
- maximum JSON nesting depth;
- maximum string/key length;
- maximum parser nodes/tokens;
- maximum external fetch count and response bytes;
- maximum CPU/wall-clock duration;
- maximum memory;
- maximum concurrent verification jobs;
- maximum report size.

On limit breach:
- stop parsing the affected artifact;
- emit a specific LIMIT_EXCEEDED finding;
- mark dependent checks NOT_EVALUATED;
- continue independent safe checks only if isolation remains intact;
- overall status cannot be PASS.

The verifier should run with no outbound network by default. If provider read-back is needed, use a separate narrow read-only acquisition service that returns pinned bytes/metadata to the isolated verifier.

## 9. Trust evaluation matrix

| Claim | Minimum evidence | What it does not prove |
|---|---|---|
| bytes unchanged | digest matches trusted expected digest | producer identity or truth |
| producer authenticated | provider-authenticated actor/event evidence | human intent or authorization scope |
| approval valid | current approval state + exact scope/baseline + expiry | correctness of source changes |
| source is reviewed source | commit/tree/blob binding | source correctness |
| tests passed | provider run bound to exact SHA/workflow | test quality or independent correctness |
| audit history append-only | chain + trusted external checkpoint | truth of logged statements |
| report generated by known verifier | signed/pinned verifier build identity | verifier bug absence |
| reviewer accepted | authenticated reviewer decision bound to package digest | independent technical correctness unless review process supports it |

The report must label each claim as VERIFIED, PARTIALLY_VERIFIED, UNVERIFIED or NOT_APPLICABLE with the evidence basis.

## 10. Downgrade and version policy

- minimum accepted schema and policy versions are configured independently from the package;
- a package cannot select a weaker verifier policy for itself;
- unknown newer version → INCOMPLETE/unsupported, not fallback;
- older version below minimum → FAIL;
- canonicalization algorithm changes require explicit migration;
- signature algorithm/key rotation requires overlap and revocation policy;
- report records the exact schema, policy, parser and verifier versions;
- rollback to an older verifier requires explicit security review and a version allowlist.

## 11. Findings

- TVM001 — untrusted artifact attempted code execution or active-content loading.
- TVM002 — arbitrary external reference or SSRF attempt.
- TVM003 — archive/path traversal.
- TVM004 — decompression/resource exhaustion limit exceeded.
- TVM005 — duplicate JSON key or ambiguous serialization.
- TVM006 — unsupported or downgraded schema/policy version.
- TVM007 — untrusted source blob or workflow identity mismatch.
- TVM008 — trust anchor/checkpoint cannot be independently verified.
- TVM009 — secret disclosure detected.
- TVM010 — report/output injection risk.
- TVM011 — verifier dependency/build identity cannot be established.
- TVM012 — time/baseline freshness cannot be established.
- TVM013 — required check omitted or silently downgraded.
- TVM014 — artifact path normalization collision.
- TVM015 — artifact changed during acquisition/verification.
- TVM016 — verifier isolation boundary violated.

## 12. Acceptance criteria

- [ ] All TB01–TB08 boundaries have explicit controls.
- [ ] THR01–THR30 have mitigation and verification cases.
- [ ] Verifier has no write credentials or production secrets.
- [ ] No artifact-provided code is executed.
- [ ] Arbitrary external URLs are not fetched.
- [ ] Archive, parser, size, time and memory limits are enforced.
- [ ] Unknown schema/policy versions fail closed.
- [ ] Integrity/authenticity/authorization/truth claims are reported separately.
- [ ] Hash chain is not described as tamper-proof without an independent trust anchor.
- [ ] Report output safely escapes untrusted strings.
- [ ] No validator, sandbox, schema or access policy is implemented.

## 13. Current state

- Documentation-only threat model.
- No validator, sandbox, parser, policy or access control was implemented or tested.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 14. Next batch

**Batch 509 — D-01 G1-A Verifier Isolation, Resource-Budget Measurement Plan and Hostile-Artifact Corpus Design.**

- Convert threat-model limits into measurable resource budgets and benchmark methodology.
- Define hostile artifact corpus coverage without storing real secrets or dangerous payloads.
- Specify sandbox capability profile and network-deny proof.
- Define safe failure behavior under timeout, memory pressure and parser crashes.
- Documentation-only; no sandbox, corpus, benchmark or test execution is created.
