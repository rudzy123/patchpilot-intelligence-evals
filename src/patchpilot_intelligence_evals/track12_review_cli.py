"""Track 12 discovery validators. They read committed records and do not call Run."""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.acquisition_review_prerequisites import (
    load_acquisition_review_prerequisites,
)
from patchpilot_intelligence_evals.candidate_exclusion import load_candidate_exclusion
from patchpilot_intelligence_evals.candidate_resource_estimate import (
    load_candidate_resource_estimate,
)
from patchpilot_intelligence_evals.discovery_ranking import load_discovery_shortlist
from patchpilot_intelligence_evals.finalist_recommendation import load_finalist_recommendation
from patchpilot_intelligence_evals.governed_candidate_discovery import load_discovery_landscape
from patchpilot_intelligence_evals.official_source_evidence import load_official_source_evidence
from patchpilot_intelligence_evals.structured_output_evidence import (
    load_structured_output_evidence,
)
from patchpilot_intelligence_evals.track12_implementation_review import (
    load_track12_implementation_review,
)

VALIDATION = (
    "official-source-evidence-validation",
    "discovery-landscape-validation",
    "structured-output-evidence-validation",
    "candidate-resource-estimate-validation",
    "candidate-exclusion-validation",
    "discovery-shortlist-validation",
    "finalist-recommendation-validation",
    "acquisition-review-prerequisites-validation",
    "track12-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 12 discovery validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 12 record and return a path-free summary."""
    if command == "official-source-evidence-validation":
        document = load_official_source_evidence()
        return _ok(sourceCount=len(document["sources"]))
    if command == "discovery-landscape-validation":
        document = load_discovery_landscape()
        return _ok(candidateCount=document["candidateCount"])
    if command == "structured-output-evidence-validation":
        document = load_structured_output_evidence()
        return _ok(empiricalScreenPassed=document["empiricalScreenPassed"])
    if command == "candidate-resource-estimate-validation":
        document = load_candidate_resource_estimate()
        return _ok(estimateCount=len(document["estimates"]))
    if command == "candidate-exclusion-validation":
        document = load_candidate_exclusion()
        return _ok(exclusionCount=document["exclusionCount"])
    if command == "discovery-shortlist-validation":
        document = load_discovery_shortlist()
        return _ok(shortlistCount=document["shortlistCount"])
    if command == "finalist-recommendation-validation":
        document = load_finalist_recommendation()
        return _ok(discoveryDisposition=document["discoveryDisposition"])
    if command == "acquisition-review-prerequisites-validation":
        document = load_acquisition_review_prerequisites()
        return _ok(acquisitionAuthorized=document["acquisitionAuthorized"])
    if command == "track12-implementation-review-validation":
        document = load_track12_implementation_review()
        return _ok(
            discoveryDisposition=document["discoveryDisposition"],
            reviewDigest=document["reviewDigest"],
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
