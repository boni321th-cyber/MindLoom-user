# PR0 Required-Check Semantics, Merge Gate and CI Evidence Provenance — Batch 282

**Document ID:** MINDLOOM-ARCH-287  
**Research batch:** 282  
**Status:** IN_RESEARCH / DRAFT — required-check contract; no branch protection or workflow changes  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 280–286

---

## 1. Executive result

A PR0 required check must mean exactly one thing:

**The exact commit proposed for merge was scanned completely; every required source and candidate was accounted for; the report passed schema, semantic and JCS integrity; and the complete artifact bundle was uploaded and verified.**

GitHub status semantics introduce an important trap:
- skipped jobs report Success;
- skipped and neutral conclusions are treated as success for dependent checks;
- a workflow skipped by path filters may leave a required check waiting/expected;
- merge queues require a separate merge_group event trigger.

Therefore a required PR0 check must not be a conditionally skipped job. It must be one stable, always-triggered gate job whose final step explicitly verifies report_status=COMPLETE, all integrity gates and artifact upload success. PARTIAL/FAILED must return a failing check.

## 2. Required-check success contract

The check succeeds only if every predicate is true:

1. Event commit SHA is immutable and recorded.
2. The exact commit/tree/blob manifest is complete.
3. All required source files are acquired and hash-verified.
4. All required source files parse under the pinned runtime.
5. Every candidate node has a terminal classification.
6. All required records and cross-file relationships resolve.
7. All required invariants reconcile.
8. No fatal or blocking partial finding exists.
9. Report passes Draft 2020-12 structural validation.
10. Semantic validation passes.
11. JCS canonicalization and report-content digest verification pass.
12. Execution receipt passes schema and digest validation.
13. One complete archive is built and member hashes verify.
14. Artifact upload succeeds and returns artifact metadata.
15. Post-upload verification confirms the artifact is bound to the same run/commit/attempt.
16. Final gate step exits 0 only after all previous predicates pass.

If any predicate is false, missing or NOT_EVALUATED, the required check fails.

## 3. GitHub status conclusion semantics

Official GitHub documentation states that skipped jobs report Success and skipped/neutral conclusions are treated as success for dependent checks. Required status checks accept successful, skipped or neutral states; failures, cancellations and timeouts do not satisfy the requirement.

This is not compatible with a design where "skipped" means "not audited". PR0 must not rely on skipped/neutral to represent a valid audit.

| GitHub conclusion/status | PR0 interpretation | Required check result |
|---|---|---|
| success | all PR0 predicates passed | pass |
| failure | any blocking parser/schema/digest/artifact failure | fail |
| timed_out | run did not complete within limit | fail |
| cancelled | run interrupted | fail/block |
| stale | GitHub marked check stale | fail/block until fresh run |
| action_required | manual action required | fail/block |
| neutral | not a valid PR0 completion | fail/block by explicit final gate |
| skipped | audit did not execute; never a valid pass | prevent by workflow design; if observed, treat as missing evidence |
| queued/in_progress/expected/pending | not complete | remain blocking |
| startup_failure | workflow could not start | fail/block |

The GitHub platform may treat skipped/neutral as successful for dependencies; the PR0 workflow must make the gate job non-skippable and fail explicitly when the parser is not executed.

## 4. Workflow trigger and branch-protection design

### 4.1 Required events
- pull_request: audit the merge commit proposed by the PR.
- merge_group: required if the repository uses a merge queue.
- workflow_dispatch: optional manual diagnostic rerun; it is not a substitute for the required PR check.
- push to protected main: optional post-merge baseline audit.

### 4.2 No path filters
Do not use paths or paths-ignore on a workflow that supplies a required check. A PR that does not match the path filter may not produce the expected check. Instead, run the inexpensive static audit on every PR and let the manifest determine relevant content.

### 4.3 No conditional gate job
- no job-level conditional that can skip the required job;
- no continue-on-error on parser/schema/JCS/artifact gates;
- no optional dependency job required by the gate;
- no matrix where one required member can be skipped;
- no dependency chain that allows the final gate to pass when the audit job is skipped.

