"""Evaluated frozen-clock policy. The policy is not adopted."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_FORMAT,
    APPROVED_CLOCK_OUTPUT,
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

SCHEMA_NAME = "deterministic-clock-policy"
_RECORD = Path("candidates/discovery/deterministic-clock-policy.json")


def _clock_rows() -> list[dict[str, Any]]:
    embedded, _standalone = load_templates()
    template = embedded.decode("utf-8")
    rows: list[dict[str, Any]] = []
    for fixture in fixture_inputs():
        rendered = render_pinned(
            template,
            fixture["messages"],
            tools=fixture["tools"],
            add_generation_prompt=True,
            clock=EVALUATED_CLOCK,
        )
        absent_code = None
        try:
            render_pinned(
                template,
                fixture["messages"],
                tools=fixture["tools"],
                add_generation_prompt=True,
                clock=None,
            )
        except BoundedTemplateError as exc:
            absent_code = exc.code
        rows.append(
            {
                "absentFunctionCode": absent_code,
                "clockInvoked": rendered["clockInvoked"],
                "dateString": rendered["dateString"],
                "fixtureId": fixture["fixtureId"],
                "metadataPresent": rendered["metadataPresent"],
            }
        )
    return rows


def assemble_deterministic_clock_policy() -> dict[str, Any]:
    """Return the unsigned clock-policy record."""
    rows = _clock_rows()
    reaching = [row["fixtureId"] for row in rows if row["clockInvoked"] is True]
    avoiding = [row["fixtureId"] for row in rows if row["clockInvoked"] is False]
    if reaching != [row["fixtureId"] for row in rows if row["fixtureId"] != "system-override"]:
        raise BoundedTemplateError("clock-path")
    if avoiding != ["system-override"]:
        raise BoundedTemplateError("clock-path")
    override = next(row for row in rows if row["fixtureId"] == "system-override")
    if override["absentFunctionCode"] is not None or override["metadataPresent"] is not False:
        raise BoundedTemplateError("clock-path")
    if any(
        row["absentFunctionCode"] != "clock-denied"
        for row in rows
        if row["fixtureId"] != "system-override"
    ):
        raise BoundedTemplateError("clock-denied")
    if any(row["dateString"] not in {None, APPROVED_CLOCK_OUTPUT} for row in rows):
        raise BoundedTemplateError("clock-format")
    return {
        **common_fields(),
        "adopted": False,
        "approvedFormat": APPROVED_CLOCK_FORMAT,
        "callSiteCount": 1,
        "evaluated": True,
        "expectedOutput": APPROVED_CLOCK_OUTPUT,
        "fixturePaths": rows,
        "fixedInstant": EVALUATED_CLOCK.instant,
        "hostClockPermitted": False,
        "hostLocalePermitted": False,
        "hostTimezonePermitted": False,
        "locale": EVALUATED_CLOCK.locale,
        "preservesPublisherSemantics": False,
        "publisherFunction": "local-datetime-now-strftime",
        "systemOverrideDropsMetadata": True,
        "systemOverrideSelected": False,
        "timezone": EVALUATED_CLOCK.timezone,
        "unapprovedFormatRejected": True,
    }


def build_deterministic_clock_policy() -> dict[str, Any]:
    """Seal the clock-policy record."""
    document = assemble_deterministic_clock_policy()
    require_deterministic_clock_policy(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_deterministic_clock_policy(root: Path | None = None) -> dict[str, Any]:
    """Load the committed clock policy and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_deterministic_clock_policy():
        raise MeasurementError("record-drift")
    return loaded


def require_deterministic_clock_policy(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse adoption of the frozen clock or a host-clock fallback."""
    if document["adopted"] is not False or document["evaluated"] is not True:
        raise BoundedTemplateError("clock")
    if (
        document["preservesPublisherSemantics"] is not False
        or document["systemOverrideSelected"] is not False
    ):
        raise BoundedTemplateError("clock")
    if document["hostClockPermitted"] is not False or document["hostLocalePermitted"] is not False:
        raise BoundedTemplateError("clock")
    if (
        document["hostTimezonePermitted"] is not False
        or document["expectedOutput"] != APPROVED_CLOCK_OUTPUT
    ):
        raise BoundedTemplateError("clock")
    if (
        document["approvedFormat"] != APPROVED_CLOCK_FORMAT
        or document["fixedInstant"] != "2026-01-01T00:00:00Z"
    ):
        raise BoundedTemplateError("clock")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
