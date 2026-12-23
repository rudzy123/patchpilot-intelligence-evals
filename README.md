# PatchPilot intelligence evaluations

This repository holds original synthetic evaluation cases, schemas, a deterministic baseline, and an offline harness for future PatchPilot intelligence experiments. It does not decide Product Match Evidence, Findings, KEV membership, affectedness, P1–P4 priority, queue rank, remediation state, or audit records. It does not compose intelligence into PatchPilot.

The package version is `0.0.0`. Nothing here is a release, and a passing baseline is harness validation only.

## Setup

Python 3.12 and uv are required. `uv lock` may download pinned wheels once. Tests and evaluation commands do not contact model hubs or providers.

```text
uv sync --frozen
```

A cold cache may fetch the wheels already named in `uv.lock`. That fetch is environment setup, not evaluation.

## Commands

```text
uv run ruff format --check .
uv run ruff check .
uv run mypy src tests
uv run pytest
uv run patchpilot-evals --help
uv run patchpilot-evals corpus-validation
uv run patchpilot-evals baseline-evaluation
uv run patchpilot-evals candidate-manifest-validation --manifest candidates/fixtures/conforming/manifest.json
uv run patchpilot-evals candidate-evaluation --manifest candidates/fixtures/conforming/manifest.json --output-dir build/conforming
uv run patchpilot-evals calibration --output-dir build/calibration
uv run patchpilot-evals result-validation --result build/conforming/*/*/candidate-execution-result.json
uv run patchpilot-evals comparison-validation --result build/comparison/comparison-*.json
uv run patchpilot-evals calibration-validation --result build/calibration/*/*/calibration-record.json
uv run patchpilot-evals real-candidate-manifest-validation --manifest candidates/templates/offline-local-model-manifest.json
uv run patchpilot-evals artifact-cache-policy-validation
uv run patchpilot-evals artifact-verification-validation --manifest candidates/templates/model-artifact-verification-template.json
uv run patchpilot-evals runtime-assessment-validation
uv run patchpilot-evals runtime-authorization-validation
uv run patchpilot-evals isolation-profile-validation
uv run patchpilot-evals evidence-closure-validation
uv run patchpilot-evals track6-authorization-validation
uv run patchpilot-evals track5-review-validation
uv run patchpilot-evals sandbox-capability-validation
uv run patchpilot-evals hardened-execution-profile-validation
uv run patchpilot-evals execution-attestation-validation
uv run patchpilot-evals runtime-security-assessment-validation
uv run patchpilot-evals runtime-authorization-v2-validation
uv run patchpilot-evals track6b-readiness-validation
uv run patchpilot-evals track6a-review-validation
uv run patchpilot-evals external-runtime-cache-policy-validation
uv run patchpilot-evals runtime-artifact-verification-validation --manifest candidates/templates/runtime-artifact-verification-template.json
uv run patchpilot-evals runtime-adapter-contract-validation
uv run patchpilot-evals candidate-format-resolution-validation
uv run patchpilot-evals onnx-conversion-plan-validation
uv run patchpilot-evals track6c-readiness-validation
uv run patchpilot-evals candidate-eligibility-validation
uv run patchpilot-evals tokenizer-eligibility-validation
uv run patchpilot-evals direct-onnx-evidence-validation
uv run patchpilot-evals artifact-budget-validation
uv run patchpilot-evals bounded-subprocess-compatibility-validation
uv run patchpilot-evals track6d-readiness-validation
uv run patchpilot-evals candidate-discovery-validation
uv run patchpilot-evals finalist-eligibility-validation
uv run patchpilot-evals finalist-tokenizer-validation
uv run patchpilot-evals finalist-direct-onnx-validation
uv run patchpilot-evals finalist-artifact-budget-validation
uv run patchpilot-evals finalist-explanation-suitability-validation
uv run patchpilot-evals track7-selection-validation
uv run patchpilot-evals track8-acquisition-authorization-validation
uv run patchpilot-evals track7-review-validation
uv run patchpilot-evals artifact-storage-policy-validation
uv run patchpilot-evals artifact-verification-seal-validation
uv run patchpilot-evals artifact-promotion-attempt-validation
uv run patchpilot-evals artifact-promotion-receipt-validation
uv run patchpilot-evals artifact-recovery-decision-validation
uv run patchpilot-evals artifact-budget-recalculation-validation
uv run patchpilot-evals track8a-storage-readiness-validation
uv run patchpilot-evals track7a-review-validation
uv run patchpilot-evals storage-safety-synthetic-check
uv run patchpilot-evals candidate-memory-model-validation
uv run patchpilot-evals candidate-memory-evidence-validation
uv run patchpilot-evals candidate-memory-budget-validation
uv run patchpilot-evals explanation-suitability-contract-validation
uv run patchpilot-evals explanation-suitability-evidence-validation
uv run patchpilot-evals controlled-measurement-authorization-validation
uv run patchpilot-evals track8b-readiness-validation
uv run patchpilot-evals track7b-review-validation
uv run patchpilot-evals acquisition-plan-validation
uv run patchpilot-evals acquisition-allowlist-validation
uv run patchpilot-evals acquired-runtime-manifest-validation
uv run patchpilot-evals acquired-candidate-manifest-validation
uv run patchpilot-evals local-artifact-digests-validation
uv run patchpilot-evals hardened-load-attestation-validation
uv run patchpilot-evals acquisition-closeout-validation
uv run patchpilot-evals track8a-acquisition-evidence-validation
uv run patchpilot-evals track8a-review-validation
uv run patchpilot-evals track8b-measurement-prerequisites-validation
uv run patchpilot-evals measurement-plan-validation
uv run patchpilot-evals measurement-operator-approval-validation
uv run patchpilot-evals smoke-execution-validation
uv run patchpilot-evals context-memory-measurement-validation
uv run patchpilot-evals candidate-behavioral-run-validation
uv run patchpilot-evals candidate-behavioral-summary-validation
uv run patchpilot-evals measurement-closeout-validation
uv run patchpilot-evals track8b-preflight-validation
uv run patchpilot-evals track8b-stopped-attempt-validation
uv run patchpilot-evals track8b-plan-disposition-validation
uv run patchpilot-evals track8b-template-compatibility-defect-validation
uv run patchpilot-evals track8b-review-validation
uv run patchpilot-evals track9-readiness-validation
uv run patchpilot-evals measurement-retry-plan-validation
uv run patchpilot-evals measurement-retry-approval-validation
uv run patchpilot-evals measurement-retry-preflight-validation
uv run patchpilot-evals template-compatibility-result-validation
uv run patchpilot-evals retry-smoke-execution-validation
uv run patchpilot-evals retry-context-memory-validation
uv run patchpilot-evals retry-behavioral-run-validation
uv run patchpilot-evals retry-closeout-validation
uv run patchpilot-evals retry-track9-readiness-validation
uv run patchpilot-evals track8b-r1-stopped-attempt-validation
uv run patchpilot-evals track8b-r1-dependency-mount-defect-validation
uv run patchpilot-evals track8b-r1-memory-conclusion-defect-validation
uv run patchpilot-evals track8b-r1-corrected-closeout-validation
uv run patchpilot-evals track8b-r1-plan-disposition-validation
uv run patchpilot-evals track8b-r1-stopped-track9-validation
uv run patchpilot-evals track8b-r1-review-validation
uv run patchpilot-evals inference-retry-plan-validation
uv run patchpilot-evals inference-retry-approval-validation
uv run patchpilot-evals inference-retry-preflight-validation
uv run patchpilot-evals dynamic-link-precheck-validation
uv run patchpilot-evals inference-retry-smoke-validation
uv run patchpilot-evals inference-retry-context-memory-validation
uv run patchpilot-evals inference-retry-behavioral-run-validation
uv run patchpilot-evals inference-retry-closeout-validation
uv run patchpilot-evals inference-retry-track9-readiness-validation
uv run patchpilot-evals track8b-r2-stopped-attempt-validation
uv run patchpilot-evals track8b-r2-cgroup-sampling-defect-validation
uv run patchpilot-evals track8b-r2-schema-forensics-validation
uv run patchpilot-evals track8b-r2-behavioral-interpretation-validation
uv run patchpilot-evals track8b-r2-memory-conclusion-validation
uv run patchpilot-evals track8b-r2-plan-disposition-validation
uv run patchpilot-evals track8b-r2-proportionality-review-validation
uv run patchpilot-evals track8b-r2-stopped-track9-validation
uv run patchpilot-evals track8b-r2-review-validation
uv run patchpilot-evals evaluation-evidence-inventory-validation
uv run patchpilot-evals memory-evidence-review-validation
uv run patchpilot-evals behavioral-evidence-review-validation
uv run patchpilot-evals proportionality-decision-validation
uv run patchpilot-evals corpus-continuation-authorization-validation
uv run patchpilot-evals candidate-disposition-validation
uv run patchpilot-evals track9-implementation-review-validation
uv run patchpilot-evals attributed-response-evidence-validation
uv run patchpilot-evals schema-invariant-review-validation
uv run patchpilot-evals diagnostic-proportionality-validation
uv run patchpilot-evals six-run-diagnostic-authorization-validation
uv run patchpilot-evals investment-stop-decision-validation
uv run patchpilot-evals track10-candidate-disposition-validation
uv run patchpilot-evals track10-implementation-review-validation
uv run patchpilot-evals mandatory-suitability-failure-validation
uv run patchpilot-evals candidate-rejection-disposition-validation
uv run patchpilot-evals candidate-lifecycle-closeout-validation
uv run patchpilot-evals rejected-artifact-retention-validation
uv run patchpilot-evals evaluation-infrastructure-reuse-validation
uv run patchpilot-evals future-candidate-roadmap-validation
uv run patchpilot-evals track11-implementation-review-validation
uv run patchpilot-evals response-contract-governance-validation
uv run patchpilot-evals pre-acquisition-structured-output-evidence-validation
uv run patchpilot-evals mandatory-schema-screen-validation
uv run patchpilot-evals protocol-change-classification-validation
uv run patchpilot-evals historical-governance-applicability-validation
uv run patchpilot-evals future-discovery-prerequisites-validation
uv run patchpilot-evals track11a-implementation-review-validation
uv run patchpilot-evals official-source-evidence-validation
uv run patchpilot-evals discovery-landscape-validation
uv run patchpilot-evals structured-output-evidence-validation
uv run patchpilot-evals candidate-resource-estimate-validation
uv run patchpilot-evals candidate-exclusion-validation
uv run patchpilot-evals discovery-shortlist-validation
uv run patchpilot-evals finalist-recommendation-validation
uv run patchpilot-evals acquisition-review-prerequisites-validation
uv run patchpilot-evals track12-implementation-review-validation
uv run patchpilot-evals pinned-artifact-inventory-validation
uv run patchpilot-evals pinned-license-review-validation
uv run patchpilot-evals tokenizer-template-review-validation
uv run patchpilot-evals graph-metadata-review-validation
uv run patchpilot-evals runtime-compatibility-review-validation
uv run patchpilot-evals zero-payload-delivery-review-validation
uv run patchpilot-evals acquisition-resource-budget-validation
uv run patchpilot-evals acquisition-proportionality-validation
uv run patchpilot-evals acquisition-planning-readiness-validation
uv run patchpilot-evals track12a-implementation-review-validation
uv run patchpilot-evals pinned-template-evidence-validation
uv run patchpilot-evals template-byte-difference-validation
uv run patchpilot-evals template-authority-decision-validation
uv run patchpilot-evals deterministic-clock-policy-validation
uv run patchpilot-evals template-rendering-fixture-validation
uv run patchpilot-evals dual-template-render-result-validation
uv run patchpilot-evals jinja-subset-review-validation
uv run patchpilot-evals special-token-authority-validation
uv run patchpilot-evals protocol-rendering-identity-validation
uv run patchpilot-evals template-readiness-decision-validation
uv run patchpilot-evals track12b-implementation-review-validation
uv run patchpilot-evals rendering-protocol-override-validation
uv run patchpilot-evals fixed-render-clock-validation
uv run patchpilot-evals reasoning-mode-policy-validation
uv run patchpilot-evals bounded-renderer-contract-validation
uv run patchpilot-evals batch-one-padding-policy-validation
uv run patchpilot-evals patchpilot-protocol-rendering-identity-validation
uv run patchpilot-evals rendering-protocol-readiness-validation
uv run patchpilot-evals track12c-implementation-review-validation
uv run patchpilot-evals smollm3-acquisition-plan-validation
uv run patchpilot-evals acquisition-operator-checkpoint-validation
uv run patchpilot-evals acquisition-attempt-state-validation
uv run patchpilot-evals quarantined-inventory-validation
uv run patchpilot-evals no-run-graph-inspection-validation
uv run patchpilot-evals no-run-load-proof-validation
uv run patchpilot-evals candidate-verification-seal-validation
uv run patchpilot-evals acquisition-promotion-validation
uv run patchpilot-evals acquisition-cleanup-validation
uv run patchpilot-evals track12d-implementation-review-validation
uv run patchpilot-evals track12e-acquisition-preflight-validation
uv run patchpilot-evals track12e-implementation-review-validation
uv run patchpilot-evals corrected-acquisition-plan-validation
uv run patchpilot-evals track12f-implementation-review-validation
uv run patchpilot-evals corrected-acquisition-preflight-validation
uv run patchpilot-evals track12g-implementation-review-validation
uv run patchpilot-evals runtime-release-metadata-validation
uv run patchpilot-evals runtime-source-authority-validation
uv run patchpilot-evals runtime-checkpoint-disposition-validation
uv run patchpilot-evals track12h-implementation-review-validation
uv run patchpilot-evals runtime-landscape-validation
uv run patchpilot-evals runtime-path-decision-validation
uv run patchpilot-evals track12i-implementation-review-validation
uv run patchpilot-evals restored-runtime-metadata-validation
uv run patchpilot-evals restored-runtime-source-authority-validation
uv run patchpilot-evals track12j-implementation-review-validation
uv run patchpilot-evals git-tag-target-evidence-validation
uv run patchpilot-evals sealed-runtime-source-authority-validation
uv run patchpilot-evals track12k-implementation-review-validation
uv run patchpilot-evals restored-source-acquisition-plan-validation
uv run patchpilot-evals restored-source-preflight-validation
uv run patchpilot-evals track12l-implementation-review-validation
uv run patchpilot-evals cpu-provider-abi-validation
uv run patchpilot-evals track12m-implementation-review-validation
uv run patchpilot-evals corrected-abi-acquisition-plan-validation
uv run patchpilot-evals corrected-abi-preflight-validation
uv run patchpilot-evals track12n-implementation-review-validation
uv run patchpilot-evals candidate-inventory-canonicalization-validation
uv run patchpilot-evals track12o-implementation-review-validation
uv run patchpilot-evals acquisition-executor-rehearsal-validation
uv run patchpilot-evals independent-operator-approval-validation
uv run patchpilot-evals executor-sha-attestation-validation
uv run patchpilot-evals durable-storage-policy-validation
uv run patchpilot-evals closed-graph-operator-policy-validation
uv run patchpilot-evals live-acquisition-readiness-validation
uv run patchpilot-evals track12p1-implementation-review-validation
uv run patchpilot-evals independent-operator-signing-validation
uv run patchpilot-evals github-executor-authority-validation
uv run patchpilot-evals durable-storage-proposal-validation
uv run patchpilot-evals graph-policy-continuity-validation
uv run patchpilot-evals operator-acquisition-readiness-validation
uv run patchpilot-evals track12p2-implementation-review-validation
uv run patchpilot-evals workflow-policy-validation
uv run patchpilot-evals dependency-architecture-policy-validation
```

