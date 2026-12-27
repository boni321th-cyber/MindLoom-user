# PR0 Strict JSON Input, Duplicate-Key Rejection and Canonical Payload Boundary — Batch 269

**Document ID:** MINDLOOM-ARCH-274  
**Research batch:** 269  
**Status:** IN_RESEARCH / DRAFT — strict data-boundary specification; no implementation authorized  
**Parent:** Documents 271–273  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Executive result

PR0 must distinguish three different data-integrity questions:

1. **What source files were scanned?** Bound by the source-manifest digest.
2. **What deterministic inventory did the parser produce?** Bound by the canonical report-content digest.
3. **Under what CI/toolchain execution did that report get produced?** Bound by a separate execution-receipt digest.

These digests must not be merged into one recursive/self-referential object. Each uses a distinct domain prefix and a precisely defined payload projection.

The strict JSON boundary must reject duplicate property names before conversion to a Python dict, reject non-finite numbers, reject invalid Unicode scalar strings, constrain numeric values, and enforce a byte/depth/resource limit before schema validation and JCS canonicalization.

The report generator should construct a typed Python object directly and validate it. A strict JSON parser is still required for any serialized report that is reloaded, verified or compared. It must not rely on Python json.loads defaults, because default duplicate-key handling can silently retain only the last value.

## 2. Normative input constraints

RFC 8785 requires JCS input to conform to I-JSON: no duplicate property names, Unicode strings, and numbers representable as IEEE-754 binary64. It also requires string preservation without Unicode normalization, rejects NaN/Infinity, sorts object properties recursively using UTF-16 code units and preserves array order. These are integrity rules, not optional formatting preferences.

For MindLoom's PR0 report, the schema is deliberately narrower than general JSON:
- report objects and arrays only;
- string identifiers, versions, paths and hashes;
- bounded safe integers for counts, line/column positions and numeric metadata;
- no floating-point fields;
- no arbitrary decimal/scientific values;
- no custom Python objects;
- no binary blobs or embedded source files.

The report should not need floats. A floating-point field appearing in a PR0 report is a schema/design defect until explicitly justified.

## 3. Strict serialized JSON ingestion pipeline

When a previously serialized report is loaded, use this order:

1. **Raw byte cap:** reject input larger than the configured maximum before decoding.
2. **UTF-8 decode:** strict decoding; reject invalid byte sequences and NUL.
3. **Nesting preflight:** scan brackets/braces outside quoted strings and escapes to enforce maximum nesting depth. This is only a resource preflight, not a replacement JSON parser.
4. **Strict JSON parse:** duplicate-aware object-pairs hook, bounded integer parser, rejecting float parser and rejecting parse_constant callback.
5. **Unicode scalar validation:** recursively reject lone surrogate code points in every key and string value; preserve valid code points exactly without NFC/NFD normalization.
6. **Post-parse structural limits:** count total nodes, object members, array items and string lengths.
7. **JSON Schema Draft 2020-12 validation:** structural contract only.
8. **Semantic/integrity validation:** source paths, record IDs, relationships, counts, hashes, source spans and status derivation.
9. **JCS canonicalization:** only after all earlier gates pass.
10. **Digest verification:** compute/compare the exact domain-separated digest.

Any earlier failure prevents later stages. A later-stage success cannot override an earlier failed gate.

## 4. Duplicate property-name rejection

### 4.1 Why this is mandatory

A normal Python dictionary cannot represent two values under the same key. If a JSON parser silently overwrites a duplicate key, the original serialized input and the resulting object are no longer equivalent evidence. JCS explicitly forbids duplicate property names.

### 4.2 Required parser behavior

- Use an object-pairs hook that receives the ordered pairs for every JSON object.
- Before constructing a dict, check whether each exact Unicode key has already occurred in that object.
- Reject the entire document on the first duplicate; do not keep first-wins or last-wins.
- Do not normalize keys before duplicate comparison. Unicode strings must remain unchanged.
- Include the duplicate key's bounded escaped representation and object path in the diagnostic, but avoid logging full untrusted payloads.
- Duplicate detection must apply recursively to nested objects.
- The error must be stable and independent of input property order.

A duplicate key is a fatal input error, not a warning.

## 5. Numeric-domain policy

### 5.1 PR0 schema policy

All integer fields must be in the interoperable safe range:

[
-(2^{53}-1) le n le 2^{53}-1
]

This applies to:
- counts;
- source line/column positions;
- file byte lengths;
- parser node counts;
- bounded durations/limits;
- array indexes if represented as JSON values.

Opaque identifiers, commit IDs, hashes, versions and large counters should be strings, not JSON numbers.

### 5.2 Parsing rules

- parse_int must reject a token whose digit length exceeds the safe integer representation before converting it to Python int.
- After conversion, reject values outside the safe integer range.
- parse_float should reject all float tokens in the PR0 report because the current report schema has no float field.
- parse_constant must reject NaN, Infinity and -Infinity.
- bool must remain boolean; Python's bool subclassing int must not cause true/false to pass integer schema checks.
- JSON negative zero may parse to integer zero; the canonical report represents it as zero. It must not be used to preserve a distinct signed-zero meaning.

