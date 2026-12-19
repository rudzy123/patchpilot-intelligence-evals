# Intelligence Track 12P-1: Live Acquisition Readiness Gate

> **Authority:** This committed Session specification governs only `patchpilot-intelligence-evals`. Repository security rules and sealed historical records take precedence. Stop on conflicts. **This Session does not authorize payload acquisition, model execution, or operator approval for a live attempt.**

## 1. Mission and baseline

Establish a verifiable, operator-independent readiness contract for a future fresh SmolLM3 q4 acquisition. Close or explicitly block four remaining prerequisites: (1) operator-only approval, (2) merged executor SHA and GitHub required-check/ruleset read-back, (3) durable non-age-managed external storage, and (4) a narrowly governed graph operator/domain policy. Produce one readiness disposition and the requirements for a later fresh plan and machine checkpoint. Do not create the later live plan, attempt, or roots in this Session.

- **Repository:** `patchpilot-intelligence-evals` only; do not inspect or modify sibling repositories.
- **Branch:** `feat/intelligence-track-12p1-live-readiness-gate`.
- **Authority commit:** `docs(spec): define Intelligence Track 12P-1`.
- **Proposed outcome commit:** `feat(evals): establish live acquisition readiness gates` (only if review accepts the actual result).
- **Starting state:** Track 12P-0 merged and `main` synchronized, as reported by the maintainer. The shared `execute_acquisition` executor passed synthetic end-to-end rehearsal, but live mode remains blocked.
- **Track 12P-0 executor contract digest:** `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`.
- **Track 12P-0 implementation-review digest:** `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`.
- **Proposed graph-policy digest:** `0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8`; proposal is not live authorization.
- **Historical Track 12N attempt:** `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`, consumed and non-reusable.

Before implementation, verify clean synchronized `main`, create branch, commit this specification and pending execution record only, and require `HEAD^ == origin/main`. Recompute the merged Track 12P-0 seal and validate historical Track 12N/12O authority. Stop on mismatch.

## 2. Four independent readiness gates

### Gate A: Independent operator approval

Design and implement a mechanism that cannot be forged or silently issued by the Cursor Agent. Choose a repository-appropriate solution after threat-modeling the same-user Ubuntu 26.04 environment. **A simple TTY prompt in an Agent-owned process or an Agent-writable approval JSON file does not establish independence.**

Preferred design: an operator-held Ed25519 signing key inaccessible to the Agent's filesystem/process context, with a small offline verifier inside the executor. A separate OS user, hardware-backed key, or other demonstrably isolated signer may be used if practical. Do not generate, store, import, or request the private key in Cursor or the repository. Do not install dependencies without authorization. If independence cannot be demonstrated, mark this gate `blocked` rather than accepting a weak substitute.

The signed canonical approval envelope must bind:

- exact merged executor commit SHA and repository identity;
- acquisition plan and machine checkpoint digests;
- fresh attempt ID and single-use nonce;
- candidate and runtime identities;
- approved routes, root paths, filesystem/device and free-space observation;
- historical manifest digests, sandbox policy and cleanup scope;
- operator identity, timestamp, expiry and signature algorithm/version.

Verifier must reject altered fields, wrong key, expired approval, duplicate nonce, consumed attempt, missing signature, dirty/unverified executor, and plan/checkpoint drift. Define durable nonce-consumption and replay protection before side effects. Tests use **synthetic keys and synthetic envelopes only**. No real operator approval is issued in Track 12P-1.

### Gate B: Exact merged SHA, protected CI, and ruleset read-back

The future live executor must run from a clean checkout of an **exact merged commit** whose required checks are green. Verify the current Track 12P-0 merged executor SHA using `git` and the GitHub CLI/API in read-only mode, with evidence for the exact SHA. Inspect the live branch ruleset and required check contexts rather than treating a historical `rulesetApplicationStatus: not-applied` index as enforcement.

Record: repository/branch/SHA, protection ruleset ID and enforcement, required status-check names and source apps, observed check conclusions for the SHA, review/merge requirements, and any discrepancy with committed governance. If GitHub credentials, API access, or operator-only ruleset visibility are unavailable, produce a precise **operator read-back checkpoint** with safe commands and mark the gate `awaiting-operator-evidence`; do not invent successful checks.

Build or validate a reusable fail-closed SHA/check attestation contract. Do not weaken rulesets, rename checks, bypass protections, push, or alter GitHub settings. The future live attempt must use the SHA of the **merged Track 12P-1 outcome**, not merely the Track 12P-0 SHA inspected during this Session; therefore the final production-execution gate cannot be marked satisfied until after merge and post-merge read-back.

### Gate C: Durable external artifact storage

Define a storage root outside Git and sibling repositories and outside age-managed `/var/tmp`. Do not create or migrate it in this Session. On the operator host, read-only inspect candidate parent paths, mount/device, ownership/mode, symlink chain, free space, and applicable `systemd-tmpfiles` retention rules. Require an operator-owned `0700` root when created by a later approved Session, exact absent child paths, same-filesystem staging/verified promotion pairs, and capacity at least the **current sealed acquisition floor plus runtime staging and reserve**, recomputed rather than copied from an old observation.

