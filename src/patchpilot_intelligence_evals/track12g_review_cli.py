"""Track 12G implementation-review command.

The validator reads sealed records. It does not contact a network, transfer a
payload, create a root, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12g_implementation_review import (
    load_track12g_implementation_review,
)

VALIDATION = ("track12g-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12G review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12g-implementation-review-validation":
        raise KeyError(command)
    document = load_track12g_implementation_review()
    return {
        "acquisitionAuthorized": False,
        "attemptId": document["attemptId"],
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "currentState": document["currentState"],
        "decidingGate": document["decidingGate"],
        "localCheckpointDigest": document["localCheckpointDigest"],
        "operatorApproval": document["operatorApproval"],
        "payloadBodyBytesAccepted": document["payloadBodyBytesAccepted"],
        "payloadTransferAuthorized": False,
        "preflightStatus": document["preflightStatus"],
        "productionReady": False,
        "reviewDigest": document["reviewDigest"],
        "selectionOutcome": "no-selection",
        "status": "ok",
        "verdict": document["verdict"],
    }
