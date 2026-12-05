"""Track 12D acquisition-plan validators.

They read committed records. There is no execute command and they do not call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.acquisition_attempt_state import load_attempt_state
from patchpilot_intelligence_evals.acquisition_cleanup import load_cleanup
from patchpilot_intelligence_evals.acquisition_operator_checkpoint import (
    load_acquisition_operator_checkpoint,
)
from patchpilot_intelligence_evals.acquisition_promotion import load_promotion
from patchpilot_intelligence_evals.candidate_verification_seal import load_seal_template
from patchpilot_intelligence_evals.no_run_graph_inspection import load_inspection
from patchpilot_intelligence_evals.no_run_load_proof import load_load_proof
from patchpilot_intelligence_evals.quarantined_inventory import load_inventory
from patchpilot_intelligence_evals.smollm3_acquisition_plan import load_smollm3_acquisition_plan
from patchpilot_intelligence_evals.track12d_implementation_review import (
    load_track12d_implementation_review,
)

VALIDATION = (
    "smollm3-acquisition-plan-validation",
    "acquisition-operator-checkpoint-validation",
    "acquisition-attempt-state-validation",
    "quarantined-inventory-validation",
    "no-run-graph-inspection-validation",
    "no-run-load-proof-validation",
    "candidate-verification-seal-validation",
    "acquisition-promotion-validation",
    "acquisition-cleanup-validation",
    "track12d-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 12D validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 12D record and return a path-free summary."""
    if command == "smollm3-acquisition-plan-validation":
        document = load_smollm3_acquisition_plan()
        return _ok(planDigest=document["planDigest"], planStatus=document["planStatus"])
    if command == "acquisition-operator-checkpoint-validation":
        document = load_acquisition_operator_checkpoint()
        return _ok(
            checkpointStatus=document["checkpointStatus"],
            planDigest=document["planDigest"],
        )
    if command == "acquisition-attempt-state-validation":
        document = load_attempt_state()
        return _ok(attemptIssued=document["attemptIssued"], currentState=document["currentState"])
    if command == "quarantined-inventory-validation":
        document = load_inventory()
        return _ok(
            inventoryStatus=document["status"], observedFileCount=document["observedFileCount"]
        )
    if command == "no-run-graph-inspection-validation":
        document = load_inspection()
        return _ok(inspectionStatus=document["status"])
    if command == "no-run-load-proof-validation":
        document = load_load_proof()
        return _ok(loadProofStatus=document["status"], executed=document["executed"])
    if command == "candidate-verification-seal-validation":
        document = load_seal_template()
        return _ok(sealStatus=document["sealStatus"])
    if command == "acquisition-promotion-validation":
        document = load_promotion()
        return _ok(promotionPerformed=document["promotionPerformed"])
    if command == "acquisition-cleanup-validation":
        document = load_cleanup()
        return _ok(cleanupPerformed=document["cleanupPerformed"])
    if command == "track12d-implementation-review-validation":
        document = load_track12d_implementation_review()
        return _ok(verdict=document["verdict"])
    raise KeyError(command)


def _ok(**fields: object) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
    }
    payload.update(fields)
    return payload
