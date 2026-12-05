"""Operator checkpoint tests. Approval stays not-issued."""

from __future__ import annotations

from patchpilot_intelligence_evals.acquisition_operator_checkpoint import (
    SCHEMA_NAME,
    build_acquisition_operator_checkpoint,
    checkpoint_schema,
    load_acquisition_operator_checkpoint,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.schemas import load_schema
from patchpilot_intelligence_evals.smollm3_acquisition_plan import assemble_plan

_CHECKPOINT = "a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240"


def test_checkpoint_awaits_approval_and_names_the_plan() -> None:
    document = load_acquisition_operator_checkpoint()
    plan = assemble_plan()
    assert document == build_acquisition_operator_checkpoint()
    assert document["checkpointDigest"] == _CHECKPOINT
    assert document["planDigest"] == plan["planDigest"]
    assert document["operatorApproval"] == "not-issued"
    assert document["checkpointStatus"] == "awaiting-approval"
    assert document["transferBegun"] is False
    assert document["zeroByteTransfer"] is True
    assert document["payloadBytesTransferred"] == 0
    assert document["actualFreeBytes"] is None
    assert document["actualFreeSpaceStatus"] == "pending"
    assert document["externalRootCreated"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert len(document["files"]) == 8
    assert all(item["created"] is False for item in document["proposedRoots"])
    assert all(item["pathCommitted"] is False for item in document["proposedRoots"])
    assert load_schema(SCHEMA_NAME) == checkpoint_schema()
    assert main(["acquisition-operator-checkpoint-validation"]) == 0