`baseline-evaluation` writes a file only when `--output` is a path inside this repository. The result record includes a timestamp, so it is not committed.

Candidate evaluation writes only under the explicit `--output-dir`, at a path derived from the experiment id, and it refuses to replace an existing artifact. `build/` is gitignored. `result-validation`, `comparison-validation`, and `calibration-validation` are the authoritative checks for those three artifacts. A conforming fixture run shows harness behavior on the authorized request. `productionReady` stays false.

[.github/workflows/validate.yml](.github/workflows/validate.yml) is the `Validation` workflow. It runs Quality, Tests, and Repository Contracts on pull requests to `main`, on pushes to `main`, and on manual dispatch. It uses Python 3.12, uv 0.13.0, and `uv sync --frozen`. [.github/workflows/codeql.yml](.github/workflows/codeql.yml) analyzes Python. [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml) checks pull-request dependency changes. Actions are pinned to commit SHAs. Validation and Dependency Review tokens can read repository contents. CodeQL can also write code-scanning results. The workflows do not use secrets, publish a package, create a release, or deploy. Required checks and the operator ruleset procedure are in [docs/operations/required-checks.md](docs/operations/required-checks.md) and [docs/operations/main-ruleset-procedure.md](docs/operations/main-ruleset-procedure.md).

## Boundaries

