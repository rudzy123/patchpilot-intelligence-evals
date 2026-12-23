# Intelligence Track 12P-2 Execution Record

- **Specification:** `docs/specs/intelligence-track-12p2.md`
- **Branch:** `docs/intelligence-track-12p2-operator-readiness`
- **Status:** `blocked`
- **Principal Architect review:** `accepted`
- **Review digest:** `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`
- **Final disposition:** `operator-readiness-blocked`
- **Readiness digest:** `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a`

Allowed gate states: `pending`, `passed`, `blocked`, `awaiting-operator-action`, `awaiting-operator-evidence`, `pending-future-executor-sha`.

The implementation evidence below was observed on 2026-12-22. Principal Architect review is accepted. The canonical review digest is `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`, produced by `review_digest`. This acceptance applies to the readiness implementation and its accurate blocked disposition. Live acquisition authority stays withheld. No outcome commit was created. Operational authority stays unchanged and withheld. The sealed readiness field `reviewStatus` stays `pending-principal-architect-review`.

## 1. Authority and ancestry

| Evidence | Required | Observed | Status |
|---|---|---|---|
| Authority commit parent equals origin/main | true | `HEAD` `d1e33bcb77d5b900e1cda099a583b17527baa5d5` (`docs(spec): define Intelligence Track 12P-2`); `HEAD^` `d8511e3ce9a1daffb5e8badb122693bb3f500a3c` equals `origin/main` | passed |
| Track 12P-1 readiness digest | `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9` | same digest from `live-acquisition-readiness-validation` | passed |
| Track 12P-1 review digest | `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf` | same digest from `track12p1-implementation-review-validation` | passed |
| Track 12N attempt consumed | true | `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`; `track12n-implementation-review-validation` reports consumed, inventory gate `failed` | passed |
| Graph-policy digest | `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d` | same digest from `closed-graph-operator-policy-validation` | passed |
| Dependencies/lockfile unchanged | true | `pyproject.toml` and `uv.lock` are absent from `git status` | passed |

Track 12P-0 contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8` and review `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1` also matched. Track 12O contract `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f` and review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6` also matched. Historical Track 12P-1 records were not rewritten.

## 2. Gate A: Independent operator signer

- Threat model: Cursor runs as Ubuntu development user `rudzy123`, uid 1000. That identity is in groups `sudo`, `docker`, and `lxd`. Same-user files are readable by Cursor. The session SSH agent socket is present. The Docker socket is group-accessible. No dedicated signer user exists. No hardware signer was observed on USB.
- Selected signer isolation mechanism: proposed dedicated account `patchpilot-signer` or a hardware token with physical user presence. Private-key proposal `/opt/patchpilot-evals/signer/ed25519.pem`. Public trust anchor proposal `/etc/patchpilot-evals/operator-approval.pub`. Setup was not executed.
- Cursor effective user and privilege exposure: uid 1000 `rudzy123`. `sudo` was not invoked. `/etc/sudoers` is not readable by Cursor. Passwordless `sudo` remains `unresolved`.
- Private-key custody outside Cursor: no real private key was generated, accessed, or requested. Tests used synthetic keys only.
- Public trust anchor/revocation: `operatorPublicKeyStatus` `not-issued`. Revocation state is required by the Track 12P-2 wrapper. The merged envelope semantics are unchanged.
- Envelope binding and synthetic tests: `tests/test_operator_acquisition_readiness.py` rejected tampered plan, mismatched checkpoint/root/SHA, wrong signer, expired envelope, replay, missing signature, revoked key, and missing revocation or nonce state.
- Replay/nonce consumption: missing nonce store fails `missing-nonce-state`. Replay fails `replay`.
- Operator checkpoint A: create an isolated signer outside Cursor; confirm uid 1000 cannot read the private key, switch to the signer, invoke an unattended signer, or replace the public key. See `docs/operations/track12p2-operator-readiness.md`.
- Real key generated/accessed: `false`
- Real signature issued: `false`
- Gate A status: `blocked`

