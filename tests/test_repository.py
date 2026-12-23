"""Repository rules, relative links, and the command line."""

from __future__ import annotations

import json
import re
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import pytest

from patchpilot_intelligence_evals.candidate_manifest import load_manifest
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.provenance import PROVENANCE_SENTENCE
from patchpilot_intelligence_evals.schemas import (
    CANDIDATE_SCHEMA_NAMES,
    SCHEMA_NAMES,
    TRACK6A_SCHEMA_NAMES,
    TRACK6B_SCHEMA_NAMES,
    TRACK6C_SCHEMA_NAMES,
    TRACK7_SCHEMA_NAMES,
    TRACK7A_SCHEMA_NAMES,
    TRACK7B_SCHEMA_NAMES,
    TRACK8A_SCHEMA_NAMES,
    load_schema,
    repo_root,
    validate,
)

_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
_FORBIDDEN = (
    "torch",
    "tensorflow",
    "jax",
    "transformers",
    "huggingface",
    "jinja2",
    "sentence-transformers",
    "langchain",
    "llama-index",
    "chromadb",
    "openai",
    "anthropic",
)
_DOCUMENTS = (
    "README.md",
    "CONTRIBUTING.md",
    "AGENTS.md",
    "SECURITY.md",
    "NOTICE",
    "docs/architecture/evaluation-boundary.md",
    "docs/architecture/corpus-policy.md",
    "docs/architecture/metric-definitions.md",
    "docs/architecture/promotion-gates.md",
    "docs/architecture/candidate-protocol.md",
    "docs/architecture/subprocess-isolation.md",
    "docs/architecture/calibration-protocol.md",
    "docs/architecture/result-retention.md",
    "docs/architecture/real-candidate-selection.md",
    "docs/architecture/real-candidate-acquisition.md",
    "docs/architecture/real-candidate-isolation.md",
    "docs/architecture/real-candidate-evaluation-plan.md",
    "docs/architecture/real-candidate-boundary.md",
    "docs/architecture/external-artifact-cache.md",
    "docs/architecture/model-artifact-verification.md",
    "docs/architecture/runtime-selection.md",
    "docs/architecture/track6-acquisition-boundary.md",
    "docs/architecture/linux-isolation-capabilities.md",
    "docs/architecture/hardened-execution.md",
    "docs/architecture/runtime-authorization.md",
    "docs/architecture/track6b-acquisition-prerequisites.md",
    "docs/architecture/external-runtime-staging.md",
    "docs/architecture/runtime-adapter-contract.md",
    "docs/architecture/candidate-format-resolution.md",
    "docs/architecture/onnx-conversion-boundary.md",
    "docs/architecture/track6c-readiness.md",
    "docs/architecture/candidate-eligibility-closure.md",
    "docs/architecture/tokenizer-eligibility.md",
    "docs/architecture/direct-onnx-eligibility.md",
    "docs/architecture/track6d-acquisition-readiness.md",
    "docs/architecture/candidate-landscape-refresh.md",
    "docs/architecture/candidate-pre-screen.md",
    "docs/architecture/direct-onnx-selection.md",
    "docs/architecture/track8-acquisition-boundary.md",
    "docs/architecture/artifact-budget-model.md",
    "docs/architecture/atomic-artifact-promotion.md",
    "docs/architecture/artifact-cache-recovery.md",
    "docs/architecture/track8a-storage-readiness.md",
    "docs/architecture/protected-repository-validation.md",
    "docs/security/github-actions-supply-chain.md",
    "docs/operations/required-checks.md",
    "docs/operations/main-ruleset-procedure.md",
    "docs/provenance/github-action-pins.md",
    "docs/provenance/initial-corpus-provenance.md",
    "docs/provenance/runtime-evidence.md",
    "docs/provenance/candidate-fixtures.md",
    "docs/provenance/candidate-shortlist.md",
    "docs/provenance/selected-candidate-authorization.md",
    "docs/provenance/candidate-evidence-closure.md",
    "docs/provenance/track5-implementation-review.md",
    "docs/provenance/track6a-implementation-review.md",
    "docs/provenance/runtime-staging-provenance.md",
    "docs/provenance/conversion-toolchain-evidence.md",
    "docs/provenance/candidate-license-closure.md",
    "docs/provenance/direct-onnx-evidence.md",
    "docs/provenance/track7-candidate-evidence.md",
    "docs/provenance/track7-implementation-review.md",
    "docs/provenance/track7-source-register.md",
    "docs/provenance/track7a-storage-analysis.md",
    "docs/provenance/track7a-implementation-review.md",
    "docs/architecture/candidate-memory-budget.md",
    "docs/architecture/explanation-suitability-contract.md",
    "docs/architecture/empirical-measurement-boundary.md",
    "docs/architecture/track8b-measurement-readiness.md",
    "docs/provenance/finalist-memory-evidence.md",
    "docs/provenance/finalist-suitability-evidence.md",
    "docs/provenance/track7b-implementation-review.md",
    "docs/architecture/controlled-artifact-acquisition.md",
    "docs/architecture/external-runtime-installation.md",
    "docs/architecture/hardened-offline-load-proof.md",
    "docs/architecture/track8b-measurement-prerequisites.md",
    "docs/operations/runtime-acquisition-runbook.md",
    "docs/operations/candidate-acquisition-runbook.md",
    "docs/operations/acquisition-recovery.md",
    "docs/operations/artifact-cleanup.md",
    "docs/provenance/track8a-acquisition-evidence.md",
    "docs/provenance/track8a-implementation-review.md",
    "docs/architecture/controlled-candidate-measurement.md",
    "docs/architecture/fp32-memory-measurement.md",
    "docs/architecture/behavioral-evaluation-execution.md",
    "docs/architecture/track9-promotion-boundary.md",
    "docs/operations/measurement-runbook.md",
    "docs/operations/measurement-recovery.md",
    "docs/operations/measurement-cleanup.md",
    "docs/provenance/track8b-measurement-evidence.md",
    "docs/provenance/track8b-stopped-attempt.md",
    "docs/provenance/track8b-implementation-review.md",
    "docs/architecture/template-compatibility.md",
    "docs/architecture/corrected-controlled-measurement.md",
    "docs/operations/corrected-measurement-runbook.md",
    "docs/operations/corrected-measurement-recovery.md",
    "docs/provenance/track8b-r1-measurement-evidence.md",
    "docs/architecture/evaluation-evidence-review.md",
    "docs/architecture/corpus-continuation-boundary.md",
    "docs/architecture/candidate-disposition-authority.md",
    "docs/provenance/track9-evidence-review.md",
    "docs/provenance/track9-implementation-review.md",
    "docs/operations/corpus-only-continuation-prerequisites.md",
    "docs/architecture/attributed-schema-failure-review.md",
    "docs/architecture/six-run-diagnostic-boundary.md",
    "docs/architecture/candidate-investment-proportionality.md",
    "docs/operations/future-schema-diagnostic-prerequisites.md",
    "docs/provenance/track10-candidate-disposition-review.md",
    "docs/provenance/track10-implementation-review.md",
    "docs/architecture/six-run-schema-diagnostic.md",
    "docs/architecture/diagnostic-case-selection.md",
    "docs/architecture/systematic-schema-failure.md",
    "docs/operations/schema-diagnostic-runbook.md",
    "docs/operations/schema-diagnostic-recovery.md",
    "docs/operations/schema-diagnostic-retention.md",
    "docs/provenance/track10a-schema-diagnostic-evidence.md",
    "docs/provenance/track10a-implementation-review.md",
    "docs/architecture/mandatory-suitability-failure.md",
    "docs/architecture/candidate-rejection-authority.md",
    "docs/architecture/candidate-lifecycle-closure.md",
    "docs/architecture/evaluation-infrastructure-reuse.md",
    "docs/architecture/future-candidate-roadmap.md",
    "docs/operations/rejected-candidate-retention.md",
    "docs/operations/future-artifact-cleanup-prerequisites.md",
    "docs/provenance/track11-candidate-disposition.md",
    "docs/provenance/track11-implementation-review.md",
    "docs/architecture/mandatory-response-contract-compatibility.md",
    "docs/architecture/prospective-candidate-governance.md",
    "docs/architecture/protocol-change-identity.md",
    "docs/governance/future-candidate-eligibility.md",
    "docs/governance/historical-non-retroactivity.md",
    "docs/operations/future-schema-screen-prerequisites.md",
    "docs/provenance/track11a-governance-clarification.md",
    "docs/provenance/track11a-implementation-review.md",
    "docs/architecture/governed-candidate-discovery.md",
    "docs/architecture/structured-output-evidence-authority.md",
    "docs/architecture/candidate-resource-estimation.md",
    "docs/discovery/track12-source-register.md",
    "docs/discovery/track12-candidate-landscape.md",
    "docs/discovery/track12-exclusions.md",
    "docs/discovery/track12-finalist-recommendation.md",
    "docs/operations/future-acquisition-review-prerequisites.md",
    "docs/provenance/track12-candidate-discovery.md",
    "docs/provenance/track12-implementation-review.md",
    "docs/architecture/pinned-artifact-acquisition-readiness.md",
    "docs/architecture/zero-payload-delivery-discovery.md",
    "docs/architecture/acquisition-resource-risk.md",
    "docs/discovery/track12a-pinned-inventory.md",
    "docs/discovery/track12a-license-review.md",
    "docs/discovery/track12a-runtime-compatibility.md",
    "docs/discovery/track12a-resource-analysis.md",
    "docs/operations/future-smollm3-acquisition-prerequisites.md",
    "docs/provenance/track12a-acquisition-review.md",
    "docs/provenance/track12a-implementation-review.md",
    "docs/architecture/pinned-template-authority.md",
    "docs/architecture/deterministic-template-rendering.md",
    "docs/architecture/template-clock-policy.md",
    "docs/architecture/tokenizer-special-token-authority.md",
    "docs/discovery/track12b-template-comparison.md",
    "docs/discovery/track12b-rendering-fixtures.md",
    "docs/discovery/track12b-pad-token-review.md",
    "docs/discovery/track12b-readiness-decision.md",
    "docs/operations/future-template-bound-acquisition-prerequisites.md",
    "docs/provenance/track12b-template-authority-resolution.md",
    "docs/provenance/track12b-implementation-review.md",
    "docs/architecture/patchpilot-rendering-protocol.md",
    "docs/architecture/fixed-render-clock.md",
    "docs/architecture/smollm3-reasoning-and-padding-boundary.md",
    "docs/governance/candidate-rendering-protocol-overrides.md",
    "docs/operations/future-rendering-protocol-acquisition-prerequisites.md",
    "docs/provenance/track12c-rendering-protocol-review.md",
    "docs/provenance/track12c-implementation-review.md",
    "docs/architecture/smollm3-controlled-acquisition.md",
    "docs/architecture/quarantine-verification-and-sealing.md",
    "docs/architecture/no-run-graph-and-load-proof.md",
    "docs/operations/smollm3-acquisition-runbook.md",
    "docs/operations/acquisition-crash-recovery.md",
    "docs/operations/acquisition-attempt-cleanup.md",
    "docs/provenance/track12d-acquisition-plan.md",
    "docs/provenance/track12d-implementation-review.md",
    "docs/architecture/operator-controlled-candidate-acquisition.md",
    "docs/operations/smollm3-controlled-acquisition.md",
    "docs/operations/track12e-failure-recovery.md",
    "docs/provenance/track12e-acquisition-evidence.md",
    "docs/provenance/track12e-implementation-review.md",
    "docs/architecture/artifact-route-classes.md",
    "docs/architecture/historical-artifact-integrity.md",
    "docs/operations/smollm3-corrected-acquisition-plan.md",
    "docs/provenance/track12f-corrected-plan.md",
    "docs/provenance/track12f-implementation-review.md",
    "docs/architecture/corrected-operator-controlled-acquisition.md",
    "docs/operations/smollm3-track12g-acquisition.md",
    "docs/operations/track12g-failure-recovery.md",
    "docs/provenance/track12g-acquisition-evidence.md",
    "docs/provenance/track12g-implementation-review.md",
    "docs/architecture/github-release-asset-authority.md",
    "docs/operations/onnxruntime-source-preflight.md",
    "docs/provenance/track12h-runtime-source-authority.md",
    "docs/provenance/track12h-implementation-review.md",
    "docs/architecture/smollm3-runtime-path-decision.md",
    "docs/provenance/track12i-runtime-path-decision.md",
    "docs/provenance/track12i-implementation-review.md",
    "docs/execution-records/intelligence-track-12i.md",
    "docs/architecture/restored-runtime-source-authority.md",
    "docs/provenance/track12j-runtime-source-confirmation.md",
    "docs/provenance/track12j-implementation-review.md",
    "docs/execution-records/intelligence-track-12j.md",
    "docs/architecture/github-tag-target-authority.md",
    "docs/provenance/track12k-tag-target-authority.md",
    "docs/provenance/track12k-implementation-review.md",
    "docs/execution-records/intelligence-track-12k.md",
    "docs/specs/intelligence-track-12l.md",
    "docs/execution-records/intelligence-track-12l.md",
    "docs/architecture/restored-source-controlled-acquisition.md",
    "docs/operations/track12l-controlled-acquisition.md",
    "docs/operations/track12l-failure-recovery.md",
    "docs/provenance/track12l-acquisition-evidence.md",
    "docs/specs/intelligence-track-12m.md",
    "docs/execution-records/intelligence-track-12m.md",
    "docs/architecture/cpu-provider-abi-contract.md",
    "docs/provenance/track12m-implementation-review.md",
    "docs/specs/intelligence-track-12n.md",
    "docs/execution-records/intelligence-track-12n.md",
    "docs/architecture/corrected-abi-controlled-acquisition.md",
    "docs/operations/track12n-controlled-acquisition.md",
    "docs/provenance/track12n-implementation-review.md",
    "docs/specs/intelligence-track-12o.md",
    "docs/execution-records/intelligence-track-12o.md",
    "docs/architecture/candidate-inventory-canonicalization.md",
    "docs/operations/track12o-inventory-canonicalization.md",
    "docs/provenance/track12o-implementation-review.md",
    "docs/specs/intelligence-track-12p0.md",
    "docs/execution-records/intelligence-track-12p0.md",
    "docs/architecture/acquisition-executor-rehearsal.md",
    "docs/architecture/proposed-graph-operator-allowlist.md",
    "docs/architecture/durable-acquisition-root-and-approval.md",
    "docs/operations/track12p0-acquisition-rehearsal.md",
    "docs/provenance/track12p0-acquisition-rehearsal.md",
    "docs/provenance/track12p0-implementation-review.md",
    "docs/specs/intelligence-track-12p1.md",
    "docs/execution-records/intelligence-track-12p1.md",
    "docs/architecture/independent-operator-approval.md",
    "docs/architecture/executor-sha-attestation.md",
    "docs/architecture/durable-external-storage-readiness.md",
    "docs/architecture/closed-graph-operator-policy.md",
    "docs/architecture/live-acquisition-readiness.md",
    "docs/operations/track12p1-live-readiness-gate.md",
    "docs/provenance/track12p1-live-readiness-gate.md",
    "docs/provenance/track12p1-implementation-review.md",
    "docs/specs/intelligence-track-12p2.md",
    "docs/execution-records/intelligence-track-12p2.md",
    "docs/architecture/operator-signing-boundary.md",
    "docs/architecture/github-executor-authority.md",
    "docs/architecture/durable-storage-proposal.md",
    "docs/architecture/graph-policy-continuity.md",
    "docs/architecture/operator-acquisition-readiness.md",
    "docs/operations/track12p2-operator-readiness.md",
    "docs/provenance/track12p2-operator-readiness.md",
    "docs/provenance/track12p2-implementation-review.md",
)


