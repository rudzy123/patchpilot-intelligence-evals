"""Future-discovery prerequisites. The sealed record does not begin discovery."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

SCHEMA_NAME = "future-discovery-prerequisites"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:future-discovery-prerequisites:v1"
_RECORD = "candidates/authorization/future-discovery-prerequisites.json"
_DIGEST_FIELD = "identityDigest"
APPLICABILITY = "prospective-after-track-11a-merge"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
READINESS_READY = "ready-for-a-later-discovery-session"
READINESS_NOT_READY = "not-ready"
NOT_ISSUED = "not-issued"
NOT_CREATED = "not-created"
NOT_APPROVED = "not-approved"
NOT_AUTHORIZED = "not-authorized"
NOT_MERGED = "not-merged"
NO_SELECTION = "no-selection"
WITHHELD = "candidate-rejection-withheld"
SESSION_ID = "intelligence-track-11a"
SCHEMA_VERSION = "1.0.0"
PASS_THRESHOLD = "six-of-six"
SCREEN_RUN_COUNT = 6
REQUIRED_SCHEMA_IDS: tuple[str, ...] = (
    "urn:patchpilot-intelligence-evals:schema:response-contract-governance:v1",
    "urn:patchpilot-intelligence-evals:schema:pre-acquisition-structured-output-evidence:v1",
    "urn:patchpilot-intelligence-evals:schema:mandatory-schema-screen:v1",
    "urn:patchpilot-intelligence-evals:schema:protocol-change-classification:v1",
    "urn:patchpilot-intelligence-evals:schema:historical-governance-applicability:v1",
    "urn:patchpilot-intelligence-evals:schema:future-discovery-prerequisites:v1",
)
REQUIRED_READINESS_FLAGS: tuple[str, ...] = (
    "governanceRecordsValidate",
    "criterionReferencedByEligibility",
    "criterionReferencedByScreening",
    "criterionReferencedByScoring",
    "criterionReferencedBySelection",
    "discoveryTemplateIncludesPreAcquisitionClassification",
    "empiricalScreenSchemasExist",
    "historicalNonRetroactivityExplicit",
    "repositoryContractsEnforce",
    "ciArtifactFree",
    "ciInferenceFree",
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


def assess_readiness(flags: dict[str, bool]) -> str:
    """Return later-session readiness. A missing or false flag returns not-ready."""
    if all(flags.get(name) is True for name in REQUIRED_READINESS_FLAGS):
        return READINESS_READY
    return READINESS_NOT_READY


def discovery_authorized() -> bool:
    """Return whether this session authorizes discovery."""
    return False


def require_future_discovery_prerequisites(document: dict[str, Any]) -> None:
    """Require the sealed prerequisite. Discovery stays unopened."""
    _require_authority(document)
    _require_text(document)
    _require_digest(document)


def build_future_discovery_prerequisites() -> dict[str, Any]:
    """Seal the committed prerequisite record. This does not open discovery."""
    document = _pins()
    require_future_discovery_prerequisites(document)
    sealed = _seal(document)
    require_future_discovery_prerequisites(sealed)
    return sealed


def load_future_discovery_prerequisites(root: Path | None = None) -> dict[str, Any]:
    """Load the committed record and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-drift")
    document = cast(dict[str, Any], loaded)
    if document != build_future_discovery_prerequisites():
        raise MeasurementError("record-drift")
    return document


def validate_future_discovery_prerequisites(instance: object) -> None:
    """Validate one document against the future-discovery prerequisite schema file."""
    if any(True for _ in Draft202012Validator(_local_schema()).iter_errors(instance)):
        raise SchemaValidationError(SCHEMA_NAME)


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int):
        return type(value) is int and value == expected
    return value == expected


def _schema_path() -> Path:
    return repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"


