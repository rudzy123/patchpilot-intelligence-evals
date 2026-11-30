"""Rejected-artifact retention. Building this record does not touch external bytes."""

from __future__ import annotations

import json
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import PlanError, reject_sensitive
from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.finalist_budget import (
    RUNTIME_LISTED_BYTES,
    RUNTIME_REVISION,
    RUNTIME_TAG,
)
from patchpilot_intelligence_evals.measurement_plan import (
    ARCHIVE_ATTEMPT,
    CANDIDATE_ATTEMPT,
    RUNTIME_ATTEMPT,
    MeasurementError,
    digest_document,
)
from patchpilot_intelligence_evals.schemas import repo_root, validate

SCHEMA_NAME = "rejected-artifact-retention"
_RECORD = "candidates/authorization/rejected-artifact-retention.json"
_SESSION = "intelligence-track-11"
_DISPOSITION = "read-only-and-disposition-frozen"
_RECOMMENDATION = "retain-runtime-and-candidate-temporarily"
_CLEAN_CANDIDATE = "retain-runtime-clean-candidate-payload"
_CLEAN_BOTH = "clean-runtime-and-candidate-payloads"
_OFFLINE_ARCHIVE = "archive-verified-candidate-offline"
_PLAN_DIGEST = "7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75"
_REVIEW_DIGEST = "da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749"
_CANDIDATE_BYTES = 4_717_588_977
_RUNTIME_BYTES = 29_684_645
_RETAINED_BYTES = 4_758_687_277
_UNDER_CEILING_BYTES = 3_831_247_315
_LICENSE_NAME = "LFM Open License v1.0"
_NOTICE = "ThirdPartyNotices.txt"
_REQUIRED_AFTER = "track-11-pr-merged-and-evidence-retention-confirmed"
_PURPOSE = "forensic-identity-until-evidence-retention-confirmation"
_VERIFICATION_NEED = "reconfirm-committed-digests-before-any-cleanup"
_PREREQUISITES: tuple[str, ...] = (
    "operator-root-validation",
    "digest-identity-check",
    "retention-period-confirmation",
    "referenced-evidence-protection",
    "rejection-metadata-preservation",
    "reclaimed-byte-accounting",
    "operator-approval",
)
_ABSOLUTE_MARKERS = ("/home/", "/var/", "/tmp/", "/opt/", "/usr/", "/etc/", "/Users/")
_ATTEMPT_STATUS = {
    RUNTIME_ATTEMPT: "retain-verified",
    ARCHIVE_ATTEMPT: "retain-quarantined-digest-evidence",
    CANDIDATE_ATTEMPT: "retain-temporarily",
}


def _same(document: dict[str, Any], key: str, expected: object) -> None:
    if key not in document or document[key] != expected:
        raise MeasurementError("evidence-drift")


