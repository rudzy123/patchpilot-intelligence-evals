"""Future-candidate roadmap. Discovery in principle does not open a plan or name a successor."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.finalist_budget import RUNTIME_TAG
from patchpilot_intelligence_evals.measurement_plan import (
    PROTOCOL_CANDIDATE_VERSION,
    MeasurementError,
    digest_document,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.schemas import validate as validate_registered
from patchpilot_intelligence_evals.track10a_implementation_review import (
    PLAN_DIGEST as TRACK10A_PLAN_DIGEST,
)

SCHEMA_NAME = "future-candidate-roadmap"
_RECORD = "candidates/authorization/future-candidate-roadmap.json"
SESSION_ID = "intelligence-track-11"
SEALED_ROADMAP = "future-candidate-discovery-justified"
CANDIDATE_DISPOSITION = "candidate-rejection-withheld"
NOT_ISSUED = "not-issued"
REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
_PLAN_DIGEST = "7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75"
_SOURCE_REVISION = "b9d816ab510f9a28dca37cb182e9da8b0226e13c"
_ONNX_REVISION = "10f72e70abf67ac0fd7ebf15bc5854726891d864"
ROADMAP_OUTCOMES: tuple[str, ...] = (
    "future-candidate-discovery-justified",
    "evaluation-program-paused",
    "evaluation-program-closed-no-selection",
    "blocked-by-unresolved-authority",
)
MANDATORY_CRITERIA: tuple[str, ...] = (
    "provenance",
    "license",
    "tokenizer",
    "artifact",
    "storage",
    "hardware",
    "runtime",
    "suitability",
)
BOUNDARY_FIELDS: tuple[str, ...] = (
    "newCandidateDiscoverySessionOnly",
    "noAutomaticReopeningOfImmutableCandidate",
    "currentMandatoryCriteriaApply",
    "schemaCompatibilityPreAcquisitionWhenPublisherStatesIt",
    "acquisitionRequiresLaterPrincipalArchitectReview",
    "validatedInfrastructureMayBeReused",
    "productionIntegrationRequiresCompletedEvaluationAndDisposition",
)
_FALSE_FIELDS: tuple[str, ...] = (
    "authorizesAcquisition",
    "authorizesAutomaticReopening",
    "authorizesDeployment",
    "authorizesPatchPilotIntegration",
    "authorizesProductionIntegration",
    "authorizesRelease",
    "authorizesShadowMode",
    "containsExecutionInstructions",
    "currentExecutionAuthority",
    "furtherExecutionAuthorized",
    "installationAuthorized",
    "namedSuccessorCandidate",
    "productionReady",
    "qualifyingCandidate",
    "track10aPlanReusable",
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


def require_future_candidate_roadmap(document: dict[str, Any]) -> None:
    """Seal discovery in principle. Any other roadmap outcome stays uncommitted."""
    _require_pins()
    _require_text(document)
    _require_identity(document)
    _require_outcome(document)


def build_future_candidate_roadmap() -> dict[str, Any]:
    """Seal the committed roadmap. This does not create a plan, approval, or result root."""
    document = _body()
    require_future_candidate_roadmap(document)
    return _seal(document)


def load_future_candidate_roadmap(root: Path | None = None) -> dict[str, Any]:
    """Load the committed roadmap and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_future_candidate_roadmap():
        raise MeasurementError("record-drift")
    return cast(dict[str, Any], loaded)


def validate_future_candidate_roadmap(instance: object) -> None:
    """Validate one roadmap through the registered schema."""
    validate_registered(SCHEMA_NAME, instance)


def _require_pins() -> None:
    if LFM_MODEL_ID != "LiquidAI/LFM2.5-1.2B-Instruct":
        raise MeasurementError("contradictory-authority")
    if LFM_SOURCE_REVISION != _SOURCE_REVISION or LFM_ONNX_REVISION != _ONNX_REVISION:
        raise MeasurementError("contradictory-authority")
    if PROTOCOL_CANDIDATE_VERSION != LFM_ONNX_REVISION:
        raise MeasurementError("contradictory-authority")
    if RUNTIME_TAG != "v1.31.1":
        raise MeasurementError("contradictory-authority")
    if TRACK10A_PLAN_DIGEST != _PLAN_DIGEST:
        raise MeasurementError("contradictory-authority")


def _require_text(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in _FORBIDDEN):
        raise MeasurementError("contradictory-authority")


