"""Principal Architect acceptance of the Track 12E preflight failure.

The review reads sealed records and the recorded host result. It does not
contact a network, transfer a payload, create a root, load a graph, create a
session, call Run, or change the route policy.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_operator_checkpoint import (
    load_acquisition_operator_checkpoint,
)
from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.official_source_evidence import authority_fields
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import closure_digest
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    frozen_authority,
    load_smollm3_acquisition_plan,
    reject_sensitive,
    required_files,
)
from patchpilot_intelligence_evals.track12d_implementation_review import (
    CHECKPOINT_DIGEST as _TRACK12D_CHECKPOINT_DIGEST,
)
from patchpilot_intelligence_evals.track12d_implementation_review import (
    PLAN_DIGEST as _TRACK12D_PLAN_DIGEST,
)
from patchpilot_intelligence_evals.track12d_implementation_review import (
    PROTOCOL_DIGEST as _TRACK12D_PROTOCOL_DIGEST,
)
from patchpilot_intelligence_evals.track12d_implementation_review import (
    load_track12d_implementation_review,
)

PLAN_DIGEST = _TRACK12D_PLAN_DIGEST
CHECKPOINT_DIGEST = _TRACK12D_CHECKPOINT_DIGEST
PROTOCOL_DIGEST = _TRACK12D_PROTOCOL_DIGEST

SCHEMA_NAME = "track12e-implementation-review"
_RECORD = Path("candidates/authorization/track12e-implementation-review.json")
VERDICT = "PREFLIGHT FAILED"
REVIEW_DATE = "2026-12-05"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
SESSION_ID = "intelligence-track-12e"
PREFLIGHT_STATUS = "failed"
CURRENT_STATE = "preflight-failed"
LOCAL_CHECKPOINT_DIGEST = "2d712d15ef091510f885b4f93d6c10225d5f9aa04aa7fd979d2be6b483b80550"
TRACK12D_REVIEW_DIGEST = "c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199"
INVENTORY_DIGEST = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
CLOSURE_DIGEST = "7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd"
FAILURE_CODES = ("delivery-host", "redirect-loop", "historical-root-writable")
LFS_FILES = ("onnx/model_q4.onnx", "onnx/model_q4.onnx_data", "tokenizer.json")
METADATA_FILES = (
    "tokenizer_config.json",
    "chat_template.jinja",
    "config.json",
    "special_tokens_map.json",
    "generation_config.json",
)
ACTUAL_FREE_BYTES = 1_409_849_470_976
FREE_SPACE_FLOOR_BYTES = 7_614_409_548
RUNTIME_ATTEMPT_ID = "rp-c2fe1c88f694fc1e"
CANDIDATE_ATTEMPT_ID = "cd-20b7ceee37a62cba"
_SCOPE = (
    "This acceptance records the Track 12E preflight failure as a valid "
    "fail-closed result. It does not authorize operator approval, payload "
    "transfer, an attempt id, an external root, a graph load, a model session, "
    "Run, a route-policy change, a replacement plan, candidate selection, "
    "calibration, or production use."
)
_ROUTE_ROWS: tuple[dict[str, Any], ...] = (
    {
        "acceptRanges": "bytes",
        "authorizer": "accepted",
        "authorizerCode": "ok",
        "bodyBytesAccepted": 0,
        "contentLength": 300_023,
        "contentLengthMatches": True,
        "deliveryHost": "us.aws.cdn.hf.co",
        "deliveryStatus": 200,
        "initialStatus": 302,
        "path": "onnx/model_q4.onnx",
        "redirectCount": 1,
        "routeClass": "lfs",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "accepted",
        "authorizerCode": "ok",
        "bodyBytesAccepted": 0,
        "contentLength": 2_842_501_120,
        "contentLengthMatches": True,
        "deliveryHost": "us.aws.cdn.hf.co",
        "deliveryStatus": 200,
        "initialStatus": 302,
        "path": "onnx/model_q4.onnx_data",
        "redirectCount": 1,
        "routeClass": "lfs",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "accepted",
        "authorizerCode": "ok",
        "bodyBytesAccepted": 0,
        "contentLength": 11_574_059,
        "contentLengthMatches": True,
        "deliveryHost": "us.aws.cdn.hf.co",
        "deliveryStatus": 200,
        "initialStatus": 302,
        "path": "tokenizer.json",
        "redirectCount": 1,
        "routeClass": "lfs",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "rejected",
        "authorizerCode": "redirect-loop",
        "bodyBytesAccepted": 0,
        "contentLength": 56_919,
        "contentLengthMatches": True,
        "deliveryHost": "huggingface.co",
        "deliveryStatus": 200,
        "initialStatus": 307,
        "path": "tokenizer_config.json",
        "redirectCount": 1,
        "routeClass": "git-metadata",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "rejected",
        "authorizerCode": "redirect-loop",
        "bodyBytesAccepted": 0,
        "contentLength": 5_575,
        "contentLengthMatches": True,
        "deliveryHost": "huggingface.co",
        "deliveryStatus": 200,
        "initialStatus": 307,
        "path": "chat_template.jinja",
        "redirectCount": 1,
        "routeClass": "git-metadata",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "rejected",
        "authorizerCode": "redirect-loop",
        "bodyBytesAccepted": 0,
        "contentLength": 2_056,
        "contentLengthMatches": True,
        "deliveryHost": "huggingface.co",
        "deliveryStatus": 200,
        "initialStatus": 307,
        "path": "config.json",
        "redirectCount": 1,
        "routeClass": "git-metadata",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "rejected",
        "authorizerCode": "redirect-loop",
        "bodyBytesAccepted": 0,
        "contentLength": 289,
        "contentLengthMatches": True,
        "deliveryHost": "huggingface.co",
        "deliveryStatus": 200,
        "initialStatus": 307,
        "path": "special_tokens_map.json",
        "redirectCount": 1,
        "routeClass": "git-metadata",
    },
    {
        "acceptRanges": "bytes",
        "authorizer": "rejected",
        "authorizerCode": "redirect-loop",
        "bodyBytesAccepted": 0,
        "contentLength": 182,
        "contentLengthMatches": True,
        "deliveryHost": "huggingface.co",
        "deliveryStatus": 200,
        "initialStatus": 307,
        "path": "generation_config.json",
        "redirectCount": 1,
        "routeClass": "git-metadata",
    },
)


class ReviewError(ValueError):
    """A Track 12E review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_track12e_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    plan = load_smollm3_acquisition_plan()
    checkpoint = load_acquisition_operator_checkpoint()
    review = load_track12d_implementation_review()
    _require_sources(plan, checkpoint, review)
    document: dict[str, Any] = {**authority_fields(), **frozen_authority()}
    document.update(
        {
            "acquisitionDisposition": CURRENT_STATE,
            "actualFreeBytes": ACTUAL_FREE_BYTES,
            "architecturalResidual": _residual(),
            "attemptConsumed": False,
            "attemptId": "not-issued",
            "attemptIdIssued": False,
            "authorizedScope": _SCOPE,
            "currentState": CURRENT_STATE,
            "deliveryEvidence": _delivery(),
            "externalRootCreated": False,
            "failureCodes": list(FAILURE_CODES),
            "governingDigestsMatched": True,
            "historicalRootEvidence": _historical(),
            "inventory": _inventory(),
            "inventoryDigest": INVENTORY_DIGEST,
            "inventoryFileCount": 8,
            "localCheckpointDigest": LOCAL_CHECKPOINT_DIGEST,
            "logicalBytes": 2_854_440_223,
            "metadataFiles": list(METADATA_FILES),
            "payloadBodyBytesAccepted": 0,
            "planDigest": PLAN_DIGEST,
            "postApprovalPhase": "not-applicable",
            "preflightStatus": PREFLIGHT_STATUS,
            "protocolDigest": PROTOCOL_DIGEST,
            "replacementAttemptAuthorized": False,
            "replacementPlanDigest": "not-issued",
            "retryAuthorized": False,
            "reviewAuthority": REVIEW_AUTHORITY,
            "reviewDate": REVIEW_DATE,
            "reviewStatus": REVIEW_STATUS,
            "routeEvidence": [dict(row) for row in _ROUTE_ROWS],
            "routeInterpretation": _interpretation(),
            "runtimeEvidence": _runtime(),
            "schemaVersion": "1.0.0",
            "sessionId": SESSION_ID,
            "storageEvidence": _storage(),
            "tasksFourThroughEightExecuted": False,
            "track12dCheckpointDigest": CHECKPOINT_DIGEST,
            "track12dReviewDigest": TRACK12D_REVIEW_DIGEST,
            "verdict": VERDICT,
        }
    )
    _require_recorded(document)
    return document