def test_license_and_provenance_text() -> None:
    license_text = (repo_root() / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in license_text
    assert "Version 2.0, January 2004" in license_text
    provenance = (repo_root() / "docs/provenance/initial-corpus-provenance.md").read_text(
        encoding="utf-8"
    )
    assert PROVENANCE_SENTENCE in provenance


def test_relative_links_resolve() -> None:
    root = repo_root()
    for relative in _DOCUMENTS:
        document = root / relative
        text = document.read_text(encoding="utf-8")
        for match in _LINK.findall(text):
            assert not match.startswith(("http://", "https://"))
            target = (document.parent / match).resolve()
            assert target.is_file()
            target.relative_to(root)


def test_dependencies_exclude_model_stacks() -> None:
    text = (repo_root() / "pyproject.toml").read_text(encoding="utf-8").lower()
    for name in _FORBIDDEN:
        assert name not in text
    assert "jsonschema" in text


def test_validation_workflow_is_pinned_and_has_no_secrets() -> None:
    text = (repo_root() / ".github/workflows/validate.yml").read_text(encoding="utf-8")
    assert "permissions:\n  contents: read\n" in text
    assert 'python-version: "3.12"' in text
    assert 'version: "0.13.0"' in text
    assert "enable-cache: false" in text
    assert "persist-credentials: false" in text
    assert 'github-token: ""' in text
    assert "secrets." not in text
    assert "github.token" not in text
    for command in (
        "uv sync --frozen",
        "uv run ruff format --check .",
        "uv run ruff check .",
        "uv run mypy src tests",
        "uv run pytest",
        "uv run patchpilot-evals corpus-validation",
        "uv run patchpilot-evals baseline-evaluation",
        "uv run patchpilot-evals candidate-manifest-validation --manifest",
        "uv run patchpilot-evals candidate-evaluation --manifest",
        "uv run patchpilot-evals candidate-execution --manifest",
        "uv run patchpilot-evals result-validation --result",
        "uv run patchpilot-evals comparison-validation --result",
        "uv run patchpilot-evals calibration-validation --result",
        "uv run patchpilot-evals calibration --output-dir",
        "uv run patchpilot-evals real-candidate-manifest-validation --manifest",
        "uv run patchpilot-evals artifact-cache-policy-validation",
        "uv run patchpilot-evals artifact-verification-validation --manifest",
        "uv run patchpilot-evals runtime-assessment-validation",
        "uv run patchpilot-evals runtime-authorization-validation",
        "uv run patchpilot-evals isolation-profile-validation",
        "uv run patchpilot-evals evidence-closure-validation",
        "uv run patchpilot-evals track6-authorization-validation",
        "uv run patchpilot-evals track5-review-validation",
        "uv run patchpilot-evals sandbox-capability-validation",
        "uv run patchpilot-evals hardened-execution-profile-validation",
        "uv run patchpilot-evals execution-attestation-validation",
        "uv run patchpilot-evals runtime-security-assessment-validation",
        "uv run patchpilot-evals runtime-authorization-v2-validation",
        "uv run patchpilot-evals track6b-readiness-validation",
        "uv run patchpilot-evals track6a-review-validation",
        "uv run patchpilot-evals external-runtime-cache-policy-validation",
        "uv run patchpilot-evals runtime-artifact-verification-validation --manifest",
        "uv run patchpilot-evals runtime-adapter-contract-validation",
        "uv run patchpilot-evals candidate-format-resolution-validation",
        "uv run patchpilot-evals onnx-conversion-plan-validation",
        "uv run patchpilot-evals track6c-readiness-validation",
        "uv run patchpilot-evals candidate-eligibility-validation",
        "uv run patchpilot-evals tokenizer-eligibility-validation",
        "uv run patchpilot-evals direct-onnx-evidence-validation",
        "uv run patchpilot-evals artifact-budget-validation",
        "uv run patchpilot-evals bounded-subprocess-compatibility-validation",
        "uv run patchpilot-evals track6d-readiness-validation",
        "uv run patchpilot-evals candidate-discovery-validation",
        "uv run patchpilot-evals finalist-eligibility-validation",
        "uv run patchpilot-evals finalist-tokenizer-validation",
        "uv run patchpilot-evals finalist-direct-onnx-validation",
        "uv run patchpilot-evals finalist-artifact-budget-validation",
        "uv run patchpilot-evals finalist-explanation-suitability-validation",
        "uv run patchpilot-evals track7-selection-validation",
        "uv run patchpilot-evals track8-acquisition-authorization-validation",
        "uv run patchpilot-evals track7-review-validation",
        "uv run patchpilot-evals artifact-storage-policy-validation",
        "uv run patchpilot-evals artifact-verification-seal-validation",
        "uv run patchpilot-evals artifact-promotion-attempt-validation",
        "uv run patchpilot-evals artifact-promotion-receipt-validation",
        "uv run patchpilot-evals artifact-recovery-decision-validation",
        "uv run patchpilot-evals artifact-budget-recalculation-validation",
        "uv run patchpilot-evals track8a-storage-readiness-validation",
        "uv run patchpilot-evals track7a-review-validation",
        "uv run patchpilot-evals storage-safety-synthetic-check",
        "uv run patchpilot-evals candidate-memory-model-validation",
        "uv run patchpilot-evals candidate-memory-evidence-validation",
        "uv run patchpilot-evals candidate-memory-budget-validation",
        "uv run patchpilot-evals explanation-suitability-contract-validation",
        "uv run patchpilot-evals explanation-suitability-evidence-validation",
        "uv run patchpilot-evals controlled-measurement-authorization-validation",
        "uv run patchpilot-evals track8b-readiness-validation",
        "uv run patchpilot-evals track7b-review-validation",
        "uv run patchpilot-evals acquisition-plan-validation",
        "uv run patchpilot-evals acquisition-allowlist-validation",
        "uv run patchpilot-evals acquired-runtime-manifest-validation",
        "uv run patchpilot-evals acquired-candidate-manifest-validation",
        "uv run patchpilot-evals local-artifact-digests-validation",
        "uv run patchpilot-evals hardened-load-attestation-validation",
        "uv run patchpilot-evals acquisition-closeout-validation",
        "uv run patchpilot-evals track8a-acquisition-evidence-validation",
        "uv run patchpilot-evals track8a-review-validation",
        "uv run patchpilot-evals track8b-measurement-prerequisites-validation",
        "uv run patchpilot-evals measurement-plan-validation",
        "uv run patchpilot-evals measurement-operator-approval-validation",
        "uv run patchpilot-evals smoke-execution-validation",
        "uv run patchpilot-evals context-memory-measurement-validation",
        "uv run patchpilot-evals candidate-behavioral-run-validation",
        "uv run patchpilot-evals candidate-behavioral-summary-validation",
        "uv run patchpilot-evals measurement-closeout-validation",
        "uv run patchpilot-evals track8b-preflight-validation",
        "uv run patchpilot-evals track8b-stopped-attempt-validation",
        "uv run patchpilot-evals track8b-plan-disposition-validation",
        "uv run patchpilot-evals track8b-template-compatibility-defect-validation",
        "uv run patchpilot-evals track8b-review-validation",
        "uv run patchpilot-evals track9-readiness-validation",
        "uv run patchpilot-evals measurement-retry-plan-validation",
        "uv run patchpilot-evals measurement-retry-approval-validation",
        "uv run patchpilot-evals measurement-retry-preflight-validation",
        "uv run patchpilot-evals template-compatibility-result-validation",
        "uv run patchpilot-evals retry-smoke-execution-validation",
        "uv run patchpilot-evals retry-context-memory-validation",
        "uv run patchpilot-evals retry-behavioral-run-validation",
        "uv run patchpilot-evals retry-closeout-validation",
        "uv run patchpilot-evals retry-track9-readiness-validation",
        "uv run patchpilot-evals track8b-r1-stopped-attempt-validation",
        "uv run patchpilot-evals track8b-r1-dependency-mount-defect-validation",
        "uv run patchpilot-evals track8b-r1-memory-conclusion-defect-validation",
        "uv run patchpilot-evals track8b-r1-corrected-closeout-validation",
        "uv run patchpilot-evals track8b-r1-plan-disposition-validation",
        "uv run patchpilot-evals track8b-r1-stopped-track9-validation",
        "uv run patchpilot-evals track8b-r1-review-validation",
        "uv run patchpilot-evals inference-retry-plan-validation",
        "uv run patchpilot-evals inference-retry-approval-validation",
        "uv run patchpilot-evals inference-retry-preflight-validation",
        "uv run patchpilot-evals dynamic-link-precheck-validation",
        "uv run patchpilot-evals inference-retry-smoke-validation",
        "uv run patchpilot-evals inference-retry-context-memory-validation",
        "uv run patchpilot-evals inference-retry-behavioral-run-validation",
        "uv run patchpilot-evals inference-retry-closeout-validation",
        "uv run patchpilot-evals inference-retry-track9-readiness-validation",
        "uv run patchpilot-evals track8b-r2-stopped-attempt-validation",
        "uv run patchpilot-evals track8b-r2-cgroup-sampling-defect-validation",
        "uv run patchpilot-evals track8b-r2-schema-forensics-validation",
        "uv run patchpilot-evals track8b-r2-behavioral-interpretation-validation",
        "uv run patchpilot-evals track8b-r2-memory-conclusion-validation",
        "uv run patchpilot-evals track8b-r2-plan-disposition-validation",
        "uv run patchpilot-evals track8b-r2-proportionality-review-validation",
        "uv run patchpilot-evals track8b-r2-stopped-track9-validation",
        "uv run patchpilot-evals track8b-r2-review-validation",
        "uv run patchpilot-evals evaluation-evidence-inventory-validation",
        "uv run patchpilot-evals memory-evidence-review-validation",
        "uv run patchpilot-evals behavioral-evidence-review-validation",
        "uv run patchpilot-evals proportionality-decision-validation",
        "uv run patchpilot-evals corpus-continuation-authorization-validation",
        "uv run patchpilot-evals candidate-disposition-validation",
        "uv run patchpilot-evals track9-implementation-review-validation",
        "uv run patchpilot-evals corpus-continuation-plan-validation",
        "uv run patchpilot-evals corpus-continuation-approval-validation",
        "uv run patchpilot-evals corpus-continuation-preflight-validation",
        "uv run patchpilot-evals bounded-raw-output-validation",
        "uv run patchpilot-evals run-diagnostics-validation",
        "uv run patchpilot-evals corpus-continuation-run-validation",
        "uv run patchpilot-evals corpus-continuation-summary-validation",
        "uv run patchpilot-evals corpus-continuation-closeout-validation",
        "uv run patchpilot-evals track10-readiness-validation",
        "uv run patchpilot-evals track9a-stopped-attempt-validation",
        "uv run patchpilot-evals track9a-telemetry-finalization-defect-validation",
        "uv run patchpilot-evals track9a-schema-forensics-validation",
        "uv run patchpilot-evals track9a-corrected-interpretation-validation",
        "uv run patchpilot-evals track9a-plan-disposition-validation",
        "uv run patchpilot-evals track9a-proportionality-review-validation",
        "uv run patchpilot-evals track9a-track10-not-ready-validation",
        "uv run patchpilot-evals track9a-implementation-review-validation",
        "uv run patchpilot-evals attributed-response-evidence-validation",
        "uv run patchpilot-evals schema-invariant-review-validation",
        "uv run patchpilot-evals diagnostic-proportionality-validation",
        "uv run patchpilot-evals six-run-diagnostic-authorization-validation",
        "uv run patchpilot-evals investment-stop-decision-validation",
        "uv run patchpilot-evals track10-candidate-disposition-validation",
        "uv run patchpilot-evals track10-implementation-review-validation",
        "uv run patchpilot-evals schema-diagnostic-plan-validation",
        "uv run patchpilot-evals schema-diagnostic-approval-validation",
        "uv run patchpilot-evals schema-diagnostic-preflight-validation",
        "uv run patchpilot-evals schema-diagnostic-run-validation",
        "uv run patchpilot-evals schema-diagnostic-summary-validation",
        "uv run patchpilot-evals schema-diagnostic-closeout-validation",
        "uv run patchpilot-evals track11-readiness-validation",
        "uv run patchpilot-evals track10a-implementation-review-validation",
        "uv run patchpilot-evals mandatory-suitability-failure-validation",
        "uv run patchpilot-evals candidate-rejection-disposition-validation",
        "uv run patchpilot-evals candidate-lifecycle-closeout-validation",
        "uv run patchpilot-evals rejected-artifact-retention-validation",
        "uv run patchpilot-evals evaluation-infrastructure-reuse-validation",
        "uv run patchpilot-evals future-candidate-roadmap-validation",
        "uv run patchpilot-evals track11-implementation-review-validation",
        "uv run patchpilot-evals response-contract-governance-validation",
        "uv run patchpilot-evals pre-acquisition-structured-output-evidence-validation",
        "uv run patchpilot-evals mandatory-schema-screen-validation",
        "uv run patchpilot-evals protocol-change-classification-validation",
        "uv run patchpilot-evals historical-governance-applicability-validation",
        "uv run patchpilot-evals future-discovery-prerequisites-validation",
        "uv run patchpilot-evals track11a-implementation-review-validation",
        "uv run patchpilot-evals official-source-evidence-validation",
        "uv run patchpilot-evals discovery-landscape-validation",
        "uv run patchpilot-evals structured-output-evidence-validation",
        "uv run patchpilot-evals candidate-resource-estimate-validation",
        "uv run patchpilot-evals candidate-exclusion-validation",
        "uv run patchpilot-evals discovery-shortlist-validation",
        "uv run patchpilot-evals finalist-recommendation-validation",
        "uv run patchpilot-evals acquisition-review-prerequisites-validation",
        "uv run patchpilot-evals track12-implementation-review-validation",
        "uv run patchpilot-evals pinned-artifact-inventory-validation",
        "uv run patchpilot-evals pinned-license-review-validation",
        "uv run patchpilot-evals tokenizer-template-review-validation",
        "uv run patchpilot-evals graph-metadata-review-validation",
        "uv run patchpilot-evals runtime-compatibility-review-validation",
        "uv run patchpilot-evals zero-payload-delivery-review-validation",
        "uv run patchpilot-evals acquisition-resource-budget-validation",
        "uv run patchpilot-evals acquisition-proportionality-validation",
        "uv run patchpilot-evals acquisition-planning-readiness-validation",
        "uv run patchpilot-evals track12a-implementation-review-validation",
        "uv run patchpilot-evals pinned-template-evidence-validation",
        "uv run patchpilot-evals template-byte-difference-validation",
        "uv run patchpilot-evals template-authority-decision-validation",
        "uv run patchpilot-evals deterministic-clock-policy-validation",
        "uv run patchpilot-evals template-rendering-fixture-validation",
        "uv run patchpilot-evals dual-template-render-result-validation",
        "uv run patchpilot-evals jinja-subset-review-validation",
        "uv run patchpilot-evals special-token-authority-validation",
        "uv run patchpilot-evals protocol-rendering-identity-validation",
        "uv run patchpilot-evals template-readiness-decision-validation",
        "uv run patchpilot-evals track12b-implementation-review-validation",
        "uv run patchpilot-evals rendering-protocol-override-validation",
        "uv run patchpilot-evals fixed-render-clock-validation",
        "uv run patchpilot-evals reasoning-mode-policy-validation",
        "uv run patchpilot-evals bounded-renderer-contract-validation",
        "uv run patchpilot-evals batch-one-padding-policy-validation",
        "uv run patchpilot-evals patchpilot-protocol-rendering-identity-validation",
        "uv run patchpilot-evals rendering-protocol-readiness-validation",
        "uv run patchpilot-evals track12c-implementation-review-validation",
        "uv run patchpilot-evals smollm3-acquisition-plan-validation",
        "uv run patchpilot-evals acquisition-operator-checkpoint-validation",
        "uv run patchpilot-evals acquisition-attempt-state-validation",
        "uv run patchpilot-evals quarantined-inventory-validation",
        "uv run patchpilot-evals no-run-graph-inspection-validation",
        "uv run patchpilot-evals no-run-load-proof-validation",
        "uv run patchpilot-evals candidate-verification-seal-validation",
        "uv run patchpilot-evals acquisition-promotion-validation",
        "uv run patchpilot-evals acquisition-cleanup-validation",
        "uv run patchpilot-evals track12d-implementation-review-validation",
        "uv run patchpilot-evals track12e-acquisition-preflight-validation",
        "uv run patchpilot-evals track12e-implementation-review-validation",
        "uv run patchpilot-evals corrected-acquisition-plan-validation",
        "uv run patchpilot-evals track12f-implementation-review-validation",
        "uv run patchpilot-evals corrected-acquisition-preflight-validation",
        "uv run patchpilot-evals track12g-implementation-review-validation",
        "uv run patchpilot-evals runtime-release-metadata-validation",
        "uv run patchpilot-evals runtime-source-authority-validation",
        "uv run patchpilot-evals runtime-checkpoint-disposition-validation",
        "uv run patchpilot-evals track12h-implementation-review-validation",
        "uv run patchpilot-evals runtime-landscape-validation",
        "uv run patchpilot-evals runtime-path-decision-validation",
        "uv run patchpilot-evals track12i-implementation-review-validation",
        "uv run patchpilot-evals restored-runtime-metadata-validation",
        "uv run patchpilot-evals restored-runtime-source-authority-validation",
        "uv run patchpilot-evals track12j-implementation-review-validation",
        "uv run patchpilot-evals git-tag-target-evidence-validation",
        "uv run patchpilot-evals sealed-runtime-source-authority-validation",
        "uv run patchpilot-evals track12k-implementation-review-validation",
        "uv run patchpilot-evals restored-source-acquisition-plan-validation",
        "uv run patchpilot-evals restored-source-preflight-validation",
        "uv run patchpilot-evals track12l-implementation-review-validation",
        "uv run patchpilot-evals cpu-provider-abi-validation",
        "uv run patchpilot-evals track12m-implementation-review-validation",
        "uv run patchpilot-evals corrected-abi-acquisition-plan-validation",
        "uv run patchpilot-evals corrected-abi-preflight-validation",
        "uv run patchpilot-evals track12n-implementation-review-validation",
        "uv run patchpilot-evals candidate-inventory-canonicalization-validation",
        "uv run patchpilot-evals track12o-implementation-review-validation",
        "uv run patchpilot-evals acquisition-executor-rehearsal-validation",
        "uv run patchpilot-evals independent-operator-approval-validation",
        "uv run patchpilot-evals executor-sha-attestation-validation",
        "uv run patchpilot-evals durable-storage-policy-validation",
        "uv run patchpilot-evals closed-graph-operator-policy-validation",
        "uv run patchpilot-evals live-acquisition-readiness-validation",
        "uv run patchpilot-evals track12p1-implementation-review-validation",
        "uv run patchpilot-evals independent-operator-signing-validation",
        "uv run patchpilot-evals github-executor-authority-validation",
        "uv run patchpilot-evals durable-storage-proposal-validation",
        "uv run patchpilot-evals graph-policy-continuity-validation",
        "uv run patchpilot-evals operator-acquisition-readiness-validation",
        "uv run patchpilot-evals track12p2-implementation-review-validation",
        "uv run patchpilot-evals workflow-policy-validation",
        "uv run patchpilot-evals dependency-architecture-policy-validation",
    ):
        assert command in text
    uses = re.findall(r"uses: (\S+)", text)
    checkout = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
    setup_uv = "astral-sh/setup-uv@68559e99cc807c1eb7e9238fd43a15bba460eec2"
    assert uses == [checkout, setup_uv, checkout, setup_uv, checkout, setup_uv]
    for name in ("torch", "transformers", "openai", "anthropic", "huggingface"):
        assert name not in text.lower()


def test_readme_lists_track11_validation_commands() -> None:
    text = (repo_root() / "README.md").read_text(encoding="utf-8")
    commands = (
        "uv run patchpilot-evals mandatory-suitability-failure-validation",
        "uv run patchpilot-evals candidate-rejection-disposition-validation",
        "uv run patchpilot-evals candidate-lifecycle-closeout-validation",
        "uv run patchpilot-evals rejected-artifact-retention-validation",
        "uv run patchpilot-evals evaluation-infrastructure-reuse-validation",
        "uv run patchpilot-evals future-candidate-roadmap-validation",
        "uv run patchpilot-evals track11-implementation-review-validation",
        "uv run patchpilot-evals response-contract-governance-validation",
        "uv run patchpilot-evals pre-acquisition-structured-output-evidence-validation",
        "uv run patchpilot-evals mandatory-schema-screen-validation",
        "uv run patchpilot-evals protocol-change-classification-validation",
        "uv run patchpilot-evals historical-governance-applicability-validation",
        "uv run patchpilot-evals future-discovery-prerequisites-validation",
        "uv run patchpilot-evals track11a-implementation-review-validation",
        "uv run patchpilot-evals official-source-evidence-validation",
        "uv run patchpilot-evals discovery-landscape-validation",
        "uv run patchpilot-evals structured-output-evidence-validation",
        "uv run patchpilot-evals candidate-resource-estimate-validation",
        "uv run patchpilot-evals candidate-exclusion-validation",
        "uv run patchpilot-evals discovery-shortlist-validation",
        "uv run patchpilot-evals finalist-recommendation-validation",
        "uv run patchpilot-evals acquisition-review-prerequisites-validation",
        "uv run patchpilot-evals track12-implementation-review-validation",
        "uv run patchpilot-evals pinned-artifact-inventory-validation",
        "uv run patchpilot-evals pinned-license-review-validation",
        "uv run patchpilot-evals tokenizer-template-review-validation",
        "uv run patchpilot-evals graph-metadata-review-validation",
        "uv run patchpilot-evals runtime-compatibility-review-validation",
        "uv run patchpilot-evals zero-payload-delivery-review-validation",
        "uv run patchpilot-evals acquisition-resource-budget-validation",
        "uv run patchpilot-evals acquisition-proportionality-validation",
        "uv run patchpilot-evals acquisition-planning-readiness-validation",
        "uv run patchpilot-evals track12a-implementation-review-validation",
        "uv run patchpilot-evals pinned-template-evidence-validation",
        "uv run patchpilot-evals template-byte-difference-validation",
        "uv run patchpilot-evals template-authority-decision-validation",
        "uv run patchpilot-evals deterministic-clock-policy-validation",
        "uv run patchpilot-evals template-rendering-fixture-validation",
        "uv run patchpilot-evals dual-template-render-result-validation",
        "uv run patchpilot-evals jinja-subset-review-validation",
        "uv run patchpilot-evals special-token-authority-validation",
        "uv run patchpilot-evals protocol-rendering-identity-validation",
        "uv run patchpilot-evals template-readiness-decision-validation",
        "uv run patchpilot-evals track12b-implementation-review-validation",
        "uv run patchpilot-evals rendering-protocol-override-validation",
        "uv run patchpilot-evals fixed-render-clock-validation",
        "uv run patchpilot-evals reasoning-mode-policy-validation",
        "uv run patchpilot-evals bounded-renderer-contract-validation",
        "uv run patchpilot-evals batch-one-padding-policy-validation",
        "uv run patchpilot-evals patchpilot-protocol-rendering-identity-validation",
        "uv run patchpilot-evals rendering-protocol-readiness-validation",
        "uv run patchpilot-evals track12c-implementation-review-validation",
        "uv run patchpilot-evals smollm3-acquisition-plan-validation",
        "uv run patchpilot-evals acquisition-operator-checkpoint-validation",
        "uv run patchpilot-evals acquisition-attempt-state-validation",
        "uv run patchpilot-evals quarantined-inventory-validation",
        "uv run patchpilot-evals no-run-graph-inspection-validation",
        "uv run patchpilot-evals no-run-load-proof-validation",
        "uv run patchpilot-evals candidate-verification-seal-validation",
        "uv run patchpilot-evals acquisition-promotion-validation",
        "uv run patchpilot-evals acquisition-cleanup-validation",
        "uv run patchpilot-evals track12d-implementation-review-validation",
        "uv run patchpilot-evals track12e-acquisition-preflight-validation",
        "uv run patchpilot-evals track12e-implementation-review-validation",
        "uv run patchpilot-evals corrected-acquisition-plan-validation",
        "uv run patchpilot-evals track12f-implementation-review-validation",
        "uv run patchpilot-evals corrected-acquisition-preflight-validation",
        "uv run patchpilot-evals track12g-implementation-review-validation",
        "uv run patchpilot-evals runtime-release-metadata-validation",
        "uv run patchpilot-evals runtime-source-authority-validation",
        "uv run patchpilot-evals runtime-checkpoint-disposition-validation",
        "uv run patchpilot-evals track12h-implementation-review-validation",
        "uv run patchpilot-evals runtime-landscape-validation",
        "uv run patchpilot-evals runtime-path-decision-validation",
        "uv run patchpilot-evals track12i-implementation-review-validation",
        "uv run patchpilot-evals restored-runtime-metadata-validation",
        "uv run patchpilot-evals restored-runtime-source-authority-validation",
        "uv run patchpilot-evals track12j-implementation-review-validation",
        "uv run patchpilot-evals git-tag-target-evidence-validation",
        "uv run patchpilot-evals sealed-runtime-source-authority-validation",
        "uv run patchpilot-evals track12k-implementation-review-validation",
        "uv run patchpilot-evals restored-source-acquisition-plan-validation",
        "uv run patchpilot-evals restored-source-preflight-validation",
        "uv run patchpilot-evals track12l-implementation-review-validation",
        "uv run patchpilot-evals cpu-provider-abi-validation",
        "uv run patchpilot-evals track12m-implementation-review-validation",
        "uv run patchpilot-evals corrected-abi-acquisition-plan-validation",
        "uv run patchpilot-evals corrected-abi-preflight-validation",
        "uv run patchpilot-evals track12n-implementation-review-validation",
        "uv run patchpilot-evals candidate-inventory-canonicalization-validation",
        "uv run patchpilot-evals track12o-implementation-review-validation",
        "uv run patchpilot-evals acquisition-executor-rehearsal-validation",
        "uv run patchpilot-evals independent-operator-approval-validation",
        "uv run patchpilot-evals executor-sha-attestation-validation",
        "uv run patchpilot-evals durable-storage-policy-validation",
        "uv run patchpilot-evals closed-graph-operator-policy-validation",
        "uv run patchpilot-evals live-acquisition-readiness-validation",
        "uv run patchpilot-evals track12p1-implementation-review-validation",
        "uv run patchpilot-evals independent-operator-signing-validation",
        "uv run patchpilot-evals github-executor-authority-validation",
        "uv run patchpilot-evals durable-storage-proposal-validation",
        "uv run patchpilot-evals graph-policy-continuity-validation",
        "uv run patchpilot-evals operator-acquisition-readiness-validation",
        "uv run patchpilot-evals track12p2-implementation-review-validation",
        "uv run patchpilot-evals workflow-policy-validation",
    )
    cursor = -1
    for command in commands:
        found = text.index(command)
        assert found > cursor
        cursor = found


def test_help_lists_commands() -> None:
    buffer = StringIO()
    with redirect_stdout(buffer), pytest.raises(SystemExit) as caught:
        main(["--help"])
    assert caught.value.code == 0
    text = buffer.getvalue()
    assert "corpus-validation" in text
    assert "baseline-evaluation" in text
    assert "candidate-manifest-validation" in text
    assert "candidate-evaluation" in text
    assert "candidate-comparison" in text
    assert "comparison-validation" in text
    assert "calibration-validation" in text
    assert "calibration" in text
    assert "real-candidate-manifest-validation" in text
    assert "artifact-cache-policy-validation" in text
    assert "artifact-verification-validation" in text
    assert "runtime-assessment-validation" in text
    assert "runtime-authorization-validation" in text
    assert "isolation-profile-validation" in text
    assert "evidence-closure-validation" in text
    assert "track6-authorization-validation" in text
    assert "track5-review-validation" in text
    assert "sandbox-capability-validation" in text
    assert "hardened-execution-profile-validation" in text
    assert "hardened-fixture-execution" in text
    assert "execution-attestation-validation" in text
    assert "runtime-security-assessment-validation" in text
    assert "runtime-authorization-v2-validation" in text
    assert "track6b-readiness-validation" in text
    assert "track6a-review-validation" in text
    assert "external-runtime-cache-policy-validation" in text
    assert "runtime-artifact-verification-validation" in text
    assert "runtime-adapter-contract-validation" in text
    assert "candidate-format-resolution-validation" in text
    assert "onnx-conversion-plan-validation" in text
    assert "track6c-readiness-validation" in text
    assert "candidate-eligibility-validation" in text
    assert "tokenizer-eligibility-validation" in text
    assert "direct-onnx-evidence-validation" in text
    assert "artifact-budget-validation" in text
    assert "bounded-subprocess-compatibility-validation" in text
    assert "track6d-readiness-validation" in text
    assert "candidate-discovery-validation" in text
    assert "finalist-eligibility-validation" in text
    assert "finalist-tokenizer-validation" in text
    assert "finalist-direct-onnx-validation" in text
    assert "finalist-artifact-budget-validation" in text
    assert "finalist-explanation-suitability-validation" in text
    assert "track7-selection-validation" in text
    assert "track8-acquisition-authorization-validation" in text
    assert "track7-review-validation" in text
    assert "artifact-storage-policy-validation" in text
    assert "artifact-verification-seal-validation" in text
    assert "artifact-promotion-attempt-validation" in text
    assert "artifact-promotion-receipt-validation" in text
    assert "artifact-recovery-decision-validation" in text
    assert "artifact-budget-recalculation-validation" in text
    assert "track8a-storage-readiness-validation" in text
    assert "track7a-review-validation" in text
    assert "storage-safety-synthetic-check" in text
    assert "candidate-memory-model-validation" in text
    assert "candidate-memory-evidence-validation" in text
    assert "candidate-memory-budget-validation" in text
    assert "explanation-suitability-contract-validation" in text
    assert "explanation-suitability-evidence-validation" in text
    assert "controlled-measurement-authorization-validation" in text
    assert "track8b-readiness-validation" in text
    assert "track7b-review-validation" in text
    assert "acquisition-plan-validation" in text
    assert "acquisition-allowlist-validation" in text
    assert "acquired-runtime-manifest-validation" in text
    assert "acquired-candidate-manifest-validation" in text
    assert "local-artifact-digests-validation" in text
    assert "hardened-load-attestation-validation" in text
    assert "acquisition-closeout-validation" in text
    assert "track8a-acquisition-evidence-validation" in text
    assert "track8a-review-validation" in text
    assert "track8b-measurement-prerequisites-validation" in text
    assert "measurement-plan-validation" in text
    assert "measurement-preflight" in text
    assert "measurement-execute" in text
    assert "measurement-smoke" in text
    assert "measurement-short-generation" in text
    assert "measurement-context" in text
    assert "measurement-corpus" in text
    assert "track8b-preflight-validation" in text
    assert "track8b-stopped-attempt-validation" in text
    assert "track8b-plan-disposition-validation" in text
    assert "track8b-template-compatibility-defect-validation" in text
    assert "track8b-review-validation" in text
    assert "track9-readiness-validation" in text
    assert "measurement-retry-plan-validation" in text
    assert "measurement-retry-approval-validation" in text
    assert "measurement-retry-preflight-validation" in text
    assert "template-compatibility-result-validation" in text
    assert "retry-smoke-execution-validation" in text
    assert "retry-context-memory-validation" in text
    assert "retry-behavioral-run-validation" in text
    assert "retry-closeout-validation" in text
    assert "retry-track9-readiness-validation" in text
    assert "track8b-r1-stopped-attempt-validation" in text
    assert "track8b-r1-dependency-mount-defect-validation" in text
    assert "track8b-r1-memory-conclusion-defect-validation" in text
    assert "track8b-r1-corrected-closeout-validation" in text
    assert "track8b-r1-plan-disposition-validation" in text
    assert "track8b-r1-stopped-track9-validation" in text
    assert "track8b-r1-review-validation" in text
    assert "inference-retry-plan-validation" in text
    assert "inference-retry-approval-validation" in text
    assert "inference-retry-preflight-validation" in text
    assert "dynamic-link-precheck-validation" in text
    assert "inference-retry-smoke-validation" in text
    assert "inference-retry-context-memory-validation" in text
    assert "inference-retry-behavioral-run-validation" in text
    assert "inference-retry-closeout-validation" in text
    assert "inference-retry-track9-readiness-validation" in text
    assert "track8b-r2-stopped-attempt-validation" in text
    assert "track8b-r2-cgroup-sampling-defect-validation" in text
    assert "track8b-r2-schema-forensics-validation" in text
    assert "track8b-r2-behavioral-interpretation-validation" in text
    assert "track8b-r2-memory-conclusion-validation" in text
    assert "track8b-r2-plan-disposition-validation" in text
    assert "track8b-r2-proportionality-review-validation" in text
    assert "track8b-r2-stopped-track9-validation" in text
    assert "track8b-r2-review-validation" in text
    assert "evaluation-evidence-inventory-validation" in text
    assert "memory-evidence-review-validation" in text
    assert "behavioral-evidence-review-validation" in text
    assert "proportionality-decision-validation" in text
    assert "corpus-continuation-authorization-validation" in text
    assert "candidate-disposition-validation" in text
    assert "track9-implementation-review-validation" in text
    assert "corpus-continuation-plan-validation" in text
    assert "corpus-continuation-approval-validation" in text
    assert "corpus-continuation-preflight-validation" in text
    assert "bounded-raw-output-validation" in text
    assert "run-diagnostics-validation" in text
    assert "corpus-continuation-run-validation" in text
    assert "corpus-continuation-summary-validation" in text
    assert "corpus-continuation-closeout-validation" in text
    assert "track10-readiness-validation" in text
    assert "track9a-stopped-attempt-validation" in text
    assert "track9a-telemetry-finalization-defect-validation" in text
    assert "track9a-schema-forensics-validation" in text
    assert "track9a-corrected-interpretation-validation" in text
    assert "track9a-plan-disposition-validation" in text
    assert "track9a-proportionality-review-validation" in text
    assert "track9a-track10-not-ready-validation" in text
    assert "track9a-implementation-review-validation" in text
    assert "attributed-response-evidence-validation" in text
    assert "schema-invariant-review-validation" in text
    assert "diagnostic-proportionality-validation" in text
    assert "six-run-diagnostic-authorization-validation" in text
    assert "investment-stop-decision-validation" in text
    assert "track10-candidate-disposition-validation" in text
    assert "track10-implementation-review-validation" in text
    assert "schema-diagnostic-plan-validation" in text
    assert "schema-diagnostic-approval-validation" in text
    assert "schema-diagnostic-preflight-validation" in text
    assert "schema-diagnostic-run-validation" in text
    assert "schema-diagnostic-summary-validation" in text
    assert "schema-diagnostic-closeout-validation" in text
    assert "track11-readiness-validation" in text
    assert "track10a-implementation-review-validation" in text
    assert "mandatory-suitability-failure-validation" in text
    assert "candidate-rejection-disposition-validation" in text
    assert "candidate-lifecycle-closeout-validation" in text
    assert "rejected-artifact-retention-validation" in text
    assert "evaluation-infrastructure-reuse-validation" in text
    assert "future-candidate-roadmap-validation" in text
    assert "track11-implementation-review-validation" in text
    assert "response-contract-governance-validation" in text
    assert "pre-acquisition-structured-output-evidence-validation" in text
    assert "mandatory-schema-screen-validation" in text
    assert "protocol-change-classification-validation" in text
    assert "historical-governance-applicability-validation" in text
    assert "future-discovery-prerequisites-validation" in text
    assert "track11a-implementation-review-validation" in text
    assert "official-source-evidence-validation" in text
    assert "discovery-landscape-validation" in text
    assert ",structured-output-evidence-validation," in text
    assert "candidate-resource-estimate-validation" in text
    assert "candidate-exclusion-validation" in text
    assert "discovery-shortlist-validation" in text
    assert "finalist-recommendation-validation" in text
    assert "acquisition-review-prerequisites-validation" in text
    assert "track12-implementation-review-validation" in text
    assert "schema-diagnostic-preflight" in text
    assert "schema-diagnostic-execute" in text
    assert "corpus-continuation-preflight" in text
    assert "corpus-continuation-execute" in text
    assert "inference-retry-preflight" in text
    assert "inference-retry-precheck" in text
    assert "inference-retry-execute" in text
    assert "inference-retry-smoke" in text
    assert "inference-retry-short-generation" in text
    assert "inference-retry-context" in text
    assert "inference-retry-corpus" in text
    assert "measurement-retry-preflight" in text
    assert "measurement-retry-execute" in text
    assert "measurement-retry-smoke" in text
    assert "measurement-retry-short-generation" in text
    assert "measurement-retry-context" in text
    assert "measurement-retry-corpus" in text
    assert "acquisition-preflight" in text
    assert "acquire-runtime" in text
    assert "acquire-candidate" in text
    assert "hardened-offline-load-proof" in text
    assert "acquisition-closeout" in text
    assert "pinned-template-evidence-validation" in text
    assert "template-readiness-decision-validation" in text
    assert "track12b-implementation-review-validation" in text
    assert "rendering-protocol-override-validation" in text
    assert "fixed-render-clock-validation" in text
    assert "reasoning-mode-policy-validation" in text
    assert "bounded-renderer-contract-validation" in text
    assert "batch-one-padding-policy-validation" in text
    assert "patchpilot-protocol-rendering-identity-validation" in text
    assert "rendering-protocol-readiness-validation" in text
    assert "track12c-implementation-review-validation" in text
    assert "smollm3-acquisition-plan-validation" in text
    assert "acquisition-operator-checkpoint-validation" in text
    assert "acquisition-attempt-state-validation" in text
    assert "quarantined-inventory-validation" in text
    assert "no-run-graph-inspection-validation" in text
    assert "no-run-load-proof-validation" in text
    assert "candidate-verification-seal-validation" in text
    assert "acquisition-promotion-validation" in text
    assert "acquisition-cleanup-validation" in text
    assert "track12d-implementation-review-validation" in text
    assert "track12e-acquisition-preflight-validation" in text
    assert "track12e-implementation-review-validation" in text
    assert "corrected-acquisition-plan-validation" in text
    assert "track12f-implementation-review-validation" in text
    assert "corrected-acquisition-preflight-validation" in text
    assert "track12g-implementation-review-validation" in text
    assert "runtime-release-metadata-validation" in text
    assert "runtime-source-authority-validation" in text
    assert "runtime-checkpoint-disposition-validation" in text
    assert "track12h-implementation-review-validation" in text
    assert "runtime-landscape-validation" in text
    assert "runtime-path-decision-validation" in text
    assert "track12i-implementation-review-validation" in text
    assert "restored-runtime-metadata-validation" in text
    assert "restored-runtime-source-authority-validation" in text
    assert "track12j-implementation-review-validation" in text
    assert "git-tag-target-evidence-validation" in text
    assert "sealed-runtime-source-authority-validation" in text
    assert "track12k-implementation-review-validation" in text
    assert "restored-source-acquisition-plan-validation" in text
    assert "restored-source-preflight-validation" in text
    assert "track12l-implementation-review-validation" in text
    assert "cpu-provider-abi-validation" in text
    assert "track12m-implementation-review-validation" in text
    assert "corrected-abi-acquisition-plan-validation" in text
    assert "corrected-abi-preflight-validation" in text
    assert "track12n-implementation-review-validation" in text
    assert "candidate-inventory-canonicalization-validation" in text
    assert "track12o-implementation-review-validation" in text
    assert "acquisition-executor-rehearsal-validation" in text
    assert "independent-operator-approval-validation" in text
    assert "executor-sha-attestation-validation" in text
    assert "durable-storage-policy-validation" in text
    assert "closed-graph-operator-policy-validation" in text
    assert "live-acquisition-readiness-validation" in text
    assert "track12p1-implementation-review-validation" in text
    assert "independent-operator-signing-validation" in text
    assert "github-executor-authority-validation" in text
    assert "durable-storage-proposal-validation" in text
    assert "graph-policy-continuity-validation" in text
    assert "operator-acquisition-readiness-validation" in text
    assert "track12p2-implementation-review-validation" in text
    assert "corrected-abi-host-preflight" in text
    assert "corrected-abi-acquire" in text
    assert "restored-source-host-preflight" in text
    assert "corrected-acquisition-host-preflight" in text
    assert "track12e-host-preflight" in text
    assert "workflow-policy-validation" in text
    assert "dependency-architecture-policy-validation" in text


def test_committed_json_files_validate() -> None:
    root = repo_root()
    names = (
        SCHEMA_NAMES
        + CANDIDATE_SCHEMA_NAMES
        + TRACK6A_SCHEMA_NAMES
        + TRACK6B_SCHEMA_NAMES
        + TRACK6C_SCHEMA_NAMES
        + TRACK7_SCHEMA_NAMES
        + TRACK7A_SCHEMA_NAMES
        + TRACK7B_SCHEMA_NAMES
        + TRACK8A_SCHEMA_NAMES
    )
    for name in names:
        document = load_schema(name)
        assert document["additionalProperties"] is False
    for path in sorted((root / "corpus" / "cases").glob("*.json")):
        validate("evaluation-case", json.loads(path.read_text(encoding="utf-8")))
    for path in sorted((root / "candidates" / "fixtures").glob("*/manifest.json")):
        relative = path.relative_to(root).as_posix()
        manifest = load_manifest(relative)
        assert manifest["manifestDigest"]
        validate("candidate-manifest", manifest)
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(
            [
                "candidate-manifest-validation",
                "--manifest",
                "candidates/fixtures/conforming/manifest.json",
            ]
        )
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["candidateId"] == "fixture-conforming"
    assert summary["productionReady"] is False


def test_cli_validation_and_optional_output(tmp_path: Path) -> None:
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["corpus-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["caseCount"] == 24
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["baseline-evaluation", "--output", "../patchpilot/leak.json"])
    assert code == 1
    destination_name = "baseline-result.json"
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr("patchpilot_intelligence_evals.cli.repo_root", lambda: tmp_path)
    try:
        code = main(["baseline-evaluation", "--output", destination_name])
        assert code == 0
        destination = tmp_path / destination_name
        assert destination.is_file()
        payload = json.loads(destination.read_text(encoding="utf-8"))
        assert payload["productionReady"] is False
    finally:
        monkeypatch.undo()