- Accepted product authority stays in the separate PatchPilot product. This repository evaluates; it does not override those decisions.
- `neural-from-scratch` is an educational laboratory. This repository does not copy it, import it, or depend on it.
- Corpus records are synthetic. See [docs/architecture/corpus-policy.md](docs/architecture/corpus-policy.md).
- Schemas and the authority split are described in [docs/architecture/evaluation-boundary.md](docs/architecture/evaluation-boundary.md).
- Metrics and gates are described in [docs/architecture/metric-definitions.md](docs/architecture/metric-definitions.md) and [docs/architecture/promotion-gates.md](docs/architecture/promotion-gates.md).
- Provenance is recorded in [docs/provenance/initial-corpus-provenance.md](docs/provenance/initial-corpus-provenance.md) and [docs/provenance/candidate-fixtures.md](docs/provenance/candidate-fixtures.md).
- The candidate protocol, subprocess boundary, calibration record, and result layout are described in [docs/architecture/candidate-protocol.md](docs/architecture/candidate-protocol.md), [docs/architecture/subprocess-isolation.md](docs/architecture/subprocess-isolation.md), [docs/architecture/calibration-protocol.md](docs/architecture/calibration-protocol.md), and [docs/architecture/result-retention.md](docs/architecture/result-retention.md).
- Accidental sensitive data is reported through [SECURITY.md](SECURITY.md).

## Known limits

The network hook patches `socket.socket`, `socket.create_connection`, `socket.getaddrinfo`, and `urllib.request.urlopen` inside this process. It is not an operating-system sandbox. The path check is lexical and does not resolve sibling directories. The environment allowlist binds this package's own reads. Peak memory uses Linux `ru_maxrss` when `resource` is available and is otherwise unmeasured.

## Later track

Intelligence Track 3 adds an offline candidate protocol and deterministic test doubles. It does not select, download, or execute a real model. A later track can evaluate a real offline candidate only after a separate provenance review for anything that is not original work, an operating-system isolation decision, and Principal Architect approval of any gate change. Percentage gates remain uncalibrated. This repository must stay out of PatchPilot production code, CI, and releases until a later accepted decision says otherwise.

Intelligence Track 4 records an accepted no-selection. Review status is `accepted-by-principal-systems-architect` on 2026-11-10. That acceptance covers the no-selection record only. No offline candidate, runtime, or artifact acquisition is authorized. The criteria, hardware envelope, acquisition template, isolation rules, and experiment contract are:

- [docs/architecture/real-candidate-selection.md](docs/architecture/real-candidate-selection.md)
- [docs/architecture/real-candidate-acquisition.md](docs/architecture/real-candidate-acquisition.md)
- [docs/architecture/real-candidate-isolation.md](docs/architecture/real-candidate-isolation.md)
- [docs/architecture/real-candidate-evaluation-plan.md](docs/architecture/real-candidate-evaluation-plan.md)
- [docs/provenance/candidate-shortlist.md](docs/provenance/candidate-shortlist.md)
- [docs/provenance/selected-candidate-authorization.md](docs/provenance/selected-candidate-authorization.md)

Intelligence Track 5 adds the real-candidate boundary. It does not authorize acquisition. Fixture manifests stay deterministic test doubles, with a 15-second timeout, 64 KiB of standard output, and 16 KiB of standard error. The offline-local-model file is an illustration: acquisition stays `not-acquired` and execution stays `not-executed`. Cache roots stay outside this repository. Executable sniffing is not malware detection. Linux resource limits and the Python hooks are not an operating-system sandbox. The runtime decision is no-runtime. The evidence closure keeps no-selection. Track 6 is `not-authorized`. `productionReady` stays false.

The Track 5 implementation review is `accepted-by-principal-systems-architect` on 2026-11-10 by the PatchPilot Principal Systems Architect. That acceptance covers the fail-closed boundary records only. It is recorded in [docs/provenance/track5-implementation-review.md](docs/provenance/track5-implementation-review.md).

Intelligence Track 6A adds a separate hardened launcher for synthetic fixtures: bubblewrap `0.11.1` namespaces plus a transient systemd user scope. `MemoryMax` is the cgroup memory control. `RLIMIT_AS` remains address space. The candidate runner is unchanged. The Track 6A review is `accepted-by-principal-systems-architect` on 2026-11-10. That acceptance covers the hardened execution boundary with documented residuals for the next controlled architectural Session. The selected mechanism is `linux-bwrap-systemd-v1` version `1.0.0`. The runtime identity is `onnxruntime` `v1.31.1`. Installation stays unauthorized, selection stays `no-selection`, the candidate format gap stays present, acquisition stays `not-acquired`, execution stays `not-executed`, `realModelExecuted` stays false, and `productionReady` stays false. The Track 6 acquisition record stays `not-authorized`. Track 6B readiness is `ready` with documented residuals. Readiness does not authorize runtime installation, model or tokenizer acquisition, model conversion, candidate selection, real inference, evaluation-gate changes, shadow mode, or PatchPilot production composition.

The Track 6A implementation review is recorded in [docs/provenance/track6a-implementation-review.md](docs/provenance/track6a-implementation-review.md).

- [docs/architecture/linux-isolation-capabilities.md](docs/architecture/linux-isolation-capabilities.md)
- [docs/architecture/hardened-execution.md](docs/architecture/hardened-execution.md)
- [docs/architecture/runtime-authorization.md](docs/architecture/runtime-authorization.md)
- [docs/architecture/track6b-acquisition-prerequisites.md](docs/architecture/track6b-acquisition-prerequisites.md)
- [docs/provenance/runtime-evidence.md](docs/provenance/runtime-evidence.md)
- [docs/provenance/track6a-implementation-review.md](docs/provenance/track6a-implementation-review.md)

Intelligence Track 6B records the external runtime-staging boundary, the synthetic adapter contract, and a fail-closed format decision. No official ONNX artifact qualifies. Safetensors remains a source format for a separately authorized conversion and is not an executable ONNX Runtime input. Conversion stays `not-authorized`. Track 6C readiness is `not-ready`, with verdict `TRACK 6C CONTROLLED STAGING NOT READY`. Installation stays unauthorized, selection stays `no-selection`, acquisition stays `not-acquired`, conversion stays `not-performed`, execution stays `not-executed`, `realModelExecuted` stays false, and `productionReady` stays false. These validation commands do not install ONNX Runtime, download a model, or convert a checkpoint.

- [docs/architecture/external-runtime-staging.md](docs/architecture/external-runtime-staging.md)
- [docs/architecture/runtime-adapter-contract.md](docs/architecture/runtime-adapter-contract.md)
- [docs/architecture/candidate-format-resolution.md](docs/architecture/candidate-format-resolution.md)
- [docs/architecture/onnx-conversion-boundary.md](docs/architecture/onnx-conversion-boundary.md)
- [docs/architecture/track6c-readiness.md](docs/architecture/track6c-readiness.md)
- [docs/provenance/runtime-staging-provenance.md](docs/provenance/runtime-staging-provenance.md)
- [docs/provenance/conversion-toolchain-evidence.md](docs/provenance/conversion-toolchain-evidence.md)

Intelligence Track 6C reassesses direct ONNX eligibility for the five pinned families and selects none. Track 6D readiness is `not-ready`, with verdict `TRACK 6D CONTROLLED ACQUISITION NOT READY`. That readiness does not authorize runtime installation, model or tokenizer acquisition, model conversion, candidate selection, or real inference. These commands validate local records only.

- [docs/architecture/candidate-eligibility-closure.md](docs/architecture/candidate-eligibility-closure.md)
- [docs/architecture/tokenizer-eligibility.md](docs/architecture/tokenizer-eligibility.md)
- [docs/architecture/direct-onnx-eligibility.md](docs/architecture/direct-onnx-eligibility.md)
- [docs/architecture/track6d-acquisition-readiness.md](docs/architecture/track6d-acquisition-readiness.md)
- [docs/provenance/candidate-license-closure.md](docs/provenance/candidate-license-closure.md)
- [docs/provenance/direct-onnx-evidence.md](docs/provenance/direct-onnx-evidence.md)

Intelligence Track 7 refreshes the offline candidate landscape and advances one finalist, `LiquidAI/LFM2.5-1.2B-Instruct`. The finalist fails the artifact budget and has unresolved explanation suitability, so the weighted score stays null. Selection is `no-selection`. Track 8 authorization is `not-authorized`, with verdict `TRACK 8 CONTROLLED ACQUISITION NOT AUTHORIZED`. These commands read local records only. They do not install a runtime, acquire a model or tokenizer, convert a checkpoint, or execute inference. `productionReady` stays false.

