"""Track 12E preflight commands.

The validator reads the committed authority record and does not contact a
network. The host command is outside CI. It does not call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.acquisition_preflight import (
    load_canonical_preflight,
    public_summary,
    run_live_preflight,
)
from patchpilot_intelligence_evals.track12e_implementation_review import (
    load_track12e_implementation_review,
)

VALIDATION = (
    "track12e-acquisition-preflight-validation",
    "track12e-implementation-review-validation",
)
EXECUTE = frozenset({"track12e-host-preflight"})


def register(commands: Any) -> None:
    """Add the Track 12E validator and the manual host preflight."""
    for name in VALIDATION:
        commands.add_parser(name)
    commands.add_parser("track12e-host-preflight")


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the canonical record or run the read-only host preflight."""
    if command == "track12e-acquisition-preflight-validation":
        document = load_canonical_preflight()
        return {
            "acquisitionAuthorized": False,
            "attemptId": document["attemptId"],
            "calibrationStatus": "not-approved",
            "comparisonWinner": None,
            "hostEvidenceCommitted": document["hostEvidenceCommitted"],
            "operatorApproval": document["operatorApproval"],
            "payloadBytesTransferred": document["payloadBytesTransferred"],
            "payloadTransferAuthorized": False,
            "planDigest": document["planDigest"],
            "productionReady": False,
            "selectionOutcome": "no-selection",
            "status": "ok",
        }
    if command == "track12e-implementation-review-validation":
        document = load_track12e_implementation_review()
        return {
            "acquisitionAuthorized": False,
            "attemptId": document["attemptId"],
            "calibrationStatus": "not-approved",
            "comparisonWinner": None,
            "operatorApproval": document["operatorApproval"],
            "payloadBytesTransferred": document["payloadBytesTransferred"],
            "payloadTransferAuthorized": False,
            "preflightStatus": document["preflightStatus"],
            "productionReady": False,
            "selectionOutcome": "no-selection",
            "status": "ok",
            "verdict": document["verdict"],
        }
    if command == "track12e-host-preflight":
        return public_summary(run_live_preflight())
    raise KeyError(command)
