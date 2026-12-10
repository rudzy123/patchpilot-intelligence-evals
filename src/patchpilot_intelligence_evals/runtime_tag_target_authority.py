"""Track 12K ONNX Runtime v1.31.1 tag-target authority.

Validators read sealed records. They do not contact a network, transfer a
payload, create a root, issue an attempt, load a graph, create a session, or
call Run. The sealed observation is the 2026-12-10 JSON metadata retrieval.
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
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    historical_baseline as track12j_historical_baseline,
)
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    load_authority as load_track12j_authority,
)
from patchpilot_intelligence_evals.restored_runtime_source_authority import (
    load_metadata as load_track12j_metadata,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    CLOSURE_DIGEST,
    LIBRARY_NAME,
    LIBRARY_SHA256,
    PROVIDER,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_ARCHIVE,
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
)
from patchpilot_intelligence_evals.track12j_implementation_review import (
    load_track12j_implementation_review,
)

API_VERSION = "2026-03-10"
ACCEPT = "application/vnd.github+json"
BINARY_ACCEPT = "application/octet-stream"
OWNER = "microsoft"
REPOSITORY = "onnxruntime"
TAG = "v1.31.1"
REQUIRED_REF = "refs/tags/v1.31.1"
SESSION_ID = "intelligence-track-12k"
REVIEW_STATUS = "pending-principal-architect-review"
EVIDENCE_SCHEMA = "git-tag-target-evidence"
AUTHORITY_SCHEMA = "sealed-runtime-source-authority"
AUTHORITY_VERSION = "sealed-runtime-source-authority-1.0.0"
DISPOSITION = "runtime-source-authority-sealed"
VERDICT = "RUNTIME SOURCE AUTHORITY SEALED"
DECIDING_GATE = "all-identities-agree"
MAX_TAG_DEPTH = 3
TREE_SHA = "09cbb8c89aa69e1c8dfbcc1779e36335f9b679fc"
PARENT_SHA = "402979ac1bef89dcd55add41eaa7277c407599eb"
MESSAGE_SHA256 = "6d8c4e5c38e00eaf2b06e09d4bd8df5f41f8e49454db565c18cffb93882c9a39"
MESSAGE_BYTES = 1499
REF_NODE_ID = "MDM6UmVmMTU2OTM5NjcyOnJlZnMvdGFncy92MS4zMS4x"
COMMIT_NODE_ID = "C_kwDOCVq1mNoAKDZhZjFhOTMyZTIyODZkNWM1ODE2NjA4NWQyNGM2ODc4MzAzM2VkZWU"
RELEASE_NODE_ID = "RE_kwDOCVq1mM4ZT-p7"
ASSET_NODE_ID = "RA_kwDOCVq1mM4oe-P_"
ASSET_CONTENT_TYPE = "application/x-compressed"
JSON_CONTENT_TYPE = "application/json; charset=utf-8"
MEDIA_TYPE = "github.v3; format=json"
REF_RESPONSE_BYTES = 353
COMMIT_RESPONSE_BYTES = 5190
RELEASE_RESPONSE_BYTES = 18112
ASSET_RESPONSE_BYTES = 1507
REF_RESPONSE_SHA256 = "30dc3a2935a870df8635b628a7cbdf3f9f06a49b14ebb33c7d701545985a2d87"
COMMIT_RESPONSE_SHA256 = "a15bac11b39bd2dfc49bd08f7820898e7da9fd10380aa68b3541a1419fab1a6f"
RELEASE_RESPONSE_SHA256 = "55b41aa27a654d80eefe1695e2c5fe2146bed41949601e9e1f42b9c82af1fd74"
ASSET_RESPONSE_SHA256 = "8eb05adcaabec56e90351293d4f7761c2b8d86b86c02c5ba23688ddfdb3cb6f7"
TRACK12J_METADATA_DIGEST = "8e3c6dcdc9cdbd62d21df640ed6ced2b9e8aff933af2f53ffb0ffbaf2e101931"
TRACK12J_SOURCE_AUTHORITY_DIGEST = (
    "7b610f09a3cdcf23deb5ab36487865c2e13c3458ecd98e317216c25884a477c5"
)
TRACK12J_REVIEW_DIGEST = "5bba2ed85d68b9d01c529ba3ecd20edc9e6d7c68c79dee57084c615f52eb18fa"
TRACK12G_CHECKPOINT = "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
REF_DOC = "https://docs.github.com/en/rest/git/refs#get-a-reference"
TAG_DOC = "https://docs.github.com/en/rest/git/tags#get-a-tag"
COMMIT_DOC = "https://docs.github.com/en/rest/git/commits#get-a-commit-object"
RELEASE_DOC = "https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name"
ASSET_DOC = "https://docs.github.com/en/rest/releases/assets#get-a-release-asset"
API_DOC = "https://docs.github.com/en/rest/about-the-rest-api/api-versions"
API_ROOT = f"https://api.github.com/repos/{OWNER}/{REPOSITORY}"
REF_REQUEST_URL = f"{API_ROOT}/git/ref/tags/{TAG}"
REF_RESPONSE_URL = f"{API_ROOT}/git/refs/tags/{TAG}"
COMMIT_URL = f"{API_ROOT}/git/commits/{PIN_COMMIT}"
COMMIT_HTML_URL = f"https://github.com/{OWNER}/{REPOSITORY}/commit/{PIN_COMMIT}"
TREE_URL = f"{API_ROOT}/git/trees/{TREE_SHA}"
PARENT_URL = f"{API_ROOT}/git/commits/{PARENT_SHA}"
PARENT_HTML_URL = f"https://github.com/{OWNER}/{REPOSITORY}/commit/{PARENT_SHA}"
RELEASE_API_URL = f"{API_ROOT}/releases/tags/{TAG}"
RELEASE_OBJECT_URL = f"{API_ROOT}/releases/{PIN_RELEASE_ID}"
RELEASE_HTML_URL = f"https://github.com/{OWNER}/{REPOSITORY}/releases/tag/{TAG}"
ASSET_API_URL = f"{API_ROOT}/releases/assets/{PIN_ASSET_ID}"
BROWSER_URL = f"https://github.com/{OWNER}/{REPOSITORY}/releases/download/{TAG}/{PIN_ARCHIVE}"
_EVIDENCE_RECORD = Path("candidates/authorization/onnxruntime-v1311-tag-target-evidence.json")
_AUTHORITY_RECORD = Path("candidates/authorization/onnxruntime-v1311-sealed-source-authority.json")
_SHA = re.compile(r"^[0-9a-f]{40}$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_SIGNED = ("?", "Signature=", "token=", "X-Amz")
_SENSITIVE = ("AKIA", "ghp_", "/home/", "?", "X-Amz", "Signature=")
_CLASSES = ("git-ref", "git-tag", "git-commit", "release-by-tag", "exact-asset")
REVALIDATION_FIELDS: tuple[str, ...] = (
    "assetId",
    "assetName",
    "commitSha",
    "draft",
    "objectSha",
    "objectType",
    "officialDigest",
    "parentShas",
    "prerelease",
    "ref",
    "releaseId",
    "size",
    "state",
    "tagObjectCount",
    "targetCommitish",
    "targetCommitishIsTagAuthority",
    "treeSha",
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
    "redirect",
    "signed-query",
    "non-json",
    "ambiguous-response",
    "ref-not-found",
    "release-not-found",
    "asset-not-found",
    "commit-not-found",
    "unresolved-status",
    "unexpected-ref",
    "unexpected-object-url",
    "unexpected-retrieval-order",
    "branch-substituted",
    "digest-absent",
    "unexpected-tag-request",
    "unexpected-tag-url",
    "unexpected-tag-name",
    "missing-tag-object",
    "tag-cycle",
    "tag-depth-exceeded",
    "unsupported-object-type",
    "commit-diverged",
    "commit-endpoint-mismatch",
    "draft",
    "prerelease",
    "missing-asset",
    "duplicate-asset",
    "asset-state",
    "identity-release-id",
    "identity-tag",
    "identity-target-commitish",
    "identity-immutable",
    "identity-asset-id",
    "identity-asset-name",
    "identity-size",
    "identity-digest",
    "identity-url",
    "identity-content-type",
    "identity-node",
    "asset-endpoint-conflict",
)
_DISPOSITION: dict[str, str] = {
    "ambiguous-response": "blocked-by-unresolved-authority",
    "asset-endpoint-conflict": "release-asset-identity-diverged",
    "asset-not-found": "blocked-by-unresolved-authority",
    "asset-state": "release-asset-identity-diverged",
    "authentication-required": "blocked-by-unresolved-authority",
    "binary-body": "blocked-by-unresolved-authority",
    "bounded-range": "blocked-by-unresolved-authority",
    "branch-substituted": "blocked-by-unresolved-authority",
    "commit-diverged": "tag-target-diverged",
    "commit-endpoint-mismatch": "tag-target-diverged",
    "commit-not-found": "blocked-by-unresolved-authority",
    "digest-absent": "blocked-by-unresolved-authority",
    "draft": "release-asset-identity-diverged",
    "duplicate-asset": "release-asset-identity-diverged",
    "identity-asset-id": "release-asset-identity-diverged",
    "identity-asset-name": "release-asset-identity-diverged",
    "identity-content-type": "release-asset-identity-diverged",
    "identity-digest": "release-asset-identity-diverged",
    "identity-node": "release-asset-identity-diverged",
    "identity-release-id": "release-asset-identity-diverged",
    "identity-size": "release-asset-identity-diverged",
    "identity-immutable": "release-asset-identity-diverged",
    "identity-tag": "release-asset-identity-diverged",
    "identity-target-commitish": "release-asset-identity-diverged",
    "identity-url": "release-asset-identity-diverged",
    "missing-asset": "release-asset-identity-diverged",
    "missing-tag-object": "tag-object-chain-invalid",
    "non-json": "blocked-by-unresolved-authority",
    "octet-stream-sent": "blocked-by-unresolved-authority",
    "prerelease": "release-asset-identity-diverged",
    "redirect": "blocked-by-unresolved-authority",
    "signed-query": "blocked-by-unresolved-authority",
    "ref-not-found": "blocked-by-unresolved-authority",
    "release-not-found": "blocked-by-unresolved-authority",
    "tag-cycle": "tag-object-chain-invalid",
    "tag-depth-exceeded": "tag-object-chain-invalid",
    "unexpected-object-url": "blocked-by-unresolved-authority",
    "unexpected-ref": "blocked-by-unresolved-authority",
    "unexpected-retrieval-order": "blocked-by-unresolved-authority",
    "unexpected-tag-name": "tag-object-chain-invalid",
    "unexpected-tag-request": "tag-object-chain-invalid",
    "unexpected-tag-url": "tag-object-chain-invalid",
    "unresolved-status": "blocked-by-unresolved-authority",
    "unsupported-object-type": "tag-object-chain-invalid",
}
_VERDICTS: dict[str, str] = {
    "blocked-by-unresolved-authority": "BLOCKED BY UNRESOLVED AUTHORITY",
    "release-asset-identity-diverged": "RELEASE ASSET IDENTITY DIVERGED",
    "runtime-source-authority-sealed": "RUNTIME SOURCE AUTHORITY SEALED",
    "tag-object-chain-invalid": "TAG OBJECT CHAIN INVALID",
    "tag-target-diverged": "TAG TARGET DIVERGED",
}
_DIGEST_EXCLUSIONS: tuple[str, ...] = (
    "commitMessageText",
    "downloadCount",
    "hostIdentity",
    "localPaths",
    "operatorIdentity",
    "rateLimitFields",
    "releaseBodyText",
    "retrievalTimestamps",
    "transientHeaders",
    "verificationPayload",
    "verificationSignature",
)
VALIDATION = (
    "git-tag-target-evidence-validation",
    "sealed-runtime-source-authority-validation",
)


class TagTargetError(ValueError):
    """A tag-target authority check failed closed. The message is a code."""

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
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "empiricalScreenPassed": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "runtimeQualificationAuthorized": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def object_url(kind: str, sha: str) -> str:
    """Return the official URL for one commit or tag object."""
    if kind == "commit":
        return f"{API_ROOT}/git/commits/{sha}"
    if kind == "tag":
        return f"{API_ROOT}/git/tags/{sha}"
    raise TagTargetError("object-url")


def live_observation() -> dict[str, Any]:
    """Return the official JSON observation. This does not contact a network."""
    return {
        "acceptHeader": ACCEPT,
        "ambiguous": False,
        "apiVersion": API_VERSION,
        "asset": _live_asset(),
        "authenticationRequired": False,
        "binaryBodyBytesAccepted": 0,
        "boundedRangePerformed": False,
        "branchLookupUsedAsAuthority": False,
        "commit": _live_commit(),
        "gitRef": _live_ref(),
        "inventory": [{"id": asset_id, "name": name} for asset_id, name in _INVENTORY],
        "octetStreamAcceptSent": False,
        "redirectObserved": False,
        "release": _live_release(),
        "releaseAsset": _live_release_asset(),
        "retrievalOrder": ["git-ref", "git-commit", "release-by-tag", "exact-asset"],
        "tagObjects": [],
    }


def peel_chain(observation: Mapping[str, Any]) -> dict[str, Any]:
    """Peel a tag ref with a depth limit of 3 and a visited-SHA set."""
    ref = _ref(observation.get("gitRef"))
    tags = _tag_objects(observation.get("tagObjects"))
    visited: list[str] = []
    objects: list[dict[str, Any]] = []
    failure: str | None = None
    cycle = False
    depth_breached = False
    current_type = ref["objectType"]
    current_sha = ref["objectSha"]
    current_url = ref["objectUrl"]
    if current_type == "commit":
        if tags:
            failure = "unexpected-tag-request"
        return _chain_result(
            classification="lightweight",
            objects=[],
            visited=visited,
            terminal_type="commit",
            terminal_sha=current_sha,
            failure=failure,
            cycle=False,
            depth_breached=False,
        )
    if current_type != "tag":
        return _chain_result(
            classification="unsupported",
            objects=[],
            visited=visited,
            terminal_type=current_type,
            terminal_sha=current_sha,
            failure="unsupported-object-type",
            cycle=False,
            depth_breached=False,
        )
    while current_type == "tag":
        if len(objects) >= MAX_TAG_DEPTH:
            failure = "tag-depth-exceeded"
            depth_breached = True
            break
        if current_sha in visited:
            failure = "tag-cycle"
            cycle = True
            break
        expected = object_url("tag", current_sha)
        if current_url != expected:
            failure = "unexpected-tag-url"
            break
        matches = [item for item in tags if item["sha"] == current_sha]
        if len(matches) != 1:
            failure = "missing-tag-object"
            break
        tag = matches[0]
        if tag["tag"] != TAG:
            failure = "unexpected-tag-name"
            break
        visited.append(current_sha)
        objects.append(tag)
        current_type = tag["objectType"]
        current_sha = tag["objectSha"]
        current_url = tag["objectUrl"]
        if current_type == "commit":
            break
        if current_type != "tag":
            failure = "unsupported-object-type"
            break
    if failure is None and len(tags) != len(objects):
        failure = "unexpected-tag-request"
    classification = "annotated" if failure is None else "unsupported"
    return _chain_result(
        classification=classification,
        objects=objects,
        visited=visited,
        terminal_type=current_type,
        terminal_sha=current_sha,
        failure=failure,
        cycle=cycle,
        depth_breached=depth_breached,
    )


def classify(observation: Mapping[str, Any]) -> dict[str, Any]:
    """Return one fail-closed disposition for an observation."""
    if set(_PRIORITY) != set(_DISPOSITION):
        raise TagTargetError("priority")
    failures = _failures(observation)
    unknown = failures.difference(_PRIORITY)
    if unknown:
        raise TagTargetError("failure")
    code = next((item for item in _PRIORITY if item in failures), None)
    if code is None:
        disposition = DISPOSITION
        blocking = "none"
        gate = DECIDING_GATE
        version = AUTHORITY_VERSION
    else:
        disposition = _DISPOSITION[code]
        blocking = code
        gate = code
        version = "not-issued"
    sealed = disposition == DISPOSITION
    return {
        "authorityVersion": version,
        "binaryBodyBytesAccepted": 0,
        "blockingCode": blocking,
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "decidingGate": gate,
        "disposition": disposition,
        "runtimeSourceAuthoritySealed": sealed,
        "transferAuthorized": False,
        "verdict": _VERDICTS[disposition],
    }


def revalidation_requirements() -> dict[str, Any]:
    """Return the identities a future checkpoint must match before body byte one."""
    return {
        "assetId": PIN_ASSET_ID,
        "assetName": PIN_ARCHIVE,
        "commitSha": PIN_COMMIT,
        "draft": False,
        "objectSha": PIN_COMMIT,
        "objectType": "commit",
        "officialDigest": PIN_DIGEST,
        "parentShas": [PARENT_SHA],
        "prerelease": False,
        "ref": REQUIRED_REF,
        "releaseId": PIN_RELEASE_ID,
        "size": PIN_BYTES,
        "state": "uploaded",
        "tagObjectCount": 0,
        "targetCommitish": "rel-1.31.1",
        "targetCommitishIsTagAuthority": False,
        "treeSha": TREE_SHA,
        "uniqueness": 1,
    }


def observed_revalidation(observation: Mapping[str, Any]) -> dict[str, Any]:
    """Project one observation onto the future-checkpoint fields."""
    ref = _ref(observation.get("gitRef"))
    release = _release(observation.get("release"))
    asset = _asset(observation.get("asset"))
    commit = _commit(observation.get("commit"))
    chain = peel_chain(observation)
    digest = asset.get("digest")
    return {
        "assetId": asset["id"],
        "assetName": asset["name"],
        "commitSha": chain["terminalSha"] if chain["terminalType"] == "commit" else None,
        "draft": release["draft"],
        "objectSha": ref["objectSha"],
        "objectType": ref["objectType"],
        "officialDigest": digest if isinstance(digest, str) else None,
        "parentShas": [item["sha"] for item in commit["parents"]],
        "prerelease": release["prerelease"],
        "ref": ref["ref"],
        "releaseId": release["id"],
        "size": asset["size"],
        "state": asset["state"],
        "tagObjectCount": len(chain["objects"]),
        "targetCommitish": release["targetCommitish"],
        "targetCommitishIsTagAuthority": False,
        "treeSha": commit["treeSha"],
        "uniqueness": _name_count(_inventory(observation.get("inventory"))),
    }


def revalidation_comparison(observation: Mapping[str, Any]) -> dict[str, str]:
    """Compare one observation with the sealed checkpoint requirements."""
    observed = observed_revalidation(observation)
    required = revalidation_requirements()
    comparison: dict[str, str] = {}
    for key in REVALIDATION_FIELDS:
        actual = observed[key]
        if actual == required[key]:
            comparison[key] = "match"
        elif actual is None or actual == "":
            comparison[key] = "absent"
        else:
            comparison[key] = "diverged"
    return comparison


def revalidation_matches(observation: Mapping[str, Any]) -> bool:
    """Return whether every checkpoint field matches the sealed requirement."""
    return set(revalidation_comparison(observation).values()) == {"match"}


def future_preflight_may_accept_body_byte_one(*, authority_sealed: bool, matches: bool) -> bool:
    """A later checkpoint may accept a body only after a seal and a fresh full match."""
    return authority_sealed and matches


def session_body_bytes_accepted() -> int:
    """Track 12K accepts no runtime or candidate body bytes."""
    return 0


@cache
def historical_baseline() -> dict[str, Any]:
    """Recompute Tracks 12G through 12J and refuse historical drift."""
    prior = track12j_historical_baseline()
    metadata = load_track12j_metadata()
    authority = load_track12j_authority()
    review = load_track12j_implementation_review()
    if prior["checkpointDigest"] != TRACK12G_CHECKPOINT:
        raise TagTargetError("checkpoint")
    if prior["checkpointApprovable"] is not False or prior["checkpointReusable"] is not False:
        raise TagTargetError("checkpoint")
    if prior["track12hVerdict"] != "RUNTIME ASSET OFFICIALLY UNAVAILABLE":
        raise TagTargetError("track12h")
    if prior["track12hRuntimeSourceAuthoritySealed"] is not False:
        raise TagTargetError("track12h")
    if prior["decision"] != "wait-for-exact-runtime-restoration":
        raise TagTargetError("track12i")
    if prior["restorationObserved"] is not True or prior["furtherWaitingRequired"] is not False:
        raise TagTargetError("track12i")
    if metadata["metadataDigest"] != TRACK12J_METADATA_DIGEST:
        raise TagTargetError("track12j")
    if authority["sourceAuthorityDigest"] != TRACK12J_SOURCE_AUTHORITY_DIGEST:
        raise TagTargetError("track12j")
    if authority["runtimeSourceAuthoritySealed"] is not False:
        raise TagTargetError("track12j")
    if authority["verdict"] != "BLOCKED BY UNRESOLVED AUTHORITY":
        raise TagTargetError("track12j")
    if authority["blockingCode"] != "tag-commit-unresolved":
        raise TagTargetError("track12j")
    if authority["disposition"] != "blocked-by-unresolved-authority":
        raise TagTargetError("track12j")
    if review["reviewDigest"] != TRACK12J_REVIEW_DIGEST:
        raise TagTargetError("track12j")
    if review_digest(dict(review)) != review["reviewDigest"]:
        raise TagTargetError("track12j")
    return {
        "checkpointApprovable": False,
        "checkpointDigest": prior["checkpointDigest"],
        "checkpointReusable": False,
        "furtherWaitingRequired": False,
        "restorationObserved": True,
        "track12hReviewDigest": prior["track12hReviewDigest"],
        "track12hRuntimeSourceAuthoritySealed": False,
        "track12hSourceAuthorityDigest": prior["track12hSourceAuthorityDigest"],
        "track12hVerdict": prior["track12hVerdict"],
        "track12iDecision": prior["decision"],
        "track12iReviewDigest": prior["track12iReviewDigest"],
        "track12jBlockingCode": authority["blockingCode"],
        "track12jDisposition": authority["disposition"],
        "track12jMetadataDigest": metadata["metadataDigest"],
        "track12jRecordsModified": False,
        "track12jReviewDigest": review["reviewDigest"],
        "track12jRuntimeSourceAuthoritySealed": False,
        "track12jSourceAuthorityDigest": authority["sourceAuthorityDigest"],
        "track12jVerdict": authority["verdict"],
    }


def evidence_document() -> dict[str, Any]:
    """Return the sealed tag-target evidence without reading its schema file."""
    observation = live_observation()
    result = classify(observation)
    if result["disposition"] != DISPOSITION or result["runtimeSourceAuthoritySealed"] is not True:
        raise TagTargetError("observation")
    chain = peel_chain(observation)
    if chain["failure"] is not None or chain["classification"] != "lightweight":
        raise TagTargetError("chain")
    ref = _reference_identity(observation)
    commit = _commit_identity(observation)
    release = _release_identity(observation)
    asset = _asset_identity(observation)
    selected = [asset]
    tag_chain = _tag_chain_body(chain)
    document: dict[str, Any] = {
        "acceptHeader": ACCEPT,
        "apiVersion": API_VERSION,
        "asset": asset,
        "assetCount": len(_inventory(observation.get("inventory"))),
        "assetInventory": _inventory(observation.get("inventory")),
        "assetMetadataDigest": sha256_text(canonical_dumps(asset)),
        "assetResponse": _response(
            "asset", ASSET_RESPONSE_BYTES, ASSET_RESPONSE_SHA256, ASSET_API_URL
        ),
        "assetUploader": {"id": 247253654, "login": "eserscor", "type": "User"},
        "authenticationUsed": False,
        "binaryBodyBytesAccepted": 0,
        "boundLibrary": {
            "dependencyClosure": CLOSURE_DIGEST,
            "library": LIBRARY_NAME,
            "librarySha256": LIBRARY_SHA256,
            "provider": PROVIDER,
            "reconfirmedByTagMetadata": False,
        },
        "boundedRangePerformed": False,
        "candidatePayloadBytesAccepted": 0,
        "classification": "lightweight",
        "commit": commit,
        "commitMetadataDigest": sha256_text(canonical_dumps(commit)),
        "commitResponse": _response(
            "commit", COMMIT_RESPONSE_BYTES, COMMIT_RESPONSE_SHA256, COMMIT_URL
        ),
        "exactCpuIdCount": _id_count(_inventory(observation.get("inventory"))),
        "exactCpuNameCount": _name_count(_inventory(observation.get("inventory"))),
        "gitRef": ref,
        "gitReferenceDigest": sha256_text(canonical_dumps(ref)),
        "mediaType": MEDIA_TYPE,
        "octetStreamAcceptSent": False,
        "officialSchema": {
            "apiVersionDocumentationUrl": API_DOC,
            "assetDocumentationUrl": ASSET_DOC,
            "binaryAccept": BINARY_ACCEPT,
            "commitDocumentationUrl": COMMIT_DOC,
            "jsonAccept": ACCEPT,
            "refDocumentationUrl": REF_DOC,
            "referenceObjectType": "string",
            "releaseDocumentationUrl": RELEASE_DOC,
            "releaseTargetCommitish": "commitish",
            "tagDocumentationUrl": TAG_DOC,
            "tagObjectType": "string",
        },
        "owner": OWNER,
        "recordKind": "git-tag-target-evidence",
        "release": release,
        "releaseAuthor": {"id": 247253654, "login": "eserscor", "type": "User"},
        "releaseMetadataDigest": sha256_text(canonical_dumps(release)),
        "releaseResponse": _response(
            "release", RELEASE_RESPONSE_BYTES, RELEASE_RESPONSE_SHA256, RELEASE_API_URL
        ),
        "repository": REPOSITORY,
        "retrievalOrder": list(_CLASSES_FOR_LIVE),
        "reviewStatus": REVIEW_STATUS,
        "schemaVersion": "1.0.0",
        "selectedApiVersion": API_VERSION,
        "selectedAssetList": selected,
        "selectedAssetListDigest": sha256_text(canonical_dumps(selected)),
        "sessionId": SESSION_ID,
        "tagChain": tag_chain,
        "tagChainDigest": sha256_text(canonical_dumps(tag_chain)),
    }
    document["evidenceSet"] = evidence_set_body(document)
    document["evidenceSetDigest"] = sha256_text(canonical_dumps(document["evidenceSet"]))
    _reject_sensitive(document)
    document["evidenceDigest"] = sha256_text(
        canonical_dumps({key: value for key, value in document.items() if key != "evidenceDigest"})
    )
    _reject_sensitive(document)
    return document


def evidence_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed tag-target evidence."""
    return closed_const_schema(
        EVIDENCE_SCHEMA,
        "ONNX Runtime v1.31.1 tag-target evidence",
        evidence_document(),
    )


