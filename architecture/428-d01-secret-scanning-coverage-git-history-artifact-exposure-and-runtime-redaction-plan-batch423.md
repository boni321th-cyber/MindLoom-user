# D-01 Secret-Scanning Coverage, Git-History/Artifact Exposure Audit and Runtime Redaction Verification Plan — Batch 423

**Document ID:** MINDLOOM-ARCH-428  
**Research batch:** 423  
**Status:** IN_RESEARCH / DRAFT — bounded secret-exposure audit; no credential values accessed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 420–427  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch performs a bounded read-only exposure review across:
- current repository paths and selected credential-bearing call sites;
- Git history for common secret-file paths;
- recent GitHub Actions artifact metadata;
- three representative downloaded JSON artifacts;
- runtime/API redaction behavior.

Results:
- no common Supabase/Groq/Google/GitHub token pattern was found in the three sampled JSON artifacts;
- no commits were returned for the checked common secret-file paths (.env, .env.local, .env.production, .streamlit/secrets.toml, service-account.json, service-account-key.json, credentials.json, google-credentials.json, id_rsa, private_key.pem, .npmrc);
- GitHub's secret-scanning alerts endpoint was not available through the connected read-only GitHub fetch route, so repository alert status is UNKNOWN;
- only the first page of 100 recent Actions artifacts was listed; three representative artifacts were downloaded/scanned, not every artifact;
- current API Supabase HTTP error handling returns sanitized status messages, but the admin script does not have equivalent explicit exception redaction tests;
- no full gitleaks/trufflehog scan of every current blob, branch, tag, commit, artifact, log or deployment environment was run.

This is **not** a clean secret-scan certification. No secret values were requested, printed or inspected.

## 2. Git-history path checks

Path-specific commit-history queries returned zero commits for:

| Path checked | Matching commits |
|---|---:|
| .env | 0 |
| .env.local | 0 |
| .env.production | 0 |
| .streamlit/secrets.toml | 0 |
| service-account.json | 0 |
| service-account-key.json | 0 |
| credentials.json | 0 |
| google-credentials.json | 0 |
| id_rsa | 0 |
| private_key.pem | 0 |
| .npmrc | 0 |

Limitations:
- a path query does not detect the same secret committed under a different filename;
- it may not find renamed/moved files unless all path history is traversed;
- it does not inspect arbitrary text, source files, issues, pull requests, release assets or workflow logs;
- it does not prove a secret was never committed.

## 3. GitHub Actions artifact sample audit

The repository's Actions artifact listing returned a first page of 100 recent artifacts. The latest artifact groups included:
- engine-dependency-inventory;
- mindloom-subject-engine-stress-1000;
- mindloom-subject-topic-benchmark;
- mindloom-subject-capability-verification-matrix.

Three representative JSON artifacts were downloaded to a temporary isolated scan location:
- engine-dependency-inventory.json (249,278 bytes);
- subject-engine-stress-1000.json (908,632 bytes);
- subject-topic-benchmark.json (1,272,278 bytes).

The bounded pattern scan found zero matches for:
- Supabase sb_secret_ keys;
- Supabase sb_publishable_ keys;
- Groq gsk_ keys;
- Google AIza keys;
- GitHub gh[pousr]_ tokens;
- JWT-like eyJ... token patterns;
- PEM private-key headers.

The scan also inspected JSON key names for secret/token/password/API-key/credential/authorization indicators and found none in the sampled dependency inventory.

Limitations:
- only three representative artifacts were scanned;
- the first page of artifact metadata is not the full artifact history;
- regex scanning cannot detect every encoded, transformed, split, encrypted or custom-format secret;
- benchmark/stress JSON content was not evaluated for learner privacy or data minimization in this batch;
- artifacts and logs may have separate retention policies.

No artifact was uploaded or modified.

## 4. Secret-scanning alert status

The repository secret-scanning alerts endpoint was not accepted by the connected GitHub fetch route. Therefore:
- secret-scanning feature enablement is UNKNOWN;
- open alert count is UNKNOWN;
- resolved alert count is UNKNOWN;
- push protection status is UNKNOWN;
- validity of historical remediation is UNKNOWN.

Do not infer "zero alerts" from an inaccessible endpoint. An authorized repository administrator should inspect GitHub Security → Secret scanning and push protection, then record only aggregate alert counts/status and sanitized finding metadata.

## 5. Runtime redaction source review

### 5.1 Positive controls
- API Supabase helper catches HTTP 401/403 and returns a generic session error.
- API Supabase helper maps upstream HTTP errors to status-only messages and does not return upstream response bodies.
- API health exposes configured booleans, not key values.
- frontend uses publishable key and user JWT; no service-role key read was found in inspected frontend files.
- GitHub workflow checks whether GROQ_API_KEY exists and prints only a generic missing-secret message.
- .env.example contains blank placeholders, not actual values.
- .gitignore excludes .env and Streamlit secrets.

### 5.2 Gaps
- scripts/grant_admin.py has no explicit sanitized exception wrapper; urllib exceptions should be tested to ensure headers and response bodies are not emitted.
- service-role/secret redaction is not evidenced by a dedicated logging/trace test suite.
- no full scan of Render/Vercel deployment logs or environment configuration was performed.
- no test proves that all HTTP client debug logging, provider exceptions, worker traces and job error JSON redact credentials.
- a future worker process must not inherit all API environment variables by default.

## 6. Required secret scan pipeline