def build_track12e_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12e_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12e_review(document)
    return document


def seal_track12e_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12e_implementation_review())
    require_track12e_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12e_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12e_implementation_review_uncached, root)


def _load_track12e_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12e_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12e_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12e_implementation_review():
        raise ReviewError("review-drift")
    _require_recorded(document)
    if sealed and document.get("reviewDigest") != review_digest(document):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12E implementation review",
        seal_track12e_implementation_review(),
    )


def _require_sources(
    plan: dict[str, Any],
    checkpoint: dict[str, Any],
    review: dict[str, Any],
) -> None:
    if plan["planDigest"] != PLAN_DIGEST or checkpoint["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if sha256_text(canonical_dumps({k: v for k, v in plan.items() if k != "planDigest"})) != (
        PLAN_DIGEST
    ):
        raise ReviewError("digest")
    unsigned = {key: value for key, value in checkpoint.items() if key != "checkpointDigest"}
    if sha256_text(canonical_dumps(unsigned)) != CHECKPOINT_DIGEST:
        raise ReviewError("digest")
    if review["reviewDigest"] != TRACK12D_REVIEW_DIGEST or review_digest(review) != (
        TRACK12D_REVIEW_DIGEST
    ):
        raise ReviewError("digest")
    if protocol_digest() != PROTOCOL_DIGEST or plan["protocol"]["protocolDigest"] != (
        PROTOCOL_DIGEST
    ):
        raise ReviewError("protocol")
    if inventory_digest() != INVENTORY_DIGEST or closure_digest() != CLOSURE_DIGEST:
        raise ReviewError("digest")
    if plan["operatorApproval"] != "not-issued" or plan["payloadTransferAuthorized"] is not False:
        raise ReviewError("approval")
    if plan["acquisitionAuthorized"] is not False or checkpoint["externalRootCreated"] is not False:
        raise ReviewError("approval")
    files = required_files()
    total = sum(int(item["expectedBytes"]) for item in files)
    if len(files) != 8 or total != 2_854_440_223:
        raise ReviewError("inventory")