def seal_evidence() -> dict[str, Any]:
    """Validate the sealed tag-target evidence against its closed schema."""
    document = evidence_document()
    validate(EVIDENCE_SCHEMA, document)
    return document


def route_policy_body() -> dict[str, Any]:
    """Return the metadata route policy before its digest is added."""
    return {
        "arbitrarySuffixTrust": False,
        "authenticationUsed": False,
        "binaryRouteObserved": False,
        "boundedRangePerformed": False,
        "branchHeadAuthority": False,
        "credentials": False,
        "endpoints": [
            _endpoint("git-ref", f"/repos/{OWNER}/{REPOSITORY}/git/ref/tags/{TAG}", 200, True),
            _endpoint("git-tag", f"/repos/{OWNER}/{REPOSITORY}/git/tags/{{tag_sha}}", None, False),
            _endpoint(
                "git-commit",
                f"/repos/{OWNER}/{REPOSITORY}/git/commits/{PIN_COMMIT}",
                200,
                True,
            ),
            _endpoint(
                "release-by-tag",
                f"/repos/{OWNER}/{REPOSITORY}/releases/tags/{TAG}",
                200,
                True,
            ),
            _endpoint(
                "exact-asset",
                f"/repos/{OWNER}/{REPOSITORY}/releases/assets/{PIN_ASSET_ID}",
                200,
                True,
            ),
        ],
        "octetStreamAcceptSent": False,
        "recordKind": "tag-target-route-policy",
        "schemaVersion": "1.0.0",
        "signedQueryPersisted": False,
    }


