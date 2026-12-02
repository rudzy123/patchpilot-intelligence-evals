"""Mandatory empirical schema screen. Building this record does not execute a candidate."""

from __future__ import annotations

import json
from collections.abc import Mapping
from functools import cache
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_FAMILY_ID,
    LFM_MODEL_ID,
    contains_private_marker,
)
from patchpilot_intelligence_evals.candidate_eligibility import MODEL_IDS
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.diagnostic_case_selection import (
    PLANNED_RUNS,
    SELECTION_RULE,
    select_diagnostic_cases,
)
from patchpilot_intelligence_evals.evaluator import CATEGORIES
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

SCHEMA_NAME = "mandatory-schema-screen"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:mandatory-schema-screen:v1"
_RECORD = "candidates/authorization/mandatory-schema-screen.json"
_DIGEST_FIELD = "identityDigest"
_DRAFT_SUFFIX = "/draft/2020-12/schema"
SCREEN_RUN_COUNT = 6
SESSION_ID = "intelligence-track-11a"
SCHEMA_VERSION = "1.0.0"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
GOVERNANCE_DISPOSITION = "response-contract-compatibility-adopted-as-mandatory"
APPLICABILITY = "prospective-after-track-11a-merge"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
NOT_ISSUED = "not-issued"
NOT_EXECUTED = "not-executed"
PASS = "pass"
MANDATORY_FAILURE = "mandatory-failure"
SCREEN_UNRESOLVED = "screen-unresolved"
SCREEN_INCOMPLETE = "screen-incomplete"
BLOCKED_INFRASTRUCTURE = "screen-blocked-by-infrastructure"
BLOCKED_SECURITY = "screen-blocked-by-security"
SCORE_TOKEN = "scoring-eligible-for-later-evaluation"
CANDIDATE_OUTPUT = "candidate-output"
FAILURE_AUTHORITIES: tuple[str, ...] = (
    CANDIDATE_OUTPUT,
    "adapter",
    "protocol",
    "evaluator",
    "measurement-infrastructure",
    "security-boundary",
    "unresolved",
)
BLOCKED_OUTCOMES: tuple[str, ...] = (BLOCKED_INFRASTRUCTURE, BLOCKED_SECURITY)
UNRESOLVED_OUTCOMES: tuple[str, ...] = (SCREEN_INCOMPLETE, SCREEN_UNRESOLVED)
DIAGNOSTICS_REQUIRED: tuple[str, ...] = (
    "extraction",
    "parsing",
    "schema",
    "truncation",
    "output-limit",
    "evidence-id",
    "failure-authority",
)
_CASE_FIELDS: tuple[str, ...] = ("caseId", "category", "repetition", "runId")
_COUNT_FIELDS: tuple[str, ...] = (
    "blockingInfrastructureFailures",
    "candidateOutputSchemaFailures",
    "completedSealedRuns",
    "retriesUsed",
    "schemaValidResponses",
    "securityBoundaryFailures",
    "unresolvedAttributionResponses",
)
_FORBIDDEN_MARKERS = (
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
_CANDIDATE_NAMES = (*MODEL_IDS, LFM_MODEL_ID, LFM_FAMILY_ID)


def decide_screen(observation: dict[str, Any]) -> str:
    """Classify one synthetic screen observation. This does not execute a candidate."""
    counts = _counts(observation)
    if counts is None:
        return SCREEN_UNRESOLVED
    security = counts["securityBoundaryFailures"]
    infrastructure = counts["blockingInfrastructureFailures"]
    if security > 0:
        return BLOCKED_SECURITY
    if infrastructure > 0:
        return BLOCKED_INFRASTRUCTURE
    runs = _runs(observation)
    if runs is None or _observation_unresolved(observation, runs, counts):
        return SCREEN_UNRESOLVED
    completed = counts["completedSealedRuns"]
    if completed != SCREEN_RUN_COUNT or not _six_sealed(runs):
        return SCREEN_INCOMPLETE
    reported = counts["candidateOutputSchemaFailures"]
    if _mandatory_failure(observation, runs, reported):
        return MANDATORY_FAILURE
    if _passed(observation, runs, counts):
        return PASS
    return SCREEN_UNRESOLVED


def scoring_effect(outcome: str) -> str | None:
    """Return the later-evaluation token after pass. Every other outcome keeps a null score."""
    if outcome == PASS:
        return SCORE_TOKEN
    return None


def require_mandatory_schema_screen(document: dict[str, Any]) -> None:
    """Require the unexecuted screen contract. Drift raises contradictory-authority."""
    if not isinstance(document, dict):
        raise MeasurementError("contradictory-authority")
    _require_text(document)
    _require_inventory_shape()
    actual = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    if actual != _body():
        raise MeasurementError("contradictory-authority")
    if _DIGEST_FIELD in document and document[_DIGEST_FIELD] != _digest(actual):
        raise MeasurementError("contradictory-authority")


def build_mandatory_schema_screen() -> dict[str, Any]:
    """Seal the screen contract. This does not create a plan, approval, or result root."""
    document = _body()
    require_mandatory_schema_screen(document)
    sealed = _seal(document)
    require_mandatory_schema_screen(sealed)
    return sealed


def load_mandatory_schema_screen(root: Path | None = None) -> dict[str, Any]:
    """Load the committed record and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_mandatory_schema_screen():
        raise MeasurementError("record-drift")
    return cast(dict[str, Any], loaded)


def validate_mandatory_schema_screen(instance: object) -> None:
    """Validate one document with Draft 2020-12 against the schema file."""
    if any(True for _ in Draft202012Validator(_local_schema()).iter_errors(instance)):
        raise SchemaValidationError(SCHEMA_NAME)


def _counts(observation: Mapping[str, Any]) -> dict[str, int] | None:
    parsed: dict[str, int] = {}
    for key in _COUNT_FIELDS:
        if key not in observation:
            parsed[key] = 0
            continue
        value = observation[key]
        if type(value) is not int:
            return None
        parsed[key] = value
    return parsed


def _runs(observation: Mapping[str, Any]) -> list[dict[str, Any]] | None:
    value = observation.get("runs", [])
    if not isinstance(value, list):
        return None
    runs: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            return None
        runs.append(cast(dict[str, Any], item))
    return runs


def _observation_unresolved(
    observation: Mapping[str, Any],
    runs: list[dict[str, Any]],
    counts: Mapping[str, int],
) -> bool:
    if counts["unresolvedAttributionResponses"] > 0 or counts["retriesUsed"] > 0:
        return True
    if observation.get("protocolIdentityConsistent") is False:
        return True
    return any(_run_unresolved(run) for run in runs)


def _run_unresolved(run: Mapping[str, Any]) -> bool:
    if not _diagnostics_established(run):
        return True
    return run.get("failureAuthority") not in (None, CANDIDATE_OUTPUT)


def _diagnostics_established(run: Mapping[str, Any]) -> bool:
    return (
        run.get("rawOutputRetained") is True
        and run.get("extractionAuthorityEstablished") is True
        and run.get("jsonParseAuthorityEstablished") is True
        and run.get("intendedResponseSchemaApplied") is True
        and run.get("adapterInnerFieldMutation") is False
        and run.get("truncated") is False
        and run.get("outputLimitExceeded") is False
    )


def _six_sealed(runs: list[dict[str, Any]]) -> bool:
    if len(runs) != SCREEN_RUN_COUNT:
        return False
    return all(run.get("sealed") is True for run in runs)


def _qualifying(run: Mapping[str, Any]) -> bool:
    return _diagnostics_established(run) and run.get("failureAuthority") == CANDIDATE_OUTPUT


def _mandatory_failure(
    observation: Mapping[str, Any],
    runs: list[dict[str, Any]],
    reported: int,
) -> bool:
    if reported < 1:
        return False
    if observation.get("attributionCompleteForEveryCountedFailure") is not True:
        return False
    if observation.get("intendedResponseSchemaApplied") is not True:
        return False
    if observation.get("protocolIdentityConsistent") is not True:
        return False
    qualifying = [run for run in runs if _qualifying(run)]
    return len(qualifying) == reported


def _passed(
    observation: Mapping[str, Any],
    runs: list[dict[str, Any]],
    counts: Mapping[str, int],
) -> bool:
    if observation.get("protocolIdentityConsistent") is not True:
        return False
    if counts["completedSealedRuns"] != SCREEN_RUN_COUNT:
        return False
    if counts["schemaValidResponses"] != SCREEN_RUN_COUNT:
        return False
    if counts["candidateOutputSchemaFailures"] != 0:
        return False
    if counts["unresolvedAttributionResponses"] != 0:
        return False
    if counts["blockingInfrastructureFailures"] != 0 or counts["securityBoundaryFailures"] != 0:
        return False
    if len(runs) != SCREEN_RUN_COUNT:
        return False
    return all(_run_passes(run) for run in runs)


def _run_passes(run: Mapping[str, Any]) -> bool:
    return (
        run.get("sealed") is True
        and run.get("failureAuthority") is None
        and _diagnostics_established(run)
    )


def _require_inventory_shape() -> None:
    if SCREEN_RUN_COUNT != 6 or PLANNED_RUNS != 6 or len(CATEGORIES) != 6:
        raise MeasurementError("contradictory-authority")
    if SELECTION_RULE != "minimum-case-id-within-committed-category":
        raise MeasurementError("contradictory-authority")
    if FAILURE_AUTHORITIES[0] != CANDIDATE_OUTPUT:
        raise MeasurementError("contradictory-authority")


def _require_text(document: Mapping[str, Any]) -> None:
    copied = dict(document)
    text = json.dumps(copied)
    if contains_private_marker(copied):
        raise MeasurementError("contradictory-authority")
    if any(marker in text for marker in _FORBIDDEN_MARKERS):
        raise MeasurementError("contradictory-authority")
    if any(name in text for name in _CANDIDATE_NAMES):
        raise MeasurementError("contradictory-authority")


def _selected_cases() -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    for row in select_diagnostic_cases():
        selected.append({field: row[field] for field in _CASE_FIELDS})
    return selected


def _body() -> dict[str, Any]:
    return {
        "applicability": APPLICABILITY,
        "authorizedUseCase": AUTHORIZED_USE_CASE,
        "blockedOutcomes": list(BLOCKED_OUTCOMES),
        "calibrationStatus": "not-approved",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateFailureDistinctFromInfrastructureFailure": True,
        "candidateRejected": False,
        "categories": list(CATEGORIES),
        "cleanupAuthorizationStatus": "not-authorized",
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "diagnosticsRequired": list(DIAGNOSTICS_REQUIRED),
        "effectiveBoundary": APPLICABILITY,
        "effectiveRepositoryState": "not-merged",
        "failureAuthorities": list(FAILURE_AUTHORITIES),
        "furtherExecutionAuthorized": False,
        "governanceDisposition": GOVERNANCE_DISPOSITION,
        "governanceVersion": GOVERNANCE_VERSION,
        "installationAuthorized": False,
        "maximumRetries": 0,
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
        "rawOutputRetention": "bounded-immutable",
        "repetitionsPerCase": 1,
        "resultRootState": "not-created",
        "retroactiveApplicationProhibited": True,
        "retroactiveRejectionPermitted": False,
        "schemaVersion": SCHEMA_VERSION,
        "scoringEffect": "weighted-score-null-until-pass",
        "screenExecuted": False,
        "screenInventoryRole": "governance-contract",
        "screenOutcome": NOT_EXECUTED,
        "screenRunCount": SCREEN_RUN_COUNT,
        "selectedCases": _selected_cases(),
        "selectionEffect": "nonqualifying-until-pass",
        "selectionOutcome": "no-selection",
        "selectionRule": SELECTION_RULE,
        "serialExecution": True,
        "sessionId": SESSION_ID,
        "track11RecordChanged": False,
        "unchangedArtifactsRequired": True,
        "unresolvedOutcomes": list(UNRESOLVED_OUTCOMES),
        "weightedScore": None,
    }


def _digest(document: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    return sha256_text(canonical_dumps(payload))


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    payload[_DIGEST_FIELD] = _digest(payload)
    validate_mandatory_schema_screen(payload)
    return payload


@cache
def _local_schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise SchemaValidationError(SCHEMA_NAME)
    if loaded.get("additionalProperties") is not False or loaded.get("type") != "object":
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    if loaded.get("$id") != SCHEMA_ID:
        raise SchemaError(f"{SCHEMA_NAME} identifier drifted")
    declared = loaded.get("$schema")
    if not isinstance(declared, str) or not declared.endswith(_DRAFT_SUFFIX):
        raise SchemaError(f"{SCHEMA_NAME} draft drifted")
    required = loaded.get("required")
    properties = loaded.get("properties")
    if not isinstance(required, list) or not isinstance(properties, dict):
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    if set(required) != set(properties):
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    Draft202012Validator.check_schema(loaded)
    return loaded
