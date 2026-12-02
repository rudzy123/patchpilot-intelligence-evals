"""Response-contract governance. Adopting the criterion does not execute a candidate."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

SCHEMA_NAME = "response-contract-governance"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:response-contract-governance:v1"
_RECORD = "candidates/authorization/response-contract-governance.json"
_DIGEST_FIELD = "identityDigest"
SESSION_ID = "intelligence-track-11a"
SCHEMA_VERSION = "1.0.0"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
APPLICABILITY = "prospective-after-track-11a-merge"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
HISTORICAL_EXCLUSION = "work-begun-before-track-11a-merge"
SUPERSEDED_AUTHORITY = "track-11-schema-conformance-nonmandatory-for-this-candidate"
NOT_ISSUED = "not-issued"
CRITERION_TEXT = (
    "A future Finding Explanation Assistant candidate must reliably produce the exact "
    "authorized, bounded, schema-compatible response contract under the approved prompt, "
    "publisher template, adapter, runtime, artifact, isolation, and resource boundary. "
    "A candidate-attributed failure to produce that contract during the mandatory empirical "
    "screen is a mandatory suitability failure."
)
BLOCKED_OUTCOMES: tuple[str, ...] = (
    "screen-blocked-by-infrastructure",
    "screen-blocked-by-security",
)
UNRESOLVED_OUTCOMES: tuple[str, ...] = (
    "screen-incomplete",
    "screen-unresolved",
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
FORBIDDEN_MARKERS: tuple[str, ...] = (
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
_NULL_FIELDS = frozenset({"comparisonWinner", "weightedScore"})
_CRITERION_MARKERS = (
    "liquidai",
    "lfm",
    "candidate-rejected",
    "desired rejection",
    "must be rejected",
    "rejection result",
    "model id",
    "model-id",
)


def require_response_contract_governance(document: dict[str, Any]) -> None:
    """Require the sealed pins. Contradictory authority fails closed."""
    if not isinstance(document, dict):
        raise MeasurementError("contradictory-authority")
    _require_text(document)
    _require_criterion(document.get("criterionText"))
    expected = _body()
    if set(document) - set(expected) - {_DIGEST_FIELD}:
        raise MeasurementError("contradictory-authority")
    for name, value in expected.items():
        if name not in document or not _exact(document[name], value):
            raise MeasurementError("contradictory-authority")
    if _DIGEST_FIELD in document:
        payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
        if document[_DIGEST_FIELD] != sha256_text(canonical_dumps(payload)):
            raise MeasurementError("contradictory-authority")


def build_response_contract_governance() -> dict[str, Any]:
    """Seal the committed criterion. This creates no plan and executes nothing."""
    document = _body()
    require_response_contract_governance(document)
    sealed = _seal(document)
    require_response_contract_governance(sealed)
    return sealed


def load_response_contract_governance(root: Path | None = None) -> dict[str, Any]:
    """Load the committed criterion and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_response_contract_governance():
        raise MeasurementError("record-drift")
    return cast(dict[str, Any], loaded)


def validate_response_contract_governance(instance: object) -> None:
    """Validate one document with Draft 2020-12 against the schema file."""
    if any(True for _ in Draft202012Validator(_schema()).iter_errors(instance)):
        raise SchemaValidationError(SCHEMA_NAME)


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int):
        return type(value) is int and value == expected
    return value == expected


def _require_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in FORBIDDEN_MARKERS):
        raise MeasurementError("contradictory-authority")


def _require_criterion(text: object) -> None:
    if not isinstance(text, str) or _criterion_prohibited(text) or text != CRITERION_TEXT:
        raise MeasurementError("contradictory-authority")


def _criterion_prohibited(text: str) -> bool:
    folded = text.casefold()
    if any(marker in folded for marker in _CRITERION_MARKERS):
        return True
    return "/" in text


@cache
def _schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("contradictory-authority")
    _require_schema_shape(loaded)
    Draft202012Validator.check_schema(loaded)
    return cast(dict[str, Any], loaded)


def _require_schema_shape(loaded: dict[str, Any]) -> None:
    draft = loaded.get("$schema")
    if not isinstance(draft, str) or not draft.endswith("/draft/2020-12/schema"):
        raise MeasurementError("contradictory-authority")
    if loaded.get("$id") != SCHEMA_ID:
        raise MeasurementError("contradictory-authority")
    if loaded.get("type") != "object" or loaded.get("additionalProperties") is not False:
        raise MeasurementError("contradictory-authority")
    required = loaded.get("required")
    properties = loaded.get("properties")
    if not isinstance(required, list) or not isinstance(properties, dict):
        raise MeasurementError("contradictory-authority")
    if len(required) != len(set(required)) or set(required) != set(properties):
        raise MeasurementError("contradictory-authority")
    for name, definition in properties.items():
        if not isinstance(name, str) or not isinstance(definition, dict):
            raise MeasurementError("contradictory-authority")
        if name == _DIGEST_FIELD:
            if definition.get("type") != "string" or definition.get("pattern") != "^[0-9a-f]{64}$":
                raise MeasurementError("contradictory-authority")
            continue
        if name in _NULL_FIELDS:
            if definition.get("type") != "null":
                raise MeasurementError("contradictory-authority")
            continue
        if "const" not in definition:
            raise MeasurementError("contradictory-authority")


def _common() -> dict[str, Any]:
    return {
        "applicability": APPLICABILITY,
        "authorizedUseCase": AUTHORIZED_USE_CASE,
        "blockedOutcomes": list(BLOCKED_OUTCOMES),
        "calibrationStatus": "not-approved",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateFailureDistinctFromInfrastructureFailure": True,
        "candidateRejected": False,
        "cleanupAuthorizationStatus": "not-authorized",
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": "not-merged",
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
        "passThreshold": "six-of-six",
        "planDigest": NOT_ISSUED,
        "productionReady": False,
        "protocolIdentityRequired": True,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPermitted": False,
        "resultRootState": "not-created",
        "schemaVersion": SCHEMA_VERSION,
        "screenRunCount": 6,
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "track11RecordChanged": False,
        "unresolvedOutcomes": list(UNRESOLVED_OUTCOMES),
        "weightedScore": None,
    }


def _domain() -> dict[str, Any]:
    return {
        "afterMandatoryFailureExcludedFromRanking": True,
        "appliesAfterExecution": True,
        "appliesBeforeAcquisition": True,
        "beforePassExcludedFromRanking": True,
        "beforePassQualifying": False,
        "beforePassSelectable": False,
        "candidateNeutral": True,
        "criterionText": CRITERION_TEXT,
        "furtherExecutionUnauthorizedExceptReconsideration": True,
        "historicalExclusion": HISTORICAL_EXCLUSION,
        "machineContractDistinctFromSemanticQuality": True,
        "mandatoryForFutureCandidates": True,
        "selectionRemainsNoSelectionUnlessAnotherCandidateQualifies": True,
        "semanticQualityIsNotMachineContract": True,
        "supersededAuthority": SUPERSEDED_AUTHORITY,
    }


def _body() -> dict[str, Any]:
    common = _common()
    domain = _domain()
    if set(common) & set(domain):
        raise MeasurementError("contradictory-authority")
    merged = {**common, **domain}
    return {key: merged[key] for key in sorted(merged)}


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Attach identityDigest as the SHA-256 of the canonical JSON with that field removed."""
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    payload[_DIGEST_FIELD] = sha256_text(canonical_dumps(payload))
    validate_response_contract_governance(payload)
    return payload