def revalidation_contract_body() -> dict[str, Any]:
    """Return the non-immutable checkpoint contract before its digest is added."""
    observation = live_observation()
    return {
        "bodyByteOneAuthorized": False,
        "driftStopsBeforeBodyByteOne": True,
        "fieldComparison": revalidation_comparison(observation),
        "fields": list(REVALIDATION_FIELDS),
        "matches": revalidation_matches(observation),
        "recordKind": "sealed-runtime-revalidation-contract",
        "releaseImmutable": False,
        "required": revalidation_requirements(),
        "schemaVersion": "1.0.0",
    }


def evidence_set_body(evidence: Mapping[str, Any]) -> dict[str, Any]:
    """Return the canonical evidence-set binding. It excludes retrieval timestamps."""
    return {
        "apiVersion": API_VERSION,
        "assetMetadataDigest": evidence["assetMetadataDigest"],
        "assetResponseSha256": ASSET_RESPONSE_SHA256,
        "authenticationUsed": False,
        "binaryBodyBytesAccepted": 0,
        "commitMetadataDigest": evidence["commitMetadataDigest"],
        "commitResponseSha256": COMMIT_RESPONSE_SHA256,
        "endpointClasses": list(_CLASSES_FOR_LIVE),
        "gitReferenceDigest": evidence["gitReferenceDigest"],
        "gitReferenceResponseSha256": REF_RESPONSE_SHA256,
        "recordKind": "tag-target-evidence-set",
        "releaseMetadataDigest": evidence["releaseMetadataDigest"],
        "releaseResponseSha256": RELEASE_RESPONSE_SHA256,
        "retrievalOrder": list(_CLASSES_FOR_LIVE),
        "schemaVersion": "1.0.0",
        "selectedAssetListDigest": evidence["selectedAssetListDigest"],
        "tagChainDigest": evidence["tagChainDigest"],
        "tagObjectResponseSha256": [],
    }


