"""Deterministic discovery ranking. A mandatory failure is excluded before scoring.

discoveryScore is not the selection weightedScore. weightedScore stays null until a
future six-of-six empirical screen.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.candidate_eligibility import CATEGORY_WEIGHTS
from patchpilot_intelligence_evals.candidate_resource_estimate import (
    build_candidate_resource_estimate,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    authority_fields,
    reject_forbidden_text,
    require_digest,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.structured_output_evidence import (
    OUTCOME_EMPIRICAL,
    OUTCOME_SUPPORTED,
    build_structured_output_evidence,
)

SCHEMA_NAME = "discovery-shortlist"
_RECORD = Path("candidates/discovery/shortlist.json")
DIGEST = "identityDigest"
SHORTLIST_LIMIT = 3
_RUNTIME_POINTS = {
    "documented-ort-example": 5,
    "official-file": 4,
    "official-runtime-specific": 3,
    "official-export-required": 2,
}


class RankingError(ValueError):
    """A ranking record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def category_points(row: dict[str, Any]) -> dict[str, int]:
    """Map closed enums onto the existing 100-point category weights."""
    license_points = 15 if row["licenseOutcome"] == "compatible" else 8
    provenance_points = 10 if row["conflictStatus"] == "none" else 8
    hardware = 20 if row["memoryClass"] == "plausibly-within-ceiling" else 12
    if row["preAcquisitionOutcome"] == OUTCOME_SUPPORTED:
        evaluation = 20
    elif row["preAcquisitionOutcome"] == OUTCOME_EMPIRICAL:
        evaluation = 14
    else:
        raise RankingError("outcome")
    model_card = 10 if row["limitationsDocumented"] is True else 7
    runtime = _RUNTIME_POINTS[row["runtimeEvidence"]]
    points = {
        "license-provenance": license_points + provenance_points,
        "security-offline": 20,
        "hardware-fit": hardware,
        "evaluation-suitability": evaluation,
        "model-card": model_card,
        "runtime-maturity": runtime,
    }
    for name, weight in CATEGORY_WEIGHTS.items():
        if points[name] < 0 or points[name] > weight:
            raise RankingError("score-range")
    return points


def discovery_score(points: dict[str, int] | None, *, ranking_eligible: bool) -> int | None:
    """Score only a candidate that already passed every discovery mandatory criterion."""
    if ranking_eligible is not True:
        return None
    if points is None:
        raise RankingError("score")
    return sum(points[name] for name in CATEGORY_WEIGHTS)


def rank_key(row: dict[str, Any]) -> tuple[Any, ...]:
    """Sort eligible candidates. Lower memory and smaller artifacts win ties."""
    score = row["discoveryScore"]
    if not isinstance(score, int):
        raise RankingError("score")
    license_rank = 0 if row["licenseOutcome"] == "compatible" else 1
    return (
        -score,
        license_rank,
        row["residentBytesAt8192"],
        row["publishedArtifactBytes"],
        row["revision"],
        -row["categoryScores"]["model-card"],
        -row["categoryScores"]["runtime-maturity"],
        row["candidateId"],
    )


def build_discovery_shortlist() -> dict[str, Any]:
    """Seal the shortlist from the landscape order. Length is at most three."""
    from patchpilot_intelligence_evals.governed_candidate_discovery import (
        build_discovery_landscape,
    )

    landscape = build_discovery_landscape()
    eligible = [item for item in landscape["candidates"] if item["rankingEligible"] is True]
    ordered = sorted(eligible, key=rank_key)
    if len(ordered) > SHORTLIST_LIMIT:
        ordered = ordered[:SHORTLIST_LIMIT]
    document = {
        **authority_fields(),
        "candidateIds": [item["candidateId"] for item in ordered],
        "explanations": [_explain(item, index) for index, item in enumerate(ordered)],
        "maximumShortlist": SHORTLIST_LIMIT,
        "schemaVersion": "1.0.0",
        "shortlistCount": len(ordered),
    }
    _require_consistent(document, landscape)
    return _seal(document)


def load_discovery_shortlist(root: Path | None = None) -> dict[str, Any]:
    """Load the committed shortlist and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_discovery_shortlist():
        raise MeasurementError("record-drift")
    return loaded


def validate_discovery_shortlist(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _explain(item: dict[str, Any], index: int) -> dict[str, str]:
    return {
        "candidateId": item["candidateId"],
        "reason": (
            f"Rank {index + 1}. discoveryScore {item['discoveryScore']}. "
            "Mandatory discovery criteria passed. Selection weightedScore stays null."
        ),
    }


def _require_consistent(document: dict[str, Any], landscape: dict[str, Any]) -> None:
    build_structured_output_evidence()
    build_candidate_resource_estimate()
    if document["shortlistCount"] > SHORTLIST_LIMIT:
        raise RankingError("shortlist")
    scored = [item for item in landscape["candidates"] if item["discoveryScore"] is not None]
    blocked = [item for item in landscape["candidates"] if item["rankingEligible"] is not True]
    if any(item["discoveryScore"] is not None for item in blocked):
        raise RankingError("null-score")
    if len(scored) < document["shortlistCount"]:
        raise RankingError("shortlist")


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, RankingError)
    require_digest(sealed, RankingError)
    try:
        validate_discovery_shortlist(sealed)
    except SchemaValidationError as exc:
        raise RankingError("schema") from exc
    return sealed
