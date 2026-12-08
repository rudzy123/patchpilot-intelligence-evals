"""Track 12I implementation-review command.

The validator reads sealed records. It does not contact a network, transfer a
payload, create a root, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12i_implementation_review import (
    load_track12i_implementation_review,
)

VALIDATION = ("track12i-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12I review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12i-implementation-review-validation":
        raise KeyError(command)
    document = load_track12i_implementation_review()
    return {
        "acquisitionAuthorized": False,
        "attemptId": document["attemptId"],
        "calibrationStatus": "not-approved",
        "comparisonDigest": document["comparisonDigest"],
        "comparisonWinner": None,
        "decisionDigest": document["decisionDigest"],
        "furtherWaitingRequired": False,
        "landscapeDigest": document["landscapeDigest"],
        "operatorApproval": document["operatorApproval"],
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "restorationObserved": True,
        "reviewDigest": document["reviewDigest"],
        "runtimePathDecision": document["runtimePathDecision"],
        "selectedReplacementRuntime": document["selectedReplacementRuntime"],
        "selectionOutcome": "no-selection",
        "status": "ok",
        "verdict": document["verdict"],
        "weightedScore": None,
    }