def _require_recorded(document: dict[str, Any]) -> None:
    if document["verdict"] != VERDICT or document["preflightStatus"] != PREFLIGHT_STATUS:
        raise ReviewError("verdict")
    if document["currentState"] != CURRENT_STATE or document["sessionId"] != SESSION_ID:
        raise ReviewError("verdict")
    if document["reviewDate"] != REVIEW_DATE or document["reviewAuthority"] != REVIEW_AUTHORITY:
        raise ReviewError("review")
    if document["reviewStatus"] != REVIEW_STATUS:
        raise ReviewError("review")
    if document["localCheckpointDigest"] != LOCAL_CHECKPOINT_DIGEST:
        raise ReviewError("checkpoint")
    if tuple(document["failureCodes"]) != FAILURE_CODES:
        raise ReviewError("failure")
    if document["operatorApproval"] != "not-issued":
        raise ReviewError("approval")
    if document["payloadTransferAuthorized"] is not False:
        raise ReviewError("approval")
    if document["acquisitionAuthorized"] is not False or document["attemptId"] != "not-issued":
        raise ReviewError("approval")
    if document["attemptConsumed"] is not False or document["attemptIdIssued"] is not False:
        raise ReviewError("attempt")
    if document["externalRootCreated"] is not False or document["payloadBodyBytesAccepted"] != 0:
        raise ReviewError("payload")
    if document["payloadBytesTransferred"] != 0 or document["graphLoaded"] is not False:
        raise ReviewError("payload")
    if document["modelSessionCreated"] is not False or document["runInvoked"] is not False:
        raise ReviewError("execution")
    if document["candidateExecuted"] is not False or document["empiricalScreenPassed"] is not False:
        raise ReviewError("frozen")
    if document["weightedScore"] is not None or document["selectionOutcome"] != "no-selection":
        raise ReviewError("frozen")
    if document["calibrationStatus"] != "not-approved" or document["comparisonWinner"] is not None:
        raise ReviewError("frozen")
    if document["productionReady"] is not False or document["governingDigestsMatched"] is not True:
        raise ReviewError("frozen")
    if document["tasksFourThroughEightExecuted"] is not False:
        raise ReviewError("tasks")
    if document["postApprovalPhase"] != "not-applicable":
        raise ReviewError("tasks")
    if document["retryAuthorized"] is not False:
        raise ReviewError("retry")
    if document["replacementAttemptAuthorized"] is not False:
        raise ReviewError("retry")
    if document["replacementPlanDigest"] != "not-issued":
        raise ReviewError("retry")
    _require_route(document["routeEvidence"])
    if tuple(document["metadataFiles"]) != METADATA_FILES:
        raise ReviewError("route")
    storage = document["storageEvidence"]
    if storage["actualFreeBytes"] != ACTUAL_FREE_BYTES:
        raise ReviewError("storage")
    if storage["requiredFloorBytes"] != FREE_SPACE_FLOOR_BYTES:
        raise ReviewError("storage")
    if storage["deviceIdentity"] != "observed-locally-not-canonical-authority":
        raise ReviewError("storage")
    if storage["freeSpaceStatus"] != "meets-floor" or storage["rootsCreated"] is not False:
        raise ReviewError("storage")
    if storage["proposedRootsIssued"] is not False or storage["sameDevice"] is not True:
        raise ReviewError("storage")
    runtime = document["runtimeEvidence"]
    if runtime["closureDigest"] != CLOSURE_DIGEST or runtime["closureMatched"] is not True:
        raise ReviewError("runtime")
    if runtime["runtimeAttemptId"] != RUNTIME_ATTEMPT_ID:
        raise ReviewError("runtime")
    if runtime["candidateAttemptId"] != CANDIDATE_ATTEMPT_ID:
        raise ReviewError("runtime")
    if runtime["sessionCreated"] is not False or runtime["runInvoked"] is not False:
        raise ReviewError("runtime")
    if runtime["providerPlugin"] != "absent":
        raise ReviewError("runtime")
    historical = document["historicalRootEvidence"]
    if historical["writableDirectories"] != 13 or historical["writableRejectionRecords"] != 2:
        raise ReviewError("historical")
    if historical["writableJournalsSealsOrReceipts"] != 6:
        raise ReviewError("historical")
    if historical["retainedPayloadFilesHaveWriteBit"] is not False:
        raise ReviewError("historical")
    if historical["mutationPerformed"] is not False:
        raise ReviewError("historical")
    if historical["permissionsChanged"] is not False:
        raise ReviewError("historical")
    if historical["preflightClassification"] != "historical-root-writable":
        raise ReviewError("historical")
    if document["architecturalResidual"]["policyCorrectionInTrack12e"] is not False:
        raise ReviewError("residual")
    if sum(int(item["expectedBytes"]) for item in document["inventory"]) != 2_854_440_223:
        raise ReviewError("inventory")


