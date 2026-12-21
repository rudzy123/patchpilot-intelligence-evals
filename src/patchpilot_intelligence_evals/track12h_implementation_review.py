"""Principal Architect acceptance of the Track 12H source-authority result.

The review reads sealed records. It does not contact a network, transfer a
payload, create a root, issue an attempt, acquire a runtime, load a graph,
create a session, or call Run.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.official_source_evidence import authority_fields
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_SHA256,
    AUTHORITY_SCHEMA,
    CHECKPOINT_SCHEMA,
    CLOSURE_DIGEST,
    DISPOSITION,
    HISTORICAL_REVIEW_DIGEST,
    LIBRARY_NAME,
    LIBRARY_SHA256,
    PROVIDER,
    SESSION_ID,
    TAG,
    VERDICT,
    load_release_metadata,
    seal_checkpoint_disposition,
    seal_route_policy,
    seal_source_authority,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    CHECKPOINT_DIGEST as TRACK12G_CHECKPOINT_DIGEST,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    frozen_authority as runtime_frozen_authority,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    frozen_authority,
    reject_sensitive,
)
from patchpilot_intelligence_evals.track12g_implementation_review import (
    load_track12g_implementation_review,
)

SCHEMA_NAME = "track12h-implementation-review"
_RECORD = Path("candidates/authorization/track12h-implementation-review.json")
REVIEW_DATE = "2026-12-05"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
EVIDENCE_REVIEW_STATUS = "pending-principal-architect-review"
METADATA_DIGEST = "12410631c3db72f26c393ca55ee9efab58c182d5deec54c45e472293982dcf39"
ROUTE_POLICY_DIGEST = "643c0f3e9f6ee3a01c9f0b5bd02bca0827d8698ac1dc06a5f506f236b5630f75"
SOURCE_AUTHORITY_DIGEST = "18b83182066ab756c428043960c6eeaadc37339cfd0a7932d9fde154a11347ca"
DISPOSITION_DIGEST = "ba4124e07cd85b40614508117bb860c39ac8e29f43cca6c78deb90e7e911413b"
RELEASE_RESPONSE_SHA256 = "010563d2cfb8f1e87f700936ce59ee3a33364da46e3db41b0049227918ece74d"
REPOSITORY_RESPONSE_SHA256 = "4f50e254a719a6b1b06b529bdaa08980e4acf0878aad0090cba7771f6ebdf0b9"
OBSERVED_AT = "2026-12-05T20:55:32Z"
RELEASE_API_URL = "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.1"
_NOT_RETURNED = "not-returned"
_SCOPE = (
    "This acceptance records that the ONNX Runtime v1.31.1 asset is officially "
    "unavailable. It does not authorize operator approval, payload transfer, an "
    "attempt id, an external root, a mirror, an alternate repository, a package "
    "source, a runtime substitute, historical runtime reuse, a graph load, a "
    "model session, Run, candidate selection, calibration, or production use."
)


class ReviewError(ValueError):
    """A Track 12H review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12h_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    historical = load_track12g_implementation_review()
    metadata = load_release_metadata()
    authority = _matching_record(
        "candidates/authorization/onnxruntime-source-authority.json",
        AUTHORITY_SCHEMA,
        seal_source_authority,
    )
    checkpoint = _matching_record(
        "candidates/authorization/track12g-checkpoint-disposition.json",
        CHECKPOINT_SCHEMA,
        seal_checkpoint_disposition,
    )
    route = seal_route_policy()
    _require_sources(metadata, authority, checkpoint, route, historical)
    document: dict[str, Any] = {
        **authority_fields(),
        **frozen_authority(),
        **runtime_frozen_authority(),
    }
    document.update(
        {
            "acceptedDeviations": _deviations(metadata),
            "alternateRepositoryAdopted": False,
            "alternateSourceAuthorized": False,
            "archiveBodyBytesAccepted": 0,
            "assetIdentity": _asset_identity(metadata, authority),
            "attemptId": "not-issued",
            "authorityVersion": "not-issued",
            "authorizedScope": _SCOPE,
            "boundRuntime": _bound_runtime(metadata),
            "boundedRangeDecision": _bounded_range(authority),
            "candidatePayloadBytesAccepted": 0,
            "checkpointDisposition": checkpoint,
            "deviationsEstablishRuntimeAssetAuthority": False,
            "evidenceRecordsRewritten": False,
            "evidenceReviewStatus": EVIDENCE_REVIEW_STATUS,
            "graphLoaded": False,
            "historicalRuntimeReused": False,
            "metadataBindsAsset": False,
            "methodInterpretation": _methods(authority, historical, route),
            "mirrorAuthorized": False,
            "modelSessionCreated": False,
            "packageSourceAuthorized": False,
            "releaseMetadata": metadata,
            "releaseRequest": _release_request(metadata),
            "replacementPlanDigest": "not-issued",
            "repositoryCorroboration": _repository_corroboration(metadata),
            "reviewAuthority": REVIEW_AUTHORITY,
            "reviewDate": REVIEW_DATE,
            "reviewStatus": REVIEW_STATUS,
            "routePolicy": route,
            "runInvoked": False,
            "runtimeSourceAuthoritySealed": False,
            "runtimeSourceDisposition": DISPOSITION,
            "runtimeSubstituteAuthorized": False,
            "schemaVersion": "1.0.0",
            "sessionId": SESSION_ID,
            "sourceAuthority": authority,
            "verdict": VERDICT,
            "verificationSequencing": _sequencing(),
        }
    )
    _require_frozen(document, authority)
    reject_sensitive(document)
    return document


