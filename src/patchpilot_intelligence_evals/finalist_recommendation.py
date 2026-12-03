"""At most one Track 12 finalist. The recommendation is not acquisition authority."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.discovery_ranking import build_discovery_shortlist
from patchpilot_intelligence_evals.governed_candidate_discovery import build_discovery_landscape
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    SMOL_ONNX_REVISION,
    SMOL_REPOSITORY,
    authority_fields,
    reject_forbidden_text,
    require_digest,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.structured_output_evidence import (
    build_structured_output_evidence,
    finalist_outcome_allowed,
)

SCHEMA_NAME = "finalist-recommendation"
_RECORD = Path("candidates/discovery/finalist-recommendation.json")
DIGEST = "identityDigest"
ONE_FINALIST = "one-finalist-recommended-for-acquisition-review"
NO_FINALIST = "no-finalist-recommended"
_FINALIST_ARTIFACTS = frozenset({"official-ready", "official-runtime-specific"})
_ARTIFACT_PATHS = {
    "q4": ("onnx/model_q4.onnx", "onnx/model_q4.onnx_data"),
    "fp16": ("onnx/model_fp16.onnx", "onnx/model_fp16.onnx_data"),
}


class FinalistError(ValueError):
    """A finalist record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def finalist_gates(row: dict[str, Any], classification: dict[str, Any]) -> bool:
    """Return whether one eligible row may be recommended for a later review."""
    classes = frozenset(classification["evidenceClasses"])
    return (
        row["rankingEligible"] is True
        and row["licenseOutcome"] == "compatible"
        and row["artifactSupport"] in _FINALIST_ARTIFACTS
        and row["remoteCode"] == "not-required"
        and row["networkAtLoad"] == "not-required"
        and row["memoryClass"] == "plausibly-within-ceiling"
        and row["conflictStatus"] == "none"
        and finalist_outcome_allowed(row["preAcquisitionOutcome"], classes)
        and classification["empiricalScreenPassed"] is False
    )


def build_finalist_recommendation() -> dict[str, Any]:
    """Recommend the first shortlisted row that passes every finalist gate."""
    shortlist = build_discovery_shortlist()
    landscape = build_discovery_landscape()
    classified = {
        item["candidateId"]: item for item in build_structured_output_evidence()["classifications"]
    }
    by_id = {item["candidateId"]: item for item in landscape["candidates"]}
    chosen = None
    for candidate_id in shortlist["candidateIds"]:
        row = by_id[candidate_id]
        if finalist_gates(row, classified[candidate_id]):
            chosen = row
            break
    if chosen is None:
        disposition = NO_FINALIST
        finalist: dict[str, Any] | None = None
    else:
        disposition = ONE_FINALIST
        finalist = _finalist(chosen)
    if chosen is not None and shortlist["candidateIds"]:
        leader_id = shortlist["candidateIds"][0]
        leader = by_id[leader_id]
        leader_passes = finalist_gates(leader, classified[leader_id])
        if leader_passes and chosen["candidateId"] != leader_id:
            raise FinalistError("rank")
    document = {
        **authority_fields(),
        "discoveryDisposition": disposition,
        "empiricalScreenPassed": False,
        "finalist": finalist,
        "finalistCount": 0 if finalist is None else 1,
        "schemaVersion": "1.0.0",
        "shortlistCandidateIds": list(shortlist["candidateIds"]),
    }
    return _seal(document)


def load_finalist_recommendation(root: Path | None = None) -> dict[str, Any]:
    """Load the committed recommendation and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_finalist_recommendation():
        raise MeasurementError("record-drift")
    return loaded


def validate_finalist_recommendation(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _finalist(row: dict[str, Any]) -> dict[str, Any]:
    if row["repository"] != SMOL_REPOSITORY or row["revision"] != SMOL_ONNX_REVISION:
        raise FinalistError("identity")
    paths = _ARTIFACT_PATHS.get(row["precision"])
    if paths is None:
        raise FinalistError("precision")
    return {
        "acquired": False,
        "artifactPaths": list(paths),
        "candidateId": row["candidateId"],
        "discoveryScore": row["discoveryScore"],
        "empiricalScreenPassed": False,
        "normalizedIdentity": row["normalizedIdentity"],
        "precision": row["precision"],
        "repository": row["repository"],
        "revision": row["revision"],
        "selected": False,
        "weightedScore": None,
    }


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, FinalistError)
    require_digest(sealed, FinalistError)
    if sealed["finalistCount"] > 1:
        raise FinalistError("count")
    if sealed["selectionOutcome"] != "no-selection" or sealed["weightedScore"] is not None:
        raise FinalistError("authority")
    try:
        validate_finalist_recommendation(sealed)
    except SchemaValidationError as exc:
        raise FinalistError("schema") from exc
    return sealed