def authority_document() -> dict[str, Any]:
    """Return the sealed source-authority record without reading its schema file."""
    evidence = evidence_document()
    route = route_policy_body()
    contract = revalidation_contract_body()
    result = classify(live_observation())
    if result["runtimeSourceAuthoritySealed"] is not True:
        raise TagTargetError("authority")
    if result["correctedAcquisitionPlanUpdateAuthorized"] is not False:
        raise TagTargetError("authority")
    route_digest = sha256_text(canonical_dumps(route))
    contract_digest = sha256_text(canonical_dumps(contract))
    document: dict[str, Any] = {
        "assetMetadataDigest": evidence["assetMetadataDigest"],
        "authorityVersion": AUTHORITY_VERSION,
        "binaryBodyBytesAccepted": 0,
        "blockingCode": "none",
        "boundedRangePerformed": False,
        "candidatePayloadBytesAccepted": 0,
        "commitMetadataDigest": evidence["commitMetadataDigest"],
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "decidingGate": DECIDING_GATE,
        "digestExclusions": list(_DIGEST_EXCLUSIONS),
        "disposition": DISPOSITION,
        "evidenceDigest": evidence["evidenceDigest"],
        "evidenceSet": evidence["evidenceSet"],
        "evidenceSetDigest": evidence["evidenceSetDigest"],
        "gitReferenceDigest": evidence["gitReferenceDigest"],
        "graphLoaded": False,
        "historicalBaseline": dict(historical_baseline()),
        "modelSessionCreated": False,
        "octetStreamAcceptSent": False,
        "planDigest": "not-issued",
        "recordKind": "sealed-runtime-source-authority",
        "releaseMetadataDigest": evidence["releaseMetadataDigest"],
        "revalidationContract": contract,
        "revalidationContractDigest": contract_digest,
        "reviewStatus": REVIEW_STATUS,
        "routePolicy": route,
        "routePolicyDigest": route_digest,
        "runInvoked": False,
        "runtimeSourceAuthoritySealed": True,
        "schemaVersion": "1.0.0",
        "selectedAssetListDigest": evidence["selectedAssetListDigest"],
        "sessionBodyBytesAccepted": session_body_bytes_accepted(),
        "sessionId": SESSION_ID,
        "tagChainDigest": evidence["tagChainDigest"],
        "transferAuthorized": False,
        "verdict": VERDICT,
    }
    document.update(frozen_authority())
    _reject_sensitive(document)
    if "retrievedAt" in json.dumps(document):
        raise TagTargetError("retrieval-timestamp")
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
        "Sealed ONNX Runtime v1.31.1 source authority",
        authority_document(),
    )