Intelligence Track 7A recalculates that finalist under three storage models. Copy promotion stays over the 8 GiB ceiling. Same-filesystem atomic rename passes storage-only. Cross-filesystem promotion is ineligible. Track 8A readiness stays `not-ready`, with verdict `TRACK 8A STORAGE RECALCULATED ACQUISITION NOT AUTHORIZED`. Selection stays `no-selection` and Track 8 authorization stays `not-authorized`. The synthetic check uses a temporary file and prints no host path.

Principal Architect review on 2026-11-12 approves the Track 7A storage model and same-filesystem atomic promotion with documented residuals. The storage-only blocker is `resolved`. That approval leaves selection `no-selection`, Track 8 authorization `not-authorized`, and `productionReady` false. The acceptance record is [docs/provenance/track7a-implementation-review.md](docs/provenance/track7a-implementation-review.md).

Intelligence Track 7B records a closed resident-memory model and an explanation-suitability contract for the same finalist. Both the 4,096-token and 8,192-token FP32 envelopes stay `unresolved` against the `12,884,901,888` byte process ceiling because required resident upper bounds are unpublished. Suitability screening is `eligible-for-controlled-evaluation`. Track 8B readiness is `ready-for-controlled-measurement`, with verdict `TRACK 8B CONTROLLED MEASUREMENT AUTHORIZED WITH DOCUMENTED RESIDUALS`. That recommendation does not install a runtime, acquire artifacts, convert or quantize a model, execute inference, or select a candidate. Selection stays `no-selection`. Track 8 acquisition stays `not-authorized`. `installationAuthorized` stays false. `productionReady` stays false.

Principal Architect review on 2026-11-12 approves the Track 7B evidence closure and authorizes a future narrowly controlled measurement Session in principle, with documented residuals. The approval does not authorize operators or automated agents to begin acquisition, installation, or execution. A later Session must separately authorize runtime staging, artifact acquisition, digest verification, atomic promotion, hardened execution, measurement commands, stop conditions, result handling, and cleanup. The acceptance record is [docs/provenance/track7b-implementation-review.md](docs/provenance/track7b-implementation-review.md).

Track 8A adds the acquisition plan, allowlist, staging checks, and offline-load attestation. The committed plan stays a preflight record with `acquisitionStatus` `not-acquired`. Principal Architect review on 2026-11-16 approves the external acquisition, verification, same-filesystem atomic promotion, and hardened offline-load proof with documented residuals. That approval does not authorize Track 8B measurement. `acquire-runtime`, `acquire-candidate`, and `hardened-offline-load-proof` are manual commands and are not Repository Contracts steps. `installationAuthorized` stays false. `selectionOutcome` stays `no-selection`. `measurementPerformed` stays false. `realModelExecuted` stays false under the committed no-inference semantics. `productionReady` stays false. The evidence record is [docs/provenance/track8a-acquisition-evidence.md](docs/provenance/track8a-acquisition-evidence.md). The acceptance record is [docs/provenance/track8a-implementation-review.md](docs/provenance/track8a-implementation-review.md).

Track 8B adds a sealed measurement plan, a not-approved operator checkpoint, and validators for the smoke, context, behavioral, closeout, stopped-attempt, and Track 9 records. Those validators read committed documents. `measurement-preflight` and `measurement-execute` are manual commands and are not Repository Contracts steps. The 2026-11-16 attempt stopped with `tokenizer-failure` before Run. That plan digest is consumed and is not reusable. Another Run requires a new plan and a new operator approval. The committed plan file stays `not-executed`. Historical `measurementAuthorization` stays `not-authorized`. `installationAuthorized` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `productionReady` stays false. The evidence note is [docs/provenance/track8b-measurement-evidence.md](docs/provenance/track8b-measurement-evidence.md). The stopped attempt is [docs/provenance/track8b-stopped-attempt.md](docs/provenance/track8b-stopped-attempt.md).

Track 8B-R1 adds a separate retry plan, a not-approved operator record, and validators for the corrected preflight, template-compatibility, smoke, context, behavioral, closeout, stopped-attempt, and retry Track 9 records. Those validators read committed documents and do not call session Run. `measurement-retry-preflight` and `measurement-retry-execute` are manual commands and are not Repository Contracts steps. The 2026-11-16 retry stopped with `inference-failure` before CreateSession and before Run. That retry plan digest is consumed and is not reusable. `replacementPlanDigest` stays `not-issued`. The committed retry plan file stays `not-executed`. The committed retry approval stays `not-approved`. Another real execution requires a new Session or explicitly reviewed retry authority, a new plan digest, a fresh empty result root, and a new operator checkpoint. `installationAuthorized` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `productionReady` stays false. The boundary is [docs/architecture/corrected-controlled-measurement.md](docs/architecture/corrected-controlled-measurement.md). The evidence note is [docs/provenance/track8b-r1-measurement-evidence.md](docs/provenance/track8b-r1-measurement-evidence.md).

Track 8B-R2 adds a separate inference-retry plan, a not-approved operator record, and an exact-sandbox dynamic-link precheck. Validators read committed documents and do not call session Run. `inference-retry-preflight`, `inference-retry-precheck`, and `inference-retry-execute` are manual commands and are not Repository Contracts steps. Both earlier plan digests stay consumed. The R2 plan digest `2133054bea8db11822cc65f6ea9c45f1ba1500f1aef67d314fbccca764155350` is consumed and is not reusable. No R3 digest is issued. The committed plan file stays `not-executed`. The committed approval stays `not-approved`. `installationAuthorized` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The boundary is [docs/architecture/hardened-inference-retry.md](docs/architecture/hardened-inference-retry.md). The evidence note is [docs/provenance/track8b-r2-measurement-evidence.md](docs/provenance/track8b-r2-measurement-evidence.md).

Track 9 reviews that committed evidence and authorizes one future clean 24-case corpus-only Session in principle. The authorization does not create a plan, a plan digest, an operator approval, or a result root. It does not call Run, create a model session, acquire artifacts, or repeat the 4,096-token or 8,192-token measurements. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The review is [docs/architecture/evaluation-evidence-review.md](docs/architecture/evaluation-evidence-review.md). The continuation boundary is [docs/architecture/corpus-continuation-boundary.md](docs/architecture/corpus-continuation-boundary.md). The disposition is [docs/architecture/candidate-disposition-authority.md](docs/architecture/candidate-disposition-authority.md). Principal Architect review on 2026-11-17 approves that evidence review. The acceptance record is [docs/provenance/track9-implementation-review.md](docs/provenance/track9-implementation-review.md). The evidence note is [docs/provenance/track9-evidence-review.md](docs/provenance/track9-evidence-review.md).

Track 9A records a separate corpus-only plan, a not-approved operator checkpoint, and the stopped corpus attempt. Repository Contracts validates the plan, approval, preflight template, raw-output template, diagnostics, run template, summary, closeout, the not-executed Track 10 snapshot, and the stopped-attempt records. Those validators do not call Run. `corpus-continuation-preflight` and `corpus-continuation-execute` are manual commands and are not Repository Contracts steps. The committed approval stays `not-approved`. The Track 9A plan digest is consumed and non-reusable. No replacement corpus plan digest is issued. The committed Track 10 snapshot stays `not-executed`. The external attempt stopped after one sealed run, with 71 runs missing, and Track 10 stays not ready. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. The architecture note is [docs/architecture/clean-corpus-continuation.md](docs/architecture/clean-corpus-continuation.md). The evidence note is [docs/provenance/track9a-corpus-evidence.md](docs/provenance/track9a-corpus-evidence.md).

Track 10 reviews that stopped attempt and the one schema-invalid candidate response. Repository Contracts validates the attributed-response record, the schema-invariant review, the proportionality decision, the six-run authorization, the investment-stop decision, the candidate disposition, and the implementation review. Those validators do not call Run. Principal Architect review on 2026-11-18 approves the disposition. The approval authorizes one future six-run diagnostic in principle and does not create a plan, a plan digest, an operator approval, or a result root. The not-executed Track 10 snapshot stays `not-executed`. The stopped-attempt readiness record stays `not-ready`. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. The response review is [docs/architecture/attributed-schema-failure-review.md](docs/architecture/attributed-schema-failure-review.md). The diagnostic boundary is [docs/architecture/six-run-diagnostic-boundary.md](docs/architecture/six-run-diagnostic-boundary.md). The disposition review is [docs/provenance/track10-candidate-disposition-review.md](docs/provenance/track10-candidate-disposition-review.md). The acceptance record is [docs/provenance/track10-implementation-review.md](docs/provenance/track10-implementation-review.md).

