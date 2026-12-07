"""ONNX Runtime v1.31.1 source-authority records.

Validators read sealed records. They do not contact a network, transfer a
payload, create a root, issue an attempt, load a graph, create a session, or
call Run. Official release metadata is the sealed 404 observation. Synthetic
helpers classify fixture metadata and do not fetch it.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema
from patchpilot_intelligence_evals.track12g_implementation_review import (
    load_track12g_implementation_review,
)

API_VERSION = "2026-03-10"
ACCEPT = "application/vnd.github+json"
BINARY_ACCEPT = "application/octet-stream"
OWNER = "microsoft"
REPOSITORY = "onnxruntime"
TAG = "v1.31.1"
ARCHIVE_NAME = "onnxruntime-linux-x64-1.31.1.tgz"
ARCHIVE_SHA256 = "c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9"
ARCHIVE_BYTES = 11_413_655
LIBRARY_NAME = "libonnxruntime.so.1.31.1"
LIBRARY_SHA256 = "a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea"
CLOSURE_DIGEST = "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd"
PROVIDER = "CPUExecutionProvider"
CHECKPOINT_DIGEST = "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
HISTORICAL_REVIEW_DIGEST = "34501d823618c8f6cdf053008a39334fbf43968e47c68c885e7f50f67ba41a79"
DISPOSITION = "runtime-asset-officially-unavailable"
VERDICT = "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
SESSION_ID = "intelligence-track-12h"
REVIEW_STATUS = "pending-principal-architect-review"
RELEASE_API_URL = "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.1"
REPOSITORY_API_URL = "https://api.github.com/repos/microsoft/onnxruntime"
_REPOSITORY_PAGE_SHA256 = "e75547ebcce85345fe588486022ba4cf210afce82696a5af952d55f16f903b43"
RELEASE_RESPONSE_BODY = (
    '{"message":"Not Found","documentation_url":"https://docs.github.com/rest/releases/'
    'releases#get-a-release-by-tag-name","status":"404"}'
)
REPOSITORY_RESPONSE_BODY = (
    '{"message":"Not Found","documentation_url":"https://docs.github.com/rest/repos/'
    'repos#get-a-repository","status":"404"}'
)
METADATA_SCHEMA = "runtime-release-metadata"
AUTHORITY_SCHEMA = "runtime-source-authority"
CHECKPOINT_SCHEMA = "runtime-checkpoint-disposition"
_METADATA_RECORD = Path("candidates/authorization/onnxruntime-release-metadata.json")
_AUTHORITY_RECORD = Path("candidates/authorization/onnxruntime-source-authority.json")
_CHECKPOINT_RECORD = Path("candidates/authorization/track12g-checkpoint-disposition.json")
_APPROVED_RANGE_STATUSES = frozenset({200, 206, 302})
_SIGNED_MARKERS = ("X-Amz", "Signature=", "token=", "sig=")
VALIDATION = (
    "runtime-release-metadata-validation",
    "runtime-source-authority-validation",
    "runtime-checkpoint-disposition-validation",
)


class SourceAuthorityError(ValueError):
    """A source-authority check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def frozen_authority() -> dict[str, Any]:
    """Return the authority fields this Session cannot grant."""
    return {
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "empiricalScreenPassed": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def release_response_sha256() -> str:
    """SHA-256 of the exact release-by-tag response bytes."""
    return sha256_text(RELEASE_RESPONSE_BODY)


def repository_response_sha256() -> str:
    """SHA-256 of the exact repository response bytes."""
    return sha256_text(REPOSITORY_RESPONSE_BODY)


def classify_digest(official: str | None, sealed: str) -> str:
    """Classify an official digest against the preexisting sealed archive digest."""
    if official is None or official == "":
        return "absent"
    normalized = official.removeprefix("sha256:")
    if normalized == sealed:
        return "match"
    return "conflict"


def disposition_for_release_status(status: int) -> str:
    """Map a release-by-tag status to one fail-closed disposition."""
    if status == 404:
        return "runtime-asset-officially-unavailable"
    if status == 200:
        return "metadata-returned"
    return "blocked-by-unresolved-authority"


def classify_assets(
    assets: Sequence[Mapping[str, Any]],
    *,
    name: str,
    size: int,
    sealed_sha256: str,
) -> dict[str, Any]:
    """Select one exact asset, or fail closed on absence, duplication, or conflict."""
    matches = [asset for asset in assets if asset.get("name") == name]
    if not matches:
        return {
            "code": "absent",
            "disposition": "runtime-asset-officially-unavailable",
            "unique": False,
        }
    if len(matches) > 1:
        return {
            "code": "duplicate-name",
            "disposition": "blocked-by-unresolved-authority",
            "unique": False,
        }
    asset = matches[0]
    if asset.get("state") != "uploaded":
        return {"code": "state", "disposition": "blocked-by-unresolved-authority", "unique": False}
    if "linux-x64" not in name or not name.endswith(".tgz"):
        return {
            "code": "architecture",
            "disposition": "fresh-runtime-identity-conflict",
            "unique": False,
        }
    if int(asset["size"]) != size:
        return {"code": "size", "disposition": "fresh-runtime-identity-conflict", "unique": False}
    official = asset.get("digest")
    digest_status = classify_digest(official if isinstance(official, str) else None, sealed_sha256)
    if digest_status == "conflict":
        return {"code": "digest", "disposition": "fresh-runtime-identity-conflict", "unique": False}
    return {
        "code": "selected",
        "digestStatus": digest_status,
        "disposition": "runtime-source-authority-resolved",
        "unique": True,
    }


def classify_octet_stream(status: int, accept: str) -> str:
    """Classify a future asset-API binary response. This does not read a body."""
    if accept != BINARY_ACCEPT:
        return "not-a-binary-request"
    if status in (200, 302):
        return "future-transfer-outcome"
    return "fail-closed"


def browser_head_establishes_absence(status: int) -> bool:
    """Browser-download HEAD is observational for every status, including 404."""
    del status
    return False


def metadata_binds_asset(*, release_found: bool, digest_status: str, unique: bool) -> bool:
    """Official metadata binds an asset only when one matching asset object exists."""
    return release_found and unique and digest_status in {"absent", "match"}


def live_bounded_range_permitted(
    *,
    implementation_precommitted: bool,
    release_found: bool,
    asset_id_known: bool,
) -> bool:
    """A live one-byte probe requires a precommitted method and a known asset."""
    return implementation_precommitted and release_found and asset_id_known


def redact_github_url(url: str, allowed_hosts: frozenset[str]) -> str:
    """Return an https URL with the query and fragment removed."""
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.scheme != "https" or parts.username or parts.password or parts.port not in (None, 443):
        raise SourceAuthorityError("url")
    if host not in allowed_hosts:
        raise SourceAuthorityError("unexpected-host")
    if ".." in parts.path.split("/"):
        raise SourceAuthorityError("path")
    redacted = urlunsplit((parts.scheme, host, parts.path, "", ""))
    if any(marker in redacted for marker in ("?", *_SIGNED_MARKERS)):
        raise SourceAuthorityError("signed-url")
    return redacted


def evaluate_bounded_range(
    *,
    range_header: str,
    status: int,
    body: bytes,
    range_honored: bool,
    persisted: bool,
    retry: bool,
    redirects: Sequence[str],
    allowed_redirect_hosts: frozenset[str],
) -> dict[str, Any]:
    """Apply the one-byte cap to a synthetic response. The one-byte hash is transport only."""
    decision = _range_decision(
        range_header=range_header,
        status=status,
        body=body,
        range_honored=range_honored,
        persisted=persisted,
        retry=retry,
        redirects=redirects,
        allowed_redirect_hosts=allowed_redirect_hosts,
    )
    transport = "not-applicable"
    if decision == "accepted" and len(body) == 1:
        transport = sha256_text_bytes(body)
    return {
        "acceptedBodyBytes": len(body) if decision == "accepted" else 0,
        "archiveIdentity": False,
        "code": decision,
        "persisted": False,
        "transportSha256": transport,
    }


def sha256_text_bytes(payload: bytes) -> str:
    """SHA-256 of raw transport bytes."""
    return hashlib.sha256(payload).hexdigest()


def _range_decision(
    *,
    range_header: str,
    status: int,
    body: bytes,
    range_honored: bool,
    persisted: bool,
    retry: bool,
    redirects: Sequence[str],
    allowed_redirect_hosts: frozenset[str],
) -> str:
    if retry:
        return "retry"
    if persisted:
        return "persistence"
    if range_header != "bytes=0-0":
        return "range-header"
    if status not in _APPROVED_RANGE_STATUSES:
        return "status"
    if len(redirects) > 1:
        return "redirect-limit"
    for target in redirects:
        try:
            redact_github_url(target, allowed_redirect_hosts)
        except SourceAuthorityError as exc:
            return exc.code
    if status == 302:
        if body:
            return "body-cap"
        if len(redirects) != 1:
            return "redirect"
        return "accepted"
    if not range_honored:
        return "ignored-range"
    if status == 206 and len(body) != 1:
        return "body-cap"
    if len(body) > 1:
        return "body-cap"
    return "accepted"


def _bound_identity() -> dict[str, Any]:
    return {
        "archiveBytes": ARCHIVE_BYTES,
        "archiveName": ARCHIVE_NAME,
        "archiveSha256": ARCHIVE_SHA256,
        "dependencyClosure": CLOSURE_DIGEST,
        "library": LIBRARY_NAME,
        "librarySha256": LIBRARY_SHA256,
        "provider": PROVIDER,
        "reconfirmedByReleaseMetadata": False,
        "version": TAG,
    }


def release_metadata_body() -> dict[str, Any]:
    """Return the release observation before its digest is added."""
    return {
        "acceptHeader": ACCEPT,
        "apiVersion": API_VERSION,
        "apiVersionAuthority": {
            "alsoSupported": "2022-11-28",
            "alsoSupportedThrough": "2028-03-10",
            "documentationUrl": "https://docs.github.com/en/rest/about-the-rest-api/api-versions",
            "requested": API_VERSION,
            "selected": API_VERSION,
        },
        "archiveBodyBytesAccepted": 0,
        "assetCount": "not-returned",
        "assetListDigest": "not-issued",
        "assetMetadataRequested": False,
        "authenticationUsed": False,
        "boundIdentity": _bound_identity(),
        "candidatePayloadBytesAccepted": 0,
        "createdAt": "not-returned",
        "documentationUrl": "https://docs.github.com/rest/releases/releases#get-a-release-by-tag-name",
        "draft": "not-returned",
        "earlierSupportedVersionRequest": {
            "httpStatus": 404,
            "observedAt": "2026-12-05T20:50:45Z",
            "requestedApiVersion": "2022-11-28",
            "responseSha256": release_response_sha256(),
            "role": "correlation-only",
            "selectedApiVersion": "2022-11-28",
        },
        "htmlCorroboration": {
            "htmlBodyPersisted": False,
            "releasePageBytes": 224251,
            "releasePageSha256": "b266817fda72eb6da3808c042bf7944e38eb08c8f021ec3b9af911daa02aa2b3",
            "releasePageStatus": 404,
            "releasePageTitle": "Page not found · GitHub · GitHub",
            "releasePageUrl": "https://github.com/microsoft/onnxruntime/releases/tag/v1.31.1",
            "repositoryPageBytes": 223949,
            "repositoryPageSha256": _REPOSITORY_PAGE_SHA256,
            "repositoryPageStatus": 404,
            "repositoryPageTitle": "Page not found · GitHub · GitHub",
            "repositoryPageUrl": "https://github.com/microsoft/onnxruntime",
            "role": "corroboration-only",
        },
        "htmlUrl": "not-returned",
        "httpStatus": 404,
        "metadataResponseBytes": len(RELEASE_RESPONSE_BODY.encode("utf-8")),
        "observedAt": "2026-12-05T20:55:32Z",
        "owner": OWNER,
        "prerelease": "not-returned",
        "publishedAt": "not-returned",
        "recordKind": "runtime-release-metadata",
        "redirectObserved": False,
        "releaseApiUrl": RELEASE_API_URL,
        "releaseFound": False,
        "releaseId": "not-returned",
        "releaseNodeId": "not-returned",
        "repository": REPOSITORY,
        "repositoryEndpoint": {
            "documentationUrl": "https://docs.github.com/rest/repos/repos#get-a-repository",
            "httpStatus": 404,
            "responseBody": REPOSITORY_RESPONSE_BODY,
            "responseBytes": len(REPOSITORY_RESPONSE_BODY.encode("utf-8")),
            "responseMessage": "Not Found",
            "responseSha256": repository_response_sha256(),
            "role": "same-host-repository-metadata",
            "selectedApiVersion": API_VERSION,
            "url": REPOSITORY_API_URL,
        },
        "responseBody": RELEASE_RESPONSE_BODY,
        "responseContentType": "application/json; charset=utf-8",
        "responseMessage": "Not Found",
        "responseSha256": release_response_sha256(),
        "reviewStatus": REVIEW_STATUS,
        "schemaVersion": "1.0.0",
        "selectedApiVersion": API_VERSION,
        "selectedAssetUnique": False,
        "sessionId": SESSION_ID,
        "tagName": TAG,
        "targetCommitish": "not-returned",
        "updatedAt": "not-returned",
    }


def seal_release_metadata() -> dict[str, Any]:
    """Bind the metadata digest over the release observation."""
    document = release_metadata_body()
    document["metadataDigest"] = sha256_text(canonical_dumps(document))
    _reject_sensitive(document)
    return document


def route_policy_body() -> dict[str, Any]:
    """Return the route policy before its digest is added."""
    return {
        "arbitrarySuffixTrust": False,
        "assetApiRoute": {
            "assetId": "not-returned",
            "class": "github-release-asset-api",
            "established": False,
            "host": "api.github.com",
            "observed": False,
        },
        "binaryRoute": {
            "accept": BINARY_ACCEPT,
            "class": "github-release-binary",
            "deliveryHostObserved": False,
            "deliveryHostSealed": False,
            "documentedStatuses": [200, 302],
            "established": False,
            "observed": False,
            "redirectLimit": 1,
            "revalidateBeforeBodyByte": True,
            "signedQueryPersisted": False,
        },
        "browserUrlRole": "identity-metadata-only",
        "documentedAssetBehavior": {
            "binaryAccept": BINARY_ACCEPT,
            "documentationUrl": "https://docs.github.com/en/rest/releases/assets",
            "headRequired": False,
            "jsonAccept": ACCEPT,
            "observedThisSession": False,
            "publicAccessWithoutAuthentication": True,
            "rangeSemanticsDocumented": False,
        },
        "getRevalidationBeforeBody": True,
        "metadataRoute": {
            "class": "github-release-metadata",
            "established": False,
            "host": "api.github.com",
            "observedStatus": 404,
            "path": "/repos/microsoft/onnxruntime/releases/tags/v1.31.1",
            "requiredContent": "json",
            "requiredTerminalStatus": 200,
        },
        "recordKind": "runtime-route-policy",
        "schemaVersion": "1.0.0",
    }


def seal_route_policy() -> dict[str, Any]:
    """Bind the route-policy digest over the unestablished routes."""
    document = route_policy_body()
    document["routePolicyDigest"] = sha256_text(canonical_dumps(document))
    _reject_sensitive(document)
    return document


def checkpoint_disposition_body() -> dict[str, Any]:
    """Return the Track 12G checkpoint disposition before its digest is added."""
    return {
        "acquisitionAuthorized": False,
        "approvable": False,
        "attemptId": "not-issued",
        "attemptIssued": False,
        "checkpointDigest": CHECKPOINT_DIGEST,
        "currentState": "preflight-failed-before-approval",
        "disposition": "non-approvable-non-reusable",
        "historicalRecord": "candidates/authorization/track12g-implementation-review.json",
        "historicalRecordModified": False,
        "historicalReviewDigest": HISTORICAL_REVIEW_DIGEST,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "preflightStatus": "failed",
        "recordKind": "runtime-checkpoint-disposition",
        "reusable": False,
        "reviewStatus": REVIEW_STATUS,
        "schemaVersion": "1.0.0",
        "sessionId": SESSION_ID,
    }


def seal_checkpoint_disposition() -> dict[str, Any]:
    """Bind the disposition digest over the non-reusable checkpoint decision."""
    document = checkpoint_disposition_body()
    document["dispositionDigest"] = sha256_text(canonical_dumps(document))
    _reject_sensitive(document)
    return document


def source_authority_body() -> dict[str, Any]:
    """Return the withheld source authority before its digest is added."""
    metadata = seal_release_metadata()
    route = seal_route_policy()
    checkpoint = seal_checkpoint_disposition()
    document: dict[str, Any] = {
        "archiveBodyBytesAccepted": 0,
        "assetMetadataDigest": "not-issued",
        "authorityVersion": "not-issued",
        "boundedRange": {
            "header": "bytes=0-0",
            "liveRequestPermitted": live_bounded_range_permitted(
                implementation_precommitted=False,
                release_found=False,
                asset_id_known=False,
            ),
            "maximumAcceptedBodyBytes": 1,
            "performed": False,
            "reason": "release-not-found-and-method-not-precommitted",
            "status": "not-performed",
        },
        "candidatePayloadBytesAccepted": 0,
        "checkpointDispositionDigest": checkpoint["dispositionDigest"],
        "disposition": DISPOSITION,
        "documentedOctetStreamStatuses": [200, 302],
        "graphLoaded": False,
        "historicalRuntimeReused": False,
        "localSha256StillMandatory": True,
        "metadataBindsAsset": False,
        "metadataDigest": metadata["metadataDigest"],
        "methods": {
            "assetMetadataGet": {
                "authority": "metadata-only",
                "performed": False,
                "result": "not-requested",
            },
            "boundedRange": {
                "authority": "not-performed",
                "performed": False,
                "result": "withheld",
            },
            "browserHead": {
                "authority": "observational-only",
                "establishesAbsence": False,
                "historicalStatus": 404,
                "performedThisSession": False,
            },
            "octetStream": {
                "authority": "future-transfer",
                "documentedStatuses": [200, 302],
                "performed": False,
            },
            "releaseMetadataGet": {
                "authority": "metadata-only",
                "performed": True,
                "result": "not-found",
            },
        },
        "modelSessionCreated": False,
        "officialDigestMatchesSealedSha256": "not-comparable",
        "officialDigestStatus": "not-published",
        "recordKind": "runtime-source-authority",
        "releaseFound": False,
        "replacementPlanAuthorized": False,
        "replacementPlanDigest": "not-issued",
        "reviewStatus": REVIEW_STATUS,
        "routePolicyDigest": route["routePolicyDigest"],
        "runInvoked": False,
        "runtimeSourceAuthoritySealed": False,
        "schemaVersion": "1.0.0",
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
        "transferAuthorized": False,
        "verdict": VERDICT,
    }
    document.update(frozen_authority())
    return document


def seal_source_authority() -> dict[str, Any]:
    """Bind the source-authority digest over the withheld decision."""
    document = source_authority_body()
    document["sourceAuthorityDigest"] = sha256_text(canonical_dumps(document))
    _reject_sensitive(document)
    return document


def release_metadata_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed release observation."""
    return closed_const_schema(
        METADATA_SCHEMA, "ONNX Runtime release metadata", seal_release_metadata()
    )


def source_authority_schema() -> dict[str, Any]:
    """Return the closed schema for the withheld source authority."""
    return closed_const_schema(
        AUTHORITY_SCHEMA,
        "ONNX Runtime source authority",
        seal_source_authority(),
    )


def checkpoint_disposition_schema() -> dict[str, Any]:
    """Return the closed schema for the Track 12G checkpoint disposition."""
    return closed_const_schema(
        CHECKPOINT_SCHEMA,
        "Track 12G checkpoint disposition",
        seal_checkpoint_disposition(),
    )


def load_release_metadata(root: Path | None = None) -> dict[str, Any]:
    """Load the committed release observation and refuse drift."""
    return _load(_METADATA_RECORD, METADATA_SCHEMA, seal_release_metadata, root)


def load_source_authority(root: Path | None = None) -> dict[str, Any]:
    """Load the committed source authority and require the sibling digests."""
    document = _load(_AUTHORITY_RECORD, AUTHORITY_SCHEMA, seal_source_authority, root)
    metadata = load_release_metadata(root)
    checkpoint = load_checkpoint_disposition(root)
    route_digest = sha256_text(canonical_dumps(route_policy_body()))
    if document["metadataDigest"] != metadata["metadataDigest"]:
        raise SourceAuthorityError("metadata-digest")
    if document["checkpointDispositionDigest"] != checkpoint["dispositionDigest"]:
        raise SourceAuthorityError("checkpoint-digest")
    if document["routePolicyDigest"] != route_digest:
        raise SourceAuthorityError("route-digest")
    if document["disposition"] != DISPOSITION or document["transferAuthorized"] is not False:
        raise SourceAuthorityError("disposition")
    _require_frozen(document)
    return document


def load_checkpoint_disposition(root: Path | None = None) -> dict[str, Any]:
    """Load the checkpoint disposition and require the historical review unchanged."""
    document = _load(_CHECKPOINT_RECORD, CHECKPOINT_SCHEMA, seal_checkpoint_disposition, root)
    historical = load_track12g_implementation_review(root)
    if historical["reviewDigest"] != document["historicalReviewDigest"]:
        raise SourceAuthorityError("historical-drift")
    if historical["localCheckpointDigest"] != document["checkpointDigest"]:
        raise SourceAuthorityError("checkpoint")
    if historical["operatorCheckpoint"]["approvable"] is not False:
        raise SourceAuthorityError("checkpoint")
    if document["reusable"] is not False or document["historicalRecordModified"] is not False:
        raise SourceAuthorityError("checkpoint")
    return document


def register(commands: Any) -> None:
    """Add the Track 12H validators. They do not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate one sealed Track 12H record and return its frozen summary."""
    if command not in VALIDATION:
        raise KeyError(command)
    if command == "runtime-release-metadata-validation":
        document = load_release_metadata()
        return {
            "archiveBodyBytesAccepted": document["archiveBodyBytesAccepted"],
            "httpStatus": document["httpStatus"],
            "metadataDigest": document["metadataDigest"],
            "releaseFound": document["releaseFound"],
            "status": "ok",
        }
    if command == "runtime-checkpoint-disposition-validation":
        document = load_checkpoint_disposition()
        return {
            "approvable": document["approvable"],
            "checkpointDigest": document["checkpointDigest"],
            "dispositionDigest": document["dispositionDigest"],
            "reusable": document["reusable"],
            "status": "ok",
        }
    document = load_source_authority()
    return {
        "acquisitionAuthorized": False,
        "attemptId": document["attemptId"],
        "disposition": document["disposition"],
        "operatorApproval": document["operatorApproval"],
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "sourceAuthorityDigest": document["sourceAuthorityDigest"],
        "status": "ok",
        "transferAuthorized": False,
        "verdict": document["verdict"],
    }


def _load(
    relative: Path,
    schema_name: str,
    builder: Callable[[], dict[str, Any]],
    root: Path | None,
) -> dict[str, Any]:
    base = repo_root() if root is None else root
    loaded = json.loads((base / relative).read_text(encoding="utf-8"))
    expected = builder()
    if not isinstance(loaded, dict) or loaded != expected:
        raise SourceAuthorityError("record-drift")
    try:
        validate(schema_name, loaded)
    except SchemaValidationError as exc:
        raise SourceAuthorityError("schema") from exc
    return loaded


def _require_frozen(document: Mapping[str, Any]) -> None:
    expected = frozen_authority()
    for key, value in expected.items():
        if document.get(key) != value:
            raise SourceAuthorityError("frozen-authority")
    if document.get("graphLoaded") is not False or document.get("runInvoked") is not False:
        raise SourceAuthorityError("frozen-authority")
    if document.get("modelSessionCreated") is not False:
        raise SourceAuthorityError("frozen-authority")


def _reject_sensitive(document: Mapping[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in ("AKIA", "ghp_", "/home/", "?", "X-Amz", "Signature=")):
        raise SourceAuthorityError("sensitive")
