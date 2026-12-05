"""No-Run graph inspection contract.

Decisions are made from supplied reports. This module does not load an ONNX graph.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    ALLOWED_EXTERNAL_LOCATIONS,
    SCHEMA_VERSION,
    SESSION_ID,
    assemble_plan,
    closed_const_schema,
    frozen_authority,
    seal_document,
)

SCHEMA_NAME = "no-run-graph-inspection"
_RECORD = Path("candidates/templates/no-run-graph-inspection-template.json")
_REQUIRED = (
    "dynamicDimensions",
    "externalDataComplete",
    "graphComplete",
    "initializers",
    "inputs",
    "irVersion",
    "kvCacheInterface",
    "logitsOutput",
    "opsets",
    "outputs",
    "quantizationOperators",
)


class InspectionError(ValueError):
    """A graph inspection failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def inspection_schema() -> dict[str, Any]:
    """Return the closed schema for the not-performed inspection template."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 no-Run graph inspection template", assemble_inspection()
    )


def assemble_inspection() -> dict[str, Any]:
    """Return the inspection contract. No graph has been parsed."""
    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "decision": "not-run",
            "externalRootCreated": False,
            "graphInspectionPolicy": plan["graphInspectionPolicy"],
            "planDigest": plan["planDigest"],
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "status": "not-performed",
        },
        "identityDigest",
    )


def build_inspection() -> dict[str, Any]:
    """Validate the template."""
    document = assemble_inspection()
    if document["status"] != "not-performed" or document["graphLoaded"] is not False:
        raise InspectionError("inspection")
    if document["runInvoked"] is not False:
        raise InspectionError("run")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise InspectionError("schema") from exc
    return document


def load_inspection(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_inspection():
        raise InspectionError("record-drift")
    return cast(dict[str, Any], loaded)


def external_data_confined(location: str) -> bool:
    """Accept only the pinned relative external-data names."""
    if location.startswith(("/", "\\")) or ":" in location:
        return False
    parts = location.split("/")
    if ".." in parts or "" in parts:
        return False
    return location in ALLOWED_EXTERNAL_LOCATIONS


def judge_inspection(report: dict[str, Any]) -> str:
    """Return pass or a failure code. The report is not an ONNX parse."""
    if report.get("parseSuccess") is not True:
        return "inspection-failed"
    location = report.get("externalDataLocation")
    if not isinstance(location, str) or not external_data_confined(location):
        return "external-data-escape"
    if report.get("externalDataCount") != 1:
        return "external-data-escape"
    if report.get("customOperators") or report.get("customDomains"):
        return "custom-operator-unresolved"
    if report.get("customOperatorsResolved") is False:
        return "custom-operator-unresolved"
    if (
        report.get("providers") != ["CPUExecutionProvider"]
        or report.get("providerResolved") is not True
    ):
        return "provider-unresolved"
    if report.get("logitsOutput") is not True:
        return "inspection-failed"
    for key in _REQUIRED:
        if key not in report:
            return "inspection-failed"
    if report.get("graphComplete") is not True or report.get("externalDataComplete") is not True:
        return "inspection-failed"
    return "pass"


def inspection_digest(report: dict[str, Any]) -> str:
    """Digest a passing report. A failing report is not sealed."""
    if judge_inspection(report) != "pass":
        raise InspectionError(judge_inspection(report))
    return sha256_text(canonical_dumps(report))
