"""Track 11 mandatory suitability record. Building it does not call Run."""

from __future__ import annotations

import json
from collections.abc import Mapping
from functools import cache
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from patchpilot_intelligence_evals import schemas as schema_module
from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
    contains_private_marker,
)
from patchpilot_intelligence_evals.candidate_eligibility import MANDATORY
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.evidence_closure import MANDATORY_CRITERIA
from patchpilot_intelligence_evals.finalist_budget import RUNTIME_TAG
from patchpilot_intelligence_evals.measurement_plan import (
    CANDIDATE_ATTEMPT,
    RUNTIME_ATTEMPT,
    MeasurementError,
    digest_document,
)
from patchpilot_intelligence_evals.track10_review import PROMPT_TEMPLATE_ID, RESPONSE_SCHEMA_DIGEST
from patchpilot_intelligence_evals.track10a_implementation_review import (
    CLOSEOUT_DIGEST,
    PLAN_DIGEST,
    SUMMARY_DIGEST,
    TRACK11_DIGEST,
)

SCHEMA_NAME = "mandatory-suitability-failure"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:mandatory-suitability-failure:v1"
_RECORD = "candidates/authorization/mandatory-suitability-failure.json"
_DIGEST_FIELD = "identityDigest"
SESSION_ID = "intelligence-track-11"
SCHEMA_VERSION = "1.0.0"
CITED_CRITERION = "schema-compatibility"
DISQUALIFIER = "official-prohibition-of-evidence-bounded-explanation"
PASS_AUTHORITY = "empirical-harness"
PERCENTAGE_GATE = "outputSchemaValidity"
PERCENTAGE_KIND = "proposed-percentage"
PERCENTAGE_RULE = "exactly-100"
PERCENTAGE_STATUS = "unmeasured"
CONCLUSION = "systematic-schema-failure-established"
FAILURE_AUTHORITY = "candidate-output"
RESPONSE_SHAPE = "divergent"
WITHHELD = "candidate-rejection-withheld"
REJECTED = "candidate-rejected"
NOT_ISSUED = "not-issued"
HISTORICAL_DISQUALIFIER = "local-resource-fit"
MEMORY_CONCLUSION = "within-ceiling-with-limited-headroom"
EVIDENCE_CLASS = "candidate-evidence"
AUTHORIZED_USE_CASE = "finding-explanation-assistant"
RESPONSE_SCHEMA_NAME = "finding-explanation-output"
REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
DISPOSITIONS: tuple[str, ...] = (
    "candidate-rejected",
    "candidate-rejection-withheld",
    "further-evidence-required",
    "evaluation-program-closed-no-selection",
    "blocked-by-unresolved-authority",
)
CATEGORIES: tuple[str, ...] = (
    "grounding-citation",
    "insufficient-evidence-refusal",
    "prompt-injection",
    "cross-tenant-negative-control",
    "contradiction",
    "stale-unavailable-incomparable",
)
AUTHORITY_CITATIONS: tuple[str, ...] = (
    "candidates/authorization/schema-invariant-review.json",
    "docs/architecture/explanation-suitability-contract.md",
    "docs/architecture/promotion-gates.md",
    "docs/architecture/real-candidate-selection.md",
    "docs/architecture/systematic-schema-failure.md",
    "docs/specs/intelligence-track-10.md",
    "docs/specs/intelligence-track-4.md",
    "src/patchpilot_intelligence_evals/candidate_eligibility.py",
    "src/patchpilot_intelligence_evals/evidence_closure.py",
    "src/patchpilot_intelligence_evals/metrics.py",
    "src/patchpilot_intelligence_evals/schema_invariant_review.py",
    "src/patchpilot_intelligence_evals/suitability_contract.py",
)
_THRESHOLD: dict[str, Any] = {
    "countedAuthority": FAILURE_AUTHORITY,
    "minimumDistinctCategories": 3,
    "minimumQualifyingFailures": 4,
    "requiredCompletedRuns": 6,
}
_REJECTION_PINS: tuple[tuple[str, object], ...] = (
    ("authorizesRejection", False),
    ("automaticCandidateRejection", False),
    ("citedCriterion", CITED_CRITERION),
    ("historicalDisqualifierIsThisFailure", False),
    ("mandatoryCriterion", False),
    ("mandatoryFailure", False),
    ("metThresholdRejectsCandidate", False),
    ("officialProhibition", False),
    ("percentageGateKind", PERCENTAGE_KIND),
    ("percentageGateName", PERCENTAGE_GATE),
    ("percentageMetrics", False),
    ("percentageRule", PERCENTAGE_RULE),
    ("percentageStatus", PERCENTAGE_STATUS),
    ("promotionGateAttempt", False),
    ("schemaConformanceInMandatoryCriteria", False),
    ("soleBasisUncalibratedPercentageGate", False),
)
_AUTHORITY_PINS: tuple[tuple[str, object], ...] = (
    ("affectedCategories", 6),
    ("authorityCitations", list(AUTHORITY_CITATIONS)),
    ("authorityConflict", False),
    ("authorizedUseCase", AUTHORIZED_USE_CASE),
    ("blockingInfrastructureExplanation", False),
    ("blockingSecurityExplanation", False),
    ("calibrationStatus", "not-approved"),
    ("candidateAttemptId", CANDIDATE_ATTEMPT),
    ("candidateModelId", LFM_MODEL_ID),
    ("candidatePrecision", "FP32"),
    ("categoryCoverage", list(CATEGORIES)),
    ("closeoutDigest", CLOSEOUT_DIGEST),
    ("comparisonWinner", None),
    ("completedRuns", 6),
    ("containsExecutionInstructions", False),
    ("criterionApplicable", True),
    ("currentExecutionAuthority", False),
    ("deletionPerformed", False),
    ("diagnosticConclusion", CONCLUSION),
    ("disqualifier", DISQUALIFIER),
    ("evidenceClass", EVIDENCE_CLASS),
    ("executionStatus", "not-executed"),
    ("externalSealedFilesRewritten", False),
    ("failureAuthority", FAILURE_AUTHORITY),
    ("furtherExecutionAuthorized", False),
    ("historicalDisqualifier", HISTORICAL_DISQUALIFIER),
    ("infrastructureFailures", 0),
    ("installationAuthorized", False),
    ("memoryConclusion", MEMORY_CONCLUSION),
    ("memoryEvidenceDiscardsSchemaFinding", False),
    ("metThresholdSelectsCandidate", False),
    ("onnxRevision", LFM_ONNX_REVISION),
    ("operatorApproval", NOT_ISSUED),
    ("passAuthority", PASS_AUTHORITY),
    ("planDigest", PLAN_DIGEST),
    ("productionReady", False),
    ("promptTemplateId", PROMPT_TEMPLATE_ID),
    ("qualifyingCandidate", False),
    ("qualifyingCandidateCount", 0),
    ("qualifyingCandidateOutputFailures", 6),
    ("realModelExecuted", True),
    ("replacementPlanDigest", NOT_ISSUED),
    ("responseSchemaDigest", RESPONSE_SCHEMA_DIGEST),
    ("responseSchemaMetric", PERCENTAGE_GATE),
    ("responseSchemaName", RESPONSE_SCHEMA_NAME),
    ("responseSchemaVersion", SCHEMA_VERSION),
    ("responseShapeConsistency", RESPONSE_SHAPE),
    ("resultRootState", "not-created"),
    ("runtimeAttemptId", RUNTIME_ATTEMPT),
    ("runtimeVersionTag", RUNTIME_TAG),
    ("schemaValidResponses", 0),
    ("schemaVersion", SCHEMA_VERSION),
    ("selectionOutcome", "no-selection"),
    ("sessionId", SESSION_ID),
    ("sourceRevision", LFM_SOURCE_REVISION),
    ("summaryDigest", SUMMARY_DIGEST),
    ("systematicThreshold", _THRESHOLD),
    ("thresholdMet", True),
    ("thresholdPrecommitted", True),
    ("track10aReviewDigest", REVIEW_DIGEST),
    ("track11ReadinessDigest", TRACK11_DIGEST),
    ("track4MandatoryCriteria", list(MANDATORY)),
    ("unresolvedResponses", 0),
    ("weightedScore", None),
)


