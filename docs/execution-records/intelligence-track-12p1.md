# Intelligence Track 12P-1 Execution Record

- **Specification:** `docs/specs/intelligence-track-12p1.md`
- **Branch:** `feat/intelligence-track-12p1-live-readiness-gate`
- **Status:** `blocked`
- **Principal Architect review:** `accepted`
- **Review digest:** `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`
- **Final disposition:** `live-acquisition-readiness-blocked`
- **Readiness digest:** `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`

Evidence states: `pending`, `passed`, `blocked`, `awaiting-operator-evidence`, `pending-post-merge`, `failed`, `not-applicable`. Never prepopulate success.

The implementation evidence below was observed on 2026-12-19. Principal Architect review is accepted. The canonical review digest is `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`, produced by `review_digest`. This acceptance applies to the readiness-gate implementation and its accurate blocked disposition. Live acquisition authority stays withheld. No outcome commit was created. Operational authority stays unchanged and withheld. Post-merge fields stay pending. The sealed readiness field `reviewStatus` stays `pending-principal-architect-review`.

## 1. Baseline

| Evidence | Required | Observed | Status |
|---|---|---|---|
| Authority commit parent equals origin/main | true | `HEAD` `bef2ea6aef2cc02633c17a0befcfb352174bc440` (`docs(spec): define Intelligence Track 12P-1`); `HEAD^` `2619be3aeee47a530c282baafbae88c47565950b` equals `origin/main` | passed |
| Track 12P-0 contract | `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8` | same digest from `acquisition-executor-rehearsal-validation` | passed |
| Track 12P-0 review | `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1` | same digest from `acquisition-executor-rehearsal-validation` | passed |
| Track 12N attempt consumed | true | `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`; `track12n-implementation-review-validation` reports consumed, inventory gate `failed` | passed |
| Historical records and external bytes | unchanged | sealed Track 12N/12O/12P-0 records are absent from `git status`; preserved Track 12N external payloads were not opened | passed |
| Dependencies/lockfile | unchanged | `pyproject.toml` and `uv.lock` are absent from `git status` | passed |

