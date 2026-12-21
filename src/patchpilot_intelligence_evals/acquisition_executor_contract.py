"""Track 12P-0 acquisition-executor rehearsal contract.

The contract binds the parameterized executor, journal, proposed graph
policy, and durable-root requirements. It does not authorize a live transfer.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.acquisition_code_identity import REQUIRED_CHECKS
from patchpilot_intelligence_evals.acquisition_durable_root import (
    approval_binding_requirements,
)
from patchpilot_intelligence_evals.acquisition_durable_root import (
    policy_document as durable_root_policy,
)
from patchpilot_intelligence_evals.acquisition_executor import ENTRYPOINT
from patchpilot_intelligence_evals.acquisition_graph_policy import policy_digest, policy_document
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)

SCHEMA_NAME = "acquisition-executor-rehearsal-contract"
_RECORD = Path("candidates/authorization/acquisition-executor-rehearsal-contract.json")
CONTRACT_VERSION = "acquisition-executor-rehearsal-1.0.0"
DISPOSITION = "acquisition-executor-rehearsed-and-hardened"
REVIEW_STATUS = "pending-principal-architect-review"
SESSION_ID = "intelligence-track-12p0"
TRACK12O_CONTRACT_DIGEST = "dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f"
TRACK12O_REVIEW_DIGEST = "dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6"
TRACK12N_ATTEMPT = "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"
TRACK12L_ATTEMPT = "fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064"


class ContractError(ValueError):
    """The rehearsal contract failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_contract() -> dict[str, Any]:
    """Return the unsigned rehearsal contract."""
    return {
        "acquisitionAuthorized": False,
        "agentWritableApprovalIsIndependent": False,
        "approvalBinding": dict(approval_binding_requirements()),
        "candidateExecuted": False,
        "consumedAttempts": [TRACK12L_ATTEMPT, TRACK12N_ATTEMPT],
        "contractVersion": CONTRACT_VERSION,
        "disposition": DISPOSITION,
        "durableRootPolicy": durable_root_policy(),
        "empiricalScreenPassed": False,
        "entrypoint": ENTRYPOINT,
        "graphPolicy": policy_document(),
        "graphPolicyDigest": policy_digest(),
        "historicalExecutorsPreserved": True,
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "requiredChecks": list(REQUIRED_CHECKS),
        "reviewStatus": REVIEW_STATUS,
        "rulesetApplicationClaimed": False,
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "syntheticEndToEndRequired": True,
        "track12oContractDigest": TRACK12O_CONTRACT_DIGEST,
        "track12oReviewDigest": TRACK12O_REVIEW_DIGEST,
        "weightedScore": None,
    }


def contract_document() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_contract_document_uncached)


def _contract_document_uncached() -> dict[str, Any]:
    """Seal the contract."""
    document = assemble_contract()
    sealed = dict(document)
    sealed["contractDigest"] = sha256_text(canonical_dumps(document))
    reject_sensitive(sealed)
    return sealed


def contract_digest() -> str:
    """Return the sealed contract digest."""
    return str(contract_document()["contractDigest"])


def contract_schema() -> dict[str, Any]:
    """Return the closed schema for the contract."""
    return closed_const_schema(
        SCHEMA_NAME, "Acquisition executor rehearsal contract", contract_document()
    )


def load_contract(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_contract_uncached, root)


def _load_contract_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed contract and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    expected = contract_document()
    if not isinstance(loaded, dict) or loaded != expected:
        raise ContractError("record-drift")
    try:
        validate(SCHEMA_NAME, loaded)
    except SchemaValidationError as exc:
        raise ContractError("schema") from exc
    return cast(dict[str, Any], loaded)
