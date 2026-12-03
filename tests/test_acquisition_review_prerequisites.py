"""Acquisition-review prerequisites authorize nothing."""

from __future__ import annotations

import pytest

from patchpilot_intelligence_evals.acquisition_review_prerequisites import (
    build_acquisition_review_prerequisites,
    load_acquisition_review_prerequisites,
)
from patchpilot_intelligence_evals.cli import main


def test_prerequisites_have_no_transfer_authority() -> None:
    document = load_acquisition_review_prerequisites()
    assert document == build_acquisition_review_prerequisites()
    assert document["acquisitionAuthorized"] is False
    assert document["containsTransferUrls"] is False
    assert document["containsAcquisitionInstructions"] is False
    assert document["containsExecutionInstructions"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["pinnedRuntimeVersionVerified"] is False
    assert document["candidateId"] == "smollm3-3b-onnx-q4"
    assert document["discoveryDisposition"] == "one-finalist-recommended-for-acquisition-review"
    assert {item["checkId"] for item in document["checks"]} == {
        "exact-artifact-identity",
        "runtime-opset",
        "offline-load",
        "empirical-screen",
        "license-reverification",
        "quantization-residual",
    }
    text = str(document)
    assert "wget " not in text
    assert "git clone" not in text


def test_validators_stay_offline(capsys: pytest.CaptureFixture[str]) -> None:
    commands = (
        "official-source-evidence-validation",
        "discovery-landscape-validation",
        "structured-output-evidence-validation",
        "candidate-resource-estimate-validation",
        "candidate-exclusion-validation",
        "discovery-shortlist-validation",
        "finalist-recommendation-validation",
        "acquisition-review-prerequisites-validation",
    )
    for command in commands:
        assert main([command]) == 0
        captured = capsys.readouterr()
        assert '"status":"ok"' in captured.out
        assert '"selectionOutcome":"no-selection"' in captured.out
        assert '"productionReady":false' in captured.out
