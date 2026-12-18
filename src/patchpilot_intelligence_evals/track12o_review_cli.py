"""Track 12O implementation-review command.

The validator reads sealed records. It does not transfer a payload, open a
preserved attempt, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12o_implementation_review import (
    load_track12o_implementation_review,
)

VALIDATION = ("track12o-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12O review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12o-implementation-review-validation":
        raise KeyError(command)
    document = load_track12o_implementation_review()
    historical = document["historicalPreservation"]
    matrix = document["regressionMatrix"]
    executors = document["executorIntegration"]
    if (
        not isinstance(historical, dict)
        or not isinstance(matrix, list)
        or not isinstance(executors, list)
    ):
        raise KeyError(command)
    device = next(row for row in matrix if row["scenarioId"] == "device-node")
    if not isinstance(device, dict):
        raise KeyError(command)
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "caseCollisionDiagnostic": document["caseCollisionDiagnostic"],
        "caseCollisionFailureCode": document["caseCollisionFailureCode"],
        "comparisonWinner": None,
        "contractDigest": document["contractDigest"],
        "contractVersion": document["contractVersion"],
        "deviceNodeStatus": device["status"],
        "disposition": document["disposition"],
        "empiricalScreenPassed": False,
        "executorCount": len(executors),
        "historicalInventoryGate": document["historicalInventoryGate"],
        "historicalReviewDigest": historical["historicalReviewDigest"],
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "reviewDigest": document["reviewDigest"],
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "sessionId": document["sessionId"],
        "status": "ok",
        "track12nAttemptConsumed": True,
        "track12nAttemptId": document["track12nAttemptId"],
        "verdict": document["verdict"],
        "weightedScore": None,
    }
