"""Track 12P-2 operator-readiness validators.

The validators read committed records and live policy modules. They do not
transfer a payload, create a real external root, generate a signing key, load
a graph, create a session, issue operator approval, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.closed_graph_operator_policy import policy_digest as graph_digest
from patchpilot_intelligence_evals.durable_storage_proposal import policy_document as storage_policy
from patchpilot_intelligence_evals.github_executor_authority import policy_document as github_policy
from patchpilot_intelligence_evals.graph_policy_continuity import GRAPH_POLICY_DIGEST
from patchpilot_intelligence_evals.graph_policy_continuity import (
    policy_document as graph_policy,
)
from patchpilot_intelligence_evals.operator_acquisition_readiness import (
    DISPOSITION,
    OperatorReadinessError,
    load_record,
    record_digest,
)
from patchpilot_intelligence_evals.operator_signing_boundary import (
    policy_document as signing_policy,
)
from patchpilot_intelligence_evals.track12p1_implementation_review import (
    READINESS_DIGEST as TRACK12P1_READINESS,
)
from patchpilot_intelligence_evals.track12p1_implementation_review import (
    REVIEW_DIGEST as TRACK12P1_REVIEW,
)
from patchpilot_intelligence_evals.track12p1_implementation_review import (
    load_track12p1_implementation_review,
)

VALIDATION = (
    "independent-operator-signing-validation",
    "github-executor-authority-validation",
    "durable-storage-proposal-validation",
    "graph-policy-continuity-validation",
    "operator-acquisition-readiness-validation",
)


def register(commands: Any) -> None:
    """Add the operator-readiness validators."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one readiness gate or the consolidated record."""
    if command not in VALIDATION:
        raise KeyError(command)
    record = load_record()
    if record["readinessDigest"] != record_digest():
        raise OperatorReadinessError("digest")
    _require_history()
    if command == "independent-operator-signing-validation":
        return _signing(record)
    if command == "github-executor-authority-validation":
        return _github(record)
    if command == "durable-storage-proposal-validation":
        return _storage(record)
    if command == "graph-policy-continuity-validation":
        return _graph(record)
    return _consolidated(record)


def _require_history() -> None:
    review = load_track12p1_implementation_review()
    if review["reviewDigest"] != TRACK12P1_REVIEW:
        raise OperatorReadinessError("history")
    if review["readinessDigest"] != TRACK12P1_READINESS:
        raise OperatorReadinessError("history")
    if graph_digest() != GRAPH_POLICY_DIGEST:
        raise OperatorReadinessError("graph")


def _signing(record: dict[str, Any]) -> dict[str, Any]:
    policy = signing_policy()
    if policy != record["signingBoundary"] or policy["status"] != "blocked":
        raise OperatorReadinessError("signing")
    if policy["independenceDemonstrated"] is not False:
        raise OperatorReadinessError("signing")
    if policy["realOperatorApprovalIssued"] is not False:
        raise OperatorReadinessError("signing")
    return {
        "gate": "operatorSigning",
        "independenceDemonstrated": False,
        "operatorApproval": "not-issued",
        "status": "blocked",
        "validation": "ok",
    }


def _github(record: dict[str, Any]) -> dict[str, Any]:
    policy = github_policy()
    if policy != record["githubAuthority"] or policy["status"] != "pending-future-executor-sha":
        raise OperatorReadinessError("github")
    if policy["githubSettingsModified"] is not False:
        raise OperatorReadinessError("github")
    return {
        "futureLiveSha": policy["futureLiveSha"],
        "gate": "executorSha",
        "mergedTrack12p1ExecutorSha": policy["mergedTrack12p1ExecutorSha"],
        "status": "pending-future-executor-sha",
        "validation": "ok",
    }


def _storage(record: dict[str, Any]) -> dict[str, Any]:
    policy = storage_policy()
    if policy != record["storageProposal"] or policy["status"] != "awaiting-operator-action":
        raise OperatorReadinessError("storage")
    if policy["proposedPathCreated"] is not False:
        raise OperatorReadinessError("storage")
    if policy["rootCreatedOrModified"] is not False:
        raise OperatorReadinessError("storage")
    return {
        "gate": "durableStorage",
        "proposedPathCreated": False,
        "requiredFreeBytes": policy["requiredFreeBytes"],
        "status": "awaiting-operator-action",
        "validation": "ok",
    }


def _graph(record: dict[str, Any]) -> dict[str, Any]:
    policy = graph_policy()
    if policy != record["graphPolicyContinuity"] or policy["status"] != "passed":
        raise OperatorReadinessError("graph")
    if policy["closedGraphPolicyDigest"] != GRAPH_POLICY_DIGEST:
        raise OperatorReadinessError("graph")
    if policy["blanketComMicrosoftAuthorization"] is not False:
        raise OperatorReadinessError("graph")
    if policy["actualSmolLM3GraphObserved"] is not False:
        raise OperatorReadinessError("graph")
    return {
        "actualSmolLM3GraphObserved": False,
        "blanketComMicrosoftAuthorization": False,
        "closedGraphPolicyDigest": GRAPH_POLICY_DIGEST,
        "gate": "graphPolicy",
        "status": "passed",
        "validation": "ok",
    }


def _consolidated(record: dict[str, Any]) -> dict[str, Any]:
    if record["disposition"] != DISPOSITION:
        raise OperatorReadinessError("disposition")
    if record["liveExecutionAuthorized"] is not False:
        raise OperatorReadinessError("authority")
    statuses = {name: gate["status"] for name, gate in record["gates"].items()}
    if statuses != {
        "durableStorage": "awaiting-operator-action",
        "executorSha": "pending-future-executor-sha",
        "graphPolicy": "passed",
        "operatorSigning": "blocked",
    }:
        raise OperatorReadinessError("gates")
    return {
        "acquisitionAuthorized": False,
        "candidateExecuted": False,
        "disposition": DISPOSITION,
        "gates": statuses,
        "liveExecutionAuthorized": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "readinessDigest": record["readinessDigest"],
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "sessionId": record["sessionId"],
        "status": "ok",
        "weightedScore": None,
    }
