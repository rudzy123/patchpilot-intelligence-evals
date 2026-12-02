"""Pre-acquisition structured-output evidence.

Official documentation is not observed schema compatibility. Building this record
does not name, acquire, or execute a candidate.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

SCHEMA_NAME = "pre-acquisition-structured-output-evidence"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:pre-acquisition-structured-output-evidence:v1"
_RECORD = "candidates/authorization/pre-acquisition-structured-output-evidence.json"
DIGEST_FIELD = "identityDigest"
APPLICABILITY = "prospective-after-track-11a-merge"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
CALIBRATION_STATUS = "not-approved"
CANDIDATE_DISPOSITION = "candidate-rejection-withheld"
CLEANUP_AUTHORIZATION_STATUS = "not-authorized"
EFFECTIVE_REPOSITORY_STATE = "not-merged"
EXCEPTION_AUTHORITY = "principal-architect-review-before-acquisition"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
NOT_CREATED = "not-created"
NOT_ISSUED = "not-issued"
PASS_THRESHOLD = "six-of-six"
SCHEMA_VERSION = "1.0.0"
SELECTION_OUTCOME = "no-selection"
SESSION_ID = "intelligence-track-11a"
OUTCOME_SUPPORTED = "supported-in-principle"
OUTCOME_EMPIRICAL = "requires-empirical-screening"
OUTCOME_UNSUPPORTED = "unsupported"
OUTCOME_BLOCKED = "blocked-by-conflicting-authority"
PERMITTED_OUTCOMES: tuple[str, ...] = (
    OUTCOME_SUPPORTED,
    OUTCOME_EMPIRICAL,
    OUTCOME_UNSUPPORTED,
    OUTCOME_BLOCKED,
)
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
_ELIGIBLE_WHEN_OTHERS_PASS = frozenset({OUTCOME_SUPPORTED, OUTCOME_EMPIRICAL})


def classify_pre_acquisition(
    official_support: bool,
    evidence_absent: bool,
    limitation_unsupported: bool,
    authority_conflict: bool,
) -> str:
    """Classify official evidence. Absence and missing evidence are not a pass."""
    if authority_conflict:
        return OUTCOME_BLOCKED
    if limitation_unsupported:
        return OUTCOME_UNSUPPORTED
    if official_support:
        return OUTCOME_SUPPORTED
    return _empirical_screen(evidence_absent)


def acquisition_eligible(
    outcome: str,
    other_mandatory_passed: bool,
    exception_committed: bool,
) -> bool:
    """Return whether a future candidate may progress toward acquisition.

    A true result is not observed schema compatibility, not a screen pass, and
    not acquisition authority. Conflicting authority is never eligible.
    """
    if outcome == OUTCOME_BLOCKED:
        return False
    others_passed = other_mandatory_passed is True
    if outcome == OUTCOME_UNSUPPORTED:
        return exception_committed is True and others_passed
    if outcome in _ELIGIBLE_WHEN_OTHERS_PASS:
        return others_passed
    return False


def require_pre_acquisition_structured_output(document: dict[str, Any]) -> None:
    """Refuse a record that contradicts the sealed pre-acquisition authority."""
    _require_text(document)
    expected = _expected()
    if not set(document).issubset(set(expected) | {DIGEST_FIELD}):
        raise MeasurementError("contradictory-authority")
    for name, value in expected.items():
        if not _exact(document.get(name), value):
            raise MeasurementError("contradictory-authority")
    _require_digest(document)


def build_pre_acquisition_structured_output() -> dict[str, Any]:
    """Seal the committed record. This does not acquire or execute a candidate."""
    document = _body()
    require_pre_acquisition_structured_output(document)
    return _seal(document)


def load_pre_acquisition_structured_output(root: Path | None = None) -> dict[str, Any]:
    """Load the committed record and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_pre_acquisition_structured_output():
        raise MeasurementError("record-drift")
    return cast(dict[str, Any], loaded)


