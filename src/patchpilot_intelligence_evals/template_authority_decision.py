"""Template authority decision. One disposition is recorded and none is adopted."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.deterministic_clock_policy import (
    assemble_deterministic_clock_policy,
)
from patchpilot_intelligence_evals.jinja_subset_review import assemble_jinja_subset_review
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    Track12BError,
    common_fields,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.template_byte_difference import assemble_template_byte_difference

SCHEMA_NAME = "template-authority-decision"
_RECORD = Path("candidates/discovery/template-authority-decision.json")
_DISPOSITION = "protocol-override-review-required"


def assemble_template_authority_decision() -> dict[str, Any]:
    """Return the unsigned authority decision."""
    difference = assemble_template_byte_difference()
    clock = assemble_deterministic_clock_policy()
    subset = assemble_jinja_subset_review()
    if difference["differenceClass"] != "identity-significant-not-rendering-significant":
        raise Track12BError("difference")
    if clock["adopted"] is not False or subset["remoteCodeRequired"] is not False:
        raise Track12BError("authority")
    return {
        **common_fields(),
        "canonicalTemplateSelected": False,
        "createsDependencyBoundary": True,
        "differenceClass": difference["differenceClass"],
        "disposition": _DISPOSITION,
        "exportTransformersVersion": "4.54.0.dev0",
        "exportVersionIsRelease": False,
        "libraryOnProposedRuntimePath": False,
        "publisherIntentEstablished": False,
        "publisherPrecedence": "not-established",
        "renderingEquivalent": True,
        "runtimeLibrary": "transformers",
        "runtimePrecedence": "standalone-overrides-embedded",
        "runtimeVersionConfirmed": "4.53.3",
        "runtimeVersionIntroduced": "4.47.0",
        "sourceConfirmedLines": "2084-2099",
        "sourceConfirmedPath": "src/transformers/tokenization_utils_base.py",
        "sourceIntroducedLines": "2102-2106",
        "sourceIntroducedPath": "src/transformers/tokenization_utils_base.py",
        "strftimeSourceLines": "419-420",
        "strftimeSourcePath": "src/transformers/utils/chat_template_utils.py",
        "whitespaceNormalizationPermitted": False,
    }


def build_template_authority_decision() -> dict[str, Any]:
    """Seal the authority decision."""
    document = assemble_template_authority_decision()
    require_template_authority_decision(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_template_authority_decision(root: Path | None = None) -> dict[str, Any]:
    """Load the committed authority decision and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_template_authority_decision():
        raise MeasurementError("record-drift")
    return loaded


def require_template_authority_decision(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a selected template or a publisher-intent claim that was not established."""
    if (
        document["disposition"] != _DISPOSITION
        or document["canonicalTemplateSelected"] is not False
    ):
        raise Track12BError("authority")
    if (
        document["publisherIntentEstablished"] is not False
        or document["publisherPrecedence"] != "not-established"
    ):
        raise Track12BError("precedence")
    if document["runtimePrecedence"] != "standalone-overrides-embedded":
        raise Track12BError("precedence")
    if (
        document["libraryOnProposedRuntimePath"] is not False
        or document["createsDependencyBoundary"] is not True
    ):
        raise Track12BError("runtime")
    if (
        document["whitespaceNormalizationPermitted"] is not False
        or document["renderingEquivalent"] is not True
    ):
        raise Track12BError("normalization")
    if (
        document["exportVersionIsRelease"] is not False
        or document["runtimeVersionIntroduced"] != "4.47.0"
    ):
        raise Track12BError("version")
    if document["runtimeVersionConfirmed"] != "4.53.3":
        raise Track12BError("version")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
