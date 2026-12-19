# Intelligence Track 12P-0 Execution Record

- **Specification:** `docs/specs/intelligence-track-12p0.md`
- **Branch:** `feat/intelligence-track-12p0-acquisition-rehearsal`
- **Status:** `passed`
- **Principal Architect review:** `accepted`
- **Final disposition:** `acquisition-executor-rehearsed-and-hardened`
- **Canonical review digest:** `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`

Evidence states: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`. Never prepopulate a success claim.

The implementation evidence below was observed on 2026-12-19. Principal Architect review is accepted. The canonical review digest is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, produced by `review_digest`. This acceptance applies to the synthetic executor and failure-journaling implementation only. No outcome commit was created. Operational authority stays unchanged and withheld. Post-merge fields stay pending. Live acquisition authority remains withheld.

## 1. Authority and baseline

| Evidence | Required | Observed | Status |
|---|---|---|---|
| Authority commit parent equals origin/main | true | `HEAD` `a0fa9d67cf6b143aa5bcbaee464bf90f1976784e` (`docs(spec): define Intelligence Track 12P-0`); `HEAD^` `e886f07525a5ffb29514896d5a446ee453f2bcb8` equals `origin/main` | passed |
| Track 12O contract digest | `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f` | same digest from `candidate-inventory-canonicalization-validation` | passed |
| Track 12O review digest | `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6` | same digest from `track12o-implementation-review-validation` | passed |
| Track 12N attempt | consumed, non-reusable | `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`; `track12n-implementation-review-validation` reports consumed, inventory gate `failed` | passed |
| Historical records and external artifacts | unchanged | sealed Track 12N/12O records are absent from `git status`; preserved Track 12N external payloads were not opened | passed |
| Dependencies and lockfile | unchanged | `pyproject.toml` and `uv.lock` are absent from `git status` | passed |

The working tree was clean at the authority commit before the implementation edits.

## 2. Independent review findings verified in repository

| Finding | Files/functions | Verified? | Treatment |
|---|---|---|---|
| Duplicated attempt-bound executors | `corrected_abi_execution.py` and `restored_source_execution.py` embed plan, checkpoint, attempt, operator, device, and free-space constants | yes | new parameterized `execute_acquisition`; historical modules preserved |
| No end-to-end synthetic rehearsal | historical tests cover missing approval, short transfer, and isolated graph fixtures | yes | synthetic success path calls `execute_acquisition` |
| Exception escape after consumption | historical `execute_attempt` catches only a closed error set | yes | outer `Exception` handler records `unclassified-error` after consumption |
| State only persisted at finalization | historical `Attempt.advance` is in-memory; `_finish` writes once | yes | append-only fsynced journal after each transition |
| `com.microsoft` graph-policy uncertainty | `restored_source_graph._STANDARD_DOMAINS` and `judge_inspection` reject every nonstandard domain | yes | proposed exact allowlist; live use blocked; graph unobserved |
| Age-managed external roots | Track 12N roots under `/var/tmp`; Track 12F recorded `q /var/tmp 1777 root root 30d` | yes | future durable-root preflight rejects age-managed temporary storage |
| Agent-writable approval / unverified CI | local approval records; `rulesetApplicationStatus` `not-applied` | yes | live execution blocked until independent approval and green-CI SHA binding |

## 3. Shared executor and candidate descriptor

- New entrypoint: `execute_acquisition` in `acquisition_executor.py`
- Inputs and validation: sealed plan, checkpoint, approval, candidate descriptor, identity probe, transport, clock, graph inspector, load-proof launcher, journal path, consumption path, roots, consumed-attempt set, and mode
- Attempt/host constants removed from new executable path: passed. The new executor source contains no Track 12N attempt id, operator name, `/home/`, `/var/tmp`, `huggingface.co`, or `github.com`
- Track 12O shared verifier integrated: `verify_transferred_inventory`
- Historical replay preserved: both historical executors remain and still call `verify_transferred_inventory`
- Candidate-neutral descriptor fields: `candidateId`, `candidateFiles`, `graphPath`, `externalDataPaths`, `runtimeArchiveName`, `runtimeLibraryName`, `runtimeFiles`, `provider`, `run`
- Code-SHA/clean-tree/required-CI gate: `require_code_identity` rejects dirty trees, uncommitted executor code, and unverified required checks on the execution SHA. Approval and checkpoint `executorCommitSha` must equal that identity SHA. Plan and checkpoint digests are recomputed from their bodies
- Approval independent of Agent: not yet feasible. Agent-writable local records are not treated as independent approval. Live execution stays blocked

## 4. Durable transition journal and recovery

- Append-only format and schema: JSONL, `acquisition-attempt-journal-1.0.0`, fields `sequence`, `timestamp`, `phase`, `fromState`, `toState`, `failureCode`, `previousDigest`, `exceptionType`, `eventDigest`
- Transition fsync behavior: each append writes, `fsync`s the file, then `fsync`s the parent directory
- Consumption-before-effects proof: consumption file is created with `O_EXCL` and fsynced before transfer
- Unexpected Exception -> `unclassified-error`: passed. Injected `RuntimeError` after consumption recorded type only
- Interrupted/partial journal recovery: passed. A truncated last line fails closed; recovery does not continue or promote
- Journal write/fsync failure classification: passed. Monkeypatched append failure returns `evidence-incomplete`
- No false success or retry: passed. Failure injections leave `status` `failed` and do not promote

## 5. Graph and durable-root policy

- First-party pinned operator evidence: ONNX Runtime `v1.31.1` commit `6af1a932e2286d5c58166085d24c68783033edee`; `kMSDomain` is `com.microsoft`; `contrib_defs.cc` registers `MatMulNBits` since version 1; CPU kernels exist for `float` and `MLFloat16`; `docs/ContribOperators.md` at tag `v1.31.1` documents `com.microsoft.MatMulNBits`
- Proposed exact domain/op/version allowlist: `("com.microsoft", "MatMulNBits", 1)` only
- `com.microsoft` status: domain itself is not allowlisted; only the evidenced operator tuple is proposed
- Actual SmolLM3 graph operators: `unobserved`
- Synthetic domain-qualified fixture: passed. Historical `inspect_graph` rejects the fixture; the proposed interface accepts `MatMulNBits` and rejects `GroupQueryAttention`
- Durable external root policy: operator-owned, mode `0700`, symlink-free, approved filesystem, capacity, same-device promotion, cleanup cannot age out promoted artifacts
- `/var/tmp` age-managed root rejected for future promotion: passed
- Operator-only approval and merged green-CI SHA requirements: specified. Independent mechanism `not-yet-feasible`. Live execution blocked. Ruleset read-back remains an operator action

Contract digest: `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`
Graph-policy digest: `0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8`

## 6. Synthetic end-to-end rehearsal

| Phase / injection | Expected | Observed | Status |
|---|---|---|---|
| Synthetic approval binding | pass | approval, checkpoint digest, plan digest, attempt id, and candidate id bound | passed |
| Attempt consumption and journal | pass | consumption file created; first journal event `approved` | passed |
| Tiny fake runtime/candidate transfer | pass | fake HTTPS transport served tiny archive and candidate bytes | passed |
| Inventory/size/hash closure | pass | `verify_transferred_inventory` closed the synthetic candidate inventory | passed |
| Safe synthetic extraction | pass | tiny tar extracted LICENSE, notice, and library; unexpected members rejected by the extractor | passed |
| Fake graph inspection | pass | proposed policy accepted domain-qualified `MatMulNBits` on the synthetic graph | passed |
| Fake CPU-only no-Run load proof | pass | fake launcher returned `CPUExecutionProvider`, `sessionCreated` true, `runInvoked` false | passed |
| Fake seal, no-replace promotion, reverify | pass | both verified roots contain seals; quarantine path absent after promotion | passed |
| Failure at every post-consumption phase | recorded, no continuation | `preflight`, `transfer`, `inventory`, `graph`, `load`, `seal`, and `promotion` injections journaled and did not promote | passed |
| Unknown Exception | unclassified-error | `RuntimeError` recorded as `unclassified-error` | passed |
| Interrupted journal write | fail closed | partial line `partial-journal`; recovery `evidence-incomplete` | passed |
| Approval tampering / stale checkpoint | reject | tampered plan digest and stale checkpoint rejected before consumption | passed |
| Dirty or unverified executor SHA | reject | `dirty-executor` and `unverified-ci` | passed |
| GPU provider or Run request | reject | `provider-unresolved` and `load-proof` | passed |
| Consumed historical attempt reuse | reject | Track 12N attempt id rejected as `attempt-reuse` before consumption | passed |

## 7. Ordered task progress

| Task | Result | Evidence | Status |
|---|---|---|---|
| 1. Baseline | ancestry and sealed digests match section 1 | `git rev-parse` and Track 12O/12N validators | passed |
| 2. Architecture contract | parameterized entrypoint, journal, fakes, identity gate | contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8` | passed |
| 3. Consolidation | one reusable executor; historical modules preserved | `execute_acquisition`; historical `execute_attempt` unchanged | passed |
| 4. Journal/recovery | fsynced journal, unclassified-error, evidence-incomplete | section 4 and rehearsal tests | passed |
| 5. Graph/storage policy | proposed allowlist and durable-root contract | section 5 | passed |
| 6. Synthetic rehearsal | success path and per-phase failures | section 6 | passed |
| 7. Verification | section 9 | command exit codes | passed |
| 8. Handoff | this record, before commit | Principal Architect review pending | passed |

