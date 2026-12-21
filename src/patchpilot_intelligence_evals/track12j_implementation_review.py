"""Principal Architect acceptance of the Track 12J source confirmation.

The review reads sealed records. It does not contact a network, transfer a
payload, create a root, issue an attempt, acquire a runtime, load a graph,
create a session, or call Run. It does not seal runtime-source authority and
does not create a replacement plan.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    ASSET_RESPONSE_BYTES,
    ASSET_RESPONSE_SHA256,
    RELEASE_RESPONSE_BYTES,
    RELEASE_RESPONSE_SHA256,
    frozen_authority,
    historical_baseline,
    load_authority,
    load_metadata,
)
from patchpilot_intelligence_evals.runtime_source_authority import load_checkpoint_disposition
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)
from patchpilot_intelligence_evals.track12h_implementation_review import (
    load_track12h_implementation_review,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    COMPARISON_DIGEST as TRACK12I_COMPARISON_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    DECISION_DIGEST as TRACK12I_DECISION_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    DISPOSITION_DIGEST as TRACK12H_DISPOSITION_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    LANDSCAPE_DIGEST as TRACK12I_LANDSCAPE_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    METADATA_DIGEST as TRACK12H_METADATA_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_ARCHIVE,
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
    TRACK12H_REVIEW_DIGEST,
    load_track12i_implementation_review,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    ROUTE_POLICY_DIGEST as TRACK12H_ROUTE_POLICY_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    SOURCE_AUTHORITY_DIGEST as TRACK12H_SOURCE_AUTHORITY_DIGEST,
)

SCHEMA_NAME = "track12j-implementation-review"
_RECORD = Path("candidates/authorization/track12j-implementation-review.json")
REVIEW_DATE = "2026-12-09"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
EVIDENCE_REVIEW_STATUS = "pending-principal-architect-review"
SESSION_ID = "intelligence-track-12j"
VERDICT = "BLOCKED BY UNRESOLVED AUTHORITY"
DISPOSITION = "blocked-by-unresolved-authority"
DECIDING_GATE = "tag-commit-unresolved"
REPOSITORY = "microsoft/onnxruntime"
RELEASE_NODE_ID = "RE_kwDOCVq1mM4ZT-p7"
RELEASE_NAME = "ONNX Runtime v1.31.1"
TAG = "v1.31.1"
TARGET_COMMITISH = "rel-1.31.1"
ASSET_NODE_ID = "RA_kwDOCVq1mM4oe-P_"
ASSET_CONTENT_TYPE = "application/x-compressed"
ASSET_STATE = "uploaded"
RELEASE_CREATED = "2026-10-23T12:10:25Z"
RELEASE_PUBLISHED = "2026-10-26T19:29:51Z"
RELEASE_UPDATED = "2026-10-26T19:29:51Z"
ASSET_CREATED = "2026-10-26T19:24:20Z"
ASSET_UPDATED = "2026-10-26T19:24:21Z"
ACCEPT = "application/vnd.github+json"
API_VERSION = "2026-03-10"
RESTORED_METADATA_DIGEST = "8e3c6dcdc9cdbd62d21df640ed6ced2b9e8aff933af2f53ffb0ffbaf2e101931"
RELEASE_METADATA_DIGEST = "40d5476dcff0d2211290b53f2f75147c8439873722a1658d72f87184960fd38a"
ASSET_METADATA_DIGEST = "b2ee2667fd28972024cf0efc85f02e38170cd42a3284d38864b524859b6484f2"
SELECTED_ASSET_LIST_DIGEST = "58cda96c48970296d7678d29f3a4af2f4c617546d52253362c1fa63b5e45a5d6"
REVALIDATION_CONTRACT_DIGEST = "77e971fbdb9526a8074a56c260a9b5f5893d09de1410224a5c382f4053cf5568"
ROUTE_POLICY_DIGEST = "b1518a6c857006f931f927e92fb5849d9ba7584fc623894583ff5e43a6b1f49a"
SOURCE_AUTHORITY_DIGEST = "7b610f09a3cdcf23deb5ab36487865c2e13c3458ecd98e317216c25884a477c5"
TRACK12G_CHECKPOINT_DIGEST = "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
TRACK12I_REVIEW_DIGEST = "aa42c4714a2f6c9a038885c1aaabe2aeda0d5a4902f2ab74fe3129761b9a3d18"
TRACK12I_DECISION = "wait-for-exact-runtime-restoration"
HISTORICAL_VERDICT = "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
HISTORICAL_OBSERVATION_DATE = "2026-12-05"
TAG_REF = "refs/tags/v1.31.1"
_CLARIFICATION = (
    "The source-authority record digest describes a blocked record. "
    "It does not mean runtime source authority is sealed. "
    "Every asset field exposed by the authorized endpoints matches. "
    "The tag-to-commit relationship remains unresolved. "
    "target_commitish rel-1.31.1 is not equivalent to immutable commit proof. "
    "Absence of commit evidence is the specified fail-closed stop. "
    "No identity conflict was observed."
)
_FUTURE_PROOF = (
    "A separate Session must resolve refs/tags/v1.31.1 through official metadata, "
    "distinguish a lightweight tag from an annotated tag, peel any annotated tag "
    "object to its commit, and require final commit "
    "6af1a932e2286d5c58166085d24c68783033edee. "
    "The mutable rel-1.31.1 branch cannot substitute. "
    "Any divergence blocks authority."
)
_SCOPE = (
    "This acceptance records that restored ONNX Runtime v1.31.1 source authority "
    "is blocked because the tag commit is unresolved. The deciding gate is "
    "tag-commit-unresolved. The source-authority digest describes that blocked "
    "record and does not seal runtime source authority. This acceptance does not "
    "authorize a corrected acquisition-plan update, operator approval, an attempt "
    "id, payload transfer, acquisition, runtime qualification, a replacement plan, "
    "a graph load, a model session, Run, candidate selection, calibration, or "
    "production use. Resolving refs/tags/v1.31.1 requires a separate Session."
)


class ReviewError(ValueError):
    """A Track 12J review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12j_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    metadata = load_metadata()
    authority = load_authority()
    baseline = historical_baseline()
    checkpoint = load_checkpoint_disposition()
    historical = load_track12h_implementation_review()
    current = load_track12i_implementation_review()
    _require_sources(metadata, authority, baseline, checkpoint, historical, current)
    document: dict[str, Any] = {
        **frozen_authority(),
        "archiveBodyBytesAccepted": 0,
        "assetEvidence": _asset_evidence(metadata),
        "attemptId": "not-issued",
        "authorityClarification": _clarification(),
        "authorityVersion": "not-issued",
        "authorizedScope": _SCOPE,
        "binaryBodyBytesAccepted": 0,
        "boundedRangeRequestPerformed": False,
        "candidatePayloadBytesAccepted": 0,
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "decidingGate": DECIDING_GATE,
        "evidenceRecordsRewritten": False,
        "evidenceReviewStatus": EVIDENCE_REVIEW_STATUS,
        "futureProof": _future_proof(),
        "graphLoaded": False,
        "historicalRecordsModified": False,
        "historicalTrack12g": _track12g(checkpoint),
        "historicalTrack12h": _track12h(baseline, historical),
        "historicalTrack12i": _track12i(baseline, current),
        "identityConflictObserved": False,
        "modelSessionCreated": False,
        "octetStreamRequest": False,
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "planDigest": "not-issued",
        "releaseEvidence": _release_evidence(metadata),
        "replacementPlanDigest": "not-issued",
        "requestBoundaries": _request_boundaries(metadata),
        "responseBodiesRetained": False,
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runtimeSourceAuthoritySealed": False,
        "runtimeSourceDisposition": DISPOSITION,
        "schemaVersion": "1.0.0",
        "sealedDigests": _sealed_digests(),
        "sessionId": SESSION_ID,
        "sourceAuthorityDigestDescribesBlockedRecord": True,
        "sourceAuthorityDigestMeansAuthoritySealed": False,
        "verdict": VERDICT,
    }
    _require_frozen(document, authority)
    reject_sensitive(document)
    return document


