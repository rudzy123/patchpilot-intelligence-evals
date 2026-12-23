"""Track 12P-2 closed graph-policy continuity.

The merged prospective tuple stays unchanged. The preserved Track 12N graph is
not opened. Blanket com.microsoft allowance stays prohibited.
"""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    CLOSED_TUPLE,
    ClosedGraphPolicyError,
    closed_allowlist,
    refuse_actual_graph,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_digest as closed_graph_digest,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    policy_document as closed_graph_policy,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text

POLICY_VERSION = "graph-policy-continuity-1.0.0"
GRAPH_POLICY_DIGEST = "57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d"


class GraphContinuityError(ValueError):
    """Closed graph-policy continuity failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def policy_document() -> dict[str, Any]:
    """Return the Gate D continuity contract."""
    policy = closed_graph_policy()
    if closed_graph_digest() != GRAPH_POLICY_DIGEST:
        raise GraphContinuityError("digest")
    if closed_allowlist() != frozenset({("com.microsoft", "MatMulNBits", 1)}):
        raise GraphContinuityError("tuple")
    if policy["blanketComMicrosoftExemption"] is not False:
        raise GraphContinuityError("blanket")
    if policy["actualGraphOperators"] != "unobserved":
        raise GraphContinuityError("graph")
    if CLOSED_TUPLE["cpuTypes"] != ["MLFloat16", "float"]:
        raise GraphContinuityError("types")
    if CLOSED_TUPLE["cpuProvider"] != "CPUExecutionProvider":
        raise GraphContinuityError("provider")
    try:
        refuse_actual_graph()
    except ClosedGraphPolicyError as exc:
        if exc.code != "actual-graph-unobserved":
            raise GraphContinuityError("graph") from exc
    else:
        raise GraphContinuityError("graph")
    return {
        "actualGraphCompatibility": "unverified",
        "actualSmolLM3GraphObserved": False,
        "blanketComMicrosoftAuthorization": False,
        "closedGraphPolicyDigest": GRAPH_POLICY_DIGEST,
        "cpuProvider": "CPUExecutionProvider",
        "domain": "com.microsoft",
        "dynamicCpuRegistration": "unverified",
        "operator": "MatMulNBits",
        "operatorSetVersion": 1,
        "policyVersion": POLICY_VERSION,
        "preservedTrack12nGraphOpened": False,
        "rejectedType": "bfloat16",
        "status": "passed",
        "supportedTypes": ["float", "MLFloat16"],
    }


def policy_digest() -> str:
    """Digest the Gate D continuity document."""
    return sha256_text(canonical_dumps(policy_document()))
