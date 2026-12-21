"""Principal Architect acceptance of the Track 12K tag-target authority seal.

The review reads sealed records. It does not contact a network, transfer a
payload, create a root, issue an attempt, acquire a runtime, load a graph,
create a session, or call Run. It does not create an acquisition plan.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    ASSET_RESPONSE_BYTES,
    ASSET_RESPONSE_SHA256,
    COMMIT_RESPONSE_BYTES,
    COMMIT_RESPONSE_SHA256,
    MESSAGE_SHA256,
    PARENT_SHA,
    REF_NODE_ID,
    REF_RESPONSE_BYTES,
    REF_RESPONSE_SHA256,
    RELEASE_RESPONSE_BYTES,
    RELEASE_RESPONSE_SHA256,
    TREE_SHA,
    frozen_authority,
    historical_baseline,
    live_observation,
    load_authority,
    load_evidence,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_ARCHIVE,
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
)

SCHEMA_NAME = "track12k-implementation-review"
_RECORD = Path("candidates/authorization/track12k-implementation-review.json")
REVIEW_DATE = "2026-12-10"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
EVIDENCE_REVIEW_STATUS = "pending-principal-architect-review"
SESSION_ID = "intelligence-track-12k"
VERDICT = "RUNTIME SOURCE AUTHORITY SEALED"
DISPOSITION = "runtime-source-authority-sealed"
DECIDING_GATE = "all-identities-agree"
BLOCKING_CODE = "none"
AUTHORITY_VERSION = "sealed-runtime-source-authority-1.0.0"
CLASSIFICATION = "lightweight-tag"
EVIDENCE_CLASSIFICATION = "lightweight"
ENDPOINT = "/repos/microsoft/onnxruntime/git/ref/tags/v1.31.1"
REF = "refs/tags/v1.31.1"
OBJECT_TYPE = "commit"
RESPONSE_URL_SHAPE = "accepted-published-response-shape"
RESPONSE_URL = "https://api.github.com/repos/microsoft/onnxruntime/git/refs/tags/v1.31.1"
TAG_OBJECT_REQUESTS = 0
MAXIMUM_DEPTH = 3
TERMINAL_DEPTH = 0
TERMINAL_TYPE = "commit"
VERIFICATION = "verified"
VERIFICATION_REASON = "valid"
TARGET_COMMITISH = "rel-1.31.1"
RELEASE_NAME = "ONNX Runtime v1.31.1"
ASSET_STATE = "uploaded"
ASSET_CONTENT_TYPE = "application/x-compressed"
ASSET_COUNT = 10
EXACT_CPU_COUNT = 1
EVIDENCE_DIGEST = "d9d373a20c524b7edbddc7054c717dbf7e6fd61b0664c735dd61796dffe3565b"
EVIDENCE_SET_DIGEST = "0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d"
GIT_REFERENCE_DIGEST = "51ad667ee4e2e322638b4768786aa5d04df1b7601478f68f1519d6e4bed962c2"
TAG_CHAIN_DIGEST = "9f752c882a17307a19217d073f289a491ab39af431dbe9b5eb784a38355c11c3"
COMMIT_METADATA_DIGEST = "dd5eac686d730f72b16470d6a1fe24df7453dfb98316ae6a95817a338b58c41a"
RELEASE_METADATA_DIGEST = "496d26afdd5b544cf4c565623d310a24488c0f8bf416cac20ad643b963c35c62"
ASSET_METADATA_DIGEST = "91dbbb5e0cecbf2b8e8b4e32bf0761c887f4c53f2deaa726633af35794d88985"
SELECTED_ASSET_LIST_DIGEST = "928bcabbd3b1b392dcd003d1ea150e83c0f978c986162b050778a85a085c0e87"
ROUTE_POLICY_DIGEST = "52a52aeb11f5417878760c95ac63ce633ecffdac7a002b66d59124f0bcd7c55c"
REVALIDATION_CONTRACT_DIGEST = "ebba3bf3edc66e84fdefb52f21373919ee5dd56c92bcb788f69acf136aa4d1bd"
SOURCE_AUTHORITY_DIGEST = "4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8"
TRACK12G_CHECKPOINT_DIGEST = "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
_SCOPE = (
    "This acceptance records that ONNX Runtime v1.31.1 runtime source authority "
    "is sealed. The deciding gate is all-identities-agree. The blocking code is "
    "none. refs/tags/v1.31.1 is a lightweight tag whose object type is commit and "
    "whose object SHA is 6af1a932e2286d5c58166085d24c68783033edee. Release "
    "424667771 and asset 679207935 match in the same evidence set. This acceptance "
    "does not authorize a corrected acquisition-plan update, runtime qualification, "
    "operator approval, an attempt id, payload transfer, acquisition, a graph load, "
    "a model session, Run, candidate selection, calibration, or production use. "
    "A future preflight must revalidate the sealed identities. Drift stops before "
    "body byte one."
)
_CLARIFICATION = (
    "Runtime source authority is sealed for this prospective evidence set. "
    "correctedAcquisitionPlanUpdateAuthorized stays false. "
    "runtimeQualificationAuthorized stays false. "
    "Operational authority stays false. "
    "The evidence and authority records keep reviewStatus "
    "pending-principal-architect-review. "
    "Historical Track 12H, Track 12I, and Track 12J records stay unchanged. "
    "The Track 12G checkpoint stays non-approvable and non-reusable."
)
_DIGEST_SCOPE = (
    "Retrieval timestamps, rate-limit headers, request IDs, host identity, "
    "local paths, operator identity, and download_count are excluded from "
    "canonical identity. Raw response hashes cover complete observed responses. "
    "The library SHA-256, dependency closure, and CPUExecutionProvider remain "
    "bound historical runtime facts. Git metadata did not reconfirm them."
)
_REVALIDATION = (
    "A future preflight must revalidate ref, object type, object SHA, terminal "
    "commit, tree, parent, release ID, tag, target_commitish, draft false, "
    "prerelease false, asset ID, asset name, uploaded state, size, official "
    "digest, uniqueness counts, and zero tag-object count. Drift stops before "
    "body byte one. bodyByteOneAuthorized by Track 12K is false."
)


class ReviewError(ValueError):
    """A Track 12K review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12k_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    evidence = load_evidence()
    authority = load_authority()
    observation = live_observation()
    baseline = historical_baseline()
    _require_sources(evidence, authority, observation, baseline)
    document: dict[str, Any] = {
        **frozen_authority(),
        "archiveBodyBytesAccepted": 0,
        "assetEvidence": _asset_evidence(evidence),
        "attemptId": "not-issued",
        "authorityClarification": _clarification(),
        "authorityVersion": AUTHORITY_VERSION,
        "authorizedScope": _SCOPE,
        "binaryBodyBytesAccepted": 0,
        "blockingCode": BLOCKING_CODE,
        "boundedRangeRequestPerformed": False,
        "candidatePayloadBytesAccepted": 0,
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "decidingGate": DECIDING_GATE,
        "digestScope": _digest_scope(evidence, authority),
        "evidenceRecordsRewritten": False,
        "evidenceReviewStatus": EVIDENCE_REVIEW_STATUS,
        "futureRevalidation": _future_revalidation(authority),
        "gitReference": _git_reference(evidence),
        "graphLoaded": False,
        "historicalBaseline": dict(baseline),
        "historicalPreservation": _historical_preservation(),
        "historicalRecordsModified": False,
        "modelSessionCreated": False,
        "octetStreamRequest": False,
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "planDigest": "not-issued",
        "releaseEvidence": _release_evidence(evidence),
        "requestBoundaries": _request_boundaries(evidence),
        "responseBodiesRetained": False,
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runtimeQualificationAuthorized": False,
        "runtimeSourceAuthoritySealed": True,
        "runtimeSourceDisposition": DISPOSITION,
        "schemaVersion": "1.0.0",
        "sealedDigests": _sealed_digests(),
        "sessionId": SESSION_ID,
        "tagChain": _tag_chain(evidence),
        "terminalCommit": _terminal_commit(evidence),
        "verdict": VERDICT,
    }
    _require_frozen(document, authority)
    reject_sensitive(document)
    return document


