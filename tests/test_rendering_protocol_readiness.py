"""Readiness is in principle only. Payload transfer stays unauthorized."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO
from typing import Any

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.rendering_protocol_readiness import (
    build_rendering_protocol_readiness,
    load_rendering_protocol_readiness,
)
from patchpilot_intelligence_evals.schemas import TRACK12C_SCHEMA_NAMES, load_schema
from patchpilot_intelligence_evals.template_readiness_decision import (
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.track12c_review_cli import VALIDATION


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionPlanCreated"] is False
    assert document["acquisitionPlanningAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadBytesSaved"] == 0
    assert document["tokenizerPayloadDownloaded"] is False
    assert document["graphLoaded"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["realModelExecuted"] is False
    assert document["selected"] is False
    assert document["runtimeVerificationClaimed"] is False
    assert document["tokenLevelProofClaimed"] is False


def _closed(schema: dict[str, Any]) -> None:
    kind = schema.get("type")
    if kind == "object" or (isinstance(kind, list) and "object" in kind):
        assert schema["additionalProperties"] is False
    properties = schema.get("properties")
    if isinstance(properties, dict):
        for child in properties.values():
            if isinstance(child, dict):
                _closed(child)
    items = schema.get("items")
    if isinstance(items, dict):
        _closed(items)


def test_readiness_authorizes_planning_only_in_principle() -> None:
    document = load_rendering_protocol_readiness()
    assert document == build_rendering_protocol_readiness()
    _frozen(document)
    assert document["renderingProtocolDisposition"] == "patchpilot-rendering-protocol-adopted"
    assert document["acquisitionPlanningReadiness"] == (
        "controlled-acquisition-planning-authorized-in-principle"
    )
    assert document["reviewStatus"] == "pending-principal-architect-review"
    assert document["protocolIdentitySealed"] is True
    assert document["track12bRecordsChanged"] is False
    assert document["track12aRecordsChanged"] is False
    assert document["track12bDisposition"] == "protocol-override-review-required"
    assert document["track12bCanonicalTemplateSelected"] is False
    assert document["track12bProtocolIdentitySealed"] is False
    assert document["track12bClockAdopted"] is False
    assert document["track12bReasoningModeFixed"] is False
    assert document["track12bAcquisitionPlanningAuthorized"] is False
    assert document["track12aDisposition"] == "further-official-evidence-required"
    assert document["track12aDecidingGate"] == "template-conflict-and-unsupported-render"
    historical = load_template_readiness_decision()
    assert historical["disposition"] == "protocol-override-review-required"
    assert historical["acquisitionPlanningAuthorized"] is False
    assert historical["controlledAcquisitionPlanningAuthorized"] is False
    assert "execute" not in "".join(VALIDATION)
    assert "rendering-protocol-readiness-validation" in VALIDATION
    assert VALIDATION[-1] == "track12c-implementation-review-validation"
    for name in TRACK12C_SCHEMA_NAMES:
        schema = load_schema(name)
        assert schema["$id"] == f"urn:patchpilot-intelligence-evals:schema:{name}:v1"
        assert schema["additionalProperties"] is False
        _closed(schema)
        assert schema["properties"]["acquisitionAuthorized"]["const"] is False
        assert schema["properties"]["payloadTransferAuthorized"]["const"] is False
        assert schema["properties"]["productionReady"]["const"] is False
        assert schema["properties"]["comparisonWinner"]["const"] is None
        assert schema["properties"]["weightedScore"]["const"] is None
        assert schema["properties"]["tokenLevelEquivalenceClaimed"]["const"] is False
        assert schema["properties"]["publisherIntentClaimed"]["const"] is False
    for command in VALIDATION:
        buffer = StringIO()
        with redirect_stdout(buffer):
            code = main([command])
        assert code == 0
        summary = json.loads(buffer.getvalue())
        assert summary["status"] == "ok"
        assert summary["acquisitionAuthorized"] is False
        assert summary["payloadTransferAuthorized"] is False
        assert summary["productionReady"] is False