def _require_route(rows: list[dict[str, Any]]) -> None:
    files = required_files()
    if [row["path"] for row in rows] != [str(item["path"]) for item in files]:
        raise ReviewError("route")
    lengths = [int(row["contentLength"]) for row in rows]
    expected = [int(item["expectedBytes"]) for item in files]
    if lengths != expected:
        raise ReviewError("route")
    if sum(int(row["bodyBytesAccepted"]) for row in rows) != 0:
        raise ReviewError("payload")
    lfs = [row for row in rows if row["routeClass"] == "lfs"]
    metadata = [row for row in rows if row["routeClass"] == "git-metadata"]
    if tuple(row["path"] for row in lfs) != LFS_FILES:
        raise ReviewError("route")
    if tuple(row["path"] for row in metadata) != METADATA_FILES:
        raise ReviewError("route")
    if any(row["initialStatus"] != 302 or row["authorizer"] != "accepted" for row in lfs):
        raise ReviewError("route")
    if any(row["deliveryHost"] != "us.aws.cdn.hf.co" for row in lfs):
        raise ReviewError("route")
    if any(row["deliveryStatus"] != 200 for row in lfs):
        raise ReviewError("route")
    if any(row["initialStatus"] != 307 or row["authorizer"] != "rejected" for row in metadata):
        raise ReviewError("route")
    if any(row["authorizerCode"] != "redirect-loop" for row in metadata):
        raise ReviewError("route")
    if any(row["deliveryHost"] != "huggingface.co" for row in metadata):
        raise ReviewError("route")
    if any(row["deliveryStatus"] != 200 for row in metadata):
        raise ReviewError("route")
    if any(row["redirectCount"] != 1 or row["acceptRanges"] != "bytes" for row in rows):
        raise ReviewError("route")
    if any(row["contentLengthMatches"] is not True for row in rows):
        raise ReviewError("route")