def seal_authority() -> dict[str, Any]:
    """Validate the sealed source authority against its closed schema."""
    document = authority_document()
    validate(AUTHORITY_SCHEMA, document)
    return document


def load_evidence(root: Path | None = None) -> dict[str, Any]:
    """Load the committed tag-target evidence and refuse drift."""
    document = _load(_EVIDENCE_RECORD, EVIDENCE_SCHEMA, evidence_document, root)
    if document["classification"] != "lightweight":
        raise TagTargetError("classification")
    if document["tagChain"]["terminalSha"] != PIN_COMMIT:
        raise TagTargetError("commit")
    if document["binaryBodyBytesAccepted"] != 0:
        raise TagTargetError("body")
    return document


def load_authority(root: Path | None = None) -> dict[str, Any]:
    """Load the committed source authority and require the evidence record."""
    document = _load(_AUTHORITY_RECORD, AUTHORITY_SCHEMA, authority_document, root)
    evidence = load_evidence(root)
    for key in (
        "assetMetadataDigest",
        "commitMetadataDigest",
        "evidenceDigest",
        "evidenceSetDigest",
        "gitReferenceDigest",
        "releaseMetadataDigest",
        "selectedAssetListDigest",
        "tagChainDigest",
    ):
        if document[key] != evidence[key]:
            raise TagTargetError("evidence-digest")
    if document["evidenceSet"] != evidence_set_body(evidence):
        raise TagTargetError("evidence-set")
    if document["routePolicyDigest"] != sha256_text(canonical_dumps(route_policy_body())):
        raise TagTargetError("route-digest")
    if document["revalidationContractDigest"] != sha256_text(
        canonical_dumps(revalidation_contract_body())
    ):
        raise TagTargetError("contract-digest")
    if document["runtimeSourceAuthoritySealed"] is not True:
        raise TagTargetError("authority")
    if document["transferAuthorized"] is not False:
        raise TagTargetError("authority")
    if document["correctedAcquisitionPlanUpdateAuthorized"] is not False:
        raise TagTargetError("authority")
    if document["historicalBaseline"] != historical_baseline():
        raise TagTargetError("baseline")
    _require_frozen(document)
    return document


def register(commands: Any) -> None:
    """Add the Track 12K validators. They do not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate one sealed Track 12K record and return its frozen summary."""
    if command == "git-tag-target-evidence-validation":
        document = load_evidence()
        return {
            "binaryBodyBytesAccepted": 0,
            "classification": document["classification"],
            "evidenceDigest": document["evidenceDigest"],
            "evidenceSetDigest": document["evidenceSetDigest"],
            "status": "ok",
            "terminalSha": document["tagChain"]["terminalSha"],
        }
    if command == "sealed-runtime-source-authority-validation":
        document = load_authority()
        return {
            "acquisitionAuthorized": False,
            "authorityVersion": document["authorityVersion"],
            "correctedAcquisitionPlanUpdateAuthorized": False,
            "disposition": document["disposition"],
            "payloadTransferAuthorized": False,
            "runtimeSourceAuthoritySealed": True,
            "sourceAuthorityDigest": document["sourceAuthorityDigest"],
            "status": "ok",
            "transferAuthorized": False,
            "verdict": document["verdict"],
        }
    raise KeyError(command)


_CLASSES_FOR_LIVE: tuple[str, ...] = ("git-ref", "git-commit", "release-by-tag", "exact-asset")