The JCS library jcs 0.3.0 supports some exact integers outside the safe range. That does not widen MindLoom's report schema. Schema policy remains stricter than library capability.

## 6. Unicode and string policy

- Raw bytes must decode as UTF-8 strictly.
- Escaped lone surrogates such as a JSON string containing \uD800 must be rejected after parsing.
- Valid supplementary-plane characters such as emoji must be preserved.
- Bengali text must be preserved code-point-for-code-point.
- No NFC, NFD, NFKC or NFKD normalization is allowed during parsing, schema validation, canonicalization or hashing.
- Duplicate property keys are compared as exact decoded strings; visually similar but code-point-distinct keys are distinct JSON keys.
- Schema regexes should be restricted to ASCII identifiers/hashes where intended; user-facing descriptions and notes remain Unicode strings.
- Source snippets included in findings must have strict byte/character bounds and be escaped safely in logs.

This avoids changing the source evidence while still rejecting invalid Unicode sequences that cannot be represented in JCS UTF-8 output.

## 7. Resource and denial-of-service limits

A parser must not accept arbitrary-size JSON merely because the source is trusted. Reports can grow unexpectedly when unresolved syntax or diagnostics are added.

### 7.1 Proposed configurable limits

| Limit | Proposed initial ceiling | Calibration requirement |
|---|---:|---|
| Serialized report bytes | 8 MiB | Measure actual complete report with 3× headroom |
| Maximum nesting depth | 64 | Confirm schema/report shape stays well below ceiling |
| Maximum string bytes | 64 KiB | Confirm no report field needs larger text |
| Maximum object members | 20,000 | Calibrate against maximum record count |
| Maximum array items | 100,000 | Calibrate against 111 raw rows and future growth |
| Maximum total JSON nodes | 500,000 | Measure representative worst-case report |
| Maximum parser wall time | 10 seconds | Tune from isolated CI measurement |
| Memory ceiling | runner/container-enforced; else UNKNOWN | Do not claim enforced if unavailable |

These are planning ceilings, not measured limits or approved final budgets. The first implementation must record the observed maximum report size/node count and adjust only with explicit rationale. The 3× headroom applies to measured valid reports, not arbitrary attacker-controlled expansion.

### 7.2 Process isolation

- Parse serialized reports in a separate subprocess.
- Use an OS/container memory limit where supported.
- Use a hard wall-time timeout from the parent process.
- Bound stdout/stderr and result size.
- Use a sanitized environment and temporary working directory.
- Do not provide secrets, provider credentials, Supabase variables or deployment tokens.
- Do not permit network access.
- If hard memory isolation is unavailable, report MEMORY_LIMIT_UNENFORCED; do not claim the process is fully sandboxed.

A Python-level timeout does not guarantee memory containment. A byte cap is necessary but not sufficient against deeply nested or pathological structures.

## 8. Three digest domains

Use SHA-256 over canonical UTF-8 bytes with explicit, distinct domain prefixes.

### 8.1 Source manifest digest

Payload includes:
- repository identity;
- full source commit SHA;
- tree SHA where available;
- sorted normalized repository-relative paths;
- Git blob SHA, raw SHA-256 and byte length for each file;
- required/optional source classification.

Digest definition:

[
D_{source} = SHA256(
	exttt{"MINDLOOM-SOURCE-MANIFEST-v1\0"} ; || ; JCS(source_manifest)
)
]

This binds the exact bytes the parser claims to have scanned. It does not attest to parser correctness.

### 8.2 Canonical report-content digest

Payload includes:
- report schema ID/version;
- report kind/status;
- source commit and source-manifest digest;
- parser/grammar/config identity;
- counts;
- extracted records;
- relationships;
- unresolved constructs;
- invariants;
- stable findings;
- limitations.

Exclude:
- generated_at;
- runner hostname;
- workspace path;
- workflow run/job ID;
- elapsed time;
- temporary artifact URL;
- the digest field itself.

Digest definition:

[
D_{report} = SHA256(
	exttt{"MINDLOOM-CCM-REPORT-v1\0"} ; || ; JCS(report_content)
)
]

The payload projection must be defined once in the schema/tool contract. Do not build the digest by deleting a changing set of keys ad hoc.

### 8.3 Execution receipt digest

Payload includes:
- report-content digest;
- source commit;
- workflow run/job identity;
- toolchain versions;
- exact lockfile digest;
- installed artifact hashes;
- isolation mode and enforced limits;
- process exit status;
- parser/schema/JCS test result summaries;
- log/artifact hashes;
- generated_at and elapsed duration.

Digest definition:

[
D_{receipt} = SHA256(
	exttt{"MINDLOOM-CCM-EXECUTION-RECEIPT-v1\0"} ; || ; JCS(execution_receipt)
)
]

