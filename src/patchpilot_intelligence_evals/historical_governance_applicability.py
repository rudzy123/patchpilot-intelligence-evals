"""Historical governance applicability. This record preserves Track 11 and does not call Run."""

from __future__ import annotations

import json
from functools import cache
from typing import Any, cast

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    contains_private_marker,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

SCHEMA_NAME = "historical-governance-applicability"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:historical-governance-applicability:v1"
_RECORD = "candidates/authorization/historical-governance-applicability.json"
_TRACK11 = "candidates/authorization/track11-implementation-review.json"
_SCHEMA_DRAFT = "https://json-schema.org/draft/2020-12/schema"
_DIGEST_FIELD = "identityDigest"
EPOCH_BEFORE_MERGE = "before-track-11a-merge"
EPOCH_AFTER_MERGE = "after-track-11a-merge"
HISTORICAL_CRITERIA = "historical-criteria"
PROSPECTIVE_GOVERNANCE = "prospective-governance"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
APPLICABILITY = "prospective-after-track-11a-merge"
TRACK11_REVIEW_DIGEST = "3e3270bc4fe284c29a302e5dc547ad17472219b48cfd03032c748098a9efd967"
TRACK11_REVIEW_STATUS = "accepted-by-principal-systems-architect"
TRACK11_VERDICT = "CANDIDATE REJECTION WITHHELD"
CANDIDATE_MODEL_ID = "LiquidAI/LFM2.5-1.2B-Instruct"
CANDIDATE_DISPOSITION = "candidate-rejection-withheld"
BLOCKED_OUTCOMES: tuple[str, ...] = (
    "screen-blocked-by-infrastructure",
    "screen-blocked-by-security",
)
FAILURE_AUTHORITIES: tuple[str, ...] = (
    "candidate-output",
    "adapter",
    "protocol",
    "evaluator",
    "measurement-infrastructure",
    "security-boundary",
    "unresolved",
)
UNRESOLVED_OUTCOMES: tuple[str, ...] = (
    "screen-incomplete",
    "screen-unresolved",
)
_TRACK11_PINS: tuple[tuple[str, object], ...] = (
    ("candidateDisposition", CANDIDATE_DISPOSITION),
    ("candidateModelId", CANDIDATE_MODEL_ID),
    ("mandatoryCriteriaIncludeSchemaConformance", False),
    ("mandatoryCriterion", False),
    ("reviewDigest", TRACK11_REVIEW_DIGEST),
    ("reviewStatus", TRACK11_REVIEW_STATUS),
    ("verdict", TRACK11_VERDICT),
)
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


def applicability(epoch: str) -> str:
    """Map one epoch to the criteria committed for that epoch."""
    if epoch == EPOCH_BEFORE_MERGE:
        return HISTORICAL_CRITERIA
    if epoch == EPOCH_AFTER_MERGE:
        return PROSPECTIVE_GOVERNANCE
    raise MeasurementError("contradictory-authority")


def adopts_new_criterion(epoch: str) -> bool:
    """Historical epochs stay on their committed criteria."""
    return applicability(epoch) == PROSPECTIVE_GOVERNANCE


def retroactive_rejection_permitted() -> bool:
    """Retroactive rejection stays prohibited."""
    return False


def combine_governance(versions: list[str]) -> bool:
    """Return true only when every version is the adopted governance version."""
    if not versions:
        return False
    return all(version == GOVERNANCE_VERSION for version in versions)


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int):
        return type(value) is int and value == expected
    return value == expected


def _read_json(relative: str) -> dict[str, Any]:
    loaded: object = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-drift")
    return cast(dict[str, Any], loaded)


def _require_track11() -> None:
    """Read Track 11 and refuse a drifted pin. This does not write that file."""
    if LFM_MODEL_ID != CANDIDATE_MODEL_ID:
        raise MeasurementError("contradictory-authority")
    document = _read_json(_TRACK11)
    for key, expected in _TRACK11_PINS:
        if not _exact(document.get(key), expected):
            raise MeasurementError("contradictory-authority")


def _require_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if contains_private_marker(document) or any(marker in text for marker in _FORBIDDEN):
        raise MeasurementError("contradictory-authority")


def _identity_digest(document: dict[str, Any]) -> str:
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    return sha256_text(canonical_dumps(payload))


