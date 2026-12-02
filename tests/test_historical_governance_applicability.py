"""Historical governance applicability tests. Track 11 stays unread for writing."""

import json
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.historical_governance_applicability import (
    TRACK11_REVIEW_DIGEST,
    adopts_new_criterion,
    applicability,
    build_historical_governance_applicability,
    combine_governance,
    load_historical_governance_applicability,
    require_historical_governance_applicability,
    retroactive_rejection_permitted,
    validate_historical_governance_applicability,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

_TRACK11 = "candidates/authorization/track11-implementation-review.json"
_SCHEMA = "schemas/historical-governance-applicability.schema.json"
_FORBIDDEN = (
    "..",
    "/Users/",
    "/home/",
    "/var/",
    "AKIA",
    "InferenceSession",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "http://",
    "https://",
    "onnxruntime",
)


def _reseal(document: dict[str, Any], **changes: Any) -> dict[str, Any]:
    updated = dict(document)
    updated.update(changes)
    payload = {key: value for key, value in updated.items() if key != "identityDigest"}
    updated["identityDigest"] = sha256_text(canonical_dumps(payload))
    return updated


def test_current_candidate_preserved() -> None:
    document = load_historical_governance_applicability()
    review = json.loads((repo_root() / _TRACK11).read_text(encoding="utf-8"))
    assert document["candidateModelId"] == "LiquidAI/LFM2.5-1.2B-Instruct"
    assert document["candidateModelId"] == review["candidateModelId"]
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["candidateDisposition"] == review["candidateDisposition"]
    assert document["candidateRejected"] is False
    assert document["mandatoryCriterionOnTrack11Record"] is False
    assert document["mandatoryCriterionOnTrack11Record"] is review["mandatoryCriterion"]
    assert document["mandatoryCriteriaIncludeSchemaConformance"] is False
    assert document["historicalEvidenceUnchanged"] is True
    assert document["noGrandfatheredCandidateGainsEligibility"] is True
    assert document["prospectiveGovernanceAppliesToCurrentCandidate"] is False
    assert document["track11RecordChanged"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["epochBeforeMerge"] == "historical-criteria"
    assert applicability("before-track-11a-merge") == "historical-criteria"
    assert adopts_new_criterion("before-track-11a-merge") is False


def test_future_candidate_applicability() -> None:
    assert applicability("after-track-11a-merge") == "prospective-governance"
    assert adopts_new_criterion("after-track-11a-merge") is True
    document = build_historical_governance_applicability()
    assert document["applicability"] == "prospective-after-track-11a-merge"
    assert document["effectiveBoundary"] == "prospective-after-track-11a-merge"
    assert document["epochAfterMerge"] == "prospective-governance"
    assert document["governanceVersion"] == "response-contract-governance-1.0.0"
    assert document["governanceDisposition"] == (
        "response-contract-compatibility-adopted-as-mandatory"
    )
    assert document["effectiveRepositoryState"] == "not-merged"
    with pytest.raises(MeasurementError) as unknown:
        applicability("during-merge")
    assert unknown.value.code == "contradictory-authority"
    with pytest.raises(MeasurementError) as historical:
        applicability("historical-criteria")
    assert historical.value.code == "contradictory-authority"


def test_mixed_version_prohibition() -> None:
    version = "response-contract-governance-1.0.0"
    assert combine_governance([version]) is True
    assert combine_governance([version, version]) is True
    assert combine_governance([version, "historical-criteria"]) is False
    assert combine_governance(["historical-criteria", version]) is False
    assert combine_governance(["historical-criteria"]) is False
    assert combine_governance([]) is False
    document = build_historical_governance_applicability()
    assert document["governanceVersion"] == version
    assert document["mixedGovernanceVersionsProhibited"] is True
    assert document["mixedProtocolIdentitiesCombinable"] is False


def test_retroactive_rejection_rejected() -> None:
    assert retroactive_rejection_permitted() is False
    document = build_historical_governance_applicability()
    assert document["retroactiveApplicationProhibited"] is True
    assert document["retroactiveRejectionPermitted"] is False
    assert document["retroactiveRejectionPerformed"] is False
    assert document["candidateRejected"] is False
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    rejected = _reseal(document, retroactiveRejectionPermitted=True)
    with pytest.raises(MeasurementError) as caught:
        require_historical_governance_applicability(rejected)
    assert caught.value.code == "contradictory-authority"
    with pytest.raises(SchemaValidationError):
        validate_historical_governance_applicability(rejected)
    performed = _reseal(document, retroactiveRejectionPerformed=True, candidateRejected=True)
    with pytest.raises(MeasurementError) as performed_error:
        require_historical_governance_applicability(performed)
    assert performed_error.value.code == "contradictory-authority"


def test_track11_file_unchanged() -> None:
    path = repo_root() / _TRACK11
    before = path.read_bytes()
    loaded = json.loads(before)
    assert loaded["reviewDigest"] == TRACK11_REVIEW_DIGEST
    assert TRACK11_REVIEW_DIGEST == (
        "3e3270bc4fe284c29a302e5dc547ad17472219b48cfd03032c748098a9efd967"
    )
    assert loaded["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert loaded["verdict"] == "CANDIDATE REJECTION WITHHELD"
    assert loaded["candidateDisposition"] == "candidate-rejection-withheld"
    assert loaded["mandatoryCriterion"] is False
    assert loaded["mandatoryCriteriaIncludeSchemaConformance"] is False
    document = build_historical_governance_applicability()
    assert document["track11ReviewDigest"] == loaded["reviewDigest"]
    assert document["track11ReviewStatus"] == loaded["reviewStatus"]
    assert document["track11Verdict"] == loaded["verdict"]
    assert document["track11RecordChanged"] is False
    assert path.read_bytes() == before


def test_no_operational_plan() -> None:
    document = load_historical_governance_applicability()
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["installationAuthorized"] is False
    assert document["productionReady"] is False
    assert document["cleanupAuthorizationStatus"] == "not-authorized"
    assert document["selectionOutcome"] == "no-selection"
    text = json.dumps(document)
    for marker in _FORBIDDEN:
        assert marker not in text
    assert document["candidateModelId"] == "LiquidAI/LFM2.5-1.2B-Instruct"


def test_record_matches_builder(monkeypatch: pytest.MonkeyPatch) -> None:
    document = load_historical_governance_applicability()
    assert document == build_historical_governance_applicability()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    validate_historical_governance_applicability(document)
    schema = json.loads((repo_root() / _SCHEMA).read_text(encoding="utf-8"))
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == (
        "urn:patchpilot-intelligence-evals:schema:historical-governance-applicability:v1"
    )
    assert schema["additionalProperties"] is False
    assert schema["required"] == sorted(schema["properties"])
    assert set(document) == set(schema["properties"])
    assert len(document) == 54
    assert document["screenRunCount"] == 6
    assert document["passThreshold"] == "six-of-six"
    assert document["oneFailureDisqualifying"] is True
    assert document["onlyCandidateOutputEstablishesMandatoryFailure"] is True
    assert document["candidateFailureDistinctFromInfrastructureFailure"] is True
    assert document["officialEvidenceDistinctFromEmpiricalEvidence"] is True
    assert document["officialEvidenceEstablishesObservedSchemaCompatibility"] is False
    assert document["protocolIdentityRequired"] is True
    assert document["authorizedUseCase"] == "finding-explanation-assistant"
    assert document["schemaVersion"] == "1.0.0"
    assert document["sessionId"] == "intelligence-track-11a"
    assert document["blockedOutcomes"] == [
        "screen-blocked-by-infrastructure",
        "screen-blocked-by-security",
    ]
    assert document["unresolvedOutcomes"] == ["screen-incomplete", "screen-unresolved"]
    assert document["failureAuthorities"] == [
        "candidate-output",
        "adapter",
        "protocol",
        "evaluator",
        "measurement-infrastructure",
        "security-boundary",
        "unresolved",
    ]
    corrupted = dict(document)
    corrupted["identityDigest"] = "0" * 64
    with pytest.raises(MeasurementError) as digest_error:
        require_historical_governance_applicability(corrupted)
    assert digest_error.value.code == "contradictory-authority"
    original = Path.read_text

    def read_text(
        self: Path,
        encoding: str | None = None,
        errors: str | None = None,
    ) -> str:
        if self.name == "historical-governance-applicability.json":
            return "{}"
        return original(self, encoding=encoding, errors=errors)

    monkeypatch.setattr(Path, "read_text", read_text)
    with pytest.raises(MeasurementError) as drift:
        load_historical_governance_applicability()
    assert drift.value.code == "record-drift"


def test_weighted_score_null() -> None:
    document = load_historical_governance_applicability()
    assert document["weightedScore"] is None
    assert document["comparisonWinner"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["productionReady"] is False
