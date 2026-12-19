"""Proposed graph operator and domain policy.

The historical inspector still rejects every nonstandard domain. This module
records a closed proposed allowlist. It does not adopt that list for live
acquisition, and it does not inspect a preserved candidate graph.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.no_run_graph_inspection import judge_inspection
from patchpilot_intelligence_evals.restored_source_graph import (
    GraphInspectionError,
    inspect_graph,
)

POLICY_VERSION = "proposed-graph-operator-allowlist-1.0.0"
STANDARD_DOMAINS = frozenset({"", "ai.onnx", "ai.onnx.ml"})
PROPOSED_OPERATORS: tuple[dict[str, Any], ...] = (
    {
        "cpuKernelVersion": 1,
        "cpuProvider": "CPUExecutionProvider",
        "cpuTypes": ["MLFloat16", "float"],
        "domain": "com.microsoft",
        "graphUse": "unobserved",
        "opType": "MatMulNBits",
        "operatorSetVersion": 1,
    },
)
PINNED_RUNTIME_COMMIT = "6af1a932e2286d5c58166085d24c68783033edee"
PINNED_RUNTIME_VERSION = "1.31.1"


class GraphPolicyError(ValueError):
    """A proposed graph-policy check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def proposed_allowlist() -> frozenset[tuple[str, str, int]]:
    """Return the closed proposed (domain, op_type, version) set."""
    return frozenset(
        (str(row["domain"]), str(row["opType"]), int(row["operatorSetVersion"]))
        for row in PROPOSED_OPERATORS
    )


def policy_document() -> dict[str, Any]:
    """Return the proposed policy. Live adoption stays withheld."""
    return {
        "actualGraphOperators": "unobserved",
        "blanketComMicrosoftExemption": False,
        "historicalJudgeRejectsNonstandardDomains": True,
        "liveGraphPolicyAdopted": False,
        "liveUseBlocked": True,
        "pinnedRuntimeCommit": PINNED_RUNTIME_COMMIT,
        "pinnedRuntimeVersion": PINNED_RUNTIME_VERSION,
        "policyVersion": POLICY_VERSION,
        "proposedAllowlist": [dict(row) for row in PROPOSED_OPERATORS],
        "standardDomainsUnchanged": sorted(STANDARD_DOMAINS),
        "status": "proposed-allowlist-established-live-use-blocked",
    }


def policy_digest() -> str:
    """Digest the proposed policy document."""
    return sha256_text(canonical_dumps(policy_document()))


def judge_proposed_inspection(report: Mapping[str, Any]) -> str:
    """Judge a report against the proposed allowlist. Live use stays blocked."""
    operators = report.get("domainQualifiedOperators")
    opsets = report.get("opsets")
    if not isinstance(operators, list) or not isinstance(opsets, list):
        return "inspection-failed"
    versions = {
        str(row.get("domain")): row.get("version") for row in opsets if isinstance(row, Mapping)
    }
    allowed = proposed_allowlist()
    custom_domains: list[str] = []
    custom_operators: list[str] = []
    for item in operators:
        if not isinstance(item, Mapping):
            return "inspection-failed"
        domain = str(item.get("domain") or "")
        op_type = str(item.get("opType") or "")
        normalized = domain or "ai.onnx"
        if domain in STANDARD_DOMAINS:
            continue
        version = versions.get(normalized, versions.get(domain))
        key = (normalized, op_type, int(version) if isinstance(version, int) else -1)
        if key not in allowed:
            if normalized not in custom_domains:
                custom_domains.append(normalized)
            custom_operators.append(f"{normalized}:{op_type}")
    rewritten = dict(report)
    rewritten["customDomains"] = custom_domains
    rewritten["customOperators"] = custom_operators
    rewritten["customOperatorsResolved"] = not custom_domains and not custom_operators
    rewritten["providerResolved"] = rewritten["customOperatorsResolved"]
    rewritten["providers"] = ["CPUExecutionProvider"] if rewritten["providerResolved"] else []
    return judge_inspection(rewritten)


def inspect_with_proposed_policy(
    graph_path: Path,
    candidate_root: Path,
    *,
    external_bytes: int,
) -> dict[str, Any]:
    """Inspect a synthetic graph with the proposed allowlist."""
    try:
        report = inspect_graph(
            graph_path,
            candidate_root,
            external_bytes=external_bytes,
            operator_allowlist=proposed_allowlist(),
        )
    except GraphInspectionError as exc:
        raise GraphPolicyError(exc.code) from exc
    decision = judge_proposed_inspection(report)
    if decision != "pass":
        raise GraphPolicyError(decision)
    return report


def domain_qualified(nodes: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
    """Return domain-qualified operator rows."""
    rows: list[dict[str, str]] = []
    for node in nodes:
        rows.append(
            {
                "domain": str(node.get("domain") or ""),
                "opType": str(node.get("opType") or ""),
            }
        )
    return rows
