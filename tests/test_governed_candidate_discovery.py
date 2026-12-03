"""Landscape bounds. Only identities that pass mandatory criteria are scored."""

from __future__ import annotations

from patchpilot_intelligence_evals.candidate_discovery import LFM_MODEL_ID
from patchpilot_intelligence_evals.governed_candidate_discovery import (
    LANDSCAPE_LIMIT,
    build_discovery_landscape,
    load_discovery_landscape,
    mandatory_results,
)


def test_landscape_holds_two_distinct_identities() -> None:
    document = load_discovery_landscape()
    assert document == build_discovery_landscape()
    assert document["researchBegun"] is True
    assert document["namedSuccessorBeforeResearch"] is False
    assert document["candidateCount"] == 2
    assert document["candidateCount"] <= LANDSCAPE_LIMIT
    assert document["maximumCandidates"] == LANDSCAPE_LIMIT
    assert document["historicalCandidateExcluded"] is True
    assert document["selectionOutcome"] == "no-selection"
    assert document["weightedScore"] is None
    assert document["productionReady"] is False
    identities = [item["normalizedIdentity"] for item in document["candidates"]]
    assert len(identities) == len(set(identities))
    assert all(LFM_MODEL_ID not in item for item in identities)
    scores = {item["candidateId"]: item["discoveryScore"] for item in document["candidates"]}
    assert scores == {"smollm3-3b-onnx-q4": 94, "smollm3-3b-onnx-fp16": 93}


def test_a_mandatory_failure_is_not_eligible() -> None:
    row = {
        "licenseOutcome": "incompatible",
        "revision": "not-a-revision",
        "artifactSupport": "not-found",
        "hostedOnly": True,
        "remoteCode": "required",
        "networkAtLoad": "required",
        "tokenizerPresent": False,
        "templatePresent": False,
        "contextTokens": 1024,
        "generationTokens": 16,
        "repository": LFM_MODEL_ID,
        "familyId": "qwen2.5",
    }
    estimate = {"artifactCeilingStatus": "exceeds-ceiling", "memoryClass": "likely-exceeds-ceiling"}
    results = mandatory_results(row, estimate, "unsupported")
    assert all(value == "fail" for value in results.values())
