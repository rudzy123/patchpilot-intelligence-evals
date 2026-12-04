"""Track 12A acquisition-review validators. They read committed records and do not call Run."""

from __future__ import annotations

import argparse
from typing import Any

from patchpilot_intelligence_evals.acquisition_planning_readiness import (
    load_acquisition_planning_readiness,
)
from patchpilot_intelligence_evals.acquisition_proportionality import (
    load_acquisition_proportionality,
)
from patchpilot_intelligence_evals.acquisition_resource_budget import (
    load_acquisition_resource_budget,
)
from patchpilot_intelligence_evals.graph_metadata_review import load_graph_metadata_review
from patchpilot_intelligence_evals.pinned_artifact_inventory import load_pinned_artifact_inventory
from patchpilot_intelligence_evals.pinned_license_review import load_pinned_license_review
from patchpilot_intelligence_evals.runtime_compatibility_review import (
    load_runtime_compatibility_review,
)
from patchpilot_intelligence_evals.tokenizer_template_review import load_tokenizer_template_review
from patchpilot_intelligence_evals.track12a_implementation_review import (
    load_track12a_implementation_review,
)
from patchpilot_intelligence_evals.zero_payload_delivery_review import (
    load_zero_payload_delivery_review,
)

VALIDATION = (
    "pinned-artifact-inventory-validation",
    "pinned-license-review-validation",
    "tokenizer-template-review-validation",
    "graph-metadata-review-validation",
    "runtime-compatibility-review-validation",
    "zero-payload-delivery-review-validation",
    "acquisition-resource-budget-validation",
    "acquisition-proportionality-validation",
    "acquisition-planning-readiness-validation",
    "track12a-implementation-review-validation",
)


def register(commands: Any) -> None:
    """Add the Track 12A validators. There is no execute command."""
    for name in VALIDATION:
        commands.add_parser(name)


def handle(command: str, _args: argparse.Namespace) -> dict[str, Any]:
    """Validate one committed Track 12A record and return a path-free summary."""
    if command == "pinned-artifact-inventory-validation":
        document = load_pinned_artifact_inventory()
        return _ok(requiredLogicalBytes=document["requiredLogicalBytes"])
    if command == "pinned-license-review-validation":
        document = load_pinned_license_review()
        return _ok(licenseOutcome=document["licenseOutcome"])
    if command == "tokenizer-template-review-validation":
        document = load_tokenizer_template_review()
        return _ok(templateBlocksPlanning=document["templateBlocksPlanning"])
    if command == "graph-metadata-review-validation":
        document = load_graph_metadata_review()
        return _ok(unresolvedCount=document["unresolvedCount"])
    if command == "runtime-compatibility-review-validation":
        document = load_runtime_compatibility_review()
        return _ok(runtimeClass=document["runtimeClass"])
    if command == "zero-payload-delivery-review-validation":
        document = load_zero_payload_delivery_review()
        return _ok(payloadBytesSaved=document["payloadBytesSaved"])
    if command == "acquisition-resource-budget-validation":
        document = load_acquisition_resource_budget()
        return _ok(freeSpaceFloorBytes=document["freeSpaceFloorBytes"])
    if command == "acquisition-proportionality-validation":
        document = load_acquisition_proportionality()
        return _ok(proportionalityOutcome=document["proportionalityOutcome"])
    if command == "acquisition-planning-readiness-validation":
        document = load_acquisition_planning_readiness()
        return _ok(disposition=document["disposition"])
    if command == "track12a-implementation-review-validation":
        document = load_track12a_implementation_review()
        return _ok(readinessDisposition=document["readinessDisposition"])
    raise KeyError(command)


def _ok(**fields: object) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "comparisonWinner": None,
        "productionReady": False,
        "selectionOutcome": "no-selection",
        "status": "ok",
    }
    payload.update(fields)
    return payload
