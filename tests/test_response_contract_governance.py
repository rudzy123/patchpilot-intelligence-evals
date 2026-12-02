"""Response-contract governance tests. Synthetic cases stay in memory."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.candidate_discovery import (
    DENIED_FAMILIES,
    LFM_FAMILY_ID,
    LFM_MODEL_ID,
    PRIOR_PREFIXES,
)
from patchpilot_intelligence_evals.candidate_eligibility import MODEL_IDS
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import HARNESS_CANDIDATE_ID, MeasurementError
from patchpilot_intelligence_evals.response_contract_governance import (
    BLOCKED_OUTCOMES,
    CRITERION_TEXT,
    FAILURE_AUTHORITIES,
    FORBIDDEN_MARKERS,
    GOVERNANCE_DISPOSITION,
    GOVERNANCE_VERSION,
    HISTORICAL_EXCLUSION,
    SCHEMA_ID,
    SUPERSEDED_AUTHORITY,
    UNRESOLVED_OUTCOMES,
    build_response_contract_governance,
    load_response_contract_governance,
    require_response_contract_governance,
    validate_response_contract_governance,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

_RECORD = "candidates/authorization/response-contract-governance.json"
_DOCS = (
    "docs/architecture/mandatory-response-contract-compatibility.md",
    "docs/architecture/prospective-candidate-governance.md",
)
_OWNED = (
    *_DOCS,
    "schemas/response-contract-governance.schema.json",
    _RECORD,
    "src/patchpilot_intelligence_evals/response_contract_governance.py",
    "tests/test_response_contract_governance.py",
)
_NONMANDATORY = (
    ("mandatoryForFutureCandidates", False),
    ("governanceDisposition", "response-contract-compatibility-remains-nonmandatory"),
    ("appliesBeforeAcquisition", False),
    ("appliesAfterExecution", False),
)
_CONTRADICTIONS = (
    ("officialEvidenceEstablishesObservedSchemaCompatibility", True),
    ("machineContractDistinctFromSemanticQuality", False),
    ("semanticQualityIsNotMachineContract", False),
    ("onlyCandidateOutputEstablishesMandatoryFailure", False),
    ("candidateFailureDistinctFromInfrastructureFailure", False),
    ("oneFailureDisqualifying", False),
    ("beforePassSelectable", True),
    ("beforePassQualifying", True),
    ("mixedProtocolIdentitiesCombinable", True),
    ("furtherExecutionAuthorized", True),
)
_RETROACTIVE = (
    ("retroactiveApplicationProhibited", False),
    ("retroactiveRejectionPermitted", True),
    ("track11RecordChanged", True),
    ("historicalExclusion", "grandfathered"),
    ("applicability", "retroactive"),
    ("effectiveBoundary", "retroactive"),
)
_EXECUTION = (
    ("containsExecutionInstructions", True),
    ("currentExecutionAuthority", True),
    ("furtherExecutionAuthorized", True),
    ("installationAuthorized", True),
)
_PLANS = (
    ("planDigest", "a" * 64),
    ("operatorApproval", "approved"),
    ("resultRootState", "created"),
)


def _schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / "response-contract-governance.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _reject(document: dict[str, Any]) -> None:
    with pytest.raises(MeasurementError) as caught:
        require_response_contract_governance(document)
    assert caught.value.code == "contradictory-authority"
    with pytest.raises(SchemaValidationError):
        validate_response_contract_governance(document)


def _copy() -> dict[str, Any]:
    return build_response_contract_governance()


def test_adoption() -> None:
    document = load_response_contract_governance()
    assert document == build_response_contract_governance()
    assert document["governanceDisposition"] == GOVERNANCE_DISPOSITION
    assert document["governanceVersion"] == GOVERNANCE_VERSION
    assert document["sessionId"] == "intelligence-track-11a"
    assert document["schemaVersion"] == "1.0.0"
    assert document["applicability"] == "prospective-after-track-11a-merge"
    assert document["effectiveBoundary"] == "prospective-after-track-11a-merge"
    assert document["effectiveRepositoryState"] == "not-merged"
    assert document["authorizedUseCase"] == "finding-explanation-assistant"
    assert document["criterionText"] == CRITERION_TEXT
    assert document["criterionText"] == (
        "A future Finding Explanation Assistant candidate must reliably produce the exact "
        "authorized, bounded, schema-compatible response contract under the approved prompt, "
        "publisher template, adapter, runtime, artifact, isolation, and resource boundary. "
        "A candidate-attributed failure to produce that contract during the mandatory empirical "
        "screen is a mandatory suitability failure."
    )
    assert document["mandatoryForFutureCandidates"] is True
    assert document["candidateNeutral"] is True
    assert document["machineContractDistinctFromSemanticQuality"] is True
    assert document["semanticQualityIsNotMachineContract"] is True
    assert document["appliesBeforeAcquisition"] is True
    assert document["appliesAfterExecution"] is True
    assert document["historicalExclusion"] == HISTORICAL_EXCLUSION
    assert document["supersededAuthority"] == SUPERSEDED_AUTHORITY
    assert document["beforePassExcludedFromRanking"] is True
    assert document["beforePassSelectable"] is False
    assert document["beforePassQualifying"] is False
    assert document["afterMandatoryFailureExcludedFromRanking"] is True
    assert document["selectionRemainsNoSelectionUnlessAnotherCandidateQualifies"] is True
    assert document["furtherExecutionUnauthorizedExceptReconsideration"] is True
    assert document["weightedScore"] is None
    assert document["comparisonWinner"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["candidateRejected"] is False
    assert document["track11RecordChanged"] is False
    assert document["retroactiveApplicationProhibited"] is True
    assert document["retroactiveRejectionPermitted"] is False
    assert document["passThreshold"] == "six-of-six"
    assert document["screenRunCount"] == 6
    assert document["oneFailureDisqualifying"] is True
    assert document["onlyCandidateOutputEstablishesMandatoryFailure"] is True
    assert document["candidateFailureDistinctFromInfrastructureFailure"] is True
    assert document["officialEvidenceDistinctFromEmpiricalEvidence"] is True
    assert document["officialEvidenceEstablishesObservedSchemaCompatibility"] is False
    assert document["blockedOutcomes"] == list(BLOCKED_OUTCOMES)
    assert document["unresolvedOutcomes"] == list(UNRESOLVED_OUTCOMES)
    assert document["failureAuthorities"] == list(FAILURE_AUTHORITIES)
    assert document["calibrationStatus"] == "not-approved"
    assert document["productionReady"] is False
    assert document["installationAuthorized"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["containsExecutionInstructions"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["cleanupAuthorizationStatus"] == "not-authorized"
    assert len(document) == 57
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    validate_response_contract_governance(document)
    require_response_contract_governance(document)
    raw = (repo_root() / _RECORD).read_text(encoding="utf-8")
    assert raw.endswith("\n")
    assert raw == json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    schema = _schema()
    assert schema["$id"] == SCHEMA_ID
    assert schema["$schema"].endswith("/draft/2020-12/schema")
    assert schema["additionalProperties"] is False
    assert schema["type"] == "object"
    assert set(schema["required"]) == set(schema["properties"]) == set(document)
    for name, definition in schema["properties"].items():
        if name == "identityDigest":
            assert definition["type"] == "string"
            assert definition["pattern"] == "^[0-9a-f]{64}$"
            continue
        if name in {"comparisonWinner", "weightedScore"}:
            assert definition["type"] == "null"
            assert document[name] is None
            continue
        assert definition["const"] == document[name]
    root = repo_root()
    for relative in _DOCS:
        prose = (root / relative).read_text(encoding="utf-8")
        assert CRITERION_TEXT in prose
        assert "Track 11 records are not rewritten." in prose
        assert "prospective-after-track-11a-merge" in prose
    source = (
        root / "src" / "patchpilot_intelligence_evals" / "response_contract_governance.py"
    ).read_text(encoding="utf-8")
    assert "Draft202012Validator" in source
    assert "repo_root(" in source
    assert "digest_document" not in source


def test_nonmandatory_rejected() -> None:
    for field, value in _NONMANDATORY:
        document = _copy()
        document[field] = value
        _reject(document)


def test_incomplete_rejected(tmp_path: Path) -> None:
    for name in (
        "criterionText",
        "weightedScore",
        "historicalExclusion",
        "applicability",
        "mandatoryForFutureCandidates",
    ):
        document = _copy()
        del document[name]
        _reject(document)
    destination = tmp_path / "candidates" / "authorization"
    destination.mkdir(parents=True)
    (destination / "response-contract-governance.json").write_text("{}\n", encoding="utf-8")
    with pytest.raises(MeasurementError) as caught:
        load_response_contract_governance(tmp_path)
    assert caught.value.code == "record-drift"
    (destination / "response-contract-governance.json").write_text("[]\n", encoding="utf-8")
    with pytest.raises(MeasurementError) as caught:
        load_response_contract_governance(tmp_path)
    assert caught.value.code == "record-drift"


def test_contradictory_rejected() -> None:
    for field, value in _CONTRADICTIONS:
        document = _copy()
        document[field] = value
        _reject(document)
    extra = _copy()
    extra["namedSuccessorCandidate"] = False
    _reject(extra)


def test_candidate_specific_rejected() -> None:
    for snippet in ("LiquidAI", "LFM", "candidate-rejected", "example/model", "model id"):
        document = _copy()
        document["criterionText"] = f"{CRITERION_TEXT} {snippet}"
        _reject(document)
    named = _copy()
    named["criterionText"] = LFM_MODEL_ID
    _reject(named)
    for model_id in MODEL_IDS:
        document = _copy()
        document["criterionText"] = model_id
        _reject(document)
    biased = _copy()
    biased["candidateNeutral"] = False
    _reject(biased)


def test_retroactive_rule_rejected() -> None:
    for field, value in _RETROACTIVE:
        document = _copy()
        document[field] = value
        _reject(document)


def test_weighted_score_null() -> None:
    document = load_response_contract_governance()
    assert document["weightedScore"] is None
    assert document["comparisonWinner"] is None
    assert document["beforePassExcludedFromRanking"] is True
    assert document["beforePassQualifying"] is False
    assert document["beforePassSelectable"] is False
    assert document["afterMandatoryFailureExcludedFromRanking"] is True
    assert document["qualifyingCandidate"] is False
    for score in (0, 1, 20):
        scored = _copy()
        scored["weightedScore"] = score
        _reject(scored)
    winner = _copy()
    winner["comparisonWinner"] = "future-candidate"
    _reject(winner)


def test_no_execution() -> None:
    document = load_response_contract_governance()
    assert document["containsExecutionInstructions"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["furtherExecutionUnauthorizedExceptReconsideration"] is True
    assert document["installationAuthorized"] is False
    assert document["productionReady"] is False
    record = (repo_root() / _RECORD).read_text(encoding="utf-8")
    for marker in FORBIDDEN_MARKERS:
        assert marker not in record
    for field, value in _EXECUTION:
        mutated = _copy()
        mutated[field] = value
        _reject(mutated)


def test_no_candidate_naming() -> None:
    document = load_response_contract_governance()
    assert document["candidateNeutral"] is True
    assert "candidateModelId" not in document
    assert "namedSuccessorCandidate" not in document
    assert "LiquidAI" not in document["criterionText"]
    assert "LFM" not in document["criterionText"]
    assert "/" not in document["criterionText"]
    root = repo_root()
    owned = "\n".join((root / relative).read_text(encoding="utf-8") for relative in _OWNED)
    assert LFM_MODEL_ID not in owned
    assert LFM_FAMILY_ID not in owned
    assert HARNESS_CANDIDATE_ID not in owned
    for model_id in MODEL_IDS:
        assert model_id not in owned
    for prefix in PRIOR_PREFIXES:
        assert prefix not in owned
    for family in DENIED_FAMILIES:
        assert family not in owned
    for relative in (*_DOCS, _RECORD):
        text = (root / relative).read_text(encoding="utf-8")
        assert "LiquidAI" not in text
        assert "LFM" not in text


def test_no_operational_plan() -> None:
    document = load_response_contract_governance()
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    assert document["cleanupAuthorizationStatus"] == "not-authorized"
    for field, value in _PLANS:
        mutated = _copy()
        mutated[field] = value
        _reject(mutated)
    root = repo_root()
    source = (
        root / "src" / "patchpilot_intelligence_evals" / "response_contract_governance.py"
    ).read_text(encoding="utf-8")
    assert "digest_document" not in source
    schema_text = (root / "schemas" / "response-contract-governance.schema.json").read_text(
        encoding="utf-8"
    )
    assert schema_text.count("https://") == 1
    assert "http://" not in schema_text
    record = (root / _RECORD).read_text(encoding="utf-8")
    for marker in FORBIDDEN_MARKERS:
        assert marker not in record
        if marker == "..":
            continue
        for relative in _DOCS:
            assert marker not in (root / relative).read_text(encoding="utf-8")
        if marker in {"http://", "https://"}:
            continue
        assert marker not in schema_text