## 8. Deviations and changed files

| Deviation | Authority impact | Decision | Approved by | Status |
|---|---|---|---|---|
| none | none | no required change to scope, authority, or acceptance criteria | none | passed |

| Path | Purpose | Within scope | Notes |
|---|---|---|---|
| `src/patchpilot_intelligence_evals/acquisition_executor.py` | parameterized orchestration entrypoint | yes | synthetic mode; live mode blocked |
| `src/patchpilot_intelligence_evals/acquisition_attempt_journal.py` | append-only fsynced journal and recovery | yes | |
| `src/patchpilot_intelligence_evals/acquisition_candidate_descriptor.py` | candidate-neutral descriptor | yes | |
| `src/patchpilot_intelligence_evals/acquisition_code_identity.py` | dirty-tree and required-CI gate | yes | does not query GitHub |
| `src/patchpilot_intelligence_evals/acquisition_durable_root.py` | durable-root and approval-binding policy | yes | does not create a root |
| `src/patchpilot_intelligence_evals/acquisition_graph_policy.py` | proposed allowlist and inspection interface | yes | live use blocked |
| `src/patchpilot_intelligence_evals/acquisition_executor_contract.py` | sealed rehearsal contract | yes | |
| `src/patchpilot_intelligence_evals/acquisition_executor_cli.py` | `acquisition-executor-rehearsal-validation` | yes | validates the contract and the accepted review; does not call Run |
| `src/patchpilot_intelligence_evals/restored_source_graph.py` | optional allowlist parameter; default historical judge and report shape unchanged | yes | historical callers unchanged |
| `src/patchpilot_intelligence_evals/cli.py` | register the validator | yes | |
| `src/patchpilot_intelligence_evals/schemas.py` | register the contract schema | yes | |
| `candidates/authorization/acquisition-executor-rehearsal-contract.json` | sealed contract | yes | digest `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8` |
| `schemas/acquisition-executor-rehearsal-contract.schema.json` | closed contract schema | yes | |
| `tests/test_acquisition_executor_rehearsal.py` | synthetic success and failure matrix | yes | |
| `tests/test_repository.py` | docs, README, and help coverage | yes | |
| `tests/test_workflows.py` | validator order | yes | |
| `.github/workflows/validate.yml` | Repository Contracts step | yes | validator only |
| `README.md` | command and pending-review summary | yes | |
| `docs/architecture/acquisition-executor-rehearsal.md` | shared executor contract | yes | |
| `docs/architecture/proposed-graph-operator-allowlist.md` | first-party operator evidence | yes | |
| `docs/architecture/durable-acquisition-root-and-approval.md` | durable root and approval binding | yes | |
| `docs/operations/track12p0-acquisition-rehearsal.md` | validator procedure | yes | |
| `docs/provenance/track12p0-acquisition-rehearsal.md` | session note | yes | |
| `docs/provenance/track12p0-implementation-review.md` | accepted review narrative | yes | digest produced by `review_digest` |
| `candidates/authorization/track12p0-implementation-review.json` | sealed review record | yes | digest `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1` |
| `docs/execution-records/intelligence-track-12p0.md` | this live record | yes | |