Track 12O contract `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f` and review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6` also matched.

## 2. Gate A: Independent operator approval

- Threat model and OS/process separation: Cursor Agent and the operator share the same Ubuntu 26.04 user. An Agent-owned TTY prompt and an Agent-writable approval file are not independent. Same-user process context can read user-owned files.
- Selected signer mechanism: operator-held Ed25519 with an OpenSSL verifier. Envelope `operator-approval-envelope-1.0.0`, algorithm `ed25519-approval-1.0.0`.
- Operator private-key custody (no key in Cursor): no private key was generated, stored, imported, or requested. Tests used synthetic keys only.
- Public-key trust anchor and rotation/revocation: `operatorPublicKeyStatus` `not-issued`. No real public key is committed.
- Canonical signed-envelope schema/digest: binds repository, executor SHA, plan, checkpoint, attempt, nonce, candidate, runtime, routes, roots, storage observation, historical manifests, sandbox policy, cleanup scope, operator identity, timestamps, and algorithm version.
- Bound executor SHA, plan, checkpoint, attempt, routes, roots, storage and manifests: implemented in `verify_approval`.
- Expiry and single-use nonce: implemented. Expired envelopes fail `expired`.
- Replay protection and durable consumption: exclusive-create nonce store with fsync. Replay fails `replay`.
- Synthetic positive/negative tests: `tests/test_live_acquisition_readiness.py` passed valid signature, modified plan/root/SHA, wrong key, expired envelope, replay, absent signature, consumed attempt, dirty executor, unverified CI, and forged Agent-writable record.
- Independence demonstrated: false. No isolated signer was observed.
- Gate status: `blocked`

## 3. Gate B: GitHub executor SHA, checks and ruleset

- Repository and inspected merged SHA: `rudzy123/patchpilot-intelligence-evals`; `main` `2619be3aeee47a530c282baafbae88c47565950b`; Track 12P-0 executor commit `b8addd06f2f10d9f5e3bf0df4f1aeab706a8f8ee`.
- Read-only GitHub check-run evidence: PR 38 head had `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review`, and `CodeQL` successful. Merge commit later showed `Quality`, `Tests`, `Repository Contracts`, and `Analyze` successful. `CodeQL` and `Dependency Review` were not present on that push observation.
- Required check contexts and source apps: live ruleset contexts are `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review` (`github-actions`) and `CodeQL` (`github-advanced-security`).
- Live ruleset ID/enforcement: `26864084`, `Require validation`, enforcement `active`, bypass actors empty, strict true, deletion and force-push blocked. Classic branch protection absent.
- Historical `not-applied` discrepancy: committed `rulesetApplicationStatus` remains `not-applied`. Intended slash-form names differ from observed check-run names. Live enforcement was read independently and is not claimed from the committed record.
- Operator read-back checkpoint: after the Track 12P-1 outcome merges, read `commits/COMMIT_SHA/check-runs`, ruleset `26864084`, and `rules/branches/main` for that merged SHA.
- Post-merge Track 12P-1 SHA required: `true`
- Synthetic fail-closed CI attestation tests: passed mismatched SHA, missing/pending/failing/skipped checks, stale read-back, mismatched context/source app, ruleset mismatch, and synthetic green attestation.
- Gate status: `pending-post-merge`

## 4. Gate C: Durable external root

- Proposed durable parent (local evidence only): no operator-owned durable parent was observed. Inspected system parents `/opt`, `/srv`, and `/var/lib` are root-owned mode `0755` and are not the durable root. `/srv/patchpilot-evals-artifacts` is a proposed future operator location only. It is not an approved or created root.
- Mount/filesystem/device: `/` is `ext4`, device `64513`. `/tmp` is `tmpfs`.
- Operator ownership/mode and symlink chain: inspected parents are symlink-free. `/var/tmp` is mode `1777`. Future root requires operator-owned `0700`.
- Applicable tmpfiles retention rule: `q /tmp 1777 root root 10d` and `q /var/tmp 1777 root root 30d`.
- Current free bytes and recomputed floor: observed free bytes `1255919869952`. Recomputed requirement `7655573384` = floor `7614409548` + runtime staging `41098300` + reserve `65536`.
- Same-device promotion pairs: required by policy. No promotion pair was created.
- Root created or changed: `false`
- Synthetic negative storage tests: passed age-managed path, symlink, traversal, unsafe mode, insufficient capacity, device mismatch, existing destination, and cleanup escape.
- Operator host evidence checkpoint: designate an operator-owned `0700` parent outside Git, sibling repositories, and age-managed temporary storage; confirm device, free space, absent children, and tmpfiles rules before a later live preflight.
- Gate status: `awaiting-operator-evidence`

## 5. Gate D: Graph operator/domain policy

- Pinned first-party source references: ONNX Runtime commit `6af1a932e2286d5c58166085d24c68783033edee`. File SHA-256 values: `constants.h` `4838022a46ca0a1fe81874c410ccc1571e620370791bb9aaa1372b37a514433c`; `ContribOperators.md` `2d3352f073b12eaef797d23d8a58dfa7d23db3d2a16eec28e9b0ad45375ee44a`; `contrib_defs.cc` `2d5af55c1762e32cc5d6c14dc02b1801f501adc8647a2f4fee20d19be7a61f85`; `cpu_contrib_kernels.cc` `19d1b0061b4ea453815b5c22f79e7a42acceccf12b90c19a58683d4ddfeec5da`.
- Proposed exact tuple(s): `("com.microsoft", "MatMulNBits", 1)` with CPU kernel version 1.
- CPU dtype/provider evidence: CPU kernels `float` and `MLFloat16`; provider `CPUExecutionProvider`. Schema also lists `bfloat16`; no CPU `MatMulNBits` bfloat16 kernel is registered. Closed policy rejects `bfloat16`.
- Synthetic positive/negative domain tests: passed exact tuple, unsupported domain/operator/version/dtype, GPU provider, blanket `com.microsoft` rejection, and actual-graph refusal. Rejection does not create a session.
- Actual SmolLM3 graph observed: `false`
- Blanket `com.microsoft` allowed: `false`
- Graph policy version/digest: `closed-graph-operator-policy-1.0.0` / `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d`
- Future graph inspection stop boundary: apply only after a separately approved acquisition and verified-unsealed inspection. Unknown domains/operators, unsupported types/versions, unsafe external-data references, or provider uncertainty stop before session creation.
- Gate status: `passed`

The Track 12P-0 proposed graph-policy digest remains `0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8`. Live allowlist adoption stays withheld.

## 6. Consolidated readiness

| Gate | Status | Evidence digest | Residual |
|---|---|---|---|
| A. Operator independence | blocked | `945b127272ad6487f0c8d2938ea0ff93a830c5b54a614597c9943dfb9cac9335` | isolated operator signer not demonstrated |
| B. Exact SHA/CI/ruleset | pending-post-merge | `5b42e2ee3d09e95df8d99d221235a8aa1a0cf156373894d5eb6c98c651a434bd` | merged Track 12P-1 SHA and post-merge read-back |
| C. Durable root | awaiting-operator-evidence | `7b39bda7fe0398f4ffc9d05272c19f6c37080b591823a0d2323874f5ecf3cea0` | operator-owned durable parent unobserved |
| D. Graph policy | passed | `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d` | actual SmolLM3 graph unobserved |

- Readiness record version/digest: `live-acquisition-readiness-1.0.0` / `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`
- Final disposition: `live-acquisition-readiness-blocked`
- Live execution authorized: `false`
- Future plan/checkpoint/attempt required: `true`

## 7. Ordered tasks

| Task | Result | Evidence | Status |
|---|---|---|---|
| 1. Baseline | seals matched | Track 12P-0/12O/12N validators | passed |
| 2. Approval threat model | Ed25519 verifier; independence not demonstrated | Gate A blocked | blocked |
| 3. GitHub read-back | live ruleset and checks read | Gate B pending-post-merge | pending-post-merge |
| 4. Storage policy | policy defined; root not created | Gate C awaiting-operator-evidence | awaiting-operator-evidence |
| 5. Graph policy | closed tuple established | Gate D passed; graph unobserved | passed |
| 6. Readiness record | digest sealed | `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9` | passed |
| 7. Verification | specification suite | section 9 | passed |
| 8. Handoff | stop before outcome commit | this record | passed |

## 8. Deviations and changed files

| Deviation | Authority impact | Decision | Approved by | Status |
|---|---|---|---|---|
| none | none | none | not-applicable | not-applicable |

| Path | Purpose | Within scope | Notes |
|---|---|---|---|
| `src/patchpilot_intelligence_evals/acquisition_operator_approval.py` | Ed25519 envelope verifier | yes | synthetic tests only |
| `src/patchpilot_intelligence_evals/acquisition_ci_attestation.py` | fail-closed SHA/check attestation | yes | observed check names |
| `src/patchpilot_intelligence_evals/durable_storage_readiness.py` | durable-root predicates | yes | no root created |
| `src/patchpilot_intelligence_evals/closed_graph_operator_policy.py` | closed operator tuple | yes | synthetic graphs only |
| `src/patchpilot_intelligence_evals/live_acquisition_readiness.py` | consolidated record | yes | |
| `src/patchpilot_intelligence_evals/live_acquisition_readiness_cli.py` | readiness validators | yes | does not call Run |
| `src/patchpilot_intelligence_evals/cli.py` | command registration | yes | |
| `src/patchpilot_intelligence_evals/schemas.py` | schema name | yes | |
| `candidates/authorization/live-acquisition-readiness.json` | sealed readiness record | yes | digest `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9` |
| `schemas/live-acquisition-readiness.schema.json` | closed schema | yes | |
| `tests/test_live_acquisition_readiness.py` | synthetic gate tests | yes | |
| `docs/architecture/independent-operator-approval.md` | Gate A note | yes | |
| `docs/architecture/executor-sha-attestation.md` | Gate B note | yes | |
| `docs/architecture/durable-external-storage-readiness.md` | Gate C note | yes | |
| `docs/architecture/closed-graph-operator-policy.md` | Gate D note | yes | |
| `docs/architecture/live-acquisition-readiness.md` | consolidated note | yes | |
| `docs/operations/track12p1-live-readiness-gate.md` | validator procedure | yes | |
| `docs/provenance/track12p1-live-readiness-gate.md` | session note | yes | |
| `docs/provenance/track12p1-implementation-review.md` | accepted review narrative | yes | digest produced by `review_digest` |
| `candidates/authorization/track12p1-implementation-review.json` | sealed review record | yes | digest `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf` |
| `src/patchpilot_intelligence_evals/track12p1_implementation_review.py` | accepted review loader | yes | digest is computed |
| `src/patchpilot_intelligence_evals/track12p1_review_cli.py` | `track12p1-implementation-review-validation` | yes | does not call Run |
| `docs/execution-records/intelligence-track-12p1.md` | live Session record | yes | |
| `.github/workflows/validate.yml` | Repository Contracts validators | yes | |
| `README.md` | command and status text | yes | |
| `tests/test_repository.py` | docs and command inventory | yes | |
| `tests/test_workflows.py` | workflow command order | yes | |

## 9. Verification

| Gate | Exit code | Result | Count/digest |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | `Checked 17 packages in 0.14ms` |
| Ruff format/lint | 0 | passed | `538 files already formatted`; `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 538 source files` (`mypy src tests`) |
| Unrestricted pytest | 0 | passed | `1278 passed, 1 skipped in 1092.83s` |
| Track 12P-1 readiness validators | 0 | passed | readiness digest `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`; disposition `live-acquisition-readiness-blocked` |
| Track 12P-0/12O/12N validators | 0 | passed | 12P-0 contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`; 12P-0 review `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`; 12O contract `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`; 12N attempt consumed |
| All merged validators | 0 | passed | 244 argument-free workflow commands; 0 failed |
| Synthetic approval/CI/storage/graph tests | 0 | passed | `tests/test_live_acquisition_readiness.py` 15 passed |
| Corpus/baseline/fixture/comparison/calibration | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases; baseline `productionReady` false; calibration `not-approved`; comparison validation `ok` |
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
| Consumed historical attempt accessed/modified | false | false; Track 12N external artifacts were not opened | passed |
| Real external root created | false | false | passed |
| Real runtime/graph/session/Run | false | false | passed |
| Real operator signature/approval issued | false | false | passed |
| GitHub ruleset modified | false | false; read-only API inspection only | passed |
| Historical records modified | false | false | passed |
| Dependencies changed without approval | false | false | passed |

