# PR0 Artifact Attestation, OIDC Permissions and Provenance Trust-Policy Decision — Batch 298

**Document ID:** MINDLOOM-ARCH-303  
**Research batch:** 298  
**Status:** RESEARCH COMPLETE — attestation available; recommended for approved baseline only, not every PR  
**Repository:** boni321th-cyber/MindLoom-user  
**Repository visibility/owner:** public / personal user account (verified through GitHub repository metadata)  
**Parent:** Documents 281, 282, 296 and 302

---

## 1. Executive result

GitHub artifact attestations are available for this repository because it is public. GitHub documents that Free, Pro and Team plans can use artifact attestations for public repositories; private/internal repositories on those plans require GitHub Enterprise Cloud.

However, GitHub explicitly recommends not signing frequent builds that are only for automated testing. The PR0 report is a frequent CI evidence artifact, not a released executable or package.

Decision:
- **Do not add artifact attestation to every pull_request PR0 run.**
- Keep the PR0 required check on the least-privilege read-only workflow.
- If a durable, owner-approved baseline report is later needed, consider one separate attestation on a trusted push to main after architecture approval and branch protection verification.
- Do not grant id-token:write or attestations:write to the untrusted PR parser job.

No OIDC, signing, attestation or workflow permissions were enabled in this batch.

## 2. Repository and feature eligibility

Verified through GitHub repository metadata:
- repository: boni321th-cyber/MindLoom-user;
- visibility: public;
- owner type: User;
- default branch: main.

GitHub's current documentation states:
- artifact attestations are available on current GitHub plans;
- Free, Pro and Team plans support attestations for public repositories;
- private/internal repositories on those plans require GitHub Enterprise Cloud.

Therefore feature availability is not a blocker for this public repository. This does not imply that attestation should be enabled for every PR.

## 3. What an artifact attestation proves

GitHub artifact attestations create cryptographically signed claims about:
- the workflow associated with an artifact;
- repository and organization identity;
- environment;
- source commit SHA;
- triggering event;
- OIDC identity claims and build provenance.

The attestation must be cryptographically verified. The verifier must validate the signer/workflow identity and apply an explicit trust policy.

An attestation does not prove:
- the source code is safe;
- the report's semantic claims are correct;
- the parser has no bugs;
- independent numerical oracles passed;
- resource budgets are safe;
- the workflow was correctly reviewed;
- the artifact is suitable for production.

GitHub warns that attestations are not a guarantee that an artifact is secure. They establish where/how it was built and allow consumers to evaluate provenance.

## 4. Required permissions

GitHub's documented minimum for generating an artifact attestation for a file is:

- contents: read;
- id-token: write;
- attestations: write.

Do not add:
- contents: write;
- actions: write;
- packages: write;
- artifact-metadata: write;
- deployments: write;
- pull-requests: write.

artifact-metadata:write is only relevant to optional linked-artifact storage records and is not needed for the proposed PR0 report attestation.

The id-token:write permission allows the job to request an OIDC token. It must be scoped to a separate, trusted job and never granted to the untrusted pull_request parser job.

## 5. Attestation workflow separation

### 5.1 Pull request job
- Trigger: pull_request.
- Token: contents:read only.
- No secrets.
- No OIDC permission.
- No attestation action.
- Generates and verifies the report/artifact.
- Required check succeeds only after read-back integrity verification.

### 5.2 Optional protected-main attestation job
Only if the owner approves:
- Trigger: push to protected main.
- Depends on a COMPLETE PR0 report and successful artifact read-back.
- Downloads the exact report bundle artifact by artifact ID.
- Verifies the bundle digest and member hashes again.
- Attests the exact inner bundle file (for example ccm-bundle.zip) using subject-path.
- Uses a separate job with only contents:read, id-token:write and attestations:write.
- Does not execute application source or tests after OIDC is enabled.
- Does not use pull_request_target.
- Does not run for fork PRs, workflow_dispatch, schedule or untrusted refs.
- Does not push to an OCI registry or create linked artifact storage records.

This job is optional and non-required for ordinary PR merges. The required PR0 status check remains the report-integrity gate, not the attestation job.

## 6. Attestation subject

Preferred subject:
- the exact canonical report bundle file, not the mutable artifact name or download URL.

The subject digest is the SHA-256 of the exact bundle bytes. The attestation records provenance for those bytes.

Do not attest:
- every individual JSON file;
- source code or documentation;
- every intermediate parser output;
- every PR test artifact;
- artifacts that are not retained or consumed.

If a baseline report bundle is attested, the artifact manifest and execution receipt must be inside that bundle and the subject digest must match the exact bundle file.

An SBOM attestation is a separate operation and should be considered only when the SBOM is a reviewed artifact with an explicit consumer.

## 7. Trust policy for verification