Prefer one required job with one stable name and a final verification step. Optional diagnostics may run conditionally, but they cannot replace or skip the gate.

### 4.4 Merge queue
If a merge queue is enabled, add merge_group as a workflow trigger and audit the merge-group commit. Otherwise the required status check may not be reported for the queued merge candidate.

### 4.5 Branch protection
Only after an approved PR0 implementation produces stable successful checks:
- configure the exact PR0 check name as required;
- select GitHub Actions as expected source where available;
- require the check on the protected branch;
- require the merge-group check if a queue is enabled;
- do not alter branch protection in this research batch.

## 5. Final gate algorithm

The final gate reads the generated status envelope and verifies:
- source commit equals the event commit;
- workflow event is supported;
- parser status is COMPLETE;
- report status is COMPLETE;
- all required file counts reconcile;
- all candidate classification counts reconcile;
- unclassified/not-evaluated required candidates are zero;
- schema and semantic validation are PASS;
- JCS algorithm/version and digest are PASS;
- execution receipt is valid;
- archive member list is exact;
- archive SHA-256 matches the pre-upload value;
- upload step completed successfully;
- artifact ID/name/run/attempt metadata is present and matches current context.

Then exit 0 only if every check passes; otherwise exit non-zero.

The final gate must not accept an empty status file, missing parser output, unknown status, missing artifact or skipped parser step.

## 6. CI evidence provenance identity

The in-archive execution receipt should bind:

### Repository and commit
- repository owner/name;
- event name;
- source commit SHA;
- PR head SHA and base SHA where applicable;
- merge commit SHA;
- merge-group SHA where applicable;
- tree SHA;
- source-manifest digest.

### Workflow and run
- workflow ID;
- workflow name;
- workflow path;
- run ID;
- run number;
- run attempt;
- job ID/name;
- check suite ID where available;
- event ref/base ref;
- runner OS/image release.

### Toolchain and actions
- Python implementation/full version;
- Git version/object format;
- audit lockfile digest;
- package versions and wheel hashes;
- action repositories and full commit SHAs;
- parser/extractor/schema/JCS versions;
- process isolation and resource-limit state.

### Results
- report status;
- candidate counts;
- unresolved/unsupported counts;
- invariant results;
- schema/JCS results;
- parser process exit codes;
- archive member hashes;
- job/check conclusion.

Do not include secrets, environment dumps, local absolute paths, credential-bearing remote URLs or learner data.

## 7. Artifact identity without circular digests

The report and execution receipt are included in the archive. The archive's own digest and artifact ID are only known after archive creation/upload.

Avoid self-reference:
- in-archive receipt contains source/run/toolchain/test identities and report digest;
- archive contains SHA256SUMS for each member;
- archive SHA-256 is calculated before upload and recorded in post-upload workflow summary;
- artifact ID/name/URL/retention metadata are recorded after upload in the job summary or a separate upload metadata record;
- do not rewrite the in-archive receipt after upload and re-upload the archive;
- do not include the archive's own digest inside itself.

The post-upload metadata binds the artifact to the run but is not part of the canonical report-content digest.

## 8. Native GitHub Actions check provenance

- Use the native job/check created by GitHub Actions.
- Do not manually create a second check run through the REST API using GITHUB_TOKEN.
- Do not create a custom commit status for the same gate.
- Keep one stable job name.
- Verify the check is attached to the exact merge commit/merge-group SHA.
- Verify the latest check suite for the workflow is the one branch protection evaluates.
- If an expected-source GitHub App restriction is configured, ensure it matches the Actions-generated check.

This avoids duplicate/misattached check runs and ambiguous required-check identity.

## 9. Skipped/neutral/cancelled safeguards

### Skipped
- No job-level conditional skip.
- No path filters.
- The parser command is a mandatory step.
- Final gate checks that parser execution receipt exists.
- A skipped optional step cannot be the sole evidence for a required predicate.