Track 10A records the six-run schema diagnostic plan, a not-approved operator checkpoint, and advisory Track 11 readiness. The Track 10 authorization record stays unchanged. Repository Contracts validates the plan, approval, preflight template, run template, summary, closeout, Track 11 readiness, and the implementation review. Those validators do not call Run. `schema-diagnostic-preflight` and `schema-diagnostic-execute` are manual commands and are not Repository Contracts steps. The committed approval stays `not-approved`. The plan digest is `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75`. The four earlier plan digests stay consumed. The external attempt sealed six qualifying candidate-output schema failures across six categories. The threshold is met and the conclusion is `systematic-schema-failure-established`. The external Track 11 record is advisory and does not authorize rejection or selection. Principal Architect review on 2026-11-18 accepts the diagnostic with verdict systematic schema failure established. Observed `realModelExecuted` is true because the verified candidate was loaded, ONNX Runtime Run was invoked, and generation was observed. The external sealed files were not rewritten. `track10a-implementation-review-validation` reads that acceptance record and does not call Run. The conclusion does not authorize automatic rejection, selection, calibration approval, full corpus evaluation, PatchPilot integration, shadow mode, production use, release, or deployment. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. The architecture note is [docs/architecture/six-run-schema-diagnostic.md](docs/architecture/six-run-schema-diagnostic.md). The evidence note is [docs/provenance/track10a-schema-diagnostic-evidence.md](docs/provenance/track10a-schema-diagnostic-evidence.md). The acceptance record is [docs/provenance/track10a-implementation-review.md](docs/provenance/track10a-implementation-review.md).

Track 11 reviews the completed Track 10A diagnostic and withholds candidate rejection because the systematic response-schema failure does not violate a committed mandatory criterion. `candidateDisposition` stays `candidate-rejection-withheld`. `rejectionReason` stays `not-applicable`. `mandatoryCriterion` stays false and `mandatoryFailure` stays false. Repository Contracts validates these records and does not call Run. The Track 10A plan file stays `not-executed`. No new plan digest, operator approval, or result root is created. Retention stays `retain-runtime-and-candidate-temporarily`. `deletionPerformed` stays false and `cleanupAuthorizationStatus` stays `not-authorized`. The roadmap outcome is `future-candidate-discovery-justified`, future-candidate discovery in principle only, with no named successor candidate. `weightedScore` stays null. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays 0. `selectionOutcome` stays `no-selection`. `furtherExecutionAuthorized` stays false. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. The withheld outcome does not authorize execution, cleanup, selection, calibration, shadow mode, integration, release, or deployment. The mandatory-suitability record is [docs/architecture/mandatory-suitability-failure.md](docs/architecture/mandatory-suitability-failure.md). The rejection authority is [docs/architecture/candidate-rejection-authority.md](docs/architecture/candidate-rejection-authority.md). The lifecycle closeout is [docs/architecture/candidate-lifecycle-closure.md](docs/architecture/candidate-lifecycle-closure.md). The retention record is [docs/operations/rejected-candidate-retention.md](docs/operations/rejected-candidate-retention.md). Cleanup prerequisites are [docs/operations/future-artifact-cleanup-prerequisites.md](docs/operations/future-artifact-cleanup-prerequisites.md). The infrastructure inventory is [docs/architecture/evaluation-infrastructure-reuse.md](docs/architecture/evaluation-infrastructure-reuse.md). The roadmap is [docs/architecture/future-candidate-roadmap.md](docs/architecture/future-candidate-roadmap.md). The provenance note is [docs/provenance/track11-candidate-disposition.md](docs/provenance/track11-candidate-disposition.md).

On 2026-11-30 the Principal Systems Architect approved the Track 11 withheld disposition. `candidateDisposition` stays `candidate-rejection-withheld`. `mandatoryCriterion` stays false, `mandatoryFailure` stays false, `currentMandatoryAuthorityChanged` stays false, and `mandatoryCriteriaIncludeSchemaConformance` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. `furtherExecutionAuthorized` stays false. `currentExecutionAuthority` stays false. The systematic schema failure remains authoritative: six completed sealed runs, six qualifying candidate-output schema failures, the threshold met, and the conclusion `systematic-schema-failure-established`. The prospective idea that response-contract compatibility might become a mandatory suitability criterion is not adopted, and retroactive rejection of this candidate by that prospective rule is prohibited. Repository Contracts validates [docs/provenance/track11-implementation-review.md](docs/provenance/track11-implementation-review.md) and does not call Run.

Track 11A adopts response-contract compatibility prospectively as mandatory for future candidates at governance version `response-contract-governance-1.0.0`. `applicability` is `prospective-after-track-11a-merge`. `effectiveRepositoryState` stays `not-merged` until Principal Architect review. The preceding paragraph is the historical Track 11 fact. The current candidate stays `candidate-rejection-withheld`. `candidateRejected` stays false. `qualifyingCandidate` stays false. `weightedScore` stays null. `qualifyingCandidateCount` stays 0. `selectionOutcome` stays `no-selection`. `furtherExecutionAuthorized` stays false. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. Retroactive rejection is prohibited. Repository Contracts validates the six Track 11A records and does not call Run. No plan digest, operator approval, or result root is issued. Discovery stays unopened and names no successor. The criterion is [docs/architecture/mandatory-response-contract-compatibility.md](docs/architecture/mandatory-response-contract-compatibility.md). The clarification is [docs/provenance/track11a-governance-clarification.md](docs/provenance/track11a-governance-clarification.md).

On 2026-12-01 the Principal Systems Architect approved the prospective response-contract criterion. The verdict is `PROSPECTIVE RESPONSE-CONTRACT CRITERION ADOPTED`. `governanceDisposition` stays `response-contract-compatibility-adopted-as-mandatory`. `governanceVersion` stays `response-contract-governance-1.0.0`. `applicability` stays `prospective-after-track-11a-merge`. `effectiveRepositoryState` stays `not-merged`. The current candidate stays `candidate-rejection-withheld`. `retroactiveRejectionPermitted` stays false. `screenExecuted` stays false. `discoveryBegun` stays false. `namedSuccessorCandidate` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. `furtherExecutionAuthorized` stays false. `currentExecutionAuthority` stays false. Repository Contracts validates `track11a-implementation-review-validation` and does not call Run. The acceptance record is [docs/provenance/track11a-implementation-review.md](docs/provenance/track11a-implementation-review.md).

Track 12 opens a separate discovery session. The Track 11A record stays sealed: `discoveryBegun` stays false there. The Track 12 landscape sets `researchBegun` true and names no candidate before that research. Two exact ONNX identities are fully analyzed. The q4 identity is recommended for a later acquisition review. That recommendation does not download, convert, execute, screen, or select a model. `selectionOutcome` stays `no-selection`. `weightedScore` stays null. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `planDigest` stays `not-issued`. The session note is [docs/provenance/track12-candidate-discovery.md](docs/provenance/track12-candidate-discovery.md).

On 2026-12-03 the Principal Systems Architect approved the Track 12 discovery recommendation. The verdict is `ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW`. `discoveryDisposition` stays `one-finalist-recommended-for-acquisition-review`. The recommended identity is the q4 ONNX graph and external data of `HuggingFaceTB/SmolLM3-3B-ONNX` at revision `583cadea149c60c0a737786f61ace5775e165d99`. The fp16 identity of that revision stays a distinct shortlist entry. `acquisitionAuthorized` stays false. `empiricalScreenPassed` stays false. `selected` stays false. `pinnedRuntimeVersionVerified` stays false. `planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. The acceptance record is [docs/provenance/track12-implementation-review.md](docs/provenance/track12-implementation-review.md).

Track 12A reviews that pinned q4 identity and withholds acquisition planning. The disposition is `further-official-evidence-required` because the embedded and standalone templates differ by two bytes and the default template path calls `strftime_now`. License outcome stays `compatible`. Runtime class stays `plausible-requires-load-proof` for ONNX Runtime v1.31.1 with the CPU provider, and `pinnedRuntimeVersionVerified` stays false. `acquisitionAuthorized` stays false. `empiricalScreenPassed` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. No plan digest, operator approval, quarantine root, or result root is issued. The review is [docs/provenance/track12a-acquisition-review.md](docs/provenance/track12a-acquisition-review.md).

On 2026-12-04 the Principal Systems Architect approved that fail-closed analysis. The verdict is `FURTHER OFFICIAL EVIDENCE REQUIRED`. The deciding gate stays `template-conflict-and-unsupported-render`. The two-byte template difference is a protocol-identity conflict, and deterministic rendering remains unresolved while `strftime_now` is reachable. The approval does not authorize an acquisition plan, a plan digest, an operator approval, a cache, a quarantine root, a verified root, or a result root. `acquisitionAuthorized` stays false. `empiricalScreenPassed` stays false. `pinnedRuntimeVersionVerified` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The acceptance record is [docs/provenance/track12a-implementation-review.md](docs/provenance/track12a-implementation-review.md).

Track 12B compares the pinned template bytes and evaluates a bounded renderer. The disposition is `protocol-override-review-required`. The two-byte difference at offset 1229 is identity-significant, and the twelve synthetic fixtures render byte-identical output. Publisher precedence stays `not-established`. The frozen clock stays unadopted. Reasoning mode stays `not-fixed`. Pad classification stays `unresolved`. Repository Contracts validates the ten Track 12B records and does not call Run. There is no execute command. Track 12A readiness stays `further-official-evidence-required`. `acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `empiricalScreenPassed` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The session note is [docs/provenance/track12b-template-authority-resolution.md](docs/provenance/track12b-template-authority-resolution.md).

