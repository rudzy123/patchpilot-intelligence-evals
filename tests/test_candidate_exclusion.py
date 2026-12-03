"""Exclusions stay unscored and keep the historical candidate closed."""

from __future__ import annotations

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.candidate_discovery import DENIED_FAMILIES, LFM_MODEL_ID
from patchpilot_intelligence_evals.candidate_exclusion import (
    build_candidate_exclusion,
    load_candidate_exclusion,
)
from patchpilot_intelligence_evals.future_discovery_prerequisites import (
    load_future_discovery_prerequisites,
)


def test_exclusions_are_unscored() -> None:
    document = load_candidate_exclusion()
    assert document == build_candidate_exclusion()
    assert document["scored"] is False
    assert document["weightedScore"] is None
    assert all(item["rankingEligible"] is False for item in document["exclusions"])
    assert all(item["discoveryScore"] is None for item in document["exclusions"])


def test_historical_candidate_and_prior_families_stay_out() -> None:
    document = load_candidate_exclusion()
    historical = [
        item for item in document["exclusions"] if item["reason"] == "historical-closed-candidate"
    ]
    assert len(historical) == 1
    assert LFM_MODEL_ID in historical[0]["normalizedIdentity"]
    families = [item for item in document["exclusions"] if item["reason"] == "prior-checkpoint"]
    assert {item["repository"].split("/")[-1] for item in families} == set(DENIED_FAMILIES)


def test_fp32_listing_exceeds_the_artifact_ceiling() -> None:
    document = load_candidate_exclusion()
    fp32 = [item for item in document["exclusions"] if item["reason"] == "artifact-ceiling"]
    assert len(fp32) == 1
    assert "12334174552" in fp32[0]["detail"]
    assert ARTIFACT_CAP < 12_334_174_552


def test_track11a_discovery_flag_stays_false() -> None:
    sealed = load_future_discovery_prerequisites()
    assert sealed["discoveryBegun"] is False
    assert sealed["namedSuccessorCandidate"] is False
    assert sealed["sessionId"] == "intelligence-track-11a"
    assert sealed["thisSessionAuthorizesDiscovery"] is False
