# D-01 G1-A Post-Approval Branch Preflight Receipt and Source-Diff Review Protocol — Batch 486

**Document ID:** MINDLOOM-ARCH-491  
**Research batch:** 486  
**Status:** IN_RESEARCH / DRAFT — branch preflight design; no branch created  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 473, 474, 481, 485–490  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

This batch defines the evidence captured immediately after a valid G1-A approval and fresh implementation-branch creation, before the first source edit.

The preflight receipt must prove:
- approval is valid and baseline-bound;
- the branch was created from the exact approved main commit;
- the branch initially contains the same source tree;
- both G1-A target blob IDs match;
- the working tree is clean;
- no source/test diff exists yet;
- no unapproved path is staged or untracked;
- the implementation branch is not the documentation branch.

No branch is created by this document. Branch creation remains unauthorized until an explicit G1-A approval exists.

## 2. Branch preflight lifecycle

1. Validate approval receipt.
2. Fetch current main.
3. Compare main SHA to approved SHA.
4. Create fresh branch from that exact main SHA.
5. Record branch ref and commit/tree IDs.
6. Verify parent/ancestry and source blob IDs.
7. Verify clean working tree and zero diff.
8. Capture preflight receipt.
9. Run approved pre-change baseline tests.
10. Only after baseline receipt, begin G1-A source/test edits.

A failed step blocks all later steps. Do not create a branch first and attempt to reconcile the base afterward.

## 3. Branch creation and ancestry checks

Suggested branch name:
`work/g1-a-normalizer-<approved-main-short-sha>`.

For a local checkout, equivalent PowerShell preflight commands are:

```powershell
git fetch origin main
$approved = "9fc8cbb210a758fcd88481487e007f64ad81f6ac"
$current = git rev-parse 'origin/main^{commit}'
if ($current -ne $approved) { throw "Approved main SHA changed; reconfirm approval." }

$branch = "work/g1-a-normalizer-$($approved.Substring(0,8))"
git switch -c $branch $approved

$head = git rev-parse HEAD
$tree = git rev-parse 'HEAD^{tree}'
$parent = git rev-parse HEAD^

if ($head -ne $approved) { throw "Branch HEAD is not the approved base." }
git merge-base --is-ancestor $approved HEAD
if ($LASTEXITCODE -ne 0) { throw "Approved base is not an ancestor." }

git status --porcelain=v1 --untracked-files=all
git diff --exit-code $approved --
git diff --cached --exit-code
```

These commands are examples only. The approved SHA must be refreshed from the actual approval receipt; never paste an old SHA without rechecking main.

### 3.1 Branch checks

- Initial HEAD must equal approved main SHA.
- Initial tree SHA must equal approved main tree SHA.
- Parent/ancestry must prove branch descends from approved base.
- Branch name must not already point to unrelated work.
- If the branch name already exists, inspect and stop; do not overwrite/delete/rebase it automatically.
- No cherry-pick or merge from docs branch.
- No commit is created during branch creation.
- No source/test path is edited before baseline receipt.

## 4. Target blob verification

Verify from the branch tree:
- src/ai_engine.py = 70a6e7adb727831abadb1bfc74843815a259e15f;
- tests/test_lesson_graph_normalization_safety.py = ec259c60cec9eca83d146ad358d742d26296c3f8.

A mismatch blocks the preflight. Do not use the docs-branch versions or copy files across branches to force a match.

Also record:
- workflow blob SHA;
- root requirements SHA;
- science-core optional manifest SHA;
- graph_spec blob SHA.

These are environment/CI evidence dependencies, not G1-A edit permissions.

## 5. Clean-tree and zero-diff proof

Before the baseline test run:
- git status must report no staged, unstaged or untracked changes;
- no pre-existing G1-A patch may be present;
- no generated fixture/log is added to the repository;
- no source/test file outside the two-file allowlist is touched;
- staged and unstaged diff commands must return clean;
- branch tree must still equal approved main tree.

If the working tree is dirty:
- stop;
- do not run git clean, reset --hard, checkout -- or delete files;
- preserve user data;
- report exact changed path names only (never secret contents);
- ask for direction if cleanup or preservation requires owner choice.

Ignored files such as local environments are not automatically removed. Do not inspect or print secret values.

## 6. Preflight receipt schema

Required fields:

| Field | Meaning |
|---|---|
| preflight_id | stable receipt ID |
| approval_id | valid G1-A approval receipt |
| approved_main_sha | exact owner-approved main commit |
| observed_main_sha | fetched current main commit |
| main_tree_sha | current main root tree |
| implementation_branch | newly created branch name |
| branch_head_sha | initial branch HEAD |
| branch_tree_sha | initial branch tree |
| branch_parent_sha | initial parent commit |
| ancestry_verified | boolean result |
| target_blobs | exact path-to-blob map for two approved files |
| environment_blobs | workflow/requirements/optional manifest/graph_spec IDs |
| working_tree_clean | boolean |
| staged_diff_empty | boolean |
| unstaged_diff_empty | boolean |
| untracked_paths | empty list required |
| changed_paths | empty list required |
| preflight_command_log_sha256 | digest of safe command transcript |
| created_at_utc | timestamp |
| status | PASS / BLOCKED / STALE / REJECTED |

The receipt must not contain environment secrets, .env contents, private paths unrelated to the stage or learner data.

## 7. Source-diff review before first edit

Before the first edit, reviewer confirms:
- exact current normalizer signature and graph branch;
- current fail-open missing-cleaner predicate;
- current generate_lesson one-argument call;
- current four axis tests;
- two-file allowlist;
- no changes to graph_spec, prompt, sequence logic or API;
- no untracked/staged modifications;
- no branch divergence.

This is a source snapshot review, not a code review of a patch. It establishes the exact starting point for later diff review.

## 8. Baseline test transition

After preflight receipt PASS:
- install/use only the approved dependency tier;
- run the pre-change full unittest command;
- capture command, runtime, dependency versions, test collection, failures/errors/skips and logs;
- mark receipt BASELINE_RECORDED;
- do not edit until baseline receipt is complete.

If baseline test execution is not authorized, stop. A valid branch preflight does not grant test-execution permission.

## 9. Failure and recovery table

| Failure | Required state | Action |
|---|---|---|
| approval absent/ambiguous | BLOCKED | no branch |
| main SHA changed | STALE | refresh and reconfirm |
| source/test blob mismatch | STALE | redo source audit |
| branch base wrong | REJECTED | do not edit; create new branch only after reconfirmation |
| docs branch used | REJECTED | do not cherry-pick/rebase |
| dirty working tree | BLOCKED | preserve state; no auto-clean |
| target file already modified | BLOCKED | inspect ownership and ask direction |
| unapproved file staged | BLOCKED | do not commit |
| branch name collision | BLOCKED | inspect; do not overwrite |
| preflight receipt missing | BLOCKED | no baseline run/edit |
| baseline command not authorized | BLOCKED | no test run/edit |

## 10. Current state and next batch

- No branch exists.
- No branch preflight receipt exists.
- No baseline test command has been run.
- No source/test change has been made.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 487 — D-01 G1-A Source-Diff Review Rubric and Patch-Impact Evidence Map.**

- Define the line-level source diff review rubric for the normalizer change.
- Specify permitted vs forbidden hunks and exact semantic checks.
- Define evidence linking each changed line to G1-01–10 and NRM assertions.
- Specify diff review and rejection behavior before stage acceptance.
- Documentation-only; no branch, source/test edit, test execution or deployment.
