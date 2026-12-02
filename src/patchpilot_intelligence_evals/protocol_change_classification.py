"""Protocol-change classification. Building this record does not execute a candidate."""

from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

SCHEMA_NAME = "protocol-change-classification"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:protocol-change-classification:v1"
_RECORD = "candidates/authorization/protocol-change-classification.json"
_DIGEST_FIELD = "identityDigest"
SESSION_ID = "intelligence-track-11a"
SCHEMA_VERSION = "1.0.0"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
APPLICABILITY = "prospective-after-track-11a-merge"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
EDITORIAL_KIND = "editorial-clarification"
IDENTITY_PRESERVED = "preserved"
IDENTITY_NEW = "new-protocol"
NOT_ISSUED = "not-issued"
MATERIAL_KINDS: tuple[str, ...] = (
    "material-prompt",
    "response-schema",
    "publisher-template",
    "adapter-behavior",
    "decoding",
    "runtime",
    "artifact",
    "intended-use",
    "execution-boundary",
)
RECONSIDERATION_EXAMPLES: tuple[str, ...] = (
    "new-official-model-revision",
    "new-official-onnx-revision",
    "officially-changed-publisher-template",
    "officially-documented-structured-output-capability",
    "candidate-specific-adapter-correction-without-semantic-authority-change",
    "product-approved-protocol-change-independent-of-candidate-failure",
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
_MATERIAL = frozenset(MATERIAL_KINDS)
_PRIVATE = re.compile(r"(?:/home/|/Users/|/var/|(?:\d{1,3}\.){3}\d{1,3})")
_FORBIDDEN = (
    "..",
    "://",
    "AKIA",
    "InferenceSession",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "onnxruntime",
)


def classify_protocol_change(kind: str) -> dict[str, Any]:
    """Classify one editorial or material protocol change.

    Editorial clarification preserves one protocol identity, so its results stay
    combinable. Each material kind creates a new protocol identity. Unknown
    kinds fail closed.
    """
    if kind == EDITORIAL_KIND:
        return {
            "identityEffect": IDENTITY_PRESERVED,
            "combinable": True,
            "reconsiderationRequiresNewSession": False,
        }
    if kind in _MATERIAL:
        return {
            "identityEffect": IDENTITY_NEW,
            "combinable": False,
            "reconsiderationRequiresNewSession": True,
        }
    raise MeasurementError("contradictory-authority")


def prompt_only_retry_permitted() -> bool:
    """Return whether a prompt-only retry of the same immutable candidate is permitted."""
    return False


def combine_results(protocol_ids: list[str]) -> bool:
    """Return whether these ids are one non-empty protocol identity."""
    return _one_closed_set(protocol_ids)


def combine_governance_versions(versions: list[str]) -> bool:
    """Return whether these versions are one non-empty governance version.

    Mixed governance versions stay prohibited.
    """
    return _one_closed_set(versions)


def failed_candidate_reevaluation_permitted(
    kind: str,
    *,
    new_session: bool,
    prompt_only_retry: bool = False,
) -> bool:
    """Return whether reevaluation of a failed future candidate meets the boundary.

    Reevaluation requires a new Session after a material change. Prompt-only
    retry of the same immutable candidate is prohibited. A true result describes
    that future Session shape and grants no execution authority.
    """
    if prompt_only_retry or prompt_only_retry_permitted():
        return False
    if new_session is not True:
        return False
    classified = classify_protocol_change(kind)
    return (
        classified["identityEffect"] == IDENTITY_NEW
        and classified["reconsiderationRequiresNewSession"] is True
    )


def require_protocol_change_classification(document: dict[str, Any]) -> None:
    """Require the sealed pins. Contradictory authority fails closed."""
    if not isinstance(document, dict):
        raise MeasurementError("contradictory-authority")
    expected = _body()
    if set(document) - set(expected) - {_DIGEST_FIELD}:
        raise MeasurementError("contradictory-authority")
    for name, value in expected.items():
        if not _exact(document.get(name), value):
            raise MeasurementError("contradictory-authority")
    _require_text(document)
    if _DIGEST_FIELD in document:
        payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
        if document[_DIGEST_FIELD] != sha256_text(canonical_dumps(payload)):
            raise MeasurementError("contradictory-authority")


def build_protocol_change_classification() -> dict[str, Any]:
    """Seal the committed classification. This creates no plan and executes nothing."""
    document = _body()
    require_protocol_change_classification(document)
    sealed = _seal(document)
    require_protocol_change_classification(sealed)
    return sealed


def load_protocol_change_classification(root: Path | None = None) -> dict[str, Any]:
    """Load the committed classification and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_protocol_change_classification():
        raise MeasurementError("record-drift")
    return cast(dict[str, Any], loaded)


def validate_protocol_change_classification(instance: object) -> None:
    """Validate one document with Draft 2020-12 against the schema file."""
    if any(True for _ in Draft202012Validator(_schema()).iter_errors(instance)):
        raise SchemaValidationError(SCHEMA_NAME)


def _one_closed_set(values: list[str]) -> bool:
    if not isinstance(values, list) or not values:
        return False
    if any(not isinstance(item, str) or item == "" for item in values):
        return False
    return len(set(values)) == 1


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int):
        return type(value) is int and value == expected
    return value == expected


def _require_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if _PRIVATE.search(text) is not None or any(marker in text for marker in _FORBIDDEN):
        raise MeasurementError("contradictory-authority")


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


def _body() -> dict[str, Any]:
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
        "editorialKind": EDITORIAL_KIND,
        "editorialPreservesProtocolIdentity": True,
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": "not-merged",
        "failureAuthorities": list(FAILURE_AUTHORITIES),
        "furtherExecutionAuthorized": False,
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "installationAuthorized": False,
        "materialChangeCreatesNewProtocolIdentity": True,
        "materialKinds": list(MATERIAL_KINDS),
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
        "promptOnlyRetryPermitted": False,
        "protocolIdentityRequired": True,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "reconsiderationMaterialExamples": list(RECONSIDERATION_EXAMPLES),
        "reconsiderationRequiresNewSession": True,
        "resultRootState": "not-created",
        "resultsCombinedAcrossIdentities": False,
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPermitted": False,
        "schemaVersion": SCHEMA_VERSION,
        "screenRunCount": 6,
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "track11RecordChanged": False,
        "unresolvedOutcomes": list(UNRESOLVED_OUTCOMES),
        "weightedScore": None,
    }


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Attach identityDigest as the SHA-256 of the canonical JSON with that field removed."""
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    payload[_DIGEST_FIELD] = sha256_text(canonical_dumps(payload))
    validate_protocol_change_classification(payload)
    return payload
