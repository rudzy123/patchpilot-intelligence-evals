"""Track 12J restored ONNX Runtime v1.31.1 source confirmation.

Validators read sealed records. They do not contact a network, transfer a
payload, create a root, issue an attempt, load a graph, create a session, or
call Run. The sealed observation is the 2026-12-09 JSON metadata retrieval.
Response bodies are not retained.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from functools import cache
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_path_decision import load_decision
from patchpilot_intelligence_evals.runtime_source_authority import (
    CLOSURE_DIGEST,
    LIBRARY_NAME,
    LIBRARY_SHA256,
    PROVIDER,
    load_checkpoint_disposition,
    load_release_metadata,
    load_source_authority,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema
from patchpilot_intelligence_evals.track12h_implementation_review import (
    load_track12h_implementation_review,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    COMPARISON_DIGEST,
    DECISION_DIGEST,
    DISPOSITION_DIGEST,
    LANDSCAPE_DIGEST,
    METADATA_DIGEST,
    PIN_ARCHIVE,
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
    ROUTE_POLICY_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
    TRACK12H_REVIEW_DIGEST,
    load_track12i_implementation_review,
)

API_VERSION = "2026-03-10"
ACCEPT = "application/vnd.github+json"
BINARY_ACCEPT = "application/octet-stream"
OWNER = "microsoft"
REPOSITORY = "onnxruntime"
TAG = "v1.31.1"
SESSION_ID = "intelligence-track-12j"
REVIEW_STATUS = "pending-principal-architect-review"
METADATA_SCHEMA = "restored-runtime-metadata"
AUTHORITY_SCHEMA = "restored-runtime-source-authority"
AUTHORITY_VERSION = "restored-runtime-source-authority-1.0.0"
DISPOSITION = "blocked-by-unresolved-authority"
VERDICT = "BLOCKED BY UNRESOLVED AUTHORITY"
BLOCKING_CODE = "tag-commit-unresolved"
OBSERVED_TARGET = "rel-1.31.1"
RELEASE_NODE_ID = "RE_kwDOCVq1mM4ZT-p7"
ASSET_NODE_ID = "RA_kwDOCVq1mM4oe-P_"
ASSET_CONTENT_TYPE = "application/x-compressed"
JSON_CONTENT_TYPE = "application/json; charset=utf-8"
MEDIA_TYPE = "github.v3; format=json"
RELEASE_RESPONSE_BYTES = 18112
ASSET_RESPONSE_BYTES = 1507
RELEASE_RESPONSE_SHA256 = "6ea4d7537359136d8fe40b08208c00b210ea1afeb407fc240968b0eb4966dd3f"
ASSET_RESPONSE_SHA256 = "77c726711a86103a4a9f38de4e7d861e15f47fbe2fe6b852c2e1c52c2321be3d"
RELEASE_DOC = "https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name"
ASSET_DOC = "https://docs.github.com/en/rest/releases/assets#get-a-release-asset"
RELEASE_API_URL = "https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.1"
RELEASE_OBJECT_URL = "https://api.github.com/repos/microsoft/onnxruntime/releases/424667771"
RELEASE_HTML_URL = "https://github.com/microsoft/onnxruntime/releases/tag/v1.31.1"
ASSET_API_URL = "https://api.github.com/repos/microsoft/onnxruntime/releases/assets/679207935"
BROWSER_URL = (
    "https://github.com/microsoft/onnxruntime/releases/download/"
    "v1.31.1/onnxruntime-linux-x64-1.31.1.tgz"
)
_METADATA_RECORD = Path("candidates/authorization/onnxruntime-v1311-restored-metadata.json")
_AUTHORITY_RECORD = Path("candidates/authorization/onnxruntime-v1311-source-authority.json")
_SHA = re.compile(r"^[0-9a-f]{40}$")
_SIGNED = ("?", "Signature=", "token=", "X-Amz")
_SENSITIVE = ("AKIA", "ghp_", "/home/", "?", "X-Amz", "Signature=")
REVALIDATION_FIELDS: tuple[str, ...] = (
    "assetId",
    "assetName",
    "draft",
    "officialDigest",
    "prerelease",
    "releaseId",
    "size",
    "state",
    "tagTarget",
    "uniqueness",
)
_INVENTORY: tuple[tuple[int, str], ...] = (
    (679207860, "onnxruntime-linux-aarch64-1.31.1.tgz"),
    (679207935, "onnxruntime-linux-x64-1.31.1.tgz"),
    (679207977, "onnxruntime-linux-x64-gpu_cuda12-1.31.1.tgz"),
    (679208494, "onnxruntime-linux-x64-gpu_cuda13-1.31.1.tgz"),
    (679208822, "onnxruntime-osx-arm64-1.31.1.tgz"),
    (679208863, "onnxruntime-win-arm64-1.31.1.zip"),
    (679208942, "onnxruntime-win-arm64x-1.31.1.zip"),
    (679209110, "onnxruntime-win-x64-1.31.1.zip"),
    (679209185, "onnxruntime-win-x64-gpu_cuda12-1.31.1.zip"),
    (679209599, "onnxruntime-win-x64-gpu_cuda13-1.31.1.zip"),
)
_PRIORITY: tuple[str, ...] = (
    "binary-body",
    "octet-stream-sent",
    "bounded-range",
    "authentication-required",
    "release-not-found",
    "asset-not-found",
    "unresolved-status",
    "non-json",
    "redirect",
    "signed-query",
    "draft",
    "prerelease",
    "missing-asset",
    "duplicate-asset",
    "asset-state",
    "digest-absent",
    "identity-release-id",
    "identity-tag",
    "identity-asset-id",
    "identity-asset-name",
    "identity-size",
    "identity-digest",
    "identity-url",
    "identity-content-type",
    "tag-commit-diverged",
    "tag-commit-unresolved",
)
_DISPOSITION: dict[str, str] = {
    "asset-not-found": "runtime-asset-missing-or-duplicate",
    "asset-state": "runtime-release-state-ineligible",
    "authentication-required": "blocked-by-unresolved-authority",
    "binary-body": "blocked-by-unresolved-authority",
    "bounded-range": "blocked-by-unresolved-authority",
    "digest-absent": "blocked-by-unresolved-authority",
    "draft": "runtime-release-state-ineligible",
    "duplicate-asset": "runtime-asset-missing-or-duplicate",
    "identity-asset-id": "runtime-source-identity-diverged",
    "identity-asset-name": "runtime-source-identity-diverged",
    "identity-content-type": "runtime-source-identity-diverged",
    "identity-digest": "runtime-source-identity-diverged",
    "identity-release-id": "runtime-source-identity-diverged",
    "identity-size": "runtime-source-identity-diverged",
    "identity-tag": "runtime-source-identity-diverged",
    "identity-url": "runtime-source-identity-diverged",
    "missing-asset": "runtime-asset-missing-or-duplicate",
    "non-json": "blocked-by-unresolved-authority",
    "octet-stream-sent": "blocked-by-unresolved-authority",
    "prerelease": "runtime-release-state-ineligible",
    "redirect": "blocked-by-unresolved-authority",
    "release-not-found": "runtime-asset-missing-or-duplicate",
    "signed-query": "blocked-by-unresolved-authority",
    "tag-commit-diverged": "runtime-source-identity-diverged",
    "tag-commit-unresolved": "blocked-by-unresolved-authority",
    "unresolved-status": "blocked-by-unresolved-authority",
}
_VERDICTS: dict[str, str] = {
    "blocked-by-unresolved-authority": "BLOCKED BY UNRESOLVED AUTHORITY",
    "runtime-asset-missing-or-duplicate": "RUNTIME ASSET MISSING OR DUPLICATE",
    "runtime-release-state-ineligible": "RUNTIME RELEASE STATE INELIGIBLE",
    "runtime-source-authority-confirmed": "RUNTIME SOURCE AUTHORITY CONFIRMED",
    "runtime-source-identity-diverged": "RUNTIME SOURCE IDENTITY DIVERGED",
}
VALIDATION = (
    "restored-runtime-metadata-validation",
    "restored-runtime-source-authority-validation",
)
_DIGEST_EXCLUSIONS: tuple[str, ...] = (
    "hostIdentity",
    "localPaths",
    "operatorIdentity",
    "rateLimitFields",
    "retrievalTimestamps",
    "transientHeaders",
)


class ConfirmationError(ValueError):
    """A restored-runtime confirmation check failed closed. The message is a code."""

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
        "runtimeQualificationAuthorized": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def live_observation() -> dict[str, Any]:
    """Return the official JSON observation. This does not contact a network."""
    return {
        "acceptHeader": ACCEPT,
        "asset": {
            "apiUrl": ASSET_API_URL,
            "browserDownloadUrl": BROWSER_URL,
            "contentType": ASSET_CONTENT_TYPE,
            "createdAt": "2026-10-26T19:24:20Z",
            "digest": PIN_DIGEST,
            "id": PIN_ASSET_ID,
            "name": PIN_ARCHIVE,
            "nodeId": ASSET_NODE_ID,
            "size": PIN_BYTES,
            "state": "uploaded",
            "updatedAt": "2026-10-26T19:24:21Z",
        },
        "assetResponseBytes": ASSET_RESPONSE_BYTES,
        "assetResponseContentType": JSON_CONTENT_TYPE,
        "assetStatus": 200,
        "authenticationRequired": False,
        "binaryBodyBytesAccepted": 0,
        "boundedRangePerformed": False,
        "draft": False,
        "immutable": False,
        "inventory": [{"id": asset_id, "name": name} for asset_id, name in _INVENTORY],
        "octetStreamAcceptSent": False,
        "prerelease": False,
        "redirectObserved": False,
        "releaseHtmlUrl": RELEASE_HTML_URL,
        "releaseId": PIN_RELEASE_ID,
        "releaseObjectUrl": RELEASE_OBJECT_URL,
        "releaseResponseBytes": RELEASE_RESPONSE_BYTES,
        "releaseResponseContentType": JSON_CONTENT_TYPE,
        "releaseStatus": 200,
        "requestUrl": RELEASE_API_URL,
        "tagCommitSha": None,
        "tagName": TAG,
        "targetCommitish": OBSERVED_TARGET,
    }


def classify(observation: Mapping[str, Any]) -> dict[str, Any]:
    """Return one fail-closed disposition for an observation."""
    if set(_PRIORITY) != set(_DISPOSITION):
        raise ConfirmationError("priority")
    failures = _failures(observation)
    unknown = failures.difference(_PRIORITY)
    if unknown:
        raise ConfirmationError("failure")
    code = next((item for item in _PRIORITY if item in failures), None)
    if code is None:
        disposition = "runtime-source-authority-confirmed"
        blocking = "none"
    else:
        disposition = _DISPOSITION[code]
        blocking = code
    sealed = disposition == "runtime-source-authority-confirmed"
    return {
        "binaryBodyBytesAccepted": 0,
        "blockingCode": blocking,
        "disposition": disposition,
        "planUpdateAuthorized": sealed,
        "runtimeSourceAuthoritySealed": sealed,
        "transferAuthorized": False,
        "verdict": _VERDICTS[disposition],
    }


def revalidation_requirements() -> dict[str, Any]:
    """Return the fields a future preflight must match before body byte one."""
    return {
        "assetId": PIN_ASSET_ID,
        "assetName": PIN_ARCHIVE,
        "draft": False,
        "officialDigest": PIN_DIGEST,
        "prerelease": False,
        "releaseId": PIN_RELEASE_ID,
        "size": PIN_BYTES,
        "state": "uploaded",
        "tagTarget": PIN_COMMIT,
        "uniqueness": 1,
    }


def observed_revalidation(observation: Mapping[str, Any]) -> dict[str, Any]:
    """Project one observation onto the future-preflight fields."""
    asset = _asset(observation.get("asset"))
    inventory = _inventory(observation.get("inventory"))
    digest = asset.get("digest")
    return {
        "assetId": asset["id"],
        "assetName": asset["name"],
        "draft": _flag(observation.get("draft"), "draft"),
        "officialDigest": digest if isinstance(digest, str) else None,
        "prerelease": _flag(observation.get("prerelease"), "prerelease"),
        "releaseId": _integer(observation.get("releaseId"), "release-id"),
        "size": asset["size"],
        "state": asset["state"],
        "tagTarget": _resolved_tag_target(observation),
        "uniqueness": _name_count(inventory),
    }


def revalidation_comparison(observation: Mapping[str, Any]) -> dict[str, str]:
    """Compare one observation with the sealed preflight requirements."""
    observed = observed_revalidation(observation)
    required = revalidation_requirements()
    comparison: dict[str, str] = {}
    for key in REVALIDATION_FIELDS:
        actual = observed[key]
        if key == "tagTarget" and actual == "unresolved":
            comparison[key] = "unresolved"
        elif actual == required[key]:
            comparison[key] = "match"
        elif actual is None or actual == "":
            comparison[key] = "absent"
        else:
            comparison[key] = "diverged"
    return comparison


def revalidation_matches(observation: Mapping[str, Any]) -> bool:
    """Return whether every preflight field matches the sealed requirement."""
    return set(revalidation_comparison(observation).values()) == {"match"}


def future_preflight_may_accept_body_byte_one(*, authority_sealed: bool, matches: bool) -> bool:
    """A later preflight may accept a body only after a seal and a full match."""
    return authority_sealed and matches


def session_body_bytes_accepted() -> int:
    """Track 12J accepts no runtime or candidate body bytes."""
    return 0


def architecture_from_name(name: str) -> str:
    """Derive linux-x64 from the exact CPU archive name."""
    if name != PIN_ARCHIVE:
        raise ConfirmationError("architecture")
    if "linux-x64" not in name or "gpu" in name:
        raise ConfirmationError("architecture")
    return "linux-x64"


@cache
def historical_baseline() -> dict[str, Any]:
    """Recompute Track 12H and Track 12I and refuse historical drift."""
    metadata = load_release_metadata()
    authority = load_source_authority()
    checkpoint = load_checkpoint_disposition()
    historical = load_track12h_implementation_review()
    current = load_track12i_implementation_review()
    decision = load_decision()
    if metadata["metadataDigest"] != METADATA_DIGEST:
        raise ConfirmationError("track12h")
    if authority["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise ConfirmationError("track12h")
    if authority["routePolicyDigest"] != ROUTE_POLICY_DIGEST:
        raise ConfirmationError("track12h")
    if authority["runtimeSourceAuthoritySealed"] is not False:
        raise ConfirmationError("track12h")
    if authority["verdict"] != "RUNTIME ASSET OFFICIALLY UNAVAILABLE":
        raise ConfirmationError("track12h")
    if (
        checkpoint["checkpointDigest"]
        != "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
    ):
        raise ConfirmationError("checkpoint")
    if checkpoint["dispositionDigest"] != DISPOSITION_DIGEST:
        raise ConfirmationError("checkpoint")
    if checkpoint["approvable"] is not False or checkpoint["reusable"] is not False:
        raise ConfirmationError("checkpoint")
    if checkpoint["historicalRecordModified"] is not False:
        raise ConfirmationError("checkpoint")
    if historical["reviewDigest"] != TRACK12H_REVIEW_DIGEST:
        raise ConfirmationError("track12h")
    if review_digest(historical) != historical["reviewDigest"]:
        raise ConfirmationError("track12h")
    if current["reviewDigest"] != review_digest(current):
        raise ConfirmationError("track12i")
    if decision["decision"] != "wait-for-exact-runtime-restoration":
        raise ConfirmationError("track12i")
    if (
        decision["restorationObserved"] is not True
        or decision["furtherWaitingRequired"] is not False
    ):
        raise ConfirmationError("track12i")
    if decision["landscapeDigest"] != LANDSCAPE_DIGEST:
        raise ConfirmationError("track12i")
    if decision["comparisonDigest"] != COMPARISON_DIGEST:
        raise ConfirmationError("track12i")
    if decision["decisionDigest"] != DECISION_DIGEST:
        raise ConfirmationError("track12i")
    if decision["historicalRecordsModified"] is not False:
        raise ConfirmationError("track12i")
    if decision["runtimeQualificationAuthorized"] is not False:
        raise ConfirmationError("track12i")
    return {
        "checkpointApprovable": False,
        "checkpointDigest": checkpoint["checkpointDigest"],
        "checkpointDispositionDigest": checkpoint["dispositionDigest"],
        "checkpointReusable": False,
        "comparisonDigest": decision["comparisonDigest"],
        "decision": decision["decision"],
        "decisionDigest": decision["decisionDigest"],
        "furtherWaitingRequired": False,
        "historicalRecordsModified": False,
        "landscapeDigest": decision["landscapeDigest"],
        "restorationObserved": True,
        "track12gCheckpointResurrected": False,
        "track12hMetadataDigest": metadata["metadataDigest"],
        "track12hReviewDigest": historical["reviewDigest"],
        "track12hRoutePolicyDigest": authority["routePolicyDigest"],
        "track12hRuntimeSourceAuthoritySealed": False,
        "track12hSourceAuthorityDigest": authority["sourceAuthorityDigest"],
        "track12hVerdict": authority["verdict"],
        "track12iReviewDigest": current["reviewDigest"],
    }


def metadata_document() -> dict[str, Any]:
    """Return the sealed metadata record without reading its schema file."""
    observation = live_observation()
    result = classify(observation)
    if result["blockingCode"] != BLOCKING_CODE or result["disposition"] != DISPOSITION:
        raise ConfirmationError("observation")
    asset = _selected_asset(observation)
    document: dict[str, Any] = {
        "acceptHeader": ACCEPT,
        "apiVersion": API_VERSION,
        "asset": asset,
        "assetCount": len(_inventory(observation.get("inventory"))),
        "assetInventory": _inventory(observation.get("inventory")),
        "assetMetadataDigest": sha256_text(canonical_dumps(asset)),
        "assetResponse": _response(
            "asset",
            ASSET_RESPONSE_BYTES,
            ASSET_RESPONSE_SHA256,
            ASSET_API_URL,
        ),
        "assetUploader": {"id": 247253654, "login": "eserscor", "type": "User"},
        "authenticationUsed": False,
        "binaryBodyBytesAccepted": 0,
        "boundLibrary": {
            "dependencyClosure": CLOSURE_DIGEST,
            "library": LIBRARY_NAME,
            "librarySha256": LIBRARY_SHA256,
            "provider": PROVIDER,
            "providerObservedInMetadata": False,
            "reconfirmedByReleaseMetadata": False,
        },
        "boundedRangePerformed": False,
        "candidatePayloadBytesAccepted": 0,
        "exactCpuIdCount": _id_count(_inventory(observation.get("inventory"))),
        "exactCpuNameCount": _name_count(_inventory(observation.get("inventory"))),
        "mediaType": MEDIA_TYPE,
        "octetStreamAcceptSent": False,
        "officialSchema": {
            "assetDigest": "string-or-null",
            "assetDocumentationUrl": ASSET_DOC,
            "binaryAccept": BINARY_ACCEPT,
            "jsonAccept": ACCEPT,
            "releaseDocumentationUrl": RELEASE_DOC,
            "releaseHasResolvedCommitField": False,
            "targetCommitish": "branch-or-commit-sha",
        },
        "owner": OWNER,
        "recordKind": "restored-runtime-metadata",
        "release": _release_identity(observation),
        "releaseAuthor": {"id": 247253654, "login": "eserscor", "type": "User"},
        "releaseMetadataDigest": sha256_text(canonical_dumps(_release_identity(observation))),
        "releaseResponse": _response(
            "release",
            RELEASE_RESPONSE_BYTES,
            RELEASE_RESPONSE_SHA256,
            RELEASE_API_URL,
        ),
        "repository": REPOSITORY,
        "reviewStatus": REVIEW_STATUS,
        "schemaVersion": "1.0.0",
        "selectedApiVersion": API_VERSION,
        "selectedAssetList": [asset],
        "selectedAssetListDigest": sha256_text(canonical_dumps([asset])),
        "sessionId": SESSION_ID,
    }
    _reject_sensitive(document)
    document["metadataDigest"] = sha256_text(
        canonical_dumps({key: value for key, value in document.items() if key != "metadataDigest"})
    )
    _reject_sensitive(document)
    return document


def metadata_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed metadata record."""
    return closed_const_schema(
        METADATA_SCHEMA,
        "Restored ONNX Runtime v1.31.1 metadata",
        metadata_document(),
    )