def _failures(observation: Mapping[str, Any]) -> set[str]:
    failures: set[str] = set()
    if _integer(observation.get("binaryBodyBytesAccepted"), "body") != 0:
        failures.add("binary-body")
    if _flag(observation.get("octetStreamAcceptSent"), "accept"):
        failures.add("octet-stream-sent")
    if _text(observation.get("acceptHeader"), "accept") == BINARY_ACCEPT:
        failures.add("octet-stream-sent")
    if _flag(observation.get("boundedRangePerformed"), "range"):
        failures.add("bounded-range")
    if _flag(observation.get("authenticationRequired"), "authentication"):
        failures.add("authentication-required")
    if _flag(observation.get("redirectObserved"), "redirect"):
        failures.add("redirect")
    if _flag(observation.get("ambiguous"), "ambiguous"):
        failures.add("ambiguous-response")
    if _flag(observation.get("branchLookupUsedAsAuthority"), "branch"):
        failures.add("branch-substituted")
    ref = _ref(observation.get("gitRef"))
    release = _release(observation.get("release"))
    asset = _asset(observation.get("asset"))
    commit = _commit(observation.get("commit"))
    tags = _tag_objects(observation.get("tagObjects"))
    failures.update(_status_failures("ref", ref["status"]))
    failures.update(_status_failures("release", release["status"]))
    failures.update(_status_failures("asset", asset["status"]))
    failures.update(_status_failures("commit", commit["status"]))
    for tag in tags:
        if tag["status"] == 404:
            failures.add("missing-tag-object")
        elif tag["status"] == 401:
            failures.add("authentication-required")
        elif tag["status"] != 200:
            failures.add("unresolved-status")
        if "json" not in tag["responseContentType"].lower():
            failures.add("non-json")
        if tag["bytes"] >= PIN_BYTES:
            failures.add("binary-body")
    for response in (ref, release, asset, commit):
        if "json" not in response["responseContentType"].lower():
            failures.add("non-json")
        if response["bytes"] >= PIN_BYTES or response["bytes"] < 1:
            failures.add("binary-body" if response["bytes"] >= PIN_BYTES else "unresolved-status")
    if _signed_url(ref["finalUrl"]) or _signed_url(ref["url"]) or _signed_url(ref["objectUrl"]):
        failures.add("signed-query")
    if (
        _signed_url(commit["finalUrl"])
        or _signed_url(commit["url"])
        or _signed_url(commit["htmlUrl"])
    ):
        failures.add("signed-query")
    if _signed_url(release["finalUrl"]) or _signed_url(release["objectUrl"]):
        failures.add("signed-query")
    if _signed_url(release["htmlUrl"]):
        failures.add("signed-query")
    if _signed_url(asset["apiUrl"]) or _signed_url(asset["browserDownloadUrl"]):
        failures.add("signed-query")
    if ref["ref"] != REQUIRED_REF or ref["finalUrl"] != REF_REQUEST_URL:
        failures.add("unexpected-ref")
    if ref["url"] != REF_RESPONSE_URL:
        failures.add("unexpected-ref")
    if ref["objectType"] in {"commit", "tag"}:
        expected = object_url(ref["objectType"], ref["objectSha"])
        if ref["objectUrl"] != expected:
            failures.add("unexpected-object-url")
    order = _order(observation.get("retrievalOrder"))
    if any(item not in _CLASSES for item in order):
        failures.add("unexpected-retrieval-order")
    chain = peel_chain(observation)
    if chain["failure"] is not None:
        failures.add(str(chain["failure"]))
    elif order != _expected_order(str(chain["classification"]), len(chain["objects"])):
        failures.add("unexpected-retrieval-order")
    if chain["terminalType"] != "commit" or chain["terminalSha"] != PIN_COMMIT:
        failures.add("commit-diverged")
    if not _commit_confirms(commit, chain):
        if commit["status"] == 404:
            failures.add("commit-not-found")
        else:
            failures.add("commit-endpoint-mismatch")
    if release["draft"]:
        failures.add("draft")
    if release["prerelease"]:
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
    if release["id"] != PIN_RELEASE_ID:
        failures.add("identity-release-id")
    if release["tagName"] != TAG:
        failures.add("identity-tag")
    if release["targetCommitish"] != "rel-1.31.1":
        failures.add("identity-target-commitish")
    if release["immutable"] is not False:
        failures.add("identity-immutable")
    if asset["id"] != PIN_ASSET_ID:
        failures.add("identity-asset-id")
    if asset["name"] != PIN_ARCHIVE:
        failures.add("identity-asset-name")
    if asset["size"] != PIN_BYTES:
        failures.add("identity-size")
    if asset["contentType"] != ASSET_CONTENT_TYPE:
        failures.add("identity-content-type")
    if asset["nodeId"] != ASSET_NODE_ID:
        failures.add("identity-node")
    if not _urls_match(release, asset):
        failures.add("identity-url")
    failures.update(_asset_conflict(observation.get("releaseAsset"), asset))
    return failures


def _commit_confirms(commit: Mapping[str, Any], chain: Mapping[str, Any]) -> bool:
    parents = [item["sha"] for item in commit["parents"]]
    author = commit["author"]
    committer = commit["committer"]
    return (
        chain["terminalType"] == "commit"
        and commit["status"] == 200
        and commit["sha"] == PIN_COMMIT
        and commit["sha"] == chain["terminalSha"]
        and commit["url"] == COMMIT_URL
        and commit["finalUrl"] == COMMIT_URL
        and commit["treeSha"] == TREE_SHA
        and parents == [PARENT_SHA]
        and commit["messageSha256"] == MESSAGE_SHA256
        and author["name"] == "eserscor"
        and author["email"] == "erscor@microsoft.com"
        and author["date"] == "2026-10-23T12:10:25Z"
        and committer["name"] == "GitHub"
        and committer["email"] == "noreply@github.com"
        and committer["date"] == "2026-10-23T12:10:25Z"
    )


def _expected_order(classification: str, tag_count: int) -> list[str]:
    if classification == "lightweight":
        return ["git-ref", "git-commit", "release-by-tag", "exact-asset"]
    return ["git-ref", *["git-tag"] * tag_count, "git-commit", "release-by-tag", "exact-asset"]


def _status_failures(kind: str, status: int) -> set[str]:
    if status == 200:
        return set()
    if status == 404:
        return {f"{kind}-not-found"}
    if status == 401:
        return {"authentication-required"}
    return {"unresolved-status"}


def _asset_conflict(release_asset: object, asset: Mapping[str, Any]) -> set[str]:
    row = _release_asset(release_asset)
    keys = ("contentType", "digest", "id", "name", "nodeId", "size", "state")
    if any(row[key] != asset[key] for key in keys):
        return {"asset-endpoint-conflict"}
    return set()


def _chain_result(
    *,
    classification: str,
    objects: list[dict[str, Any]],
    visited: list[str],
    terminal_type: str,
    terminal_sha: str,
    failure: str | None,
    cycle: bool,
    depth_breached: bool,
) -> dict[str, Any]:
    return {
        "classification": classification,
        "cycleDetected": cycle,
        "depthBreached": depth_breached,
        "failure": failure,
        "objects": objects,
        "terminalSha": terminal_sha,
        "terminalType": terminal_type,
        "visitedShaCount": len(visited),
    }


def _tag_chain_body(chain: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "classification": chain["classification"],
        "cycleDetected": chain["cycleDetected"],
        "depthBreached": chain["depthBreached"],
        "maximumDepth": MAX_TAG_DEPTH,
        "objects": [_tag_identity(item) for item in chain["objects"]],
        "recordKind": "git-tag-chain",
        "schemaVersion": "1.0.0",
        "terminalSha": chain["terminalSha"],
        "terminalType": chain["terminalType"],
        "visitedShaCount": chain["visitedShaCount"],
    }


def _tag_identity(tag: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "messageSha256": tag["messageSha256"],
        "nodeId": tag["nodeId"],
        "objectSha": tag["objectSha"],
        "objectType": tag["objectType"],
        "objectUrl": tag["objectUrl"],
        "sha": tag["sha"],
        "tag": tag["tag"],
        "tagger": {
            "date": tag["taggerDate"],
            "email": tag["taggerEmail"],
            "name": tag["taggerName"],
        },
        "url": tag["url"],
        "verificationReason": tag["verificationReason"],
        "verificationVerified": tag["verificationVerified"],
    }


def _reference_identity(observation: Mapping[str, Any]) -> dict[str, Any]:
    ref = _ref(observation.get("gitRef"))
    return {
        "nodeId": ref["nodeId"],
        "objectSha": ref["objectSha"],
        "objectType": ref["objectType"],
        "objectUrl": ref["objectUrl"],
        "recordKind": "git-reference",
        "ref": ref["ref"],
        "responseBytes": ref["bytes"],
        "responseSha256": ref["responseSha256"],
        "status": ref["status"],
        "url": ref["url"],
    }


def _commit_identity(observation: Mapping[str, Any]) -> dict[str, Any]:
    commit = _commit(observation.get("commit"))
    return {
        "author": dict(commit["author"]),
        "committer": dict(commit["committer"]),
        "htmlUrl": commit["htmlUrl"],
        "messageBytes": commit["messageBytes"],
        "messageSha256": commit["messageSha256"],
        "nodeId": commit["nodeId"],
        "parents": list(commit["parents"]),
        "recordKind": "git-commit",
        "responseBytes": commit["bytes"],
        "responseSha256": commit["responseSha256"],
        "sha": commit["sha"],
        "treeSha": commit["treeSha"],
        "treeUrl": commit["treeUrl"],
        "url": commit["url"],
        "verificationReason": commit["verificationReason"],
        "verificationVerified": commit["verificationVerified"],
    }


