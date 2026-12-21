"""Principal Architect acceptance of the Track 12G preflight failure.

The review reads sealed records and, when the gitignored host checkpoint is
present, checks that checkpoint. It does not contact a network, transfer a
payload, create a root, issue an attempt, acquire a runtime, load a graph,
create a session, or call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_plan import (
    load_acquisition_allowlist,
    load_acquisition_plan,
)
from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    build_runtime,
    load_corrected_checkpoint,
    load_corrected_plan,
    load_route_evidence,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    load_canonical_preflight,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.official_source_evidence import authority_fields
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import LIBRARY_NAME, closure_digest
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    frozen_authority,
    reject_sensitive,
    required_files,
)
from patchpilot_intelligence_evals.track12f_implementation_review import (
    load_track12f_implementation_review,
)

SCHEMA_NAME = "track12g-implementation-review"
_RECORD = Path("candidates/authorization/track12g-implementation-review.json")
_LOCAL_CHECKPOINT = Path("candidates/local-records/track12g-pretransfer-checkpoint.json")
VERDICT = "PREFLIGHT FAILED BEFORE APPROVAL"
REVIEW_DATE = "2026-12-05"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
SESSION_ID = "intelligence-track-12g"
CURRENT_STATE = "preflight-failed-before-approval"
PREFLIGHT_STATUS = "failed"
DECIDING_GATE = "fresh-runtime-route-unavailable"
FAILURE_CODES = ("route-class-mismatch", "terminal-status")
LOCAL_CHECKPOINT_DIGEST = "0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433"
PLAN_DIGEST = "5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0"
CHECKPOINT_DIGEST = "bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557"
ROUTE_EVIDENCE_DIGEST = "6a530229aac48fba9ad0dccca566194ea914c1d8ad4f9596863d2e0468981204"
HISTORICAL_INTEGRITY_DIGEST = "161070c30798b093d4155c08b62c3432d99cdd40999c3e5179738c9b974b1268"
RUNTIME_DURABILITY_DIGEST = "51ccf271307209a29cfffd88b0036dbd74372d30ab9ba1ca392e71005bbc133a"
TRACK12F_REVIEW_DIGEST = "27d11f04833bf9fd4c8f7c06604001bbfdb818f28e98b22844914a2b8bb97cc6"
INVENTORY_DIGEST = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
PROTOCOL_DIGEST = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
OLD_PLAN_DIGEST = "908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0"
AUTHORITY_COMMIT = "35719dff8f8e606c26652f10f5be654e3f07b14e"
AUTHORITY_PARENT = "f99917c2a563a2c41d31dde8df4382c128f2524e"
ORIGIN_MAIN = AUTHORITY_PARENT
PREFLIGHT_IDENTITY_DIGEST = "bc36d5cd57651a9b4d9114cfc8d7760f3420cdfee29ecbdfb4a5f576d17a07a0"
PAYLOAD_MANIFEST_DIGEST = "82bfcbbd039195f8e92980c55233c7a34033eb300ea1703c44972f34b6c794cd"
EVIDENCE_MANIFEST_DIGEST = "772db7997acf3baf989304534259b290be34cc881af5787032d22c23ddc5a9b0"
ACTUAL_FREE_BYTES = 1_410_059_931_648
FREE_SPACE_FLOOR_BYTES = 7_614_409_548
FRESH_RUNTIME_STAGING_BYTES = 41_098_300
RESERVE_BYTES = 65_536
REQUIRED_FREE_BYTES = 7_655_573_384
ARCHIVE_SHA256 = "c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9"
LIBRARY_SHA256 = "a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea"
CLOSURE_DIGEST = "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd"
EXPECTED_ARCHIVE_BYTES = 11_413_655
OBSERVED_ARCHIVE_STATUS = 404
OBSERVED_CONTENT_LENGTH = 9
RELEASE_PAGE_STATUS = 404
_PATHS = (
    "onnx/model_q4.onnx",
    "onnx/model_q4.onnx_data",
    "tokenizer.json",
    "tokenizer_config.json",
    "chat_template.jinja",
    "config.json",
    "special_tokens_map.json",
    "generation_config.json",
)
_ENDPOINT_KEYS = ("host", "path", "port", "queryShape", "scheme")
_SCOPE = (
    "This acceptance records the Track 12G preflight failure as a valid "
    "fail-closed result. It does not authorize operator approval, payload "
    "transfer, an attempt id, an external root, runtime acquisition, a graph "
    "load, a model session, Run, a route correction, a replacement plan, "
    "candidate selection, calibration, or production use."
)


class ReviewError(ValueError):
    """A Track 12G review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _assemble_track12g_body() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    canonical = load_canonical_preflight()
    evidence = load_route_evidence()
    plan = load_corrected_plan()
    checkpoint = load_corrected_checkpoint()
    review = load_track12f_implementation_review()
    runtime = build_runtime()
    _require_sources(canonical, evidence, plan, checkpoint, review, runtime)
    document: dict[str, Any] = {**authority_fields(), **frozen_authority()}
    document.update(
        {
            "acquisitionDisposition": CURRENT_STATE,
            "actualFreeBytes": ACTUAL_FREE_BYTES,
            "ancillaryRouteObservations": _ancillary(),
            "attemptConsumed": False,
            "attemptId": "not-issued",
            "authorityAncestry": _ancestry(canonical, plan),
            "authorizedScope": _SCOPE,
            "automaticRetryAuthorized": False,
            "candidateRoutes": _candidate_routes(evidence),
            "currentState": CURRENT_STATE,
            "decidingGate": DECIDING_GATE,
            "externalRootCreated": False,
            "failureCodes": list(FAILURE_CODES),
            "freshRuntimeAcquired": False,
            "graphLoaded": False,
            "historicalIntegrity": _historical(),
            "localCheckpointDigest": LOCAL_CHECKPOINT_DIGEST,
            "modelSessionCreated": False,
            "operatorCheckpoint": _operator_checkpoint(),
            "payloadBodyBytesAccepted": 0,
            "planDigest": PLAN_DIGEST,
            "postApprovalPhase": "not-applicable",
            "preflightIdentityDigest": PREFLIGHT_IDENTITY_DIGEST,
            "preflightRerunAuthorized": False,
            "preflightStatus": PREFLIGHT_STATUS,
            "replacementAttemptAuthorized": False,
            "replacementPlanDigest": "not-issued",
            "reviewAuthority": REVIEW_AUTHORITY,
            "reviewDate": REVIEW_DATE,
            "reviewStatus": REVIEW_STATUS,
            "rootsCreated": False,
            "runtimeIdentity": _runtime_identity(canonical, runtime),
            "runtimeRouteEvidence": _runtime_route(canonical),
            "runtimeRouteInterpretation": _interpretation(),
            "schemaVersion": "1.0.0",
            "sessionId": SESSION_ID,
            "storageEvidence": _storage(canonical),
            "tasksFourThroughEightExecuted": False,
            "verdict": VERDICT,
        }
    )
    _require_recorded(document)
    reject_sensitive(document)
    return document


