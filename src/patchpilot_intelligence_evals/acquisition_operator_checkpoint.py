"""Operator checkpoint for the sealed SmolLM3 acquisition plan.

The checkpoint records approval as not-issued. It does not approve transfer,
create a root, or move a payload byte.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    DISPOSITION,
    PLAN_STATUS,
    SCHEMA_VERSION,
    SESSION_ID,
    assemble_plan,
    closed_const_schema,
    frozen_authority,
    seal_document,
)

SCHEMA_NAME = "acquisition-operator-checkpoint"
_RECORD = Path("candidates/authorization/acquisition-operator-checkpoint.json")


class CheckpointError(ValueError):
    """The operator checkpoint failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def checkpoint_schema() -> dict[str, Any]:
    """Return the closed schema for the checkpoint."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 acquisition operator checkpoint", assemble_checkpoint()
    )


def assemble_checkpoint() -> dict[str, Any]:
    """Build the checkpoint from the immutable plan."""
    plan = assemble_plan()
    document = {
        **frozen_authority(),
        "acquisitionPlanCreated": True,
        "actualFreeBytes": None,
        "actualFreeSpaceStatus": "pending",
        "candidateIdentity": plan["candidateIdentity"],
        "checkpointStatus": "awaiting-approval",
        "cleanupPolicy": plan["cleanupPolicy"],
        "disposition": DISPOSITION,
        "externalRootCreated": False,
        "files": plan["files"],
        "freeSpaceFloorBytes": plan["storagePolicy"]["freeSpaceFloorBytes"],
        "governance": plan["governance"],
        "graphInspectionPolicy": plan["graphInspectionPolicy"],
        "licenseEvidence": plan["licenseEvidence"],
        "loadProofPolicy": plan["loadProofPolicy"],
        "networkPolicy": plan["networkPolicy"],
        "planDigest": plan["planDigest"],
        "planStatus": PLAN_STATUS,
        "promotionPolicy": plan["promotionPolicy"],
        "proposedRoots": [
            {"created": False, "pathCommitted": False, "rootClass": "model-quarantine"},
            {"created": False, "pathCommitted": False, "rootClass": "model-verified"},
            {"created": False, "pathCommitted": False, "rootClass": "result"},
        ],
        "protocol": plan["protocol"],
        "recoveryPolicy": plan["recoveryPolicy"],
        "schemaVersion": SCHEMA_VERSION,
        "sealPolicy": plan["sealPolicy"],
        "sessionId": SESSION_ID,
        "transferBegun": False,
        "transferPolicy": plan["transferPolicy"],
        "zeroByteTransfer": True,
    }
    return seal_document(document, "checkpointDigest")


def build_acquisition_operator_checkpoint() -> dict[str, Any]:
    """Validate the checkpoint and require it to name the built plan digest."""
    document = assemble_checkpoint()
    require_checkpoint(document)
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise CheckpointError("schema") from exc
    return document


def load_acquisition_operator_checkpoint(root: Path | None = None) -> dict[str, Any]:
    """Load the committed checkpoint and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_acquisition_operator_checkpoint():
        raise CheckpointError("record-drift")
    return cast(dict[str, Any], loaded)


def require_checkpoint(document: dict[str, Any]) -> None:
    """Refuse an issued approval, a created root, or a transferred byte."""
    plan = assemble_plan()
    if document["planDigest"] != plan["planDigest"]:
        raise CheckpointError("plan")
    if document["operatorApproval"] != "not-issued" or document["transferBegun"] is not False:
        raise CheckpointError("approval")
    if document["payloadBytesTransferred"] != 0 or document["zeroByteTransfer"] is not True:
        raise CheckpointError("payload")
    if document["externalRootCreated"] is not False or document["actualFreeBytes"] is not None:
        raise CheckpointError("root")
    if document["checkpointStatus"] != "awaiting-approval":
        raise CheckpointError("status")
    if document["runInvoked"] is not False or document["graphLoaded"] is not False:
        raise CheckpointError("execution")
    roots = document["proposedRoots"]
    if any(item["created"] is not False or item["pathCommitted"] is not False for item in roots):
        raise CheckpointError("root")
    body = {key: value for key, value in document.items() if key != "checkpointDigest"}
    if document["checkpointDigest"] != sha256_text(canonical_dumps(body)):
        raise CheckpointError("digest")
