# D-01 G1-A Approval-Package Cross-Document Consistency and Final No-Go Audit — Batch 484

**Document ID:** MINDLOOM-ARCH-489  
**Research batch:** 484  
**Status:** FINAL NO-GO AUDIT — package internally aligned; G1-A PENDING OWNER APPROVAL  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Current source tree:** a14be715cb0614d1564bf00812a373df8ab0809e  
**Parent:** Documents 463–488

---

## 1. Executive result

The G1-A approval package is internally aligned after the clarification in Document 486.

No hidden G1-B/C, dependency, CI, frontend, database, PR, merge or deployment permission is present in the G1-A scope. The two-file source/test allowlist is consistent across the final decision brief, approval protocol, preflight and test design.

**Final state:** READY FOR OWNER REVIEW, PENDING OWNER APPROVAL. This audit does not authorize implementation.

## 2. Cross-document consistency matrix

| Concern | Canonical source | Supporting documents | Audit result |
|---|---|---|---|
| G1-A requirement IDs | 463 | 478, 485 | consistent: G1-01–10 |
| NRM case IDs and expected outcomes | 463 | 478, 479, 481, 482 | consistent: NRM-001–010 |
| Fixed safety invariants | 471 | 472, 485 | FSI and I namespaces remain distinct |
| Test/source allowlist | 471 | 473, 474, 475, 480, 485 | consistent: two files only |
| Current source baseline | 471/472 | 480, 485, 488 | main SHA and blobs match |
| Normalizer signature | 467 | 478, 479, 480, 485 | keyword-only default false |
| Public generation call | 467 | 478, 479, 485 | one-argument call unchanged |
| Validator failure behavior | 467 | 474, 478, 479 | missing/non-callable/raising/invalid result deny |
| Expression handling | 467 | 474, 479 | original expression retained after valid internal check |
| Axis/graph-count behavior | 467 | 474, 478, 479 | current maximum two and axis rules preserved |
| Sequence behavior | 467 | 478, 481 | unchanged; five existing sequence tests |
| Optional import proof | 463 | 467, 474, 476, 481 | fresh child process required |
| Fixture and digest | 464/482 | 478 | fixture profile separate from receipt profile |
| Existing call sites | 480 | 481, 488 | three test files; only graph safety file needs refactor |
| Uncollected module-level tests | 471/480 | 481, 488 | generation-retry and output-budget modules not CI evidence |
| CI command/trigger | 459/474 | 476, 488 | unittest discovery; work/** triggers workflow |
| Approval scope | 485 | 486, 487 | exact Document 485 reference now explicitly accepted |
| Source drift | 486 | 487, 488 | event-based stale/reconfirm gate consistent |
| Rollback safety | 484 | 485 | fail-open baseline rollback prohibited |

## 3. Resolved wording ambiguity

Documents 486 and 487 are now aligned:

- A bare “approve G1-A” is not enough if action and scope remain ambiguous.
- An explicit approval that says “approve G1-A as scoped in Document 485, including the listed source/test edits and deterministic local test execution” is sufficient because Document 485 pins the base SHA, paths, exit gates and exclusions.
- The approval is still tied to the exact main SHA in Document 485.
- Any source/main drift makes it stale and requires reconfirmation.
- This clarification does not grant G1-B/C, PR, merge or deployment permission.

Document 486 was updated to state this explicitly.

## 4. Final G1-A scope lock

### Allowed after explicit approval

- Change only AIEngine._normalize in src/ai_engine.py.
- Change only tests/test_lesson_graph_normalization_safety.py.
- Add the keyword-only allow_graph_draw default-deny control.
- Require literal True, string expression, callable cleaner, ordinary exception containment and non-empty string validator result.
- Preserve existing axis, graph count, math/text and sequence behavior.
- Refactor four graph-axis tests to explicit internal positive path with deterministic cleaner stub.
- Add NRM-001–010 and strict validator-return negatives.
- Add fresh-process optional-import proof.
- Run deterministic G1-A tests and capture receipts.

### Explicitly excluded

- API route sanitizer and graph handler registry spy (G1-B).
- Persistence and assessment prompt projection (G1-C).
- New API test module.
- Frontend/visual rendering or browser changes.
- graph_spec source edits.
- Dependencies or requirements changes.
- CI workflow edits or new jobs.
- Database schema/RLS/grants/migrations.
- PR creation, merge, rebase, cherry-pick or deployment.

## 5. Final no-go checklist

Implementation must not start if any item is true:
- [ ] No explicit G1-A owner approval exists.
- [ ] Approval does not reference the exact Document 485 scope or does not explicitly authorize source/test edits and deterministic test execution.
- [ ] Approved main SHA differs from current main.
- [ ] Either target blob differs from the pinned source/test blob.
- [ ] Branch is based on docs/mindloom-architecture-plan.
- [ ] Working tree is dirty before edits.
- [ ] The diff includes any path outside the two-file allowlist.
- [ ] A non-True authorization value can retain a graph.
- [ ] Missing/non-callable/raising/invalid validator can retain a graph.
- [ ] Public generate_lesson receives an authorization channel.
- [ ] Math/text/sequence behavior changes unexpectedly.
- [ ] NRM-001–010 or required regressions are absent, skipped or failing.
- [ ] Optional-import test does not run in a fresh child process.
- [ ] Full-suite or CI regression is unexplained.
- [ ] Safe rollback would restore fail-open graph acceptance.

## 6. Final stage decision table

| Gate | Status |
|---|---|
| Architecture and requirement traceability | COMPLETE FOR REVIEW |
| Source/test inventory | COMPLETE FOR REVIEW |
| Test/oracle design | COMPLETE FOR REVIEW |
| Baseline revalidation | CURRENT |
| Owner approval | PENDING |
| Implementation branch | NOT CREATED |
| Source/test implementation | NOT STARTED |
| Test execution | NOT RUN |
| Stage-A acceptance | NOT APPLICABLE |
| G1-B/C | BLOCKED |
| Merge/deployment | NOT APPROVED |

## 7. Conclusion

G1-A is ready for an explicit owner decision, but the research-continuation permission in this conversation is not that decision. No source/test change should begin until a valid G1-A approval is received and the fresh-branch preflight passes.

**Next Batch 485 — D-01 G1-A Approval-Package Final Integrity Check and Implementation Handoff Readiness.**

- Re-fetch Document 486 after its approval-scope clarification and all G1-A core documents.
- Verify the master plan/README batch index and approval wording.
- Confirm no source baseline or path drift.
- Publish one final implementation-handoff readiness result.
- Documentation-only; no approval request, branch, source/test edit, test execution or deployment.
