"""Mandatory exclusions for Track 12. Excluded candidates are not scored."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.candidate_discovery import (
    DENIED_FAMILIES,
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    GRANITE_REVISION,
    HISTORICAL_ARTIFACT_PATHS,
    HISTORICAL_ONNX_REPOSITORY,
    LFM3_ONNX_REVISION,
    LFM3_SOURCE_REVISION,
    PHI_REVISION,
    QWEN_REVISION,
    RETRIEVAL_DATE,
    SMOL_ONNX_REVISION,
    SMOL_REPOSITORY,
    authority_fields,
    normalize_identity,
    reject_forbidden_text,
    require_digest,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate

SCHEMA_NAME = "candidate-exclusion"
_RECORD = Path("candidates/discovery/exclusions.json")
DIGEST = "identityDigest"
_FP32_GRAPH = 225_624
_FP32_DATA = 12_333_948_928


class ExclusionError(ValueError):
    """An exclusion record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def build_candidate_exclusion() -> dict[str, Any]:
    """Seal exclusions. The historical candidate stays closed and unscored."""
    rows = [
        _historical(),
        *[_prior(family) for family in sorted(DENIED_FAMILIES)],
        _fp32(),
        _qwen(),
        _granite(),
        _phi(),
        _lfm3_source(),
        _lfm3_onnx(),
    ]
    identities = [item["normalizedIdentity"] for item in rows]
    if len(identities) != len(set(identities)):
        raise ExclusionError("identity")
    document = {
        **authority_fields(),
        "exclusions": rows,
        "exclusionCount": len(rows),
        "retrievalDate": RETRIEVAL_DATE,
        "schemaVersion": "1.0.0",
        "scored": False,
    }
    return _seal(document)


def load_candidate_exclusion(root: Path | None = None) -> dict[str, Any]:
    """Load the committed exclusions and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_candidate_exclusion():
        raise MeasurementError("record-drift")
    return loaded


def validate_candidate_exclusion(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _row(
    publisher: str,
    repository: str,
    revision: str,
    precision: str,
    artifact_format: str,
    reason: str,
    detail: str,
    source_ids: tuple[str, ...],
) -> dict[str, Any]:
    return {
        "detail": detail,
        "discoveryScore": None,
        "normalizedIdentity": normalize_identity(
            publisher, repository, revision, precision, artifact_format
        ),
        "rankingEligible": False,
        "reason": reason,
        "repository": repository,
        "revision": revision,
        "sourceIds": list(source_ids),
    }


def _historical() -> dict[str, Any]:
    paths = ", ".join(HISTORICAL_ARTIFACT_PATHS)
    return _row(
        "LiquidAI",
        LFM_MODEL_ID,
        LFM_SOURCE_REVISION,
        "fp32",
        "safetensors",
        "historical-closed-candidate",
        (
            f"Closed source revision {LFM_SOURCE_REVISION} and ONNX repository "
            f"{HISTORICAL_ONNX_REPOSITORY} revision {LFM_ONNX_REVISION} paths {paths}. "
            "Reconsideration is not authorized. A prompt-only change is not a new candidate."
        ),
        ("historical-candidate",),
    )


def _prior(family: str) -> dict[str, Any]:
    return _row(
        "repository-authority",
        f"prior-family/{family}",
        "prior-checkpoint",
        "unspecified",
        "unspecified",
        "prior-checkpoint",
        (
            f"Family {family} stays excluded, including another size, "
            "quantization, mirror, or revision."
        ),
        ("prior-family-screen",),
    )


def _fp32() -> dict[str, Any]:
    published = _FP32_GRAPH + _FP32_DATA
    if published <= ARTIFACT_CAP:
        raise ExclusionError("ceiling")
    return _row(
        "HuggingFaceTB",
        SMOL_REPOSITORY,
        SMOL_ONNX_REVISION,
        "fp32",
        "onnx",
        "artifact-ceiling",
        f"Published fp32 graph plus external data is {published} bytes, above {ARTIFACT_CAP}.",
        ("smollm3-onnx-tree",),
    )


def _qwen() -> dict[str, Any]:
    return _row(
        "Qwen",
        "Qwen/Qwen3-1.7B",
        QWEN_REVISION,
        "bf16",
        "safetensors",
        "official-onnx-not-found",
        "The publisher file list has no ONNX graph. A community ONNX conversion is not authority.",
        ("qwen3-card", "qwen3-config", "qwen3-api"),
    )


def _granite() -> dict[str, Any]:
    return _row(
        "IBM",
        "ibm-granite/granite-3.3-2b-instruct",
        GRANITE_REVISION,
        "bf16",
        "safetensors",
        "official-onnx-not-found",
        "The publisher file list has no ONNX graph for this Apache-2.0 checkpoint.",
        ("granite-card", "granite-api"),
    )


def _phi() -> dict[str, Any]:
    return _row(
        "Microsoft",
        "microsoft/Phi-4-mini-instruct",
        PHI_REVISION,
        "bf16",
        "safetensors",
        "unreviewed-remote-code",
        (
            "The repository publishes modeling Python modules and is tagged "
            "custom_code. Parameter count is 3836021760."
        ),
        ("phi4-api",),
    )


def _lfm3_source() -> dict[str, Any]:
    return _row(
        "LiquidAI",
        "LiquidAI/LFM3-1.7B",
        LFM3_SOURCE_REVISION,
        "bf16",
        "safetensors",
        "conditional-license-and-remote-code",
        (
            "LFM Open License v1.0 conditions commercial use on a revenue "
            "threshold, and the repository requires publisher Python."
        ),
        ("lfm3-license", "lfm3-api"),
    )


def _lfm3_onnx() -> dict[str, Any]:
    return _row(
        "LiquidAI",
        "LiquidAI/LFM3-1.7B-ONNX",
        LFM3_ONNX_REVISION,
        "q4",
        "onnx",
        "conditional-license-and-remote-code",
        (
            "The ONNX revision still publishes configuration_lfm3.py and "
            "carries the same revenue-conditioned license."
        ),
        ("lfm3-license", "lfm3-onnx-tree"),
    )


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, ExclusionError)
    require_digest(sealed, ExclusionError)
    try:
        validate_candidate_exclusion(sealed)
    except SchemaValidationError as exc:
        raise ExclusionError("schema") from exc
    return sealed