### Neutral
- Never deliberately return neutral for PARTIAL, FAILED or "not applicable".
- If no source changes are relevant, still run the parser against the exact manifest; no neutral shortcut.

### Cancelled
- Cancellation produces no successful artifact.
- The required check remains blocking until a fresh successful run completes.
- Rerun uses a new run attempt and artifact identity.

### Timeout/stale
- Timeout or stale check does not pass.
- A new run must be completed against the same or updated exact commit.
- Do not reuse a prior commit's successful artifact.

## 10. CI run identity and event matrix

| Event | Source commit to audit | Required check? | Artifact |
|---|---|---|---|
| pull_request | GitHub PR merge commit | yes | complete or diagnostic |
| merge_group | merge queue candidate commit | yes if queue enabled | complete or diagnostic |
| push to main | pushed commit | optional baseline audit | complete or diagnostic |
| workflow_dispatch | selected immutable commit | no merge gate by itself | diagnostic or complete |
| schedule | not recommended initially | no | none |
| release/deploy | not in PR0 scope | no | none |

For pull_request, record head/base/merge SHAs separately. The report must say which exact commit was parsed.

## 11. Required-check failure matrix

| Condition | Report status | Job/check |
|---|---|---|
| All source, parser, schema, JCS and artifact gates pass | COMPLETE | success |
| Unsupported required syntax | PARTIAL | failure |
| Required source file parse failure | PARTIAL | failure |
| Source hash/tree mismatch | FAILED | failure |
| Worker timeout/crash | FAILED | failure |
| Schema invalid | FAILED | failure |
| JCS mismatch | FAILED | failure |
| Artifact archive invalid | FAILED | failure |
| Upload failure | FAILED | failure |
| Parser step skipped | no valid report | failure |
| Job skipped | no check evidence | must be prevented; observed skip is not acceptable |
| Job neutral | no valid report | fail via final gate |
| Job cancelled | INTERRUPTED | cancelled/block |
| Merge queue event omitted | no merge-group check | merge blocked |
| Required check name changed unexpectedly | check identity mismatch | merge blocked |

## 12. Acceptance criteria

- [ ] One stable, non-skippable PR0 gate job.
- [ ] Workflow runs on every pull_request; no path filters.
- [ ] merge_group event included if merge queue is active.
- [ ] No pull_request_target.
- [ ] No secrets/write permissions.
- [ ] No continue-on-error on required steps.
- [ ] Final gate validates report COMPLETE and all digest/artifact predicates.
- [ ] Skipped/neutral cannot represent PR0 success.
- [ ] Native Actions check only; no duplicate manual check run.
- [ ] Check is bound to exact merge/merge-group commit.
- [ ] Artifact identity and post-upload metadata are bound to run/attempt.
- [ ] Branch protection is changed only after separate owner approval.

## 13. Open questions

- Is a merge queue enabled on MindLoom-user? Not verified.
- What exact required-check names currently exist? Not verified.
- Is an expected-source GitHub App restriction configured? Not verified.
- What exact workflow path supplies the current CI run? Not verified.
- Will branch protection use classic protection or rulesets? Not verified.
- Which exact GitHub artifact upload action commit is approved? Not selected.

## 14. References

- GitHub status checks and conclusion semantics: https://docs.github.com/en/pull-requests/reference/status-checks
- Troubleshooting required status checks and merge_group: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- GitHub workflow cancellation behavior: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation
- GitHub workflow run/check conclusions: https://docs.github.com/en/rest/actions/workflow-runs

## 15. Next batch

**Batch 283 — PR0 Merge Queue, Branch Protection and Required-Check Configuration Audit.**

- Verify whether main uses classic branch protection or rulesets.
- Inspect required check names, expected GitHub App source and merge-queue settings.
- Verify if merge_group event is needed and whether existing workflows provide checks for it.
- Define the minimum safe branch protection change after owner approval.
- Documentation-only; no branch protection, workflow or merge changes.
