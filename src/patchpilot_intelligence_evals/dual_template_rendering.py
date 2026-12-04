"""Dual rendering of every fixture through both pinned templates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    EVALUATED_CLOCK,
    BoundedTemplateError,
    render_pinned,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    common_fields,
    load_templates,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.template_rendering_fixtures import fixture_inputs

SCHEMA_NAME = "dual-template-render-result"
_RECORD = Path("candidates/discovery/dual-template-render-results.json")
_CATEGORIES = frozenset(
    {
        "byte-identical",
        "control-token-difference",
        "date-behavior-difference",
        "message-content-difference",
        "render-failure-difference",
        "tool-format-difference",
        "unresolved",
        "whitespace-affects-tokenizable-prompt",
        "whitespace-only-outside-control-tokens",
    }
)


def _public_outcome(rendered: dict[str, Any]) -> dict[str, Any]:
    return {
        "branches": rendered["branches"],
        "clockFormats": rendered["clockFormats"],
        "clockInvoked": rendered["clockInvoked"],
        "controlTokens": rendered["controlTokens"],
        "dateString": rendered["dateString"],
        "failureCode": None,
        "filters": rendered["filters"],
        "functions": rendered["functions"],
        "metadataPresent": rendered["metadataPresent"],
        "methods": rendered["methods"],
        "outputBytes": rendered["outputBytes"],
        "outputSha256": rendered["outputSha256"],
        "reasoningModeLine": rendered["reasoningModeLine"],
        "status": "rendered",
        "toolsHeaderPresent": rendered["toolsHeaderPresent"],
    }


def _render_once(template: str, fixture: dict[str, Any]) -> dict[str, Any]:
    first = render_pinned(
        template,
        fixture["messages"],
        tools=fixture["tools"],
        add_generation_prompt=True,
        clock=EVALUATED_CLOCK,
    )
    second = render_pinned(
        template,
        fixture["messages"],
        tools=fixture["tools"],
        add_generation_prompt=True,
        clock=EVALUATED_CLOCK,
    )
    if (
        first["outputSha256"] != second["outputSha256"]
        or first["outputText"] != second["outputText"]
    ):
        raise BoundedTemplateError("nondeterministic")
    return _public_outcome(first)


def _classify(embedded: dict[str, Any], standalone: dict[str, Any]) -> tuple[str, int | None, bool]:
    if embedded["status"] != standalone["status"]:
        return "render-failure-difference", None, False
    if (
        embedded["outputSha256"] == standalone["outputSha256"]
        and embedded["outputBytes"] == standalone["outputBytes"]
    ):
        return "byte-identical", None, True
    return "unresolved", None, False


def render_fixture_rows() -> list[dict[str, Any]]:
    """Render every fixture twice on each pinned template."""
    embedded_bytes, standalone_bytes = load_templates()
    embedded = embedded_bytes.decode("utf-8")
    standalone = standalone_bytes.decode("utf-8")
    rows: list[dict[str, Any]] = []
    for fixture in fixture_inputs():
        left = _render_once(embedded, fixture)
        right = _render_once(standalone, fixture)
        category, offset, identical = _classify(left, right)
        if category not in _CATEGORIES:
            raise BoundedTemplateError("difference-category")
        rows.append(
            {
                "differenceCategory": category,
                "embedded": left,
                "firstDifferingOffset": offset,
                "fixtureId": fixture["fixtureId"],
                "fixtureSha256": fixture["fixtureSha256"],
                "outputsByteIdentical": identical,
                "renderedTwiceIdentical": True,
                "standalone": right,
            }
        )
    return rows


def all_outputs_byte_identical() -> bool:
    """Return whether both templates rendered the same bytes for every fixture."""
    return all(row["outputsByteIdentical"] is True for row in render_fixture_rows())


def assemble_dual_template_render_results() -> dict[str, Any]:
    """Return the unsigned dual-render record."""
    rows = render_fixture_rows()
    if len(rows) != 12 or not all(row["outputsByteIdentical"] is True for row in rows):
        raise BoundedTemplateError("rendering")
    return {
        **common_fields(),
        "clockPolicyAdopted": False,
        "comparisonRule": "exact-output-bytes",
        "rendererIsolated": True,
        "results": rows,
        "resultCount": len(rows),
        "tokenLevelEquivalenceClaimed": False,
        "whitespaceNormalizationUsed": False,
    }


def build_dual_template_render_results() -> dict[str, Any]:
    """Seal the dual-render record."""
    document = assemble_dual_template_render_results()
    require_dual_template_render_results(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_dual_template_render_results(root: Path | None = None) -> dict[str, Any]:
    """Load the committed dual-render record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_dual_template_render_results():
        raise MeasurementError("record-drift")
    return loaded


def require_dual_template_render_results(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a normalized or non-deterministic render result."""
    if (
        document["whitespaceNormalizationUsed"] is not False
        or document["clockPolicyAdopted"] is not False
    ):
        raise BoundedTemplateError("normalization")
    if document["tokenLevelEquivalenceClaimed"] is not False or document["resultCount"] != 12:
        raise BoundedTemplateError("rendering")
    for row in document["results"]:
        if row["outputsByteIdentical"] is not True or row["differenceCategory"] != "byte-identical":
            raise BoundedTemplateError("rendering")
        if row["renderedTwiceIdentical"] is not True or row["firstDifferingOffset"] is not None:
            raise BoundedTemplateError("nondeterministic")
        if row["embedded"]["outputSha256"] != row["standalone"]["outputSha256"]:
            raise BoundedTemplateError("rendering")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
