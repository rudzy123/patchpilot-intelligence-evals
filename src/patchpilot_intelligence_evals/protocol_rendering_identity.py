"""Protocol identity for the pinned templates. No protocol is adopted."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.deterministic_clock_policy import (
    assemble_deterministic_clock_policy,
)
from patchpilot_intelligence_evals.dual_template_rendering import render_fixture_rows
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    Track12BError,
    common_fields,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.special_token_authority import assemble_special_token_authority
from patchpilot_intelligence_evals.template_byte_difference import assemble_template_byte_difference

SCHEMA_NAME = "protocol-rendering-identity"
_RECORD = Path("candidates/discovery/protocol-rendering-identity.json")
_PARENT = "af50613703fb6f10ffcb21b27ad48edcb8334232"


def assemble_protocol_rendering_identity() -> dict[str, Any]:
    """Return the unsigned protocol-identity record."""
    difference = assemble_template_byte_difference()
    clock = assemble_deterministic_clock_policy()
    tokens = assemble_special_token_authority()
    rows = render_fixture_rows()
    modes = {row["fixtureId"]: row["embedded"]["reasoningModeLine"] for row in rows}
    if modes["user-only"] != "/think" or modes["explicit-think"] != "/think":
        raise Track12BError("mode")
    if modes["explicit-no-think"] != "/no_think" or modes["response-contract"] != "/no_think":
        raise Track12BError("mode")
    if modes["system-override"] is not None:
        raise Track12BError("mode")
    if difference["renderedBytesAffected"] is not False or clock["adopted"] is not False:
        raise Track12BError("protocol")
    if tokens["padClassification"] != "unresolved":
        raise Track12BError("pad")
    return {
        **common_fields(),
        "authorizedReasoningMode": "not-fixed",
        "canonicalTemplateSelected": False,
        "clockAdopted": False,
        "customGlobalRequired": True,
        "frozenClockPreservesPublisherSemantics": False,
        "frozenClockRequiredForDeterminism": True,
        "libraryWouldLoad": "standalone-chat-template.jinja",
        "mutableMainAuthoritative": False,
        "mutableMainMatchesPinnedTemplates": True,
        "noThinkIsDefault": False,
        "noThinkPublisherSupported": True,
        "overrideRequired": True,
        "parentResponseTemplatePresent": False,
        "parentRevision": _PARENT,
        "parentTemplatesMatchPin": True,
        "postPinDriftObserved": False,
        "protocolIdentitySealed": False,
        "publisherDefaultMode": "/think",
        "publisherPrecedence": "not-established",
        "readmeSampleIsMandatory": False,
        "readmeSampleMode": "/no_think",
        "reasoningModeFixed": False,
        "responseParsingInProtocol": False,
        "responseTemplateAtPin": True,
        "responseTemplateEstablishesSchema": False,
        "runtimePrecedence": "standalone-overrides-embedded",
        "systemOverridePublisherSupported": True,
        "systemOverrideSelected": False,
        "templateByteSelectionAdopted": False,
        "thinkPublisherSupported": True,
        "tokenLevelEquivalenceClaimed": False,
    }


def build_protocol_rendering_identity() -> dict[str, Any]:
    """Seal the protocol-identity record."""
    document = assemble_protocol_rendering_identity()
    require_protocol_rendering_identity(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_protocol_rendering_identity(root: Path | None = None) -> dict[str, Any]:
    """Load the committed protocol identity and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_protocol_rendering_identity():
        raise MeasurementError("record-drift")
    return loaded


def require_protocol_rendering_identity(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a sealed protocol or a selected template byte string."""
    if (
        document["protocolIdentitySealed"] is not False
        or document["canonicalTemplateSelected"] is not False
    ):
        raise Track12BError("protocol")
    if (
        document["reasoningModeFixed"] is not False
        or document["authorizedReasoningMode"] != "not-fixed"
    ):
        raise Track12BError("mode")
    if document["clockAdopted"] is not False or document["overrideRequired"] is not True:
        raise Track12BError("protocol")
    if (
        document["systemOverrideSelected"] is not False
        or document["templateByteSelectionAdopted"] is not False
    ):
        raise Track12BError("protocol")
    if document["publisherPrecedence"] != "not-established":
        raise Track12BError("precedence")
    if document["runtimePrecedence"] != "standalone-overrides-embedded":
        raise Track12BError("precedence")
    if (
        document["mutableMainAuthoritative"] is not False
        or document["responseParsingInProtocol"] is not False
    ):
        raise Track12BError("drift")
    if (
        document["tokenLevelEquivalenceClaimed"] is not False
        or document["responseTemplateEstablishesSchema"] is not False
    ):
        raise Track12BError("schema")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
