"""Track 12 implementation-review tests. The review does not call Run."""

from __future__ import annotations

import json

import pytest

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track11a_implementation_review import (
    FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
)
from patchpilot_intelligence_evals.track12_implementation_review import (
    FP32_GRAPH_PLUS_EXTERNAL_DATA_BYTES,
    SCHEMA_NAME,
    TRACK11A_REVIEW_DIGEST,
    VERDICT,
    build_track12_implementation_review,
    load_track12_implementation_review,
    require_track12_review,
)
from patchpilot_intelligence_evals.track12_review_cli import VALIDATION

_CITED = (
    ("candidates/discovery/source-register.json", "sourceRegisterDigest"),
    ("candidates/discovery/landscape.json", "landscapeDigest"),
    ("candidates/discovery/structured-output-evidence.json", "structuredOutputEvidenceDigest"),
    ("candidates/discovery/resource-estimates.json", "resourceEstimateDigest"),
    ("candidates/discovery/exclusions.json", "exclusionDigest"),
    ("candidates/discovery/shortlist.json", "shortlistDigest"),
    ("candidates/discovery/finalist-recommendation.json", "finalistRecommendationDigest"),
    (
        "candidates/authorization/acquisition-review-prerequisites.json",
        "acquisitionReviewPrerequisitesDigest",
    ),
)


def test_committed_review_matches_the_sealed_builder() -> None:
    document = load_track12_implementation_review()
    assert document == build_track12_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert document["reviewDate"] == "2026-12-03"
    assert document["reviewAuthority"] == "PatchPilot Principal Systems Architect"
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["sessionId"] == "intelligence-track-12"
    assert document["discoveryDisposition"] == "one-finalist-recommended-for-acquisition-review"
    assert document["governanceVersion"] == "response-contract-governance-1.0.0"
    assert document["sourceRetrievalDate"] == "2026-12-02"
    assert document["landscapeCandidateCount"] == 2
    assert document["exclusionsPreserved"] is True
    assert document["shortlistCount"] == 2
    assert document["recommendedFinalistCount"] == 1
    assert document["maximumLandscapeCandidates"] == 8
    assert document["maximumShortlistEntries"] == 3
    assert document["maximumFinalists"] == 1
    assert document["acquisitionAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["selected"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["pinnedRuntimeVersionVerified"] is False
    assert document["acquisitionAttempt"] == "not-created"
    assert document["externalCacheMutation"] is False
    assert document["modelPayloadDownloaded"] is False
    assert document["runtimePayloadDownloaded"] is False
    assert document["conversionPerformed"] is False
    assert document["quantizationPerformed"] is False
    assert document["candidateExecuted"] is False
    assert document["estimatesAreObserved"] is False
    assert "track12-implementation-review-validation" in VALIDATION
    assert all("execute" not in name for name in VALIDATION)
    assert SCHEMA_NAME == "track12-implementation-review"


def test_finalist_and_shortlist_stay_distinct() -> None:
    document = load_track12_implementation_review()
    finalist = document["recommendedFinalist"]
    second = document["secondShortlistIdentity"]
    fp32 = document["fp32Exclusion"]
    assert finalist["publisher"] == "HuggingFaceTB"
    assert finalist["repository"] == "HuggingFaceTB/SmolLM3-3B-ONNX"
    assert finalist["revision"] == "583cadea149c60c0a737786f61ace5775e165d99"
    assert finalist["precision"] == "q4"
    assert finalist["artifactFormat"] == "onnx"
    assert finalist["graphPath"] == "onnx/model_q4.onnx"
    assert finalist["externalDataPath"] == "onnx/model_q4.onnx_data"
    assert finalist["discoveryScore"] == 94
    assert finalist["licenseOutcome"] == "compatible"
    assert finalist["preAcquisitionOutcome"] == "requires-empirical-screening"
    assert finalist["artifactSupport"] == "official-ready"
    assert finalist["artifactCeilingStatus"] == "within-ceiling"
    assert finalist["memoryClass"] == "plausibly-within-ceiling"
    assert finalist["remoteCode"] == "not-required"
    assert finalist["hostedInferenceRequired"] is False
    assert finalist["conversionRequired"] is False
    assert finalist["acquisitionAuthorized"] is False
    assert finalist["selected"] is False
    assert second["precision"] == "fp16"
    assert second["discoveryScore"] == 93
    assert second["revision"] == finalist["revision"]
    assert second["selected"] is False
    assert second["distinctFromRecommendedFinalist"] is True
    assert second["normalizedIdentity"] != finalist["normalizedIdentity"]
    assert fp32["precision"] == "fp32"
    assert fp32["graphPlusExternalDataBytes"] == FP32_GRAPH_PLUS_EXTERNAL_DATA_BYTES
    assert fp32["logicalArtifactCeilingBytes"] == ARTIFACT_CAP == 8_589_934_592
    assert fp32["graphPlusExternalDataBytes"] > ARTIFACT_CAP
    screen = document["structuredOutputInterpretation"]
    assert screen["officialToolCallingIsPositivePreAcquisitionEvidence"] is True
    assert screen["establishesModelNativeCompliance"] is False
    assert screen["providerOrRuntimeConstraintEqualsModelCompliance"] is False
    assert screen["passThreshold"] == "six-of-six"
    assert screen["passRequiresSchemaValidResponses"] == 6
    assert screen["oneCandidateOutputSchemaFailureIsMandatoryFailure"] is True
    assert [item["sequence"] for item in document["unresolvedPrerequisites"]] == list(range(1, 11))
    assert all(item["satisfied"] is False for item in document["unresolvedPrerequisites"])


def test_cited_records_and_historical_authority_stay_sealed() -> None:
    root = repo_root()
    future_path = root / "candidates/authorization/future-discovery-prerequisites.json"
    review_path = root / "candidates/authorization/track11a-implementation-review.json"
    before_future = future_path.read_bytes()
    before_review = review_path.read_bytes()
    document = load_track12_implementation_review()
    for relative, field in _CITED:
        loaded = json.loads((root / relative).read_text(encoding="utf-8"))
        payload = {key: value for key, value in loaded.items() if key != "identityDigest"}
        assert loaded["identityDigest"] == document[field]
        assert sha256_text(canonical_dumps(payload)) == document[field]
    future = json.loads(before_future)
    assert future["discoveryBegun"] is False
    assert future["sessionId"] == "intelligence-track-11a"
    assert future["identityDigest"] == FUTURE_DISCOVERY_PREREQUISITES_DIGEST
    historical = json.loads(before_review)
    assert historical["discoveryBegun"] is False
    assert historical["reviewDigest"] == TRACK11A_REVIEW_DIGEST
    assert review_digest(historical) == TRACK11A_REVIEW_DIGEST
    assert future_path.read_bytes() == before_future
    assert review_path.read_bytes() == before_review
    narrative = (root / "docs/provenance/track12-implementation-review.md").read_text(
        encoding="utf-8"
    )
    assert document["reviewDigest"] not in narrative
    assert "review_digest" in narrative
    assert "ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW" in narrative


def test_hand_edited_digest_is_rejected() -> None:
    document = build_track12_implementation_review()
    document["reviewDigest"] = "0" * 64
    with pytest.raises(MeasurementError) as caught:
        require_track12_review(document)
    assert caught.value.code == "review-digest"
