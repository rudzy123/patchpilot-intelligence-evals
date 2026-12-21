"""Readiness after the PatchPilot rendering protocol is adopted.

In-principle planning readiness does not authorize payload transfer.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import (
    assemble_patchpilot_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.pinned_template_evidence import DIGEST
from patchpilot_intelligence_evals.protocol_rendering_identity import (
    load_protocol_rendering_identity,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.sealed_load import cached_sealed_builder, cached_sealed_document
from patchpilot_intelligence_evals.template_readiness_decision import (
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.track12c_authority import (
    DISPOSITION,
    READINESS,
    REVIEW_STATUS,
    seal_track12c,
    track12c_fields,
)
from patchpilot_intelligence_evals.track12c_authority import (
    Track12CError as ReadinessError,
)

SCHEMA_NAME = "rendering-protocol-readiness"
_RECORD = Path("candidates/authorization/rendering-protocol-readiness.json")


def _historical_unchanged() -> None:
    historical = load_protocol_rendering_identity()
    readiness = load_template_readiness_decision()
    if (
        historical["protocolIdentitySealed"] is not False
        or historical["canonicalTemplateSelected"] is not False
    ):
        raise ReadinessError("history")
    if historical["clockAdopted"] is not False or historical["reasoningModeFixed"] is not False:
        raise ReadinessError("history")
    if (
        historical["authorizedReasoningMode"] != "not-fixed"
        or historical["overrideRequired"] is not True
    ):
        raise ReadinessError("history")
    if readiness["disposition"] != "protocol-override-review-required":
        raise ReadinessError("history")
    if readiness["acquisitionPlanningAuthorized"] is not False:
        raise ReadinessError("history")
    if readiness["controlledAcquisitionPlanningAuthorized"] is not False:
        raise ReadinessError("history")
    if readiness["track12aDisposition"] != "further-official-evidence-required":
        raise ReadinessError("history")
    if readiness["track12aDecidingGate"] != "template-conflict-and-unsupported-render":
        raise ReadinessError("history")


def assemble_rendering_protocol_readiness() -> dict[str, Any]:
    """Return the unsigned readiness record."""
    identity = assemble_patchpilot_protocol_rendering_identity()
    if identity["protocolIdentitySealed"] is not True:
        raise ReadinessError("protocol")
    if identity["protocolInputs"]["reasoningMode"] != "/no_think":
        raise ReadinessError("mode")
    padding = identity["protocolInputs"]["paddingPolicy"]
    if padding["generalAuthority"] != "unresolved" or padding["padIdWritten"] is not False:
        raise ReadinessError("pad")
    if identity["protocolInputs"]["clockPolicy"]["hostFallback"] is not False:
        raise ReadinessError("clock")
    _historical_unchanged()
    return {
        **track12c_fields(),
        "acquisitionPlanCreated": False,
        "acquisitionPlanningAuthorized": False,
        "acquisitionPlanningReadiness": READINESS,
        "protocolDigest": identity["protocolDigest"],
        "protocolIdentitySealed": True,
        "renderingProtocolDisposition": DISPOSITION,
        "reviewStatus": REVIEW_STATUS,
        "runtimeVerificationClaimed": False,
        "tokenLevelProofClaimed": False,
        "track12aDecidingGate": "template-conflict-and-unsupported-render",
        "track12aDisposition": "further-official-evidence-required",
        "track12aRecordsChanged": False,
        "track12bAcquisitionPlanningAuthorized": False,
        "track12bCanonicalTemplateSelected": False,
        "track12bClockAdopted": False,
        "track12bDisposition": "protocol-override-review-required",
        "track12bProtocolIdentitySealed": False,
        "track12bReasoningModeFixed": False,
        "track12bRecordsChanged": False,
    }


def build_rendering_protocol_readiness() -> dict[str, Any]:
    """Return the sealed document."""
    return cached_sealed_builder(_build_rendering_protocol_readiness_uncached)


def _build_rendering_protocol_readiness_uncached() -> dict[str, Any]:
    """Seal the readiness record."""
    document = assemble_rendering_protocol_readiness()
    require_rendering_protocol_readiness(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_rendering_protocol_readiness(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_rendering_protocol_readiness_uncached, root)


def _load_rendering_protocol_readiness_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed readiness record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_rendering_protocol_readiness():
        raise MeasurementError("record-drift")
    return loaded


def require_rendering_protocol_readiness(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse payload transfer or a mutation of the Track 12B readiness record."""
    if document["renderingProtocolDisposition"] != DISPOSITION:
        raise ReadinessError("protocol")
    if document["acquisitionPlanningReadiness"] != READINESS:
        raise ReadinessError("readiness")
    if (
        document["acquisitionPlanningAuthorized"] is not False
        or document["acquisitionPlanCreated"] is not False
    ):
        raise ReadinessError("plan")
    if (
        document["runtimeVerificationClaimed"] is not False
        or document["tokenLevelProofClaimed"] is not False
    ):
        raise ReadinessError("tokenizer")
    if document["reviewStatus"] != REVIEW_STATUS:
        raise ReadinessError("review")
    if (
        document["track12bRecordsChanged"] is not False
        or document["track12aRecordsChanged"] is not False
    ):
        raise ReadinessError("history")
    if document["track12bDisposition"] != "protocol-override-review-required":
        raise ReadinessError("history")
    if document["track12bProtocolIdentitySealed"] is not False:
        raise ReadinessError("history")
    if (
        document["track12bCanonicalTemplateSelected"] is not False
        or document["track12bClockAdopted"] is not False
    ):
        raise ReadinessError("history")
    if document["track12bReasoningModeFixed"] is not False:
        raise ReadinessError("history")
    if document["track12bAcquisitionPlanningAuthorized"] is not False:
        raise ReadinessError("history")
    if document["protocolIdentitySealed"] is not True or not document["protocolDigest"]:
        raise ReadinessError("digest")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