This digest changes when the same deterministic report is regenerated in another CI run. That is expected. It must not be confused with the deterministic report-content digest.

### 8.4 Why three digests are required

- Source digest changes if any input file bytes change.
- Report digest changes if extracted records/findings/contract output changes.
- Execution receipt digest changes if the toolchain or CI execution context changes, even when the report content remains identical.

A single digest cannot express these three distinct identity claims without ambiguity.

## 9. Digest verification sequence

1. Verify the source manifest and every raw file hash.
2. Build report object from extracted records.
3. Validate report schema.
4. Run semantic invariants.
5. Construct canonical report-content projection.
6. Canonicalize with the approved JCS library.
7. Compute report digest with the report domain prefix.
8. Build execution receipt referencing report digest.
9. Canonicalize and hash execution receipt with its own domain prefix.
10. Publish report and receipt together as CI artifacts.

Do not include execution-receipt digest inside the report-content payload. Do not include report digest inside its own canonical payload. This prevents recursive digest definitions.

## 10. Strict parser acceptance matrix

| Case | Expected result | Gate |
|---|---|---|
| Valid UTF-8 report | accept for schema validation | decode |
| Invalid UTF-8 bytes | reject | decode |
| Duplicate top-level key | reject | object-pairs hook |
| Duplicate nested key | reject | object-pairs hook |
| NaN/Infinity/-Infinity | reject | parse_constant |
| Float token | reject under current PR0 schema | parse_float |
| Integer above safe range | reject | parse_int |
| Boolean in integer-only field | reject | schema/semantic |
| Lone surrogate escape | reject | Unicode walk |
| Bengali/emoji valid strings | preserve exactly | Unicode |
| Excessive nesting | reject before object construction | preflight |
| Oversized bytes | reject before decode | byte cap |
| Excessive node/member count | reject after parse | structural limit |
| Remote $ref | reject schema configuration | schema loader |
| Unknown schema version | reject | schema selection |
| Missing source-manifest digest | reject | semantic integrity |
| Report digest mismatch | reject artifact | digest gate |
| Receipt digest mismatch | reject execution evidence | receipt gate |

## 11. Error codes to add to Document 271 registry

- SRC005 — raw JSON report exceeds byte limit.
- SRC006 — serialized report is not valid UTF-8.
- SRC007 — duplicate object property name.
- SRC008 — invalid Unicode scalar/lone surrogate.
- SRC009 — non-finite JSON number token.
- SRC010 — floating-point token not permitted by PR0 schema.
- SRC011 — integer outside safe numeric domain.
- SRC012 — maximum JSON nesting depth exceeded.
- SRC013 — JSON node/member/string/array limit exceeded.
- INT003 — source-manifest digest mismatch.
- INT004 — report-content digest mismatch.
- INT005 — execution-receipt digest mismatch.
- ENV002 — runtime memory limit was required but not enforced.

Error precedence follows Document 271: source integrity and parser safety precede syntax/grammar, identity, relationships, parity, schema and canonical integrity. These new strict-input errors occur before schema validation and JCS.

## 12. Acceptance requirements

- [ ] Duplicate-key tests cover top-level and nested objects.
- [ ] Parser rejects non-finite constants and float tokens.
- [ ] Safe integer boundaries are tested at ±(2^53−1) and one beyond.
- [ ] bool cannot pass as integer.
- [ ] Escaped lone surrogates fail; valid Bengali/emoji strings survive unchanged.
- [ ] No Unicode normalization occurs.
- [ ] Byte, depth, node, member, array and string limits are enforced.
- [ ] Parent-process timeout and OS-level memory enforcement are separately recorded.
- [ ] Source, report and receipt digests use distinct domain prefixes.
- [ ] Volatile execution metadata is excluded from report digest but included in receipt digest.
- [ ] No digest includes itself.
- [ ] All three digests are verified from exact canonical bytes in two fresh processes.
- [ ] No application modules, network, provider, database or secret access occurs.

## 13. Open decisions

- Final report byte/node limits after representative report-size measurement.
- Whether Git tree SHA is available through the selected source acquisition method.
- Exact subprocess memory isolation mechanism on the selected GitHub runner.
- Whether source manifest and report-content digest both use the same JCS package (recommended).
- Whether CI receipt should later be signed/attested; this is separate from PR0's content digest.
- Owner approval for all parser and tooling work remains pending.

## 14. Next batch

**Batch 270 — PR0 Source Manifest Acquisition, Repository-Root Containment and Symlink/Path Threat Model.**

- Define how source bytes and Git blob IDs are acquired for an exact commit without following mutable branch refs.
- Specify path normalization, symlink rejection, root containment and case-collision handling across Windows/Linux.
- Define source manifest completeness and missing-file behavior.
- Separate Git object identity, raw byte hash and parser source span.
- Documentation-only; no parser, schema, lockfile, test or workflow changes.
