"""Replacement acquisition plan bound to sealed ONNX Runtime v1.31.1 source authority.

The plan is assembled from merged records. It does not transfer a payload,
create a root, issue an attempt, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.acquisition_plan import load_acquisition_plan
from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    load_corrected_checkpoint,
    load_corrected_plan,
    load_historical_policy,
    load_route_evidence,
)
from patchpilot_intelligence_evals.measurement_plan import load_measurement_plan
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import LIBRARY_NAME, closure_digest
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
    PROVIDER,
)
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    AUTHORITY_VERSION,
    load_authority,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    load_smollm3_acquisition_plan,
)
from patchpilot_intelligence_evals.track12g_implementation_review import (
    LOCAL_CHECKPOINT_DIGEST,
)
from patchpilot_intelligence_evals.track12i_implementation_review import (
    PIN_ASSET_ID,
    PIN_BYTES,
    PIN_COMMIT,
    PIN_DIGEST,
    PIN_RELEASE_ID,
)
from patchpilot_intelligence_evals.track12k_implementation_review import (
    EVIDENCE_SET_DIGEST,
    REVALIDATION_CONTRACT_DIGEST,
    SOURCE_AUTHORITY_DIGEST,
)

PLAN_SCHEMA = "restored-source-acquisition-plan"
SCHEMA_VERSION = "1.0.0"
SESSION_ID = "intelligence-track-12l"
DISPOSITION = "replacement-acquisition-plan-sealed-awaiting-operator-approval"
VALIDATION = ("restored-source-acquisition-plan-validation",)
EXPECTED_REPOSITORY = "HuggingFaceTB/SmolLM3-3B-ONNX"
EXPECTED_REVISION = "583cadea149c60c0a737786f61ace5775e165d99"
EXPECTED_LOGICAL_BYTES = 2_854_440_223
EXPECTED_FILE_COUNT = 8
TEMPLATE_BYTES = 5_575
_PLAN_RECORD = Path("candidates/authorization/restored-source-acquisition-plan.json")
_COPIED = (
    "artifactCeilingBytes",
    "cleanupPolicy",
    "failureCodes",
    "files",
    "fileCount",
    "governance",
    "graphInspectionPolicy",
    "licenseEvidence",
    "loadProofPolicy",
    "loopRule",
    "normalizationVersion",
    "promotionPolicy",
    "protocol",
    "recoveryPolicy",
    "requiredLogicalBytes",
    "routeClasses",
    "runtimeCompatibility",
    "sealPolicy",
    "sourceUrlTemplate",
    "stateMachine",
    "storagePolicy",
    "transferPolicy",
)
_OUTCOMES = (
    "candidate-and-runtime-verified-and-promoted",
    "operator-approval-withheld",
    "preflight-failed-before-approval",
    "runtime-acquisition-failed",
    "candidate-acquisition-failed",
    "graph-inspection-failed",
    "load-proof-failed",
    "promotion-withheld",
    "acquisition-stopped-with-evidence",
    "blocked-by-unresolved-authority",
)
_BANNED = (
    "?",
    "/var" + "/tmp",
    "/" + "home/",
    "/Users/",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "Signature=",
    "X-Amz-",
    "Key-Pair-Id",
    "X-Xet-",
)


class RestoredPlanError(ValueError):
    """The replacement plan failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def frozen_authority() -> dict[str, Any]:
    """Return the authority fields this Session cannot grant."""
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "empiricalScreenPassed": False,
        "graphLoaded": False,
        "modelSessionCreated": False,
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def recompute_identities(root: Path | None = None) -> dict[str, Any]:
    """Recompute merged Track 12K, candidate, protocol, and historical identities."""
    authority = load_authority(root)
    evidence = load_route_evidence(root)
    policy = load_historical_policy(root)
    corrected = load_corrected_plan(root)
    checkpoint = load_corrected_checkpoint(root)
    historical = load_smollm3_acquisition_plan(root)
    acquisition = load_acquisition_plan(root)
    measurement = load_measurement_plan(root)
    inventory = inventory_digest()
    protocol = protocol_digest()
    closure = closure_digest()
    if authority["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise RestoredPlanError("authority")
    if authority["evidenceSetDigest"] != EVIDENCE_SET_DIGEST:
        raise RestoredPlanError("authority")
    if authority["revalidationContractDigest"] != REVALIDATION_CONTRACT_DIGEST:
        raise RestoredPlanError("authority")
    if authority["authorityVersion"] != AUTHORITY_VERSION:
        raise RestoredPlanError("authority")
    if authority["runtimeSourceAuthoritySealed"] is not True:
        raise RestoredPlanError("authority")
    if authority["correctedAcquisitionPlanUpdateAuthorized"] is not False:
        raise RestoredPlanError("authority")
    if authority["planDigest"] != "not-issued" or authority["attemptId"] != "not-issued":
        raise RestoredPlanError("attempt")
    if (
        authority["transferAuthorized"] is not False
        or authority["operatorApproval"] != "not-issued"
    ):
        raise RestoredPlanError("approval")
    if authority["binaryBodyBytesAccepted"] != 0 or authority["octetStreamAcceptSent"] is not False:
        raise RestoredPlanError("payload")
    if authority["revalidationContract"]["matches"] is not True:
        raise RestoredPlanError("revalidation")
    if authority["revalidationContract"]["bodyByteOneAuthorized"] is not False:
        raise RestoredPlanError("revalidation")
    if authority["revalidationContract"]["releaseImmutable"] is not False:
        raise RestoredPlanError("revalidation")
    candidate = corrected["candidateIdentity"]
    if candidate["repository"] != EXPECTED_REPOSITORY or candidate["revision"] != EXPECTED_REVISION:
        raise RestoredPlanError("candidate")
    if corrected["protocol"]["protocolDigest"] != protocol:
        raise RestoredPlanError("protocol")
    if evidence["evidenceDigest"] != corrected["routeEvidenceDigest"]:
        raise RestoredPlanError("route")
    if policy["policyDigest"] != corrected["historicalIntegrity"]["policyDigest"]:
        raise RestoredPlanError("historical")
    if historical["planDigest"] != corrected["oldPlan"]["planDigest"]:
        raise RestoredPlanError("historical")
    if (
        corrected["oldPlan"]["reusable"] is not False
        or corrected["oldPlan"]["status"] != "consumed"
    ):
        raise RestoredPlanError("historical")
    if corrected["attemptId"] != "not-issued" or checkpoint["attemptId"] != "not-issued":
        raise RestoredPlanError("attempt")
    if (
        checkpoint["operatorApproval"] != "not-issued"
        or checkpoint["planDigest"] != corrected["planDigest"]
    ):
        raise RestoredPlanError("approval")
    if closure != CLOSURE_DIGEST:
        raise RestoredPlanError("runtime")
    library = _named_runtime(measurement["runtimeFiles"], LIBRARY_NAME)
    if library["sha256"] != LIBRARY_SHA256:
        raise RestoredPlanError("runtime")
    if acquisition["runtimePackagePublishedSha256"] != ARCHIVE_SHA256:
        raise RestoredPlanError("runtime")
    if int(acquisition["runtimePackageBytes"]) != ARCHIVE_BYTES:
        raise RestoredPlanError("runtime")
    if int(acquisition["runtimePackageBytes"]) != PIN_BYTES:
        raise RestoredPlanError("runtime")
    if acquisition["runtimePackageFileName"] != ARCHIVE_NAME:
        raise RestoredPlanError("runtime")
    _require_inventory(corrected)
    return {
        "acquisition": acquisition,
        "authority": authority,
        "checkpoint": checkpoint,
        "closureDigest": closure,
        "corrected": corrected,
        "evidence": evidence,
        "historicalPlan": historical,
        "inventoryDigest": inventory,
        "library": library,
        "measurement": measurement,
        "policy": policy,
        "protocolDigest": protocol,
    }


def build_plan(root: Path | None = None) -> dict[str, Any]:
    """Assemble the replacement plan. Machine-specific values stay excluded."""
    identities = recompute_identities(root)
    corrected = identities["corrected"]
    authority = identities["authority"]
    historical = identities["historicalPlan"]
    document: dict[str, Any] = {key: _copy(corrected[key]) for key in _COPIED}
    document.update(frozen_authority())
    document.update(
        {
            "acquisitionPlanCreated": True,
            "attemptConsumed": False,
            "attemptId": "not-issued",
            "attemptRoot": _attempt_root(corrected),
            "binaryBodyBytesAccepted": 0,
            "bodyByteOneAuthorized": False,
            "candidateIdentity": _copy(corrected["candidateIdentity"]),
            "ciExecutesHostPreflight": False,
            "disposition": DISPOSITION,
            "evidenceSetDigest": authority["evidenceSetDigest"],
            "executionBoundary": {
                "empiricalScreenAuthorized": False,
                "graphLoadAuthorized": False,
                "inferenceAuthorized": False,
                "memoryQualificationAuthorized": False,
                "octetStreamAuthorized": False,
                "runAuthorized": False,
                "tokenizationAuthorized": False,
            },
            "externalRootCreated": False,
            "getRevalidatesBeforeBody": True,
            "historicalIntegrity": _copy(corrected["historicalIntegrity"]),
            "historicalPlans": {
                "track12d": {
                    "planDigest": historical["planDigest"],
                    "recordModified": False,
                    "reusable": False,
                    "status": "consumed",
                },
                "track12f": {
                    "checkpointDigest": identities["checkpoint"]["checkpointDigest"],
                    "planDigest": corrected["planDigest"],
                    "reason": "does-not-bind-sealed-runtime-source",
                    "recordModified": False,
                    "reusableForThisSession": False,
                },
                "track12gCheckpoint": {
                    "approvable": False,
                    "checkpointDigest": LOCAL_CHECKPOINT_DIGEST,
                    "recordModified": False,
                    "reusable": False,
                },
                "track12k": {
                    "planDigest": "not-issued",
                    "recordModified": False,
                    "sourceAuthorityDigest": authority["sourceAuthorityDigest"],
                },
            },
            "historicalStateNamesReinterpreted": False,
            "hostPathsInModuleConstants": False,
            "inventoryDigest": identities["inventoryDigest"],
            "inventoryFileCount": EXPECTED_FILE_COUNT,
            "logicalBytes": EXPECTED_LOGICAL_BYTES,
            "octetStreamAcceptSent": False,
            "parameterization": {
                "candidateIdentitySource": "sealed-corrected-plan",
                "commitPinsInModuleConstants": False,
                "deliveryHostsInModuleConstants": False,
                "inventorySource": "sealed-corrected-plan",
                "rootPolicySource": "sealed-corrected-plan",
                "routeClassSource": "sealed-route-evidence",
                "runtimeBindingSource": "sealed-runtime-source-authority",
            },
            "planStatus": "awaiting-operator-approval",
            "planVersion": SCHEMA_VERSION,
            "recordKind": PLAN_SCHEMA,
            "revalidationContractDigest": authority["revalidationContractDigest"],
            "rootsCreated": False,
            "routeEvidenceDigest": identities["evidence"]["evidenceDigest"],
            "runtimeSource": {
                "archiveBytes": ARCHIVE_BYTES,
                "archiveName": ARCHIVE_NAME,
                "archiveSha256": ARCHIVE_SHA256,
                "assetId": PIN_ASSET_ID,
                "authorityVersion": AUTHORITY_VERSION,
                "closureDigest": identities["closureDigest"],
                "commit": PIN_COMMIT,
                "libraryName": LIBRARY_NAME,
                "librarySha256": LIBRARY_SHA256,
                "officialDigest": PIN_DIGEST,
                "provider": PROVIDER,
                "releaseId": PIN_RELEASE_ID,
                "releaseImmutable": False,
                "sourceAuthorityDigest": SOURCE_AUTHORITY_DIGEST,
                "tagType": "lightweight",
            },
            "schemaVersion": SCHEMA_VERSION,
            "sessionDispositions": list(_OUTCOMES),
            "sessionId": SESSION_ID,
            "signedQueryPersisted": False,
            "sourceRecordModified": False,
        }
    )
    state = cast(dict[str, Any], document["stateMachine"])
    state["historicalPreflightFailedReused"] = False
    _require_bound_policy(document)
    _reject_sensitive(document)
    document["planDigest"] = sha256_text(canonical_dumps(document))
    _reject_sensitive(document)
    return document


def plan_schema() -> dict[str, Any]:
    """Closed schema for the replacement acquisition plan."""
    return closed_const_schema(
        PLAN_SCHEMA,
        "Restored-source SmolLM3 acquisition plan",
        build_plan(),
    )


def load_plan(root: Path | None = None) -> dict[str, Any]:
    """Load the replacement plan and refuse drift."""
    document = build_plan(root)
    if _read(_PLAN_RECORD, root) != document:
        raise RestoredPlanError("record-drift")
    _validate(PLAN_SCHEMA, document)
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise RestoredPlanError("approval")
    if document["payloadTransferAuthorized"] is not False or document["rootsCreated"] is not False:
        raise RestoredPlanError("transfer")
    return document


def register(commands: Any) -> None:
    """Add the plan validator. It does not contact a network or call Run."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: Any) -> dict[str, Any]:
    """Validate the replacement plan."""
    if command not in VALIDATION:
        raise KeyError(command)
    plan = load_plan()
    return {
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "disposition": plan["disposition"],
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "planDigest": plan["planDigest"],
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "sourceAuthorityDigest": plan["runtimeSource"]["sourceAuthorityDigest"],
        "status": "ok",
    }


def _require_inventory(corrected: Mapping[str, Any]) -> None:
    files = corrected["files"]
    if not isinstance(files, list) or len(files) != EXPECTED_FILE_COUNT:
        raise RestoredPlanError("inventory")
    if int(corrected["fileCount"]) != EXPECTED_FILE_COUNT:
        raise RestoredPlanError("inventory")
    total = sum(int(item["expectedBytes"]) for item in files)
    if total != EXPECTED_LOGICAL_BYTES or int(corrected["requiredLogicalBytes"]) != total:
        raise RestoredPlanError("inventory")
    template = _named_file(files, "chat_template.jinja")
    if int(template["expectedBytes"]) != TEMPLATE_BYTES:
        raise RestoredPlanError("inventory")
    if template["expectedLocalSha256"] != corrected["protocol"]["canonicalTemplateSha256"]:
        raise RestoredPlanError("protocol")
    if template["upstreamIdentity"] != "canonical-template-digest":
        raise RestoredPlanError("protocol")


def _require_bound_policy(document: Mapping[str, Any]) -> None:
    storage = cast(Mapping[str, Any], document["storagePolicy"])
    transfer = cast(Mapping[str, Any], document["transferPolicy"])
    promotion = cast(Mapping[str, Any], document["promotionPolicy"])
    cleanup = cast(Mapping[str, Any], document["cleanupPolicy"])
    if storage["actualFreeSpaceStatus"] != "pending":
        raise RestoredPlanError("free-space")
    if storage["sameFilesystem"] is not True or storage["copyFallback"] != "prohibited":
        raise RestoredPlanError("storage")
    if transfer["automaticRetries"] != 0 or transfer["resume"] != "prohibited":
        raise RestoredPlanError("transfer")
    if transfer["overwrite"] != "prohibited":
        raise RestoredPlanError("transfer")
    if promotion["method"] != "same-filesystem-atomic-no-replace-rename":
        raise RestoredPlanError("promotion")
    if promotion["copyFallback"] != "prohibited" or promotion["authorized"] is not False:
        raise RestoredPlanError("promotion")
    if cleanup["scope"] != "attempt-root-only" or cleanup["performed"] is not False:
        raise RestoredPlanError("cleanup")
    if cleanup["historicalCandidateDeletion"] != "prohibited":
        raise RestoredPlanError("cleanup")
    if cleanup["historicalRuntimeDeletion"] != "prohibited":
        raise RestoredPlanError("cleanup")
    if document["attemptRoot"]["hostPathCommitted"] is not False:
        raise RestoredPlanError("root")
    if document["attemptRoot"]["created"] is not False:
        raise RestoredPlanError("root")
    runtime = cast(Mapping[str, Any], document["runtimeSource"])
    if runtime["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise RestoredPlanError("authority")
    if runtime["provider"] != PROVIDER or runtime["releaseImmutable"] is not False:
        raise RestoredPlanError("runtime")


def _attempt_root(corrected: Mapping[str, Any]) -> dict[str, Any]:
    root = cast(dict[str, Any], _copy(corrected["attemptRoot"]))
    root["attemptId"] = "not-issued"
    root["created"] = False
    root["deviceIdentityCommitted"] = False
    root["hostPathCommitted"] = False
    return root


def _named_file(rows: object, name: str) -> dict[str, Any]:
    if not isinstance(rows, list):
        raise RestoredPlanError("inventory")
    found = [row for row in rows if isinstance(row, Mapping) and row.get("path") == name]
    if len(found) != 1:
        raise RestoredPlanError("inventory")
    return cast(dict[str, Any], found[0])


def _named_runtime(rows: object, name: str) -> dict[str, Any]:
    if not isinstance(rows, list):
        raise RestoredPlanError("runtime")
    found = [row for row in rows if isinstance(row, Mapping) and row.get("path") == name]
    if len(found) != 1:
        raise RestoredPlanError("runtime")
    return cast(dict[str, Any], found[0])


def _copy(value: object) -> Any:
    loaded = json.loads(json.dumps(value))
    return cast(Any, loaded)


def _read(relative: Path, root: Path | None) -> dict[str, Any]:
    base = repo_root() if root is None else root
    loaded = json.loads((base / relative).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise RestoredPlanError("record-type")
    return loaded


def _reject_sensitive(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _BANNED):
        raise RestoredPlanError("sensitive")
    if "actualFreeBytes" in text or '"deviceId"' in text or "observedAt" in text:
        raise RestoredPlanError("machine-specific")


def _validate(schema_name: str, document: Mapping[str, Any]) -> None:
    try:
        validate(schema_name, document)
    except SchemaValidationError as exc:
        raise RestoredPlanError("schema") from exc