A valid attestation must satisfy all of these:
- issuer is GitHub Actions OIDC;
- repository is exactly boni321th-cyber/MindLoom-user;
- repository owner identity matches the expected account;
- workflow identity matches the reviewed PR0 attestation workflow path;
- source ref is refs/heads/main;
- event is push;
- source commit SHA equals the execution receipt;
- artifact subject SHA-256 equals the downloaded bundle;
- signer workflow is the expected workflow, not merely any workflow in the repository;
- no fork head/ref is accepted;
- no workflow_dispatch/schedule event is accepted for the trusted baseline policy;
- attestation signature and certificate/timestamp are cryptographically verified.

A repository-only policy is too broad: a different workflow in the same repository could otherwise produce an attestation. Pin the workflow identity and trusted ref.

## 8. Verification protocol

After obtaining the artifact:
1. verify the bundle SHA-256 against the execution receipt;
2. invoke GitHub CLI attestation verification for the exact repository;
3. require the expected signer workflow identity;
4. require the expected source ref;
5. inspect the attestation predicate and source commit;
6. compare the attested subject digest to the local bundle digest;
7. compare commit/run identity to the report and post-upload receipt;
8. reject any missing or ambiguous provenance field.

The verification command and CLI version must be pinned and included in the verification receipt. Do not accept a successful CLI exit without checking the signer/workflow/ref policy.

## 9. Availability and rollout caveats

- Feature availability depends on repository visibility and GitHub plan.
- The repository is public; GitHub documents support for public repositories on Free plans.
- If the repository becomes private under Free/Pro/Team, artifact attestation availability changes and must be rechecked.
- A personal account's repository settings and branch protection still require explicit owner verification.
- Artifact attestation storage/verification is separate from workflow artifact retention; an attestation does not guarantee the original artifact remains downloadable.
- If the bundle expires or is deleted, the attestation may still identify its digest/provenance, but the bytes must be preserved separately to verify contents.

## 10. Recommended decision

| Context | Attestation | Reason |
|---|---|---|
| Every PR0 pull_request run | NO | Frequent automated testing artifact; avoid OIDC on untrusted PR |
| PR0 parser conformance test output | NO | Test diagnostics, not released software |
| PARTIAL/FAILED diagnostics | NO | Non-publishable diagnostic output |
| Approved baseline report on protected main | OPTIONAL | Adds cryptographic workflow/source provenance for durable audit |
| Released production binary/package | YES, if later applicable | User-consumed software artifact |
| SBOM | OPTIONAL separate attestation | Only if SBOM is a reviewed/consumed supply-chain artifact |

No attestation is enabled now.

## 11. Security finding codes

- ATT001 — attestation requested in untrusted pull_request context.
- ATT002 — id-token:write granted to parser job.
- ATT003 — attestations:write granted beyond isolated attestation job.
- ATT004 — signer workflow identity not constrained.
- ATT005 — source ref not protected main.
- ATT006 — event type not trusted.
- ATT007 — attested subject digest differs from bundle.
- ATT008 — source commit differs from execution receipt.
- ATT009 — signature/certificate/timestamp not verified.
- ATT010 — attestation treated as proof of correctness/security.
- ATT011 — attestation generated for every routine test run without explicit rationale.
- ATT012 — private repository plan eligibility not rechecked.

Any ATT001–ATT009 blocks an attestation from being treated as valid provenance. ATT010–ATT012 are policy failures.

## 12. Acceptance criteria for optional future attestation

- [ ] Architecture and PR0 implementation separately approved.
- [ ] Main branch protection/rulesets verified.
- [ ] Attestation job only runs on protected main push.
- [ ] Separate job has only contents:read, id-token:write, attestations:write.
- [ ] PR0 parser job has no OIDC permission.
- [ ] Exact bundle subject digest is attested.
- [ ] Signer workflow identity/ref/event/commit are constrained.
- [ ] Verification checks cryptographic signature and signer identity.
- [ ] Attestation is not represented as correctness proof.
- [ ] Artifact bytes remain retrievable for verification.
- [ ] Owner explicitly approves enabling attestation.

## 13. References

- GitHub artifact attestations availability and generation permissions: https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations
- GitHub artifact attestations and trust limitations: https://docs.github.com/en/actions/concepts/security/artifact-attestations
- GitHub workflow token permissions: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Securely using pull_request_target: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target

## 14. Next batch

**Batch 299 — PR0 Architecture Research Closure, Unresolved Decisions and Owner Approval Readiness.**

- Reconcile all PR0 batches 263–298 into one implementation-readiness matrix.
- Verify master plan/README/document links and current documentation branch head.
- Separate owner decisions from technical recommendations and unverified repository settings.
- Define the minimum evidence required before PR0 can be separately authorized.
- Keep architecture freeze and implementation authorization pending until explicit owner approval.
- Documentation-only; no OIDC, attestation, workflow, source, merge or deployment changes.
