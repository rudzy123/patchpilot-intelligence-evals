"""Candidate rejection disposition.

The sealed record withholds rejection. Building it does not call Run.
"""

from __future__ import annotations

import json
from typing import Any

from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.finalist_budget import RUNTIME_TAG
from patchpilot_intelligence_evals.inference_retry_plan import CONSUMED_RETRY_PLAN_DIGEST
from patchpilot_intelligence_evals.measurement_plan import (
    CANDIDATE_ATTEMPT,
    RUNTIME_ATTEMPT,
    MeasurementError,
    authority,
    digest_document,
)
from patchpilot_intelligence_evals.schema_diagnostic_plan import load_schema_diagnostic_plan
from patchpilot_intelligence_evals.schemas import repo_root, validate
from patchpilot_intelligence_evals.track8b_r2_records import PLAN_DIGEST as R2_PLAN_DIGEST
from patchpilot_intelligence_evals.track8b_records import APPROVED_PLAN_DIGEST
from patchpilot_intelligence_evals.track9a_records import PLAN_DIGEST as TRACK9A_IMPORTED_DIGEST
from patchpilot_intelligence_evals.track10a_implementation_review import (
    CLOSEOUT_DIGEST as REVIEW_CLOSEOUT_DIGEST,
)
from patchpilot_intelligence_evals.track10a_implementation_review import (
    PLAN_DIGEST as REVIEW_PLAN_DIGEST,
)
from patchpilot_intelligence_evals.track10a_implementation_review import (
    SUMMARY_DIGEST as REVIEW_SUMMARY_DIGEST,
)
from patchpilot_intelligence_evals.track10a_implementation_review import (
    TRACK11_DIGEST as REVIEW_READINESS_DIGEST,
)
from patchpilot_intelligence_evals.track10a_implementation_review import (
    load_track10a_implementation_review,
)

SCHEMA_NAME = "candidate-rejection-disposition"
SCHEMA_ID = "urn:patchpilot-intelligence-evals:schema:candidate-rejection-disposition:v1"
_RECORD = "candidates/authorization/candidate-rejection-disposition.json"
SESSION_ID = "intelligence-track-11"
MODEL_ID = "LiquidAI/LFM2.5-1.2B-Instruct"
SOURCE_REVISION = "b9d816ab510f9a28dca37cb182e9da8b0226e13c"
ONNX_REVISION = "10f72e70abf67ac0fd7ebf15bc5854726891d864"
PRECISION = "FP32"
RUNTIME_VERSION = "v1.31.1"
CANDIDATE_ATTEMPT_ID = "cd-20b7ceee37a62cba"
RUNTIME_ATTEMPT_ID = "rp-c2fe1c88f694fc1e"
TRACK10A_PLAN_DIGEST = "7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75"
REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
SUMMARY_DIGEST = "65e5644e9b335f01aca61a1b0eed520f59e7c97a0a5bd3c3a2db68d65c614063"
CLOSEOUT_DIGEST = "0dc4601b10200f6f586918f7dcecaee00b0dbbc4aac86136176b445fdc7df74f"
EXTERNAL_READINESS_DIGEST = "effb48a9b5ecba238b45ef2cbacfc54ca0bde74fcf8211d55424e855687c7742"
TRACK8B_PLAN_DIGEST = "8280ec639abd60edad7d49c1129d691822c17be06d7ef15aa2fcb5425bdbf0a2"
TRACK8B_R1_PLAN_DIGEST = "572fc9da2bf5c3d378a56764672617849d317df293fdbc29d85b40e70ae27d2b"
TRACK8B_R2_PLAN_DIGEST = "2133054bea8db11822cc65f6ea9c45f1ba1500f1aef67d314fbccca764155350"
TRACK9A_PLAN_DIGEST = "6c4a9e6c64a3afe3c1cbb36d19985880beb067fdb9b5634752e8c4d1482560f1"
SEALED_DISPOSITION = "candidate-rejection-withheld"
SEALED_REJECTION_REASON = "not-applicable"
REJECTION_SCOPE = "current-finding-explanation-assistant-program"
DISPOSITION_TOKENS: tuple[str, ...] = (
    "candidate-rejected",
    "candidate-rejection-withheld",
    "further-evidence-required",
    "evaluation-program-closed-no-selection",
    "blocked-by-unresolved-authority",
)
REJECTION_REASONS: tuple[str, ...] = (
    "not-applicable",
    "systematic-response-schema-failure",
)
_AUTHORITY = {
    "calibrationStatus": "not-approved",
    "installationAuthorized": False,
    "productionReady": False,
    "schemaVersion": "1.0.0",
    "selectionOutcome": "no-selection",
}
_FORBIDDEN = (
    "/home/",
    "/var/",
    "/Users/",
    "http://",
    "https://",
    "InferenceSession",
    "onnxruntime",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
)


def _historical_plans() -> list[dict[str, Any]]:
    rows = (
        (TRACK8B_PLAN_DIGEST, "track-8b"),
        (TRACK8B_R1_PLAN_DIGEST, "track-8b-r1"),
        (TRACK8B_R2_PLAN_DIGEST, "track-8b-r2"),
        (TRACK9A_PLAN_DIGEST, "track-9a"),
    )
    return [{"planDigest": digest, "reusable": False, "track": track} for digest, track in rows]


def _body() -> dict[str, Any]:
    """Assemble the withheld disposition before its digest is sealed."""
    return {
        **authority(),
        "affectedCategories": 6,
        "applicableSuitabilityCapability": "schema-compatibility",
        "authorizesRejection": False,
        "authorityConflict": False,
        "automaticCandidateRejection": False,
        "candidateAttemptId": CANDIDATE_ATTEMPT_ID,
        "candidateDisposition": SEALED_DISPOSITION,
        "candidateModelId": MODEL_ID,
        "candidatePrecision": PRECISION,
        "closeoutDigest": CLOSEOUT_DIGEST,
        "committedPlanExecutionStatus": "not-executed",
        "committedPlanRealModelExecuted": False,
        "comparisonWinner": None,
        "completedRuns": 6,
        "containsAbsolutePath": False,
        "containsExecutionInstructions": False,
        "containsSecret": False,
        "criterionApplicable": True,
        "currentExecutionAuthority": False,
        "diagnosticConclusion": "systematic-schema-failure-established",
        "evidenceClass": "candidate-evidence",
        "externalReadinessDigest": EXTERNAL_READINESS_DIGEST,
        "furtherExecutionAuthorized": False,
        "futurePlanDigest": "not-issued",
        "historicalConsumedPlans": _historical_plans(),
        "historicalPlansReusable": False,
        "infrastructureFailures": 0,
        "mandatoryCriterion": False,
        "mandatoryFailureSupported": False,
        "negativeEvidenceRetained": True,
        "observedRealModelExecuted": True,
        "onnxRevision": ONNX_REVISION,
        "operatorApproval": "not-issued",
        "percentageMetrics": False,
        "planDigest": TRACK10A_PLAN_DIGEST,
        "planDisposition": "consumed",
        "planReusable": False,
        "positiveEvidenceRetained": True,
        "promotionGateAttempt": False,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "qualifyingCandidateOutputFailures": 6,
        "rejectionClaimMade": False,
        "rejectionReason": SEALED_REJECTION_REASON,
        "rejectionScope": REJECTION_SCOPE,
        "rejectionWouldMeanProgramRemovalOnly": True,
        "replacementPlanDigest": "not-issued",
        "responseFailureAuthority": "candidate-output",
        "responseShapeConsistency": "divergent",
        "resultRootState": "not-created",
        "reviewDigest": REVIEW_DIGEST,
        "runtimeAttemptId": RUNTIME_ATTEMPT_ID,
        "runtimeVersionTag": RUNTIME_VERSION,
        "schemaValidResponses": 0,
        "sessionId": SESSION_ID,
        "soleBasisUncalibratedPercentageGate": False,
        "sourceRevision": SOURCE_REVISION,
        "summaryDigest": SUMMARY_DIGEST,
        "thresholdMet": True,
        "thresholdPrecommitted": True,
        "unresolvedResponses": 0,
        "weightedScore": None,
    }


def validate_candidate_rejection_disposition(instance: object) -> None:
    """Validate one document through the registered schema."""
    validate(SCHEMA_NAME, instance)


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    """Digest one record with digest_document."""
    return digest_document(document, SCHEMA_NAME, "identityDigest")


