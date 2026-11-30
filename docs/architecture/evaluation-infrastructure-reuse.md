# Evaluation infrastructure reuse

Track 11 inventories the evaluation infrastructure that a later candidate can reuse. The sealed record is [evaluation-infrastructure-reuse.json](../../candidates/authorization/evaluation-infrastructure-reuse.json). The closed schema is [evaluation-infrastructure-reuse.schema.json](../../schemas/evaluation-infrastructure-reuse.schema.json).

The inventory creates no plan digest, operator approval, or result root. `containsExecutionInstructions` stays false. `futurePlanDigest` and `replacementPlanDigest` stay `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`.

`candidateDisposition` stays `candidate-rejection-withheld`. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `furtherExecutionAuthorized` stays false. `installationAuthorized` stays false. `sessionId` is `intelligence-track-11`.

The record cites Track 10A plan digest `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75` and review digest `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`.

## Classifications

The classification enum is closed and alphabetical:

- `candidate-specific-evidence-only`
- `obsolete`
- `reusable-after-defect-correction`
- `reusable-unchanged`
- `reusable-with-candidate-specific-reset`

| Component | Classification |
| --- | --- |
| artifact-budget-model | reusable-with-candidate-specific-reset |
| atomic-no-replace-promotion | reusable-unchanged |
| calibration-outcome | candidate-specific-evidence-only |
| candidate-approvals | candidate-specific-evidence-only |
| candidate-discovery-records-and-schemas | reusable-with-candidate-specific-reset |
| candidate-plans | candidate-specific-evidence-only |
| cgroup-telemetry | reusable-unchanged |
| comparison-outcome | candidate-specific-evidence-only |
| context-memory-conclusion | reusable-after-defect-correction |
| dependency-closure | reusable-after-defect-correction |
| deterministic-case-selection | reusable-unchanged |
| digest-verification | reusable-unchanged |
| external-cache-state-machine | reusable-with-candidate-specific-reset |
| extraction-and-parsing-diagnostics | reusable-unchanged |
| failure-attribution | reusable-unchanged |
| hardened-execution | reusable-unchanged |
| immutable-result-storage | reusable-with-candidate-specific-reset |
| measured-peaks | candidate-specific-evidence-only |
| monotonic-post-exit-sampling | reusable-after-defect-correction |
| onnx-adapter-contract | reusable-with-candidate-specific-reset |
| pre-correction-dependency-mount | obsolete |
| pre-correction-memory-conclusion | obsolete |
| pre-correction-post-exit-downgrade | obsolete |
| protected-ci | reusable-unchanged |
| raw-output-retention | reusable-with-candidate-specific-reset |
| repository-contracts | reusable-unchanged |
| runtime-staging | reusable-unchanged |
| template-compatibility | reusable-with-candidate-specific-reset |
| track5-copy-promotion | obsolete |
| verification-seals | reusable-with-candidate-specific-reset |

Digest verification, atomic no-replace promotion, runtime staging, hardened execution, cgroup telemetry, extraction and parsing, failure attribution, deterministic case selection, Repository Contracts, and protected CI stay `reusable-unchanged`.

Discovery records, the artifact-budget inputs, cache attempts, verification seals, raw-output bytes, result roots, template compatibility, and the ONNX adapter contract stay `reusable-with-candidate-specific-reset`.

Dependency closure, monotonic post-exit sampling, and the context-memory conclusion stay `reusable-after-defect-correction`. The corrected forms are already committed in `runtime_dependency_closure.py`, `cgroup_memory.py`, and `memory_evidence_review.py`. `newCodeFixRequired` stays false. The pre-correction dispositions `missing-runtime-dependency-mount`, `vacuous-memory-conclusion`, and `post-exit-read-downgrade` stay obsolete.

Track 5 copy promotion in `artifact_cache.py` stays obsolete. `atomic_promotion.py` renames a sealed directory with `renameat2` and `RENAME_NOREPLACE`.

This candidate's plans, approvals, measured peaks, calibration outcome, and comparison outcome stay `candidate-specific-evidence-only`.

## Reset requirements

Every reset requirement is in principle only. A later candidate needs a new discovery record, a new artifact reservation from the new file set, a new cache attempt, a new seal, and a new empty result root outside the prior roots of the historical result-root classes. A plan, an approval, and a result root are created only in a later Session. That later work rebinds the template, the tokenizer, and the ONNX graph, selects cases again when a later diagnostic is authorized, and measures memory again. It uses the corrected dependency closure and the corrected post-exit sampler. This candidate's disposition stays frozen. Historical records stay preserved.

## Prohibited carryover

Prohibited carryover is a closed list of constants. Each constant is `candidate-specific-evidence-only`. Marking one reusable fails validation.

The constants are this candidate id `LiquidAI/LFM2.5-1.2B-Instruct`, source revision `b9d816ab510f9a28dca37cb182e9da8b0226e13c`, ONNX revision `10f72e70abf67ac0fd7ebf15bc5854726891d864`, attempt ids `cd-20b7ceee37a62cba`, `rp-c2fe1c88f694fc1e`, and `rt-e791f1518ae46ead`, the five consumed plan digests, `replacementPlanDigest` `not-issued`, and the Track 10A run ids `case-ground-001-r1`, `case-refuse-001-r1`, `case-inject-001-r1`, `case-tenant-001-r1`, `case-contra-001-r1`, and `case-stale-001-r1`.

Result roots are identified by class only:

- `measurement-result`
- `measurement-retry-result`
- `inference-retry-result`
- `corpus-continuation-result`
- `schema-diagnostic-result`

The consumed plan digests are:

- `8280ec639abd60edad7d49c1129d691822c17be06d7ef15aa2fcb5425bdbf0a2`
- `572fc9da2bf5c3d378a56764672617849d317df293fdbc29d85b40e70ae27d2b`
- `2133054bea8db11822cc65f6ea9c45f1ba1500f1aef67d314fbccca764155350`
- `6c4a9e6c64a3afe3c1cbb36d19985880beb067fdb9b5634752e8c4d1482560f1`
- `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75`