def build_track12k_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12k_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12k_review(document)
    return document


def seal_track12k_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12k_implementation_review())
    require_track12k_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12k_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12k_implementation_review_uncached, root)


def _load_track12k_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12k_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12k_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12k_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12K implementation review",
        seal_track12k_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _mapping(value: object, code: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReviewError(code)
    return value


def _require_sources(
    evidence: Mapping[str, Any],
    authority: Mapping[str, Any],
    observation: Mapping[str, Any],
    baseline: Mapping[str, Any],
) -> None:
    _require_reference(evidence, observation, authority)
    _require_commit(evidence, observation, authority)
    _require_release_asset(evidence, authority)
    _require_contract(authority)
    _require_history(authority, baseline)
    _require_boundaries(evidence, observation, authority)
    _expect(evidence["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(authority["reviewStatus"] == EVIDENCE_REVIEW_STATUS, "evidence-status")
    _expect(evidence["sessionId"] == SESSION_ID, "session")
    _expect(authority["sessionId"] == SESSION_ID, "session")
    _expect(authority["runtimeSourceAuthoritySealed"] is True, "authority")
    _expect(authority["authorityVersion"] == AUTHORITY_VERSION, "authority")
    _expect(authority["disposition"] == DISPOSITION, "disposition")
    _expect(authority["verdict"] == VERDICT, "verdict")
    _expect(authority["decidingGate"] == DECIDING_GATE, "gate")
    _expect(authority["blockingCode"] == BLOCKING_CODE, "gate")
    _expect(authority["correctedAcquisitionPlanUpdateAuthorized"] is False, "authority")
    _expect(authority["runtimeQualificationAuthorized"] is False, "authority")
    _expect(authority["transferAuthorized"] is False, "authority")
    _expect(authority["planDigest"] == "not-issued", "plan")
    _expect(authority["graphLoaded"] is False, "payload")
    _expect(authority["modelSessionCreated"] is False, "payload")
    _expect(authority["runInvoked"] is False, "payload")
    _expect(authority["binaryBodyBytesAccepted"] == 0, "payload")
    _expect(authority["sessionBodyBytesAccepted"] == 0, "payload")
    _expect(authority["candidatePayloadBytesAccepted"] == 0, "payload")


def _require_reference(
    evidence: Mapping[str, Any],
    observation: Mapping[str, Any],
    authority: Mapping[str, Any],
) -> None:
    ref = _mapping(evidence["gitRef"], "ref")
    chain = _mapping(evidence["tagChain"], "chain")
    route = _mapping(authority["routePolicy"], "route")
    endpoints = route["endpoints"]
    if not isinstance(endpoints, list):
        raise ReviewError("route")
    git_ref = _endpoint(endpoints, "git-ref")
    git_tag = _endpoint(endpoints, "git-tag")
    _expect(evidence["classification"] == EVIDENCE_CLASSIFICATION, "classification")
    _expect(chain["classification"] == EVIDENCE_CLASSIFICATION, "classification")
    _expect(ref["ref"] == REF, "ref")
    _expect(ref["objectType"] == OBJECT_TYPE, "ref")
    _expect(ref["objectSha"] == PIN_COMMIT, "ref")
    _expect(ref["status"] == 200, "ref")
    _expect(ref["nodeId"] == REF_NODE_ID, "ref")
    _expect(ref["responseBytes"] == REF_RESPONSE_BYTES == 353, "ref")
    _expect(ref["responseSha256"] == REF_RESPONSE_SHA256, "ref")
    _expect(ref["url"] == RESPONSE_URL, "response-url")
    _expect("/git/refs/tags/v1.31.1" in str(ref["url"]), "response-url")
    _expect(git_ref["path"] == ENDPOINT, "endpoint")
    _expect(git_ref["requested"] is True, "endpoint")
    _expect(git_ref["terminalStatus"] == 200, "endpoint")
    _expect(git_tag["requested"] is False, "tag-request")
    _expect(chain["objects"] == [], "tag-request")
    _expect(chain["maximumDepth"] == MAXIMUM_DEPTH, "chain")
    _expect(chain["visitedShaCount"] == TERMINAL_DEPTH, "chain")
    _expect(chain["terminalType"] == TERMINAL_TYPE, "chain")
    _expect(chain["terminalSha"] == PIN_COMMIT, "chain")
    _expect(chain["cycleDetected"] is False, "chain")
    _expect(chain["depthBreached"] is False, "chain")
    _expect(observation.get("redirectObserved") is False, "redirect")
    _expect(observation.get("tagObjects") == [], "tag-request")
    _expect(observation.get("branchLookupUsedAsAuthority") is False, "branch")
    _expect(route["branchHeadAuthority"] is False, "branch")
    _expect(evidence["gitReferenceDigest"] == GIT_REFERENCE_DIGEST, "git-digest")
    _expect(authority["gitReferenceDigest"] == GIT_REFERENCE_DIGEST, "git-digest")
    _expect(evidence["tagChainDigest"] == TAG_CHAIN_DIGEST, "chain-digest")
    _expect(authority["tagChainDigest"] == TAG_CHAIN_DIGEST, "chain-digest")


def _require_commit(
    evidence: Mapping[str, Any],
    observation: Mapping[str, Any],
    authority: Mapping[str, Any],
) -> None:
    commit = _mapping(evidence["commit"], "commit")
    response = _mapping(evidence["commitResponse"], "commit")
    parents = commit["parents"]
    if not isinstance(parents, list) or len(parents) != 1:
        raise ReviewError("parent")
    parent = _mapping(parents[0], "parent")
    observed = _mapping(observation.get("commit"), "commit")
    _expect(commit["sha"] == PIN_COMMIT, "commit")
    _expect(commit["treeSha"] == TREE_SHA, "tree")
    _expect(parent["sha"] == PARENT_SHA, "parent")
    _expect(commit["verificationVerified"] is True, "verification")
    _expect(commit["verificationReason"] == VERIFICATION_REASON, "verification")
    _expect(commit["messageSha256"] == MESSAGE_SHA256, "message")
    _expect(commit["responseBytes"] == COMMIT_RESPONSE_BYTES == 5190, "commit")
    _expect(commit["responseSha256"] == COMMIT_RESPONSE_SHA256, "commit")
    _expect(response["sha256"] == COMMIT_RESPONSE_SHA256, "commit")
    _expect(response["bytes"] == 5190, "commit")
    _expect(response["redirectObserved"] is False, "redirect")
    _expect(response["status"] == 200, "commit")
    _expect(observed["sha"] == PIN_COMMIT, "commit")
    _expect("rel-1.31.1" not in str(response["finalUrl"]), "branch")
    _expect(evidence["commitMetadataDigest"] == COMMIT_METADATA_DIGEST, "commit-digest")
    _expect(authority["commitMetadataDigest"] == COMMIT_METADATA_DIGEST, "commit-digest")


def _require_release_asset(evidence: Mapping[str, Any], authority: Mapping[str, Any]) -> None:
    release = _mapping(evidence["release"], "release")
    asset = _mapping(evidence["asset"], "asset")
    release_response = _mapping(evidence["releaseResponse"], "release")
    asset_response = _mapping(evidence["assetResponse"], "asset")
    _expect(release["id"] == PIN_RELEASE_ID, "release")
    _expect(release["tagName"] == "v1.31.1", "release")
    _expect(release["name"] == RELEASE_NAME, "release")
    _expect(release["draft"] is False, "release")
    _expect(release["prerelease"] is False, "release")
    _expect(release["immutable"] is False, "release")
    _expect(release["targetCommitish"] == TARGET_COMMITISH, "target")
    _expect(release["targetCommitishIsTagAuthority"] is False, "target")
    _expect(evidence["assetCount"] == ASSET_COUNT, "assets")
    _expect(evidence["exactCpuNameCount"] == EXACT_CPU_COUNT, "assets")
    _expect(evidence["exactCpuIdCount"] == EXACT_CPU_COUNT, "assets")
    _expect(evidence["selectedAssetList"] == [asset], "assets")
    _expect(asset["id"] == PIN_ASSET_ID, "asset")
    _expect(asset["name"] == PIN_ARCHIVE, "asset")
    _expect(asset["state"] == ASSET_STATE, "asset")
    _expect(asset["contentType"] == ASSET_CONTENT_TYPE, "asset")
    _expect(asset["size"] == PIN_BYTES, "asset")
    _expect(asset["digest"] == PIN_DIGEST, "digest")
    _expect(release_response["status"] == 200, "release")
    _expect(asset_response["status"] == 200, "asset")
    _expect(release_response["redirectObserved"] is False, "redirect")
    _expect(asset_response["redirectObserved"] is False, "redirect")
    _expect(release_response["bytes"] == RELEASE_RESPONSE_BYTES, "release")
    _expect(release_response["sha256"] == RELEASE_RESPONSE_SHA256, "release")
    _expect(asset_response["bytes"] == ASSET_RESPONSE_BYTES, "asset")
    _expect(asset_response["sha256"] == ASSET_RESPONSE_SHA256, "asset")
    _expect(evidence["releaseMetadataDigest"] == RELEASE_METADATA_DIGEST, "release-digest")
    _expect(authority["releaseMetadataDigest"] == RELEASE_METADATA_DIGEST, "release-digest")
    _expect(evidence["assetMetadataDigest"] == ASSET_METADATA_DIGEST, "asset-digest")
    _expect(authority["assetMetadataDigest"] == ASSET_METADATA_DIGEST, "asset-digest")
    _expect(evidence["selectedAssetListDigest"] == SELECTED_ASSET_LIST_DIGEST, "asset-list")
    _expect(authority["selectedAssetListDigest"] == SELECTED_ASSET_LIST_DIGEST, "asset-list")
    _expect(evidence["evidenceDigest"] == EVIDENCE_DIGEST, "evidence-digest")
    _expect(authority["evidenceDigest"] == EVIDENCE_DIGEST, "evidence-digest")
    _expect(evidence["evidenceSetDigest"] == EVIDENCE_SET_DIGEST, "evidence-set")
    _expect(authority["evidenceSetDigest"] == EVIDENCE_SET_DIGEST, "evidence-set")


def _require_contract(authority: Mapping[str, Any]) -> None:
    contract = _mapping(authority["revalidationContract"], "revalidation")
    required = _mapping(contract["required"], "revalidation")
    comparison = _mapping(contract["fieldComparison"], "revalidation")
    _expect(contract["releaseImmutable"] is False, "revalidation")
    _expect(contract["bodyByteOneAuthorized"] is False, "revalidation")
    _expect(contract["driftStopsBeforeBodyByteOne"] is True, "revalidation")
    _expect(contract["matches"] is True, "revalidation")
    _expect(set(comparison.values()) == {"match"}, "revalidation")
    _expect(required["tagObjectCount"] == 0, "revalidation")
    _expect(required["objectType"] == OBJECT_TYPE, "revalidation")
    _expect(required["objectSha"] == PIN_COMMIT, "revalidation")
    _expect(required["commitSha"] == PIN_COMMIT, "revalidation")
    _expect(required["treeSha"] == TREE_SHA, "revalidation")
    _expect(required["parentShas"] == [PARENT_SHA], "revalidation")
    _expect(required["ref"] == REF, "revalidation")
    _expect(required["releaseId"] == PIN_RELEASE_ID, "revalidation")
    _expect(required["targetCommitish"] == TARGET_COMMITISH, "revalidation")
    _expect(required["targetCommitishIsTagAuthority"] is False, "revalidation")
    _expect(required["draft"] is False, "revalidation")
    _expect(required["prerelease"] is False, "revalidation")
    _expect(required["assetId"] == PIN_ASSET_ID, "revalidation")
    _expect(required["assetName"] == PIN_ARCHIVE, "revalidation")
    _expect(required["state"] == ASSET_STATE, "revalidation")
    _expect(required["size"] == PIN_BYTES, "revalidation")
    _expect(required["officialDigest"] == PIN_DIGEST, "revalidation")
    _expect(required["uniqueness"] == 1, "revalidation")
    _expect(authority["revalidationContractDigest"] == REVALIDATION_CONTRACT_DIGEST, "contract")
    _expect(authority["routePolicyDigest"] == ROUTE_POLICY_DIGEST, "route-digest")
    _expect(authority["sourceAuthorityDigest"] == SOURCE_AUTHORITY_DIGEST, "authority-digest")


def _require_history(authority: Mapping[str, Any], baseline: Mapping[str, Any]) -> None:
    recorded = _mapping(authority["historicalBaseline"], "historical")
    _expect(recorded == baseline, "historical")
    _expect(baseline["track12hVerdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE", "track12h")
    _expect(baseline["track12hRuntimeSourceAuthoritySealed"] is False, "track12h")
    _expect(baseline["track12iDecision"] == "wait-for-exact-runtime-restoration", "track12i")
    _expect(baseline["restorationObserved"] is True, "track12i")
    _expect(baseline["furtherWaitingRequired"] is False, "track12i")
    _expect(baseline["track12jVerdict"] == "BLOCKED BY UNRESOLVED AUTHORITY", "track12j")
    _expect(baseline["track12jBlockingCode"] == "tag-commit-unresolved", "track12j")
    _expect(baseline["track12jRuntimeSourceAuthoritySealed"] is False, "track12j")
    _expect(baseline["track12jRecordsModified"] is False, "track12j")
    _expect(baseline["checkpointDigest"] == TRACK12G_CHECKPOINT_DIGEST, "checkpoint")
    _expect(baseline["checkpointApprovable"] is False, "checkpoint")
    _expect(baseline["checkpointReusable"] is False, "checkpoint")


def _require_boundaries(
    evidence: Mapping[str, Any],
    observation: Mapping[str, Any],
    authority: Mapping[str, Any],
) -> None:
    library = _mapping(evidence["boundLibrary"], "library")
    route = _mapping(authority["routePolicy"], "route")
    endpoints = route["endpoints"]
    if not isinstance(endpoints, list):
        raise ReviewError("route")
    _expect(evidence["binaryBodyBytesAccepted"] == 0, "payload")
    _expect(evidence["boundedRangePerformed"] is False, "payload")
    _expect(evidence["octetStreamAcceptSent"] is False, "payload")
    _expect(authority["octetStreamAcceptSent"] is False, "payload")
    _expect(authority["boundedRangePerformed"] is False, "payload")
    _expect(observation.get("octetStreamAcceptSent") is False, "payload")
    _expect(observation.get("boundedRangePerformed") is False, "payload")
    _expect(observation.get("binaryBodyBytesAccepted") == 0, "payload")
    _expect(library["reconfirmedByTagMetadata"] is False, "library")
    _expect(route["octetStreamAcceptSent"] is False, "payload")
    _expect(route["boundedRangePerformed"] is False, "payload")
    _expect(route["authenticationUsed"] is False, "authentication")
    for endpoint in endpoints:
        row = _mapping(endpoint, "route")
        _expect("releases/download/" not in str(row["path"]), "browser-url")
        _expect("rel-1.31.1" not in str(row["path"]), "branch")
        _expect(row["accept"] == "application/vnd.github+json", "accept")


def _require_frozen(document: Mapping[str, Any], authority: Mapping[str, Any]) -> None:
    for key, value in frozen_authority().items():
        _expect(document.get(key) == value, "frozen")
        _expect(authority.get(key) == value, "frozen")
    _expect(document["runtimeSourceAuthoritySealed"] is True, "authority")
    _expect(document["correctedAcquisitionPlanUpdateAuthorized"] is False, "authority")
    _expect(document["runtimeQualificationAuthorized"] is False, "authority")
    _expect(document["blockingCode"] == BLOCKING_CODE, "gate")
    _expect(document["decidingGate"] == DECIDING_GATE, "gate")
    _expect(document["planDigest"] == "not-issued", "plan")
    _expect(document["operatorApproval"] == "not-issued", "frozen")
    _expect(document["attemptId"] == "not-issued", "frozen")


def _endpoint(endpoints: list[Any], kind: str) -> Mapping[str, Any]:
    matches = [item for item in endpoints if isinstance(item, Mapping) and item.get("kind") == kind]
    if len(matches) != 1:
        raise ReviewError("route")
    return matches[0]


def _git_reference(evidence: Mapping[str, Any]) -> dict[str, Any]:
    ref = _mapping(evidence["gitRef"], "ref")
    return {
        "classification": CLASSIFICATION,
        "endpoint": ENDPOINT,
        "evidenceClassification": EVIDENCE_CLASSIFICATION,
        "gitReferenceDigest": GIT_REFERENCE_DIGEST,
        "nodeId": ref["nodeId"],
        "objectSha": ref["objectSha"],
        "objectType": ref["objectType"],
        "redirectFollowed": False,
        "ref": ref["ref"],
        "responseBytes": ref["responseBytes"],
        "responseSha256": ref["responseSha256"],
        "responseUrl": ref["url"],
        "responseUrlShape": RESPONSE_URL_SHAPE,
        "status": ref["status"],
    }


def _tag_chain(evidence: Mapping[str, Any]) -> dict[str, Any]:
    chain = _mapping(evidence["tagChain"], "chain")
    return {
        "cycleDetected": False,
        "maximumDepth": chain["maximumDepth"],
        "tagChainDigest": TAG_CHAIN_DIGEST,
        "tagObjectRequests": TAG_OBJECT_REQUESTS,
        "terminalDepth": chain["visitedShaCount"],
        "terminalSha": chain["terminalSha"],
        "terminalType": chain["terminalType"],
    }


def _terminal_commit(evidence: Mapping[str, Any]) -> dict[str, Any]:
    commit = _mapping(evidence["commit"], "commit")
    parents = commit["parents"]
    if not isinstance(parents, list) or len(parents) != 1:
        raise ReviewError("parent")
    parent = _mapping(parents[0], "parent")
    return {
        "commitMetadataDigest": COMMIT_METADATA_DIGEST,
        "commitSha": commit["sha"],
        "messageDigest": commit["messageSha256"],
        "parentSha": parent["sha"],
        "rawResponseSha256": commit["responseSha256"],
        "rel1311Queried": False,
        "rel1311UsedAsAuthority": False,
        "responseBytes": commit["responseBytes"],
        "treeSha": commit["treeSha"],
        "verification": VERIFICATION,
        "verificationReason": commit["verificationReason"],
    }


def _release_evidence(evidence: Mapping[str, Any]) -> dict[str, Any]:
    release = _mapping(evidence["release"], "release")
    return {
        "assetCount": evidence["assetCount"],
        "draft": False,
        "exactCpuAssetIdCount": evidence["exactCpuIdCount"],
        "exactCpuAssetNameCount": evidence["exactCpuNameCount"],
        "immutable": False,
        "prerelease": False,
        "releaseId": release["id"],
        "releaseMetadataDigest": RELEASE_METADATA_DIGEST,
        "releaseName": release["name"],
        "tag": release["tagName"],
        "targetCommitish": release["targetCommitish"],
        "targetCommitishIsTagAuthority": False,
    }


def _asset_evidence(evidence: Mapping[str, Any]) -> dict[str, Any]:
    asset = _mapping(evidence["asset"], "asset")
    return {
        "assetId": asset["id"],
        "assetMetadataDigest": ASSET_METADATA_DIGEST,
        "binaryBodyBytes": 0,
        "browserUrlRequested": False,
        "contentType": asset["contentType"],
        "name": asset["name"],
        "octetStreamRequest": False,
        "officialDigest": asset["digest"],
        "officialDigestMatchesSealedArchive": True,
        "releaseListAndExactAssetEndpointAgree": True,
        "selectedAssetListDigest": SELECTED_ASSET_LIST_DIGEST,
        "size": asset["size"],
        "state": asset["state"],
    }


def _request_boundaries(evidence: Mapping[str, Any]) -> dict[str, Any]:
    ref = _mapping(evidence["gitRef"], "ref")
    commit = _mapping(evidence["commitResponse"], "commit")
    release = _mapping(evidence["releaseResponse"], "release")
    asset = _mapping(evidence["assetResponse"], "asset")
    return {
        "accept": evidence["acceptHeader"],
        "apiVersion": evidence["apiVersion"],
        "assetMetadataStatus": asset["status"],
        "assetResponseBytes": asset["bytes"],
        "assetResponseSha256": asset["sha256"],
        "authentication": "none",
        "binaryBodyBytesAccepted": 0,
        "boundedRangeRequest": False,
        "browserUrlRequested": False,
        "commitMetadataStatus": commit["status"],
        "commitResponseBytes": commit["bytes"],
        "commitResponseSha256": commit["sha256"],
        "gitReferenceStatus": ref["status"],
        "octetStreamRequest": False,
        "redirectFollowed": False,
        "releaseMetadataStatus": release["status"],
        "releaseResponseBytes": release["bytes"],
        "releaseResponseSha256": release["sha256"],
        "responseBodiesRetained": False,
    }


def _sealed_digests() -> dict[str, str]:
    return {
        "assetMetadata": ASSET_METADATA_DIGEST,
        "commitMetadata": COMMIT_METADATA_DIGEST,
        "evidence": EVIDENCE_DIGEST,
        "evidenceSet": EVIDENCE_SET_DIGEST,
        "gitReference": GIT_REFERENCE_DIGEST,
        "releaseMetadata": RELEASE_METADATA_DIGEST,
        "revalidationContract": REVALIDATION_CONTRACT_DIGEST,
        "routePolicy": ROUTE_POLICY_DIGEST,
        "runtimeSourceAuthority": SOURCE_AUTHORITY_DIGEST,
        "selectedAssetList": SELECTED_ASSET_LIST_DIGEST,
        "tagChain": TAG_CHAIN_DIGEST,
    }


def _digest_scope(evidence: Mapping[str, Any], authority: Mapping[str, Any]) -> dict[str, Any]:
    library = _mapping(evidence["boundLibrary"], "library")
    exclusions = authority["digestExclusions"]
    if not isinstance(exclusions, list):
        raise ReviewError("exclusions")
    return {
        "cpuExecutionProviderReconfirmedByGitMetadata": False,
        "dependencyClosureReconfirmedByGitMetadata": False,
        "downloadCountExcluded": True,
        "hostIdentityExcluded": True,
        "librarySha256ReconfirmedByGitMetadata": library["reconfirmedByTagMetadata"],
        "localPathsExcluded": True,
        "operatorIdentityExcluded": True,
        "rateLimitHeadersExcluded": True,
        "rawResponseHashesCoverCompleteObservedResponses": True,
        "requestIdsExcluded": True,
        "retrievalTimestampsExcluded": True,
        "sealedExclusions": list(exclusions),
        "statement": _DIGEST_SCOPE,
    }


def _future_revalidation(authority: Mapping[str, Any]) -> dict[str, Any]:
    contract = _mapping(authority["revalidationContract"], "revalidation")
    required = _mapping(contract["required"], "revalidation")
    return {
        "bodyByteOneAuthorized": False,
        "driftStopsBeforeBodyByteOne": True,
        "matches": True,
        "releaseImmutable": False,
        "required": dict(required),
        "revalidationContractDigest": REVALIDATION_CONTRACT_DIGEST,
        "statement": _REVALIDATION,
    }


def _historical_preservation() -> dict[str, bool]:
    return {
        "historicalRecordsModified": False,
        "noHistoricalArtifactModified": True,
        "track12gCheckpointApprovable": False,
        "track12gCheckpointReusable": False,
        "track12hUnchanged": True,
        "track12iUnchanged": True,
        "track12jUnchanged": True,
    }


def _clarification() -> dict[str, Any]:
    return {
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "evidenceReviewStatusRemainsPending": True,
        "historicalRecordsModified": False,
        "operationalAuthorityRemainsFalse": True,
        "runtimeQualificationAuthorized": False,
        "runtimeSourceAuthoritySealed": True,
        "statement": _CLARIFICATION,
        "track12gCheckpointRemainsUnusable": True,
    }