Historical executors, sealed plans, checkpoints, reviews, and provenance records were not edited.

## 9. Verification gate

| Check | Exit code | Result | Count/digest |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages; `Checked 17 packages in 0.14ms` |
| Ruff format/lint | 0 | passed | `828 files already formatted`; `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 531 source files` |
| Unrestricted pytest | 0 | passed | `1263 passed, 1 skipped in 992.14s` after the SHA-binding and historical report-shape corrections |
| Track 12O/12N review validators | 0 | passed | 12O review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`; 12N review `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35` |
| All merged validators | 0 | passed | 239 argument-free workflow commands; 0 failed; elapsed 1277.92s |
| Synthetic end-to-end and failure injections | 0 | passed | `tests/test_acquisition_executor_rehearsal.py` inside the unrestricted suite |
| Corpus/baseline/fixture/comparison/calibration | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases; baseline `productionReady` false; calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, `not-approved` |
| Workflow/dependency policy | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied`; 19 packages, denied 0 |
| Docs/relative links | 0 | passed | `test_relative_links_resolve` |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean |
| Git status/untracked inventory | 0 | passed | implementation files listed in section 8; no historical sealed records |

The single pytest skip remains the existing device-node fixture: errno 1, `Operation not permitted`. That skip is not a pass.

