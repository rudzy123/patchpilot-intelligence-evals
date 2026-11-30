"""Track 11 implementation-review tests. The review does not call Run."""

import json

import pytest

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.track11_implementation_review import (
    CANDIDATE_LIFECYCLE_CLOSEOUT_DIGEST,
    CANDIDATE_REJECTION_DISPOSITION_DIGEST,
    EVALUATION_INFRASTRUCTURE_REUSE_DIGEST,
    FUTURE_CANDIDATE_ROADMAP_DIGEST,
    MANDATORY_SUITABILITY_FAILURE_DIGEST,
    PLAN_DIGEST,
    REJECTED_ARTIFACT_RETENTION_DIGEST,
    SCHEMA_NAME,
    TRACK10A_REVIEW_DIGEST,
    build_track11_implementation_review,
    load_track11_implementation_review,
    require_track11_review,
)

_CITED = (
    ("mandatory-suitability-failure.json", MANDATORY_SUITABILITY_FAILURE_DIGEST),
    ("candidate-rejection-disposition.json", CANDIDATE_REJECTION_DISPOSITION_DIGEST),
    ("candidate-lifecycle-closeout.json", CANDIDATE_LIFECYCLE_CLOSEOUT_DIGEST),
    ("rejected-artifact-retention.json", REJECTED_ARTIFACT_RETENTION_DIGEST),
    ("evaluation-infrastructure-reuse.json", EVALUATION_INFRASTRUCTURE_REUSE_DIGEST),
    ("future-candidate-roadmap.json", FUTURE_CANDIDATE_ROADMAP_DIGEST),
)


def test_committed_review_matches_the_sealed_builder() -> None:
    document = load_track11_implementation_review()
    assert document == build_track11_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert document["reviewDate"] == "2026-11-30"
    assert document["reviewAuthority"] == "PatchPilot Principal Systems Architect"
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == "CANDIDATE REJECTION WITHHELD"
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["candidateRejected"] is False
    assert document["qualifyingCandidate"] is False
    assert document["weightedScore"] is None
    assert document["qualifyingCandidateCount"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["furtherExecutionAuthorized"] is False
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["installationAuthorized"] is False
    assert document["episodeState"] == "closed"
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["currentExecutionAuthority"] is False
    assert document["planDigest"] == PLAN_DIGEST
    assert document["track10aReviewDigest"] == TRACK10A_REVIEW_DIGEST


def test_withholding_preserves_the_six_run_failure_counts() -> None:
    document = load_track11_implementation_review()
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["diagnosticConclusion"] == "systematic-schema-failure-established"
    assert document["completedSealedRuns"] == 6
    assert document["qualifyingCandidateOutputSchemaFailureCount"] == 6
    assert document["distinctAffectedCategories"] == 6
    assert document["schemaValidCount"] == 0
    assert document["unresolvedCount"] == 0
    assert document["infrastructureFailureCount"] == 0
    assert document["thresholdMet"] is True
    assert document["realModelExecuted"] is True
    assert document["responseShapeConsistency"] == "divergent"
    assert document["failureAuthority"] == "candidate-output"
    failures = document["qualifyingFailures"]
    assert len(failures) == 6
    assert {row["failureAuthority"] for row in failures} == {"candidate-output"}
    assert len({row["category"] for row in failures}) == 6


def test_cited_decision_records_keep_their_identity_digests() -> None:
    document = load_track11_implementation_review()
    root = repo_root() / "candidates/authorization"
    expected = {
        "mandatorySuitabilityFailureDigest": MANDATORY_SUITABILITY_FAILURE_DIGEST,
        "candidateRejectionDispositionDigest": CANDIDATE_REJECTION_DISPOSITION_DIGEST,
        "candidateLifecycleCloseoutDigest": CANDIDATE_LIFECYCLE_CLOSEOUT_DIGEST,
        "rejectedArtifactRetentionDigest": REJECTED_ARTIFACT_RETENTION_DIGEST,
        "evaluationInfrastructureReuseDigest": EVALUATION_INFRASTRUCTURE_REUSE_DIGEST,
        "futureCandidateRoadmapDigest": FUTURE_CANDIDATE_ROADMAP_DIGEST,
    }
    for name, digest in _CITED:
        loaded = json.loads((root / name).read_text(encoding="utf-8"))
        assert loaded["identityDigest"] == digest
    assert {key: document[key] for key in expected} == expected
    reason = document["authorityReason"]
    assert reason["mandatoryEligibilityIncludesResponseSchemaConformance"] is False
    assert reason["percentageMetrics"] is False
    assert reason["promotionGateAttempt"] is False
    assert reason["diagnosticMeasuredPercentageGate"] is False
    assert reason["automaticRejectionProhibited"] is True
    assert reason["newAuthorityExistedBeforeObservation"] is False
    assert document["prospectiveGovernanceAdopted"] is False
    assert document["currentMandatoryAuthorityChanged"] is False
    assert document["mandatoryCriteriaIncludeSchemaConformance"] is False
    assert document["retroactiveRejection"] is False
    assert document["reuseInventory"] == "approved"
    assert document["namedSuccessorCandidate"] is False
    assert document["discoveryPlanCreated"] is False
    assert document["retentionDecision"] == "retain-runtime-and-candidate-temporarily"
    assert document["deletionPerformed"] is False
    assert document["cleanupAuthorizationStatus"] == "not-authorized"
    assert document["cleanupSessionCreated"] is False


def test_changed_file_is_record_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    changed = build_track11_implementation_review()
    changed["completedSealedRuns"] = 0
    monkeypatch.setattr(
        "patchpilot_intelligence_evals.track11_implementation_review._read_record",
        lambda: changed,
    )
    with pytest.raises(MeasurementError) as caught:
        load_track11_implementation_review()
    assert caught.value.code == "record-drift"


def test_hand_edited_digest_is_rejected() -> None:
    document = build_track11_implementation_review()
    document["reviewDigest"] = "0" * 64
    with pytest.raises(MeasurementError) as caught:
        require_track11_review(document)
    assert caught.value.code == "review-digest"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("mandatoryCriterion", True),
        ("candidateDisposition", "candidate-rejected"),
        ("retroactiveRejection", True),
        ("productionReady", True),
    ],
)
def test_schema_rejects_reopened_authority(field: str, value: object) -> None:
    document = build_track11_implementation_review()
    document[field] = value
    with pytest.raises(SchemaValidationError):
        validate(SCHEMA_NAME, document)