Isolation was not demonstrated. The blocked status is preserved. The development user `rudzy123` belongs to `sudo`, `docker`, and `lxd`. A separate Unix signing account alone is insufficient to establish operator independence. Ordinary Unix filesystem permissions do not isolate the signer from an Agent with potential host-administration capabilities. Hardware-backed, independently operator-controlled signing is the preferred future direction, subject to compatibility and threat-model validation. The existing Ed25519 verification contract is preserved. No real hardware signer was selected or provisioned. No real private key was generated.

## 3. Gate B: GitHub authority

- Repository/branch: `rudzy123/patchpilot-intelligence-evals`; default branch `main`.
- Local HEAD / origin/main / merged SHA: local `HEAD` `d1e33bcb77d5b900e1cda099a583b17527baa5d5`; `origin/main` `d8511e3ce9a1daffb5e8badb122693bb3f500a3c`; merged Track 12P-1 executor SHA `d8511e3ce9a1daffb5e8badb122693bb3f500a3c`. Pull request 39 head `d307b4bb03e839fe1d8251267fbf668f7def1d96`. Implementation commit `a89a16ff56b207964e84aa74d4cae6e1d7ec6789`.
- Ruleset ID/enforcement/bypass: `26864084`, `Require validation`, enforcement `active`, bypass actors empty, strict required checks true, deletion and force-push blocked. Classic branch protection absent. `current_user_can_bypass` `never`.
- Required check contexts and source apps: `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review` (`github-actions`, integration `15368`) and `CodeQL` (`github-advanced-security`, integration `57789`).
- PR-head check conclusions: all six required contexts successful on `d307b4bb03e839fe1d8251267fbf668f7def1d96`. Observation time `2026-12-22T10:49:23Z`.
- Merge/push check conclusions: `Quality`, `Tests`, `Repository Contracts`, and `Analyze` successful on `d8511e3ce9a1daffb5e8badb122693bb3f500a3c`. CodeQL workflow run `50926353450` event `push` concluded `success` and emitted check `Analyze`.
- Event-specific missing checks: merge-commit check-runs did not include `CodeQL` or `Dependency Review`. `Dependency Review` is pull-request-only and was not observed on the merge push. `CodeQL` is required on push and was not observed on the merge push; that observation remains unresolved. A missing check is not a pass.
- Historical `not-applied` discrepancy: committed `rulesetApplicationStatus` remains `not-applied`. Live enforcement was read independently and is not claimed from the committed record.
- Future executor SHA read-back required: `true`. Future live execution must use the subsequent acquisition Session's merged, green-CI executor SHA.
- Operator checkpoint B: freshly read check-runs, ruleset `26864084`, and branch rules for that future SHA. Distinguish pull-request checks from push checks. Do not modify rulesets.
- Gate B status: `pending-future-executor-sha`

GitHub settings were not modified.

## 4. Gate C: Durable artifact parent

- Proposed path: `/srv/patchpilot-evals-artifacts` (not approved)
- Mount/filesystem/device: `/srv` is on `/dev/mapper/ubuntu--vg-ubuntu--lv`, `ext4`, device `64513`. `/tmp` is `tmpfs`.
- Ownership/mode/symlink chain: `/srv` is root-owned mode `0755`, symlink-free, and empty of unrelated contents. The proposed child path was absent. Future root requires operator-owned mode `0700`.
- Tmpfiles retention: `q /srv 0755 - - -` creates the parent and does not age it. `q /tmp 1777 root root 10d` and `q /var/tmp 1777 root root 30d` remain age-managed.
- Actual free bytes: `1255345926144`
- Recomputed required floor: `7655573384` = floor `7614409548` + runtime staging `41098300` + reserve `65536`
- Same-device promotion requirements: required. Repository, `/srv`, and `/var/tmp` share device `64513`. `/tmp` is a different device.
- Operator setup authorization: `not-issued`
- Root created or modified: `false`
- Operator checkpoint C: after explicit operator approval outside Cursor, `sudo install -d -o rudzy123 -g rudzy123 -m 0700 /srv/patchpilot-evals-artifacts`. Cursor did not run that command.
- Post-setup read-back: `awaiting-operator-action`
- Gate C status: `awaiting-operator-action`

No historical root was migrated or cleaned.

## 5. Gate D: Graph policy continuity

