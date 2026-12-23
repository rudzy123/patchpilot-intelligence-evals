"""Track 12P-2 implementation-review command.

The validator reads sealed records. It does not transfer a payload, open a
preserved attempt, create an external root, load a graph, create a session,
issue operator approval, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12p2_implementation_review import (
    load_track12p2_implementation_review,
)

VALIDATION = ("track12p2-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12P-2 review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12p2-implementation-review-validation":
        raise KeyError(command)
    document = load_track12p2_implementation_review()
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "closedGraphPolicyDigest": document["closedGraphPolicyDigest"],
        "comparisonWinner": None,
        "disposition": document["disposition"],
        "empiricalScreenPassed": False,
        "gateA": document["gateA"]["gate"],
        "gateB": document["gateB"]["gate"],
        "gateC": document["gateC"]["gate"],
        "gateD": document["gateD"]["gate"],
        "implementationAccepted": True,
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "readinessDigest": document["readinessDigest"],
        "reviewDigest": document["reviewDigest"],
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "sessionId": document["sessionId"],
        "status": "ok",
        "verdict": document["verdict"],
        "weightedScore": None,
    }
