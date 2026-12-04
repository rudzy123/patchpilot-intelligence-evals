"""Closed proportionality categories. This record does not authorize a transfer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import (
    DIGEST,
    base_fields,
    body_digest,
    seal,
)

SCHEMA_NAME = "acquisition-proportionality"
_RECORD = Path("candidates/discovery/acquisition-proportionality.json")


class Track12AProportionalityError(ValueError):
    """A proportionality record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_acquisition_proportionality() -> dict[str, Any]:
    """Return the unsigned proportionality record."""
    from patchpilot_intelligence_evals.acquisition_resource_budget import (
        assemble_acquisition_resource_budget,
    )
    from patchpilot_intelligence_evals.graph_metadata_review import assemble_graph_metadata_review
    from patchpilot_intelligence_evals.pinned_license_review import assemble_pinned_license_review
    from patchpilot_intelligence_evals.runtime_compatibility_review import (
        assemble_runtime_compatibility_review,
    )
    from patchpilot_intelligence_evals.tokenizer_template_review import (
        assemble_tokenizer_template_review,
    )

    return {
        **base_fields(),
        "digestAvailability": "lfs-sha256-for-payloads",
        "empiricalScreenValue": "required-not-passed",
        "engineeringCost": "template-and-load-proof",
        "graphDigest": body_digest(assemble_graph_metadata_review()),
        "graphUncertainty": "unresolved",
        "legalClarity": "compatible",
        "licenseDigest": body_digest(assemble_pinned_license_review()),
        "manifestCompleteness": "closed",
        "memoryRisk": "insufficient-evidence",
        "networkDeliveryRisk": "bounded-with-regional-residual",
        "officialArtifactReadiness": "inventory-closed",
        "opportunityCost": "retained-historical-candidate",
        "proportionalityOutcome": "withheld-pending-template-resolution",
        "resourceDigest": body_digest(assemble_acquisition_resource_budget()),
        "retainedPressure": "headroom-remains",
        "runtimeDigest": body_digest(assemble_runtime_compatibility_review()),
        "runtimeRisk": "load-proof-required",
        "storageRisk": "within-profile",
        "templateDigest": body_digest(assemble_tokenizer_template_review()),
        "tokenizerTemplateDeterminism": "blocked",
    }


def build_acquisition_proportionality() -> dict[str, Any]:
    """Seal the proportionality record."""
    document = assemble_acquisition_proportionality()
    require_acquisition_proportionality(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_acquisition_proportionality(root: Path | None = None) -> dict[str, Any]:
    """Load the committed proportionality record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_acquisition_proportionality():
        raise MeasurementError("record-drift")
    return loaded


def require_acquisition_proportionality(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a proportionate outcome while the template remains blocked."""
    if document["tokenizerTemplateDeterminism"] != "blocked":
        raise Track12AProportionalityError("template")
    if document["proportionalityOutcome"] != "withheld-pending-template-resolution":
        raise Track12AProportionalityError("outcome")
    if (
        document["memoryRisk"] != "insufficient-evidence"
        or document["graphUncertainty"] != "unresolved"
    ):
        raise Track12AProportionalityError("uncertainty")
    if sealed:
        seal({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