- Closed policy digest: `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d`
- Exact `com.microsoft/MatMulNBits/1` tuple: confirmed
- CPU types float and MLFloat16: confirmed
- bfloat16 and blanket-domain rejection: confirmed
- Actual SmolLM3 graph observed: `false`
- Dynamic CPU provider binding verified: `false`
- Gate D status: `passed`

The preserved Track 12N graph was not opened. Gate D remains a prospective policy, not actual graph qualification.

## 6. Consolidated readiness

| Gate | Status | Evidence digest | Residual |
|---|---|---|---|
| A. Independent signing | blocked | `000cdb4b8fe780e6cb70c0c8dc74e20e78e78d938ce701373f080ec79d24a464` | isolated operator signer not demonstrated |
| B. Exact SHA/CI/ruleset | pending-future-executor-sha | `490582fa7cd8be60d7ff6d6d2f9ad3776fba340b8ddb6b86df79fd45064c8c5c` | subsequent acquisition Session merged executor SHA |
| C. Durable storage | awaiting-operator-action | `1285176f558aaa9700fc3d1b6d8a5c67c64a12941bf3d6698c132e665dbcf110` | operator setup not performed |
| D. Prospective graph policy | passed | `a8773e04502df3ce916d0542e039dd967076b35c5372faf95c8de34e37961215` | actual SmolLM3 graph unobserved |

- Readiness record version/digest: `operator-acquisition-readiness-1.0.0` / `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a`
- Final disposition: `operator-readiness-blocked`
- Live execution authorized: `false`
- Fresh future plan/checkpoint/attempt required: `true`

## 7. Ordered tasks

| Task | Result | Evidence | Status |
|---|---|---|---|
| 1. Baseline | seals matched | Track 12P-1/12P-0/12O/12N validators | passed |
| 2. Signer | architecture documented; isolation not demonstrated | Gate A blocked | blocked |
| 3. GitHub | merged SHA, ruleset, and event-specific checks read | Gate B pending-future-executor-sha | pending-future-executor-sha |
| 4. Storage | proposal inspected; root not created | Gate C awaiting-operator-action | awaiting-operator-action |
| 5. Graph | closed tuple unchanged | Gate D passed; graph unobserved | passed |
| 6. Readiness record | digest sealed | `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a` | passed |
| 7. Verification | specification suite | section 9 | passed |
| 8. Handoff | stop before outcome commit | this record | passed |

## 8. Deviations and changed files

| Deviation | Authority impact | Decision | Approved by | Status |
|---|---|---|---|---|
| none | none | none | not-applicable | not-applicable |

| Path | Purpose | Within scope | Notes |
|---|---|---|---|
| `src/patchpilot_intelligence_evals/operator_signing_boundary.py` | Gate A boundary and synthetic verifier wrapper | yes | merged envelope unchanged |
| `src/patchpilot_intelligence_evals/github_executor_authority.py` | Gate B sealed read-back | yes | no GitHub mutation |
| `src/patchpilot_intelligence_evals/durable_storage_proposal.py` | Gate C proposal | yes | no root created |
| `src/patchpilot_intelligence_evals/graph_policy_continuity.py` | Gate D continuity | yes | Track 12N graph not opened |
| `src/patchpilot_intelligence_evals/operator_acquisition_readiness.py` | consolidated record | yes | |
| `src/patchpilot_intelligence_evals/operator_acquisition_readiness_cli.py` | readiness validators | yes | does not call Run |
| `src/patchpilot_intelligence_evals/cli.py` | command registration | yes | |
| `src/patchpilot_intelligence_evals/schemas.py` | schema name | yes | |
| `candidates/authorization/operator-acquisition-readiness.json` | sealed readiness record | yes | digest `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a` |
| `schemas/operator-acquisition-readiness.schema.json` | closed schema | yes | |
| `tests/test_operator_acquisition_readiness.py` | synthetic gate tests | yes | |
| `docs/architecture/operator-signing-boundary.md` | Gate A note | yes | |
| `docs/architecture/github-executor-authority.md` | Gate B note | yes | |
| `docs/architecture/durable-storage-proposal.md` | Gate C note | yes | |
| `docs/architecture/graph-policy-continuity.md` | Gate D note | yes | |
| `docs/architecture/operator-acquisition-readiness.md` | consolidated note | yes | |
| `docs/operations/track12p2-operator-readiness.md` | validator and operator checkpoints | yes | |
| `docs/provenance/track12p2-operator-readiness.md` | session note | yes | |
| `docs/provenance/track12p2-implementation-review.md` | accepted review narrative | yes | digest produced by `review_digest` |
| `candidates/authorization/track12p2-implementation-review.json` | sealed review record | yes | digest `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8` |
| `src/patchpilot_intelligence_evals/track12p2_implementation_review.py` | accepted review loader | yes | digest is computed |
| `src/patchpilot_intelligence_evals/track12p2_review_cli.py` | `track12p2-implementation-review-validation` | yes | does not call Run |
| `docs/execution-records/intelligence-track-12p2.md` | live Session record | yes | |
| `.github/workflows/validate.yml` | Repository Contracts validators | yes | |
| `README.md` | command and status text | yes | |
| `tests/test_repository.py` | docs and command inventory | yes | |
| `tests/test_workflows.py` | workflow command order | yes | |

