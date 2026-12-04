"""The frozen clock is evaluated and stays unadopted."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_FORMAT,
    APPROVED_CLOCK_OUTPUT,
    EVALUATED_CLOCK,
    BoundedTemplateError,
    ClockPolicy,
    render_pinned,
)
from patchpilot_intelligence_evals.deterministic_clock_policy import (
    build_deterministic_clock_policy,
    load_deterministic_clock_policy,
)
from patchpilot_intelligence_evals.pinned_template_evidence import load_templates
from patchpilot_intelligence_evals.schemas import repo_root


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["hostClockPermitted"] is False
    assert document["hostLocalePermitted"] is False
    assert document["hostTimezonePermitted"] is False


def test_clock_policy_rejects_host_time_and_stays_unadopted() -> None:
    document = load_deterministic_clock_policy()
    assert document == build_deterministic_clock_policy()
    _frozen(document)
    assert document["adopted"] is False
    assert document["evaluated"] is True
    assert document["preservesPublisherSemantics"] is False
    assert document["publisherFunction"] == "local-datetime-now-strftime"
    assert document["fixedInstant"] == "2026-01-01T00:00:00Z"
    assert document["timezone"] == "UTC"
    assert document["locale"] == "C"
    assert document["approvedFormat"] == "%d %B %Y"
    assert document["expectedOutput"] == "01 January 2026"
    assert document["systemOverrideSelected"] is False
    assert document["systemOverrideDropsMetadata"] is True
    assert document["callSiteCount"] == 1
    assert document["unapprovedFormatRejected"] is True
    paths = {row["fixtureId"]: row for row in document["fixturePaths"]}
    assert paths["system-override"]["clockInvoked"] is False
    assert paths["system-override"]["absentFunctionCode"] is None
    assert paths["system-override"]["metadataPresent"] is False
    assert paths["date-sensitive-default"]["absentFunctionCode"] == "clock-denied"
    assert paths["date-sensitive-default"]["dateString"] == "01 January 2026"
    assert all(
        row["absentFunctionCode"] == "clock-denied"
        for row in document["fixturePaths"]
        if row["fixtureId"] != "system-override"
    )
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/bounded_template_renderer.py"
    ).read_text(encoding="utf-8")
    assert "import datetime" not in source
    assert "import locale" not in source
    assert "import os" not in source
    assert "import subprocess" not in source
    assert "import socket" not in source
    assert "datetime.now" not in source
    assert "time.time" not in source
    embedded, _standalone = load_templates()
    template = embedded.decode("utf-8")
    messages = [{"role": "user", "content": "Explain synthetic item SYN-12."}]
    rendered = render_pinned(template, messages, clock=EVALUATED_CLOCK)
    assert rendered["dateString"] == APPROVED_CLOCK_OUTPUT
    assert "04 December 2026" not in rendered["outputText"]
    try:
        render_pinned(template, messages, clock=None)
    except BoundedTemplateError as exc:
        assert exc.code == "clock-denied"
    else:
        raise AssertionError("missing clock was accepted")
    foreign = ClockPolicy(
        adopted=False,
        instant="2026-01-01T00:00:00Z",
        timezone="America/Chicago",
        locale="en_US.UTF-8",
        approved_format=APPROVED_CLOCK_FORMAT,
        output=APPROVED_CLOCK_OUTPUT,
    )
    foreign_render = render_pinned(template, messages, clock=foreign)
    assert foreign_render["dateString"] == APPROVED_CLOCK_OUTPUT
    assert foreign_render["outputSha256"] == rendered["outputSha256"]
    rejected = ClockPolicy(
        adopted=False,
        instant="2026-01-01T00:00:00Z",
        timezone="UTC",
        locale="C",
        approved_format="%Y",
        output="2026",
    )
    try:
        render_pinned(template, messages, clock=rejected)
    except BoundedTemplateError as exc:
        assert exc.code == "clock-format-denied"
    else:
        raise AssertionError("unapproved format was accepted")