def seal_metadata() -> dict[str, Any]:
    """Validate the sealed metadata record against its closed schema."""
    document = metadata_document()
    validate(METADATA_SCHEMA, document)
    return document


def route_policy_body() -> dict[str, Any]:
    """Return the metadata route policy before its digest is added."""
    return {
        "arbitrarySuffixTrust": False,
        "assetMetadata": {
            "accept": ACCEPT,
            "apiVersion": API_VERSION,
            "content": "json",
            "established": True,
            "host": "api.github.com",
            "path": f"/repos/{OWNER}/{REPOSITORY}/releases/assets/{PIN_ASSET_ID}",
            "terminalStatus": 200,
        },
        "binaryRouteObserved": False,
        "browserUrlRole": "future-binary-identity-only",
        "boundedRangePerformed": False,
        "credentials": False,
        "octetStreamAcceptSent": False,
        "recordKind": "restored-runtime-route-policy",
        "releaseMetadata": {
            "accept": ACCEPT,
            "apiVersion": API_VERSION,
            "content": "json",
            "established": True,
            "host": "api.github.com",
            "path": f"/repos/{OWNER}/{REPOSITORY}/releases/tags/{TAG}",
            "terminalStatus": 200,
        },
        "schemaVersion": "1.0.0",
        "signedQueryPersisted": False,
    }