## 10. Scope and mutation proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Runtime/candidate payload transferred | 0 | 0 live bytes; synthetic tests used tiny fake payloads only | passed |
| Track 12N external bytes accessed or modified | false | false | passed |
| Real external root created | false | false | passed |
| Real runtime library/graph/session/Run | false | false | passed |
| Operator approval issued | false | `not-issued` | passed |
| Historical records modified | false | false | passed |
| Dependency/lockfile changed | false | false | passed |

## 11. Independent verification and Principal Architect review

- Independent verifier and independence: a fresh agent that did not own the implementation. It did not edit files. Verdict `PASS`.
- Before/after project fingerprint: `git status --short --branch` SHA-256 `1e1fc1ae0cd955f86d8e37eaee72fc311584ce4ed7885e2134f5db0dcedf0037` at both the start and the end of the first pass. That fingerprint lists paths, not file bytes.
- Findings: historical executors preserved; `execute_acquisition` is parameterized; journal and `unclassified-error` hold; proposed allowlist is closed; live use blocked; frozen authority withheld. Residuals recorded: approval SHA was not required to equal the identity SHA, and the plan digest was not recomputed from the plan body.
- Principal Architect review: `accepted`
- Verdict: `ACQUISITION EXECUTOR REHEARSED AND HARDENED`
- Disposition: `acquisition-executor-rehearsed-and-hardened`
- Bounded corrections: after the implementation review, `_bind` now recomputes the plan digest, and `execute_acquisition` requires approval and checkpoint `executorCommitSha` to equal the identity SHA. A later pass noted that `domainQualifiedOperators` would change the historical report shape; that field is now added only when the proposed allowlist is supplied. This review session recorded the accepted review without redesigning the executor.
- Canonical review digest: `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, produced by `review_digest`
- Final independent verification: section 14, verdict `PASS`. The verifier did not edit files. Residual live blockers remain: independent approval `not-yet-feasible`, graph policy unadopted, SmolLM3 operators `unobserved`, durable root unverified, required GitHub checks not read back, ruleset `not-applied`.

## 12. Final authority state

```text
acquisitionExecutorDisposition: acquisition-executor-rehearsed-and-hardened
syntheticEndToEndPassed: true
graphPolicyResolved: false
liveExecutionAuthorized: false
independentOperatorApprovalReady: false
durableExternalRootVerified: false
requiredGitHubChecksReadBack: false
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

