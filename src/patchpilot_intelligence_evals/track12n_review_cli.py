"""Track 12N implementation-review command.

The validator reads sealed records. It does not transfer a payload, resume the
consumed attempt, modify the inventory comparator, mutate an external root,
load a graph, create a session, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)

VALIDATION = ("track12n-implementation-review-validation",)


def register(commands: Any) -> None:
    """Add the Track 12N review validator."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate the accepted review and return its frozen summary."""
    if command != "track12n-implementation-review-validation":
        raise KeyError(command)
    document = load_track12n_implementation_review()
    approval = document["approvalBinding"]
    defect = document["inventoryDefect"]
    proof = document["loadProof"]
    closure = document["dependencyClosure"]
    abi = document["cpuAbiStaticCheck"]
    archive = document["archiveEvidence"]
    library = document["libraryEvidence"]
    if (
        not isinstance(approval, dict)
        or not isinstance(defect, dict)
        or not isinstance(proof, dict)
        or not isinstance(closure, dict)
        or not isinstance(abi, dict)
        or not isinstance(archive, dict)
        or not isinstance(library, dict)
    ):
        raise KeyError(command)
    return {
        "acceptedBodyBytes": document["acceptedBodyBytes"],
        "acquisitionAuthorized": False,
        "approvalBinding": approval["binding"],
        "attemptConsumed": True,
        "attemptId": document["attemptId"],
        "attemptState": document["attemptState"],
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "candidateFileCount": defect["expectedFileCount"],
        "candidateSha256": "matched",
        "candidateSizes": "matched",
        "candidateVerificationSeal": document["candidateVerificationSeal"],
        "closeoutDigest": document["closeoutDigest"],
        "comparisonWinner": None,
        "cpuAbiStaticCheck": abi["result"],
        "dependencyClosure": closure["status"],
        "dynamicProviderBindingVerified": False,
        "empiricalScreenPassed": False,
        "externalDataConfinement": proof["externalDataConfinement"],
        "failedCheckBypassed": False,
        "failureCode": document["failureCode"],
        "graphInspection": document["graphInspection"],
        "inventoryMembership": defect["inventoryMembership"],
        "inventoryOrderingComparison": defect["inventoryOrderingComparison"],
        "inventoryVerificationGate": defect["inventoryVerificationGate"],
        "principalArchitectCheckpointReview": approval["principalArchitectCheckpointReview"],
        "productionReady": False,
        "promotion": document["promotion"],
        "reviewDigest": document["reviewDigest"],
        "runInvoked": False,
        "runtimeArchiveSha256": archive["sha256Status"],
        "runtimeLibrarySha256": library["sha256Status"],
        "runtimeVerificationSeal": document["runtimeVerificationSeal"],
        "sandboxLaunched": False,
        "selectionOutcome": "no-selection",
        "sessionCreated": proof["sessionCreated"],
        "status": "ok",
        "verdict": document["verdict"],
        "weightedScore": None,
    }
