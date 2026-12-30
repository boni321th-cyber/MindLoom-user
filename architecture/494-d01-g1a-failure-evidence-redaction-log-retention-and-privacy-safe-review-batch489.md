# D-01 G1-A Failure Evidence Redaction, Log Retention and Privacy-Safe Review — Batch 489

**Document ID:** MINDLOOM-ARCH-494  
**Research batch:** 489  
**Status:** IN_RESEARCH / DRAFT — evidence privacy protocol; no logs or artifacts created  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 470, 474, 476 and 488  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

G1-A uses synthetic fixtures and should not require learner data, provider credentials, Supabase secrets or production payloads. Evidence logs must prove the test result without exposing those values.

The safest policy is:
- do not load live credentials into G1-A test processes;
- do not print raw environment values or full provider/API payloads;
- keep subprocess output to fixed status markers;
- redact any failure message before it is retained or hashed;
- hash the final redacted artifact, not the unredacted source;
- preserve source/test IDs and assertion metadata while removing sensitive values.

No log, receipt artifact or test result was created by this research.

## 2. Sensitive-data threat inventory

| Data class | Example risk | Evidence handling |
|---|---|---|
| Provider secrets | GROQ_API_KEY, Gemini/API tokens | never load into G1 test process; never log |
| Supabase secrets | service-role key, access token, Authorization header | never load; never log |
| Learner content | uploaded notes, lesson prompts, personal answers | not part of G1-A fixture; redact if unexpectedly present |
| Request payloads | raw API body or generated lesson | do not log; use synthetic fixture IDs |
| Environment | full os.environ dump | prohibited |
| Local paths | Windows username/home directory | replace with repository-relative paths |
| CI credentials | GH_TOKEN/GITHUB_TOKEN | never print or serialize |
| Provider responses | model output containing private text | not used by G1-A; do not capture |
| Tracebacks | exception message may embed expression/input | retain class and safe category; redact raw content |
| Test fixture | synthetic three-step NRM fixture | safe to retain with fixture ID/digest |

## 3. G1-A logging allowlist

Allowed in receipts/logs:
- test module and method name;
- canonical NRM case ID/subcase label;
- assertion category;
- exception class name;
- repository-relative source path and line number;
- commit/tree/blob IDs;
- Python/dependency versions;
- command argv with secret values removed;
- process exit code;
- counts and duration;
- fixed child-process pass/fail marker;
- fixture ID and digest.

Prohibited:
- raw environment values;
- access tokens, API keys, service-role keys or cookies;
- Authorization headers;
- full HTTP request/response bodies;
- learner notes or personal data;
- raw model prompt/completion;
- complete subprocess environment;
- unredacted absolute paths containing user profile names;
- secret-bearing command-line arguments.

## 4. Redaction pipeline

1. **Prevent:** do not inject secrets or learner data into the test environment.
2. **Capture minimally:** record test identity and safe failure category rather than full payload.
3. **Redact:** remove token/header patterns, credentials, query strings and private absolute paths before retaining output.
4. **Validate:** scan the final log/receipt for known secret patterns and forbidden fields.
5. **Hash:** compute SHA-256 over the exact final redacted bytes.
6. **Store:** retain only the redacted artifact and its digest.
7. **Review:** reviewer sees safe failure context and source/test identity.

Never hash an unredacted log and then alter the log; that invalidates the digest. Redaction occurs before final digest generation.

### 4.1 Redaction patterns

At minimum detect:
- common provider key prefixes and long opaque key strings;
- JWT-like three-segment bearer tokens;
- Authorization/Bearer headers;
- Supabase service-role/access tokens;
- query parameters named key, token, secret, auth or signature;
- password/secret assignments;
- environment dumps;
- absolute paths under user home/profile directories.

Pattern matching is a defense-in-depth control, not proof that all secrets are found. The stronger control is to keep credentials out of the process.

## 5. Child-process output policy

NRM-009 child process should emit only:
- one fixed success marker when import blocking and downgrade assertions pass;
- one fixed failure category and non-sensitive code on failure.

It must not print:
- the full fixture;
- expression text;
- sys.path;
- environment;
- imported module inventory;
- exception message if it may contain input values.

The parent test records child exit code, bounded stdout/stderr, elapsed time and receipt ID. On timeout, record TIMEOUT without dumping child environment.

## 6. CI log privacy

The existing workflow may print:
- unittest test names;
- assertion tracebacks;
- package installation output;
- disposable PostgreSQL migration messages;
- frontend build diagnostics.

G1-A must not change the workflow to upload new artifacts. If the existing CI log unexpectedly contains secret or learner data:
- do not quote it in a PR/comment/report;
- restrict sharing and access according to repository policy;
- record only the affected run ID and safe incident category;
- if a credential was exposed, revoke/rotate it through the appropriate owner workflow;
- treat the evidence artifact as compromised and issue a new redacted receipt.

No claim is made that current GitHub Actions log retention is a particular number of days; actual repository/org settings must be checked when a real run exists.

## 7. Retention and access

Proposed evidence storage:
- receipt JSON: minimal metadata and digests only;
- sanitized test log: private/restricted artifact or approved evidence location;
- raw unredacted logs: do not retain unless a separate incident/legal policy requires it;
- fixture source: synthetic, versioned and digest-bound;
- no evidence artifacts added to the G1-A two-file code diff.

Retention duration must follow the repository/organization policy. If no policy is known, do not invent one or upload sensitive artifacts to a public repository. A proposed 30-day retention may be used only after the owner confirms the storage location and access policy.

## 8. Reviewer privacy checklist

- [ ] No secret value appears in receipt/log.
- [ ] No learner content or real prompt/completion appears.
- [ ] Environment values are not dumped.
- [ ] Local absolute paths are removed.
- [ ] Subprocess output contains only fixed markers/categories.
- [ ] Assertion expected/actual values are synthetic and bounded.
- [ ] Redaction happened before hashing.
- [ ] Artifact digest matches retained bytes.
- [ ] Public CI log exposure is assessed before sharing.
- [ ] No raw logs are committed to the two-file G1-A diff.
- [ ] Reviewer can verify result using case IDs and source SHA without sensitive payloads.

## 9. Failure handling

| Finding | Response |
|---|---|
| suspected secret in log before storage | discard raw output; regenerate safe diagnostic |
| secret discovered after artifact publication | mark artifact compromised; restrict access; rotate credential if exposed; issue new receipt |
| learner data in test fixture | reject fixture; replace with synthetic data under approved scope |
| redaction changed bytes after hashing | reject digest; redact first and recompute |
| artifact missing | evidence incomplete; do not infer pass |
| public CI log includes sensitive value | stop sharing; incident handling; do not repeat value |
| raw subprocess environment printed | reject NRM-009 evidence and correct test |
| redaction removes necessary failure context | preserve safe exception class, assertion ID and project frame; do not restore raw payload |

## 10. Current state and next batch

- No logs or artifacts were generated.
- No secrets or learner data were accessed for G1-A.
- No test was executed.
- No source/test/CI/storage change was made.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 490 — D-01 G1-A Stage-A Evidence Retention, Artifact Access and Review Handoff Decision Matrix.**

- Define how local receipts, GitHub Actions logs and reviewer artifacts are referenced without changing the code diff.
- Specify access boundaries and ownership for evidence artifacts.
- Define evidence deletion/expiry and supersession without losing audit traceability.
- Clarify what can be public versus restricted.
- Documentation-only; no artifact upload, log creation, source/test edit or CI change.