`graphPolicyResolved` stays false because the proposed allowlist is not adopted for live use and the SmolLM3 graph remains unobserved. Live acquisition stays blocked.

Unresolved live prerequisites, none marked complete: exact merged green-CI executor commit SHA; independently verified required GitHub checks; operator read-back of the active GitHub ruleset; operator-only approval mechanism; durable non-age-managed external root; fresh plan and machine checkpoint; fresh single-use attempt; exact runtime and candidate source revalidation; graph-policy authorization. This Session authorizes no transfer. Operational authority stays unchanged and withheld.

## 13. Proposed outcome commit and post-merge

- Proposed successful commit: `refactor(evals): harden and rehearse acquisition executor`
- If blocked, use a result-specific closeout commit after Principal Architect review.
- Required protected checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review.
- PR, merge SHA, merged checks, main synchronization: `pending`.

No commit, push, pull request, merge, release, or deployment was performed.

## 14. Review-session verification

Principal Architect review is `accepted`. The final disposition is `acquisition-executor-rehearsed-and-hardened`. The canonical review digest is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`. Operational authority is unchanged and withheld. Post-merge fields are `pending`.

The command results below are the review-session observations. Section 9 remains the earlier implementation-session gate. The single pytest skip is `test_device_node_is_rejected_when_the_platform_allows_it`: errno 1, `Operation not permitted`. That skip is not a pass.

| Gate | Exit code | Result | Count/digest/evidence |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages; `Checked 17 packages in 0.14ms` |
| Ruff format | 0 | passed | `829 files already formatted` |
| Ruff lint | 0 | passed | `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 531 source files` |
| Unrestricted pytest | 0 | passed | `1263 passed, 1 skipped in 991.94s` |
| `acquisition-executor-rehearsal-validation` | 0 | passed | contract `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`; review `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`; verdict `ACQUISITION EXECUTOR REHEARSED AND HARDENED`; contract `reviewStatus` `pending-principal-architect-review` |
| `track12o-implementation-review-validation` | 0 | passed | review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`; verdict `INVENTORY CANONICALIZATION CONTRACT CORRECTED` |
| `candidate-inventory-canonicalization-validation` | 0 | passed | contract `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`; historical inventory gate `failed` |
| `track12n-implementation-review-validation` | 0 | passed | review `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`; attempt consumed; inventory gate `failed` |
| All merged validators | 0 | passed | 239 argument-free workflow commands, invoked through `main`; 0 failed; elapsed 286.49s |
| Corpus and baseline | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases, status `pass`; baseline `productionReady` false |
| Fixture, comparison, and calibration | 0 | passed | calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, `not-approved`, `productionReady` false; comparison validation status `ok` |
| Workflow-policy validation | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied` |
| Dependency-architecture-policy validation | 0 | passed | 19 packages, denied 0 |
| Documentation and relative links | 0 | passed | `test_relative_links_resolve` |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean |

Independent verifier: a fresh agent that did not own the implementation or this review update. It did not edit files. The tree it checked had these fingerprints at both the start and the end of its check:
- `git status --short --branch` SHA-256 `0c1b93ad57ac758743b98e547fb6c974e102aacad4039eefa1be09a0ad5edea9`
- `git diff HEAD` SHA-256 `17c893ad3004dbcdec5a15e9b187e6a49578b2a5415b3c9716d5bdbc1cc2be40`
- untracked content inventory SHA-256 `40c4794b88a408101c5ad527a3bd983b60df472401fcf44db2a51cbd2a982f31`, 124031 bytes, 18 files
Verdict `PASS`. This note was added after that check. `test_relative_links_resolve` and `git diff --check` were run again after this note.
