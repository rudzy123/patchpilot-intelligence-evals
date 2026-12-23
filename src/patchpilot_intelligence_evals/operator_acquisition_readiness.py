"""Track 12P-2 consolidated operator-readiness record.

The record classifies four independent gates. It does not authorize live
execution, payload transfer, operator approval, or host setup.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_digest as closed_graph_digest,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.durable_storage_proposal import (
    policy_digest as storage_digest,
)
from patchpilot_intelligence_evals.durable_storage_proposal import (
    policy_document as storage_policy,
)
from patchpilot_intelligence_evals.github_executor_authority import (
    policy_digest as github_digest,
)
from patchpilot_intelligence_evals.github_executor_authority import (
    policy_document as github_policy,
)
from patchpilot_intelligence_evals.graph_policy_continuity import (
    GRAPH_POLICY_DIGEST,
)
from patchpilot_intelligence_evals.graph_policy_continuity import (
    policy_digest as graph_digest,
)
from patchpilot_intelligence_evals.graph_policy_continuity import (
    policy_document as graph_policy,
)
from patchpilot_intelligence_evals.live_acquisition_readiness import (
    load_record as load_track12p1_record,
)
from patchpilot_intelligence_evals.live_acquisition_readiness import (
    record_digest as track12p1_record_digest,
)
from patchpilot_intelligence_evals.operator_signing_boundary import (
    policy_digest as signing_digest,
)
from patchpilot_intelligence_evals.operator_signing_boundary import (
    policy_document as signing_policy,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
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

SCHEMA_NAME = "operator-acquisition-readiness"
_RECORD = Path("candidates/authorization/operator-acquisition-readiness.json")
CONTRACT_VERSION = "operator-acquisition-readiness-1.0.0"
SESSION_ID = "intelligence-track-12p2"
DISPOSITION = "operator-readiness-blocked"
REVIEW_STATUS = "pending-principal-architect-review"
TRACK12N_ATTEMPT = "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"


class OperatorReadinessError(ValueError):
    """The operator-readiness record failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_record() -> dict[str, Any]:
    """Return the unsigned readiness record."""
    if track12p1_record_digest() != TRACK12P1_READINESS:
        raise OperatorReadinessError("history")
    review = load_track12p1_implementation_review()
    if review["reviewDigest"] != TRACK12P1_REVIEW:
        raise OperatorReadinessError("history")
    if closed_graph_digest() != GRAPH_POLICY_DIGEST:
        raise OperatorReadinessError("graph")
    signing = signing_policy()
    github = github_policy()
    storage = storage_policy()
    graph = graph_policy()
    gates = {
        "durableStorage": {
            "evidenceDigest": storage_digest(),
            "residual": "operator-setup-not-performed",
            "status": "awaiting-operator-action",
        },
        "executorSha": {
            "evidenceDigest": github_digest(),
            "residual": "future-acquisition-session-merged-executor-sha",
            "status": "pending-future-executor-sha",
        },
        "graphPolicy": {
            "evidenceDigest": graph_digest(),
            "residual": "actual-smollm3-graph-unobserved",
            "status": "passed",
        },
        "operatorSigning": {
            "evidenceDigest": signing_digest(),
            "residual": "isolated-operator-signer-not-demonstrated",
            "status": "blocked",
        },
    }
    return {
        "acquisitionAuthorized": False,
        "candidateExecuted": False,
        "closedGraphPolicyDigest": GRAPH_POLICY_DIGEST,
        "contractVersion": CONTRACT_VERSION,
        "disposition": DISPOSITION,
        "empiricalScreenPassed": False,
        "gates": gates,
        "githubAuthority": github,
        "graphPolicyContinuity": graph,
        "liveExecutionAuthorized": False,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "reviewStatus": REVIEW_STATUS,
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "signingBoundary": signing,
        "storageProposal": storage,
        "track12nAttemptConsumed": True,
        "track12nAttemptId": TRACK12N_ATTEMPT,
        "track12p1ReadinessDigest": TRACK12P1_READINESS,
        "track12p1ReviewDigest": TRACK12P1_REVIEW,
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
        raise OperatorReadinessError("authority")
    if all(gate["status"] == "passed" for gate in sealed["gates"].values()):
        raise OperatorReadinessError("authority")
    return sealed


def record_digest() -> str:
    """Return the sealed readiness digest."""
    return str(record_document()["readinessDigest"])


def record_schema() -> dict[str, Any]:
    """Return the closed schema for the readiness record."""
    return closed_const_schema(
        SCHEMA_NAME, "Operator acquisition readiness record", record_document()
    )


def load_record(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_record_uncached, root)


def _load_record_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    expected = record_document()
    if not isinstance(loaded, dict) or loaded != expected:
        raise OperatorReadinessError("record-drift")
    try:
        validate(SCHEMA_NAME, loaded)
    except SchemaValidationError as exc:
        raise OperatorReadinessError("schema") from exc
    historical = load_track12p1_record()
    if historical["readinessDigest"] != TRACK12P1_READINESS:
        raise OperatorReadinessError("history")
    return cast(dict[str, Any], loaded)
