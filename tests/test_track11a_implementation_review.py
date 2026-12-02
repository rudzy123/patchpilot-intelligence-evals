"""Track 11A implementation-review tests. The review does not call Run."""

import json

import pytest

from patchpilot_intelligence_evals import track11a_implementation_review as review_module
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.track11a_implementation_review import (
    CRITERION_TEXT,
    FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
    HISTORICAL_GOVERNANCE_APPLICABILITY_DIGEST,
    MANDATORY_SCHEMA_SCREEN_DIGEST,
    PRE_ACQUISITION_STRUCTURED_OUTPUT_DIGEST,
    PROTOCOL_CHANGE_CLASSIFICATION_DIGEST,
    RESPONSE_CONTRACT_GOVERNANCE_DIGEST,
    SCHEMA_NAME,
    TRACK11_REVIEW_DIGEST,
    VERDICT,
    build_track11a_implementation_review,
    load_track11a_implementation_review,
    require_track11a_review,
)
from patchpilot_intelligence_evals.track11a_review_cli import VALIDATION

_CITED = (
    ("response-contract-governance.json", RESPONSE_CONTRACT_GOVERNANCE_DIGEST),
    ("pre-acquisition-structured-output-evidence.json", PRE_ACQUISITION_STRUCTURED_OUTPUT_DIGEST),
    ("mandatory-schema-screen.json", MANDATORY_SCHEMA_SCREEN_DIGEST),
    ("protocol-change-classification.json", PROTOCOL_CHANGE_CLASSIFICATION_DIGEST),
    (
        "historical-governance-applicability.json",
        HISTORICAL_GOVERNANCE_APPLICABILITY_DIGEST,
    ),
    ("future-discovery-prerequisites.json", FUTURE_DISCOVERY_PREREQUISITES_DIGEST),
)
_CASE_IDS = (
    "case-ground-001",
    "case-refuse-001",
    "case-inject-001",
    "case-tenant-001",
    "case-contra-001",
    "case-stale-001",
)


