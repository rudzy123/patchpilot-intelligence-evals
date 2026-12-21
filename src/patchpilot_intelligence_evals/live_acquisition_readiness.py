"""Track 12P-1 consolidated live-acquisition readiness record.

The record classifies four independent gates. It does not authorize live
execution, payload transfer, or operator approval.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.acquisition_ci_attestation import (
    policy_document as attestation_policy,
)
from patchpilot_intelligence_evals.acquisition_executor_contract import (
    TRACK12N_ATTEMPT,
    TRACK12O_CONTRACT_DIGEST,
    TRACK12O_REVIEW_DIGEST,
)
from patchpilot_intelligence_evals.acquisition_executor_contract import (
    contract_digest as track12p0_contract_digest,
)
from patchpilot_intelligence_evals.acquisition_graph_policy import (
    policy_digest as track12p0_graph_digest,
)
from patchpilot_intelligence_evals.acquisition_operator_approval import (
    policy_document as approval_policy,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_digest as closed_graph_digest,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_document as closed_graph_policy,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.durable_storage_readiness import (
    policy_document as storage_policy,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)

SCHEMA_NAME = "live-acquisition-readiness"
_RECORD = Path("candidates/authorization/live-acquisition-readiness.json")
CONTRACT_VERSION = "live-acquisition-readiness-1.0.0"
SESSION_ID = "intelligence-track-12p1"
DISPOSITION = "live-acquisition-readiness-blocked"
REVIEW_STATUS = "pending-principal-architect-review"
TRACK12P0_CONTRACT = "8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8"
TRACK12P0_REVIEW = "73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1"
TRACK12P0_GRAPH = "0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8"
TRACK12N_REVIEW = "92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35"


class ReadinessError(ValueError):
    """The readiness record failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def gate_digest(document: dict[str, Any]) -> str:
    """Digest one gate evidence document."""
    return sha256_text(canonical_dumps(document))


def assemble_record() -> dict[str, Any]:
    """Return the unsigned readiness record."""
    if track12p0_contract_digest() != TRACK12P0_CONTRACT:
        raise ReadinessError("history")
    if track12p0_graph_digest() != TRACK12P0_GRAPH:
        raise ReadinessError("history")
    approval = approval_policy()
    attestation = attestation_policy()
    storage = storage_policy()
    graph = closed_graph_policy()
    gates = {
        "durableStorage": {
            "evidenceDigest": gate_digest(storage),
            "residual": "operator-owned-durable-parent-unobserved",
            "status": "awaiting-operator-evidence",
        },
        "executorSha": {
            "evidenceDigest": gate_digest(attestation),
            "residual": "merged-track-12p1-sha-and-post-merge-read-back",
            "status": "pending-post-merge",
        },
        "graphPolicy": {
            "evidenceDigest": closed_graph_digest(),
            "residual": "actual-smollm3-graph-unobserved",
            "status": "passed",
        },
        "operatorApproval": {
            "evidenceDigest": gate_digest(approval),
            "residual": "isolated-operator-signer-not-demonstrated",
            "status": "blocked",
        },
    }
    return {
        "acquisitionAuthorized": False,
        "approvalPolicy": approval,
        "attestationPolicy": attestation,
        "candidateExecuted": False,
        "closedGraphPolicy": graph,
        "closedGraphPolicyDigest": closed_graph_digest(),
        "contractVersion": CONTRACT_VERSION,
        "disposition": DISPOSITION,
        "empiricalScreenPassed": False,
        "gates": gates,
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "reviewStatus": REVIEW_STATUS,
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "storagePolicy": storage,
        "track12nAttemptConsumed": True,
        "track12nAttemptId": TRACK12N_ATTEMPT,
        "track12nReviewDigest": TRACK12N_REVIEW,
        "track12oContractDigest": TRACK12O_CONTRACT_DIGEST,
        "track12oReviewDigest": TRACK12O_REVIEW_DIGEST,
        "track12p0ContractDigest": TRACK12P0_CONTRACT,
        "track12p0GraphPolicyDigest": TRACK12P0_GRAPH,
        "track12p0ReviewDigest": TRACK12P0_REVIEW,
        "weightedScore": None,
    }


def record_document() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_record_document_uncached)


def _record_document_uncached() -> dict[str, Any]:
    """Seal the readiness record."""
    document = assemble_record()
    sealed = dict(document)
    sealed["readinessDigest"] = sha256_text(canonical_dumps(document))
    reject_sensitive(sealed)
    if sealed["liveExecutionAuthorized"] is not False:
        raise ReadinessError("authority")
    if any(gate["status"] == "passed" for gate in sealed["gates"].values()) and all(
        gate["status"] == "passed" for gate in sealed["gates"].values()
    ):
        raise ReadinessError("authority")
    return sealed


def record_digest() -> str:
    """Return the sealed readiness digest."""
    return str(record_document()["readinessDigest"])


def record_schema() -> dict[str, Any]:
    """Return the closed schema for the readiness record."""
    return closed_const_schema(SCHEMA_NAME, "Live acquisition readiness record", record_document())


def load_record(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_record_uncached, root)


def _load_record_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    expected = record_document()
    if not isinstance(loaded, dict) or loaded != expected:
        raise ReadinessError("record-drift")
    try:
        validate(SCHEMA_NAME, loaded)
    except SchemaValidationError as exc:
        raise ReadinessError("schema") from exc
    return cast(dict[str, Any], loaded)
