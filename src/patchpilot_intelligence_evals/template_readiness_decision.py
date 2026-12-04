"""Readiness decision for Track 12B. Acquisition planning stays unauthorized."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    Track12BError,
    common_fields,
    seal_track12b,
)
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    assemble_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.template_authority_decision import (
    assemble_template_authority_decision,
)

SCHEMA_NAME = "template-readiness-decision"
_RECORD = Path("candidates/authorization/template-readiness-decision.json")
_DISPOSITION = "protocol-override-review-required"


def assemble_template_readiness_decision() -> dict[str, Any]:
    """Return the unsigned readiness decision."""
    authority = assemble_template_authority_decision()
    protocol = assemble_protocol_rendering_identity()
    if authority["disposition"] != _DISPOSITION or protocol["overrideRequired"] is not True:
        raise Track12BError("readiness")
    return {
        **common_fields(),
        "acquisitionPlanningAuthorized": False,
        "controlledAcquisitionPlanningAuthorized": False,
        "disposition": _DISPOSITION,
        "prerequisites": [
            {
                "prerequisiteId": "adopt-template-bytes",
                "statement": (
                    "A later protocol review must adopt one exact pinned byte string without "
                    "normalization. Transformers 4.47.0 and 4.53.3 load the standalone file."
                ),
            },
            {
                "prerequisiteId": "adopt-clock",
                "statement": (
                    "Deterministic rendering needs an explicit clock policy. The evaluated instant "
                    "2026-01-01T00:00:00Z is not adopted here and does not preserve local now."
                ),
            },
            {
                "prerequisiteId": "fix-reasoning-mode",
                "statement": (
                    "The publisher default is /think. /no_think is supported and is not the "
                    "default. Do not select /system_override only to avoid the clock."
                ),
            },
            {
                "prerequisiteId": "leave-pad-unresolved",
                "statement": (
                    "Pad id 128004 and the tokenizer pad string disagree. Do not invent a mapping. "
                    "Batch-size-1 screening must not write a pad id."
                ),
            },
            {
                "prerequisiteId": "withhold-token-claims",
                "statement": (
                    "Tokenizer payload bytes stay unretrieved. Do not claim token identity, "
                    "attention-mask identity, or tokenizer behavior."
                ),
            },
            {
                "prerequisiteId": "no-acquisition-plan",
                "statement": (
                    "This decision does not create an acquisition plan, a plan digest, an operator "
                    "approval, a cache, a quarantine root, a verified root, or a result root."
                ),
            },
        ],
        "reviewStatus": "pending-principal-architect-review",
        "track12aDecidingGate": "template-conflict-and-unsupported-render",
        "track12aDisposition": "further-official-evidence-required",
        "track12aRecordsChanged": False,
    }


def build_template_readiness_decision() -> dict[str, Any]:
    """Seal the readiness decision."""
    document = assemble_template_readiness_decision()
    require_template_readiness_decision(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_template_readiness_decision(root: Path | None = None) -> dict[str, Any]:
    """Load the committed readiness decision and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_template_readiness_decision():
        raise MeasurementError("record-drift")
    return loaded


def require_template_readiness_decision(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse acquisition authority or a change to the Track 12A readiness record."""
    if (
        document["disposition"] != _DISPOSITION
        or document["acquisitionPlanningAuthorized"] is not False
    ):
        raise Track12BError("readiness")
    if document["controlledAcquisitionPlanningAuthorized"] is not False:
        raise Track12BError("readiness")
    if (
        document["acquisitionAuthorized"] is not False
        or document["payloadTransferAuthorized"] is not False
    ):
        raise Track12BError("authority")
    if document["track12aRecordsChanged"] is not False:
        raise Track12BError("history")
    if document["track12aDisposition"] != "further-official-evidence-required":
        raise Track12BError("history")
    if document["track12aDecidingGate"] != "template-conflict-and-unsupported-render":
        raise Track12BError("history")
    if (
        document["selectionOutcome"] != "no-selection"
        or document["calibrationStatus"] != "not-approved"
    ):
        raise Track12BError("authority")
    if document["comparisonWinner"] is not None or document["productionReady"] is not False:
        raise Track12BError("authority")
    if document["empiricalScreenPassed"] is not False or document["weightedScore"] is not None:
        raise Track12BError("authority")
    if document["planDigest"] != "not-issued" or document["operatorApproval"] != "not-issued":
        raise Track12BError("plan")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
