"""Candidate rejection disposition tests."""

import json
from typing import Any, cast

import pytest

from patchpilot_intelligence_evals.candidate_rejection_disposition import (
    DISPOSITION_TOKENS,
    REJECTION_REASONS,
    SCHEMA_ID,
    SCHEMA_NAME,
    SEALED_DISPOSITION,
    SEALED_REJECTION_REASON,
    build_candidate_rejection_disposition,
    load_candidate_rejection_disposition,
    require_candidate_rejection_disposition,
    validate_candidate_rejection_disposition,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

_RECORD = "candidates/authorization/candidate-rejection-disposition.json"
_PLAN = "candidates/authorization/schema-diagnostic-plan.json"
_UNSEALED = (
    "further-evidence-required",
    "blocked-by-unresolved-authority",
    "evaluation-program-closed-no-selection",
)


def _schema() -> dict[str, Any]:
    loaded = json.loads(
        (repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json").read_text(encoding="utf-8")
    )
    if not isinstance(loaded, dict):
        raise AssertionError
    return cast(dict[str, Any], loaded)


def test_withheld_record_matches_builder() -> None:
    document = load_candidate_rejection_disposition()
    assert document == build_candidate_rejection_disposition()
    assert document["candidateDisposition"] == SEALED_DISPOSITION
    assert document["rejectionReason"] == SEALED_REJECTION_REASON
    assert document["mandatoryCriterion"] is False
    assert document["mandatoryFailureSupported"] is False
    assert document["criterionApplicable"] is True
    assert document["soleBasisUncalibratedPercentageGate"] is False
    assert document["weightedScore"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["furtherExecutionAuthorized"] is False
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["installationAuthorized"] is False
    assert document["automaticCandidateRejection"] is False
    assert document["authorizesRejection"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["rejectionClaimMade"] is False
    assert document["rejectionWouldMeanProgramRemovalOnly"] is True
    assert document["planDisposition"] == "consumed"
    assert document["planReusable"] is False
    assert document["historicalPlansReusable"] is False
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["futurePlanDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    plan = json.loads((repo_root() / _PLAN).read_text(encoding="utf-8"))
    assert plan["executionStatus"] == "not-executed"
    assert plan["realModelExecuted"] is False
    text = (repo_root() / _RECORD).read_text(encoding="utf-8")
    assert "candidate-rejected" not in text
    assert "systematic-response-schema-failure" not in text
    for marker in ("/home/", "/var/", "http://", "https://"):
        assert marker not in text


def test_schema_accepts_every_disposition_token() -> None:
    schema = _schema()
    assert schema["$id"] == SCHEMA_ID
    assert schema["additionalProperties"] is False
    properties = schema["properties"]
    assert isinstance(properties, dict)
    assert properties["candidateDisposition"]["enum"] == list(DISPOSITION_TOKENS)
    assert properties["rejectionReason"]["enum"] == list(REJECTION_REASONS)
    document = build_candidate_rejection_disposition()
    for token in DISPOSITION_TOKENS:
        mutated = dict(document)
        mutated["candidateDisposition"] = token
        validate_candidate_rejection_disposition(mutated)
        assert mutated["weightedScore"] is None
        assert mutated["qualifyingCandidate"] is False
        assert mutated["qualifyingCandidateCount"] == 0
        assert mutated["selectionOutcome"] == "no-selection"
        assert mutated["furtherExecutionAuthorized"] is False
        assert mutated["calibrationStatus"] == "not-approved"
        assert mutated["comparisonWinner"] is None
        assert mutated["productionReady"] is False
        assert mutated["installationAuthorized"] is False
        assert mutated["currentExecutionAuthority"] is False


def test_rejection_without_conjunction_is_unsupported() -> None:
    document = build_candidate_rejection_disposition()
    document["candidateDisposition"] = "candidate-rejected"
    document["rejectionReason"] = "systematic-response-schema-failure"
    with pytest.raises(MeasurementError) as caught:
        require_candidate_rejection_disposition(document)
    assert caught.value.code == "unsupported-rejection"
    assert document["mandatoryFailureSupported"] is False
    assert document["mandatoryCriterion"] is False


def test_synthetic_conjunction_is_not_written() -> None:
    path = repo_root() / _RECORD
    before = path.read_bytes()
    document = build_candidate_rejection_disposition()
    document["candidateDisposition"] = "candidate-rejected"
    document["rejectionReason"] = "systematic-response-schema-failure"
    document["mandatoryCriterion"] = True
    document["criterionApplicable"] = True
    document["thresholdPrecommitted"] = True
    document["thresholdMet"] = True
    document["completedRuns"] = 6
    document["qualifyingCandidateOutputFailures"] = 6
    document["affectedCategories"] = 6
    document["schemaValidResponses"] = 0
    document["unresolvedResponses"] = 0
    document["infrastructureFailures"] = 0
    document["authorityConflict"] = False
    document["soleBasisUncalibratedPercentageGate"] = False
    require_candidate_rejection_disposition(document)
    assert path.read_bytes() == before
    assert b"candidate-rejected" not in before
    assert b"systematic-response-schema-failure" not in before
    sealed = load_candidate_rejection_disposition()
    assert sealed["candidateDisposition"] == SEALED_DISPOSITION
    assert sealed["rejectionReason"] == SEALED_REJECTION_REASON
    assert sealed["mandatoryFailureSupported"] is False


def test_uncalibrated_gate_basis_is_unsupported() -> None:
    document = build_candidate_rejection_disposition()
    document["candidateDisposition"] = "candidate-rejected"
    document["rejectionReason"] = "systematic-response-schema-failure"
    document["mandatoryCriterion"] = True
    document["soleBasisUncalibratedPercentageGate"] = True
    with pytest.raises(MeasurementError) as caught:
        require_candidate_rejection_disposition(document)
    assert caught.value.code == "unsupported-rejection"


def test_other_dispositions_do_not_score_or_authorize_execution() -> None:
    document = build_candidate_rejection_disposition()
    for token in _UNSEALED:
        mutated = dict(document)
        mutated["candidateDisposition"] = token
        validate_candidate_rejection_disposition(mutated)
        assert mutated["weightedScore"] is None
        assert mutated["qualifyingCandidateCount"] == 0
        assert mutated["furtherExecutionAuthorized"] is False
        assert mutated["currentExecutionAuthority"] is False
        assert mutated["selectionOutcome"] == "no-selection"
        with pytest.raises(MeasurementError) as caught:
            require_candidate_rejection_disposition(mutated)
        assert caught.value.code == "contradictory-authority"


def test_withheld_systematic_reason_is_unsupported() -> None:
    document = build_candidate_rejection_disposition()
    document["rejectionReason"] = "systematic-response-schema-failure"
    with pytest.raises(MeasurementError) as caught:
        require_candidate_rejection_disposition(document)
    assert caught.value.code == "unsupported-rejection"


def test_schema_rejects_frozen_score_and_authority_drift() -> None:
    document = build_candidate_rejection_disposition()
    mutations: tuple[tuple[str, object], ...] = (
        ("weightedScore", 0),
        ("qualifyingCandidate", True),
        ("qualifyingCandidateCount", 1),
        ("furtherExecutionAuthorized", True),
        ("calibrationStatus", "approved"),
        ("comparisonWinner", "candidate"),
        ("productionReady", True),
        ("installationAuthorized", True),
        ("automaticCandidateRejection", True),
        ("authorizesRejection", True),
        ("currentExecutionAuthority", True),
        ("selectionOutcome", "selected"),
        ("mandatoryFailureSupported", True),
    )
    for key, value in mutations:
        mutated = dict(document)
        mutated[key] = value
        with pytest.raises(SchemaValidationError):
            validate_candidate_rejection_disposition(mutated)
    unknown = dict(document)
    unknown["candidateDisposition"] = "rejected"
    with pytest.raises(SchemaValidationError):
        validate_candidate_rejection_disposition(unknown)
    extra = dict(document)
    extra["addedField"] = False
    with pytest.raises(SchemaValidationError):
        validate_candidate_rejection_disposition(extra)