def _release_identity(observation: Mapping[str, Any]) -> dict[str, Any]:
    release = _release(observation.get("release"))
    return {
        "createdAt": release["createdAt"],
        "draft": release["draft"],
        "htmlUrl": release["htmlUrl"],
        "id": release["id"],
        "immutable": release["immutable"],
        "name": release["name"],
        "nodeId": release["nodeId"],
        "objectUrl": release["objectUrl"],
        "prerelease": release["prerelease"],
        "publishedAt": release["publishedAt"],
        "tagName": release["tagName"],
        "targetCommitish": release["targetCommitish"],
        "targetCommitishIsTagAuthority": False,
        "updatedAt": release["updatedAt"],
    }


def _asset_identity(observation: Mapping[str, Any]) -> dict[str, Any]:
    asset = _asset(observation.get("asset"))
    return {
        "apiUrl": asset["apiUrl"],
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


def _endpoint(kind: str, path: str, status: int | None, requested: bool) -> dict[str, Any]:
    return {
        "accept": ACCEPT,
        "apiVersion": API_VERSION,
        "content": "json",
        "host": "api.github.com",
        "kind": kind,
        "path": path,
        "requested": requested,
        "terminalStatus": status,
    }


def _live_ref() -> dict[str, Any]:
    return {
        "bytes": REF_RESPONSE_BYTES,
        "finalUrl": REF_REQUEST_URL,
        "nodeId": REF_NODE_ID,
        "objectSha": PIN_COMMIT,
        "objectType": "commit",
        "objectUrl": COMMIT_URL,
        "ref": REQUIRED_REF,
        "responseContentType": JSON_CONTENT_TYPE,
        "responseSha256": REF_RESPONSE_SHA256,
        "status": 200,
        "url": REF_RESPONSE_URL,
    }


def _live_commit() -> dict[str, Any]:
    return {
        "author": {
            "date": "2026-10-23T12:10:25Z",
            "email": "erscor@microsoft.com",
            "name": "eserscor",
        },
        "bytes": COMMIT_RESPONSE_BYTES,
        "committer": {
            "date": "2026-10-23T12:10:25Z",
            "email": "noreply@github.com",
            "name": "GitHub",
        },
        "finalUrl": COMMIT_URL,
        "htmlUrl": COMMIT_HTML_URL,
        "messageBytes": MESSAGE_BYTES,
        "messageSha256": MESSAGE_SHA256,
        "nodeId": COMMIT_NODE_ID,
        "parents": [{"htmlUrl": PARENT_HTML_URL, "sha": PARENT_SHA, "url": PARENT_URL}],
        "responseContentType": JSON_CONTENT_TYPE,
        "responseSha256": COMMIT_RESPONSE_SHA256,
        "sha": PIN_COMMIT,
        "status": 200,
        "treeSha": TREE_SHA,
        "treeUrl": TREE_URL,
        "url": COMMIT_URL,
        "verificationReason": "valid",
        "verificationVerified": True,
    }


def _live_release() -> dict[str, Any]:
    return {
        "bytes": RELEASE_RESPONSE_BYTES,
        "createdAt": "2026-10-23T12:10:25Z",
        "draft": False,
        "finalUrl": RELEASE_API_URL,
        "htmlUrl": RELEASE_HTML_URL,
        "id": PIN_RELEASE_ID,
        "immutable": False,
        "name": "ONNX Runtime v1.31.1",
        "nodeId": RELEASE_NODE_ID,
        "objectUrl": RELEASE_OBJECT_URL,
        "prerelease": False,
        "publishedAt": "2026-10-26T19:29:51Z",
        "responseContentType": JSON_CONTENT_TYPE,
        "responseSha256": RELEASE_RESPONSE_SHA256,
        "status": 200,
        "tagName": TAG,
        "targetCommitish": "rel-1.31.1",
        "updatedAt": "2026-10-26T19:29:51Z",
    }


def _live_asset() -> dict[str, Any]:
    return {
        "apiUrl": ASSET_API_URL,
        "browserDownloadUrl": BROWSER_URL,
        "bytes": ASSET_RESPONSE_BYTES,
        "contentType": ASSET_CONTENT_TYPE,
        "createdAt": "2026-10-26T19:24:20Z",
        "digest": PIN_DIGEST,
        "id": PIN_ASSET_ID,
        "name": PIN_ARCHIVE,
        "nodeId": ASSET_NODE_ID,
        "responseContentType": JSON_CONTENT_TYPE,
        "responseSha256": ASSET_RESPONSE_SHA256,
        "size": PIN_BYTES,
        "state": "uploaded",
        "status": 200,
        "updatedAt": "2026-10-26T19:24:21Z",
    }


def _live_release_asset() -> dict[str, Any]:
    return {
        "contentType": ASSET_CONTENT_TYPE,
        "digest": PIN_DIGEST,
        "id": PIN_ASSET_ID,
        "name": PIN_ARCHIVE,
        "nodeId": ASSET_NODE_ID,
        "size": PIN_BYTES,
        "state": "uploaded",
    }


def _urls_match(release: Mapping[str, Any], asset: Mapping[str, Any]) -> bool:
    return (
        release["finalUrl"] == RELEASE_API_URL
        and release["objectUrl"] == RELEASE_OBJECT_URL
        and release["htmlUrl"] == RELEASE_HTML_URL
        and asset["apiUrl"] == ASSET_API_URL
        and asset["browserDownloadUrl"] == BROWSER_URL
        and _clean_https(
            str(release["finalUrl"]),
            "api.github.com",
            f"/repos/{OWNER}/{REPOSITORY}/releases/tags/{TAG}",
        )
        and _clean_https(
            str(release["objectUrl"]),
            "api.github.com",
            f"/repos/{OWNER}/{REPOSITORY}/releases/{PIN_RELEASE_ID}",
        )
        and _clean_https(
            str(release["htmlUrl"]), "github.com", f"/{OWNER}/{REPOSITORY}/releases/tag/{TAG}"
        )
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


def _name_count(inventory: list[dict[str, Any]]) -> int:
    return sum(1 for row in inventory if row["name"] == PIN_ARCHIVE)


def _id_count(inventory: list[dict[str, Any]]) -> int:
    return sum(1 for row in inventory if row["id"] == PIN_ASSET_ID)


def _inventory(value: object) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise TagTargetError("inventory")
    rows: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, Mapping):
            raise TagTargetError("inventory")
        rows.append(
            {
                "id": _integer(item.get("id"), "inventory"),
                "name": _text(item.get("name"), "inventory"),
            }
        )
    return sorted(rows, key=lambda row: (row["id"], row["name"]))


def _ref(value: object) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TagTargetError("ref")
    return {
        "bytes": _integer(value.get("bytes"), "ref"),
        "finalUrl": _text(value.get("finalUrl"), "ref"),
        "nodeId": _text(value.get("nodeId"), "ref"),
        "objectSha": _sha(value.get("objectSha"), "ref"),
        "objectType": _text(value.get("objectType"), "ref"),
        "objectUrl": _text(value.get("objectUrl"), "ref"),
        "ref": _text(value.get("ref"), "ref"),
        "responseContentType": _text(value.get("responseContentType"), "ref"),
        "responseSha256": _digest(value.get("responseSha256"), "ref"),
        "status": _integer(value.get("status"), "ref"),
        "url": _text(value.get("url"), "ref"),
    }


def _commit(value: object) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TagTargetError("commit")
    return {
        "author": _identity(value.get("author"), "author"),
        "bytes": _integer(value.get("bytes"), "commit"),
        "committer": _identity(value.get("committer"), "committer"),
        "finalUrl": _text(value.get("finalUrl"), "commit"),
        "htmlUrl": _text(value.get("htmlUrl"), "commit"),
        "messageBytes": _integer(value.get("messageBytes"), "commit"),
        "messageSha256": _digest(value.get("messageSha256"), "commit"),
        "nodeId": _text(value.get("nodeId"), "commit"),
        "parents": _parents(value.get("parents")),
        "responseContentType": _text(value.get("responseContentType"), "commit"),
        "responseSha256": _digest(value.get("responseSha256"), "commit"),
        "sha": _sha(value.get("sha"), "commit"),
        "status": _integer(value.get("status"), "commit"),
        "treeSha": _sha(value.get("treeSha"), "tree"),
        "treeUrl": _text(value.get("treeUrl"), "tree"),
        "url": _text(value.get("url"), "commit"),
        "verificationReason": _text(value.get("verificationReason"), "verification"),
        "verificationVerified": _flag(value.get("verificationVerified"), "verification"),
    }


def _release(value: object) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TagTargetError("release")
    return {
        "bytes": _integer(value.get("bytes"), "release"),
        "createdAt": _text(value.get("createdAt"), "release"),
        "draft": _flag(value.get("draft"), "draft"),
        "finalUrl": _text(value.get("finalUrl"), "release"),
        "htmlUrl": _text(value.get("htmlUrl"), "release"),
        "id": _integer(value.get("id"), "release"),
        "immutable": _flag(value.get("immutable"), "immutable"),
        "name": _text(value.get("name"), "release"),
        "nodeId": _text(value.get("nodeId"), "release"),
        "objectUrl": _text(value.get("objectUrl"), "release"),
        "prerelease": _flag(value.get("prerelease"), "prerelease"),
        "publishedAt": _text(value.get("publishedAt"), "release"),
        "responseContentType": _text(value.get("responseContentType"), "release"),
        "responseSha256": _digest(value.get("responseSha256"), "release"),
        "status": _integer(value.get("status"), "release"),
        "tagName": _text(value.get("tagName"), "release"),
        "targetCommitish": _text(value.get("targetCommitish"), "target"),
        "updatedAt": _text(value.get("updatedAt"), "release"),
    }


def _asset(value: object) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TagTargetError("asset")
    digest = value.get("digest")
    if digest is not None and not isinstance(digest, str):
        raise TagTargetError("asset")
    return {
        "apiUrl": _text(value.get("apiUrl"), "asset"),
        "browserDownloadUrl": _text(value.get("browserDownloadUrl"), "asset"),
        "bytes": _integer(value.get("bytes"), "asset"),
        "contentType": _text(value.get("contentType"), "asset"),
        "createdAt": _text(value.get("createdAt"), "asset"),
        "digest": digest,
        "id": _integer(value.get("id"), "asset"),
        "name": _text(value.get("name"), "asset"),
        "nodeId": _text(value.get("nodeId"), "asset"),
        "responseContentType": _text(value.get("responseContentType"), "asset"),
        "responseSha256": _digest(value.get("responseSha256"), "asset"),
        "size": _integer(value.get("size"), "asset"),
        "state": _text(value.get("state"), "asset"),
        "status": _integer(value.get("status"), "asset"),
        "updatedAt": _text(value.get("updatedAt"), "asset"),
    }


def _release_asset(value: object) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise TagTargetError("release-asset")
    digest = value.get("digest")
    if digest is not None and not isinstance(digest, str):
        raise TagTargetError("release-asset")
    return {
        "contentType": _text(value.get("contentType"), "release-asset"),
        "digest": digest,
        "id": _integer(value.get("id"), "release-asset"),
        "name": _text(value.get("name"), "release-asset"),
        "nodeId": _text(value.get("nodeId"), "release-asset"),
        "size": _integer(value.get("size"), "release-asset"),
        "state": _text(value.get("state"), "release-asset"),
    }


def _tag_objects(value: object) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise TagTargetError("tag")
    rows: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, Mapping):
            raise TagTargetError("tag")
        rows.append(
            {
                "bytes": _integer(item.get("bytes"), "tag"),
                "messageSha256": _digest(item.get("messageSha256"), "tag"),
                "nodeId": _text(item.get("nodeId"), "tag"),
                "objectSha": _sha(item.get("objectSha"), "tag"),
                "objectType": _text(item.get("objectType"), "tag"),
                "objectUrl": _text(item.get("objectUrl"), "tag"),
                "responseContentType": _text(item.get("responseContentType"), "tag"),
                "responseSha256": _digest(item.get("responseSha256"), "tag"),
                "sha": _sha(item.get("sha"), "tag"),
                "status": _integer(item.get("status"), "tag"),
                "tag": _text(item.get("tag"), "tag"),
                "taggerDate": _text(item.get("taggerDate"), "tagger"),
                "taggerEmail": _text(item.get("taggerEmail"), "tagger"),
                "taggerName": _text(item.get("taggerName"), "tagger"),
                "url": _text(item.get("url"), "tag"),
                "verificationReason": _text(item.get("verificationReason"), "verification"),
                "verificationVerified": _flag(item.get("verificationVerified"), "verification"),
            }
        )
    return rows


