"""Track 12M implementation-review command.

The validator reads sealed records. It does not load a runtime library, transfer
a payload, create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12m_implementation_review import (
    load_track12m_implementation_review,
)

VALIDATION = ("track12m-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12M review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12m-implementation-review-validation":
        raise KeyError(command)
    document = load_track12m_implementation_review()
    abi = document["abiContract"]
    historical = document["historicalPreservation"]
    boundaries = document["securityBoundaries"]
    if (
        not isinstance(abi, dict)
        or not isinstance(historical, dict)
        or not isinstance(boundaries, dict)
    ):
        raise KeyError(command)
    return {
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "contractDigest": document["contractDigest"],
        "disposition": document["disposition"],
        "empiricalScreenPassed": False,
        "historicalMutation": historical["historicalMutation"],
        "historicalReviewDigest": historical["historicalReviewDigest"],
        "mechanism": document["mechanism"],
        "newAcquisitionPlanCreated": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "reviewDigest": document["reviewDigest"],
        "runInvoked": boundaries["runInvoked"],
        "runtimeSourceAuthoritySealed": True,
        "selectionOutcome": "no-selection",
        "sessionCreated": boundaries["sessionCreated"],
        "status": "ok",
        "verdict": document["verdict"],
        "weightedScore": None,
    }
