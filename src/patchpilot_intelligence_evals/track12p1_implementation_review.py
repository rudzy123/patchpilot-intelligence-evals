"""Accepted Track 12P-1 implementation review.

The validator reads the sealed review and the live readiness record. It does
not transfer a payload, create an external root, generate a signing key, load
a graph, create a session, issue operator approval, or call Run.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.live_acquisition_readiness import (
    DISPOSITION,
    load_record,
    record_digest,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)
from patchpilot_intelligence_evals.track12o_implementation_review import (
    load_track12o_implementation_review,
)

_RECORD = Path("candidates/authorization/track12p1-implementation-review.json")
REVIEW_DIGEST = "55d7fd204748808e7d261277199a7cc71df25596e7bb25fe90b02c03f52adadf"
READINESS_DIGEST = "85a895f391b429a5e51ea48645d7c38b8f0c7e342ca21c33b677ad8c7deeeac9"
GRAPH_POLICY_DIGEST = "57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d"
TRACK12N_ATTEMPT = "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"
TRACK12N_REVIEW = "92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35"
TRACK12O_CONTRACT = "dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f"
TRACK12O_REVIEW = "dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6"
TRACK12P0_CONTRACT = "8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8"
TRACK12P0_REVIEW = "73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1"
SESSION_ID = "intelligence-track-12p1"
VERDICT = "LIVE ACQUISITION READINESS BLOCKED"


class ReviewError(ValueError):
    """A Track 12P-1 review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def load_track12p1_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12p1_implementation_review_uncached, root)


def _load_track12p1_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the accepted review and require the computed digest and frozen fields."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ReviewError("record-type")
    document = cast(dict[str, Any], loaded)
    if document.get("reviewDigest") != review_digest(document):
        raise ReviewError("review-digest")
    if document.get("reviewDigest") != REVIEW_DIGEST:
        raise ReviewError("review-digest")
    _require_fields(document)
    _require_live_authority()
    return document


def _require_fields(document: dict[str, Any]) -> None:
    expected = {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "closedGraphPolicyDigest": GRAPH_POLICY_DIGEST,
        "comparisonWinner": None,
        "disposition": DISPOSITION,
        "empiricalScreenPassed": False,
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "readinessDigest": READINESS_DIGEST,
        "readinessReviewStatus": "pending-principal-architect-review",
        "reviewStatus": "accepted-by-principal-systems-architect",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "verdict": VERDICT,
        "weightedScore": None,
    }
    for key, value in expected.items():
        if document.get(key) != value:
            raise ReviewError("review")
    gates = {
        "gateA": "blocked",
        "gateB": "pending-post-merge",
        "gateC": "awaiting-operator-evidence",
        "gateD": "passed",
    }
    for key, status in gates.items():
        gate = document.get(key)
        if not isinstance(gate, dict) or gate.get("gate") != status:
            raise ReviewError("gates")
    gate_a = document["gateA"]
    if (
        gate_a.get("ed25519OpensslVerifierImplemented") is not True
        or gate_a.get("syntheticSignatureTestsPassed") is not True
        or gate_a.get("operatorSignerIndependenceDemonstrated") is not False
        or gate_a.get("realPrivateKeyGenerated") is not False
        or gate_a.get("realPrivateKeyAccessed") is not False
    ):
        raise ReviewError("gate-a")
    gate_b = document["gateB"]
    if (
        gate_b.get("rulesetId") != 26864084
        or gate_b.get("track12p1MergedShaExists") is not False
        or gate_b.get("prHeadChecksSuccessful")
        != [
            "Quality",
            "Tests",
            "Repository Contracts",
            "Analyze",
            "Dependency Review",
            "CodeQL",
        ]
        or gate_b.get("mergeCommitChecksSuccessful")
        != ["Quality", "Tests", "Repository Contracts", "Analyze"]
    ):
        raise ReviewError("gate-b")
    gate_c = document["gateC"]
    if (
        gate_c.get("proposedFutureOperatorLocation") != "/srv/patchpilot-evals-artifacts"
        or gate_c.get("proposedFutureOperatorLocationCreated") is not False
        or gate_c.get("proposedFutureOperatorLocationApproved") is not False
        or gate_c.get("noRootCreatedChmoddedMovedOrModified") is not True
    ):
        raise ReviewError("gate-c")
    gate_d = document["gateD"]
    if (
        gate_d.get("graphPolicyDigest") != GRAPH_POLICY_DIGEST
        or gate_d.get("blanketComMicrosoftAuthorization") is not False
        or gate_d.get("actualSmolLM3GraphObserved") is not False
        or gate_d.get("passedAs") != "prospective-policy"
        or gate_d.get("rejectedType") != "bfloat16"
    ):
        raise ReviewError("gate-d")
    history = document.get("historicalPreservation")
    if not isinstance(history, dict):
        raise ReviewError("history")
    if (
        history.get("track12nAttemptConsumed") is not True
        or history.get("track12nInventoryGate") != "failed"
        or history.get("track12oCanonicalizationAccepted") is not True
        or history.get("track12p0SyntheticExecutorAccepted") is not True
        or history.get("historicalRecordModified") is not False
        or history.get("preservedPayloadModified") is not False
    ):
        raise ReviewError("history")


def _require_live_authority() -> None:
    record = load_record()
    if (
        record["readinessDigest"] != record_digest()
        or record["readinessDigest"] != READINESS_DIGEST
    ):
        raise ReviewError("readiness")
    if record["disposition"] != DISPOSITION:
        raise ReviewError("readiness")
    if record["reviewStatus"] != "pending-principal-architect-review":
        raise ReviewError("readiness")
    if record["liveExecutionAuthorized"] is not False:
        raise ReviewError("authority")
    review_n = load_track12n_implementation_review()
    review_o = load_track12o_implementation_review()
    if review_n["attemptId"] != TRACK12N_ATTEMPT or review_n["attemptConsumed"] is not True:
        raise ReviewError("history")
    defect = review_n.get("inventoryDefect")
    if not isinstance(defect, dict) or defect.get("inventoryVerificationGate") != "failed":
        raise ReviewError("history")
    if review_n["reviewDigest"] != TRACK12N_REVIEW:
        raise ReviewError("history")
    if (
        review_o["contractDigest"] != TRACK12O_CONTRACT
        or review_o["reviewDigest"] != TRACK12O_REVIEW
    ):
        raise ReviewError("history")