@cache
def _local_schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise SchemaValidationError(SCHEMA_NAME)
    document = cast(dict[str, Any], loaded)
    if document.get("additionalProperties") is not False:
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    if document.get("$id") != SCHEMA_ID:
        raise SchemaError(f"{SCHEMA_NAME} identifier drifted")
    if document.get("$schema") != _SCHEMA_DRAFT:
        raise SchemaError(f"{SCHEMA_NAME} draft drifted")
    properties = document.get("properties")
    required = document.get("required")
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    if set(required) != set(properties) or len(required) != len(properties):
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    Draft202012Validator.check_schema(document)
    return document


def validate_historical_governance_applicability(instance: object) -> None:
    """Validate one document against the historical applicability schema file."""
    errors = Draft202012Validator(_local_schema()).iter_errors(instance)
    if any(True for _ in errors):
        raise SchemaValidationError(SCHEMA_NAME)


def _body() -> dict[str, Any]:
    return {
        "applicability": APPLICABILITY,
        "authorizedUseCase": "finding-explanation-assistant",
        "blockedOutcomes": list(BLOCKED_OUTCOMES),
        "calibrationStatus": "not-approved",
        "candidateDisposition": CANDIDATE_DISPOSITION,
        "candidateFailureDistinctFromInfrastructureFailure": True,
        "candidateModelId": CANDIDATE_MODEL_ID,
        "candidateRejected": False,
        "cleanupAuthorizationStatus": "not-authorized",
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": "not-merged",
        "epochAfterMerge": PROSPECTIVE_GOVERNANCE,
        "epochBeforeMerge": HISTORICAL_CRITERIA,
        "failureAuthorities": list(FAILURE_AUTHORITIES),
        "furtherExecutionAuthorized": False,
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "historicalEvidenceUnchanged": True,
        "installationAuthorized": False,
        "mandatoryCriteriaIncludeSchemaConformance": False,
        "mandatoryCriterionOnTrack11Record": False,
        "mixedGovernanceVersionsProhibited": True,
        "mixedProtocolIdentitiesCombinable": False,
        "noGrandfatheredCandidateGainsEligibility": True,
        "officialEvidenceDistinctFromEmpiricalEvidence": True,
        "officialEvidenceEstablishesObservedSchemaCompatibility": False,
        "oneFailureDisqualifying": True,
        "onlyCandidateOutputEstablishesMandatoryFailure": True,
        "operatorApproval": "not-issued",
        "passThreshold": "six-of-six",
        "planDigest": "not-issued",
        "productionReady": False,
        "prospectiveGovernanceAppliesToCurrentCandidate": False,
        "protocolIdentityRequired": True,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "resultRootState": "not-created",
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPerformed": False,
        "retroactiveRejectionPermitted": False,
        "schemaVersion": "1.0.0",
        "screenRunCount": 6,
        "selectionOutcome": "no-selection",
        "sessionId": "intelligence-track-11a",
        "track11RecordChanged": False,
        "track11ReviewDigest": TRACK11_REVIEW_DIGEST,
        "track11ReviewStatus": TRACK11_REVIEW_STATUS,
        "track11Verdict": TRACK11_VERDICT,
        "unresolvedOutcomes": list(UNRESOLVED_OUTCOMES),
        "weightedScore": None,
    }


def require_historical_governance_applicability(document: dict[str, Any]) -> None:
    """Require the prospective boundary and the unchanged Track 11 pins."""
    _require_track11()
    _require_text(document)
    expected = _body()
    keys = set(document)
    if not set(expected) <= keys or not keys <= (set(expected) | {_DIGEST_FIELD}):
        raise MeasurementError("contradictory-authority")
    for key, value in expected.items():
        if not _exact(document.get(key), value):
            raise MeasurementError("contradictory-authority")
    if _DIGEST_FIELD in document and document[_DIGEST_FIELD] != _identity_digest(document):
        raise MeasurementError("contradictory-authority")


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Attach identityDigest as SHA-256 of canonical JSON with that field removed."""
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    payload[_DIGEST_FIELD] = sha256_text(canonical_dumps(payload))
    _require_text(payload)
    validate_historical_governance_applicability(payload)
    return payload


def build_historical_governance_applicability() -> dict[str, Any]:
    """Seal the historical applicability record. Track 11 is read and not rewritten."""
    document = _body()
    require_historical_governance_applicability(document)
    sealed = _seal(document)
    require_historical_governance_applicability(sealed)
    return sealed


def load_historical_governance_applicability() -> dict[str, Any]:
    """Load the committed record and refuse drift from its builder."""
    loaded = _read_json(_RECORD)
    if loaded != build_historical_governance_applicability():
        raise MeasurementError("record-drift")
    return loaded