def _inventory() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in required_files():
        rows.append(
            {
                "classification": item["classification"],
                "expectedBytes": item["expectedBytes"],
                "expectedLocalSha256": item["expectedLocalSha256"],
                "path": item["path"],
                "upstreamIdentity": item["upstreamIdentity"],
                "upstreamSha256": item["upstreamSha256"],
            }
        )
    return rows


def _delivery() -> dict[str, Any]:
    return {
        "acceptRanges": "bytes",
        "acceptedBodyBytes": 0,
        "authentication": "absent",
        "contentLengthsMatched": True,
        "cookies": "absent",
        "httpsOnly": True,
        "method": "HEAD",
        "persistedSignedUrl": False,
        "redirectsPerFile": 1,
    }


def _interpretation() -> dict[str, str]:
    return {
        "generalHttpSameHost307Then200": "not-automatically-a-redirect-loop",
        "laterSession": "define-route-classes-and-loop-detection-prospectively",
        "silentAuthorizerChange": "prohibited",
        "silentPlanChange": "prohibited",
        "track12dPolicy": "expected-delivery-route-does-not-authorize-observed-route",
        "track12eStop": "correct",
    }


def _storage() -> dict[str, Any]:
    return {
        "actualFreeBytes": ACTUAL_FREE_BYTES,
        "deviceIdentity": "observed-locally-not-canonical-authority",
        "freeSpaceStatus": "meets-floor",
        "outsideGit": True,
        "outsideSiblingRepositories": True,
        "pathChainSymlinkFree": True,
        "proposedRootsIssued": False,
        "requiredFloorBytes": FREE_SPACE_FLOOR_BYTES,
        "rootsCreated": False,
        "sameDevice": True,
    }


def _runtime() -> dict[str, Any]:
    return {
        "candidateAttemptId": CANDIDATE_ATTEMPT_ID,
        "closureDigest": CLOSURE_DIGEST,
        "closureMatched": True,
        "provider": "CPUExecutionProvider",
        "providerPlugin": "absent",
        "runInvoked": False,
        "runtime": "ONNX Runtime v1.31.1",
        "runtimeAttemptId": RUNTIME_ATTEMPT_ID,
        "runtimeVersion": "v1.31.1",
        "sessionCreated": False,
    }


def _historical() -> dict[str, Any]:
    return {
        "checkpointDirectoryWriteEntries": 13,
        "checkpointMetadataWriteEntries": 6,
        "checkpointPayloadWriteEntries": 2,
        "checkpointPayloadWriteEntriesAreRejectionRecords": True,
        "historicalRoots": "outside-cleanup-authority",
        "mutationPerformed": False,
        "permissionsChanged": False,
        "preflightClassification": "historical-root-writable",
        "retainedPayloadFilesHaveWriteBit": False,
        "writableDirectories": 13,
        "writableJournalsSealsOrReceipts": 6,
        "writableRejectionRecords": 2,
    }


def _residual() -> dict[str, Any]:
    return {
        "currentRequirement": (
            "conflates-payload-immutability-metadata-immutability-and-directory-tree-writeability"
        ),
        "historicalFileChange": "prohibited",
        "laterSession": (
            "evaluate-process-level-read-only-mount-while-validating-payload-and-seal-immutability"
        ),
        "policyCorrectionInTrack12e": False,
    }
