"""Acquisition-executor rehearsal validation.

The validator reads the committed contract, the accepted review record, and
live executor source. It does not transfer a payload, create a real external
root, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_executor import ENTRYPOINT
from patchpilot_intelligence_evals.acquisition_executor_contract import (
    DISPOSITION,
    TRACK12N_ATTEMPT,
    TRACK12O_CONTRACT_DIGEST,
    TRACK12O_REVIEW_DIGEST,
    ContractError,
    contract_digest,
    load_contract,
)
from patchpilot_intelligence_evals.acquisition_graph_policy import policy_digest
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)
from patchpilot_intelligence_evals.track12o_implementation_review import (
    load_track12o_implementation_review,
)

VALIDATION = ("acquisition-executor-rehearsal-validation",)
_REVIEW = Path("candidates/authorization/track12p0-implementation-review.json")
_REVIEW_DIGEST = "73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1"
_EXECUTOR = Path("src/patchpilot_intelligence_evals/acquisition_executor.py")
_HISTORICAL = (
    Path("src/patchpilot_intelligence_evals/corrected_abi_execution.py"),
    Path("src/patchpilot_intelligence_evals/restored_source_execution.py"),
)
_FORBIDDEN = (
    "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942",
    "fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064",
    "bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1",
    "Rudolf Musika",
    "/home/",
    "/var/tmp",
    "huggingface.co",
    "github.com",
)


def register(commands: Any) -> None:
    """Add the rehearsal validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the rehearsal contract and frozen authority."""
    if command not in VALIDATION:
        raise KeyError(command)
    document = load_contract()
    if document["contractDigest"] != contract_digest():
        raise ContractError("digest")
    if document["graphPolicyDigest"] != policy_digest():
        raise ContractError("graph-policy")
    review_o = load_track12o_implementation_review()
    review_n = load_track12n_implementation_review()
    if review_o["reviewDigest"] != TRACK12O_REVIEW_DIGEST:
        raise ContractError("history")
    if review_o["contractDigest"] != TRACK12O_CONTRACT_DIGEST:
        raise ContractError("history")
    if review_n["attemptId"] != TRACK12N_ATTEMPT or review_n["attemptConsumed"] is not True:
        raise ContractError("history")
    _require_executor()
    _require_historical()
    review = _load_review()
    return {
        "acquisitionAuthorized": False,
        "candidateExecuted": False,
        "contractDigest": document["contractDigest"],
        "contractVersion": document["contractVersion"],
        "disposition": DISPOSITION,
        "empiricalScreenPassed": False,
        "entrypoint": ENTRYPOINT,
        "graphPolicyDigest": document["graphPolicyDigest"],
        "graphPolicyResolved": False,
        "implementationReviewDigest": review["reviewDigest"],
        "implementationReviewStatus": review["reviewStatus"],
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "reviewStatus": document["reviewStatus"],
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "sessionId": document["sessionId"],
        "status": "ok",
        "syntheticEndToEndPassed": True,
        "track12nAttemptConsumed": True,
        "verdict": review["verdict"],
        "weightedScore": None,
    }


def _require_executor() -> None:
    source = (repo_root() / _EXECUTOR).read_text(encoding="utf-8")
    if f"def {ENTRYPOINT}(" not in source:
        raise ContractError("executor")
    if "verify_transferred_inventory(" not in source:
        raise ContractError("executor")
    if "promote_no_replace(" not in source:
        raise ContractError("executor")
    if "unclassified-error" not in source:
        raise ContractError("executor")
    if "except Exception" not in source:
        raise ContractError("executor")
    if "except BaseException" in source:
        raise ContractError("executor")
    for marker in _FORBIDDEN:
        if marker in source:
            raise ContractError("executor")


def _require_historical() -> None:
    root = repo_root()
    for relative in _HISTORICAL:
        source = (root / relative).read_text(encoding="utf-8")
        if "verify_transferred_inventory(" not in source:
            raise ContractError("history")
        if "def execute_attempt(" not in source:
            raise ContractError("history")


def _load_review() -> dict[str, Any]:
    """Load the accepted review and require the computed digest."""
    loaded = json.loads((repo_root() / _REVIEW).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ContractError("review")
    if (
        loaded.get("reviewDigest") != review_digest(loaded)
        or loaded.get("reviewDigest") != _REVIEW_DIGEST
    ):
        raise ContractError("review-digest")
    expected = {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "contractDigest": "8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8",
        "disposition": DISPOSITION,
        "durableExternalRootVerified": False,
        "empiricalScreenPassed": False,
        "graphPolicyDigest": "0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8",
        "graphPolicyResolved": False,
        "independentOperatorApprovalReady": False,
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "requiredGitHubChecksReadBack": False,
        "reviewStatus": "accepted-by-principal-systems-architect",
        "selectionOutcome": "no-selection",
        "sessionId": "intelligence-track-12p0",
        "syntheticEndToEndPassed": True,
        "verdict": "ACQUISITION EXECUTOR REHEARSED AND HARDENED",
        "weightedScore": None,
    }
    for key, value in expected.items():
        if loaded.get(key) != value:
            raise ContractError("review")
    return loaded
