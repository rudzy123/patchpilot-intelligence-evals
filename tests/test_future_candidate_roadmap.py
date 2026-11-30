"""Future-candidate roadmap tests. Synthetic cases stay in memory."""

import json
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.future_candidate_roadmap import (
    BOUNDARY_FIELDS,
    REVIEW_DIGEST,
    ROADMAP_OUTCOMES,
    SEALED_ROADMAP,
    build_future_candidate_roadmap,
    load_future_candidate_roadmap,
    require_future_candidate_roadmap,
    validate_future_candidate_roadmap,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root
from patchpilot_intelligence_evals.track10a_implementation_review import (
    PLAN_DIGEST,
    load_track10a_implementation_review,
)

_UNSEALED = tuple(outcome for outcome in ROADMAP_OUTCOMES if outcome != SEALED_ROADMAP)
_MARKERS = (
    "/home/",
    "/Users/",
    "/var/",
    "http://",
    "https://",
    "InferenceSession",
    "onnxruntime",
    "candidate-rejected",
)


def _schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / "future-candidate-roadmap.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def test_committed_roadmap_seals_discovery_in_principle() -> None:
    document = load_future_candidate_roadmap()
    review = load_track10a_implementation_review()
    assert document == build_future_candidate_roadmap()
    assert document["roadmapOutcome"] == SEALED_ROADMAP
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["authorizesFutureDiscoveryInPrinciple"] is True
    assert document["sessionId"] == "intelligence-track-11"
    assert document["schemaVersion"] == "1.0.0"
    assert document["candidateModelId"] == "LiquidAI/LFM2.5-1.2B-Instruct"
    assert document["candidatePrecision"] == "FP32"
    assert document["runtimeVersionTag"] == "v1.31.1"
    assert document["selectionOutcome"] == "no-selection"
    assert document["weightedScore"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["furtherExecutionAuthorized"] is False
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["installationAuthorized"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["discoveryPlanDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["namedSuccessorCandidate"] is False
    assert document["authorizesAutomaticReopening"] is False
    assert document["authorizesProductionIntegration"] is False
    assert document["authorizesAcquisition"] is False
    assert document["authorizesShadowMode"] is False
    assert document["authorizesPatchPilotIntegration"] is False
    assert document["authorizesRelease"] is False
    assert document["authorizesDeployment"] is False
    assert document["containsExecutionInstructions"] is False
    assert document["nextSession"] == "new-candidate-discovery-session"
    assert document["schemaCompatibilityPassAuthority"] == "empirical-harness"
    assert document["track10aPlanConsumed"] is True
    assert document["track10aPlanReusable"] is False
    assert document["track10aPlanDigest"] == PLAN_DIGEST == review["planDigest"]
    assert document["track10aReviewDigest"] == review["reviewDigest"] == REVIEW_DIGEST
    assert len(BOUNDARY_FIELDS) == 7
    for name in BOUNDARY_FIELDS:
        assert document[name] is True


def test_identity_digest_matches_digest_document() -> None:
    document = build_future_candidate_roadmap()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))


def test_schema_is_closed_and_consts_match_the_record() -> None:
    schema = _schema()
    document = load_future_candidate_roadmap()
    assert schema["$id"] == "urn:patchpilot-intelligence-evals:schema:future-candidate-roadmap:v1"
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])
    assert schema["properties"]["roadmapOutcome"]["enum"] == list(ROADMAP_OUTCOMES)
    assert schema["properties"]["candidateDisposition"]["const"] == "candidate-rejection-withheld"
    for name, definition in schema["properties"].items():
        if "const" in definition:
            assert document[name] == definition["const"]


def test_schema_accepts_every_roadmap_outcome() -> None:
    document = build_future_candidate_roadmap()
    for outcome in ROADMAP_OUTCOMES:
        candidate = dict(document)
        candidate["roadmapOutcome"] = outcome
        validate_future_candidate_roadmap(candidate)


@pytest.mark.parametrize("outcome", _UNSEALED)
def test_unsealed_outcomes_are_unsupported(outcome: str) -> None:
    document = build_future_candidate_roadmap()
    document["roadmapOutcome"] = outcome
    document["authorizesFutureDiscoveryInPrinciple"] = False
    validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "unsupported-roadmap"


def test_program_closure_with_discovery_authorization_is_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["roadmapOutcome"] = "evaluation-program-closed-no-selection"
    document["authorizesFutureDiscoveryInPrinciple"] = True
    validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_discovery_with_plan_digest_is_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["discoveryPlanDigest"] = "a" * 64
    validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_named_successor_is_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["namedSuccessorCandidate"] = True
    validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_automatic_reopening_is_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["authorizesAutomaticReopening"] = True
    validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_production_integration_is_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["authorizesProductionIntegration"] = True
    validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_other_selection_outcome_is_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["selectionOutcome"] = "selected"
    with pytest.raises(SchemaValidationError):
        validate_future_candidate_roadmap(document)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_candidate_rejected_is_outside_the_disposition_const() -> None:
    document = build_future_candidate_roadmap()
    document["candidateDisposition"] = "candidate-rejected"
    with pytest.raises(SchemaValidationError):
        validate_future_candidate_roadmap(document)


@pytest.mark.parametrize("name", BOUNDARY_FIELDS)
def test_discovery_without_a_boundary_is_contradictory(name: str) -> None:
    absent = build_future_candidate_roadmap()
    del absent[name]
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(absent)
    assert caught.value.code == "contradictory-authority"
    false_boundary = build_future_candidate_roadmap()
    false_boundary[name] = False
    validate_future_candidate_roadmap(false_boundary)
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(false_boundary)
    assert caught.value.code == "contradictory-authority"


def test_schema_rejects_unknown_properties() -> None:
    document = build_future_candidate_roadmap()
    document["extra"] = True
    with pytest.raises(SchemaValidationError):
        validate_future_candidate_roadmap(document)


def test_paths_and_secrets_are_contradictory() -> None:
    document = build_future_candidate_roadmap()
    document["discoveryPlanDigest"] = "/home/example"
    with pytest.raises(MeasurementError) as caught:
        require_future_candidate_roadmap(document)
    assert caught.value.code == "contradictory-authority"


def test_record_omits_paths_secrets_and_execution_markers() -> None:
    text = (
        repo_root() / "candidates" / "authorization" / "future-candidate-roadmap.json"
    ).read_text(encoding="utf-8")
    for marker in _MARKERS:
        assert marker not in text


def test_load_rejects_record_drift(tmp_path: Path) -> None:
    destination = tmp_path / "candidates" / "authorization"
    destination.mkdir(parents=True)
    document = build_future_candidate_roadmap()
    document["sessionId"] = "intelligence-track-11-drift"
    (destination / "future-candidate-roadmap.json").write_text(
        json.dumps(document),
        encoding="utf-8",
    )
    with pytest.raises(MeasurementError) as caught:
        load_future_candidate_roadmap(tmp_path)
    assert caught.value.code == "record-drift"
    (destination / "future-candidate-roadmap.json").write_text("[]", encoding="utf-8")
    with pytest.raises(MeasurementError) as caught:
        load_future_candidate_roadmap(tmp_path)
    assert caught.value.code == "record-drift"