def _parents(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise TagTargetError("parent")
    rows: list[dict[str, str]] = []
    for item in value:
        if not isinstance(item, Mapping):
            raise TagTargetError("parent")
        rows.append(
            {
                "htmlUrl": _text(item.get("htmlUrl"), "parent"),
                "sha": _sha(item.get("sha"), "parent"),
                "url": _text(item.get("url"), "parent"),
            }
        )
    return rows


def _identity(value: object, code: str) -> dict[str, str]:
    if not isinstance(value, Mapping):
        raise TagTargetError(code)
    return {
        "date": _text(value.get("date"), code),
        "email": _text(value.get("email"), code),
        "name": _text(value.get("name"), code),
    }


def _order(value: object) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise TagTargetError("order")
    return [str(item) for item in value]


def _sha(value: object, code: str) -> str:
    text = _text(value, code)
    if _SHA.fullmatch(text) is None:
        raise TagTargetError(code)
    return text


def _digest(value: object, code: str) -> str:
    text = _text(value, code)
    if _HEX64.fullmatch(text) is None:
        raise TagTargetError(code)
    return text


def _text(value: object, code: str) -> str:
    if not isinstance(value, str):
        raise TagTargetError(code)
    return value


def _integer(value: object, code: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TagTargetError(code)
    return value


def _flag(value: object, code: str) -> bool:
    if not isinstance(value, bool):
        raise TagTargetError(code)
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
        raise TagTargetError("record-drift")
    try:
        validate(schema_name, loaded)
    except SchemaValidationError as exc:
        raise TagTargetError("schema") from exc
    return loaded


def _require_frozen(document: Mapping[str, Any]) -> None:
    for key, value in frozen_authority().items():
        if document.get(key) != value:
            raise TagTargetError("frozen-authority")
    if document.get("graphLoaded") is not False or document.get("runInvoked") is not False:
        raise TagTargetError("frozen-authority")
    if document.get("modelSessionCreated") is not False:
        raise TagTargetError("frozen-authority")
    if document.get("binaryBodyBytesAccepted") != 0:
        raise TagTargetError("frozen-authority")


def _reject_sensitive(document: Mapping[str, Any]) -> None:
    text = json.dumps(document)
    if any(marker in text for marker in _SENSITIVE):
        raise TagTargetError("sensitive")
