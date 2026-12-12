"""CPU provider ABI contract command.

The validator reads the committed contract. It does not load a runtime library,
create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.cpu_provider_abi import load_cpu_provider_abi_contract

VALIDATION = ("cpu-provider-abi-validation",)


def register(commands: Any) -> None:
    """Add the CPU provider ABI validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the contract and return its frozen summary."""
    if command != "cpu-provider-abi-validation":
        raise KeyError(command)
    document = load_cpu_provider_abi_contract()
    return {
        "acquisitionAuthorized": False,
        "attemptId": document["attemptId"],
        "attemptMayResume": False,
        "calibrationStatus": "not-approved",
        "candidateBytesTransferred": 0,
        "candidateExecuted": False,
        "comparisonWinner": None,
        "consumedAttemptReusable": False,
        "contractDigest": document["contractDigest"],
        "cpuTableMemberPresent": False,
        "disposition": document["disposition"],
        "dynamicVerificationPerformed": False,
        "empiricalScreenPassed": False,
        "libraryLoadedByThisContract": False,
        "mechanism": document["mechanism"],
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "reviewStatus": document["reviewStatus"],
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "sessionCreated": False,
        "status": "ok",
        "weightedScore": None,
    }