If host-specific details are unavailable, return a precise operator checkpoint and mark `awaiting-operator-evidence`. Do not chmod, touch, move, copy or delete historical artifacts, change tmpfiles rules, or create external roots. Define a fail-closed future preflight predicate for age-managed paths, symlink/path escape, device mismatch, insufficient capacity, and cleanup crossing attempt boundaries.

### Gate D: Closed graph operator/domain policy

Revalidate first-party pinned ONNX Runtime v1.31.1 source evidence for the proposed tuple `("com.microsoft", "MatMulNBits", 1)` and its CPU kernel/type support. Confirm whether the existing graph inspector can enforce exact `(domain, operator, since-version/opset, dtype/provider)` tuples rather than a domain-wide exemption. Reject blanket `com.microsoft` allowance.

The **actual SmolLM3 graph remains unobserved** under this Session. Establish a versioned prospective policy that can be applied only after a future separately approved acquisition and verified-unsealed graph inspection. The graph inspector must stop on unknown domains/operators, unsupported types/versions, unsafe external-data references, or provider uncertainty before session creation. If first-party support evidence is insufficient, keep `graphPolicyResolved=false` and block live use. Do not open or parse preserved Track 12N graph bytes.

## 3. Consolidated readiness decision

Produce one canonical, digest-bound readiness record with four independent gate statuses (`passed`, `blocked`, `awaiting-operator-evidence`, `pending-post-merge`) and exact supporting evidence. **Never roll partial passes into a global ready state.**

Permitted final dispositions:

- `live-acquisition-prerequisites-defined-pending-post-merge`
- `live-acquisition-readiness-blocked`
- `blocked-by-unresolved-authority`

Track 12P-1 may establish the mechanisms and evidence, but it must **not** set `liveExecutionAuthorized=true`, `payloadTransferAuthorized=true`, or `operatorApproval=issued`. A subsequent Session must verify the merged outcome SHA, current host/root conditions, graph policy and independent approval before transfer.

## 4. Ordered tasks

1. **Authority baseline:** read applicable `AGENTS.md`, security/governance, Tracks 12N–12P-0 records and code. Verify ancestry and sealed digests; preserve consumed attempts.
2. **Approval threat model:** choose an independent signer/verifier design; implement only public-key verification and synthetic signing tests. Prove Agent cannot self-approve within the stated threat model or mark blocked.
3. **GitHub authority:** read-only exact-SHA check and live ruleset inspection; define the post-merge executor SHA attestation and operator read-back checkpoint.
4. **Storage policy:** inspect host configuration read-only where available; define durable-root predicates and explicit operator evidence requirements. No root creation.
5. **Graph policy:** establish exact first-party-supported operator tuple(s), synthetic positive/negative tests, and future verified-unsealed graph-inspection boundary.
6. **Consolidated readiness record:** seal one versioned readiness contract and decision record; list every residual and the next live Session prerequisites.
7. **Verification:** frozen sync, Ruff format/lint, strict mypy, complete pytest, Track 12P-0/12O/12N validators, new readiness validators, all merged validators, workflow/dependency policies, corpus/baseline/fixture/comparison/calibration, docs/links, prohibited-artifact scan, `git diff --check`, and fresh independent read-only verification.
8. **Handoff:** update execution record, return actual gate statuses, changed paths, tests, operator checkpoints, residuals and recommended next Session. Stop before outcome commit.

## 5. Test and acceptance requirements

- Synthetic approval tests: valid signature, modified plan/root/SHA, wrong key, expired envelope, replay/consumed nonce, absent signature, dirty executor, unverified CI, and forged Agent-writable record.
- CI tests: mismatched SHA, missing/pending/failing/skipped required checks, stale read-back, mismatched context/source app, ruleset mismatch, and successful synthetic green attestation.
- Storage tests: age-managed path rejection, symlink and traversal, unsafe parent ownership/mode, insufficient capacity, device mismatch, existing destination, cleanup escape.
- Graph tests: exact supported tuple, unsupported domain/operator/version/dtype, no blanket exemption, unknown actual graph state, and no session creation on rejection.
- No actual runtime/candidate payload, graph, session, `Run`, or operator signature is used.
- All historical seals remain unchanged; no new dependency or lockfile change without explicit architectural review.

Stop on any unprovable independence, unsupported first-party operator claim, historical mutation, real root creation, unauthorized network payload request, or attempt to turn readiness work into acquisition.

## 6. Frozen authority

```text
track12nAttemptConsumed: true
syntheticEndToEndPassed: true
newAcquisitionPlanCreated: false
newAttemptIssued: false
operatorApproval: not-issued
payloadTransferAuthorized: false
acquisitionAuthorized: false
liveExecutionAuthorized: false
providerBindingDynamicallyVerified: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

## 7. Review and handoff

Return: authority/ancestry, four gate designs and evidence, signer threat model, GitHub exact-SHA/ruleset read-back, storage observations, graph-policy tuple evidence, readiness digest, tests, independent verifier, changed files, deviations and explicit next-session stop conditions.

End exactly one:

`INTELLIGENCE TRACK 12P-1 READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

`INTELLIGENCE TRACK 12P-1 BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

Copilot performs Principal Architect review. A **fresh separate Cursor Agent chat** performs bounded remediation and final independent verification. Rudolf authorizes outcome commit, protected PR, merge and main synchronization.