A complete future scan should run in a controlled CI/security job with:
1. current tree scan across every tracked file;
2. full git-history scan across all reachable branches/tags and deleted blobs;
3. high-entropy and provider-specific pattern rules;
4. private key and service-account JSON detectors;
5. frontend build/static bundle scan;
6. source-map and generated artifact scan;
7. Actions artifact scan or an explicit artifact allowlist;
8. workflow log scan with secrets masked;
9. issue/PR/release asset review where enabled;
10. secret-scanning alert reconciliation;
11. false-positive review and safe allowlist;
12. credential rotation/incident action for any confirmed exposure.

Scanner output must never print matched secret values. Store only:
- rule ID;
- file/path and commit reference;
- line/byte span;
- secret type;
- redacted fingerprint;
- first-seen/last-seen;
- resolution/rotation evidence.

A scanner finding must be handled as a credential incident until verified false positive.

## 7. Runtime redaction verification matrix

| Boundary | Injected value | Expected result |
|---|---|---|
| API HTTP error | fake service key in upstream error body | response/log contains no key/body |
| API request debug | fake Authorization and apikey headers | redacted or omitted |
| Groq provider error | fake provider key and prompt | sanitized error code only |
| Google ADC error | fake credential path/content | path/content not exposed publicly |
| grant_admin HTTP error | fake legacy/secret key | stderr/traceback contains no header/key |
| worker exception | fake payload and credential in exception | job error stores stable code only |
| trace/span | user JWT, service key, prompt | forbidden attributes absent |
| health endpoint | configured/unconfigured secrets | boolean only |
| frontend bundle | fake service-role/secret key | build scan fails if present |
| job JSON | fake key in exception/result | schema rejects or redacts sensitive field |
| artifact upload | fake secret in generated report | pre-upload scanner blocks artifact |
| secret rotation | old/new fake keys | logs record key type/identifier only |

Use synthetic fake values only. Do not use real production credentials in redaction tests.

## 8. Runtime credential inheritance policy

- API process receives only credentials it actually needs.
- Voice worker receives provider credential only when the selected provider requires it.
- Native/parser/model child processes receive no Supabase service secret or unrelated provider keys.
- Worker jobs reference credentials by approved secret identifier, not by copying secret values into job payloads.
- CI unit tests use fake credentials; live benchmarks receive only the provider key required for that benchmark.
- Local scripts read from environment/secret manager and never print values.
- Environment snapshots and debug dumps must redact all secret-like variables.

## 9. Incident response for confirmed exposure

1. Stop further exposure and identify credential type/consumer.
2. Revoke/rotate the credential at the provider.
3. Update all approved consumers with replacement.
4. Invalidate sessions/tokens/worker instances where applicable.
5. Inspect provider/database audit logs for unauthorized use.
6. Determine affected data and user scope.
7. Remove secret from current source/artifact/log locations where possible.
8. Preserve redacted forensic metadata; do not reproduce the secret in incident reports.
9. Re-run current tree/history/artifact scan.
10. Record rotation and closure evidence in the credential ledger.

Deleting a secret from the latest commit does not invalidate a credential already exposed in history or artifacts; rotation is mandatory for confirmed live credentials.

## 10. Findings

| ID | Severity | Finding |
|---|---|---|
| SCAN423-01 | HIGH | GitHub secret-scanning alert status is UNKNOWN because the alerts endpoint was inaccessible |
| SCAN423-02 | HIGH | no complete full-history/tree/artifact scan has been executed |
| SCAN423-03 | MEDIUM | three sampled Actions artifacts had zero matches for common credential patterns |
| SCAN423-04 | MEDIUM | path-specific Git history queries found no commits for 11 common secret paths, but renamed/alternate paths remain unexamined |
| SCAN423-05 | MEDIUM | admin script/provider/worker exception redaction needs dedicated tests |
| SCAN423-06 | MEDIUM | first page of Actions artifacts contains many retained benchmark/inventory artifacts; retention and content review remain |
| SCAN423-07 | LOW | current API Supabase error handling has useful status-only redaction behavior |

## 11. Acceptance gates

- [ ] GitHub secret scanning/push protection status is confirmed by an authorized administrator.
- [ ] Complete current-tree and reachable-history secret scan is executed.
- [ ] All generated frontend bundles, source maps, artifacts and logs are scanned.
- [ ] Runtime redaction tests cover API, provider, admin script, worker, trace and job error paths.
- [ ] No service credential is inherited by untrusted child processes.
- [ ] Confirmed secrets are rotated, not merely deleted from source.
- [ ] Artifact retention and privacy review are completed.
- [ ] Scanner output never prints secret values.
- [ ] No secret value or credential is accessed/changed by this batch.

## 12. Status and next batch

D-01 remains PENDING. Three representative GitHub Actions JSON artifacts passed a bounded common-token pattern scan, and path-specific history queries found no commits for eleven common secret-file paths. Full secret-scanning alerts, complete git history, all artifacts and deployment environments remain unverified.

No credential, source, artifact, environment, workflow, test, database, API, PR, merge, activation or deployment changed.

**Next Batch 424 — D-01 Credential Rotation Readiness, Secret Inventory Ownership and Deployment Rollback Matrix.**

- Define rotation ownership, consumer mapping and key version lifecycle.
- Map old/new key coexistence and rollback constraints across Render, CI and local admin scripts.
- Specify expiry/revocation propagation to workers and queued jobs.
- Define evidence and owner approval for credential rotation.
- Documentation-only; no credential rotation.
