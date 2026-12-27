# PR0 Merge Queue, Branch Protection and Required-Check Configuration Audit — Batch 283

**Document ID:** MINDLOOM-ARCH-288  
**Research batch:** 283  
**Status:** AUDIT PARTIAL — CI job names verified; branch protection/ruleset/merge-queue settings not accessible through available GitHub connector actions  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 281–287

---

## 1. Executive result

The latest verified push workflow run for main commit 58b2f5a... has four jobs:

| Job/check name | Result | Interpretation |
|---|---|---|
| migration-validation | success | Completed |
| web-build | success | Completed |
| unit-tests | success | Completed |
| topic-benchmark | skipped | Did not execute; must not be treated as benchmark evidence |

The workflow itself concluded success. This confirms current CI job names and run outcomes, but **does not prove which checks are required by branch protection**.

The connected GitHub action inventory available in this session has no branch-protection/ruleset read endpoint, merge-queue settings endpoint or workflow-tree listing. Therefore these settings remain UNKNOWN. No web inference, guessed configuration or settings mutation is used as a substitute.

## 2. Verified CI check inventory

Source:
- Workflow: MindLoom core tests
- Workflow ID: 449945844
- Run ID: 51945077672
- Event: push
- Commit: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443
- Run conclusion: success

Jobs:
- migration-validation — success
- web-build — success
- unit-tests — success
- topic-benchmark — skipped

The topic-benchmark result is skipped, not passed. GitHub documentation says skipped jobs report Success and do not block a PR even if configured as a required check. It must not be used as evidence that topic benchmarks executed.

No artifact was attached to this historical run according to the prior artifact audit. Therefore the successful workflow does not provide a reproducible parser/CCM artifact.

## 3. Branch protection and ruleset state

| Setting | Current evidence | Status |
|---|---|---|
| Default branch is main | main commit refs have been queried | VERIFIED |
| Classic branch protection exists | No supported read action available | UNKNOWN |
| Repository rulesets exist | No supported read action available | UNKNOWN |
| Required status-check names | Job names known; settings not readable | UNKNOWN |
| Expected GitHub App source for checks | Not readable | UNKNOWN |
| Require PR before merge | Not readable | UNKNOWN |
| Require branches up to date | Not readable | UNKNOWN |
| Merge queue enabled | Not readable | UNKNOWN |
| Merge queue required checks | Not readable | UNKNOWN |
| Force-push restriction | Not readable | UNKNOWN |
| Branch deletion restriction | Not readable | UNKNOWN |
| Bypass actors | Not readable | UNKNOWN |

This is a capability limitation of the connected GitHub action set, not proof that settings are absent. The exact configuration must be inspected in GitHub repository Settings or through a GitHub API integration with branch-protection/ruleset read permission.

## 4. Why the current CI result does not establish a protected merge gate

- A successful push workflow does not prove that its jobs are required on pull requests.
- A skipped topic-benchmark job can report success under GitHub's status semantics.
- The current run was triggered by push, not merge_group.
- No artifact is attached to prove a source-bound CCM.
- The exact workflow YAML path and workflow-level conditions remain unverified.
- The required status check may be tied to a job name, workflow name or expected GitHub App source; none of the repository settings were readable here.

Therefore do not claim that main is protected or that all required checks are enforced.

## 5. Recommended future main protection baseline

Subject to owner review and repository plan/feature availability:

### Required checks
- Keep existing successful checks that are appropriate for every code PR:
  - migration-validation;
  - web-build;
  - unit-tests.
- Add PR0 Capability Coverage Manifest only after the PR0 implementation is separately approved and the check has produced stable, successful artifacts.
- Do not require topic-benchmark while it remains skipped or optional.
- Require the check from the expected GitHub Actions app where GitHub offers that setting.

### Pull request and update policy
- Require pull requests for main.
- Require at least one independent approval if the repository's contributor model supports it.
- Dismiss stale approvals when new commits materially change the reviewed code.
- Require conversation resolution.
- Require the branch to be up to date or use a merge queue, but do not enable both policies without understanding their interaction.
- Restrict force pushes and branch deletion.
- Limit bypass actors and document any emergency bypass.
- Add CODEOWNERS for architecture/workflow files only after a reviewed ownership map exists.

### Merge queue
- First verify feature availability for this repository owner/account and plan.
- If enabled, every required GitHub Actions workflow must include merge_group.
- The PR0 gate must scan the exact merge-group candidate commit, not the old PR head artifact.
- Never reuse an earlier successful PR artifact for a changed merge-group SHA.

## 6. Exact required-check activation sequence

1. Read current branch protection/ruleset settings with an authorized GitHub endpoint or repository Settings UI.
2. Export current settings as a before-state record.
3. Verify workflow path, event triggers and current job names.
4. Implement PR0 only after D-01–D-14 and separate PR0 authorization.
5. Run PR0 in report-only mode without making it required.
6. Verify successful complete artifact, source commit and check provenance on a test PR.
7. Verify PARTIAL/FAILED produce a failing check.
8. Verify skipped/cancelled/merge_group behavior.
9. Record exact check name and expected source.
10. Obtain separate owner approval to add the required check to main.
11. Change one protection setting at a time and record after-state.
12. Test a normal PR and, if enabled, a merge-queue candidate.
13. Preserve rollback instructions and settings snapshot.

No branch protection/ruleset change is authorized by research permission.

## 7. Required settings evidence to collect later

The final branch-protection audit should include:
- repository visibility and owner type;
- default branch;
- classic branch protection rules for main;
- repository and organization rulesets that target main;
- required status-check contexts;
- expected source GitHub App for each required check;
- strict/up-to-date requirement;
- required approving reviews and stale approval dismissal;
- code-owner review requirement;
- conversation resolution requirement;
- force-push/deletion restrictions;
- bypass actors/roles;
- merge queue enabled/disabled and merge-group check list;
- repository/organization plan features relevant to merge queues;
- settings retrieval timestamp and evidence source.

Do not record secrets or personal tokens.

## 8. Current decision

- Current CI job names: verified.
- Current push-run outcomes: verified.
- Branch protection/ruleset state: UNKNOWN.
- Merge queue state: UNKNOWN.
- Required check list: UNKNOWN.
- Expected GitHub App source: UNKNOWN.
- Workflow YAML path: UNVERIFIED.
- Branch protection mutation: NOT AUTHORIZED.
- PR0 implementation: NOT AUTHORIZED.
- Merge/deployment: NOT AUTHORIZED.

## 9. External references

- GitHub status checks: https://docs.github.com/en/pull-requests/reference/status-checks
- GitHub protected branches and required checks: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
- Troubleshooting required status checks and merge_group: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- GitHub merge queue eligibility: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/merging-a-pull-request-with-a-merge-queue

## 10. Next batch

**Batch 284 — PR0 CI Run Evidence Reconciliation, Test Count Discrepancy and Artifact Gap.**

- Reconcile the 655-test summary with the 654 parsed named test lines.
- Verify whether the 655 figure counts one class/summary item differently or whether a test result is missing from the log parser.
- Re-audit the run's job logs, skipped benchmark and absent artifacts.
- Define a machine-verifiable CI evidence receipt that distinguishes tests collected, tests executed, skipped, failed and reported.
- Documentation-only; no tests rerun, workflow, branch protection or source changes.