def _mapping(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise MeasurementError("evidence-drift")
    return value


def _rows(value: object) -> list[Any]:
    if not isinstance(value, list):
        raise MeasurementError("evidence-drift")
    return value


def _load_json(relative: str) -> dict[str, Any]:
    loaded = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    return _mapping(loaded)


def _logical_sum(rows: object) -> int:
    total = 0
    for item in _rows(rows):
        row = _mapping(item)
        if "logicalBytes" not in row:
            raise MeasurementError("evidence-drift")
        total += int(row["logicalBytes"])
    return total


def _identities(evidence: dict[str, Any]) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for item in _rows(evidence.get("retainedIdentities")):
        row = _mapping(item)
        if "attemptId" not in row:
            raise MeasurementError("evidence-drift")
        found[str(row["attemptId"])] = row
    return found


def _require_notice(rows: object) -> None:
    names = [str(_mapping(item).get("fileName")) for item in _rows(rows)]
    if names.count(_NOTICE) != 1:
        raise MeasurementError("evidence-drift")


def _sources() -> dict[str, Any]:
    """Read committed records and stop when a pinned field disagrees."""
    eligibility = _load_json("candidates/authorization/finalist-eligibility.json")
    finalists = _rows(eligibility.get("finalists"))
    if len(finalists) != 1:
        raise MeasurementError("evidence-drift")
    finalist = _mapping(finalists[0])
    _same(eligibility, "runtimeInstallationStatus", "not-installed")
    _same(finalist, "modelId", LFM_MODEL_ID)
    _same(finalist, "revision", LFM_SOURCE_REVISION)
    _same(finalist, "onnxRevision", LFM_ONNX_REVISION)
    _same(finalist, "sourceCodeLicense", _LICENSE_NAME)
    _same(finalist, "weightLicense", _LICENSE_NAME)
    _same(finalist, "commercialGrant", "restricted")
    _same(finalist, "redistributionGrant", "granted")
    _same(finalist, "attributionRequired", True)
    _same(finalist, "revenueThresholdUsd", 10_000_000)

    plan = _load_json("candidates/authorization/acquisition-plan.json")
    _same(plan, "candidateLicenseName", _LICENSE_NAME)
    _same(plan, "modelId", LFM_MODEL_ID)
    _same(plan, "sourceRevision", LFM_SOURCE_REVISION)
    _same(plan, "onnxRevision", LFM_ONNX_REVISION)
    _same(plan, "runtimeLicenseName", "MIT")
    _same(plan, "runtimeNoticeFileName", _NOTICE)
    _same(plan, "runtimeRevision", RUNTIME_REVISION)
    _same(plan, "runtimeVersionTag", RUNTIME_TAG)
    _same(plan, "runtimeInstallationStatus", "not-installed")
    _same(plan, "installationAuthorized", False)
    _same(plan, "selectedInventoryBytes", _CANDIDATE_BYTES)
    _same(plan, "runtimePackageBytes", RUNTIME_LISTED_BYTES)
    _same(plan, "logicalArtifactCeilingBytes", ARTIFACT_CAP)

    policy = _load_json("candidates/authorization/artifact-storage-policy.json")
    _same(policy, "logicalInventoryBytes", _CANDIDATE_BYTES)
    _same(policy, "artifactCapBytes", ARTIFACT_CAP)
    _same(policy, "runtimeStagingListedBytes", RUNTIME_LISTED_BYTES)
    _same(policy, "runtimeInstallationStatus", "not-installed")
    _same(policy, "finalistModelId", LFM_MODEL_ID)
    _same(policy, "selectionOutcome", "no-selection")

    evidence = _load_json("candidates/authorization/track8a-acquisition-evidence.json")
    _same(evidence, "gitTrackedArtifact", False)
    _same(evidence, "installationAuthorized", False)
    candidate_bytes = _logical_sum(evidence.get("candidateFiles"))
    runtime_bytes = _logical_sum(evidence.get("runtimeFiles"))
    archive = _mapping(evidence.get("runtimeArchive"))
    _same(archive, "logicalBytes", RUNTIME_LISTED_BYTES)
    if candidate_bytes != _CANDIDATE_BYTES or runtime_bytes != _RUNTIME_BYTES:
        raise MeasurementError("evidence-drift")
    retained = candidate_bytes + runtime_bytes + int(archive["logicalBytes"])
    under = int(policy["artifactCapBytes"]) - retained
    if retained != _RETAINED_BYTES or under != _UNDER_CEILING_BYTES:
        raise MeasurementError("evidence-drift")
    _require_notice(evidence.get("runtimeFiles"))
    identities = _identities(evidence)
    expected = {
        RUNTIME_ATTEMPT: ("verified-runtime", "promoted", "not-authorized"),
        ARCHIVE_ATTEMPT: ("runtime-archive", "retained", "not-authorized"),
        CANDIDATE_ATTEMPT: ("verified-candidate", "promoted", "not-authorized"),
    }
    if set(expected) != set(identities):
        raise MeasurementError("evidence-drift")
    for attempt_id, spec in expected.items():
        row = identities[attempt_id]
        observed = (row.get("attemptClass"), row.get("finalState"), row.get("cleanupAuthorization"))
        if observed != spec:
            raise MeasurementError("evidence-drift")

    runtime_policy = _load_json("candidates/authorization/external-runtime-cache-policy.json")
    _same(runtime_policy, "licenseName", "MIT")
    _same(runtime_policy, "versionTag", RUNTIME_TAG)
    _same(runtime_policy, "immutableRevision", RUNTIME_REVISION)
    _same(runtime_policy, "installationAuthorized", False)
    _same(runtime_policy, "cleanup", "delete-attempt-payload-retain-reason-codes")
    cache = _load_json("candidates/authorization/external-artifact-cache-policy.json")
    _same(cache, "cleanup", "delete-attempt-payload-retain-reason-codes")
    _same(cache, "gitTracking", "prohibited")

    diagnostic = _load_json("candidates/authorization/schema-diagnostic-plan.json")
    _same(diagnostic, "planDigest", _PLAN_DIGEST)
    _same(diagnostic, "candidateAttemptId", CANDIDATE_ATTEMPT)
    _same(diagnostic, "runtimeAttemptId", RUNTIME_ATTEMPT)
    _same(diagnostic, "candidateModelId", LFM_MODEL_ID)
    _same(diagnostic, "candidatePrecision", "FP32")
    _same(diagnostic, "sourceRevision", LFM_SOURCE_REVISION)
    _same(diagnostic, "onnxRevision", LFM_ONNX_REVISION)
    review = _load_json("candidates/authorization/track10a-implementation-review.json")
    _same(review, "reviewDigest", _REVIEW_DIGEST)
    _same(review, "planDigest", _PLAN_DIGEST)
    _same(review, "selectionOutcome", "no-selection")
    _same(review, "calibrationStatus", "not-approved")
    _same(review, "comparisonWinner", None)
    _same(review, "productionReady", False)
    _same(review, "installationAuthorized", False)
    _same(review, "authorizesRejection", False)
    _same(review, "authorizesSelection", False)
    _same(review, "externalSealedFilesRewritten", False)
    six_run = _load_json("candidates/authorization/six-run-diagnostic-authorization.json")
    _same(six_run, "rawOutputRetention", "bounded-immutable")
    _same(six_run, "candidateAttemptId", CANDIDATE_ATTEMPT)
    _same(six_run, "runtimeAttemptId", RUNTIME_ATTEMPT)

    return {
        "archiveBytes": int(archive["logicalBytes"]),
        "candidateBytes": candidate_bytes,
        "identities": identities,
        "retainedBytes": retained,
        "runtimeBytes": runtime_bytes,
        "underCeilingBytes": under,
    }


def _attempt(row: dict[str, Any], logical_bytes: int, status: str) -> dict[str, Any]:
    return {
        "attemptClass": row["attemptClass"],
        "attemptId": row["attemptId"],
        "deletionPerformed": False,
        "historicalCleanupAuthorization": row["cleanupAuthorization"],
        "historicalFinalState": row["finalState"],
        "logicalBytes": logical_bytes,
        "retentionStatus": status,
    }


def _alternatives() -> list[dict[str, Any]]:
    return [
        {
            "alternativeId": "A",
            "eligible": True,
            "reason": "temporary-retention-satisfies-forensic-and-license-conditions",
            "retentionRecommendation": _RECOMMENDATION,
            "selected": True,
        },
        {
            "alternativeId": "B",
            "eligible": False,
            "reason": "cleanup-session-not-authorized",
            "retentionRecommendation": _CLEAN_CANDIDATE,
            "selected": False,
        },
        {
            "alternativeId": "C",
            "eligible": False,
            "reason": "future-local-verification-still-required",
            "retentionRecommendation": _CLEAN_BOTH,
            "selected": False,
        },
        {
            "alternativeId": "D",
            "eligible": False,
            "reason": "offline-archive-class-not-approved",
            "retentionRecommendation": _OFFLINE_ARCHIVE,
            "selected": False,
        },
    ]


def _cleanup_session() -> dict[str, Any]:
    return {
        "authorizesCleanupSession": False,
        "inPrincipleOnly": True,
        "operatorApproval": "not-issued",
        "planDigest": "not-issued",
        "prerequisites": list(_PREREQUISITES),
        "requiredAfter": _REQUIRED_AFTER,
        "resultRootState": "not-created",
    }


def _license() -> dict[str, Any]:
    return {
        "attributionRequired": True,
        "authorizesDeletion": False,
        "candidateLicenseName": _LICENSE_NAME,
        "commercialGrant": "restricted",
        "installationAuthorized": False,
        "licenseRequiresDeletion": False,
        "licenseRequiresRetention": False,
        "redistributionGrant": "granted",
        "revenueThresholdUsd": 10_000_000,
        "runtimeLicenseName": "MIT",
        "thirdPartyNoticesFileName": _NOTICE,
        "thirdPartyNoticesRequired": True,
    }


def _storage(source: dict[str, Any]) -> dict[str, Any]:
    return {
        "artifactCapBytes": ARTIFACT_CAP,
        "currentFreeSpaceBytes": None,
        "logicalInventoryBytes": source["candidateBytes"],
        "promotedRuntimeBytes": source["runtimeBytes"],
        "retainedLogicalBytes": source["retainedBytes"],
        "retentionAcceptability": "not-explicitly-recorded",
        "runtimeArchiveBytes": source["archiveBytes"],
        "underCeilingBytes": source["underCeilingBytes"],
    }


def _body() -> dict[str, Any]:
    source = _sources()
    identities = source["identities"]
    return {
        "alternatives": _alternatives(),
        "archiveAttemptId": ARCHIVE_ATTEMPT,
        "artifactMutationPerformed": False,
        "attempts": [
            _attempt(
                identities[RUNTIME_ATTEMPT],
                source["runtimeBytes"],
                _ATTEMPT_STATUS[RUNTIME_ATTEMPT],
            ),
            _attempt(
                identities[ARCHIVE_ATTEMPT],
                source["archiveBytes"],
                _ATTEMPT_STATUS[ARCHIVE_ATTEMPT],
            ),
            _attempt(
                identities[CANDIDATE_ATTEMPT],
                source["candidateBytes"],
                _ATTEMPT_STATUS[CANDIDATE_ATTEMPT],
            ),
        ],
        "calibrationStatus": "not-approved",
        "candidateAttemptId": CANDIDATE_ATTEMPT,
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateModelId": LFM_MODEL_ID,
        "candidatePrecision": "FP32",
        "cleanupAuthorizationStatus": "not-authorized",
        "cleanupEligibility": "in-principle-only",
        "cleanupSession": _cleanup_session(),
        "comparisonWinner": None,
        "containsExecutionInstructions": False,
        "deletionPerformed": False,
        "dispositionRecommendation": _DISPOSITION,
        "dispositionRecommendationApplied": False,
        "executionEligibility": False,
        "externalEvidenceRetentionStatus": "retain-immutable",
        "furtherExecutionAuthorized": False,
        "futurePlanDigest": "not-issued",
        "futureVerificationNeed": _VERIFICATION_NEED,
        "gitTrackedArtifact": False,
        "immediateDeletionRequired": False,
        "installationAuthorized": False,
        "license": _license(),
        "minimumRetentionPurpose": _PURPOSE,
        "offlineArchiveClass": "not-approved",
        "onnxRevision": LFM_ONNX_REVISION,
        "operatorApproval": "not-issued",
        "policyForbidsTemporaryRetention": False,
        "policyRequiresEarlierCleanup": False,
        "productionReady": False,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "rawOutputRetentionStatus": "bounded-immutable",
        "resultRootState": "not-created",
        "retentionIsExecutionAuthority": False,
        "retentionRecommendation": _RECOMMENDATION,
        "rootMutationPerformed": False,
        "runtimeAttemptId": RUNTIME_ATTEMPT,
        "runtimeInstallationStatus": "not-installed",
        "runtimeRevision": RUNTIME_REVISION,
        "runtimeVersionTag": RUNTIME_TAG,
        "schemaVersion": "1.0.0",
        "selectedAlternative": "A",
        "selectionOutcome": "no-selection",
        "sessionId": _SESSION,
        "sourceRevision": LFM_SOURCE_REVISION,
        "storage": _storage(source),
        "track10aPlanDigest": _PLAN_DIGEST,
        "track10aReviewDigest": _REVIEW_DIGEST,
        "weightedScore": None,
    }


def _reject_absolute(value: object) -> None:
    if isinstance(value, str):
        if value.startswith("/") or value.startswith("~") or ".." in value or "://" in value:
            raise MeasurementError("identity")
        if any(marker in value for marker in _ABSOLUTE_MARKERS):
            raise MeasurementError("identity")
        return
    if isinstance(value, dict):
        for item in value.values():
            _reject_absolute(item)
        return
    if isinstance(value, list):
        for item in value:
            _reject_absolute(item)


def _require_frozen(document: dict[str, Any]) -> None:
    if document["selectionOutcome"] != "no-selection":
        raise MeasurementError("contradictory-authority")
    if document["calibrationStatus"] != "not-approved":
        raise MeasurementError("contradictory-authority")
    if document["comparisonWinner"] is not None:
        raise MeasurementError("contradictory-authority")
    if document["productionReady"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["weightedScore"] is not None:
        raise MeasurementError("contradictory-authority")
    if document["qualifyingCandidate"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["qualifyingCandidateCount"] != 0:
        raise MeasurementError("contradictory-authority")
    if document["furtherExecutionAuthorized"] is not False:
        raise MeasurementError("contradictory-authority")
    if document["candidateDisposition"] != "candidate-rejection-withheld":
        raise MeasurementError("contradictory-authority")
    if document["dispositionRecommendation"] != _DISPOSITION:
        raise MeasurementError("contradictory-authority")
    if document["sessionId"] != _SESSION or document["schemaVersion"] != "1.0.0":
        raise MeasurementError("contradictory-authority")


def _require_attempts(document: dict[str, Any]) -> None:
    attempts = document["attempts"]
    expected = (RUNTIME_ATTEMPT, ARCHIVE_ATTEMPT, CANDIDATE_ATTEMPT)
    if not isinstance(attempts, list) or len(attempts) != len(expected):
        raise MeasurementError("attempt-id")
    for attempt, attempt_id in zip(attempts, expected, strict=True):
        row = attempt if isinstance(attempt, dict) else {}
        if row.get("attemptId") != attempt_id:
            raise MeasurementError("attempt-id")
        if row.get("deletionPerformed") is not False:
            raise MeasurementError("deletion-claim")
        if row.get("retentionStatus") != _ATTEMPT_STATUS[attempt_id]:
            raise MeasurementError("attempt-id")
    if document["runtimeAttemptId"] != RUNTIME_ATTEMPT:
        raise MeasurementError("attempt-id")
    if document["archiveAttemptId"] != ARCHIVE_ATTEMPT:
        raise MeasurementError("attempt-id")
    if document["candidateAttemptId"] != CANDIDATE_ATTEMPT:
        raise MeasurementError("attempt-id")


def _require_recommendation(document: dict[str, Any]) -> None:
    if document["offlineArchiveClass"] != "not-approved":
        raise MeasurementError("offline-archive")
    alternatives = document["alternatives"]
    if not isinstance(alternatives, list):
        raise MeasurementError("retention-recommendation")
    for item in alternatives:
        row = item if isinstance(item, dict) else {}
        if row.get("alternativeId") == "D" and (
            row.get("selected") is True or row.get("eligible") is True
        ):
            raise MeasurementError("offline-archive")
    if (
        document["selectedAlternative"] == "D"
        or document["retentionRecommendation"] == _OFFLINE_ARCHIVE
    ):
        raise MeasurementError("offline-archive")
    if (
        document["selectedAlternative"] != "A"
        or document["retentionRecommendation"] != _RECOMMENDATION
    ):
        raise MeasurementError("retention-recommendation")
    selected = [
        row.get("alternativeId")
        for row in alternatives
        if isinstance(row, dict) and row.get("selected") is True
    ]
    if selected != ["A"]:
        raise MeasurementError("retention-recommendation")


def _require_license(document: dict[str, Any]) -> None:
    block = document["license"]
    if not isinstance(block, dict):
        raise MeasurementError("license-constraint")
    if (
        document["installationAuthorized"] is not False
        or block.get("installationAuthorized") is not False
    ):
        raise MeasurementError("license-constraint")
    if block.get("authorizesDeletion") is not False:
        raise MeasurementError("license-constraint")
    if block.get("licenseRequiresDeletion") is not False:
        raise MeasurementError("license-constraint")
    if block.get("licenseRequiresRetention") is not False:
        raise MeasurementError("license-constraint")


def _require_no_mutation(document: dict[str, Any]) -> None:
    if document["deletionPerformed"] is not False:
        raise MeasurementError("deletion-claim")
    if document["artifactMutationPerformed"] is not False:
        raise MeasurementError("deletion-claim")
    if document["rootMutationPerformed"] is not False:
        raise MeasurementError("deletion-claim")
    if document["immediateDeletionRequired"] is not False:
        raise MeasurementError("deletion-claim")
    if document["dispositionRecommendationApplied"] is not False:
        raise MeasurementError("deletion-claim")


def _require_cleanup(document: dict[str, Any]) -> None:
    session = document["cleanupSession"]
    if not isinstance(session, dict):
        raise MeasurementError("cleanup-withheld")
    if document["cleanupAuthorizationStatus"] != "not-authorized":
        raise MeasurementError("cleanup-withheld")
    if document["cleanupEligibility"] != "in-principle-only":
        raise MeasurementError("cleanup-withheld")
    if (
        session.get("authorizesCleanupSession") is not False
        or session.get("inPrincipleOnly") is not True
    ):
        raise MeasurementError("cleanup-withheld")
    if tuple(session.get("prerequisites", ())) != _PREREQUISITES:
        raise MeasurementError("cleanup-withheld")
    if document["futurePlanDigest"] != "not-issued" or session.get("planDigest") != "not-issued":
        raise MeasurementError("cleanup-withheld")
    if (
        document["operatorApproval"] != "not-issued"
        or session.get("operatorApproval") != "not-issued"
    ):
        raise MeasurementError("cleanup-withheld")
    if (
        document["resultRootState"] != "not-created"
        or session.get("resultRootState") != "not-created"
    ):
        raise MeasurementError("cleanup-withheld")
    if session.get("requiredAfter") != _REQUIRED_AFTER:
        raise MeasurementError("cleanup-withheld")


def _require_execution(document: dict[str, Any]) -> None:
    if document["executionEligibility"] is not False:
        raise MeasurementError("execution-eligibility")
    if document["retentionIsExecutionAuthority"] is not False:
        raise MeasurementError("execution-eligibility")
    if document["containsExecutionInstructions"] is not False:
        raise MeasurementError("execution-eligibility")


def _without_digest(document: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key != "identityDigest"}


def _validate(instance: object) -> None:
    """Validate with the registered schema."""
    validate(SCHEMA_NAME, instance)


def _digest_document(document: dict[str, Any]) -> dict[str, Any]:
    """Seal identityDigest with measurement_plan.digest_document canonicalization."""
    return digest_document(document, SCHEMA_NAME, "identityDigest")


def require_rejected_artifact_retention(document: dict[str, Any]) -> None:
    """Require alternative A, withheld cleanup, and no deletion or execution claim."""
    _reject_absolute(document)
    try:
        reject_sensitive(document)
    except PlanError as exc:
        raise MeasurementError("identity") from exc
    _require_frozen(document)
    _require_attempts(document)
    _require_recommendation(document)
    _require_license(document)
    _require_no_mutation(document)
    _require_cleanup(document)
    _require_execution(document)
    if _without_digest(document) != _body():
        raise MeasurementError("record-drift")
    if "identityDigest" in document:
        expected = sha256_text(canonical_dumps(_without_digest(document)))
        if document["identityDigest"] != expected:
            raise MeasurementError("record-drift")


def build_rejected_artifact_retention() -> dict[str, Any]:
    """Seal the alternative-A retention record. The digest is computed."""
    document = _body()
    require_rejected_artifact_retention(document)
    sealed = _digest_document(document)
    require_rejected_artifact_retention(sealed)
    return sealed


def load_rejected_artifact_retention() -> dict[str, Any]:
    """Load the committed record and refuse drift from its builder."""
    loaded = json.loads((repo_root() / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise MeasurementError("record-type")
    _validate(loaded)
    document = build_rejected_artifact_retention()
    if loaded != document:
        raise MeasurementError("record-drift")
    return loaded
