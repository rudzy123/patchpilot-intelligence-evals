"""Candidate inventory canonicalization command.

The validator reads the committed contract and sealed Track 12N records.
It does not transfer a payload, open a preserved attempt, load a graph,
create a session, or call Run.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.candidate_inventory_verification import (
    TRACK12N_ATTEMPT_ID,
    TRACK12N_CHECKPOINT_DIGEST,
    TRACK12N_PLAN_DIGEST,
    TRACK12N_REVIEW_DIGEST,
    InventoryVerificationError,
    contract_digest,
    contract_document,
    contract_document_binds_history,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    INVENTORY_DIGEST,
    PROTOCOL_DIGEST,
    load_plan,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)

VALIDATION = ("candidate-inventory-canonicalization-validation",)
_EXECUTORS = (
    "src/patchpilot_intelligence_evals/corrected_abi_execution.py",
    "src/patchpilot_intelligence_evals/restored_source_execution.py",
)
_VERIFIER = "src/patchpilot_intelligence_evals/candidate_inventory_verification.py"
_PINNED_FILE_COUNT = 8


def register(commands: Any) -> None:
    """Add the inventory canonicalization validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the correction contract and the sealed Track 12N identities."""
    if command not in VALIDATION:
        raise KeyError(command)
    contract_document_binds_history()
    document = contract_document()
    if contract_digest() != _expected_digest(document):
        raise InventoryVerificationError("inventory-mismatch")
    plan = load_plan()
    review = load_track12n_implementation_review()
    _require_history(plan, review)
    _require_executors()
    _require_verifier()
    return {
        "acquisitionAuthorized": False,
        "attemptConsumed": True,
        "attemptId": TRACK12N_ATTEMPT_ID,
        "attemptReuseAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "contractDigest": contract_digest(),
        "contractVersion": document["contractVersion"],
        "disposition": document["disposition"],
        "empiricalScreenPassed": False,
        "freshOperatorCheckpointRequired": True,
        "freshPlanRequired": True,
        "historicalInventoryGate": "failed",
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "pinnedPlanFileCount": _PINNED_FILE_COUNT,
        "productionReady": False,
        "replacementPlanDigest": "not-issued",
        "reviewDigest": TRACK12N_REVIEW_DIGEST,
        "reviewStatus": document["reviewStatus"],
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
        "weightedScore": None,
    }


def _expected_digest(document: dict[str, Any]) -> str:
    return sha256_text(canonical_dumps(document))


def _require_history(plan: dict[str, Any], review: dict[str, Any]) -> None:
    if plan["planDigest"] != TRACK12N_PLAN_DIGEST:
        raise InventoryVerificationError("inventory-mismatch")
    if plan["operatorApproval"] != "not-issued" or plan["attemptId"] != "not-issued":
        raise InventoryVerificationError("inventory-mismatch")
    if plan["attemptConsumed"] is not False or plan["payloadTransferAuthorized"] is not False:
        raise InventoryVerificationError("inventory-mismatch")
    if plan["inventoryDigest"] != INVENTORY_DIGEST:
        raise InventoryVerificationError("inventory-mismatch")
    protocol = plan["protocol"]
    if not isinstance(protocol, dict) or protocol["protocolDigest"] != PROTOCOL_DIGEST:
        raise InventoryVerificationError("inventory-mismatch")
    runtime = plan["runtimeSource"]
    if not isinstance(runtime, dict):
        raise InventoryVerificationError("inventory-mismatch")
    if runtime["sourceAuthorityDigest"] != (
        "4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8"
    ):
        raise InventoryVerificationError("inventory-mismatch")
    abi = plan["cpuProviderAbi"]
    if not isinstance(abi, dict) or abi["contractDigest"] != (
        "28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66"
    ):
        raise InventoryVerificationError("inventory-mismatch")
    if len(plan["files"]) != _PINNED_FILE_COUNT:
        raise InventoryVerificationError("inventory-mismatch")
    if review["reviewDigest"] != TRACK12N_REVIEW_DIGEST:
        raise InventoryVerificationError("inventory-mismatch")
    if review["checkpointDigest"] != TRACK12N_CHECKPOINT_DIGEST:
        raise InventoryVerificationError("inventory-mismatch")
    if review["attemptId"] != TRACK12N_ATTEMPT_ID or review["attemptConsumed"] is not True:
        raise InventoryVerificationError("inventory-mismatch")
    if review["attemptResumable"] is not False or review["attemptReuseAuthorized"] is not False:
        raise InventoryVerificationError("inventory-mismatch")
    defect = review["inventoryDefect"]
    if not isinstance(defect, dict) or defect["inventoryVerificationGate"] != "failed":
        raise InventoryVerificationError("inventory-mismatch")
    if review["executorInventoryComparatorModified"] is not False:
        raise InventoryVerificationError("inventory-mismatch")
    if review["failedCheckBypassed"] is not False:
        raise InventoryVerificationError("inventory-mismatch")
    if review["runInvoked"] is not False or review["graphLoaded"] is not False:
        raise InventoryVerificationError("inventory-mismatch")


def _require_executors() -> None:
    root = repo_root()
    for relative in _EXECUTORS:
        source = (root / relative).read_text(encoding="utf-8")
        if "verify_transferred_inventory(" not in source:
            raise InventoryVerificationError("inventory-mismatch")
        if "_regular_files(quarantine) != names" in source:
            raise InventoryVerificationError("inventory-mismatch")
        if 'for path in sorted(root.rglob("*")):' in source:
            raise InventoryVerificationError("inventory-mismatch")


def _require_verifier() -> None:
    source = (repo_root() / Path(_VERIFIER)).read_text(encoding="utf-8")
    if "def verify_candidate_inventory(" not in source:
        raise InventoryVerificationError("inventory-mismatch")
    if "== 8" in source or "!= 8" in source:
        raise InventoryVerificationError("inventory-mismatch")
    if "inspect_graph" in source or "promote_no_replace" in source:
        raise InventoryVerificationError("inventory-mismatch")
    if "local-records" in source or "/home/" in source or "/var/" in source:
        raise InventoryVerificationError("inventory-mismatch")
