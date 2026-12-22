# Intelligence Track 12P-2: Operator Readiness Closure

> **Authority:** This specification governs a bounded operator-readiness Session in `patchpilot-intelligence-evals`. It is not an acquisition plan, operator approval, signing-key provisioning authorization, or permission to change host/GitHub configuration. Repository security rules and sealed historical records prevail. Stop on conflicts.

## 1. Mission and baseline

Close, or accurately classify as blocked, the remaining operator-controlled prerequisites for a future SmolLM3 q4 acquisition: **A. independent signing**, **B. exact merged executor SHA and GitHub checks**, and **C. durable external storage**. Preserve **D. closed prospective graph policy** and its actual-graph limitation. Produce one canonical readiness read-back and actionable operator checkpoints, without executing any consequential setup automatically.

- Repository: `patchpilot-intelligence-evals` only.
- Branch: `docs/intelligence-track-12p2-operator-readiness`.
- Authority commit: `docs(spec): define Intelligence Track 12P-2`.
- Outcome commit, if accepted: `docs(evals): record operator acquisition readiness` (adjust to actual blocked result).
- Baseline: Track 12P-1 merged and synchronized, as reported by Rudolf. Recompute the merged records rather than assuming current host or GitHub state.
- Track 12P-1 readiness digest: `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`.
- Track 12P-1 review digest: `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`.
- Graph policy digest: `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d`.
- Historical Track 12N attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` is consumed, non-reusable, and outside cleanup authority.

## 2. Explicit execution and approval boundaries

**Cursor Agent may:** inspect repository and committed authority; run read-only `git`, `gh`, `id`, `getent`, `findmnt`, `stat`, `df`, `systemd-tmpfiles --cat-config`, `systemctl list-timers`, and comparable diagnostic commands; validate synthetic signatures; implement narrowly needed read-only attestations/validators; record redacted evidence; draft operator-only commands; run repository tests.

**Cursor Agent must not:** execute `sudo`, create users/groups, generate or handle Rudolf's real private key, request a real signature, install packages, create/chown/chmod/move/delete external roots, change tmpfiles or GitHub rulesets, transfer model/runtime payloads, create an acquisition plan/checkpoint/attempt, open preserved historical payloads, load graph/runtime/session, invoke `Run`, or commit/push/merge.

Operator actions are **separate, individually authorized checkpoints**. Merely presenting a command in this spec does not authorize its execution. If Rudolf has not explicitly performed a setup step, record `awaiting-operator-action` and stop at that gate. Never ask Cursor to simulate completion.

## 3. Gate A: Independent operator signing

### Threat model

Cursor runs as Rudolf's Ubuntu development user and may invoke tools under that identity. A signing key or signing command reachable through that identity, including unrestricted passwordless `sudo`, is **not independent**. A different Unix account is insufficient unless access and invocation are demonstrably isolated. A hardware-backed signer with physical user presence is an alternative.

### Required design

- Use the merged Track 12P-1 Ed25519/OpenSSL canonical envelope and verifier without changing its signed-field semantics.
- Define an operator-controlled signer boundary, public-key trust anchor, key rotation/revocation, and safe transfer of the **signed approval envelope only** to the acquisition executor.
- Bind exact merged executor SHA, repository, plan/checkpoint digests, attempt ID/nonce, runtime/candidate identities, roots/routes, storage/device observation, historical manifests, expiry and operator identity.
- Private key never enters Cursor-readable files, Cursor process environment, repository, logs, shell history, or chat. Do not create the real key in this Session.
- Verify with read-only evidence whether Cursor's effective user can read the proposed key location, switch to the signer, invoke an unattended signer, or modify the trusted public key. Do not attempt privilege escalation as a test.
- Define a **manual operator ceremony** that requires Rudolf's action outside Cursor. If the isolation proof is unavailable, status remains `blocked`.
- Synthetic verifier tests must reject forged/tampered/expired/replayed envelopes, wrong signer, mismatched SHA/checkpoint/root, and missing revocation/nonce state.

**Operator checkpoint A:** Return proposed signer method, exact trust boundary, needed operator-only setup, safe verification commands and unresolved sudo/polkit/agent-access risks. No real key or signature is issued.

## 4. Gate B: GitHub SHA and protection read-back

- Establish exact `origin/main` SHA after Track 12P-1 merge, local `HEAD`, clean tree, and commit containing the merged executor.
- Read live GitHub ruleset `26864084` and enforcement/bypass actors, and list required contexts and source apps using read-only `gh` API where available.
- Inspect check runs/statuses for the exact relevant PR head and merged SHA; distinguish event-specific required PR checks from checks configured for `push` to main. A missing check is **not** a pass.
- Capture repository identity, ruleset ID, context, conclusion, workflow/event, check-run URL or immutable identifier, and observation time in a redacted local record. Do not leak credentials.
- Verify no uncommitted executor change and that future live execution will use the **subsequent acquisition Session's merged, green-CI executor SHA**, not automatically this historical SHA.
- If access is incomplete, provide a bounded operator read-back using `gh` and mark `awaiting-operator-evidence`; do not edit historical `not-applied` records or rulesets.

**Operator checkpoint B:** Exact SHA, observed required checks and their event semantics, ruleset evidence, and missing fields. Post-merge evidence must be freshly gathered for the future live execution SHA.

## 5. Gate C: Durable artifact storage

- Evaluate `/srv/patchpilot-evals-artifacts` as a **proposal**, not a preapproved path.
- Read-only inspect `/srv` and proposed parent using `findmnt -T`, `stat`, `df -B1`, symlink-chain checks, and applicable `systemd-tmpfiles --cat-config` rules. Confirm outside Git/sibling repositories and age-managed `/tmp` or `/var/tmp`.
- Compute the current sealed floor including fresh runtime staging, candidate quarantine, verified destinations, and reserve; previously observed `7,655,573,384` bytes is a reference, not a replacement for calculation.
- Require operator ownership, mode `0700`, no symlink traversal, no unrelated existing contents, same-filesystem staging/verified promotion pairs, and attempt-confined cleanup.
- **Do not create the root in Cursor.** Provide a proposed operator-only `sudo install -d` command only after validating the intended mount, parent safety and exact user/group; Rudolf must explicitly approve and run it outside Cursor.
- After operator setup, Cursor may perform **read-only** post-creation checks and record evidence; if setup has not occurred, mark `awaiting-operator-action`.

**Operator checkpoint C:** Proposed path, mount/device/retention/ownership/capacity evidence, exact operator setup request, and post-setup read-back. No historical root migration or cleanup.

## 6. Gate D: Preserve prospective graph policy

Revalidate the merged closed graph policy for `("com.microsoft", "MatMulNBits", 1)`, CPUExecutionProvider and supported types `float` and `MLFloat16`; reject blanket domain allowance and unsupported `bfloat16`. The actual SmolLM3 graph remains unobserved. Do not open preserved Track 12N graph bytes. No dynamic provider registration or no-Run session proof is claimed.

## 7. Consolidated readiness record and decision

Create one digest-bound record with independent gate statuses:

- `passed`
- `blocked`
- `awaiting-operator-action`
- `awaiting-operator-evidence`
- `pending-future-executor-sha`

Track 12P-2 can close with a valid blocked or partial result. **Do not** mark `liveExecutionAuthorized=true` in this Session. A later fresh acquisition plan, machine checkpoint, exact execution SHA and explicit single-use signed approval are mandatory.

Final disposition exactly one:

- `operator-readiness-prerequisites-documented`
- `operator-readiness-partially-verified`
- `operator-readiness-blocked`
- `blocked-by-unresolved-authority`

No outcome authorizes payload transfer.

## 8. Ordered tasks

1. **Authority:** Read applicable `AGENTS.md`, repository security/governance, Track 12P-0/12P-1 and historical Track 12N records. Verify clean ancestry and sealed digests.
2. **Signer:** Review the merged verifier and threat model; produce independent signer design, synthetic negative tests and operator checkpoint A.
3. **GitHub:** Read back merged SHA, ruleset, PR-head/merge check semantics, and produce checkpoint B.
4. **Storage:** Read-only host inspection, durable-root proposal and operator checkpoint C; no setup execution.
5. **Graph:** Verify closed prospective policy remains unchanged; record actual-graph unknown.
6. **Readiness:** Seal a single consolidated evidence record with honest gate statuses, residuals, and future live prerequisites.
7. **Verification:** Frozen sync, Ruff, strict mypy, complete pytest, Track 12P-1 and new validators, merged validators, workflow/dependency checks, corpus/baseline/fixture/comparison/calibration, docs/links, prohibited-artifact scan, `git diff --check`, and fresh independent read-only verification.
8. **Handoff:** Update execution record; return operator checkpoints, exact gate statuses, residuals, evidence and next recommended Session. Stop before commit.

## 9. Stop conditions and acceptance

Stop if key isolation cannot be established, GitHub identity/check semantics conflict, root path is age-managed or unsafe, historical artifacts would be accessed, a real signing/privileged action is requested from Cursor, or a new acquisition authority is implied. Record the specific blocked gate rather than forcing success.

Accept the Session only if the record is truthful, tests and validators pass, historical authority and dependencies remain unchanged, no consequential operator action is simulated, and independent verification confirms no project-file mutation. Readiness may remain blocked.

Frozen state:

```text
liveExecutionAuthorized: false
newAcquisitionPlanCreated: false
newAttemptIssued: false
operatorApproval: not-issued
payloadTransferAuthorized: false
acquisitionAuthorized: false
providerBindingDynamicallyVerified: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
productionReady: false
```

## 10. Review workflow and handoff

Return: baseline, Gate A signer design/isolation proof, Gate B exact GitHub evidence, Gate C storage evidence and operator setup checkpoint, Gate D policy continuity, readiness digest, changed files, deviations, tests, independent findings, frozen authority and next action.

End exactly one:

`INTELLIGENCE TRACK 12P-2 READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

`INTELLIGENCE TRACK 12P-2 BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

Copilot performs Principal Architect review; a fresh separate Cursor Agent chat performs bounded remediation and final verification. Rudolf alone authorizes consequential host setup, outcome commit, protected PR, merge and main sync.
