"""The fixed UTC/C clock is adopted and fails closed."""

from __future__ import annotations

from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_FORMAT,
    APPROVED_CLOCK_OUTPUT,
    BoundedTemplateError,
    ClockPolicy,
    render_pinned,
)
from patchpilot_intelligence_evals.deterministic_clock_policy import load_deterministic_clock_policy
from patchpilot_intelligence_evals.fixed_render_clock import (
    ADOPTED_CLOCK,
    build_fixed_render_clock,
    load_fixed_render_clock,
    require_adopted_clock,
)
from patchpilot_intelligence_evals.pinned_template_evidence import load_templates
from patchpilot_intelligence_evals.track12c_authority import FIXED_INSTANT, Track12CError


def _user() -> list[dict[str, str]]:
    return [{"role": "user", "content": "Explain synthetic item SYN-1."}]


def test_adopted_clock_rejects_host_state_and_other_formats() -> None:
    document = load_fixed_render_clock()
    assert document == build_fixed_render_clock()
    assert document["adopted"] is True
    assert document["policyVersion"] == "fixed-render-clock-1.0.0"
    assert document["fixedInstant"] == "2026-01-01T00:00:00Z"
    assert document["timezone"] == "UTC"
    assert document["locale"] == "C"
    assert document["approvedFormats"] == ["%d %B %Y"]
    assert document["expectedClockOutput"] == "01 January 2026"
    assert document["hostFallbackPermitted"] is False
    assert document["hostClockPermitted"] is False
    assert document["hostTimezonePermitted"] is False
    assert document["hostLocalePermitted"] is False
    assert document["preservesPublisherSemantics"] is False
    assert document["rejectionBehavior"] == "fail-closed"
    assert document["fixturesAvoidingClock"] == ["system-override"]
    assert document["fixturesReachingClock"] == 11
    assert document["callSiteCount"] == 1
    historical = load_deterministic_clock_policy()
    assert historical["adopted"] is False
    require_adopted_clock(ADOPTED_CLOCK)
    local = ClockPolicy(
        True, FIXED_INSTANT, "local", "C", APPROVED_CLOCK_FORMAT, APPROVED_CLOCK_OUTPUT
    )
    locale = ClockPolicy(
        True, FIXED_INSTANT, "UTC", "en_US", APPROVED_CLOCK_FORMAT, APPROVED_CLOCK_OUTPUT
    )
    for clock, code in ((None, "clock-denied"), (local, "host-clock"), (locale, "host-clock")):
        try:
            require_adopted_clock(clock)
        except Track12CError as exc:
            assert exc.code == code
        else:
            raise AssertionError(code)
    _embedded, standalone = load_templates()
    template = standalone.decode("utf-8")
    try:
        render_pinned(template, _user(), clock=None)
    except BoundedTemplateError as exc:
        assert exc.code == "clock-denied"
    else:
        raise AssertionError("clock-denied")
    bad = ClockPolicy(True, FIXED_INSTANT, "UTC", "C", "%Y-%m-%d", APPROVED_CLOCK_OUTPUT)
    try:
        render_pinned(template, _user(), clock=bad)
    except BoundedTemplateError as exc:
        assert exc.code == "clock-format-denied"
    else:
        raise AssertionError("clock-format-denied")
