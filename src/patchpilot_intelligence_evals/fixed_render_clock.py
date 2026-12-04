"""Adopted fixed UTC/C clock for the one approved strftime format.

The host clock, host timezone, and host locale are not consulted.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_FORMAT,
    APPROVED_CLOCK_OUTPUT,
    BoundedTemplateError,
    ClockPolicy,
    render_pinned,
)
from patchpilot_intelligence_evals.dual_template_rendering import render_fixture_rows
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import DIGEST, load_templates
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12c_authority import (
    CLOCK_POLICY_VERSION,
    FIXED_INSTANT,
    seal_track12c,
    track12c_fields,
)
from patchpilot_intelligence_evals.track12c_authority import (
    Track12CError as ClockError,
)

SCHEMA_NAME = "fixed-render-clock"
_RECORD = Path("candidates/discovery/fixed-render-clock.json")
ADOPTED_CLOCK = ClockPolicy(
    adopted=True,
    instant=FIXED_INSTANT,
    timezone="UTC",
    locale="C",
    approved_format=APPROVED_CLOCK_FORMAT,
    output=APPROVED_CLOCK_OUTPUT,
)


def require_adopted_clock(clock: ClockPolicy | None) -> None:
    """Fail closed unless the clock is the one adopted UTC/C policy."""
    if clock is None:
        raise ClockError("clock-denied")
    if clock.timezone != "UTC" or clock.locale != "C":
        raise ClockError("host-clock")
    if clock.instant != FIXED_INSTANT or clock.adopted is not True:
        raise ClockError("clock")
    if clock.approved_format != APPROVED_CLOCK_FORMAT or clock.output != APPROVED_CLOCK_OUTPUT:
        raise ClockError("clock-format-denied")


def _expect_renderer(code: str, clock: ClockPolicy | None) -> None:
    _embedded, standalone = load_templates()
    messages = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    try:
        render_pinned(standalone.decode("utf-8"), messages, clock=clock)
    except BoundedTemplateError as exc:
        if exc.code != code:
            raise ClockError(code) from exc
        return
    raise ClockError(code)


def _prove_fail_closed() -> None:
    require_adopted_clock(ADOPTED_CLOCK)
    for clock, code in (
        (None, "clock-denied"),
        (
            ClockPolicy(
                True, FIXED_INSTANT, "local", "C", APPROVED_CLOCK_FORMAT, APPROVED_CLOCK_OUTPUT
            ),
            "host-clock",
        ),
        (
            ClockPolicy(
                True, FIXED_INSTANT, "UTC", "en_US", APPROVED_CLOCK_FORMAT, APPROVED_CLOCK_OUTPUT
            ),
            "host-clock",
        ),
    ):
        try:
            require_adopted_clock(clock)
        except ClockError as exc:
            if exc.code != code:
                raise
        else:
            raise ClockError(code)
    _expect_renderer("clock-denied", None)
    _expect_renderer(
        "clock-format-denied",
        ClockPolicy(True, FIXED_INSTANT, "UTC", "C", "%Y-%m-%d", APPROVED_CLOCK_OUTPUT),
    )


def assemble_fixed_render_clock() -> dict[str, Any]:
    """Return the unsigned adopted clock record."""
    rows = render_fixture_rows()
    avoiding = [row["fixtureId"] for row in rows if row["standalone"]["clockInvoked"] is False]
    reaching = [row["fixtureId"] for row in rows if row["standalone"]["clockInvoked"] is True]
    if avoiding != ["system-override"] or len(reaching) != 11:
        raise ClockError("clock")
    if any(row["standalone"]["dateString"] not in {None, APPROVED_CLOCK_OUTPUT} for row in rows):
        raise ClockError("clock")
    _prove_fail_closed()
    return {
        **track12c_fields(),
        "adopted": True,
        "approvedFormats": [APPROVED_CLOCK_FORMAT],
        "callSiteCount": 1,
        "fixturesAvoidingClock": avoiding,
        "fixturesReachingClock": len(reaching),
        "policyVersion": CLOCK_POLICY_VERSION,
        "preservesPublisherSemantics": False,
        "rejectionBehavior": "fail-closed",
        "systemOverrideReachesClock": False,
    }


def build_fixed_render_clock() -> dict[str, Any]:
    """Seal the adopted clock record."""
    document = assemble_fixed_render_clock()
    require_fixed_render_clock(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_fixed_render_clock(root: Path | None = None) -> dict[str, Any]:
    """Load the committed clock policy and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_fixed_render_clock():
        raise MeasurementError("record-drift")
    return loaded


def require_fixed_render_clock(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a host fallback or an unapproved format."""
    if document["adopted"] is not True or document["policyVersion"] != CLOCK_POLICY_VERSION:
        raise ClockError("clock")
    if document["approvedFormats"] != [APPROVED_CLOCK_FORMAT]:
        raise ClockError("clock-format-denied")
    if (
        document["rejectionBehavior"] != "fail-closed"
        or document["preservesPublisherSemantics"] is not False
    ):
        raise ClockError("clock")
    if (
        document["fixturesAvoidingClock"] != ["system-override"]
        or document["fixturesReachingClock"] != 11
    ):
        raise ClockError("clock")
    if document["systemOverrideReachesClock"] is not False or document["callSiteCount"] != 1:
        raise ClockError("clock")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
