"""PatchPilot-controlled rendering protocol for the pinned SmolLM3 q4 identity.

Standalone-first precedence is a PatchPilot rule. It is not publisher intent.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    EMBEDDED_SHA256,
    STANDALONE_SHA256,
    load_templates,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.template_byte_difference import assemble_template_byte_difference
from patchpilot_intelligence_evals.track12c_authority import (
    DISPOSITION,
    exact_digest,
    seal_track12c,
    track12c_fields,
)
from patchpilot_intelligence_evals.track12c_authority import (
    Track12CError as OverrideError,
)

SCHEMA_NAME = "rendering-protocol-override"
_RECORD = Path("candidates/discovery/rendering-protocol-override.json")
_NEUTRAL = (
    "bounded-renderer",
    "deterministic-clock",
    "exact-protocol-identity",
    "fail-closed-undefined",
    "no-hidden-normalization",
    "no-host-state",
)
_BOUND = ("fixtures", "reasoning-mode", "special-tokens", "template-bytes")


def reject_rewritten_template(payload: bytes) -> None:
    """Refuse any byte string other than the exact standalone template."""
    _embedded, standalone = load_templates()
    if payload != standalone or exact_digest(payload) != STANDALONE_SHA256:
        raise OverrideError("normalization")


def assemble_rendering_protocol_override() -> dict[str, Any]:
    """Return the unsigned override record."""
    embedded, standalone = load_templates()
    difference = assemble_template_byte_difference()
    if difference["standaloneOffset"] != 1_229 or difference["byteValues"] != [32, 32]:
        raise OverrideError("template")
    if difference["line"] != 35 or difference["column"] != 1:
        raise OverrideError("template")
    if (
        difference["renderedBytesAffected"] is not False
        or difference["identitySignificant"] is not True
    ):
        raise OverrideError("template")
    if exact_digest(standalone) != STANDALONE_SHA256 or exact_digest(embedded) != EMBEDDED_SHA256:
        raise OverrideError("template")
    collapsed = standalone[:1_229] + standalone[1_231:]
    rewritten = standalone.replace(b"\n", b"\r\n")
    if exact_digest(collapsed) == STANDALONE_SHA256 or exact_digest(rewritten) == STANDALONE_SHA256:
        raise OverrideError("normalization")
    reject_rewritten_template(standalone)
    return {
        **track12c_fields(),
        "candidateBoundControls": list(_BOUND),
        "candidateNeutralControls": list(_NEUTRAL),
        "differenceClass": difference["differenceClass"],
        "differenceColumn": difference["column"],
        "differenceLine": difference["line"],
        "differenceOffset": difference["standaloneOffset"],
        "disposition": DISPOSITION,
        "embeddedTemplateBytes": len(embedded),
        "insertedByteValues": difference["byteValues"],
        "proposalIndivisible": True,
        "renderingSignificant": False,
        "reviewStatus": "pending-principal-architect-review",
        "selectedTemplate": "standalone",
        "standaloneTemplateBytes": len(standalone),
        "track11aRecordsChanged": False,
        "track12bRecordsChanged": False,
    }


def build_rendering_protocol_override() -> dict[str, Any]:
    """Seal the override record."""
    document = assemble_rendering_protocol_override()
    require_rendering_protocol_override(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_rendering_protocol_override(root: Path | None = None) -> dict[str, Any]:
    """Load the committed override and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_rendering_protocol_override():
        raise MeasurementError("record-drift")
    return loaded


def require_rendering_protocol_override(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse publisher intent, hidden normalization, or a split proposal."""
    if document["disposition"] != DISPOSITION or document["proposalIndivisible"] is not True:
        raise OverrideError("protocol")
    if (
        document["selectedTemplate"] != "standalone"
        or document["renderingSignificant"] is not False
    ):
        raise OverrideError("template")
    if document["differenceOffset"] != 1_229 or document["insertedByteValues"] != [32, 32]:
        raise OverrideError("template")
    if (
        document["track12bRecordsChanged"] is not False
        or document["track11aRecordsChanged"] is not False
    ):
        raise OverrideError("history")
    if document["candidateNeutralControls"] != list(_NEUTRAL):
        raise OverrideError("protocol")
    if document["candidateBoundControls"] != list(_BOUND):
        raise OverrideError("protocol")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
