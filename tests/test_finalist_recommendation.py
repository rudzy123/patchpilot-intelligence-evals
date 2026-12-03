"""One finalist at most. The recommendation is not selection."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.finalist_recommendation import (
    build_finalist_recommendation,
    finalist_gates,
    load_finalist_recommendation,
)
from patchpilot_intelligence_evals.structured_output_evidence import OUTCOME_EMPIRICAL


def _row(**overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "rankingEligible": True,
        "licenseOutcome": "compatible",
        "artifactSupport": "official-ready",
        "remoteCode": "not-required",
        "networkAtLoad": "not-required",
        "memoryClass": "plausibly-within-ceiling",
        "conflictStatus": "none",
        "preAcquisitionOutcome": OUTCOME_EMPIRICAL,
    }
    row.update(overrides)
    return row


def _classification(classes: list[str]) -> dict[str, Any]:
    return {"evidenceClasses": classes, "empiricalScreenPassed": False}


def test_gates_reject_blocks_that_a_score_must_not_override() -> None:
    tools = _classification(["official-function-or-tool-calling-evidence"])
    assert finalist_gates(_row(), tools) is True
    assert finalist_gates(_row(licenseOutcome="conditionally-compatible"), tools) is False
    assert finalist_gates(_row(remoteCode="required"), tools) is False
    assert finalist_gates(_row(networkAtLoad="required"), tools) is False
    assert finalist_gates(_row(memoryClass="likely-exceeds-ceiling"), tools) is False
    assert finalist_gates(_row(artifactSupport="official-export-required"), tools) is False
    assert finalist_gates(_row(artifactSupport="community-only"), tools) is False
    provider = _classification(["provider-enforced-schema-evidence"])
    assert finalist_gates(_row(), provider) is False


def test_recommendation_names_one_unselected_finalist() -> None:
    document = load_finalist_recommendation()
    assert document == build_finalist_recommendation()
    assert document["discoveryDisposition"] == "one-finalist-recommended-for-acquisition-review"
    assert document["finalistCount"] == 1
    finalist = document["finalist"]
    assert finalist["candidateId"] == "smollm3-3b-onnx-q4"
    assert finalist["precision"] == "q4"
    assert finalist["artifactPaths"] == ["onnx/model_q4.onnx", "onnx/model_q4.onnx_data"]
    assert finalist["selected"] is False
    assert finalist["acquired"] is False
    assert finalist["weightedScore"] is None
    assert finalist["empiricalScreenPassed"] is False
    assert document["selectionOutcome"] == "no-selection"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"
    assert document["shortlistCandidateIds"][0] == finalist["candidateId"]