def _require_identity(document: dict[str, Any]) -> None:
    expected = {
        "calibrationStatus": "not-approved",
        "candidateDisposition": CANDIDATE_DISPOSITION,
        "candidateModelId": LFM_MODEL_ID,
        "candidatePrecision": "FP32",
        "discoveryPlanDigest": NOT_ISSUED,
        "nextSession": "new-candidate-discovery-session",
        "onnxRevision": LFM_ONNX_REVISION,
        "operatorApproval": NOT_ISSUED,
        "replacementPlanDigest": NOT_ISSUED,
        "resultRootState": "not-created",
        "runtimeVersionTag": RUNTIME_TAG,
        "schemaCompatibilityPassAuthority": "empirical-harness",
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "sourceRevision": LFM_SOURCE_REVISION,
        "track10aPlanDigest": TRACK10A_PLAN_DIGEST,
        "track10aReviewDigest": REVIEW_DIGEST,
    }
    for name, value in expected.items():
        if document.get(name) != value:
            raise MeasurementError("contradictory-authority")
    for name in _FALSE_FIELDS:
        if document.get(name) is not False:
            raise MeasurementError("contradictory-authority")
    if document.get("track10aPlanConsumed") is not True:
        raise MeasurementError("contradictory-authority")
    if "comparisonWinner" not in document or document["comparisonWinner"] is not None:
        raise MeasurementError("contradictory-authority")
    if "weightedScore" not in document or document["weightedScore"] is not None:
        raise MeasurementError("contradictory-authority")
    if document.get("qualifyingCandidateCount") != 0:
        raise MeasurementError("contradictory-authority")
    criteria = document.get("currentMandatoryCriteria")
    if not isinstance(criteria, list) or tuple(criteria) != MANDATORY_CRITERIA:
        raise MeasurementError("contradictory-authority")


def _require_outcome(document: dict[str, Any]) -> None:
    outcome = document.get("roadmapOutcome")
    if outcome not in ROADMAP_OUTCOMES:
        raise MeasurementError("contradictory-authority")
    discovery = document.get("authorizesFutureDiscoveryInPrinciple")
    if discovery is True and outcome != SEALED_ROADMAP:
        raise MeasurementError("contradictory-authority")
    if outcome != SEALED_ROADMAP:
        raise MeasurementError("unsupported-roadmap")
    if discovery is not True:
        raise MeasurementError("contradictory-authority")
    for name in BOUNDARY_FIELDS:
        if document.get(name) is not True:
            raise MeasurementError("contradictory-authority")


def _body() -> dict[str, Any]:
    return {
        "acquisitionRequiresLaterPrincipalArchitectReview": True,
        "authorizesAcquisition": False,
        "authorizesAutomaticReopening": False,
        "authorizesDeployment": False,
        "authorizesFutureDiscoveryInPrinciple": True,
        "authorizesPatchPilotIntegration": False,
        "authorizesProductionIntegration": False,
        "authorizesRelease": False,
        "authorizesShadowMode": False,
        "calibrationStatus": "not-approved",
        "candidateDisposition": CANDIDATE_DISPOSITION,
        "candidateModelId": LFM_MODEL_ID,
        "candidatePrecision": "FP32",
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "currentExecutionAuthority": False,
        "currentMandatoryCriteria": list(MANDATORY_CRITERIA),
        "currentMandatoryCriteriaApply": True,
        "discoveryPlanDigest": NOT_ISSUED,
        "furtherExecutionAuthorized": False,
        "installationAuthorized": False,
        "namedSuccessorCandidate": False,
        "newCandidateDiscoverySessionOnly": True,
        "nextSession": "new-candidate-discovery-session",
        "noAutomaticReopeningOfImmutableCandidate": True,
        "onnxRevision": LFM_ONNX_REVISION,
        "operatorApproval": NOT_ISSUED,
        "productionIntegrationRequiresCompletedEvaluationAndDisposition": True,
        "productionReady": False,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "replacementPlanDigest": NOT_ISSUED,
        "resultRootState": "not-created",
        "roadmapOutcome": SEALED_ROADMAP,
        "runtimeVersionTag": RUNTIME_TAG,
        "schemaCompatibilityPassAuthority": "empirical-harness",
        "schemaCompatibilityPreAcquisitionWhenPublisherStatesIt": True,
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "sourceRevision": LFM_SOURCE_REVISION,
        "track10aPlanConsumed": True,
        "track10aPlanDigest": TRACK10A_PLAN_DIGEST,
        "track10aPlanReusable": False,
        "track10aReviewDigest": REVIEW_DIGEST,
        "validatedInfrastructureMayBeReused": True,
        "weightedScore": None,
    }


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Seal identityDigest with digest_document."""
    return digest_document(document, SCHEMA_NAME, "identityDigest")
