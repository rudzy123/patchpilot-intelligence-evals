"""Closed prospective graph operator policy.

The policy admits one first-party CPU tuple. It does not authorize the
com.microsoft domain, inspect the preserved SmolLM3 graph, create a session,
or call Run.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.no_run_graph_inspection import judge_inspection
from patchpilot_intelligence_evals.restored_source_graph import (
    GraphInspectionError,
    inspect_graph,
)

POLICY_VERSION = "closed-graph-operator-policy-1.0.0"
PINNED_RUNTIME_COMMIT = "6af1a932e2286d5c58166085d24c68783033edee"
PINNED_RUNTIME_VERSION = "1.31.1"
STANDARD_DOMAINS = frozenset({"", "ai.onnx", "ai.onnx.ml"})
CPU_PROVIDER = "CPUExecutionProvider"
CLOSED_TUPLE = {
    "cpuKernelVersion": 1,
    "cpuProvider": CPU_PROVIDER,
    "cpuTypes": ["MLFloat16", "float"],
    "domain": "com.microsoft",
    "graphUse": "unobserved",
    "onnxActivationTypes": ["float", "float16"],
    "opType": "MatMulNBits",
    "operatorSetVersion": 1,
    "weightType": "uint8",
}
_DTYPES = {
    1: "float",
    2: "uint8",
    3: "int8",
    6: "int32",
    7: "int64",
    9: "bool",
    10: "float16",
    11: "double",
    16: "bfloat16",
}
SOURCE_EVIDENCE = (
    {
        "path": "include/onnxruntime/core/graph/constants.h",
        "sha256": "4838022a46ca0a1fe81874c410ccc1571e620370791bb9aaa1372b37a514433c",
    },
    {
        "path": "docs/ContribOperators.md",
        "sha256": "2d3352f073b12eaef797d23d8a58dfa7d23db3d2a16eec28e9b0ad45375ee44a",
    },
    {
        "path": "onnxruntime/core/graph/contrib_ops/contrib_defs.cc",
        "sha256": "2d5af55c1762e32cc5d6c14dc02b1801f501adc8647a2f4fee20d19be7a61f85",
    },
    {
        "path": "onnxruntime/contrib_ops/cpu/cpu_contrib_kernels.cc",
        "sha256": "19d1b0061b4ea453815b5c22f79e7a42acceccf12b90c19a58683d4ddfeec5da",
    },
)


class ClosedGraphPolicyError(ValueError):
    """A closed graph-policy check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def closed_allowlist() -> frozenset[tuple[str, str, int]]:
    """Return the closed (domain, operator, version) set."""
    return frozenset({("com.microsoft", "MatMulNBits", 1)})


def policy_document() -> dict[str, Any]:
    """Return the closed prospective policy. Live graph use stays unobserved."""
    return {
        "actualGraphOperators": "unobserved",
        "blanketComMicrosoftExemption": False,
        "cpuBfloat16KernelPresent": False,
        "firstPartyEvidence": [dict(row) for row in SOURCE_EVIDENCE],
        "historicalJudgeRejectsNonstandardDomains": True,
        "liveGraphInspected": False,
        "liveGraphPolicyAdopted": False,
        "pinnedRuntimeCommit": PINNED_RUNTIME_COMMIT,
        "pinnedRuntimeVersion": PINNED_RUNTIME_VERSION,
        "policyVersion": POLICY_VERSION,
        "proposedAllowlist": [dict(CLOSED_TUPLE)],
        "schemaAllowsBfloat16": True,
        "sessionCreatedOnRejection": False,
        "standardDomainsUnchanged": sorted(STANDARD_DOMAINS),
        "status": "passed",
    }


def policy_digest() -> str:
    """Digest the closed policy document."""
    return sha256_text(canonical_dumps(policy_document()))


def inspect_closed_graph(
    graph_path: Path,
    candidate_root: Path,
    *,
    external_bytes: int,
    provider: str,
) -> dict[str, Any]:
    """Inspect one synthetic graph against the closed tuple. No session is created."""
    if provider != CPU_PROVIDER:
        raise ClosedGraphPolicyError("provider-unresolved")
    try:
        report = inspect_graph(
            graph_path,
            candidate_root,
            external_bytes=external_bytes,
            operator_allowlist=closed_allowlist(),
        )
    except GraphInspectionError as exc:
        raise ClosedGraphPolicyError(exc.code) from exc
    _require_closed_operators(report, graph_path)
    decision = judge_inspection(_rewrite(report))
    if decision != "pass":
        raise ClosedGraphPolicyError(decision)
    report = dict(report)
    report["closedPolicyDigest"] = policy_digest()
    report["provider"] = CPU_PROVIDER
    report["sessionCreated"] = False
    return report


def refuse_actual_graph() -> None:
    """The preserved SmolLM3 graph stays unobserved in this Session."""
    raise ClosedGraphPolicyError("actual-graph-unobserved")


def _require_closed_operators(report: Mapping[str, Any], graph_path: Path) -> None:
    operators = report.get("domainQualifiedOperators")
    opsets = report.get("opsets")
    if not isinstance(operators, list) or not isinstance(opsets, list):
        raise ClosedGraphPolicyError("inspection-failed")
    versions = {
        str(row.get("domain")): row.get("version") for row in opsets if isinstance(row, Mapping)
    }
    payload = graph_path.read_bytes()
    nodes = _nodes(payload)
    dtypes = _dtypes(payload)
    allowed = closed_allowlist()
    for item, node in zip(operators, nodes, strict=True):
        if not isinstance(item, Mapping):
            raise ClosedGraphPolicyError("inspection-failed")
        domain = str(item.get("domain") or "")
        op_type = str(item.get("opType") or "")
        normalized = domain or "ai.onnx"
        if domain in STANDARD_DOMAINS:
            continue
        version = versions.get(normalized, versions.get(domain))
        key = (normalized, op_type, int(version) if isinstance(version, int) else -1)
        if key not in allowed:
            raise ClosedGraphPolicyError("custom-operator-unresolved")
        _require_matmul_dtypes(node, dtypes)


def _require_matmul_dtypes(node: Mapping[str, Any], dtypes: Mapping[str, str]) -> None:
    inputs = node.get("inputs")
    outputs = node.get("outputs")
    if not isinstance(inputs, list) or not isinstance(outputs, list):
        raise ClosedGraphPolicyError("unsupported-type")
    if len(inputs) < 3 or not outputs:
        raise ClosedGraphPolicyError("unsupported-type")
    activation = dtypes.get(str(inputs[0]))
    weights = dtypes.get(str(inputs[1]))
    scales = dtypes.get(str(inputs[2]))
    result = dtypes.get(str(outputs[0]))
    allowed = {"float", "float16"}
    if activation not in allowed or scales != activation or result != activation:
        raise ClosedGraphPolicyError("unsupported-type")
    if weights != CLOSED_TUPLE["weightType"]:
        raise ClosedGraphPolicyError("unsupported-type")
    if activation == "bfloat16":
        raise ClosedGraphPolicyError("unsupported-type")


def _rewrite(report: Mapping[str, Any]) -> dict[str, Any]:
    rewritten = dict(report)
    rewritten["customDomains"] = []
    rewritten["customOperators"] = []
    rewritten["customOperatorsResolved"] = True
    rewritten["providerResolved"] = True
    rewritten["providers"] = [CPU_PROVIDER]
    return rewritten


def _nodes(payload: bytes) -> list[dict[str, Any]]:
    model = _messages(payload)
    graphs = model.get(7, [])
    if len(graphs) != 1:
        raise ClosedGraphPolicyError("inspection-failed")
    graph = _messages(graphs[0])
    nodes = [_node(item) for item in graph.get(1, [])]
    for function in model.get(25, []):
        nodes.extend(_node(item) for item in _messages(function).get(7, []))
    return nodes


def _node(payload: bytes) -> dict[str, Any]:
    fields = _messages(payload)
    return {
        "domain": _text(fields, 7) or "",
        "inputs": [_text_bytes(item) for item in fields.get(1, [])],
        "opType": _text(fields, 4) or "",
        "outputs": [_text_bytes(item) for item in fields.get(2, [])],
    }


def _dtypes(payload: bytes) -> dict[str, str]:
    model = _messages(payload)
    graphs = model.get(7, [])
    if len(graphs) != 1:
        raise ClosedGraphPolicyError("inspection-failed")
    graph = _messages(graphs[0])
    found: dict[str, str] = {}
    for item in [*graph.get(11, []), *graph.get(12, []), *graph.get(13, [])]:
        name, dtype = _value_dtype(item)
        if name:
            found[name] = dtype
    for item in graph.get(5, []):
        name, dtype = _tensor_dtype(item)
        if name:
            found[name] = dtype
    return found


def _value_dtype(payload: bytes) -> tuple[str, str]:
    fields = _messages(payload)
    name = _text(fields, 1) or ""
    dtype = "absent"
    types = fields.get(2, [])
    if types:
        tensor = _messages(types[0]).get(1, [])
        if tensor:
            body = _messages(tensor[0])
            codes = body.get(1, [])
            if codes:
                dtype = _DTYPES.get(_varint_value(codes[0]), "unsupported")
    return name, dtype


def _tensor_dtype(payload: bytes) -> tuple[str, str]:
    fields = _messages(payload)
    name = _text(fields, 8) or ""
    codes = fields.get(2, [])
    dtype = _DTYPES.get(_varint_value(codes[0]), "unsupported") if codes else "absent"
    return name, dtype


def _messages(payload: bytes) -> dict[int, list[bytes]]:
    grouped: dict[int, list[bytes]] = {}
    for number, wire, value in _fields(payload):
        if wire == 0:
            encoded = _encode_varint(value if isinstance(value, int) else 0)
            grouped.setdefault(number, []).append(encoded)
        elif wire == 2 and isinstance(value, bytes):
            grouped.setdefault(number, []).append(value)
        elif wire in {1, 5}:
            continue
        else:
            raise ClosedGraphPolicyError("inspection-failed")
    return grouped


def _fields(payload: bytes) -> list[tuple[int, int, int | bytes]]:
    rows: list[tuple[int, int, int | bytes]] = []
    offset = 0
    size = len(payload)
    while offset < size:
        key, offset = _varint(payload, offset)
        number = key >> 3
        wire = key & 7
        if number < 1:
            raise ClosedGraphPolicyError("inspection-failed")
        if wire == 0:
            value, offset = _varint(payload, offset)
            rows.append((number, wire, value))
        elif wire == 2:
            length, offset = _varint(payload, offset)
            end = offset + length
            if length < 0 or end > size:
                raise ClosedGraphPolicyError("inspection-failed")
            rows.append((number, wire, payload[offset:end]))
            offset = end
        elif wire == 1:
            offset += 8
        elif wire == 5:
            offset += 4
        else:
            raise ClosedGraphPolicyError("inspection-failed")
        if offset > size:
            raise ClosedGraphPolicyError("inspection-failed")
    return rows


def _varint(payload: bytes, offset: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while offset < len(payload) and shift < 70:
        byte = payload[offset]
        offset += 1
        value |= (byte & 0x7F) << shift
        if byte < 128:
            return value, offset
        shift += 7
    raise ClosedGraphPolicyError("inspection-failed")


def _varint_value(payload: bytes) -> int:
    value, offset = _varint(payload, 0)
    if offset != len(payload):
        raise ClosedGraphPolicyError("inspection-failed")
    return value


def _encode_varint(value: int) -> bytes:
    if value < 0:
        raise ClosedGraphPolicyError("inspection-failed")
    out = bytearray()
    while True:
        bits = value & 0x7F
        value >>= 7
        if value:
            out.append(bits | 0x80)
        else:
            out.append(bits)
            return bytes(out)


def _text(fields: dict[int, list[bytes]], number: int) -> str | None:
    values = fields.get(number, [])
    if not values:
        return None
    return _text_bytes(values[0])


def _text_bytes(payload: bytes) -> str:
    return payload.decode("utf-8")
