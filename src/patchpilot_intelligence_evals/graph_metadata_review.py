"""Graph facts that remain unresolved without the prohibited payload download."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import base_fields, seal

SCHEMA_NAME = "graph-metadata-review"
_RECORD = Path("candidates/discovery/graph-metadata-review.json")
_UNRESOLVED: tuple[str, ...] = (
    "attention-inputs",
    "custom-domains",
    "custom-operators",
    "dynamic-axes",
    "external-data-count",
    "external-data-filenames",
    "external-data-path-behavior",
    "input-names",
    "input-types",
    "kv-cache-dtype",
    "kv-cache-names",
    "kv-cache-rank",
    "logits-output",
    "model-metadata",
    "onnx-opset",
    "output-names",
    "output-types",
    "quantization-operators",
    "quantization-representation",
    "relative-path-confinement",
    "required-execution-provider",
    "single-graph-sufficient",
)


class Track12AGraphError(ValueError):
    """A graph review failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def unresolved_graph_properties() -> tuple[str, ...]:
    """Properties that stay unresolved because the graph was not read."""
    return _UNRESOLVED


def assemble_graph_metadata_review() -> dict[str, Any]:
    """Return the unsigned graph-metadata review."""
    properties = [{"property": name, "status": "unresolved"} for name in _UNRESOLVED]
    return {
        **base_fields(),
        "codeExampleIsGraphEvidence": False,
        "customOperatorIdentified": False,
        "externalDataSiblingPresent": True,
        "properties": properties,
        "q4KvCacheDtypeInConfig": False,
        "unresolvedCount": len(properties),
        "useExternalDataFormat": True,
    }


def build_graph_metadata_review() -> dict[str, Any]:
    """Seal the graph-metadata review."""
    document = assemble_graph_metadata_review()
    require_graph_metadata_review(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_graph_metadata_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed graph review and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_graph_metadata_review():
        raise MeasurementError("record-drift")
    return loaded


def require_graph_metadata_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a resolved graph fact or use of another precision as q4 evidence."""
    rows = document["properties"]
    if [item["property"] for item in rows] != list(_UNRESOLVED):
        raise Track12AGraphError("properties")
    if any(item["status"] != "unresolved" for item in rows):
        raise Track12AGraphError("resolved")
    if document["codeExampleIsGraphEvidence"] is not False:
        raise Track12AGraphError("example")
    if document["q4KvCacheDtypeInConfig"] is not False:
        raise Track12AGraphError("kv-dtype")
    if document["graphLoaded"] is not False:
        raise Track12AGraphError("load")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )
