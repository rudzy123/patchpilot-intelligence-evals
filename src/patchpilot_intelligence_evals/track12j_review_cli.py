"""Track 12J implementation-review command.

The validator reads sealed records. It does not contact a network, transfer a
payload, create a root, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12j_implementation_review import (
    load_track12j_implementation_review,
)

VALIDATION = ("track12j-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12J review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12j-implementation-review-validation":
        raise KeyError(command)
    document = load_track12j_implementation_review()
    digests = document["sealedDigests"]
    if not isinstance(digests, dict):
        raise KeyError(command)
    return {
        "acquisitionAuthorized": False,
        "attemptId": document["attemptId"],
        "authorityVersion": document["authorityVersion"],
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "correctedAcquisitionPlanUpdateAuthorized": False,
        "decidingGate": document["decidingGate"],
        "operatorApproval": document["operatorApproval"],
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "reviewDigest": document["reviewDigest"],
        "runtimeSourceAuthoritySealed": False,
        "runtimeSourceDisposition": document["runtimeSourceDisposition"],
        "selectionOutcome": "no-selection",
        "sourceAuthorityDigest": digests["sourceAuthorityRecord"],
        "status": "ok",
        "verdict": document["verdict"],
        "weightedScore": None,
    }