@cache
def _local_schema() -> dict[str, Any]:
    loaded = json.loads(_schema_path().read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise SchemaError(f"{SCHEMA_NAME} is not an object")
    document = cast(dict[str, Any], loaded)
    if document.get("additionalProperties") is not False:
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    if document.get("$id") != SCHEMA_ID:
        raise SchemaError(f"{SCHEMA_NAME} identifier drifted")
    Draft202012Validator.check_schema(document)
    return document


def _require_authority(document: dict[str, Any]) -> None:
    if discovery_authorized():
        raise MeasurementError("contradictory-authority")
    if REQUIRED_SCHEMA_IDS[-1] != SCHEMA_ID:
        raise MeasurementError("contradictory-authority")
    expected = _pins()
    present = set(document)
    if _DIGEST_FIELD in present:
        present.remove(_DIGEST_FIELD)
    if present != set(expected):
        raise MeasurementError("contradictory-authority")
    for name, value in expected.items():
        if not _exact(document.get(name), value):
            raise MeasurementError("contradictory-authority")
    if document.get("governanceVersion") != document.get("requiredGovernanceVersion"):
        raise MeasurementError("contradictory-authority")


def _require_text(document: dict[str, Any]) -> None:
    try:
        text = json.dumps(document)
    except TypeError as exc:
        raise MeasurementError("contradictory-authority") from exc
    if any(marker in text for marker in _FORBIDDEN):
        raise MeasurementError("contradictory-authority")


def _require_digest(document: dict[str, Any]) -> None:
    if _DIGEST_FIELD not in document:
        return
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    if document[_DIGEST_FIELD] != sha256_text(canonical_dumps(payload)):
        raise MeasurementError("contradictory-authority")


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Attach identityDigest as the SHA-256 of canonical JSON with that field removed."""
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    payload[_DIGEST_FIELD] = sha256_text(canonical_dumps(payload))
    _require_text(payload)
    validate_future_discovery_prerequisites(payload)
    return payload


def _pins() -> dict[str, Any]:
    return {
        "applicability": APPLICABILITY,
        "authorizedUseCase": AUTHORIZED_USE_CASE,
        "blockedOutcomes": list(BLOCKED_OUTCOMES),
        "calibrationStatus": NOT_APPROVED,
        "candidateDisposition": WITHHELD,
        "candidateFailureDistinctFromInfrastructureFailure": True,
        "candidateRejected": False,
        "cleanupAuthorizationStatus": NOT_AUTHORIZED,
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "discoveryBegun": False,
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": NOT_MERGED,
        "failureAuthorities": list(FAILURE_AUTHORITIES),
        "furtherExecutionAuthorized": False,
        "futureDiscoveryReadiness": READINESS_READY,
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "installationAuthorized": False,
        "mixedGovernanceVersionsProhibited": True,
        "mixedProtocolIdentitiesCombinable": False,
        "namedSuccessorCandidate": False,
        "officialEvidenceDistinctFromEmpiricalEvidence": True,
        "officialEvidenceEstablishesObservedSchemaCompatibility": False,
        "oneFailureDisqualifying": True,
        "onlyCandidateOutputEstablishesMandatoryFailure": True,
        "operatorApproval": NOT_ISSUED,
        "passThreshold": PASS_THRESHOLD,
        "planDigest": NOT_ISSUED,
        "preAcquisitionClassificationRequired": True,
        "productionReady": False,
        "protocolIdentityRequired": True,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "requiredGovernanceVersion": GOVERNANCE_VERSION,
        "requiredReadinessFlags": list(REQUIRED_READINESS_FLAGS),
        "requiredSchemaIds": list(REQUIRED_SCHEMA_IDS),
        "resultRootState": NOT_CREATED,
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPermitted": False,
        "schemaVersion": SCHEMA_VERSION,
        "screenRunCount": SCREEN_RUN_COUNT,
        "selectionOutcome": NO_SELECTION,
        "sessionId": SESSION_ID,
        "thisSessionAuthorizesDiscovery": False,
        "track11RecordChanged": False,
        "unresolvedOutcomes": list(UNRESOLVED_OUTCOMES),
        "weightedScore": None,
    }