def revalidation_contract_body() -> dict[str, Any]:
    """Return the non-immutable preflight contract before its digest is added."""
    observation = live_observation()
    return {
        "bodyByteOneAuthorized": False,
        "driftStopsBeforeBodyByteOne": True,
        "fieldComparison": revalidation_comparison(observation),
        "fields": list(REVALIDATION_FIELDS),
        "matches": revalidation_matches(observation),
        "recordKind": "restored-runtime-revalidation-contract",
        "releaseImmutable": False,
        "required": revalidation_requirements(),
        "schemaVersion": "1.0.0",
    }


def authority_document() -> dict[str, Any]:
    """Return the sealed source-authority record without reading its schema file."""
    metadata = metadata_document()
    route = route_policy_body()
    contract = revalidation_contract_body()
    result = classify(live_observation())
    if result["runtimeSourceAuthoritySealed"] is not False:
        raise ConfirmationError("authority")
    route_digest = sha256_text(canonical_dumps(route))
    contract_digest = sha256_text(canonical_dumps(contract))
    document: dict[str, Any] = {
        "assetMetadataDigest": metadata["assetMetadataDigest"],
        "authorityVersion": "not-issued",
        "binaryBodyBytesAccepted": 0,
        "blockingCode": result["blockingCode"],
        "boundedRangePerformed": False,
        "candidatePayloadBytesAccepted": 0,
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "digestExclusions": list(_DIGEST_EXCLUSIONS),
        "disposition": result["disposition"],
        "graphLoaded": False,
        "historicalBaseline": dict(historical_baseline()),
        "metadataDigest": metadata["metadataDigest"],
        "modelSessionCreated": False,
        "octetStreamAcceptSent": False,
        "planDigest": "not-issued",
        "planUpdateAuthorized": False,
        "recordKind": "restored-runtime-source-authority",
        "releaseMetadataDigest": metadata["releaseMetadataDigest"],
        "replacementPlanDigest": "not-issued",
        "revalidationContract": contract,
        "revalidationContractDigest": contract_digest,
        "reviewStatus": REVIEW_STATUS,
        "routePolicy": route,
        "routePolicyDigest": route_digest,
        "runInvoked": False,
        "runtimeSourceAuthoritySealed": False,
        "schemaVersion": "1.0.0",
        "selectedAssetListDigest": metadata["selectedAssetListDigest"],
        "sessionBodyBytesAccepted": session_body_bytes_accepted(),
        "sessionId": SESSION_ID,
        "transferAuthorized": False,
        "verdict": result["verdict"],
    }
    document.update(frozen_authority())
    _reject_sensitive(document)
    if "retrievedAt" in json.dumps(document):
        raise ConfirmationError("retrieval-timestamp")
    document["sourceAuthorityDigest"] = sha256_text(
        canonical_dumps(
            {key: value for key, value in document.items() if key != "sourceAuthorityDigest"}
        )
    )
    _reject_sensitive(document)
    return document