def _build_track12g_body() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12g_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12g_review(document)
    return document


def seal_track12g_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12g_implementation_review())
    require_track12g_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12g_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12g_implementation_review_uncached, root)


def _load_track12g_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12g_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12g_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12g_implementation_review():
        raise ReviewError("review-drift")
    _require_recorded(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12G implementation review",
        seal_track12g_implementation_review(),
    )


def require_local_checkpoint(document: Mapping[str, Any]) -> None:
    """Require the gitignored host checkpoint to match this accepted review."""
    path = repo_root() / _LOCAL_CHECKPOINT
    if not path.is_file():
        raise ReviewError("checkpoint-missing")
    if path.stat().st_mode & 0o777 != 0o600:
        raise ReviewError("checkpoint")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ReviewError("checkpoint")
    body = {key: value for key, value in loaded.items() if key != "checkpointDigest"}
    if sha256_text(canonical_dumps(body)) != LOCAL_CHECKPOINT_DIGEST:
        raise ReviewError("checkpoint")
    if loaded.get("checkpointDigest") != LOCAL_CHECKPOINT_DIGEST:
        raise ReviewError("checkpoint")
    _require_checkpoint_body(loaded, document)


def _require_sources(
    canonical: Mapping[str, Any],
    evidence: Mapping[str, Any],
    plan: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    review: Mapping[str, Any],
    runtime: Mapping[str, Any],
) -> None:
    if canonical["planDigest"] != PLAN_DIGEST or plan["planDigest"] != PLAN_DIGEST:
        raise ReviewError("digest")
    if checkpoint["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if checkpoint["planDigest"] != PLAN_DIGEST:
        raise ReviewError("digest")
    if evidence["evidenceDigest"] != ROUTE_EVIDENCE_DIGEST:
        raise ReviewError("digest")
    if canonical["routeEvidenceDigest"] != ROUTE_EVIDENCE_DIGEST:
        raise ReviewError("digest")
    if canonical["historicalIntegrityDigest"] != HISTORICAL_INTEGRITY_DIGEST:
        raise ReviewError("digest")
    if canonical["runtimeDurabilityDigest"] != RUNTIME_DURABILITY_DIGEST:
        raise ReviewError("digest")
    if review_digest(dict(review)) != TRACK12F_REVIEW_DIGEST:
        raise ReviewError("digest")
    if review["reviewDigest"] != TRACK12F_REVIEW_DIGEST:
        raise ReviewError("digest")
    if canonical["reviewDigest"] != TRACK12F_REVIEW_DIGEST:
        raise ReviewError("digest")
    if runtime["decisionDigest"] != RUNTIME_DURABILITY_DIGEST:
        raise ReviewError("digest")
    if inventory_digest() != INVENTORY_DIGEST or canonical["inventoryDigest"] != INVENTORY_DIGEST:
        raise ReviewError("digest")
    if protocol_digest() != PROTOCOL_DIGEST or canonical["protocolDigest"] != PROTOCOL_DIGEST:
        raise ReviewError("digest")
    if closure_digest() != CLOSURE_DIGEST or canonical["closureDigest"] != CLOSURE_DIGEST:
        raise ReviewError("digest")
    if canonical["identityDigest"] != PREFLIGHT_IDENTITY_DIGEST:
        raise ReviewError("digest")
    if canonical["correctedCheckpointDigest"] != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if plan["oldPlan"]["planDigest"] != OLD_PLAN_DIGEST:
        raise ReviewError("old-plan")
    if plan["oldPlan"]["status"] != "consumed" or plan["oldPlan"]["reusable"] is not False:
        raise ReviewError("old-plan")
    if plan["oldPlan"]["historicalRecordModified"] is not False:
        raise ReviewError("old-plan")
    if canonical["oldPlanDigest"] != OLD_PLAN_DIGEST or canonical["oldPlanReusable"] is not False:
        raise ReviewError("old-plan")
    if canonical["oldPlanStatus"] != "consumed":
        raise ReviewError("old-plan")
    if plan["operatorApproval"] != "not-issued" or plan["payloadTransferAuthorized"] is not False:
        raise ReviewError("approval")
    if canonical["operatorApproval"] != "not-issued" or canonical["attemptId"] != "not-issued":
        raise ReviewError("approval")
    if canonical["payloadBodyBytesAccepted"] != 0 or canonical["rootsCreated"] is not False:
        raise ReviewError("payload")
    if canonical["hostEvidenceCommitted"] is not False:
        raise ReviewError("host-evidence")


def _require_recorded(document: Mapping[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["preflightStatus"] != PREFLIGHT_STATUS:
        raise ReviewError("verdict")
    if document["currentState"] != CURRENT_STATE or document["sessionId"] != SESSION_ID:
        raise ReviewError("verdict")
    if document["decidingGate"] != DECIDING_GATE:
        raise ReviewError("verdict")
    if tuple(document["failureCodes"]) != FAILURE_CODES:
        raise ReviewError("verdict")
    if document["reviewDate"] != REVIEW_DATE or document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise ReviewError("review")
    if document["reviewStatus"] != REVIEW_STATUS:
        raise ReviewError("review")
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise ReviewError("approval")
    if (
        document["payloadTransferAuthorized"] is not False
        or document["acquisitionAuthorized"] is not False
    ):
        raise ReviewError("approval")
    if (
        document["attemptConsumed"] is not False
        or document["tasksFourThroughEightExecuted"] is not False
    ):
        raise ReviewError("attempt")
    if document["payloadBodyBytesAccepted"] != 0 or document["payloadBytesTransferred"] != 0:
        raise ReviewError("payload")
    if document["rootsCreated"] is not False or document["externalRootCreated"] is not False:
        raise ReviewError("root")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise ReviewError("execution")
    if document["runInvoked"] is not False or document["candidateExecuted"] is not False:
        raise ReviewError("execution")
    if document["freshRuntimeAcquired"] is not False:
        raise ReviewError("runtime")
    if document["empiricalScreenPassed"] is not False or document["weightedScore"] is not None:
        raise ReviewError("authority")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise ReviewError("authority")
    if document["comparisonWinner"] is not None or document["productionReady"] is not False:
        raise ReviewError("authority")
    if (
        document["preflightRerunAuthorized"] is not False
        or document["automaticRetryAuthorized"] is not False
    ):
        raise ReviewError("retry")
    if document["replacementAttemptAuthorized"] is not False:
        raise ReviewError("retry")
    if document["operatorCheckpoint"]["canReceiveOperatorApproval"] is not False:
        raise ReviewError("approval")
    if document["candidateRoutes"]["status"] != "passed":
        raise ReviewError("route")
    if document["candidateRoutes"]["acceptedBodyBytes"] != 0:
        raise ReviewError("route")
    if document["runtimeRouteEvidence"]["routeResult"] != "route-class-mismatch":
        raise ReviewError("runtime")
    if document["runtimeRouteEvidence"]["metadataResult"] != "terminal-status":
        raise ReviewError("runtime")


def _ancestry(canonical: Mapping[str, Any], plan: Mapping[str, Any]) -> dict[str, Any]:
    identity = plan["candidateIdentity"]
    return {
        "authorityCommit": AUTHORITY_COMMIT,
        "authorityParent": AUTHORITY_PARENT,
        "correctedCheckpointDigest": CHECKPOINT_DIGEST,
        "historicalIntegrityDigest": HISTORICAL_INTEGRITY_DIGEST,
        "inventoryDigest": INVENTORY_DIGEST,
        "oldPlanDigest": OLD_PLAN_DIGEST,
        "oldPlanReusable": False,
        "oldPlanStatus": "consumed",
        "originMain": ORIGIN_MAIN,
        "planDigest": PLAN_DIGEST,
        "preflightIdentityDigest": canonical["identityDigest"],
        "protocolDigest": PROTOCOL_DIGEST,
        "repository": identity["repository"],
        "revision": identity["revision"],
        "routeEvidenceDigest": ROUTE_EVIDENCE_DIGEST,
        "runtimeDurabilityDigest": RUNTIME_DURABILITY_DIGEST,
        "track12fReviewDigest": TRACK12F_REVIEW_DIGEST,
    }


def _candidate_routes(evidence: Mapping[str, Any]) -> dict[str, Any]:
    inventory = required_files()
    evidence_paths = [str(item["path"]) for item in evidence["files"]]
    inventory_paths = [str(item["path"]) for item in inventory]
    if evidence_paths != inventory_paths or inventory_paths != list(_PATHS):
        raise ReviewError("route")
    rows = [
        _one_route(evidence_row, inventory_row)
        for evidence_row, inventory_row in zip(evidence["files"], inventory, strict=True)
    ]
    lfs = [row for row in rows if row["routeClass"] == "lfs-payload"]
    git = [row for row in rows if row["routeClass"] == "git-metadata"]
    if len(lfs) != 3 or len(git) != 5:
        raise ReviewError("route")
    if any(
        row["terminalHost"] != "us.aws.cdn.hf.co" or row["statusSequence"] != [302, 200]
        for row in lfs
    ):
        raise ReviewError("route")
    if any(
        row["terminalHost"] != "huggingface.co" or row["statusSequence"] != [307, 200]
        for row in git
    ):
        raise ReviewError("route")
    if sum(int(row["bodyBytesAccepted"]) for row in rows) != 0:
        raise ReviewError("payload")
    return {
        "acceptedBodyBytes": 0,
        "contentLengthsExact": True,
        "failureCount": 0,
        "files": rows,
        "gitMetadataCount": 5,
        "identitiesExact": True,
        "lfsPayloadCount": 3,
        "routeRecordSource": "canonical-preflight-bound-route-evidence",
        "signedQueryPersisted": False,
        "status": "passed",
    }


def _one_route(row: Mapping[str, Any], inventory: Mapping[str, Any]) -> dict[str, Any]:
    if row["result"] != "ok" or row["bodyBytesAccepted"] != 0:
        raise ReviewError("route")
    if row["contentLengthMatches"] is not True or row["acceptRanges"] != "bytes":
        raise ReviewError("route")
    if int(row["contentLength"]) != int(inventory["expectedBytes"]):
        raise ReviewError("route")
    if int(row["terminalStatus"]) != 200:
        raise ReviewError("route")
    linked = row["linkedIdentity"]
    if not isinstance(linked, dict):
        raise ReviewError("route")
    value = str(linked["value"])
    upstream = inventory["upstreamSha256"]
    if isinstance(upstream, str) and upstream == value:
        raise ReviewError("etag")
    origin = _endpoint(row["origin"])
    terminal = _endpoint(row["terminal"])
    if origin["queryShape"] != "absent" or origin["host"] != "huggingface.co":
        raise ReviewError("route")
    if origin["scheme"] != "https":
        raise ReviewError("route")
    route_class = str(row["routeClass"])
    if route_class == "lfs-payload" and terminal["queryShape"] != "signed-redacted":
        raise ReviewError("query")
    if route_class == "git-metadata" and terminal["queryShape"] != "non-credential-etag-binding":
        raise ReviewError("query")
    if route_class not in {"lfs-payload", "git-metadata"}:
        raise ReviewError("route")
    return {
        "acceptRanges": "bytes",
        "bodyBytesAccepted": 0,
        "contentLength": int(row["contentLength"]),
        "contentLengthMatches": True,
        "failureCodes": [],
        "identityMatches": True,
        "linkedIdentity": value,
        "origin": origin,
        "path": str(row["path"]),
        "result": "ok",
        "routeClass": route_class,
        "signedQueryPersisted": False,
        "statusSequence": [int(item) for item in row["statusSequence"]],
        "terminal": terminal,
        "terminalHost": str(row["terminalHost"]),
    }


def _endpoint(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ReviewError("route")
    if any(key not in value for key in _ENDPOINT_KEYS):
        raise ReviewError("route")
    return {key: value[key] for key in _ENDPOINT_KEYS}


def _expected_runtime(canonical: Mapping[str, Any]) -> dict[str, Any]:
    allowlist = load_acquisition_allowlist()
    acquisition = load_acquisition_plan()
    package = str(acquisition["runtimePackageFileName"])
    rows = [row for row in allowlist["redirectObservations"] if str(row["artifact"]) == package]
    if len(rows) != 1:
        raise ReviewError("runtime")
    row = rows[0]
    hops = list(row["hops"])
    if len(hops) != 2:
        raise ReviewError("runtime")
    if int(row["observedBytes"]) != EXPECTED_ARCHIVE_BYTES:
        raise ReviewError("runtime")
    if int(canonical["runtimeArchiveBytes"]) != EXPECTED_ARCHIVE_BYTES:
        raise ReviewError("runtime")
    if str(acquisition["runtimePackagePublishedSha256"]) != ARCHIVE_SHA256:
        raise ReviewError("runtime")
    if canonical["runtimeArchiveSha256"] != ARCHIVE_SHA256:
        raise ReviewError("runtime")
    origin = hops[0]
    terminal = hops[1]
    if str(origin["host"]) != "github.com" or int(origin["status"]) != 302:
        raise ReviewError("runtime")
    if str(terminal["host"]) != "release-assets.githubusercontent.com":
        raise ReviewError("runtime")
    if int(terminal["status"]) != 200 or str(row["finalHost"]) != str(terminal["host"]):
        raise ReviewError("runtime")
    return {
        "expectedArchiveBytes": EXPECTED_ARCHIVE_BYTES,
        "expectedOriginHost": "github.com",
        "expectedOriginStatus": 302,
        "expectedTerminalHost": "release-assets.githubusercontent.com",
        "expectedTerminalStatus": 200,
    }


def _runtime_route(canonical: Mapping[str, Any]) -> dict[str, Any]:
    expected = _expected_runtime(canonical)
    return {
        **expected,
        "archiveByteDigestVerified": False,
        "archiveOrigin": "github.com",
        "bodyBytesAccepted": 0,
        "metadataResult": "terminal-status",
        "observedArchiveHeadStatus": OBSERVED_ARCHIVE_STATUS,
        "observedContentLength": OBSERVED_CONTENT_LENGTH,
        "observedTerminalRoute": "absent",
        "releasePageHeadStatus": RELEASE_PAGE_STATUS,
        "routeResult": "route-class-mismatch",
    }


def _ancillary() -> dict[str, Any]:
    return {
        "curlUserAgent": "curl/8.5.0",
        "curlUserAgentRetry": "same-404-results",
        "githubRootStatus": 200,
        "recordedInCheckpoint": False,
        "source": "execution-record-accepted-by-this-review",
    }


def _interpretation() -> dict[str, Any]:
    return {
        "alternateSource": "not-authorized",
        "bodyAcceptingRequest": "not-authorized",
        "headResult": "does-not-prove-permanent-absence",
        "historicalRuntimeReuse": "not-authorized",
        "routeConclusion": "sealed-zero-body-route-not-established",
        "runtimeVersionChange": "not-authorized",
        "stop": "before-attempt-issuance-and-transfer",
    }


def _operator_checkpoint() -> dict[str, Any]:
    return {
        "approvable": False,
        "canReceiveOperatorApproval": False,
        "digest": LOCAL_CHECKPOINT_DIGEST,
        "existsAsFailedEvidence": True,
    }


def _historical() -> dict[str, Any]:
    return {
        "cleanupIncludesHistoricalRoots": False,
        "evidenceManifestDigest": EVIDENCE_MANIFEST_DIGEST,
        "evidenceSeals": "matched",
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
        "historicalWriteAuthority": False,
        "mutationPerformed": False,
        "payloadManifest": "matched",
        "payloadManifestDigest": PAYLOAD_MANIFEST_DIGEST,
    }


def _storage(canonical: Mapping[str, Any]) -> dict[str, Any]:
    if int(canonical["freeSpaceFloorBytes"]) != FREE_SPACE_FLOOR_BYTES:
        raise ReviewError("storage")
    if int(canonical["freshRuntimeStagingBytes"]) != FRESH_RUNTIME_STAGING_BYTES:
        raise ReviewError("storage")
    if int(canonical["reserveBytes"]) != RESERVE_BYTES:
        raise ReviewError("storage")
    if int(canonical["requiredFreeBytes"]) != REQUIRED_FREE_BYTES:
        raise ReviewError("storage")
    if REQUIRED_FREE_BYTES != FREE_SPACE_FLOOR_BYTES + FRESH_RUNTIME_STAGING_BYTES + RESERVE_BYTES:
        raise ReviewError("storage")
    return {
        "actualFreeBytes": ACTUAL_FREE_BYTES,
        "correctedCandidateFloorBytes": FREE_SPACE_FLOOR_BYTES,
        "filesystemType": "ext4",
        "fourRootSameDeviceProof": "not-performed",
        "freeSpaceStatus": "meets-floor",
        "freshRuntimeStagingBytes": FRESH_RUNTIME_STAGING_BYTES,
        "outsideGit": True,
        "outsideSiblingRepositories": True,
        "proposedRootsIssued": False,
        "requiredFreeBytes": REQUIRED_FREE_BYTES,
        "reserveBytes": RESERVE_BYTES,
        "rootsCreated": False,
        "sameDevice": True,
        "sameDeviceScope": "parent-level-observation",
        "symlinkFree": True,
    }


def _runtime_identity(canonical: Mapping[str, Any], runtime: Mapping[str, Any]) -> dict[str, Any]:
    if canonical["runtimeLibrary"] != LIBRARY_NAME:
        raise ReviewError("runtime")
    if canonical["runtimeLibrarySha256"] != LIBRARY_SHA256:
        raise ReviewError("runtime")
    if canonical["runtimeVersion"] != "v1.31.1" or runtime["runtimeVersion"] != "v1.31.1":
        raise ReviewError("runtime")
    if runtime["provider"] != "CPUExecutionProvider":
        raise ReviewError("runtime")
    if runtime["decision"] != "fresh-digest-identical-runtime-required":
        raise ReviewError("runtime")
    if (
        runtime["selectedForReuse"] is not False
        or canonical["historicalRuntimeReused"] is not False
    ):
        raise ReviewError("runtime")
    if (
        canonical["archiveDigestVerified"] is not False
        or canonical["freshRuntimeRequired"] is not True
    ):
        raise ReviewError("runtime")
    return {
        "archiveSha256": ARCHIVE_SHA256,
        "dependencyClosure": CLOSURE_DIGEST,
        "freshRuntimeAcquired": False,
        "historicalRuntimeReused": False,
        "library": LIBRARY_NAME,
        "librarySha256": LIBRARY_SHA256,
        "provider": "CPUExecutionProvider",
        "version": "v1.31.1",
    }


def _require_checkpoint_body(loaded: Mapping[str, Any], document: Mapping[str, Any]) -> None:
    if loaded.get("identityDigest") != document["preflightIdentityDigest"]:
        raise ReviewError("checkpoint")
    if loaded.get("failureCodes") != list(FAILURE_CODES):
        raise ReviewError("checkpoint")
    if loaded.get("preflightStatus") != PREFLIGHT_STATUS:
        raise ReviewError("checkpoint")
    if loaded.get("currentState") != CURRENT_STATE:
        raise ReviewError("checkpoint")
    if loaded.get("attemptId") != "not-issued" or loaded.get("attemptConsumed") is not False:
        raise ReviewError("checkpoint")
    if loaded.get("operatorApproval") != "not-issued":
        raise ReviewError("checkpoint")
    if loaded.get("payloadBodyBytesAccepted") != 0 or loaded.get("payloadBytesTransferred") != 0:
        raise ReviewError("checkpoint")
    if loaded.get("rootsCreated") is not False or loaded.get("externalRootCreated") is not False:
        raise ReviewError("checkpoint")
    if loaded.get("graphLoaded") is not False or loaded.get("modelSessionCreated") is not False:
        raise ReviewError("checkpoint")
    if loaded.get("runInvoked") is not False or loaded.get("signedQueryPersisted") is not False:
        raise ReviewError("checkpoint")
    routes = loaded.get("candidateRoutes")
    if not isinstance(routes, dict):
        raise ReviewError("route")
    if (
        routes.get("status") != "passed"
        or routes.get("failures")
        or routes.get("bodyBytesAccepted") != 0
    ):
        raise ReviewError("route")
    if routes.get("signedQueryPersisted") is not False:
        raise ReviewError("route")
    files = routes.get("files")
    if not isinstance(files, list):
        raise ReviewError("route")
    observed = [_checkpoint_route(row) for row in files]
    if observed != document["candidateRoutes"]["files"]:
        raise ReviewError("route")
    _require_checkpoint_runtime(loaded.get("runtimeRoutes"))
    _require_checkpoint_historical(loaded.get("historical"))
    _require_checkpoint_storage(loaded.get("storage"))
    authority = loaded.get("authority")
    if not isinstance(authority, dict):
        raise ReviewError("ancestry")
    if authority.get("authorityCommit") != AUTHORITY_COMMIT:
        raise ReviewError("ancestry")
    if authority.get("authorityParent") != AUTHORITY_PARENT:
        raise ReviewError("ancestry")
    if authority.get("originMain") != ORIGIN_MAIN or authority.get("status") != "passed":
        raise ReviewError("ancestry")


def _checkpoint_route(row: object) -> dict[str, Any]:
    if not isinstance(row, dict):
        raise ReviewError("route")
    if row.get("result") != "ok" or row.get("failureCodes") not in ([], ()):
        raise ReviewError("route")
    if row.get("identityMatches") is not True or row.get("contentLengthMatches") is not True:
        raise ReviewError("route")
    if row.get("signedQueryPersisted") is not False or row.get("bodyBytesAccepted") != 0:
        raise ReviewError("route")
    linked = row.get("linkedIdentity")
    if not isinstance(linked, str):
        raise ReviewError("route")
    return {
        "acceptRanges": row.get("acceptRanges"),
        "bodyBytesAccepted": 0,
        "contentLength": int(row["contentLength"]),
        "contentLengthMatches": True,
        "failureCodes": [],
        "identityMatches": True,
        "linkedIdentity": linked,
        "origin": _endpoint(row.get("origin")),
        "path": str(row.get("path")),
        "result": "ok",
        "routeClass": str(row.get("routeClass")),
        "signedQueryPersisted": False,
        "statusSequence": [int(item) for item in row["statusSequence"]],
        "terminal": _endpoint(row.get("terminal")),
        "terminalHost": str(row.get("terminalHost")),
    }


def _require_checkpoint_runtime(runtime: object) -> None:
    if not isinstance(runtime, dict):
        raise ReviewError("runtime")
    if runtime.get("status") != "failed" or runtime.get("bodyBytesAccepted") != 0:
        raise ReviewError("runtime")
    if runtime.get("failures") != list(FAILURE_CODES):
        raise ReviewError("runtime")
    archive = runtime.get("archive")
    metadata = runtime.get("metadata")
    if not isinstance(archive, dict) or not isinstance(metadata, dict):
        raise ReviewError("runtime")
    if archive.get("statusSequence") != [OBSERVED_ARCHIVE_STATUS]:
        raise ReviewError("runtime")
    if archive.get("contentLength") != OBSERVED_CONTENT_LENGTH:
        raise ReviewError("runtime")
    if archive.get("terminal") is not None or archive.get("terminalHost") is not None:
        raise ReviewError("runtime")
    if (
        archive.get("result") != "route-class-mismatch"
        or archive.get("byteDigestVerified") is not False
    ):
        raise ReviewError("runtime")
    if archive.get("bodyBytesAccepted") != 0:
        raise ReviewError("runtime")
    origin = archive.get("origin")
    if not isinstance(origin, dict) or origin.get("host") != "github.com":
        raise ReviewError("runtime")
    if metadata.get("statusSequence") != [RELEASE_PAGE_STATUS]:
        raise ReviewError("runtime")
    if metadata.get("result") != "terminal-status" or metadata.get("terminalHost") != "github.com":
        raise ReviewError("runtime")
    if metadata.get("bodyBytesAccepted") != 0 or metadata.get("contentLength") is not None:
        raise ReviewError("runtime")


def _require_checkpoint_historical(historical: object) -> None:
    if not isinstance(historical, dict):
        raise ReviewError("manifest")
    if historical.get("payloadManifestDigest") != PAYLOAD_MANIFEST_DIGEST:
        raise ReviewError("manifest")
    if (
        historical.get("payloadUnchanged") is not True
        or historical.get("evidenceSealsMatch") is not True
    ):
        raise ReviewError("manifest")
    if historical.get("evidenceManifestDigest") != EVIDENCE_MANIFEST_DIGEST:
        raise ReviewError("manifest")
    if historical.get("mutationPerformed") is not False:
        raise ReviewError("manifest")
    if historical.get("historicalCandidateMounted") is not False:
        raise ReviewError("manifest")
    if historical.get("historicalRuntimeReused") is not False:
        raise ReviewError("manifest")
    if historical.get("historicalWriteAuthority") is not False:
        raise ReviewError("manifest")
    if historical.get("cleanupIncludesHistoricalRoots") is not False:
        raise ReviewError("manifest")


def _require_checkpoint_storage(storage: object) -> None:
    if not isinstance(storage, dict):
        raise ReviewError("storage")
    if storage.get("actualFreeBytes") != ACTUAL_FREE_BYTES:
        raise ReviewError("storage")
    if storage.get("filesystemType") != "ext4" or storage.get("freeSpaceStatus") != "meets-floor":
        raise ReviewError("storage")
    if storage.get("sameDevice") is not True or storage.get("proposedRootsIssued") is not False:
        raise ReviewError("storage")
    if storage.get("proposedRoots") or storage.get("rootsCreated") is not False:
        raise ReviewError("storage")
    if storage.get("outsideGit") is not True or storage.get("outsideSiblings") is not True:
        raise ReviewError("storage")
    if storage.get("symlinkFree") is not True:
        raise ReviewError("storage")
    if storage.get("requiredFreeBytes") != REQUIRED_FREE_BYTES:
        raise ReviewError("storage")
    if storage.get("freeSpaceFloorBytes") != FREE_SPACE_FLOOR_BYTES:
        raise ReviewError("storage")
    if storage.get("freshRuntimeStagingBytes") != FRESH_RUNTIME_STAGING_BYTES:
        raise ReviewError("storage")
    if storage.get("reserveBytes") != RESERVE_BYTES:
        raise ReviewError("storage")


def _document_copy(encoded: str) -> dict[str, Any]:
    """Return a fresh document so a caller cannot mutate the cached body."""
    loaded = json.loads(encoded)
    if not isinstance(loaded, dict):
        raise ReviewError("review-drift")
    return loaded


@lru_cache(maxsize=1)
def _assemble_track12g_json() -> str:
    return canonical_dumps(_assemble_track12g_body())


@lru_cache(maxsize=1)
def _build_track12g_json() -> str:
    return canonical_dumps(_build_track12g_body())


def assemble_track12g_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    return _document_copy(_assemble_track12g_json())


def build_track12g_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    return _document_copy(_build_track12g_json())