def validate_pre_acquisition_structured_output(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    if any(True for _ in Draft202012Validator(_schema()).iter_errors(instance)):
        raise SchemaValidationError(SCHEMA_NAME)


def _empirical_screen(evidence_absent: bool) -> str:
    """Absent and missing official evidence both require empirical screening."""
    if evidence_absent:
        return OUTCOME_EMPIRICAL
    return OUTCOME_EMPIRICAL


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int):
        return type(value) is int and value == expected
    return value == expected


def _expected() -> dict[str, Any]:
    return {
        "absenceIsPass": False,
        "absenceStatus": OUTCOME_EMPIRICAL,
        "applicability": APPLICABILITY,
        "authorizedUseCase": AUTHORIZED_USE_CASE,
        "blockedOutcomes": list(BLOCKED_OUTCOMES),
        "calibrationStatus": CALIBRATION_STATUS,
        "candidateDisposition": CANDIDATE_DISPOSITION,
        "candidateFailureDistinctFromInfrastructureFailure": True,
        "candidateRejected": False,
        "classifiedCandidate": False,
        "cleanupAuthorizationStatus": CLEANUP_AUTHORIZATION_STATUS,
        "comparisonWinner": None,
        "conflictingAuthorityBlocksAcquisition": True,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": EFFECTIVE_REPOSITORY_STATE,
        "exceptionAuthority": EXCEPTION_AUTHORITY,
        "exceptionCommitted": False,
        "failureAuthorities": list(FAILURE_AUTHORITIES),
        "furtherExecutionAuthorized": False,
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "installationAuthorized": False,
        "mixedGovernanceVersionsProhibited": True,
        "mixedProtocolIdentitiesCombinable": False,
        "officialEvidenceDistinctFromEmpiricalEvidence": True,
        "officialEvidenceEstablishesObservedSchemaCompatibility": False,
        "oneFailureDisqualifying": True,
        "onlyCandidateOutputEstablishesMandatoryFailure": True,
        "operatorApproval": NOT_ISSUED,
        "otherMandatoryCriteriaStillRequired": True,
        "passThreshold": PASS_THRESHOLD,
        "permittedOutcomes": list(PERMITTED_OUTCOMES),
        "planDigest": NOT_ISSUED,
        "productionReady": False,
        "protocolIdentityRequired": True,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "resultRootState": NOT_CREATED,
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPermitted": False,
        "schemaVersion": SCHEMA_VERSION,
        "screenRunCount": 6,
        "selectionOutcome": SELECTION_OUTCOME,
        "sessionId": SESSION_ID,
        "track11RecordChanged": False,
        "unresolvedOutcomes": list(UNRESOLVED_OUTCOMES),
        "unsupportedAcquisitionEligible": False,
        "weightedScore": None,
    }


def _require_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in _FORBIDDEN):
        raise MeasurementError("contradictory-authority")


def _require_digest(document: dict[str, Any]) -> None:
    if DIGEST_FIELD not in document:
        return
    payload = {key: value for key, value in document.items() if key != DIGEST_FIELD}
    if document[DIGEST_FIELD] != sha256_text(canonical_dumps(payload)):
        raise MeasurementError("contradictory-authority")


@cache
def _schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("contradictory-authority")
    schema = cast(dict[str, Any], loaded)
    if schema.get("$id") != SCHEMA_ID:
        raise MeasurementError("contradictory-authority")
    if schema.get("additionalProperties") is not False:
        raise MeasurementError("contradictory-authority")
    required = schema.get("required")
    properties = schema.get("properties")
    if not isinstance(required, list) or not isinstance(properties, dict):
        raise MeasurementError("contradictory-authority")
    if set(required) != set(properties):
        raise MeasurementError("contradictory-authority")
    Draft202012Validator.check_schema(schema)
    return schema


def _body() -> dict[str, Any]:
    return _expected()


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST_FIELD}
    payload[DIGEST_FIELD] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    require_pre_acquisition_structured_output(sealed)
    validate_pre_acquisition_structured_output(sealed)
    return sealed