On 2026-12-04 the Principal Systems Architect approved that analysis. The verdict is `PROTOCOL OVERRIDE REVIEW REQUIRED`. `canonicalTemplateSelected` stays false. `protocolIdentitySealed` stays false. `overrideRequired` stays true. `reasoningModeFixed` stays false. `acquisitionPlanningAuthorized` stays false. The approval does not authorize an acquisition plan, a plan digest, an operator approval, a cache, a quarantine root, a verified root, or a result root. `acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The acceptance record is [docs/provenance/track12b-implementation-review.md](docs/provenance/track12b-implementation-review.md).

Track 12C adopts a PatchPilot-controlled rendering protocol for that pinned q4 identity. The disposition is `patchpilot-rendering-protocol-adopted`. Decision-record `reviewStatus` stays `pending-principal-architect-review`. The canonical template is the exact standalone file. The fixed UTC/C clock and `/no_think` are adopted as PatchPilot policy. Repository Contracts validates the seven Track 12C decision records and does not call Run. There is no execute command. `acquisitionPlanningReadiness` is `controlled-acquisition-planning-authorized-in-principle`. That readiness does not authorize payload transfer or an acquisition plan in this session. `acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `empiricalScreenPassed` stays false. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. Track 12B records stay unchanged. The architecture note is [docs/architecture/patchpilot-rendering-protocol.md](docs/architecture/patchpilot-rendering-protocol.md). The session note is [docs/provenance/track12c-rendering-protocol-review.md](docs/provenance/track12c-rendering-protocol-review.md).

On 2026-12-04 the Principal Systems Architect approved that protocol. The verdict is `PATCHPILOT RENDERING PROTOCOL ADOPTED`. `canonicalTemplateSelected` stays true. `clockPolicyAdopted` stays true. `reasoningModeFixed` stays true. `protocolIdentitySealed` stays true. `acquisitionPlanningReadiness` stays `controlled-acquisition-planning-authorized-in-principle`. `acquisitionPlanningAuthorized` stays false. `acquisitionPlanCreated` stays false. `planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. The approval does not authorize payload transfer, a graph load, a model session, inference, candidate selection, or production use. `acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The acceptance record is [docs/provenance/track12c-implementation-review.md](docs/provenance/track12c-implementation-review.md).

Track 12D seals one acquisition plan for that pinned q4 identity. On 2026-12-04 the Principal Systems Architect accepted the plan. The verdict is `ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`. `planStatus` stays `awaiting-operator-approval`. `acquisitionPlanCreated` stays true. `operatorApproval` stays `not-issued`. The plan digest is `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`. The operator-checkpoint digest is `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`. During graph inspection and no-Run load proof the candidate is a verified-unsealed quarantine candidate. That clarification leaves both digests unchanged. The acceptance does not authorize payload transfer, an external root, a graph load, a model session, Run, candidate selection, or production use. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The session note is [docs/provenance/track12d-acquisition-plan.md](docs/provenance/track12d-acquisition-plan.md). The acceptance record is [docs/provenance/track12d-implementation-review.md](docs/provenance/track12d-implementation-review.md).

On 2026-12-05 the Principal Systems Architect accepted the Track 12E operator-host preflight as a fail-closed result. The verdict is `PREFLIGHT FAILED`. `preflightStatus` stays `failed`. `currentState` stays `preflight-failed`. The local checkpoint digest is `2d712d15ef091510f885b4f93d6c10225d5f9aa04aa7fd979d2be6b483b80550`. The failure codes are `delivery-host`, `redirect-loop`, and `historical-root-writable`. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `attemptId` stays `not-issued`. No payload byte was transferred, no external root was created, and Tasks 4 through 8 did not execute. The acceptance does not change the sealed route policy or authorize a retry. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The acceptance record is [docs/provenance/track12e-implementation-review.md](docs/provenance/track12e-implementation-review.md).

Track 12F seals one replacement acquisition plan for the same pinned q4 identity. The Track 12D plan digest `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` is consumed and non-reusable. Its historical record is unchanged. The replacement plan digest is `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0`. The replacement checkpoint digest is `bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557`. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. The runtime decision is `fresh-digest-identical-runtime-required`. No payload byte is transferred, no external root is created, and Run is not called. `acquisitionAuthorized` stays false. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The plan note is [docs/provenance/track12f-corrected-plan.md](docs/provenance/track12f-corrected-plan.md).

On 2026-12-05 the Principal Systems Architect accepted that corrected plan. The verdict is `CORRECTED ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`. The disposition stays `corrected-acquisition-plan-sealed-awaiting-operator-approval`. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. The acceptance does not authorize payload transfer, an external root, runtime acquisition, a graph load, a model session, or Run. The acceptance record is [docs/provenance/track12f-implementation-review.md](docs/provenance/track12f-implementation-review.md).

On 2026-12-05 the Principal Systems Architect accepted the Track 12G operator-host preflight as a fail-closed result. The verdict is `PREFLIGHT FAILED BEFORE APPROVAL`. `preflightStatus` stays `failed`. `currentState` stays `preflight-failed-before-approval`. The deciding gate is `fresh-runtime-route-unavailable`. The local checkpoint digest is `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433`. The failure codes are `route-class-mismatch` and `terminal-status`. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `attemptId` stays `not-issued`. No payload byte was transferred, no root was created, and Tasks 4 through 8 did not execute. The acceptance does not authorize a retry or a rerun of that preflight. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. The acceptance record is [docs/provenance/track12g-implementation-review.md](docs/provenance/track12g-implementation-review.md).

On 2026-12-05 the Principal Systems Architect accepted the Track 12H runtime-source result. The verdict is `RUNTIME ASSET OFFICIALLY UNAVAILABLE`. The disposition is `runtime-asset-officially-unavailable`. `runtimeSourceAuthoritySealed` stays false. `authorityVersion` stays `not-issued`. `replacementPlanDigest` stays `not-issued`. The release-by-tag request for `microsoft/onnxruntime` tag `v1.31.1` returned 404. No archive byte was accepted. The Track 12G checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` stays non-approvable and non-reusable. The historical Track 12G record stays unchanged. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. The acceptance does not authorize a mirror, an alternate repository, a runtime substitute, or historical runtime reuse. Repository Contracts validates the release metadata, source authority, checkpoint disposition, and implementation review and does not call Run. The acceptance record is [docs/provenance/track12h-implementation-review.md](docs/provenance/track12h-implementation-review.md).

Track 12I compares waiting for exact ONNX Runtime v1.31.1 restoration, qualifying one other official runtime, and reopening candidate discovery. On 2026-12-08 the Principal Systems Architect accepted the decision. The verdict is `WAIT FOR EXACT RUNTIME RESTORATION`. That verdict is the sealed decision-token name `wait-for-exact-runtime-restoration`. `restorationObserved` stays true. `furtherWaitingRequired` stays false. The next step is official source-authority confirmation, not passive waiting. The restored release is `microsoft/onnxruntime` tag `v1.31.1`, release `424667771`, asset `onnxruntime-linux-x64-1.31.1.tgz`, and its official digest matches the sealed archive. The release is not immutable, so the next Session revalidates the release, asset, size, state, and digest before sealing source authority. `selectedReplacementRuntime` stays `not-selected`. `runtimeQualificationAuthorized` stays false. The Track 12H verdict stays `RUNTIME ASSET OFFICIALLY UNAVAILABLE`, and those historical records stay unchanged. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `weightedScore` stays null. `productionReady` stays false. The decision record stays `pending-principal-architect-review`. Repository Contracts validates the landscape, the path decision, and `track12i-implementation-review-validation`, and does not call Run. The acceptance is [docs/provenance/track12i-implementation-review.md](docs/provenance/track12i-implementation-review.md). The session note is [docs/provenance/track12i-runtime-path-decision.md](docs/provenance/track12i-runtime-path-decision.md).

Track 12J revalidated the restored `microsoft/onnxruntime` tag `v1.31.1` through the official release-by-tag JSON endpoint and asset `679207935` through the official asset JSON endpoint. Both returned HTTP 200 JSON. Release `424667771`, the Linux x64 CPU archive name, size 11,413,655, state `uploaded`, draft false, prerelease false, and official digest `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9` match the sealed archive. The exact CPU asset name occurs once. The release is not immutable, and `target_commitish` is `rel-1.31.1`. Neither authorized response contains commit `6af1a932e2286d5c58166085d24c68783033edee`. Source authority stays unsealed. The disposition is `blocked-by-unresolved-authority`. The verdict is `BLOCKED BY UNRESOLVED AUTHORITY`. The deciding gate is `tag-commit-unresolved`. On 2026-12-09 the Principal Systems Architect accepted that blocked result. The evidence records stay `pending-principal-architect-review`. The source-authority digest describes the blocked record and does not seal runtime source authority. `target_commitish` `rel-1.31.1` is not equivalent to immutable commit proof. No identity conflict was observed. No body byte was accepted. Track 12H stays historically correct, Track 12I stays `wait-for-exact-runtime-restoration`, and the Track 12G checkpoint stays non-approvable and non-reusable. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `authorityVersion` stays `not-issued`. `correctedAcquisitionPlanUpdateAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. The review digest is `5bba2ed85d68b9d01c529ba3ecd20edc9e6d7c68c79dee57084c615f52eb18fa`, produced by `review_digest`. Repository Contracts validates the restored metadata, the source-authority record, and `track12j-implementation-review-validation`, and does not call Run. The acceptance is [docs/provenance/track12j-implementation-review.md](docs/provenance/track12j-implementation-review.md). The architecture note is [docs/architecture/restored-runtime-source-authority.md](docs/architecture/restored-runtime-source-authority.md). The session note is [docs/provenance/track12j-runtime-source-confirmation.md](docs/provenance/track12j-runtime-source-confirmation.md).

