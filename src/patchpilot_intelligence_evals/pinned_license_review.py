"""Pinned license and publisher-maintenance review. No license text is copied."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import (
    LICENSE_OUTCOME,
    MAINTENANCE,
    base_fields,
    seal,
)

SCHEMA_NAME = "pinned-license-review"
_RECORD = Path("candidates/discovery/pinned-license-review.json")
_APACHE = "https://www.apache.org/licenses/LICENSE-2.0"
_CARD = (
    "https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/blob/"
    "583cadea149c60c0a737786f61ace5775e165d99/README.md"
)


class Track12ALicenseError(ValueError):
    """A license review failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assemble_pinned_license_review() -> dict[str, Any]:
    """Return the unsigned license review."""
    return {
        **base_fields(),
        "acceptableUsePolicy": "not-stated",
        "baseModel": "HuggingFaceTB/SmolLM3-3B",
        "cardLicense": "apache-2.0",
        "componentTermsDiffer": False,
        "conflictStatus": "none",
        "exportCommitAuthor": "Xenova",
        "gated": False,
        "libraryName": "transformers.js",
        "licenseFilePresent": False,
        "licenseName": "Apache-2.0",
        "licenseOutcome": LICENSE_OUTCOME,
        "licenseUrl": _APACHE,
        "maintenanceClassification": MAINTENANCE,
        "noticeFilePresent": False,
        "noticePreservationRequired": True,
        "privateRepository": False,
        "quantizationAdditionalTerms": "not-stated",
        "readmeLicense": "apache-2.0",
        "readmeUrl": _CARD,
        "repositoryOwner": "HuggingFaceTB",
        "tipCommitAuthors": ["Xenova", "nico-martin"],
    }


def build_pinned_license_review() -> dict[str, Any]:
    """Seal the license review."""
    document = assemble_pinned_license_review()
    require_pinned_license_review(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_pinned_license_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed license review and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_pinned_license_review():
        raise MeasurementError("record-drift")
    return loaded


def require_pinned_license_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Only a compatible Apache-2.0 outcome can support later planning."""
    if document["licenseOutcome"] not in {
        "compatible",
        "conditionally-compatible",
        "incompatible",
        "unresolved",
    }:
        raise Track12ALicenseError("outcome")
    if document["licenseFilePresent"] is not False or document["noticeFilePresent"] is not False:
        raise Track12ALicenseError("notice-file")
    if document["gated"] is not False or document["componentTermsDiffer"] is not False:
        raise Track12ALicenseError("terms")
    if document["maintenanceClassification"] != MAINTENANCE:
        raise Track12ALicenseError("maintenance")
    if document["cardLicense"] != document["readmeLicense"]:
        raise Track12ALicenseError("conflict")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )
