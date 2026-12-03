"""Integer artifact and resident-memory estimates for Track 12.

Published listing sizes are not local observations. Formula outputs are estimates.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP, MEMORY_CAP
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    ANALYSIS_ROWS,
    RETRIEVAL_DATE,
    authority_fields,
    reject_forbidden_text,
    require_digest,
    tokenizer_and_configuration_bytes,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate

SCHEMA_NAME = "candidate-resource-estimate"
_RECORD = Path("candidates/discovery/resource-estimates.json")
DIGEST = "identityDigest"
CONTEXT_TARGETS: tuple[int, ...] = (4096, 8192)
RUNTIME_BASELINE_BYTES = 512 * 1024 * 1024
EXECUTION_BUFFER_BYTES = 256 * 1024 * 1024
ALLOCATOR_MARGIN_BYTES = 512 * 1024 * 1024
_WITHIN = "within-ceiling"
_OVER = "exceeds-ceiling"
_PLAUSIBLE = "plausibly-within-ceiling"
_BORDERLINE = "borderline"
_EXCEEDS = "likely-exceeds-ceiling"
_UNKNOWN = "insufficient-evidence"


class ResourceEstimateError(ValueError):
    """A resource estimate failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def nominal_weight_bytes(parameter_count: int, bytes_per_parameter: int) -> int:
    """Return parameter_count times bytes_per_parameter. The product is nominal."""
    _checked(parameter_count)
    _checked(bytes_per_parameter)
    return parameter_count * bytes_per_parameter


def int4_nominal_bytes(parameter_count: int) -> int:
    """Return the floor-division int4 nominal weight. It is not an artifact size."""
    _checked(parameter_count)
    return parameter_count // 2


def kv_cache_bytes(
    layers: int,
    kv_heads: int,
    head_dim: int,
    context_tokens: int,
    bytes_per_element: int,
) -> int:
    """Return 2 * layers * kv_heads * head_dim * context * bytes_per_element."""
    for value in (layers, kv_heads, head_dim, context_tokens, bytes_per_element):
        _checked(value)
    return 2 * layers * kv_heads * head_dim * context_tokens * bytes_per_element


def classify_ceiling(lower: int | None, upper: int | None, ceiling: int) -> str:
    """Classify a bound. A missing bound is insufficient evidence."""
    _checked(ceiling)
    if lower is None or upper is None:
        return _UNKNOWN
    _checked(lower)
    _checked(upper)
    if upper <= ceiling:
        return _PLAUSIBLE
    if lower > ceiling:
        return _EXCEEDS
    return _BORDERLINE


def artifact_ceiling_status(published_bytes: int | None) -> str:
    """Compare one published listing with the logical artifact ceiling."""
    if published_bytes is None:
        return _UNKNOWN
    _checked(published_bytes)
    if published_bytes <= ARTIFACT_CAP:
        return _WITHIN
    return _OVER


def estimate_resident_bytes(
    *,
    external_data_bytes: int,
    graph_bytes: int,
    kv_bytes: int,
    tokenizer_bytes: int,
) -> int:
    """Sum the resident terms. Overhead terms are labeled assumptions by the caller."""
    return (
        external_data_bytes
        + graph_bytes
        + kv_bytes
        + RUNTIME_BASELINE_BYTES
        + EXECUTION_BUFFER_BYTES
        + ALLOCATOR_MARGIN_BYTES
        + tokenizer_bytes
    )


def build_candidate_resource_estimate() -> dict[str, Any]:
    """Seal estimates for fully analyzed identities."""
    rows = [_estimate(item) for item in ANALYSIS_ROWS if item["fullyAnalyzed"] is True]
    document = {
        **authority_fields(),
        "allocatorMarginBytes": ALLOCATOR_MARGIN_BYTES,
        "artifactCapBytes": ARTIFACT_CAP,
        "estimates": rows,
        "executionBufferBytes": EXECUTION_BUFFER_BYTES,
        "memoryCapBytes": MEMORY_CAP,
        "retrievalDate": RETRIEVAL_DATE,
        "runtimeBaselineBytes": RUNTIME_BASELINE_BYTES,
        "schemaVersion": "1.0.0",
    }
    return _seal(document)


def load_candidate_resource_estimate(root: Path | None = None) -> dict[str, Any]:
    """Load the committed estimates and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_candidate_resource_estimate():
        raise MeasurementError("record-drift")
    return loaded


def validate_candidate_resource_estimate(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _estimate(item: dict[str, Any]) -> dict[str, Any]:
    graph = item["graphBytes"]
    external = item["externalDataBytes"]
    if not isinstance(graph, int) or not isinstance(external, int):
        raise ResourceEstimateError("listing")
    tokenizer = tokenizer_and_configuration_bytes()
    published = graph + external + tokenizer
    kv_rows = []
    resident_at_8192 = None
    for context in CONTEXT_TARGETS:
        cache = kv_cache_bytes(
            item["layers"],
            item["kvHeads"],
            item["headDim"],
            context,
            item["kvBytesPerElement"],
        )
        resident = estimate_resident_bytes(
            external_data_bytes=external,
            graph_bytes=graph,
            kv_bytes=cache,
            tokenizer_bytes=tokenizer,
        )
        if context == 8192:
            resident_at_8192 = resident
        kv_rows.append(
            {
                "bytesPerElement": item["kvBytesPerElement"],
                "contextTokens": context,
                "formula": "2 * layers * kvHeads * headDim * contextTokens * bytesPerElement",
                "kvBytes": cache,
                "residentBytes": resident,
                "valueKind": "deterministic-estimate",
            }
        )
    if resident_at_8192 is None:
        raise ResourceEstimateError("context")
    nominal = int4_nominal_bytes(item["parameterCount"]) if item["precision"] == "q4" else None
    if item["precision"] == "fp16":
        nominal = nominal_weight_bytes(item["parameterCount"], 2)
    return {
        "artifactCeilingStatus": artifact_ceiling_status(published),
        "candidateId": item["candidateId"],
        "externalDataBytes": external,
        "graphBytes": graph,
        "kvCache": kv_rows,
        "locallyObserved": False,
        "memoryClass": classify_ceiling(resident_at_8192, resident_at_8192, MEMORY_CAP),
        "nominalWeightBytes": nominal,
        "nominalWeightIsArtifactSize": False,
        "publishedArtifactBytes": published,
        "residentBytesAt8192": resident_at_8192,
        "tokenizerAndConfigurationBytes": tokenizer,
        "valueKind": "upstream-listing",
    }


def _checked(value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ResourceEstimateError("integer")


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, ResourceEstimateError)
    require_digest(sealed, ResourceEstimateError)
    try:
        validate_candidate_resource_estimate(sealed)
    except SchemaValidationError as exc:
        raise ResourceEstimateError("schema") from exc
    return sealed
