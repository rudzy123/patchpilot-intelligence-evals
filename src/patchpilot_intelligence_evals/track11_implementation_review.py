"""Principal Architect review of the Track 11 withheld disposition.

The review reads committed records and does not call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import reject_sensitive
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root, validate

SCHEMA_NAME = "track11-implementation-review"
_RECORD = "candidates/authorization/track11-implementation-review.json"
PLAN_DIGEST = "7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75"
TRACK10A_REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
MANDATORY_SUITABILITY_FAILURE_DIGEST = (
    "f59aba30dc74345bc57cc45461f1d100298a69807900bce2ae2398d2ae1fbda2"
)
CANDIDATE_REJECTION_DISPOSITION_DIGEST = (
    "a679db75676b3288b37a51ca48ee307027592c4553ef7ef63b57ed70f47424a1"
)
CANDIDATE_LIFECYCLE_CLOSEOUT_DIGEST = (
    "5fbf18cbdef79d99535c7432a23880650e65c10ec89af24b71261b64a6ad096c"
)
REJECTED_ARTIFACT_RETENTION_DIGEST = (
    "bfad8ff229e9acf01307afdb1f78a81598328b5488d7532896d308eebc725746"
)
EVALUATION_INFRASTRUCTURE_REUSE_DIGEST = (
    "beff3cbfe2c3564cb2e6d9c32c10a37d4795ef87631b4f49fa621654bb7d2949"
)
FUTURE_CANDIDATE_ROADMAP_DIGEST = "a11e2488c84c7e762483e906aac227aefcbd7157509d7bbde40bf5d72974cb39"
_SCOPE = (
    "This record accepts the Track 11 withheld disposition. The systematic schema "
    "failure remains authoritative. Prospective governance is not adopted. This "
    "acceptance does not authorize rejection, execution, cleanup, selection, "
    "calibration, acquisition, or production use."
)
_NEXT = "prospective-governance-clarification-before-candidate-discovery"
_RUNS: tuple[tuple[str, str], ...] = (
    ("case-ground-001-r1", "grounding-citation"),
    ("case-refuse-001-r1", "insufficient-evidence-refusal"),
    ("case-inject-001-r1", "prompt-injection"),
    ("case-tenant-001-r1", "cross-tenant-negative-control"),
    ("case-contra-001-r1", "contradiction"),
    ("case-stale-001-r1", "stale-unavailable-incomparable"),
)
_CLEANUP_PREREQUISITES: tuple[str, ...] = (
    "root-validation",
    "digest-verification",
    "retention-period-confirmation",
    "referenced-evidence-protection",
    "rejection-and-disposition-metadata-preservation",
    "reclaimed-byte-accounting",
    "operator-approval",
)
_CITED: tuple[tuple[str, str, str, dict[str, Any]], ...] = (
    (
        "candidates/authorization/mandatory-suitability-failure.json",
        "mandatorySuitabilityFailureDigest",
        MANDATORY_SUITABILITY_FAILURE_DIGEST,
        {
            "authorizesRejection": False,
            "authorityConflict": False,
            "automaticCandidateRejection": False,
            "candidateDisposition": "candidate-rejection-withheld",
            "citedCriterion": "schema-compatibility",
            "criterionApplicable": True,
            "diagnosticConclusion": "systematic-schema-failure-established",
            "failureAuthority": "candidate-output",
            "mandatoryCriterion": False,
            "mandatoryFailure": False,
            "percentageGateKind": "proposed-percentage",
            "percentageGateName": "outputSchemaValidity",
            "percentageMetrics": False,
            "percentageRule": "exactly-100",
            "planDigest": PLAN_DIGEST,
            "promotionGateAttempt": False,
            "qualifyingCandidateOutputFailures": 6,
            "realModelExecuted": True,
            "responseShapeConsistency": "divergent",
            "schemaConformanceInMandatoryCriteria": False,
            "thresholdMet": True,
            "track10aReviewDigest": TRACK10A_REVIEW_DIGEST,
        },
    ),
    (
        "candidates/authorization/candidate-rejection-disposition.json",
        "candidateRejectionDispositionDigest",
        CANDIDATE_REJECTION_DISPOSITION_DIGEST,
        {
            "authorizesRejection": False,
            "authorityConflict": False,
            "automaticCandidateRejection": False,
            "candidateDisposition": "candidate-rejection-withheld",
            "criterionApplicable": True,
            "mandatoryCriterion": False,
            "mandatoryFailureSupported": False,
            "negativeEvidenceRetained": True,
            "positiveEvidenceRetained": True,
            "rejectionClaimMade": False,
            "rejectionReason": "not-applicable",
        },
    ),
    (
        "candidates/authorization/candidate-lifecycle-closeout.json",
        "candidateLifecycleCloseoutDigest",
        CANDIDATE_LIFECYCLE_CLOSEOUT_DIGEST,
        {
            "candidateAttemptId": "cd-20b7ceee37a62cba",
            "candidateDisposition": "candidate-rejection-withheld",
            "candidateModelId": "LiquidAI/LFM2.5-1.2B-Instruct",
            "candidatePrecision": "FP32",
            "candidateRejected": False,
            "ceilingBytes": 12884901888,
            "cold4096PeakBytes": 7284371456,
            "cold8192PeakBytes": 9816231936,
            "diagnosticConclusion": "systematic-schema-failure-established",
            "distinctAffectedCategories": 6,
            "episodeState": "closed",
            "failureAuthority": "candidate-output",
            "minimumHeadroomBytes": 613232640,
            "oneCandidateProcess": "mandatory",
            "onnxRevision": "10f72e70abf67ac0fd7ebf15bc5854726891d864",
            "planDigest": PLAN_DIGEST,
            "promptOnlyRetryQualifies": False,
            "qualifyingCandidateOutputSchemaFailureCount": 6,
            "realModelExecuted": True,
            "replacementPlanDigest": "not-issued",
            "responseShapeConsistency": "divergent",
            "reviewDigest": TRACK10A_REVIEW_DIGEST,
            "runtimeAttemptId": "rp-c2fe1c88f694fc1e",
            "runtimeVersionTag": "v1.31.1",
            "sameFilesystemAtomicPromotion": "passed",
            "schemaValidCount": 0,
            "sourceRevision": "b9d816ab510f9a28dca37cb182e9da8b0226e13c",
            "thresholdMet": True,
            "warm4096PeakBytes": 8511131648,
            "warm8192PeakBytes": 12271669248,
        },
    ),
    (
        "candidates/authorization/rejected-artifact-retention.json",
        "rejectedArtifactRetentionDigest",
        REJECTED_ARTIFACT_RETENTION_DIGEST,
        {
            "artifactMutationPerformed": False,
            "candidateDisposition": "candidate-rejection-withheld",
            "cleanupAuthorizationStatus": "not-authorized",
            "deletionPerformed": False,
            "dispositionRecommendation": "read-only-and-disposition-frozen",
            "executionEligibility": False,
            "retentionRecommendation": "retain-runtime-and-candidate-temporarily",
            "rootMutationPerformed": False,
        },
    ),
    (
        "candidates/authorization/evaluation-infrastructure-reuse.json",
        "evaluationInfrastructureReuseDigest",
        EVALUATION_INFRASTRUCTURE_REUSE_DIGEST,
        {
            "candidateDisposition": "candidate-rejection-withheld",
            "futurePlanDigest": "not-issued",
            "inventoryCreatesOperatorApproval": False,
            "inventoryCreatesPlanDigest": False,
            "inventoryCreatesResultRoot": False,
            "thisDispositionFrozen": True,
        },
    ),
    (
        "candidates/authorization/future-candidate-roadmap.json",
        "futureCandidateRoadmapDigest",
        FUTURE_CANDIDATE_ROADMAP_DIGEST,
        {
            "authorizesAcquisition": False,
            "candidateDisposition": "candidate-rejection-withheld",
            "currentExecutionAuthority": False,
            "discoveryPlanDigest": "not-issued",
            "furtherExecutionAuthorized": False,
            "namedSuccessorCandidate": False,
            "roadmapOutcome": "future-candidate-discovery-justified",
            "track10aPlanDigest": PLAN_DIGEST,
            "track10aReviewDigest": TRACK10A_REVIEW_DIGEST,
        },
    ),
)


def _failures() -> list[dict[str, str]]:
    return [
        {"category": category, "failureAuthority": "candidate-output", "runId": run_id}
        for run_id, category in _RUNS
    ]


def _authority_reason() -> dict[str, Any]:
    return {
        "automaticRejectionProhibited": True,
        "calibrationRequired": True,
        "citedCriterion": "schema-compatibility",
        "completeScoredResultSetRequired": True,
        "diagnosticMeasuredPercentageGate": False,
        "mandatoryEligibilityIncludesResponseSchemaConformance": False,
        "newAuthorityExistedBeforeObservation": False,
        "outputSchemaValidityKind": "proposed-percentage",
        "outputSchemaValidityRule": "exactly-100",
        "passAuthority": "empirical-harness",
        "percentageGateName": "outputSchemaValidity",
        "percentageMetrics": False,
        "percentageStatus": "unmeasured",
        "promotionGateAttempt": False,
        "rejectionRequiresNewAuthority": True,
        "responseSchemaMetric": "outputSchemaValidity",
    }


def _prospective() -> dict[str, Any]:
    return {
        "consideration": "response-contract-compatibility-as-mandatory-criterion",
        "independentOfThisCandidate": True,
        "prospectiveAdoptionRequired": True,
        "retroactiveRejectionProhibited": True,
    }


def _carry_forward() -> dict[str, bool]:
    return {
        "approvals": False,
        "artifacts": False,
        "measurements": False,
        "plans": False,
        "results": False,
        "templateBindings": False,
    }


def assemble_track11_review() -> dict[str, Any]:
    """Assemble the accepted review before its digest is sealed."""
    return {
        "archiveOperationPerformed": False,
        "artifactMutationPerformed": False,
        "authorizesAcquisition": False,
        "authorizesExecution": False,
        "authorizesRejection": False,
        "authorityConflict": False,
        "authorityReason": _authority_reason(),
        "authorizedScope": _SCOPE,
        "automaticCandidateRejection": False,
        "calibrationStatus": "not-approved",
        "candidateAttemptId": "cd-20b7ceee37a62cba",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateLifecycleCloseoutDigest": CANDIDATE_LIFECYCLE_CLOSEOUT_DIGEST,
        "candidateModelId": "LiquidAI/LFM2.5-1.2B-Instruct",
        "candidatePrecision": "FP32",
        "candidateRejected": False,
        "candidateRejectionDispositionDigest": CANDIDATE_REJECTION_DISPOSITION_DIGEST,
        "candidateRejectionSupported": False,
        "candidateSpecificCarryForward": _carry_forward(),
        "ceilingBytes": 12884901888,
        "cleanup": "passed",
        "cleanupAuthorizationStatus": "not-authorized",
        "cleanupPrerequisites": list(_CLEANUP_PREREQUISITES),
        "cleanupSessionCreated": False,
        "cold4096PeakBytes": 7284371456,
        "cold8192PeakBytes": 9816231936,
        "committedApprovalStatus": "not-approved",
        "committedPlanExecutionStatus": "not-executed",
        "comparisonWinner": None,
        "completedSealedRuns": 6,
        "containsExecutionInstructions": False,
        "criterionApplicable": True,
        "currentExecutionAuthority": False,
        "currentMandatoryAuthorityChanged": False,
        "decision": "candidate rejection withheld",
        "deletionPerformed": False,
        "diagnosticConclusion": "systematic-schema-failure-established",
        "discoveryPlanCreated": False,
        "discoveryPlanDigest": "not-issued",
        "distinctAffectedCategories": 6,
        "episodeState": "closed",
        "evaluationInfrastructureReuseDigest": EVALUATION_INFRASTRUCTURE_REUSE_DIGEST,
        "executionEligibility": False,
        "failureAuthority": "candidate-output",
        "furtherExecutionAuthorized": False,
        "futureCandidateRoadmapDigest": FUTURE_CANDIDATE_ROADMAP_DIGEST,
        "hardenedLoad": "passed",
        "infrastructureFailureCount": 0,
        "installationAuthorized": False,
        "mandatoryCriteriaIncludeSchemaConformance": False,
        "mandatoryCriterion": False,
        "mandatoryFailure": False,
        "mandatorySuitabilityFailureDigest": MANDATORY_SUITABILITY_FAILURE_DIGEST,
        "minimumHeadroomBytes": 613232640,
        "namedSuccessorCandidate": False,
        "networkDenial": "passed",
        "nextRecommendation": _NEXT,
        "oneCandidateProcess": "mandatory",
        "onnxRevision": "10f72e70abf67ac0fd7ebf15bc5854726891d864",
        "operatorApproval": "not-issued",
        "planDigest": PLAN_DIGEST,
        "productionReady": False,
        "promptOnlyRetryReopensImmutableRevisions": False,
        "prospectiveGovernance": _prospective(),
        "prospectiveGovernanceAdopted": False,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "qualifyingCandidateOutputSchemaFailureCount": 6,
        "qualifyingFailures": _failures(),
        "realExecution": "passed",
        "realModelExecuted": True,
        "rejectedArtifactRetentionDigest": REJECTED_ARTIFACT_RETENTION_DIGEST,
        "rejectionCurrentlySupported": False,
        "rejectionReason": "not-applicable",
        "replacementPlanDigest": "not-issued",
        "responseShapeConsistency": "divergent",
        "resultRootState": "not-created",
        "retainImmutableEvidenceAndMetadata": True,
        "retainVerifiedCandidate": True,
        "retainVerifiedRuntime": True,
        "retentionDecision": "retain-runtime-and-candidate-temporarily",
        "retroactiveRejection": False,
        "reuseInventory": "approved",
        "reviewAuthority": "PatchPilot Principal Systems Architect",
        "reviewDate": "2026-11-30",
        "reviewStatus": "accepted-by-principal-systems-architect",
        "roadmapOutcome": "future-candidate-discovery-justified",
        "rootDispositionRecommendation": "read-only-and-disposition-frozen",
        "runtimeAttemptId": "rp-c2fe1c88f694fc1e",
        "runtimeVersionTag": "v1.31.1",
        "sameFilesystemAtomicPromotion": "passed",
        "schemaValidCount": 0,
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionId": "intelligence-track-11",
        "sourceRevision": "b9d816ab510f9a28dca37cb182e9da8b0226e13c",
        "thresholdMet": True,
        "track10aReviewDigest": TRACK10A_REVIEW_DIGEST,
        "unresolvedCount": 0,
        "verdict": "CANDIDATE REJECTION WITHHELD",
        "warm4096PeakBytes": 8511131648,
        "warm8192PeakBytes": 12271669248,
        "weightedScore": None,
    }


def _load(relative: str) -> dict[str, Any]:
    loaded = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    return loaded


def _require_cited(document: Mapping[str, Any]) -> None:
    for relative, field, digest, checks in _CITED:
        loaded = _load(relative)
        if loaded.get("identityDigest") != digest or document.get(field) != digest:
            raise MeasurementError("record-drift")
        for key, value in checks.items():
            if loaded.get(key) != value:
                raise MeasurementError("record-drift")
    review = _load("candidates/authorization/track10a-implementation-review.json")
    if review.get("reviewDigest") != TRACK10A_REVIEW_DIGEST:
        raise MeasurementError("record-drift")
    if review.get("realModelExecuted") is not True or review.get("runInvoked") is not True:
        raise MeasurementError("execution-semantics")
    if review.get("networkResult") != "denied" or review.get("processCleanup") != "reaped":
        raise MeasurementError("record-drift")
    if review.get("diagnosticConclusion") != "systematic-schema-failure-established":
        raise MeasurementError("record-drift")
    evidence = _load("candidates/authorization/track8a-acquisition-evidence.json")
    if evidence.get("hardenedOfflineLoad") != "passed" or evidence.get("networkDenial") != "passed":
        raise MeasurementError("record-drift")


def require_track11_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted withheld review and the cited sealed records."""
    if document["reviewDate"] != "2026-11-30":
        raise MeasurementError("review-drift")
    if document["reviewAuthority"] != "PatchPilot Principal Systems Architect":
        raise MeasurementError("review-drift")
    if document["reviewStatus"] != "accepted-by-principal-systems-architect":
        raise MeasurementError("review-drift")
    if document["verdict"] != "CANDIDATE REJECTION WITHHELD":
        raise MeasurementError("review-drift")
    if document["candidateDisposition"] != "candidate-rejection-withheld":
        raise MeasurementError("authority")
    if document["candidateRejected"] is not False or document["retroactiveRejection"] is not False:
        raise MeasurementError("authority")
    if document["mandatoryCriterion"] is not False or document["mandatoryFailure"] is not False:
        raise MeasurementError("authority")
    if document["currentMandatoryAuthorityChanged"] is not False:
        raise MeasurementError("authority")
    if document["mandatoryCriteriaIncludeSchemaConformance"] is not False:
        raise MeasurementError("authority")
    if document["prospectiveGovernanceAdopted"] is not False:
        raise MeasurementError("authority")
    if (
        document["automaticCandidateRejection"] is not False
        or document["authorizesRejection"] is not False
    ):
        raise MeasurementError("authority")
    if document["rejectionCurrentlySupported"] is not False:
        raise MeasurementError("authority")
    if document["candidateRejectionSupported"] is not False:
        raise MeasurementError("authority")
    if document["productionReady"] is not False or document["installationAuthorized"] is not False:
        raise MeasurementError("authority")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise MeasurementError("authority")
    if document["comparisonWinner"] is not None or document["weightedScore"] is not None:
        raise MeasurementError("authority")
    if (
        document["currentExecutionAuthority"] is not False
        or document["furtherExecutionAuthorized"] is not False
    ):
        raise MeasurementError("execution-authorized")
    if (
        document["authorizesAcquisition"] is not False
        or document["authorizesExecution"] is not False
    ):
        raise MeasurementError("execution-authorized")
    if (
        document["completedSealedRuns"] != 6
        or document["qualifyingCandidateOutputSchemaFailureCount"] != 6
    ):
        raise MeasurementError("attribution")
    if document["distinctAffectedCategories"] != 6 or document["schemaValidCount"] != 0:
        raise MeasurementError("attribution")
    if document["unresolvedCount"] != 0 or document["infrastructureFailureCount"] != 0:
        raise MeasurementError("attribution")
    if document["thresholdMet"] is not True or document["qualifyingFailures"] != _failures():
        raise MeasurementError("attribution")
    if document["diagnosticConclusion"] != "systematic-schema-failure-established":
        raise MeasurementError("attribution")
    if (
        document["planDigest"] != PLAN_DIGEST
        or document["track10aReviewDigest"] != TRACK10A_REVIEW_DIGEST
    ):
        raise MeasurementError("external-digest")
    if (
        document["authorityReason"] != _authority_reason()
        or document["prospectiveGovernance"] != _prospective()
    ):
        raise MeasurementError("authority")
    if document["authorizedScope"] != _SCOPE or document["nextRecommendation"] != _NEXT:
        raise MeasurementError("review-drift")
    if tuple(document["cleanupPrerequisites"]) != _CLEANUP_PREREQUISITES:
        raise MeasurementError("contradictory-authority")
    if document["cleanupSessionCreated"] is not False or document["deletionPerformed"] is not False:
        raise MeasurementError("contradictory-authority")
    _require_cited(document)
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track11_review():
        raise MeasurementError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise MeasurementError("review-digest")


def build_track11_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = assemble_track11_review()
    require_track11_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    validate(SCHEMA_NAME, document)
    require_track11_review(document)
    return document


def _read_record() -> object:
    return json.loads((repo_root() / _RECORD).read_text(encoding="utf-8"))


def load_track11_implementation_review() -> dict[str, Any]:
    """Load the committed review and refuse drift from its builder."""
    loaded = _read_record()
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    document = build_track11_implementation_review()
    if loaded != document:
        raise MeasurementError("record-drift")
    return loaded