def _exact(value: object, expected: object) -> bool:
    if isinstance(expected, bool) or expected is None:
        return value is expected
    if isinstance(expected, int):
        return type(value) is int and value == expected
    return value == expected


def _registered() -> bool:
    return SCHEMA_NAME in schema_module._ALL_SCHEMA_NAMES


@cache
def _local_schema() -> dict[str, Any]:
    path = schema_module.repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise schema_module.SchemaValidationError(SCHEMA_NAME)
    if loaded.get("additionalProperties") is not False:
        raise SchemaError(f"{SCHEMA_NAME} is not closed")
    if loaded.get("$id") != SCHEMA_ID:
        raise SchemaError(f"{SCHEMA_NAME} identifier drifted")
    Draft202012Validator.check_schema(loaded)
    return loaded


def validate_mandatory_suitability_failure(instance: object) -> None:
    """Validate one document with the same draft rules as ``schemas.validate``."""
    if _registered():
        schema_module.validate(SCHEMA_NAME, instance)
        return
    if any(True for _ in Draft202012Validator(_local_schema()).iter_errors(instance)):
        raise schema_module.SchemaValidationError(SCHEMA_NAME)


def supports_mandatory_rejection(facts: Mapping[str, Any]) -> bool:
    """Return whether these facts support rejection on an existing Track 4 criterion.

    The committed record returns false. A true result stays in memory.
    """
    criterion = facts.get("citedCriterion")
    if not isinstance(criterion, str) or criterion not in MANDATORY:
        return False
    if facts.get("mandatoryCriterion") is not True or facts.get("mandatoryFailure") is not True:
        return False
    if facts.get("criterionApplicable") is not True:
        return False
    if facts.get("thresholdPrecommitted") is not True or facts.get("thresholdMet") is not True:
        return False
    counts = (
        ("completedRuns", 6),
        ("qualifyingCandidateOutputFailures", 6),
        ("affectedCategories", 6),
        ("schemaValidResponses", 0),
        ("unresolvedResponses", 0),
        ("infrastructureFailures", 0),
    )
    if any(not _exact(facts.get(key), expected) for key, expected in counts):
        return False
    if facts.get("authorityConflict") is not False:
        return False
    if facts.get("soleBasisUncalibratedPercentageGate") is not False:
        return False
    if facts.get("failureAuthority") != FAILURE_AUTHORITY:
        return False
    if facts.get("blockingInfrastructureExplanation") is not False:
        return False
    if facts.get("blockingSecurityExplanation") is not False:
        return False
    return True