def build_track12h_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12h_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12h_review(document)
    return document


def seal_track12h_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12h_implementation_review())
    require_track12h_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12h_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12h_implementation_review_uncached, root)


def _load_track12h_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12h_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12h_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12h_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12H implementation review",
        seal_track12h_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _matching_record(
    relative: str,
    schema_name: str,
    builder: Callable[[], dict[str, Any]],
) -> dict[str, Any]:
    """Return one sealed record after the committed file matches its builder."""
    expected = builder()
    loaded = json.loads((repo_root() / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != expected:
        raise ReviewError("record-drift")
    try:
        validate(schema_name, loaded)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    return loaded


def _require_sources(
    metadata: Mapping[str, Any],
    authority: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    route: Mapping[str, Any],
    historical: Mapping[str, Any],
) -> None:
    _expect(metadata["metadataDigest"] == METADATA_DIGEST, "metadata-digest")
    _expect(metadata["responseSha256"] == RELEASE_RESPONSE_SHA256, "release-body")
    _expect(route["routePolicyDigest"] == ROUTE_POLICY_DIGEST, "route-digest")
    _expect(authority["sourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST, "authority-digest")
    _expect(authority["metadataDigest"] == METADATA_DIGEST, "metadata-digest")
    _expect(authority["routePolicyDigest"] == ROUTE_POLICY_DIGEST, "route-digest")
    _expect(checkpoint["dispositionDigest"] == DISPOSITION_DIGEST, "disposition-digest")
    _expect(authority["checkpointDispositionDigest"] == DISPOSITION_DIGEST, "disposition-digest")
    _expect(checkpoint["checkpointDigest"] == TRACK12G_CHECKPOINT_DIGEST, "checkpoint")
    _expect(checkpoint["historicalReviewDigest"] == HISTORICAL_REVIEW_DIGEST, "historical")
    _expect(historical["reviewDigest"] == HISTORICAL_REVIEW_DIGEST, "historical")
    _expect(historical["localCheckpointDigest"] == TRACK12G_CHECKPOINT_DIGEST, "checkpoint")
    _expect(historical["operatorCheckpoint"]["approvable"] is False, "checkpoint")
    _expect(metadata["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(authority["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(checkpoint["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(checkpoint["historicalRecordModified"] is False, "historical")
    _expect(checkpoint["approvable"] is False, "checkpoint")
    _expect(checkpoint["reusable"] is False, "checkpoint")
    _expect(checkpoint["attemptIssued"] is False, "checkpoint")
    _require_route(route)
    _expect(SESSION_ID == "intelligence-track-12h", "session")
    _expect(VERDICT == "RUNTIME ASSET OFFICIALLY UNAVAILABLE", "verdict")
    _expect(DISPOSITION == "runtime-asset-officially-unavailable", "disposition")


def _require_route(route: Mapping[str, Any]) -> None:
    metadata_route = route["metadataRoute"]
    asset_route = route["assetApiRoute"]
    binary = route["binaryRoute"]
    documented = route["documentedAssetBehavior"]
    _expect(metadata_route["host"] == "api.github.com", "route")
    _expect(
        metadata_route["path"] == "/repos/microsoft/onnxruntime/releases/tags/v1.31.1",
        "route",
    )
    _expect(metadata_route["requiredTerminalStatus"] == 200, "route")
    _expect(metadata_route["observedStatus"] == 404, "route")
    _expect(metadata_route["established"] is False, "route")
    _expect(asset_route["assetId"] == _NOT_RETURNED, "route")
    _expect(asset_route["observed"] is False, "route")
    _expect(asset_route["established"] is False, "route")
    _expect(binary["documentedStatuses"] == [200, 302], "route")
    _expect(binary["deliveryHostObserved"] is False, "route")
    _expect(binary["redirectLimit"] == 1, "route")
    _expect(binary["observed"] is False, "route")
    _expect(binary["signedQueryPersisted"] is False, "route")
    _expect(route["arbitrarySuffixTrust"] is False, "route")
    _expect(route["browserUrlRole"] == "identity-metadata-only", "route")
    _expect(documented["headRequired"] is False, "route")
    _expect(documented["rangeSemanticsDocumented"] is False, "route")
    _expect(documented["publicAccessWithoutAuthentication"] is True, "route")
    _expect(documented["observedThisSession"] is False, "route")


def _bound_runtime(metadata: Mapping[str, Any]) -> dict[str, Any]:
    identity = metadata["boundIdentity"]
    _expect(identity["version"] == TAG == "v1.31.1", "identity")
    _expect(identity["archiveBytes"] == ARCHIVE_BYTES == 11_413_655, "identity")
    _expect(identity["archiveSha256"] == ARCHIVE_SHA256, "identity")
    _expect(
        ARCHIVE_SHA256 == "c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9",
        "identity",
    )
    _expect(identity["library"] == LIBRARY_NAME == "libonnxruntime.so.1.31.1", "identity")
    _expect(identity["librarySha256"] == LIBRARY_SHA256, "identity")
    _expect(
        LIBRARY_SHA256 == "a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea",
        "identity",
    )
    _expect(identity["dependencyClosure"] == CLOSURE_DIGEST, "identity")
    _expect(
        CLOSURE_DIGEST == "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd",
        "identity",
    )
    _expect(identity["provider"] == PROVIDER == "CPUExecutionProvider", "identity")
    _expect(identity["reconfirmedByReleaseMetadata"] is False, "identity")
    return {
        "archiveBytes": 11_413_655,
        "archiveSha256": ARCHIVE_SHA256,
        "dependencyClosure": CLOSURE_DIGEST,
        "library": LIBRARY_NAME,
        "librarySha256": LIBRARY_SHA256,
        "overwritten": False,
        "provider": PROVIDER,
        "reconfirmedByReleaseMetadata": False,
        "version": TAG,
    }


def _release_request(metadata: Mapping[str, Any]) -> dict[str, Any]:
    _expect(metadata["observedAt"] == OBSERVED_AT, "release")
    _expect(metadata["releaseApiUrl"] == RELEASE_API_URL, "release")
    _expect(metadata["acceptHeader"] == "application/vnd.github+json", "release")
    _expect(metadata["apiVersion"] == "2026-03-10", "release")
    _expect(metadata["selectedApiVersion"] == "2026-03-10", "release")
    _expect(metadata["authenticationUsed"] is False, "release")
    _expect(metadata["httpStatus"] == 404, "release")
    _expect(metadata["responseContentType"] == "application/json; charset=utf-8", "release")
    _expect(metadata["metadataResponseBytes"] == 133, "release")
    _expect(metadata["redirectObserved"] is False, "release")
    _expect(metadata["releaseFound"] is False, "release")
    _expect(metadata["releaseId"] == _NOT_RETURNED, "release")
    _expect(metadata["releaseNodeId"] == _NOT_RETURNED, "release")
    _expect(metadata["targetCommitish"] == _NOT_RETURNED, "release")
    _expect(metadata["draft"] == _NOT_RETURNED, "release")
    _expect(metadata["prerelease"] == _NOT_RETURNED, "release")
    _expect(metadata["createdAt"] == _NOT_RETURNED, "release")
    _expect(metadata["publishedAt"] == _NOT_RETURNED, "release")
    _expect(metadata["updatedAt"] == _NOT_RETURNED, "release")
    _expect(metadata["assetCount"] == _NOT_RETURNED, "release")
    _expect(metadata["assetListDigest"] == "not-issued", "release")
    return {
        "accept": "application/vnd.github+json",
        "apiVersion": "2026-03-10",
        "assetCount": _NOT_RETURNED,
        "assetListDigest": "not-issued",
        "authentication": "none",
        "bodySha256": RELEASE_RESPONSE_SHA256,
        "bytes": 133,
        "contentType": "application/json; charset=utf-8",
        "draft": _NOT_RETURNED,
        "endpoint": RELEASE_API_URL,
        "method": "GET",
        "observedAt": OBSERVED_AT,
        "prerelease": _NOT_RETURNED,
        "redirects": 0,
        "releaseId": _NOT_RETURNED,
        "releaseNodeId": _NOT_RETURNED,
        "status": 404,
        "targetCommit": _NOT_RETURNED,
        "timestamps": _NOT_RETURNED,
    }


def _repository_corroboration(metadata: Mapping[str, Any]) -> dict[str, Any]:
    endpoint = metadata["repositoryEndpoint"]
    _expect(endpoint["httpStatus"] == 404, "repository")
    _expect(endpoint["responseBytes"] == 118, "repository")
    _expect(endpoint["responseSha256"] == REPOSITORY_RESPONSE_SHA256, "repository")
    _expect(endpoint["url"] == "https://api.github.com/repos/microsoft/onnxruntime", "repository")
    _expect(metadata["owner"] == "microsoft", "repository")
    _expect(metadata["repository"] == "onnxruntime", "repository")
    return {
        "alternateRepositoryAdopted": False,
        "bodySha256": REPOSITORY_RESPONSE_SHA256,
        "bytes": 118,
        "status": 404,
        "url": "https://api.github.com/repos/microsoft/onnxruntime",
    }


def _asset_identity(metadata: Mapping[str, Any], authority: Mapping[str, Any]) -> dict[str, Any]:
    _expect(metadata["assetMetadataRequested"] is False, "asset")
    _expect(metadata["selectedAssetUnique"] is False, "asset")
    _expect(authority["officialDigestStatus"] == "not-published", "asset")
    _expect(authority["officialDigestMatchesSealedSha256"] == "not-comparable", "asset")
    _expect(authority["localSha256StillMandatory"] is True, "asset")
    _expect(authority["assetMetadataDigest"] == "not-issued", "asset")
    return {
        "apiUrl": _NOT_RETURNED,
        "architecture": _NOT_RETURNED,
        "assetMetadataRequestMade": False,
        "assetObjectReturned": False,
        "browserUrl": _NOT_RETURNED,
        "contentType": _NOT_RETURNED,
        "createdAt": _NOT_RETURNED,
        "localSha256RemainsMandatory": True,
        "name": _NOT_RETURNED,
        "nodeId": _NOT_RETURNED,
        "officialDigest": "not-published",
        "officialDigestComparison": "not-comparable",
        "size": _NOT_RETURNED,
        "state": _NOT_RETURNED,
        "timestamps": _NOT_RETURNED,
        "updatedAt": _NOT_RETURNED,
        "uploader": _NOT_RETURNED,
    }


def _methods(
    authority: Mapping[str, Any],
    historical: Mapping[str, Any],
    route: Mapping[str, Any],
) -> dict[str, Any]:
    methods = authority["methods"]
    evidence = historical["runtimeRouteEvidence"]
    _expect(methods["releaseMetadataGet"]["authority"] == "metadata-only", "method")
    _expect(methods["releaseMetadataGet"]["performed"] is True, "method")
    _expect(methods["releaseMetadataGet"]["result"] == "not-found", "method")
    _expect(methods["assetMetadataGet"]["performed"] is False, "method")
    _expect(methods["browserHead"]["authority"] == "observational-only", "method")
    _expect(methods["browserHead"]["establishesAbsence"] is False, "method")
    _expect(methods["browserHead"]["performedThisSession"] is False, "method")
    _expect(methods["browserHead"]["historicalStatus"] == 404, "method")
    _expect(methods["octetStream"]["performed"] is False, "method")
    _expect(methods["octetStream"]["documentedStatuses"] == [200, 302], "method")
    _expect(authority["documentedOctetStreamStatuses"] == [200, 302], "method")
    _expect(evidence["observedArchiveHeadStatus"] == 404, "method")
    _expect(evidence["observedContentLength"] == 9, "method")
    _expect(evidence["bodyBytesAccepted"] == 0, "method")
    _expect(route["documentedAssetBehavior"]["publicAccessWithoutAuthentication"] is True, "method")
    return {
        "assetApiBinaryRequestPerformed": False,
        "assetMetadataJsonGet": "permitted-only-after-exact-asset-id",
        "browserHeadDoesNotEstablishPermanentAbsence": True,
        "browserHeadRepeatedInTrack12h": False,
        "browserUrlHead": "observational-only",
        "documentedBinaryOutcomes": [200, 302],
        "octetStream": "future-transfer-method",
        "priorBrowserHeadContentLength": 9,
        "priorBrowserHeadStatus": 404,
        "publicResourcesWithoutAuthentication": True,
        "releaseMetadataJsonGet": "authoritative-metadata-method",
        "sealedMethods": methods,
    }


def _bounded_range(authority: Mapping[str, Any]) -> dict[str, Any]:
    bounded = authority["boundedRange"]
    _expect(bounded["performed"] is False, "range")
    _expect(bounded["liveRequestPermitted"] is False, "range")
    _expect(bounded["status"] == "not-performed", "range")
    _expect(bounded["reason"] == "release-not-found-and-method-not-precommitted", "range")
    _expect(bounded["header"] == "bytes=0-0", "range")
    _expect(authority["archiveBodyBytesAccepted"] == 0, "range")
    return {
        "archiveBodyBytesAccepted": 0,
        "assetIdBound": False,
        "guessedBrowserRouteUsed": False,
        "header": "bytes=0-0",
        "liveRequestPermitted": False,
        "performed": False,
        "reason": "release-not-found-and-method-not-precommitted",
        "status": "not-performed",
    }


def _deviations(metadata: Mapping[str, Any]) -> list[dict[str, Any]]:
    html = metadata["htmlCorroboration"]
    endpoint = metadata["repositoryEndpoint"]
    _expect(html["htmlBodyPersisted"] is False, "deviation")
    _expect(html["releasePageStatus"] == 404, "deviation")
    _expect(html["repositoryPageStatus"] == 404, "deviation")
    _expect(html["releasePageBytes"] == 224_251, "deviation")
    _expect(html["repositoryPageBytes"] == 223_949, "deviation")
    _expect(
        html["releasePageSha256"]
        == "b266817fda72eb6da3808c042bf7944e38eb08c8f021ec3b9af911daa02aa2b3",
        "deviation",
    )
    _expect(
        html["repositoryPageSha256"]
        == "e75547ebcce85345fe588486022ba4cf210afce82696a5af952d55f16f903b43",
        "deviation",
    )
    return [
        {
            "approval": "accepted",
            "establishesRuntimeAssetAuthority": False,
            "httpStatus": 404,
            "id": "repository-endpoint",
            "observation": "official-repository-endpoint-returned-404",
            "responseBytes": endpoint["responseBytes"],
            "responseSha256": endpoint["responseSha256"],
        },
        {
            "approval": "accepted",
            "bodiesSaved": False,
            "establishesRuntimeAssetAuthority": False,
            "id": "html-corroboration",
            "observation": "release-and-repository-html-returned-404-and-were-not-saved",
            "releasePageBytes": html["releasePageBytes"],
            "releasePageSha256": html["releasePageSha256"],
            "releasePageStatus": html["releasePageStatus"],
            "repositoryPageBytes": html["repositoryPageBytes"],
            "repositoryPageSha256": html["repositoryPageSha256"],
            "repositoryPageStatus": html["repositoryPageStatus"],
        },
        {
            "approval": "accepted",
            "endpoints": [
                {
                    "private": False,
                    "status": 200,
                    "url": "https://api.github.com/repos/octocat/Hello-World",
                },
                {"status": 200, "url": "https://api.github.com/orgs/microsoft"},
            ],
            "establishesRuntimeAssetAuthority": False,
            "id": "reachability-control",
            "observation": "known-public-endpoints-returned-200-as-reachability-evidence-only",
            "role": "reachability-only",
            "source": "execution-record",
        },
    ]


def _sequencing() -> dict[str, Any]:
    return {
        "cleanRerunComparisonValidationStatus": "ok",
        "cleanRerunWinner": None,
        "firstComparisonCheck": "affected-by-leftover-comparison-file",
        "payloadExistedAfterCleanup": False,
        "source": "execution-record",
        "temporaryBuildDirectoriesRemoved": True,
    }


def _require_frozen(document: Mapping[str, Any], authority: Mapping[str, Any]) -> None:
    for key, value in runtime_frozen_authority().items():
        _expect(document[key] == value, "frozen-authority")
        _expect(authority[key] == value, "frozen-authority")
    _expect(document["graphLoaded"] is False, "frozen-authority")
    _expect(document["modelSessionCreated"] is False, "frozen-authority")
    _expect(document["runInvoked"] is False, "frozen-authority")
    _expect(authority["graphLoaded"] is False, "frozen-authority")
    _expect(authority["modelSessionCreated"] is False, "frozen-authority")
    _expect(authority["runInvoked"] is False, "frozen-authority")
    _expect(authority["transferAuthorized"] is False, "frozen-authority")
    _expect(authority["runtimeSourceAuthoritySealed"] is False, "frozen-authority")
    _expect(authority["metadataBindsAsset"] is False, "frozen-authority")
    _expect(authority["authorityVersion"] == "not-issued", "frozen-authority")
    _expect(authority["replacementPlanDigest"] == "not-issued", "frozen-authority")
    _expect(authority["replacementPlanAuthorized"] is False, "frozen-authority")
    _expect(authority["historicalRuntimeReused"] is False, "frozen-authority")
    _expect(document["payloadBytesTransferred"] == 0, "frozen-authority")
    _expect(document["mirrorAuthorized"] is False, "frozen-authority")
    _expect(document["alternateSourceAuthorized"] is False, "frozen-authority")
    _expect(document["packageSourceAuthorized"] is False, "frozen-authority")
    _expect(document["runtimeSubstituteAuthorized"] is False, "frozen-authority")