## 9. Verification

| Gate | Exit code | Result | Count/digest |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | `Checked 17 packages in 0.14ms` |
| Ruff format/lint | 0 | passed | `866 files already formatted`; `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 549 source files` (`mypy src tests`) |
| Unrestricted pytest | 0 | passed | `1288 passed, 1 skipped in 320.49s` |
| Track 12P-2 validators | 0 | passed | readiness digest `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a`; disposition `operator-readiness-blocked` |
| Track 12P-1 and historical validators | 0 | passed | 12P-1 readiness `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`; 12P-1 review `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`; 12P-0 contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`; 12N attempt consumed |
| All merged validators | 0 | passed | 250 argument-free workflow commands, invoked through `main`; 0 failed; elapsed 100.16s |
| Synthetic signer/CI/storage tests | 0 | passed | `tests/test_operator_acquisition_readiness.py` |
| Corpus/baseline/fixture/comparison/calibration | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases; baseline `productionReady` false; calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, `not-approved`; comparison validation `ok` |
| Workflow/dependency policy | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied`; 19 packages, denied 0 |
| Docs/relative links | 0 | passed | `test_relative_links_resolve` |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean |
| Git status/untracked inventory | 0 | passed | implementation files only; historical seals unchanged |

The single pytest skip remains the historical device-node skip. That skip is not a pass.

## 10. Scope and mutation proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Runtime/candidate payload transferred | 0 | 0 | passed |
| Historical external artifacts accessed/modified | false | false; Track 12N external artifacts were not opened | passed |
| Real signing key/signature created | false | false | passed |
| Host user/root/tmpfiles settings modified | false | false; `/srv/patchpilot-evals-artifacts` remains absent | passed |
| GitHub ruleset modified | false | false; read-only API inspection only | passed |
| Real runtime/graph/session/Run | false | false | passed |
| Operator approval issued | false | false | passed |
| Dependencies changed without authorization | false | false | passed |

## 11. Independent verification and Principal Architect review

- Independent verifier and independence: a fresh agent that did not own the implementation. It did not edit files. Verdict `PASS`.
- Before/after project fingerprint: `git status --short --branch` SHA-256 `f70808334d4ab6e67847be2d047a9c7c1f6316f3d2e6ec471b2e99ce7adbf968`; `git diff HEAD` SHA-256 `0a0b3fa743a807f0f6637c63d9fb6cce0dce4718e62e8edd01e9e28f6b033c76`; content inventory SHA-256 `e538cf4f43c1f4539967c4cb500486799be93e04e489b502f8314201d4822d64`, 1470 files. Start and end fingerprints matched.
- Findings: none. Seals, gate statuses, withheld authority, uncreated durable root, and requested validators matched.
- Principal Architect review: `accepted`
- Verdict: `OPERATOR READINESS BLOCKED`
- Disposition: `operator-readiness-blocked`
- Bounded corrections: this review session recorded the accepted review and the Gate A privilege-boundary finding without rewriting the sealed readiness digest
- Canonical review digest: `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`, produced by `review_digest`
- Implementation-session independent verification: `PASS`
- Review-session independent verification: `PASS`. A fresh agent that did not own the implementation or this review update confirmed the canonical review digest, exact readiness digest, four gate classifications, signer privilege-boundary finding, GitHub evidence distinctions, absent durable directory, prospective graph policy, unchanged historical authority, withheld operator approval, no acquisition or model execution, and no project-file mutation. It did not edit files.

