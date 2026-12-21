"""Track 12P-1 readiness validators.

The validators read committed records and live policy modules. They do not
transfer a payload, create a real external root, load a graph, create a
session, issue operator approval, or call Run.
"""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.acquisition_ci_attestation import policy_document as ci_policy
from patchpilot_intelligence_evals.acquisition_executor_contract import (
    TRACK12N_ATTEMPT,
    load_contract,
)
from patchpilot_intelligence_evals.acquisition_executor_contract import (
    contract_digest as track12p0_contract_digest,
)
from patchpilot_intelligence_evals.acquisition_operator_approval import (
    policy_document as approval_policy,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    ClosedGraphPolicyError,
    refuse_actual_graph,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_digest as closed_graph_digest,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_document as closed_graph_policy,
)
from patchpilot_intelligence_evals.durable_storage_readiness import (
    policy_document as storage_policy,
)
from patchpilot_intelligence_evals.durable_storage_readiness import recomputed_capacity
from patchpilot_intelligence_evals.live_acquisition_readiness import (
    DISPOSITION,
    TRACK12P0_CONTRACT,
    TRACK12P0_REVIEW,
    ReadinessError,
    load_record,
    record_digest,
)
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)
from patchpilot_intelligence_evals.track12o_implementation_review import (
    load_track12o_implementation_review,
)

VALIDATION = (
    "independent-operator-approval-validation",
    "executor-sha-attestation-validation",
    "durable-storage-policy-validation",
    "closed-graph-operator-policy-validation",
    "live-acquisition-readiness-validation",
)


def register(commands: Any) -> None:
    """Add the readiness validators."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one readiness gate or the consolidated record."""
    if command not in VALIDATION:
        raise KeyError(command)
    record = load_record()
    if record["readinessDigest"] != record_digest():
        raise ReadinessError("digest")
    _require_history()
    if command == "independent-operator-approval-validation":
        return _approval(record)
    if command == "executor-sha-attestation-validation":
        return _attestation(record)
    if command == "durable-storage-policy-validation":
        return _storage(record)
    if command == "closed-graph-operator-policy-validation":
        return _graph(record)
    return _consolidated(record)


def _require_history() -> None:
    contract = load_contract()
    if contract["contractDigest"] != TRACK12P0_CONTRACT:
        raise ReadinessError("history")
    if track12p0_contract_digest() != TRACK12P0_CONTRACT:
        raise ReadinessError("history")
    review_n = load_track12n_implementation_review()
    review_o = load_track12o_implementation_review()
    if review_n["attemptId"] != TRACK12N_ATTEMPT or review_n["attemptConsumed"] is not True:
        raise ReadinessError("history")
    if review_o["contractDigest"] != contract["track12oContractDigest"]:
        raise ReadinessError("history")


def _approval(record: dict[str, Any]) -> dict[str, Any]:
    policy = approval_policy()
    if policy != record["approvalPolicy"] or policy["status"] != "blocked":
        raise ReadinessError("approval")
    if policy["independenceDemonstrated"] is not False:
        raise ReadinessError("approval")
    if policy["realOperatorApprovalIssued"] is not False:
        raise ReadinessError("approval")
    return {
        "gate": "operatorApproval",
        "independenceDemonstrated": False,
        "operatorApproval": "not-issued",
        "status": "blocked",
        "validation": "ok",
    }


def _attestation(record: dict[str, Any]) -> dict[str, Any]:
    policy = ci_policy()
    if policy != record["attestationPolicy"] or policy["status"] != "pending-post-merge":
        raise ReadinessError("attestation")
    return {
        "futureLiveSha": policy["futureLiveSha"],
        "gate": "executorSha",
        "postMergeReadBackRequired": True,
        "status": "pending-post-merge",
        "validation": "ok",
    }


def _storage(record: dict[str, Any]) -> dict[str, Any]:
    policy = storage_policy()
    capacity = recomputed_capacity()
    if policy != record["storagePolicy"] or policy["status"] != "awaiting-operator-evidence":
        raise ReadinessError("storage")
    if policy["requiredFreeBytes"] != capacity["requiredFreeBytes"]:
        raise ReadinessError("storage")
    if policy["rootCreated"] is not False:
        raise ReadinessError("storage")
    return {
        "gate": "durableStorage",
        "requiredFreeBytes": capacity["requiredFreeBytes"],
        "rootCreated": False,
        "status": "awaiting-operator-evidence",
        "validation": "ok",
    }


def _graph(record: dict[str, Any]) -> dict[str, Any]:
    policy = closed_graph_policy()
    if policy != record["closedGraphPolicy"]:
        raise ReadinessError("graph")
    if closed_graph_digest() != record["closedGraphPolicyDigest"]:
        raise ReadinessError("graph")
    if policy["blanketComMicrosoftExemption"] is not False:
        raise ReadinessError("graph")
    if policy["actualGraphOperators"] != "unobserved":
        raise ReadinessError("graph")
    try:
        refuse_actual_graph()
    except ClosedGraphPolicyError as exc:
        if exc.code != "actual-graph-unobserved":
            raise ReadinessError("graph") from exc
    else:
        raise ReadinessError("graph")
    return {
        "actualGraphOperators": "unobserved",
        "blanketComMicrosoftExemption": False,
        "closedGraphPolicyDigest": record["closedGraphPolicyDigest"],
        "gate": "graphPolicy",
        "status": "passed",
        "validation": "ok",
    }


def _consolidated(record: dict[str, Any]) -> dict[str, Any]:
    if record["disposition"] != DISPOSITION:
        raise ReadinessError("disposition")
    if record["liveExecutionAuthorized"] is not False:
        raise ReadinessError("authority")
    if record["track12p0ReviewDigest"] != TRACK12P0_REVIEW:
        raise ReadinessError("history")
    statuses = {name: gate["status"] for name, gate in record["gates"].items()}
    if statuses != {
        "durableStorage": "awaiting-operator-evidence",
        "executorSha": "pending-post-merge",
        "graphPolicy": "passed",
        "operatorApproval": "blocked",
    }:
        raise ReadinessError("gates")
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