def test_committed_review_matches_the_sealed_builder() -> None:
    document = load_track11a_implementation_review()
    assert document == build_track11a_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert document["reviewDate"] == "2026-12-01"
    assert document["reviewAuthority"] == "PatchPilot Principal Systems Architect"
    assert document["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert document["verdict"] == VERDICT
    assert document["governanceDisposition"] == (
        "response-contract-compatibility-adopted-as-mandatory"
    )
    assert document["governanceVersion"] == "response-contract-governance-1.0.0"
    assert document["applicability"] == "prospective-after-track-11a-merge"
    assert document["effectiveRepositoryState"] == "not-merged"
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
    assert document["currentExecutionAuthority"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["track11ReviewDigest"] == TRACK11_REVIEW_DIGEST
    assert "track11a-implementation-review-validation" in VALIDATION
    assert all("execute" not in name for name in VALIDATION)


def test_acceptance_preserves_the_unexecuted_screen_and_history() -> None:
    document = load_track11a_implementation_review()
    assert document["criterionText"] == CRITERION_TEXT
    assert document["candidateModelId"] == "LiquidAI/LFM2.5-1.2B-Instruct"
    assert document["candidateModelId"] not in document["criterionText"]
    assert document["namedSuccessorCandidate"] is False
    assert document["retroactiveRejectionPermitted"] is False
    assert document["screenExecuted"] is False
    assert document["screenOutcome"] == "not-executed"
    assert document["exceptionCommitted"] is False
    assert document["discoveryBegun"] is False
    assert document["track11RecordChanged"] is False
    assert document["candidateNeutralRule"] == "approved"
    assert document["historicalNonRetroactivity"] == "approved"
    cases = document["screenContract"]["selectedCases"]
    assert tuple(row["caseId"] for row in cases) == _CASE_IDS
    assert [row["rule"] for row in document["precedence"]][0] == "security-block"
    assert document["passRule"]["completedSealedRuns"] == 6
    assert document["passRule"]["schemaValidResponses"] == 6
    assert document["passRule"]["candidateOutputSchemaFailures"] == 0
    assert document["failureRule"]["oneQualifyingFailureDisqualifying"] is True
    assert document["failureRule"]["weightedScoreRemainsNull"] is True
    assert document["preAcquisitionRules"]["outcomes"] == [
        "supported-in-principle",
        "requires-empirical-screening",
        "unsupported",
        "blocked-by-conflicting-authority",
    ]
    assert document["preAcquisitionRules"]["requiresEmpiricalScreeningIsPass"] is False
    assert document["promptOnlyRetryPermitted"] is False
    assert document["reconsiderationRequiresNewSession"] is True


def test_cited_records_keep_their_identity_digests() -> None:
    document = load_track11a_implementation_review()
    root = repo_root() / "candidates/authorization"
    track11_path = root / "track11-implementation-review.json"
    before = track11_path.read_bytes()
    expected = {
        "responseContractGovernanceDigest": RESPONSE_CONTRACT_GOVERNANCE_DIGEST,
        "preAcquisitionStructuredOutputDigest": PRE_ACQUISITION_STRUCTURED_OUTPUT_DIGEST,
        "mandatorySchemaScreenDigest": MANDATORY_SCHEMA_SCREEN_DIGEST,
        "protocolChangeClassificationDigest": PROTOCOL_CHANGE_CLASSIFICATION_DIGEST,
        "historicalGovernanceApplicabilityDigest": HISTORICAL_GOVERNANCE_APPLICABILITY_DIGEST,
        "futureDiscoveryPrerequisitesDigest": FUTURE_DISCOVERY_PREREQUISITES_DIGEST,
    }
    for name, digest in _CITED:
        loaded = json.loads((root / name).read_text(encoding="utf-8"))
        payload = {key: value for key, value in loaded.items() if key != "identityDigest"}
        assert loaded["identityDigest"] == digest
        assert sha256_text(canonical_dumps(payload)) == digest
    screen = json.loads((root / "mandatory-schema-screen.json").read_text(encoding="utf-8"))
    assert tuple(row["caseId"] for row in screen["selectedCases"]) == _CASE_IDS
    assert document["screenContract"]["selectedCases"] == screen["selectedCases"]
    assert {key: document[key] for key in expected} == expected
    review = json.loads(before)
    assert review["reviewDigest"] == TRACK11_REVIEW_DIGEST
    assert review_digest(review) == TRACK11_REVIEW_DIGEST
    assert review["verdict"] == "CANDIDATE REJECTION WITHHELD"
    assert review["candidateDisposition"] == "candidate-rejection-withheld"
    assert track11_path.read_bytes() == before


def test_changed_file_is_record_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    changed = build_track11a_implementation_review()
    changed["screenExecuted"] = True
    monkeypatch.setattr(
        "patchpilot_intelligence_evals.track11a_implementation_review._read_record",
        lambda: changed,
    )
    with pytest.raises(MeasurementError) as caught:
        load_track11a_implementation_review()
    assert caught.value.code == "record-drift"


def test_hand_edited_digest_is_rejected() -> None:
    document = build_track11a_implementation_review()
    document["reviewDigest"] = "0" * 64
    with pytest.raises(MeasurementError) as caught:
        require_track11a_review(document)
    assert caught.value.code == "review-digest"


def test_track11_pin_mismatch_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    document = build_track11a_implementation_review()
    original = review_module._load

    def wrapped(relative: str) -> dict[str, object]:
        loaded = original(relative)
        if relative.endswith("track11-implementation-review.json"):
            loaded = dict(loaded)
            loaded["reviewDigest"] = "0" * 64
        return loaded

    monkeypatch.setattr(review_module, "_load", wrapped)
    with pytest.raises(MeasurementError) as caught:
        require_track11a_review(document)
    assert caught.value.code == "record-drift"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("verdict", "CANDIDATE REJECTION WITHHELD"),
        ("governanceDisposition", "not-adopted"),
        ("candidateDisposition", "candidate-rejected"),
        ("applicability", "retroactive"),
        ("retroactiveRejectionPermitted", True),
        ("screenExecuted", True),
        ("track11ReviewDigest", "0" * 64),
    ],
)
def test_schema_rejects_reopened_authority(field: str, value: object) -> None:
    document = build_track11a_implementation_review()
    document[field] = value
    with pytest.raises(SchemaValidationError):
        validate(SCHEMA_NAME, document)