def authority_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed source-authority record."""
    return closed_const_schema(
        AUTHORITY_SCHEMA,
        "Restored ONNX Runtime v1.31.1 source authority",
        authority_document(),
    )


def seal_authority() -> dict[str, Any]:
    """Validate the sealed source authority against its closed schema."""
    document = authority_document()
    validate(AUTHORITY_SCHEMA, document)
    return document


def load_metadata(root: Path | None = None) -> dict[str, Any]:
    """Load the committed metadata record and refuse drift."""
    return _load(_METADATA_RECORD, METADATA_SCHEMA, metadata_document, root)


def load_authority(root: Path | None = None) -> dict[str, Any]:
    """Load the committed source authority and require the sibling records."""
    document = _load(_AUTHORITY_RECORD, AUTHORITY_SCHEMA, authority_document, root)
    metadata = load_metadata(root)
    if document["metadataDigest"] != metadata["metadataDigest"]:
        raise ConfirmationError("metadata-digest")
    if document["assetMetadataDigest"] != metadata["assetMetadataDigest"]:
        raise ConfirmationError("asset-digest")
    if document["releaseMetadataDigest"] != metadata["releaseMetadataDigest"]:
        raise ConfirmationError("release-digest")
    if document["selectedAssetListDigest"] != metadata["selectedAssetListDigest"]:
        raise ConfirmationError("asset-list-digest")
    route_digest = sha256_text(canonical_dumps(route_policy_body()))
    contract_digest = sha256_text(canonical_dumps(revalidation_contract_body()))
    if document["routePolicyDigest"] != route_digest:
        raise ConfirmationError("route-digest")
    if document["revalidationContractDigest"] != contract_digest:
        raise ConfirmationError("contract-digest")
    if document["runtimeSourceAuthoritySealed"] is not False:
        raise ConfirmationError("authority")
    if document["transferAuthorized"] is not False or document["planUpdateAuthorized"] is not False:
        raise ConfirmationError("authority")
    if document["historicalBaseline"] != historical_baseline():
        raise ConfirmationError("baseline")
    _require_frozen(document)
    return document


def register(commands: Any) -> None:
    """Add the Track 12J validators. They do not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate one sealed Track 12J record and return its frozen summary."""
    if command == "restored-runtime-metadata-validation":
        document = load_metadata()
        asset = document["asset"]
        if not isinstance(asset, dict):
            raise ConfirmationError("asset")
        return {
            "binaryBodyBytesAccepted": 0,
            "exactCpuNameCount": document["exactCpuNameCount"],
            "metadataDigest": document["metadataDigest"],
            "officialDigest": asset["digest"],
            "status": "ok",
        }
    if command == "restored-runtime-source-authority-validation":
        document = load_authority()
        return {
            "acquisitionAuthorized": False,
            "authorityVersion": document["authorityVersion"],
            "blockingCode": document["blockingCode"],
            "disposition": document["disposition"],
            "payloadTransferAuthorized": False,
            "runtimeSourceAuthoritySealed": False,
            "sourceAuthorityDigest": document["sourceAuthorityDigest"],
            "status": "ok",
            "transferAuthorized": False,
            "verdict": document["verdict"],
        }
    raise KeyError(command)


def _failures(observation: Mapping[str, Any]) -> set[str]:
    failures: set[str] = set()
    if _integer(observation.get("binaryBodyBytesAccepted"), "body") != 0:
        failures.add("binary-body")
    release_bytes = _integer(observation.get("releaseResponseBytes"), "body")
    asset_bytes = _integer(observation.get("assetResponseBytes"), "body")
    if release_bytes >= PIN_BYTES or asset_bytes >= PIN_BYTES:
        failures.add("binary-body")
    if _flag(observation.get("octetStreamAcceptSent"), "accept"):
        failures.add("octet-stream-sent")
    if _text(observation.get("acceptHeader"), "accept") == BINARY_ACCEPT:
        failures.add("octet-stream-sent")
    if _flag(observation.get("boundedRangePerformed"), "range"):
        failures.add("bounded-range")
    if _flag(observation.get("authenticationRequired"), "authentication"):
        failures.add("authentication-required")
    release_status = _integer(observation.get("releaseStatus"), "status")
    asset_status = _integer(observation.get("assetStatus"), "status")
    failures.update(_status_failures("release", release_status))
    failures.update(_status_failures("asset", asset_status))
    if "json" not in _text(observation.get("releaseResponseContentType"), "content").lower():
        failures.add("non-json")
    if "json" not in _text(observation.get("assetResponseContentType"), "content").lower():
        failures.add("non-json")
    if _flag(observation.get("redirectObserved"), "redirect"):
        failures.add("redirect")
    asset = _asset(observation.get("asset"))
    if _signed_url(asset["apiUrl"]) or _signed_url(asset["browserDownloadUrl"]):
        failures.add("signed-query")
    if _signed_url(_text(observation.get("requestUrl"), "url")):
        failures.add("signed-query")
    if _signed_url(_text(observation.get("releaseObjectUrl"), "url")):
        failures.add("signed-query")
    if _flag(observation.get("draft"), "draft"):
        failures.add("draft")
    if _flag(observation.get("prerelease"), "prerelease"):
        failures.add("prerelease")
    inventory = _inventory(observation.get("inventory"))
    name_count = _name_count(inventory)
    id_count = _id_count(inventory)
    if name_count == 0 or id_count == 0:
        failures.add("missing-asset")
    if name_count > 1 or id_count > 1:
        failures.add("duplicate-asset")
    if asset["state"] != "uploaded":
        failures.add("asset-state")
    digest = asset.get("digest")
    if digest is None or digest == "":
        failures.add("digest-absent")
    elif digest != PIN_DIGEST:
        failures.add("identity-digest")
    if _integer(observation.get("releaseId"), "release-id") != PIN_RELEASE_ID:
        failures.add("identity-release-id")
    if _text(observation.get("tagName"), "tag") != TAG:
        failures.add("identity-tag")
    if asset["id"] != PIN_ASSET_ID:
        failures.add("identity-asset-id")
    if asset["name"] != PIN_ARCHIVE:
        failures.add("identity-asset-name")
    if asset["size"] != PIN_BYTES:
        failures.add("identity-size")
    if asset["contentType"] != ASSET_CONTENT_TYPE:
        failures.add("identity-content-type")
    if not _urls_match(observation, asset):
        failures.add("identity-url")
    failures.update(_tag_commit_failures(observation))
    return failures


def _status_failures(kind: str, status: int) -> set[str]:
    if status == 200:
        return set()
    if status == 404:
        return {f"{kind}-not-found"}
    if status == 401:
        return {"authentication-required"}
    return {"unresolved-status"}


def _tag_commit_failures(observation: Mapping[str, Any]) -> set[str]:
    target = _text(observation.get("targetCommitish"), "target")
    commit = observation.get("tagCommitSha")
    if commit is not None and not isinstance(commit, str):
        raise ConfirmationError("tag-commit")
    observed: list[str] = []
    if isinstance(commit, str):
        observed.append(commit)
    if _is_sha(target):
        observed.append(target)
    if any(item != PIN_COMMIT for item in observed):
        return {"tag-commit-diverged"}
    if PIN_COMMIT in observed:
        return set()
    return {"tag-commit-unresolved"}


def _resolved_tag_target(observation: Mapping[str, Any]) -> str:
    target = _text(observation.get("targetCommitish"), "target")
    commit = observation.get("tagCommitSha")
    if isinstance(commit, str) and _is_sha(commit):
        return commit
    if _is_sha(target):
        return target
    return "unresolved"


def _urls_match(observation: Mapping[str, Any], asset: Mapping[str, Any]) -> bool:
    request = _text(observation.get("requestUrl"), "url")
    object_url = _text(observation.get("releaseObjectUrl"), "url")
    html_url = _text(observation.get("releaseHtmlUrl"), "url")
    return (
        request == RELEASE_API_URL
        and object_url == RELEASE_OBJECT_URL
        and html_url == RELEASE_HTML_URL
        and asset["apiUrl"] == ASSET_API_URL
        and asset["browserDownloadUrl"] == BROWSER_URL
        and _clean_https(
            request, "api.github.com", f"/repos/{OWNER}/{REPOSITORY}/releases/tags/{TAG}"
        )
        and _clean_https(
            object_url,
            "api.github.com",
            f"/repos/{OWNER}/{REPOSITORY}/releases/{PIN_RELEASE_ID}",
        )
        and _clean_https(html_url, "github.com", f"/{OWNER}/{REPOSITORY}/releases/tag/{TAG}")
        and _clean_https(
            str(asset["apiUrl"]),
            "api.github.com",
            f"/repos/{OWNER}/{REPOSITORY}/releases/assets/{PIN_ASSET_ID}",
        )
        and _clean_https(
            str(asset["browserDownloadUrl"]),
            "github.com",
            f"/{OWNER}/{REPOSITORY}/releases/download/{TAG}/{PIN_ARCHIVE}",
        )
    )


def _clean_https(url: str, host: str, path: str) -> bool:
    parts = urlsplit(url)
    return (
        parts.scheme == "https"
        and parts.hostname == host
        and parts.path == path
        and not parts.username
        and not parts.password
        and parts.port in (None, 443)
        and not parts.query
        and not parts.fragment
    )


def _signed_url(url: str) -> bool:
    return any(marker in url for marker in _SIGNED)


def _selected_asset(observation: Mapping[str, Any]) -> dict[str, Any]:
    asset = _asset(observation.get("asset"))
    return {
        "apiUrl": asset["apiUrl"],
        "architecture": architecture_from_name(str(asset["name"])),
        "browserDownloadUrl": asset["browserDownloadUrl"],
        "contentType": asset["contentType"],
        "createdAt": asset["createdAt"],
        "digest": asset["digest"],
        "id": asset["id"],
        "name": asset["name"],
        "nodeId": asset["nodeId"],
        "size": asset["size"],
        "state": asset["state"],
        "updatedAt": asset["updatedAt"],
    }


def _release_identity(observation: Mapping[str, Any]) -> dict[str, Any]:
    commit = observation.get("tagCommitSha")
    return {
        "createdAt": "2026-10-23T12:10:25Z",
        "draft": _flag(observation.get("draft"), "draft"),
        "htmlUrl": _text(observation.get("releaseHtmlUrl"), "url"),
        "id": _integer(observation.get("releaseId"), "release-id"),
        "immutable": _flag(observation.get("immutable"), "immutable"),
        "name": "ONNX Runtime v1.31.1",
        "nodeId": RELEASE_NODE_ID,
        "objectUrl": _text(observation.get("releaseObjectUrl"), "url"),
        "prerelease": _flag(observation.get("prerelease"), "prerelease"),
        "publishedAt": "2026-10-26T19:29:51Z",
        "tagCommitPresent": isinstance(commit, str),
        "tagCommitSha": commit if isinstance(commit, str) else None,
        "tagName": _text(observation.get("tagName"), "tag"),
        "targetCommitish": _text(observation.get("targetCommitish"), "target"),
        "targetCommitishIsCommitSha": _is_sha(_text(observation.get("targetCommitish"), "target")),
        "updatedAt": "2026-10-26T19:29:51Z",
    }


def _response(kind: str, size: int, digest: str, url: str) -> dict[str, Any]:
    return {
        "bytes": size,
        "contentType": JSON_CONTENT_TYPE,
        "finalUrl": url,
        "kind": kind,
        "redirectObserved": False,
        "selectedApiVersion": API_VERSION,
        "sha256": digest,
        "status": 200,
    }


def _name_count(inventory: list[dict[str, Any]]) -> int:
    return sum(1 for row in inventory if row["name"] == PIN_ARCHIVE)


def _id_count(inventory: list[dict[str, Any]]) -> int:
    return sum(1 for row in inventory if row["id"] == PIN_ASSET_ID)


def _inventory(value: object) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise ConfirmationError("inventory")
    rows: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, Mapping):
            raise ConfirmationError("inventory")
        rows.append(
            {
                "id": _integer(item.get("id"), "inventory"),
                "name": _text(item.get("name"), "inventory"),
            }
        )
    return sorted(rows, key=lambda row: (row["id"], row["name"]))


def _asset(value: object) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ConfirmationError("asset")
    return {
        "apiUrl": _text(value.get("apiUrl"), "asset"),
        "browserDownloadUrl": _text(value.get("browserDownloadUrl"), "asset"),
        "contentType": _text(value.get("contentType"), "asset"),
        "createdAt": _text(value.get("createdAt"), "asset"),
        "digest": value.get("digest"),
        "id": _integer(value.get("id"), "asset"),
        "name": _text(value.get("name"), "asset"),
        "nodeId": _text(value.get("nodeId"), "asset"),
        "size": _integer(value.get("size"), "asset"),
        "state": _text(value.get("state"), "asset"),
        "updatedAt": _text(value.get("updatedAt"), "asset"),
    }


def _is_sha(value: str) -> bool:
    return _SHA.fullmatch(value) is not None


def _text(value: object, code: str) -> str:
    if not isinstance(value, str):
        raise ConfirmationError(code)
    return value


def _integer(value: object, code: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfirmationError(code)
    return value


def _flag(value: object, code: str) -> bool:
    if not isinstance(value, bool):
        raise ConfirmationError(code)
    return value


def _load(
    relative: Path,
    schema_name: str,
    builder: Any,
    root: Path | None,
) -> dict[str, Any]:
    base = repo_root() if root is None else root
    loaded = json.loads((base / relative).read_text(encoding="utf-8"))
    expected = builder()
    if not isinstance(loaded, dict) or loaded != expected:
        raise ConfirmationError("record-drift")
    try:
        validate(schema_name, loaded)
    except SchemaValidationError as exc:
        raise ConfirmationError("schema") from exc
    return loaded


def _require_frozen(document: Mapping[str, Any]) -> None:
    for key, value in frozen_authority().items():
        if document.get(key) != value:
            raise ConfirmationError("frozen-authority")
    if document.get("graphLoaded") is not False or document.get("runInvoked") is not False:
        raise ConfirmationError("frozen-authority")
    if document.get("modelSessionCreated") is not False:
        raise ConfirmationError("frozen-authority")
    if document.get("binaryBodyBytesAccepted") != 0:
        raise ConfirmationError("frozen-authority")


def _reject_sensitive(document: Mapping[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in _SENSITIVE):
        raise ConfirmationError("sensitive")