Track 12K resolved `refs/tags/v1.31.1` through the official Git reference endpoint. The object type is `commit` and the object SHA is `6af1a932e2286d5c58166085d24c68783033edee`, so the tag is lightweight and no tag-object request was required. The commit endpoint confirms that SHA, tree `09cbb8c89aa69e1c8dfbcc1779e36335f9b679fc`, and parent `402979ac1bef89dcd55add41eaa7277c407599eb`. In the same evidence set, release `424667771` and asset `679207935` again match the sealed archive name, size 11,413,655, state `uploaded`, draft false, prerelease false, and official digest `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`. The exact CPU asset occurs once. `target_commitish` remains `rel-1.31.1` and is not tag authority. The disposition is `runtime-source-authority-sealed`. The verdict is `RUNTIME SOURCE AUTHORITY SEALED`. `authorityVersion` is `sealed-runtime-source-authority-1.0.0`. `runtimeSourceAuthoritySealed` is true. On 2026-12-10 the Principal Systems Architect accepted that sealed result. The evidence records stay `pending-principal-architect-review`. No body byte was accepted. Track 12H, Track 12I, and Track 12J stay unchanged, and the Track 12G checkpoint stays non-approvable and non-reusable. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `correctedAcquisitionPlanUpdateAuthorized` stays false. `runtimeQualificationAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. The review digest is `8a484db094756f895c740f4617347eb33eaafe194493b20b6cf9e1932c3af40d`, produced by `review_digest`. Repository Contracts validates `git-tag-target-evidence-validation`, `sealed-runtime-source-authority-validation`, and `track12k-implementation-review-validation`, and does not call Run. The acceptance is [docs/provenance/track12k-implementation-review.md](docs/provenance/track12k-implementation-review.md). The architecture note is [docs/architecture/github-tag-target-authority.md](docs/architecture/github-tag-target-authority.md). The session note is [docs/provenance/track12k-tag-target-authority.md](docs/provenance/track12k-tag-target-authority.md).

Track 12L binds that sealed runtime source into one replacement acquisition plan. The plan digest is `a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e`. The canonical preflight identity digest is `b59e1acea23fef632a873ad9bfc5e878830c8da9cc175865acbd6f8504e6835b`. Repository Contracts validates those two records and does not run the host preflight. The host preflight on 2026-12-11 passed with zero binary body bytes and did not create a root. Later the same day, one approved attempt transferred the runtime archive and stopped with verdict `RUNTIME ACQUISITION FAILED` and failure code `provider-unresolved` before any candidate byte. The attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` is consumed and is not resumable. The runtime archive and library SHA-256 values matched, and an independent read matched the sealed dependency closure. The executor stopped because OrtApi has no member `SessionOptionsAppendExecutionProvider_CPU`. The library exports `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`. That symbol does not prove a safe invocation, and the absent member does not classify `CPUExecutionProvider` as unavailable. On 2026-12-11 the Principal Systems Architect accepted that failure. The review digest is `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`. The committed plan field `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. `candidateExecuted` stays false. Repository Contracts validates `track12l-implementation-review-validation` and does not call Run. The architecture note is [docs/architecture/restored-source-controlled-acquisition.md](docs/architecture/restored-source-controlled-acquisition.md). The session evidence is [docs/provenance/track12l-acquisition-evidence.md](docs/provenance/track12l-acquisition-evidence.md). The acceptance is [docs/provenance/track12l-implementation-review.md](docs/provenance/track12l-implementation-review.md). The live record is [docs/execution-records/intelligence-track-12l.md](docs/execution-records/intelligence-track-12l.md).

Track 12M corrects the reusable CPU provider binding for that pinned runtime. On 2026-12-12 the Principal Systems Architect accepted the correction. The verdict is `CPU PROVIDER ABI CONTRACT CORRECTED`. The disposition is `cpu-provider-abi-contract-corrected`. The mechanism is `global-c-export`. Registration is the exported C function `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`, declared by archive member `include/cpu_provider_factory.h`. It is not an `OrtApi` slot. The contract digest is `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`. The review digest is `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`, produced by `review_digest`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. Repository Contracts validates `cpu-provider-abi-validation` and `track12m-implementation-review-validation` and does not call Run. The acceptance does not authorize payload transfer, an attempt, operator approval, a library load, session creation, or production use. `providerBindingDynamicallyVerified` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. The contract is [docs/architecture/cpu-provider-abi-contract.md](docs/architecture/cpu-provider-abi-contract.md). The acceptance is [docs/provenance/track12m-implementation-review.md](docs/provenance/track12m-implementation-review.md). The session record is [docs/execution-records/intelligence-track-12m.md](docs/execution-records/intelligence-track-12m.md).

Track 12N binds that corrected CPU ABI and the sealed ONNX Runtime v1.31.1 source into one fresh acquisition plan. The plan digest is `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`. The canonical preflight identity digest is `e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500`. The ABI contract digest remains `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`. Registration stays the global C export `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`. Dynamic provider binding stays unverified. The Track 12L attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` stays consumed. `operatorApproval` stays `not-issued`. `attemptId` on the committed plan stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. On 2026-12-18 the Principal Systems Architect accepted the acquisition failure. The verdict is `CANDIDATE ACQUISITION FAILED`. The disposition stays `candidate-acquisition-failed`. The failure code is `inventory-mismatch`. Attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` is consumed in state `transfer-rejected` and is not resumable. The runtime archive, runtime library, dependency closure, and all eight candidate sizes and SHA-256 identities matched. The executor rejected a sorted directory walk compared with the plan's original file order. That is an inventory-ordering defect. The inventory verification gate stays failed. Graph inspection, session creation, Run, seals, and promotion did not occur. The review digest is `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`, produced by `review_digest`. `operatorApproval` on the committed plan stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. Repository Contracts validates the plan, the canonical preflight, and `track12n-implementation-review-validation`, and does not call Run. `corrected-abi-host-preflight` and `corrected-abi-acquire` are manual commands and are not Repository Contracts steps. The architecture note is [docs/architecture/corrected-abi-controlled-acquisition.md](docs/architecture/corrected-abi-controlled-acquisition.md). The procedure is [docs/operations/track12n-controlled-acquisition.md](docs/operations/track12n-controlled-acquisition.md). The acceptance is [docs/provenance/track12n-implementation-review.md](docs/provenance/track12n-implementation-review.md). The session record is [docs/execution-records/intelligence-track-12n.md](docs/execution-records/intelligence-track-12n.md).

Track 12O corrects the reusable candidate inventory verifier so directory enumeration order cannot reject a closed path set. On 2026-12-18 the Principal Systems Architect accepted the correction. The verdict is `INVENTORY CANONICALIZATION CONTRACT CORRECTED`. The disposition is `inventory-canonicalization-contract-corrected`. The contract is `candidate-inventory-canonicalization-1.0.0`. The contract digest is `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`. The review digest is `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`, produced by `review_digest`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. The Track 12N attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` stays consumed, and its inventory gate stays failed. The Track 12N review digest stays `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`. `newAcquisitionPlanCreated` stays false. `newAttemptIssued` stays false. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `providerBindingDynamicallyVerified` stays false. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. Repository Contracts validates `candidate-inventory-canonicalization-validation` and `track12o-implementation-review-validation` and does not call Run. The acceptance does not authorize a fresh plan, operator approval, payload transfer, graph inspection, a session, Run, a verification seal, or promotion. The contract is [docs/architecture/candidate-inventory-canonicalization.md](docs/architecture/candidate-inventory-canonicalization.md). The procedure is [docs/operations/track12o-inventory-canonicalization.md](docs/operations/track12o-inventory-canonicalization.md). The acceptance is [docs/provenance/track12o-implementation-review.md](docs/provenance/track12o-implementation-review.md). The specification is [docs/specs/intelligence-track-12o.md](docs/specs/intelligence-track-12o.md). The session record is [docs/execution-records/intelligence-track-12o.md](docs/execution-records/intelligence-track-12o.md).