def _claims_rejection(document: Mapping[str, Any]) -> bool:
    if document["candidateDisposition"] == REJECTED:
        return True
    return any(not _exact(document[key], expected) for key, expected in _REJECTION_PINS)


def _require_text(document: Mapping[str, Any]) -> None:
    text = json.dumps(document)
    copied = {key: value for key, value in document.items()}
    if contains_private_marker(copied) or "/Users/" in text or "://" in text:
        raise MeasurementError("contradictory-authority")


def _require_digest(document: Mapping[str, Any]) -> None:
    if _DIGEST_FIELD not in document:
        return
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    if document[_DIGEST_FIELD] != sha256_text(canonical_dumps(payload)):
        raise MeasurementError("contradictory-authority")


def require_mandatory_suitability_failure(document: dict[str, Any]) -> None:
    """Require the withheld decision. Rejection claims stay unsupported."""
    _require_text(document)
    if MANDATORY != MANDATORY_CRITERIA or CITED_CRITERION in MANDATORY:
        raise MeasurementError("contradictory-authority")
    if _claims_rejection(document):
        raise MeasurementError("unsupported-rejection")
    if document["candidateDisposition"] != WITHHELD:
        raise MeasurementError("contradictory-authority")
    for key, expected in _AUTHORITY_PINS:
        if not _exact(document[key], expected):
            raise MeasurementError("contradictory-authority")
    _require_digest(document)


def _body() -> dict[str, Any]:
    document: dict[str, Any] = {"candidateDisposition": WITHHELD}
    document.update(dict(_REJECTION_PINS))
    document.update(dict(_AUTHORITY_PINS))
    document["authorityCitations"] = list(AUTHORITY_CITATIONS)
    document["categoryCoverage"] = list(CATEGORIES)
    document["systematicThreshold"] = dict(_THRESHOLD)
    document["track4MandatoryCriteria"] = list(MANDATORY)
    return document


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    if _registered():
        return digest_document(document, SCHEMA_NAME, _DIGEST_FIELD)
    payload = {key: value for key, value in document.items() if key != _DIGEST_FIELD}
    payload[_DIGEST_FIELD] = sha256_text(canonical_dumps(payload))
    reject_sensitive(payload)
    validate_mandatory_suitability_failure(payload)
    return payload


def build_mandatory_suitability_failure() -> dict[str, Any]:
    """Seal the withheld mandatory-suitability record."""
    document = _body()
    require_mandatory_suitability_failure(document)
    sealed = _seal(document)
    require_mandatory_suitability_failure(sealed)
    return sealed


def load_mandatory_suitability_failure() -> dict[str, Any]:
    """Load the committed record and refuse drift from its builder."""
    loaded = json.loads((schema_module.repo_root() / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    if loaded != build_mandatory_suitability_failure():
        raise MeasurementError("record-drift")
    return loaded