def build_track12j_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12j_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12j_review(document)
    return document


def seal_track12j_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12j_implementation_review())
    require_track12j_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12j_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12j_implementation_review_uncached, root)


def _load_track12j_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12j_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12j_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12j_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12J implementation review",
        seal_track12j_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _mapping(value: object, code: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReviewError(code)
    return value


def _require_sources(
    metadata: Mapping[str, Any],
    authority: Mapping[str, Any],
    baseline: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    historical: Mapping[str, Any],
    current: Mapping[str, Any],
) -> None:
    _require_identity(metadata, authority)
    _require_requests(metadata)
    _require_digests(metadata, authority)
    _require_history(baseline, checkpoint, historical, current)
    _expect(metadata["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(authority["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(metadata["sessionId"] == SESSION_ID, "session")
    _expect(authority["sessionId"] == SESSION_ID, "session")
    _expect(authority["graphLoaded"] is False, "payload")
    _expect(authority["modelSessionCreated"] is False, "payload")
    _expect(authority["runInvoked"] is False, "payload")
    _expect(authority["binaryBodyBytesAccepted"] == 0, "payload")
    _expect(authority["boundedRangePerformed"] is False, "payload")
    _expect(authority["octetStreamAcceptSent"] is False, "payload")
    _expect(authority["transferAuthorized"] is False, "authority")
    _expect(authority["planUpdateAuthorized"] is False, "authority")
    _expect(authority["planDigest"] == "not-issued", "plan")
    _expect(authority["replacementPlanDigest"] == "not-issued", "plan")


def _require_identity(metadata: Mapping[str, Any], authority: Mapping[str, Any]) -> None:
    release = _mapping(metadata["release"], "release")
    asset = _mapping(metadata["asset"], "asset")
    _expect(f"{metadata['owner']}/{metadata['repository']}" == REPOSITORY, "repository")
    _expect(release["id"] == PIN_RELEASE_ID, "release")
    _expect(release["nodeId"] == RELEASE_NODE_ID, "release")
    _expect(release["name"] == RELEASE_NAME, "release")
    _expect(release["tagName"] == TAG, "release")
    _expect(release["targetCommitish"] == TARGET_COMMITISH, "target")
    _expect(release["targetCommitishIsCommitSha"] is False, "target")
    _expect(release["tagCommitSha"] is None, "commit")
    _expect(release["tagCommitPresent"] is False, "commit")
    _expect(release["draft"] is False, "release")
    _expect(release["prerelease"] is False, "release")
    _expect(release["immutable"] is False, "release")
    _expect(release["createdAt"] == RELEASE_CREATED, "release")
    _expect(release["publishedAt"] == RELEASE_PUBLISHED, "release")
    _expect(release["updatedAt"] == RELEASE_UPDATED, "release")
    _expect(metadata["assetCount"] == 10, "assets")
    _expect(metadata["exactCpuNameCount"] == 1, "assets")
    _expect(metadata["exactCpuIdCount"] == 1, "assets")
    _expect(metadata["selectedAssetList"] == [asset], "assets")
    _expect(asset["id"] == PIN_ASSET_ID, "asset")
    _expect(asset["nodeId"] == ASSET_NODE_ID, "asset")
    _expect(asset["name"] == PIN_ARCHIVE, "asset")
    _expect(asset["state"] == ASSET_STATE, "asset")
    _expect(asset["contentType"] == ASSET_CONTENT_TYPE, "asset")
    _expect(asset["size"] == PIN_BYTES, "asset")
    _expect(asset["digest"] == PIN_DIGEST, "digest")
    _expect(asset["createdAt"] == ASSET_CREATED, "asset")
    _expect(asset["updatedAt"] == ASSET_UPDATED, "asset")
    _expect(authority["blockingCode"] == DECIDING_GATE, "gate")
    _expect(authority["disposition"] == DISPOSITION, "disposition")
    _expect(authority["verdict"] == VERDICT, "verdict")
    _expect(authority["runtimeSourceAuthoritySealed"] is False, "authority")
    _expect(authority["authorityVersion"] == "not-issued", "authority")
    _expect(authority["correctedAcquisitionPlanUpdateAuthorized"] is False, "authority")
    comparison = _mapping(authority["revalidationContract"], "revalidation")
    fields = _mapping(comparison["fieldComparison"], "revalidation")
    for key, value in fields.items():
        if key == "tagTarget":
            _expect(value == "unresolved", "tag-target")
        else:
            _expect(value == "match", "identity")
    _expect("diverged" not in fields.values(), "identity")
    _expect(comparison["matches"] is False, "revalidation")
    _expect(comparison["releaseImmutable"] is False, "revalidation")
    _expect(comparison["bodyByteOneAuthorized"] is False, "revalidation")


def _require_requests(metadata: Mapping[str, Any]) -> None:
    release = _mapping(metadata["releaseResponse"], "response")
    asset = _mapping(metadata["assetResponse"], "response")
    _expect(release["status"] == 200, "response")
    _expect(asset["status"] == 200, "response")
    _expect(release["bytes"] == RELEASE_RESPONSE_BYTES == 18112, "response")
    _expect(asset["bytes"] == ASSET_RESPONSE_BYTES == 1507, "response")
    _expect(release["sha256"] == RELEASE_RESPONSE_SHA256, "response")
    _expect(asset["sha256"] == ASSET_RESPONSE_SHA256, "response")
    _expect(release["redirectObserved"] is False, "redirect")
    _expect(asset["redirectObserved"] is False, "redirect")
    _expect("body" not in release, "body")
    _expect("body" not in asset, "body")
    _expect(metadata["acceptHeader"] == ACCEPT, "accept")
    _expect(metadata["apiVersion"] == API_VERSION, "api-version")
    _expect(metadata["selectedApiVersion"] == API_VERSION, "api-version")
    _expect(metadata["authenticationUsed"] is False, "authentication")
    _expect(metadata["binaryBodyBytesAccepted"] == 0, "payload")
    _expect(metadata["boundedRangePerformed"] is False, "payload")
    _expect(metadata["octetStreamAcceptSent"] is False, "payload")
    _expect(metadata["candidatePayloadBytesAccepted"] == 0, "payload")


def _require_digests(metadata: Mapping[str, Any], authority: Mapping[str, Any]) -> None:
    _expect(metadata["metadataDigest"] == RESTORED_METADATA_DIGEST, "metadata-digest")
    _expect(metadata["releaseMetadataDigest"] == RELEASE_METADATA_DIGEST, "release-digest")
    _expect(metadata["assetMetadataDigest"] == ASSET_METADATA_DIGEST, "asset-digest")
    _expect(metadata["selectedAssetListDigest"] == SELECTED_ASSET_LIST_DIGEST, "asset-list")
    _expect(authority["metadataDigest"] == RESTORED_METADATA_DIGEST, "metadata-digest")
    _expect(authority["releaseMetadataDigest"] == RELEASE_METADATA_DIGEST, "release-digest")
    _expect(authority["assetMetadataDigest"] == ASSET_METADATA_DIGEST, "asset-digest")
    _expect(authority["selectedAssetListDigest"] == SELECTED_ASSET_LIST_DIGEST, "asset-list")
    _expect(authority["routePolicyDigest"] == ROUTE_POLICY_DIGEST, "route-digest")
    _expect(authority["revalidationContractDigest"] == REVALIDATION_CONTRACT_DIGEST, "contract")
    _expect(authority["sourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST, "authority-digest")
    _expect(authority["runtimeSourceAuthoritySealed"] is False, "authority")


def _require_history(
    baseline: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    historical: Mapping[str, Any],
    current: Mapping[str, Any],
) -> None:
    _expect(baseline["track12hVerdict"] == HISTORICAL_VERDICT, "track12h")
    _expect(baseline["track12hMetadataDigest"] == TRACK12H_METADATA_DIGEST, "track12h")
    _expect(baseline["track12hRoutePolicyDigest"] == TRACK12H_ROUTE_POLICY_DIGEST, "track12h")
    _expect(
        baseline["track12hSourceAuthorityDigest"] == TRACK12H_SOURCE_AUTHORITY_DIGEST, "track12h"
    )
    _expect(baseline["checkpointDispositionDigest"] == TRACK12H_DISPOSITION_DIGEST, "track12h")
    _expect(baseline["track12hReviewDigest"] == TRACK12H_REVIEW_DIGEST, "track12h")
    _expect(baseline["track12hRuntimeSourceAuthoritySealed"] is False, "track12h")
    _expect(baseline["historicalRecordsModified"] is False, "historical")
    _expect(baseline["track12gCheckpointResurrected"] is False, "checkpoint")
    _expect(baseline["decision"] == TRACK12I_DECISION, "track12i")
    _expect(baseline["restorationObserved"] is True, "track12i")
    _expect(baseline["furtherWaitingRequired"] is False, "track12i")
    _expect(baseline["landscapeDigest"] == TRACK12I_LANDSCAPE_DIGEST, "track12i")
    _expect(baseline["comparisonDigest"] == TRACK12I_COMPARISON_DIGEST, "track12i")
    _expect(baseline["decisionDigest"] == TRACK12I_DECISION_DIGEST, "track12i")
    _expect(baseline["track12iReviewDigest"] == TRACK12I_REVIEW_DIGEST, "track12i")
    _expect(checkpoint["checkpointDigest"] == TRACK12G_CHECKPOINT_DIGEST, "checkpoint")
    _expect(checkpoint["approvable"] is False, "checkpoint")
    _expect(checkpoint["reusable"] is False, "checkpoint")
    _expect(checkpoint["attemptIssued"] is False, "checkpoint")
    _expect(checkpoint["historicalRecordModified"] is False, "checkpoint")
    _expect(historical["verdict"] == HISTORICAL_VERDICT, "track12h")
    _expect(historical["reviewDate"] == HISTORICAL_OBSERVATION_DATE, "track12h")
    _expect(historical["reviewDigest"] == TRACK12H_REVIEW_DIGEST, "track12h")
    _expect(historical["runtimeSourceAuthoritySealed"] is False, "track12h")
    _expect(review_digest(dict(historical)) == historical["reviewDigest"], "track12h")
    _expect(current["reviewDigest"] == TRACK12I_REVIEW_DIGEST, "track12i")
    _expect(review_digest(dict(current)) == current["reviewDigest"], "track12i")
    _expect(current["runtimePathDecision"] == TRACK12I_DECISION, "track12i")
    _expect(current["restorationObserved"] is True, "track12i")
    _expect(current["furtherWaitingRequired"] is False, "track12i")
    _expect(current["historicalRecordsModified"] is False, "track12i")


def _require_frozen(document: Mapping[str, Any], authority: Mapping[str, Any]) -> None:
    for key, value in frozen_authority().items():
        _expect(document.get(key) == value, "frozen")
        _expect(authority.get(key) == value, "frozen")
    _expect(document["runtimeSourceAuthoritySealed"] is False, "authority")
    _expect(document["correctedAcquisitionPlanUpdateAuthorized"] is False, "authority")
    _expect(document["authorityVersion"] == "not-issued", "authority")
    _expect(document["decidingGate"] == DECIDING_GATE, "gate")
    _expect(document["identityConflictObserved"] is False, "identity")
    _expect(document["sourceAuthorityDigestMeansAuthoritySealed"] is False, "authority")
    _expect(document["planDigest"] == "not-issued", "plan")
    _expect(document["replacementPlanDigest"] == "not-issued", "plan")


def _release_evidence(metadata: Mapping[str, Any]) -> dict[str, Any]:
    release = _mapping(metadata["release"], "release")
    return {
        "assetCount": metadata["assetCount"],
        "createdAt": release["createdAt"],
        "draft": False,
        "expectedImmutableCommit": PIN_COMMIT,
        "expectedImmutableCommitReturnedByEitherAuthorizedResponse": False,
        "immutable": False,
        "immutableTargetEvidenceEstablished": False,
        "prerelease": False,
        "publishedAt": release["publishedAt"],
        "releaseId": release["id"],
        "releaseName": release["name"],
        "releaseNodeId": release["nodeId"],
        "repository": REPOSITORY,
        "tag": release["tagName"],
        "targetCommitish": release["targetCommitish"],
        "targetCommitishEquivalentToImmutableCommitProof": False,
        "updatedAt": release["updatedAt"],
    }


def _asset_evidence(metadata: Mapping[str, Any]) -> dict[str, Any]:
    asset = _mapping(metadata["asset"], "asset")
    return {
        "assetId": asset["id"],
        "assetListAndExactAssetEndpointAgree": True,
        "assetNodeId": asset["nodeId"],
        "contentType": asset["contentType"],
        "createdAt": asset["createdAt"],
        "digestMatchesSealedArchive": True,
        "exactAssetIdCount": metadata["exactCpuIdCount"],
        "exactNameCount": metadata["exactCpuNameCount"],
        "name": asset["name"],
        "officialDigest": asset["digest"],
        "size": asset["size"],
        "state": asset["state"],
        "updatedAt": asset["updatedAt"],
    }


def _request_boundaries(metadata: Mapping[str, Any]) -> dict[str, Any]:
    release = _mapping(metadata["releaseResponse"], "response")
    asset = _mapping(metadata["assetResponse"], "response")
    return {
        "accept": metadata["acceptHeader"],
        "apiVersion": metadata["apiVersion"],
        "assetMetadataStatus": asset["status"],
        "assetResponseBytes": asset["bytes"],
        "assetResponseSha256": asset["sha256"],
        "authentication": "none",
        "binaryBodyBytesAccepted": 0,
        "boundedRangeRequest": False,
        "octetStreamRequest": False,
        "redirects": "none",
        "releaseMetadataStatus": release["status"],
        "releaseResponseBytes": release["bytes"],
        "releaseResponseSha256": release["sha256"],
        "responseBodiesRetained": False,
    }


def _sealed_digests() -> dict[str, str]:
    return {
        "assetMetadata": ASSET_METADATA_DIGEST,
        "metadataFile": RESTORED_METADATA_DIGEST,
        "metadataRoutePolicy": ROUTE_POLICY_DIGEST,
        "nonImmutableRevalidationContract": REVALIDATION_CONTRACT_DIGEST,
        "releaseMetadata": RELEASE_METADATA_DIGEST,
        "selectedAssetList": SELECTED_ASSET_LIST_DIGEST,
        "sourceAuthorityRecord": SOURCE_AUTHORITY_DIGEST,
    }


def _clarification() -> dict[str, Any]:
    return {
        "absenceOfCommitEvidenceIsTheSpecifiedFailClosedStop": True,
        "assetFieldsExposedByAuthorizedEndpointsMatch": True,
        "identityConflictObserved": False,
        "sourceAuthorityDigestDescribesBlockedRecord": True,
        "sourceAuthorityDigestMeansAuthoritySealed": False,
        "statement": _CLARIFICATION,
        "tagToCommitRelationship": "unresolved",
        "targetCommitishEquivalentToImmutableCommitProof": False,
    }


def _future_proof() -> dict[str, Any]:
    return {
        "annotatedTagMustBePeeledToItsCommit": True,
        "anyDivergenceBlocksAuthority": True,
        "distinguishLightweightTagFromAnnotatedTag": True,
        "mutableBranchCannotSubstitute": True,
        "mutableBranchName": TARGET_COMMITISH,
        "proofRequiresSeparateSession": True,
        "requiredCommit": PIN_COMMIT,
        "resolveThroughOfficialMetadata": TAG_REF,
        "statement": _FUTURE_PROOF,
    }


def _track12g(checkpoint: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "approvable": False,
        "attemptIssued": False,
        "digest": checkpoint["checkpointDigest"],
        "historicalRecordModified": False,
        "reusable": False,
    }


def _track12h(baseline: Mapping[str, Any], historical: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "checkpointDispositionDigest": baseline["checkpointDispositionDigest"],
        "historicalObservationDate": historical["reviewDate"],
        "historicalRecordsModified": False,
        "historicalVerdict": baseline["track12hVerdict"],
        "releaseMetadataDigest": baseline["track12hMetadataDigest"],
        "reviewDigest": baseline["track12hReviewDigest"],
        "routePolicyDigest": baseline["track12hRoutePolicyDigest"],
        "runtimeSourceAuthoritySealed": False,
        "sourceAuthorityDigest": baseline["track12hSourceAuthorityDigest"],
    }


def _track12i(baseline: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "comparisonDigest": baseline["comparisonDigest"],
        "decision": current["runtimePathDecision"],
        "decisionDigest": baseline["decisionDigest"],
        "furtherWaitingRequired": False,
        "historicalRecordsModified": False,
        "landscapeDigest": baseline["landscapeDigest"],
        "restorationObserved": True,
        "reviewDigest": current["reviewDigest"],
    }
