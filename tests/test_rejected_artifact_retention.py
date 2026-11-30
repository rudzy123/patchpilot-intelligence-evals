"""Rejected-artifact retention tests. Synthetic mutations stay in memory."""

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.rejected_artifact_retention import (
    build_rejected_artifact_retention,
    load_rejected_artifact_retention,
    require_rejected_artifact_retention,
)


def test_alternative_a_retains_runtime_and_candidate_temporarily() -> None:
    document = load_rejected_artifact_retention()
    assert document == build_rejected_artifact_retention()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    assert document["selectedAlternative"] == "A"
    assert document["retentionRecommendation"] == "retain-runtime-and-candidate-temporarily"
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["dispositionRecommendation"] == "read-only-and-disposition-frozen"
    assert document["dispositionRecommendationApplied"] is False
    assert document["deletionPerformed"] is False
    assert document["artifactMutationPerformed"] is False
    assert document["rootMutationPerformed"] is False
    assert document["immediateDeletionRequired"] is False
    assert document["executionEligibility"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["retentionIsExecutionAuthority"] is False
    assert document["installationAuthorized"] is False
    assert document["runtimeInstallationStatus"] == "not-installed"
    assert document["offlineArchiveClass"] == "not-approved"
    assert document["futurePlanDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["weightedScore"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["storage"]["logicalInventoryBytes"] == 4717588977
    assert document["storage"]["promotedRuntimeBytes"] == 29684645
    assert document["storage"]["runtimeArchiveBytes"] == 11413655
    assert document["storage"]["retainedLogicalBytes"] == 4758687277
    assert document["storage"]["artifactCapBytes"] == 8589934592
    assert document["storage"]["underCeilingBytes"] == 3831247315
    assert document["storage"]["currentFreeSpaceBytes"] is None
    assert document["storage"]["retentionAcceptability"] == "not-explicitly-recorded"
    assert document["license"]["candidateLicenseName"] == "LFM Open License v1.0"
    assert document["license"]["commercialGrant"] == "restricted"
    assert document["license"]["redistributionGrant"] == "granted"
    assert document["license"]["attributionRequired"] is True
    assert document["license"]["revenueThresholdUsd"] == 10000000
    assert document["license"]["licenseRequiresDeletion"] is False
    assert document["license"]["licenseRequiresRetention"] is False
    assert document["license"]["runtimeLicenseName"] == "MIT"
    assert document["license"]["thirdPartyNoticesFileName"] == "ThirdPartyNotices.txt"
    assert document["license"]["installationAuthorized"] is False
    assert document["license"]["authorizesDeletion"] is False
    assert [row["alternativeId"] for row in document["alternatives"]] == ["A", "B", "C", "D"]
    assert [row["alternativeId"] for row in document["alternatives"] if row["selected"]] == ["A"]


def test_cleanup_stays_withheld() -> None:
    document = load_rejected_artifact_retention()
    assert document["cleanupAuthorizationStatus"] == "not-authorized"
    assert document["cleanupEligibility"] == "in-principle-only"
    assert document["cleanupSession"]["authorizesCleanupSession"] is False
    assert document["cleanupSession"]["inPrincipleOnly"] is True
    assert document["cleanupSession"]["planDigest"] == "not-issued"
    assert document["cleanupSession"]["operatorApproval"] == "not-issued"
    assert document["cleanupSession"]["resultRootState"] == "not-created"
    mutated = build_rejected_artifact_retention()
    mutated["cleanupAuthorizationStatus"] = "authorized"
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(mutated)
    assert caught.value.code == "cleanup-withheld"


def test_license_block_cannot_authorize_installation_or_deletion() -> None:
    installed = build_rejected_artifact_retention()
    installed["license"]["installationAuthorized"] = True
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(installed)
    assert caught.value.code == "license-constraint"
    deleted = build_rejected_artifact_retention()
    deleted["license"]["authorizesDeletion"] = True
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(deleted)
    assert caught.value.code == "license-constraint"
    top_level = build_rejected_artifact_retention()
    top_level["installationAuthorized"] = True
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(top_level)
    assert caught.value.code == "license-constraint"


@pytest.mark.parametrize("index", [0, 1, 2])
def test_deletion_claim_for_retained_attempt_fails(index: int) -> None:
    document = build_rejected_artifact_retention()
    document["attempts"][index]["deletionPerformed"] = True
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(document)
    assert caught.value.code == "deletion-claim"


def test_absolute_path_fails() -> None:
    document = build_rejected_artifact_retention()
    document["futureVerificationNeed"] = "/var/tmp/patchpilot-evals"
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(document)
    assert caught.value.code == "identity"


def test_alternative_d_fails_while_offline_archive_class_is_not_approved() -> None:
    document = build_rejected_artifact_retention()
    assert document["offlineArchiveClass"] == "not-approved"
    document["selectedAlternative"] = "D"
    document["retentionRecommendation"] = "archive-verified-candidate-offline"
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(document)
    assert caught.value.code == "offline-archive"


@pytest.mark.parametrize(
    "recommendation",
    [
        "retain-runtime-clean-candidate-payload",
        "clean-runtime-and-candidate-payloads",
    ],
)
def test_b_and_c_fail_as_the_selected_recommendation(recommendation: str) -> None:
    document = build_rejected_artifact_retention()
    document["retentionRecommendation"] = recommendation
    document["selectedAlternative"] = (
        "B" if recommendation.startswith("retain-runtime-clean") else "C"
    )
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(document)
    assert caught.value.code == "retention-recommendation"


def test_execution_eligibility_true_fails() -> None:
    document = build_rejected_artifact_retention()
    document["executionEligibility"] = True
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(document)
    assert caught.value.code == "execution-eligibility"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("selectionOutcome", "selected"),
        ("calibrationStatus", "approved"),
        ("comparisonWinner", "candidate"),
        ("productionReady", True),
    ],
)
def test_frozen_authority_fails_when_changed(field: str, value: object) -> None:
    document = build_rejected_artifact_retention()
    document[field] = value
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(document)
    assert caught.value.code == "contradictory-authority"


def test_attempt_ids_are_exact() -> None:
    document = load_rejected_artifact_retention()
    assert [row["attemptId"] for row in document["attempts"]] == [
        "rp-c2fe1c88f694fc1e",
        "rt-e791f1518ae46ead",
        "cd-20b7ceee37a62cba",
    ]
    assert [row["retentionStatus"] for row in document["attempts"]] == [
        "retain-verified",
        "retain-quarantined-digest-evidence",
        "retain-temporarily",
    ]
    assert document["runtimeAttemptId"] == "rp-c2fe1c88f694fc1e"
    assert document["archiveAttemptId"] == "rt-e791f1518ae46ead"
    assert document["candidateAttemptId"] == "cd-20b7ceee37a62cba"
    mutated = build_rejected_artifact_retention()
    mutated["attempts"][0]["attemptId"] = "rp-0000000000000000"
    with pytest.raises(MeasurementError) as caught:
        require_rejected_artifact_retention(mutated)
    assert caught.value.code == "attempt-id"