This implementation-session independent-verification note was added after that earlier check. Review-session verification is section 14.

## 12. Final frozen authority

```text
operatorReadinessDisposition: operator-readiness-blocked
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

## 13. Proposed outcome and post-merge

- Proposed commit: `docs(evals): record blocked operator acquisition readiness`
- Required checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review.
- PR, merge SHA, merged checks and main synchronization: `pending`.

No commit, push, pull request, merge, release, or deployment was performed.

Next Session stop conditions: do not transfer payload, issue operator approval, create a durable root, generate a real signing key, provision a hardware signer, load the actual graph, create a session, or call Run until Gate A independence is demonstrated, the subsequent acquisition executor SHA and required checks are freshly read back, the operator durable-root checkpoint is satisfied, and a fresh plan, checkpoint, and attempt are issued.

## 14. Review-session verification

Principal Architect review is `accepted`. The final disposition is `operator-readiness-blocked`. The canonical review digest is `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`. Operational authority is unchanged and withheld. Post-merge fields are `pending`. Gate A remains `blocked`. Gate B remains `pending-future-executor-sha`. Gate C remains `awaiting-operator-action`. Gate D remains `passed` as a prospective policy. Signer independence remains unresolved. CodeQL merge-commit observation remains unresolved. Future executor-SHA attestation remains pending. Operator storage setup remains pending.

The command results below are the review-session observations. Section 9 remains the earlier implementation-session gate. The single pytest skip is the historical device-node skip: errno 1, `Operation not permitted`. That skip is not a pass.

| Gate | Exit code | Result | Count/digest/evidence |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | `Checked 17 packages in 0.15ms` |
| Ruff format | 0 | passed | `869 files already formatted` |
| Ruff lint | 0 | passed | `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 551 source files` (`mypy src tests`) |
| Unrestricted pytest | 0 | passed | `1288 passed, 1 skipped in 311.17s` |
| Track 12P-2 readiness validation | 0 | passed | readiness digest `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a`; disposition `operator-readiness-blocked`; Gate A `blocked`; Gate B `pending-future-executor-sha`; Gate C `awaiting-operator-action`; Gate D `passed` |
| Track 12P-2 implementation-review validation | 0 | passed | review digest `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`; verdict `OPERATOR READINESS BLOCKED`; sealed readiness `reviewStatus` `pending-principal-architect-review` |
| Track 12P-1 review validation | 0 | passed | readiness `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`; review `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf` |
| Track 12P-0, Track 12O, and Track 12N review validation | 0 | passed | 12P-0 contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`; 12P-0 review `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`; 12O review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`; 12N attempt consumed; inventory gate `failed` |
| All merged validators | 0 | passed | 255 argument-free workflow commands, invoked through `main`; 0 failed; elapsed 99.87s |
| Corpus and baseline | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases, status `pass`; baseline `productionReady` false |
| Fixture, comparison, and calibration | 0 | passed | fixture validation `ok`; calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, `not-approved`, `productionReady` false; comparison validation `ok` |
| Workflow-policy validation | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied` |
| Dependency-architecture-policy validation | 0 | passed | 19 packages, denied 0 |
| Documentation and relative links | 0 | passed | `test_relative_links_resolve` |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean |

Independent verifier: a fresh agent that did not own the implementation or this review update. It did not edit files. The tree it checked had these fingerprints at both the start and the end of its check:
- `git status --short --branch` SHA-256 `54f73b51c9049c6175131e9577703eb84f20bc9ec3d3bf257fd91df3bb511a89`
- `git diff HEAD` SHA-256 `b8c5112662a25ea5f9bd0e919c39c3dcbcf8822f1a6653e72349b3642a948313`
- content inventory SHA-256 `814693c87adea87563e108097b44fab92a2ffa382490873d333a08610d1ad1f2`, 1468 files
Verdict `PASS`. This note was added after that check. `test_relative_links_resolve` and `git diff --check` were run again after this note.
