"""Prerequisites for a later acquisition review. This record authorizes nothing."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.finalist_recommendation import build_finalist_recommendation
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    RETRIEVAL_DATE,
    authority_fields,
    reject_forbidden_text,
    require_digest,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate

SCHEMA_NAME = "acquisition-review-prerequisites"
_RECORD = Path("candidates/authorization/acquisition-review-prerequisites.json")
DIGEST = "identityDigest"


class PrerequisiteError(ValueError):
    """A prerequisite record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def build_acquisition_review_prerequisites() -> dict[str, Any]:
    """Seal evidence checks. No transfer URL, plan digest, or operator approval."""
    recommendation = build_finalist_recommendation()
    finalist = recommendation["finalist"]
    candidate_id = None if finalist is None else finalist["candidateId"]
    document = {
        **authority_fields(),
        "candidateId": candidate_id,
        "checks": _checks(candidate_id),
        "containsTransferUrls": False,
        "discoveryDisposition": recommendation["discoveryDisposition"],
        "pinnedRuntimeVersionVerified": False,
        "retrievalDate": RETRIEVAL_DATE,
        "schemaVersion": "1.0.0",
    }
    return _seal(document)


def load_acquisition_review_prerequisites(root: Path | None = None) -> dict[str, Any]:
    """Load the committed prerequisites and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_acquisition_review_prerequisites():
        raise MeasurementError("record-drift")
    return loaded


def validate_acquisition_review_prerequisites(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _checks(candidate_id: str | None) -> list[dict[str, Any]]:
    target = "the recommended identity" if candidate_id else "no recommended identity"
    return [
        {
            "checkId": "exact-artifact-identity",
            "required": True,
            "statement": (
                f"A later review must bind {target} to onnx/model_q4.onnx and "
                "onnx/model_q4.onnx_data at revision 583cadea149c60c0a737786f61ace5775e165d99. "
                "fp16, fp32, q4f16, int8, and source safetensors are different identities."
                if candidate_id
                else "No finalist is recommended, so no artifact identity is bound."
            ),
        },
        {
            "checkId": "runtime-opset",
            "required": True,
            "statement": (
                "Confirm the graph opset against the verified ONNX Runtime v1.31.1 pin "
                "before any acquisition authority. This session does not claim that match."
            ),
        },
        {
            "checkId": "offline-load",
            "required": True,
            "statement": (
                "Confirm a local load with no network and no publisher Python. "
                "The model-card example downloads files. That example is not download authority."
            ),
        },
        {
            "checkId": "empirical-screen",
            "required": True,
            "statement": (
                "A six-of-six response-contract screen is still required before weighted "
                "scoring, full-corpus evaluation, comparison, calibration, or selection."
            ),
        },
        {
            "checkId": "license-reverification",
            "required": True,
            "statement": (
                "Re-read the Apache-2.0 statement at the pinned ONNX revision. "
                "The root listing does not include a separate license file."
            ),
        },
        {
            "checkId": "quantization-residual",
            "required": True,
            "statement": (
                "The q4 artifact is not equivalent to the source checkpoint or the fp16 file. "
                "The fp16 file remains shortlisted and is not the recommended identity."
            ),
        },
    ]


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    text = json.dumps(sealed)
    if any(marker in text for marker in ("wget ", "curl ", "git clone", "sha256sum")):
        raise PrerequisiteError("transfer")
    reject_forbidden_text(sealed, PrerequisiteError)
    require_digest(sealed, PrerequisiteError)
    if sealed["acquisitionAuthorized"] is not False or sealed["planDigest"] != "not-issued":
        raise PrerequisiteError("authority")
    if sealed["containsTransferUrls"] is not False:
        raise PrerequisiteError("transfer")
    try:
        validate_acquisition_review_prerequisites(sealed)
    except SchemaValidationError as exc:
        raise PrerequisiteError("schema") from exc
    return sealed