## 11. Independent verification and Principal Architect review

- Independent verifier and independence: a fresh agent that did not own the implementation. It did not edit files. Verdict `PASS`.
- Before/after project fingerprint: `git status --short --branch` SHA-256 `764149301d8af3f7d45d5731dd93945ce26146622ca2b4aebb8fae3345f6347d`; `git diff HEAD` SHA-256 `be8d8e92db6865bf4113cbb16cca7b6ad80395e460dc9e5448ef1b20cf9319fa`; content inventory SHA-256 `152fee32423d82f06c97160811422f6277803a7fadcdcd00edcff1e3ebfcc3aa`, 1480 files. Start and end fingerprints matched.
- Findings: none. Seals, gate statuses, withheld authority, and requested validators matched.
- Principal Architect review: `accepted`
- Verdict: `LIVE ACQUISITION READINESS BLOCKED`
- Disposition: `live-acquisition-readiness-blocked`
- Bounded corrections: this review session recorded the accepted review without redesigning the readiness gates
- Canonical review digest: `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`, produced by `review_digest`
- Implementation-session independent verification: `PASS`
- Review-session independent verification: `PASS`. A fresh agent that did not own the implementation or this review update confirmed the four gate statuses, readiness digest, Ed25519 verifier and synthetic tests, unresolved operator-signer independence, GitHub ruleset and check-run evidence, PR-head versus merge-commit distinction, uncreated durable root, closed graph policy and actual-graph uncertainty, unchanged consumed historical attempts, and frozen operational authority. It did not edit files.

This implementation-session independent-verification note was added after that earlier check. Review-session verification is section 14.

## 12. Frozen authority

```text
readinessDisposition: live-acquisition-readiness-blocked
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
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

## 13. Proposed commit and post-merge

- Proposed successful outcome commit: `feat(evals): establish live acquisition readiness gates`
- If blocked, use a result-specific closeout commit after Principal Architect review.
- Required protected checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review.
- Observed required contexts: `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review`, `CodeQL`.
- PR, merge SHA, merged checks, main synchronization: `pending`.

No commit, push, pull request, merge, release, or deployment was performed.

Next Session stop conditions: do not transfer payload, issue operator approval, create a durable root, load the actual graph, create a session, or call Run until Gate A independence is demonstrated, the merged Track 12P-1 SHA and required checks are read back, the operator durable-root checkpoint is satisfied, and a fresh plan, checkpoint, and attempt are issued.

## 14. Review-session verification

Principal Architect review is `accepted`. The final disposition is `live-acquisition-readiness-blocked`. The canonical review digest is `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`. Operational authority is unchanged and withheld. Post-merge fields are `pending`. Gate A remains `blocked`. Gate B remains `pending-post-merge`. Gate C remains `awaiting-operator-evidence`. Gate D remains `passed` as a prospective policy.

The command results below are the review-session observations. Section 9 remains the earlier implementation-session gate. The single pytest skip is the historical device-node skip: errno 1, `Operation not permitted`. That skip is not a pass.

| Gate | Exit code | Result | Count/digest/evidence |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | `Checked 17 packages in 0.15ms` |
| Ruff format | 0 | passed | `848 files already formatted` |
| Ruff lint | 0 | passed | `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 540 source files` (`mypy src tests`) |
| Unrestricted pytest | 0 | passed | `1278 passed, 1 skipped in 1102.08s` |
| Track 12P-1 readiness validation | 0 | passed | readiness digest `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`; disposition `live-acquisition-readiness-blocked`; Gate A `blocked`; Gate B `pending-post-merge`; Gate C `awaiting-operator-evidence`; Gate D `passed` |
| Track 12P-1 implementation-review validation | 0 | passed | review digest `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`; verdict `LIVE ACQUISITION READINESS BLOCKED`; sealed readiness `reviewStatus` `pending-principal-architect-review` |
| Track 12P-0 review validation | 0 | passed | contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`; review `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1` |
| Track 12O and Track 12N review validation | 0 | passed | 12O review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`; 12N attempt consumed; inventory gate `failed` |
| All merged validators | 0 | passed | 245 argument-free workflow commands, invoked through `main`; 0 failed; elapsed 386.78s |
| Corpus and baseline | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases, status `pass`; baseline `productionReady` false |
| Fixture, comparison, and calibration | 0 | passed | fixture validation `ok`; calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, `not-approved`, `productionReady` false; comparison validation `ok` |
| Workflow-policy validation | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied` |
| Dependency-architecture-policy validation | 0 | passed | 19 packages, denied 0 |
| Documentation and relative links | 0 | passed | `test_relative_links_resolve` |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean |

Independent verifier: a fresh agent that did not own the implementation or this review update. It did not edit files. The tree it checked had these fingerprints at both the start and the end of its check:
- `git status --short --branch` SHA-256 `6281bfaef345cee0f72d4123de64c82429cb9a6cf3d14c8f4f75fe3cbb591dc9`
- `git diff HEAD` SHA-256 `f0d356c8e4d08d28d938ce33d66f9bd3357fc9cbb577d8b9b310ee4a79185f29`
- content inventory SHA-256 `082a40f973d90ceb208a324e2ca4541fb84d1dedfe99748f8b76545800471f9b`, 1450 files
Verdict `PASS`. This note was added after that check. `test_relative_links_resolve` and `git diff --check` were run again after this note.
