"""Track 12L implementation-review command.

The validator reads sealed records. It does not transfer a payload, resume the
consumed attempt, mutate an external root, load a graph, create a session, or
call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12l_implementation_review import (
    load_track12l_implementation_review,
)

VALIDATION = ("track12l-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12L review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12l-implementation-review-validation":
        raise KeyError(command)
    document = load_track12l_implementation_review()
    approval = document["approvalBinding"]
    provider = document["providerBinding"]
    candidate = document["candidateAcquisition"]
    proof = document["loadProof"]
    if (
        not isinstance(approval, dict)
        or not isinstance(provider, dict)
        or not isinstance(candidate, dict)
        or not isinstance(proof, dict)
    ):
        raise KeyError(command)
    return {
        "acquisitionAuthorized": False,
        "approvalBinding": approval["binding"],
        "attemptConsumed": True,
        "attemptId": document["attemptId"],
        "attemptState": document["attemptState"],
        "calibrationStatus": "not-approved",
        "candidateBytesTransferred": candidate["bytesTransferred"],
        "candidateQuarantine": candidate["quarantine"],
        "candidateVerificationSeal": document["candidateVerificationSeal"],
        "closeoutDigest": document["closeoutDigest"],
        "comparisonWinner": None,
        "failureCode": document["failureCode"],
        "graphInspection": document["graphInspection"],
        "productionReady": False,
        "promotion": document["promotion"],
        "providerBinding": provider["binding"],
        "reviewDigest": document["reviewDigest"],
        "runInvoked": False,
        "runtimeVerificationSeal": document["runtimeVerificationSeal"],
        "selectionOutcome": "no-selection",
        "sessionCreated": proof["sessionCreated"],
        "status": "ok",
        "verdict": document["verdict"],
        "weightedScore": None,
    }
