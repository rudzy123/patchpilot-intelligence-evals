"""Discovery ranking. A null score stays null when a mandatory gate fails."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.discovery_ranking import (
    SHORTLIST_LIMIT,
    category_points,
    discovery_score,
    load_discovery_shortlist,
    rank_key,
)


def _row(**overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "candidateId": "candidate-a",
        "licenseOutcome": "compatible",
        "conflictStatus": "none",
        "memoryClass": "plausibly-within-ceiling",
        "preAcquisitionOutcome": "requires-empirical-screening",
        "limitationsDocumented": True,
        "runtimeEvidence": "documented-ort-example",
        "residentBytesAt8192": 100,
        "publishedArtifactBytes": 100,
        "revision": "b",
        "categoryScores": {"model-card": 10, "runtime-maturity": 5},
        "discoveryScore": 94,
    }
    row.update(overrides)
    return row


def test_category_points_match_the_weights() -> None:
    points = category_points(_row())
    assert sum(points.values()) == 94
    assert points["runtime-maturity"] == 5
    weaker = category_points(_row(runtimeEvidence="official-file"))
    assert sum(weaker.values()) == 93
    assert discovery_score(points, ranking_eligible=False) is None
    assert discovery_score(points, ranking_eligible=True) == 94


def test_tie_break_prefers_lower_memory_then_smaller_artifact() -> None:
    left = _row(candidateId="left", residentBytesAt8192=200, publishedArtifactBytes=50)
    right = _row(candidateId="right", residentBytesAt8192=100, publishedArtifactBytes=80)
    ordered = sorted((left, right), key=rank_key)
    assert [item["candidateId"] for item in ordered] == ["right", "left"]
    larger = _row(candidateId="larger", residentBytesAt8192=100, publishedArtifactBytes=90)
    smaller = _row(candidateId="smaller", residentBytesAt8192=100, publishedArtifactBytes=40)
    assert [item["candidateId"] for item in sorted((larger, smaller), key=rank_key)] == [
        "smaller",
        "larger",
    ]


def test_shortlist_is_bounded() -> None:
    document = load_discovery_shortlist()
    assert document["shortlistCount"] == 2
    assert document["shortlistCount"] <= SHORTLIST_LIMIT
    assert document["maximumShortlist"] == SHORTLIST_LIMIT
    assert document["candidateIds"] == ["smollm3-3b-onnx-q4", "smollm3-3b-onnx-fp16"]
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