def _reject_markers(document: dict[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in _FORBIDDEN) or ".." in text:
        raise MeasurementError("identity")


def _require_imported_pins() -> None:
    """Keep this record pinned to the committed candidate and Track 10A identities."""
    if authority() != _AUTHORITY:
        raise MeasurementError("contradictory-authority")
    if (
        LFM_MODEL_ID != MODEL_ID
        or LFM_SOURCE_REVISION != SOURCE_REVISION
        or LFM_ONNX_REVISION != ONNX_REVISION
    ):
        raise MeasurementError("record-drift")
    if RUNTIME_TAG != RUNTIME_VERSION:
        raise MeasurementError("record-drift")
    if CANDIDATE_ATTEMPT != CANDIDATE_ATTEMPT_ID or RUNTIME_ATTEMPT != RUNTIME_ATTEMPT_ID:
        raise MeasurementError("record-drift")
    if (
        APPROVED_PLAN_DIGEST != TRACK8B_PLAN_DIGEST
        or CONSUMED_RETRY_PLAN_DIGEST != TRACK8B_R1_PLAN_DIGEST
        or R2_PLAN_DIGEST != TRACK8B_R2_PLAN_DIGEST
        or TRACK9A_IMPORTED_DIGEST != TRACK9A_PLAN_DIGEST
    ):
        raise MeasurementError("record-drift")
    if (
        REVIEW_PLAN_DIGEST != TRACK10A_PLAN_DIGEST
        or REVIEW_SUMMARY_DIGEST != SUMMARY_DIGEST
        or REVIEW_CLOSEOUT_DIGEST != CLOSEOUT_DIGEST
        or REVIEW_READINESS_DIGEST != EXTERNAL_READINESS_DIGEST
    ):
        raise MeasurementError("record-drift")
    plan = load_schema_diagnostic_plan()
    if plan["planDigest"] != TRACK10A_PLAN_DIGEST:
        raise MeasurementError("record-drift")
    if plan["executionStatus"] != "not-executed" or plan["realModelExecuted"] is not False:
        raise MeasurementError("record-drift")
    if plan["replacementPlanDigest"] != "not-issued":
        raise MeasurementError("record-drift")
    review = load_track10a_implementation_review()
    if (
        review["reviewDigest"] != REVIEW_DIGEST
        or review["planDigest"] != TRACK10A_PLAN_DIGEST
        or review["summaryDigest"] != SUMMARY_DIGEST
        or review["closeoutDigest"] != CLOSEOUT_DIGEST
        or review["track11ReadinessDigest"] != EXTERNAL_READINESS_DIGEST
    ):
        raise MeasurementError("record-drift")
    if (
        review["authorizesRejection"] is not False
        or review["automaticCandidateRejection"] is not False
    ):
        raise MeasurementError("record-drift")


def _require_frozen(document: dict[str, Any]) -> None:
    if document["weightedScore"] is not None:
        raise MeasurementError("contradictory-authority")
    if document["qualifyingCandidate"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["qualifyingCandidateCount"] != 0:
        raise MeasurementError("contradictory-authority")
    if document["selectionOutcome"] != "no-selection":
        raise MeasurementError("contradictory-authority")
    if document["furtherExecutionAuthorized"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["calibrationStatus"] != "not-approved":
        raise MeasurementError("contradictory-authority")
    if document["comparisonWinner"] is not None:
        raise MeasurementError("contradictory-authority")
    if document["productionReady"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["installationAuthorized"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["automaticCandidateRejection"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["authorizesRejection"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["currentExecutionAuthority"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["sessionId"] != SESSION_ID:
        raise MeasurementError("contradictory-authority")


def _require_operations(document: dict[str, Any]) -> None:
    if (
        document["futurePlanDigest"] != "not-issued"
        or document["replacementPlanDigest"] != "not-issued"
    ):
        raise MeasurementError("plan-issued")
    if document["operatorApproval"] != "not-issued":
        raise MeasurementError("approval-issued")
    if document["resultRootState"] != "not-created":
        raise MeasurementError("result-root-created")
    if document["containsExecutionInstructions"] is not False:
        raise MeasurementError("execution-instructions")
    if document["containsAbsolutePath"] is not False or document["containsSecret"] is not False:
        raise MeasurementError("identity")
    if document["planReusable"] is not False or document["historicalPlansReusable"] is not False:
        raise MeasurementError("plan-reusable")
    if document["planDisposition"] != "consumed":
        raise MeasurementError("plan-reusable")
    if document["historicalConsumedPlans"] != _historical_plans():
        raise MeasurementError("plan-reusable")


def _evidence_counts_hold(document: dict[str, Any]) -> bool:
    return (
        document["criterionApplicable"] is True
        and document["thresholdPrecommitted"] is True
        and document["thresholdMet"] is True
        and document["completedRuns"] == 6
        and document["qualifyingCandidateOutputFailures"] == 6
        and document["affectedCategories"] == 6
        and document["schemaValidResponses"] == 0
        and document["unresolvedResponses"] == 0
        and document["infrastructureFailures"] == 0
        and document["authorityConflict"] is False
        and document["responseFailureAuthority"] == "candidate-output"
    )


def _conjunction(document: dict[str, Any]) -> bool:
    """Return whether every committed rejection conjunct holds."""
    return (
        document["mandatoryCriterion"] is True
        and document["soleBasisUncalibratedPercentageGate"] is False
        and _evidence_counts_hold(document)
    )


def _require_sealed_facts(document: dict[str, Any]) -> None:
    if document["candidateModelId"] != MODEL_ID or document["sourceRevision"] != SOURCE_REVISION:
        raise MeasurementError("contradictory-authority")
    if document["onnxRevision"] != ONNX_REVISION or document["candidatePrecision"] != PRECISION:
        raise MeasurementError("contradictory-authority")
    if document["runtimeVersionTag"] != RUNTIME_VERSION:
        raise MeasurementError("contradictory-authority")
    if document["candidateAttemptId"] != CANDIDATE_ATTEMPT_ID:
        raise MeasurementError("contradictory-authority")
    if document["runtimeAttemptId"] != RUNTIME_ATTEMPT_ID:
        raise MeasurementError("contradictory-authority")
    if document["schemaVersion"] != "1.0.0":
        raise MeasurementError("contradictory-authority")
    if document["planDigest"] != TRACK10A_PLAN_DIGEST or document["reviewDigest"] != REVIEW_DIGEST:
        raise MeasurementError("contradictory-authority")
    if document["summaryDigest"] != SUMMARY_DIGEST or document["closeoutDigest"] != CLOSEOUT_DIGEST:
        raise MeasurementError("contradictory-authority")
    if document["externalReadinessDigest"] != EXTERNAL_READINESS_DIGEST:
        raise MeasurementError("contradictory-authority")
    if document["committedPlanExecutionStatus"] != "not-executed":
        raise MeasurementError("contradictory-authority")
    if document["committedPlanRealModelExecuted"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["observedRealModelExecuted"] is not True:
        raise MeasurementError("contradictory-authority")
    if document["diagnosticConclusion"] != "systematic-schema-failure-established":
        raise MeasurementError("contradictory-authority")
    if document["responseShapeConsistency"] != "divergent":
        raise MeasurementError("contradictory-authority")
    if document["evidenceClass"] != "candidate-evidence":
        raise MeasurementError("contradictory-authority")
    if document["applicableSuitabilityCapability"] != "schema-compatibility":
        raise MeasurementError("contradictory-authority")
    if document["percentageMetrics"] is not False or document["promotionGateAttempt"] is not False:
        raise MeasurementError("contradictory-authority")
    if (
        document["positiveEvidenceRetained"] is not True
        or document["negativeEvidenceRetained"] is not True
    ):
        raise MeasurementError("contradictory-authority")
    if document["rejectionWouldMeanProgramRemovalOnly"] is not True:
        raise MeasurementError("contradictory-authority")
    if document["rejectionClaimMade"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["rejectionScope"] != REJECTION_SCOPE:
        raise MeasurementError("contradictory-authority")
    if document["mandatoryFailureSupported"] is not False:
        raise MeasurementError("unsupported-rejection")


def _require_semantics(document: dict[str, Any]) -> None:
    _reject_markers(document)
    _require_frozen(document)
    _require_operations(document)
    _require_sealed_facts(document)
    if document["candidateDisposition"] == "candidate-rejected":
        if not _conjunction(document):
            raise MeasurementError("unsupported-rejection")
        return
    if document["rejectionReason"] != SEALED_REJECTION_REASON:
        raise MeasurementError("unsupported-rejection")
    if document["candidateDisposition"] != SEALED_DISPOSITION:
        raise MeasurementError("contradictory-authority")
    if document["mandatoryCriterion"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["soleBasisUncalibratedPercentageGate"] is not False:
        raise MeasurementError("unsupported-rejection")
    if not _evidence_counts_hold(document):
        raise MeasurementError("contradictory-authority")


def require_candidate_rejection_disposition(document: dict[str, Any]) -> None:
    """Require withheld rejection unless an in-memory mandatory conjunction holds."""
    validate_candidate_rejection_disposition(document)
    _require_imported_pins()
    _require_semantics(document)


def build_candidate_rejection_disposition() -> dict[str, Any]:
    """Seal the withheld disposition. This does not write a rejection."""
    document = _body()
    _require_semantics(document)
    sealed = _seal(document)
    require_candidate_rejection_disposition(sealed)
    return sealed


def load_candidate_rejection_disposition() -> dict[str, Any]:
    """Return the committed disposition and refuse drift from its builder."""
    loaded = json.loads((repo_root() / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    document = build_candidate_rejection_disposition()
    if loaded != document:
        raise MeasurementError("record-drift")
    return loaded
