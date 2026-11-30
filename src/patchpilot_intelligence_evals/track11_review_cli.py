"""Track 11 disposition validators. They read committed records and do not call Run."""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.candidate_lifecycle_closeout import (
    load_candidate_lifecycle_closeout,
)
from patchpilot_intelligence_evals.candidate_rejection_disposition import (
    load_candidate_rejection_disposition,
)
from patchpilot_intelligence_evals.evaluation_infrastructure_reuse import (
    load_evaluation_infrastructure_reuse,
)
from patchpilot_intelligence_evals.future_candidate_roadmap import load_future_candidate_roadmap
from patchpilot_intelligence_evals.mandatory_suitability_failure import (
    load_mandatory_suitability_failure,
)
from patchpilot_intelligence_evals.rejected_artifact_retention import (
    load_rejected_artifact_retention,
)
from patchpilot_intelligence_evals.track11_implementation_review import (
    load_track11_implementation_review,
)

VALIDATION = (
    "mandatory-suitability-failure-validation",
    "candidate-rejection-disposition-validation",
    "candidate-lifecycle-closeout-validation",
    "rejected-artifact-retention-validation",
    "evaluation-infrastructure-reuse-validation",
    "future-candidate-roadmap-validation",
    "track11-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 11 disposition validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 11 record and return a path-free summary."""
    if command == "mandatory-suitability-failure-validation":
        document = load_mandatory_suitability_failure()
        return _ok(mandatoryFailure=document["mandatoryFailure"])
    if command == "candidate-rejection-disposition-validation":
        document = load_candidate_rejection_disposition()
        return _ok(candidateDisposition=document["candidateDisposition"])
    if command == "candidate-lifecycle-closeout-validation":
        document = load_candidate_lifecycle_closeout()
        return _ok(episodeState=document["episodeState"])
    if command == "rejected-artifact-retention-validation":
        document = load_rejected_artifact_retention()
        return _ok(retentionRecommendation=document["retentionRecommendation"])
    if command == "evaluation-infrastructure-reuse-validation":
        document = load_evaluation_infrastructure_reuse()
        return _ok(candidateDisposition=document["candidateDisposition"])
    if command == "future-candidate-roadmap-validation":
        document = load_future_candidate_roadmap()
        return _ok(roadmapOutcome=document["roadmapOutcome"])
    if command == "track11-implementation-review-validation":
        document = load_track11_implementation_review()
        return _ok(
            candidateDisposition=document["candidateDisposition"],
            reviewDigest=document["reviewDigest"],
            reviewStatus=document["reviewStatus"],
            verdict=document["verdict"],
        )
    raise KeyError(command)


def _ok(**fields: object) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
    }
    payload.update(fields)
    return payload
