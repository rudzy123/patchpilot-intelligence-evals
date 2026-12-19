"""No-Run ONNX graph inspection for one verified-unsealed candidate.

The parser reads ModelProto fields. It does not create a session or call Run.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.no_run_graph_inspection import (
    external_data_confined,
    judge_inspection,
)

_STANDARD_DOMAINS = frozenset({"", "ai.onnx", "ai.onnx.ml"})
_QUANTIZATION = frozenset(
    {
        "ConvInteger",
        "DequantizeLinear",
        "DynamicQuantizeLinear",
        "GatherBlockQuantized",
        "MatMulInteger",
        "MatMulNBits",
        "QLinearConv",
        "QLinearMatMul",
        "QuantizeLinear",
    }
)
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
_MAX_GRAPH_BYTES = 16_777_216


class GraphInspectionError(ValueError):
    """Graph inspection stopped. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def inspect_graph(
    graph_path: Path,
    candidate_root: Path,
    *,
    external_bytes: int,
    operator_allowlist: frozenset[tuple[str, str, int]] | None = None,
) -> dict[str, Any]:
    """Inspect one ONNX file and return a report the sealed judge can accept."""
    if graph_path.is_symlink() or not graph_path.is_file():
        raise GraphInspectionError("inspection-failed")
    payload = graph_path.read_bytes()
    if len(payload) > _MAX_GRAPH_BYTES:
        raise GraphInspectionError("inspection-failed")
    try:
        report = _report(
            payload,
            graph_path,
            candidate_root,
            external_bytes,
            operator_allowlist=operator_allowlist,
        )
    except GraphInspectionError:
        raise
    except (UnicodeError, ValueError, IndexError) as exc:
        raise GraphInspectionError("inspection-failed") from exc
    if operator_allowlist is None:
        decision = judge_inspection(report)
        if decision != "pass":
            raise GraphInspectionError(decision)
    return report


def _report(
    payload: bytes,
    graph_path: Path,
    candidate_root: Path,
    external_bytes: int,
    *,
    operator_allowlist: frozenset[tuple[str, str, int]] | None = None,
) -> dict[str, Any]:
    model = _messages(payload)
    if 20 in model:
        raise GraphInspectionError("inspection-failed")
    ir_values = model.get(1, [])
    if len(ir_values) != 1:
        raise GraphInspectionError("inspection-failed")
    ir_version = _varint_value(ir_values[0])
    opsets = [_opset(item) for item in model.get(8, [])]
    graphs = model.get(7, [])
    if len(graphs) != 1:
        raise GraphInspectionError("inspection-failed")
    graph = _messages(graphs[0])
    nodes = [_node(item) for item in graph.get(1, [])]
    for function in model.get(25, []):
        nodes.extend(_node(item) for item in _messages(function).get(7, []))
    inputs = [_value(item) for item in graph.get(11, [])]
    outputs = [_value(item) for item in graph.get(12, [])]
    initializers = [_tensor(item) for item in graph.get(5, [])]
    for sparse in graph.get(15, []):
        values = _messages(sparse)
        initializers.extend(_tensor(item) for item in values.get(1, []))
    locations = _locations(initializers)
    location = locations[0] if len(locations) == 1 else ""
    confined = bool(location) and external_data_confined(location)
    linked = confined and _linked(graph_path, candidate_root, location, external_bytes)
    versions = {str(row["domain"]): int(row["version"]) for row in opsets}
    qualified = [{"domain": row["domain"], "opType": row["opType"]} for row in nodes]
    if operator_allowlist is None:
        domains = sorted({row["domain"] for row in nodes if row["domain"] not in _STANDARD_DOMAINS})
        custom = sorted(
            f"{row['domain'] or 'ai.onnx'}:{row['opType']}"
            for row in nodes
            if row["domain"] not in _STANDARD_DOMAINS or not row["opType"]
        )
    else:
        domains = []
        custom = []
        for row in nodes:
            domain = row["domain"]
            op_type = row["opType"]
            if domain in _STANDARD_DOMAINS and op_type:
                continue
            normalized = domain or "ai.onnx"
            version = versions.get(normalized, versions.get(domain, -1))
            if (normalized, op_type, version) in operator_allowlist:
                continue
            if domain and domain not in domains:
                domains.append(domain)
            custom.append(f"{normalized}:{op_type}")
        domains = sorted(set(domains))
        custom = sorted(set(custom))
    quant = sorted({row["opType"] for row in nodes if row["opType"] in _QUANTIZATION})
    dynamic = [
        {"name": row["name"], "parameter": dim["param"]}
        for row in [*inputs, *outputs]
        for dim in row["shape"]
        if dim["param"] is not None
    ]
    kv = [row["name"] for row in [*inputs, *outputs] if _cache_name(row["name"])]
    logits = any(row["name"] == "logits" or row["name"].endswith("/logits") for row in outputs)
    resolved = not domains and not custom
    report = {
        "customDomains": domains,
        "customOperators": custom,
        "customOperatorsResolved": resolved,
        "dynamicDimensions": dynamic,
        "externalDataComplete": linked and len(locations) == 1,
        "externalDataCount": len(locations),
        "externalDataLocation": location,
        "graphComplete": bool(nodes and inputs and outputs and opsets),
        "initializers": {
            "count": len(initializers),
            "external": sum(1 for item in initializers if item["external"]),
        },
        "inputs": inputs,
        "irVersion": ir_version,
        "kvCacheInterface": {"names": kv, "present": bool(kv)},
        "logitsOutput": logits,
        "opsets": opsets,
        "outputs": outputs,
        "parseSuccess": True,
        "providerResolved": resolved,
        "providers": ["CPUExecutionProvider"] if resolved else [],
        "quantizationOperators": quant,
    }
    if operator_allowlist is not None:
        report["domainQualifiedOperators"] = qualified
    return report


def _locations(initializers: list[dict[str, Any]]) -> list[str]:
    found: list[str] = []
    for item in initializers:
        if not item["external"]:
            continue
        location = item["location"]
        if not isinstance(location, str):
            found.append("")
            continue
        if location not in found:
            found.append(location)
    return found


def _linked(graph_path: Path, root: Path, location: str, expected_bytes: int) -> bool:
    parts = location.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        return False
    target = graph_path.parent.joinpath(*parts)
    data = root / "onnx" / "model_q4.onnx_data"
    try:
        if not _clear_chain(target, root) or not _clear_chain(data, root):
            return False
        target_stat = target.stat()
        data_stat = data.stat()
    except OSError:
        return False
    same = target_stat.st_ino == data_stat.st_ino and target_stat.st_dev == data_stat.st_dev
    return same and target.is_file() and target_stat.st_size == expected_bytes


def _clear_chain(path: Path, root: Path) -> bool:
    current = path
    while True:
        if current.is_symlink():
            return False
        if current == root:
            return True
        if current.parent == current:
            return False
        current = current.parent


def _cache_name(name: str) -> bool:
    lowered = name.lower()
    markers = ("past_key", "past_value", "key_values", "kv_cache", "cache")
    return any(marker in lowered for marker in markers)


def _opset(payload: bytes) -> dict[str, Any]:
    fields = _messages(payload)
    domain = _text(fields, 1) or ""
    versions = fields.get(2, [])
    if len(versions) != 1:
        raise GraphInspectionError("inspection-failed")
    return {"domain": domain or "ai.onnx", "version": _varint_value(versions[0])}


def _node(payload: bytes) -> dict[str, str]:
    fields = _messages(payload)
    return {"domain": _text(fields, 7) or "", "opType": _text(fields, 4) or ""}


def _value(payload: bytes) -> dict[str, Any]:
    fields = _messages(payload)
    name = _text(fields, 1) or ""
    types = fields.get(2, [])
    shape: list[dict[str, Any]] = []
    dtype = "absent"
    if types:
        tensor = _messages(types[0]).get(1, [])
        if tensor:
            body = _messages(tensor[0])
            dtypes = body.get(1, [])
            if dtypes:
                code = _varint_value(dtypes[0])
                dtype = _DTYPES.get(code, f"onnx-{code}")
            shapes = body.get(2, [])
            if shapes:
                shape = _shape(shapes[0])
    return {"dtype": dtype, "name": name, "rank": len(shape), "shape": shape}


def _shape(payload: bytes) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for dimension in _messages(payload).get(1, []):
        body = _messages(dimension)
        values = body.get(1, [])
        params = body.get(2, [])
        rows.append(
            {
                "param": _text_bytes(params[0]) if params else None,
                "value": _varint_value(values[0]) if values else None,
            }
        )
    return rows


def _tensor(payload: bytes) -> dict[str, Any]:
    fields = _messages(payload)
    location = None
    for entry in fields.get(13, []):
        pair = _messages(entry)
        if _text(pair, 1) == "location":
            location = _text(pair, 2)
    marked = bool(fields.get(14)) and _varint_value(fields[14][0]) == 1
    return {"external": location is not None or marked, "location": location}


def _text(fields: dict[int, list[bytes]], number: int) -> str | None:
    values = fields.get(number, [])
    if not values:
        return None
    return _text_bytes(values[0])


def _text_bytes(payload: bytes) -> str:
    return payload.decode("utf-8")


def _varint_value(payload: bytes) -> int:
    value, offset = _varint(payload, 0)
    if offset != len(payload):
        raise GraphInspectionError("inspection-failed")
    return value


def _messages(payload: bytes) -> dict[int, list[bytes]]:
    grouped: dict[int, list[bytes]] = {}
    for number, wire, value in _fields(payload):
        if wire == 0:
            grouped.setdefault(number, []).append(
                _encode_varint(value if isinstance(value, int) else 0)
            )
        elif wire == 2 and isinstance(value, bytes):
            grouped.setdefault(number, []).append(value)
        elif wire in {1, 5}:
            continue
        else:
            raise GraphInspectionError("inspection-failed")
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
            raise GraphInspectionError("inspection-failed")
        if wire == 0:
            value, offset = _varint(payload, offset)
            rows.append((number, wire, value))
        elif wire == 2:
            length, offset = _varint(payload, offset)
            end = offset + length
            if length < 0 or end > size:
                raise GraphInspectionError("inspection-failed")
            rows.append((number, wire, payload[offset:end]))
            offset = end
        elif wire == 1:
            offset += 8
            if offset > size:
                raise GraphInspectionError("inspection-failed")
        elif wire == 5:
            offset += 4
            if offset > size:
                raise GraphInspectionError("inspection-failed")
        else:
            raise GraphInspectionError("inspection-failed")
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
    raise GraphInspectionError("inspection-failed")


def _encode_varint(value: int) -> bytes:
    if value < 0:
        raise GraphInspectionError("inspection-failed")
    out = bytearray()
    while True:
        bits = value & 0x7F
        value >>= 7
        if value:
            out.append(bits | 0x80)
        else:
            out.append(bits)
            return bytes(out)