Track 12P-0 consolidates acquisition into one candidate-parameterized executor and rehearses that entrypoint with synthetic fixtures. On 2026-12-19 the Principal Systems Architect accepted the synthetic executor and failure-journaling implementation. The verdict is `ACQUISITION EXECUTOR REHEARSED AND HARDENED`. The disposition is `acquisition-executor-rehearsed-and-hardened`. The contract digest is `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`. The review digest is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, produced by `review_digest`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. `syntheticEndToEndPassed` is true. `graphPolicyResolved` stays false. Live execution stays blocked. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. Repository Contracts validates `acquisition-executor-rehearsal-validation` and does not call Run. The architecture note is [docs/architecture/acquisition-executor-rehearsal.md](docs/architecture/acquisition-executor-rehearsal.md). The procedure is [docs/operations/track12p0-acquisition-rehearsal.md](docs/operations/track12p0-acquisition-rehearsal.md). The acceptance is [docs/provenance/track12p0-implementation-review.md](docs/provenance/track12p0-implementation-review.md). The specification is [docs/specs/intelligence-track-12p0.md](docs/specs/intelligence-track-12p0.md). The session record is [docs/execution-records/intelligence-track-12p0.md](docs/execution-records/intelligence-track-12p0.md).

Track 12P-1 defines four independent live-acquisition readiness gates. On 2026-12-19 the Principal Systems Architect accepted the readiness-gate implementation and its accurate blocked disposition. The verdict is `LIVE ACQUISITION READINESS BLOCKED`. The disposition is `live-acquisition-readiness-blocked`. The readiness digest is `85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9`. Gate A is `blocked` because an isolated operator signer is not demonstrated. Gate B is `pending-post-merge`. Gate C is `awaiting-operator-evidence`. Gate D is `passed` as a prospective closed tuple while the actual SmolLM3 graph stays unobserved. The review digest is `55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf`, produced by `review_digest`. The sealed readiness field `reviewStatus` stays `pending-principal-architect-review`. `liveExecutionAuthorized` stays false. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. Repository Contracts validates the five readiness commands and `track12p1-implementation-review-validation` and does not call Run. Live acquisition authority remains withheld. The architecture note is [docs/architecture/live-acquisition-readiness.md](docs/architecture/live-acquisition-readiness.md). The procedure is [docs/operations/track12p1-live-readiness-gate.md](docs/operations/track12p1-live-readiness-gate.md). The acceptance is [docs/provenance/track12p1-implementation-review.md](docs/provenance/track12p1-implementation-review.md). The specification is [docs/specs/intelligence-track-12p1.md](docs/specs/intelligence-track-12p1.md). The session record is [docs/execution-records/intelligence-track-12p1.md](docs/execution-records/intelligence-track-12p1.md).

Track 12P-2 classifies the remaining operator-controlled acquisition prerequisites. On 2026-12-22 the Principal Systems Architect accepted the readiness implementation and its accurate blocked disposition. The verdict is `OPERATOR READINESS BLOCKED`. The disposition is `operator-readiness-blocked`. The readiness digest is `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a`. Gate A is `blocked` because an isolated operator signer is not demonstrated. The development user `rudzy123` belongs to `sudo`, `docker`, and `lxd`, and a separate Unix signing account alone is insufficient. Gate B is `pending-future-executor-sha`. Gate C is `awaiting-operator-action`. Gate D is `passed` as a prospective closed tuple while the actual SmolLM3 graph stays unobserved. The review digest is `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`, produced by `review_digest`. The sealed readiness field `reviewStatus` stays `pending-principal-architect-review`. `liveExecutionAuthorized` stays false. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. Repository Contracts validates the five Track 12P-2 readiness commands and `track12p2-implementation-review-validation` and does not call Run. Live acquisition authority remains withheld. The architecture note is [docs/architecture/operator-acquisition-readiness.md](docs/architecture/operator-acquisition-readiness.md). The procedure is [docs/operations/track12p2-operator-readiness.md](docs/operations/track12p2-operator-readiness.md). The session note is [docs/provenance/track12p2-operator-readiness.md](docs/provenance/track12p2-operator-readiness.md). The acceptance is [docs/provenance/track12p2-implementation-review.md](docs/provenance/track12p2-implementation-review.md). The specification is [docs/specs/intelligence-track-12p2.md](docs/specs/intelligence-track-12p2.md). The session record is [docs/execution-records/intelligence-track-12p2.md](docs/execution-records/intelligence-track-12p2.md).

- [docs/architecture/candidate-landscape-refresh.md](docs/architecture/candidate-landscape-refresh.md)
- [docs/architecture/candidate-pre-screen.md](docs/architecture/candidate-pre-screen.md)
- [docs/architecture/direct-onnx-selection.md](docs/architecture/direct-onnx-selection.md)
- [docs/architecture/track8-acquisition-boundary.md](docs/architecture/track8-acquisition-boundary.md)
- [docs/provenance/track7-candidate-evidence.md](docs/provenance/track7-candidate-evidence.md)
- [docs/provenance/track7-implementation-review.md](docs/provenance/track7-implementation-review.md)
- [docs/provenance/track7-source-register.md](docs/provenance/track7-source-register.md)
- [docs/architecture/artifact-budget-model.md](docs/architecture/artifact-budget-model.md)
- [docs/architecture/atomic-artifact-promotion.md](docs/architecture/atomic-artifact-promotion.md)
- [docs/architecture/artifact-cache-recovery.md](docs/architecture/artifact-cache-recovery.md)
- [docs/architecture/track8a-storage-readiness.md](docs/architecture/track8a-storage-readiness.md)
- [docs/provenance/track7a-storage-analysis.md](docs/provenance/track7a-storage-analysis.md)
- [docs/provenance/track7a-implementation-review.md](docs/provenance/track7a-implementation-review.md)
- [docs/architecture/candidate-memory-budget.md](docs/architecture/candidate-memory-budget.md)
- [docs/architecture/explanation-suitability-contract.md](docs/architecture/explanation-suitability-contract.md)
- [docs/architecture/empirical-measurement-boundary.md](docs/architecture/empirical-measurement-boundary.md)
- [docs/architecture/track8b-measurement-readiness.md](docs/architecture/track8b-measurement-readiness.md)
- [docs/provenance/finalist-memory-evidence.md](docs/provenance/finalist-memory-evidence.md)
- [docs/provenance/finalist-suitability-evidence.md](docs/provenance/finalist-suitability-evidence.md)
- [docs/provenance/track7b-implementation-review.md](docs/provenance/track7b-implementation-review.md)

- [docs/architecture/real-candidate-boundary.md](docs/architecture/real-candidate-boundary.md)
- [docs/architecture/external-artifact-cache.md](docs/architecture/external-artifact-cache.md)
- [docs/architecture/model-artifact-verification.md](docs/architecture/model-artifact-verification.md)
- [docs/architecture/runtime-selection.md](docs/architecture/runtime-selection.md)
- [docs/provenance/candidate-evidence-closure.md](docs/provenance/candidate-evidence-closure.md)
- [docs/architecture/track6-acquisition-boundary.md](docs/architecture/track6-acquisition-boundary.md)
