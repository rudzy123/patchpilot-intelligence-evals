"""Readiness stays protocol-override-review-required. Acquisition stays unauthorized."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO
from typing import Any

from patchpilot_intelligence_evals.acquisition_planning_readiness import (
    load_acquisition_planning_readiness,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.schemas import TRACK12B_SCHEMA_NAMES, load_schema
from patchpilot_intelligence_evals.template_readiness_decision import (
    build_template_readiness_decision,
    load_template_readiness_decision,
)
from patchpilot_intelligence_evals.track12b_review_cli import VALIDATION


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionPlanningAuthorized"] is False
    assert document["controlledAcquisitionPlanningAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadBytesSaved"] == 0
    assert document["realModelExecuted"] is False
    assert document["runInvoked"] is False
    assert document["graphLoaded"] is False
    assert document["cacheRootCreated"] is False
    assert document["quarantineRootCreated"] is False
    assert document["verifiedRootCreated"] is False
    assert document["resultRootCreated"] is False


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
    for key in ("anyOf", "oneOf"):
        options = schema.get(key)
        if isinstance(options, list):
            for child in options:
                if isinstance(child, dict):
                    _closed(child)


def test_readiness_withholds_acquisition_and_preserves_track12a() -> None:
    document = load_template_readiness_decision()
    assert document == build_template_readiness_decision()
    _frozen(document)
    assert document["disposition"] == "protocol-override-review-required"
    assert document["reviewStatus"] == "pending-principal-architect-review"
    assert document["track12aDisposition"] == "further-official-evidence-required"
    assert document["track12aDecidingGate"] == "template-conflict-and-unsupported-render"
    assert document["track12aRecordsChanged"] is False
    historical = load_acquisition_planning_readiness()
    assert historical["disposition"] == "further-official-evidence-required"
    assert historical["decidingGate"] == "template-conflict-and-unsupported-render"
    assert historical["acquisitionAuthorized"] is False
    assert historical["payloadBytesSaved"] == 0
    ids = [item["prerequisiteId"] for item in document["prerequisites"]]
    assert ids == [
        "adopt-template-bytes",
        "adopt-clock",
        "fix-reasoning-mode",
        "leave-pad-unresolved",
        "withhold-token-claims",
        "no-acquisition-plan",
    ]
    assert "execute" not in "".join(VALIDATION)
    assert "template-readiness-decision-validation" in VALIDATION
    assert VALIDATION[-1] == "track12b-implementation-review-validation"
    for name in TRACK12B_SCHEMA_NAMES:
        schema = load_schema(name)
        assert schema["$id"] == f"urn:patchpilot-intelligence-evals:schema:{name}:v1"
        _closed(schema)
        assert schema["properties"]["acquisitionAuthorized"]["const"] is False
        assert schema["properties"]["productionReady"]["const"] is False
        assert schema["properties"]["comparisonWinner"]["type"] == "null"
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["template-readiness-decision-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["disposition"] == "protocol-override-review-required"
    assert summary["acquisitionAuthorized"] is False
    assert summary["productionReady"] is False
