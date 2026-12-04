"""Closed synthetic fixtures. They carry no tenant data and no host clock."""

from __future__ import annotations

import json
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import EVALUATED_CLOCK, render_pinned
from patchpilot_intelligence_evals.pinned_template_evidence import load_templates
from patchpilot_intelligence_evals.template_rendering_fixtures import (
    build_template_rendering_fixtures,
    load_template_rendering_fixtures,
)

_IDS = (
    "user-only",
    "system-and-user",
    "explicit-think",
    "explicit-no-think",
    "system-override",
    "tool-definition",
    "tool-call",
    "tool-response",
    "response-contract",
    "missing-system",
    "empty-tools",
    "date-sensitive-default",
)


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["normalizationPerformed"] is False


def test_fixture_set_is_closed_and_synthetic() -> None:
    document = load_template_rendering_fixtures()
    assert document == build_template_rendering_fixtures()
    _frozen(document)
    assert document["fixtureCount"] == 12
    assert tuple(item["fixtureId"] for item in document["fixtures"]) == _IDS
    for fixture in document["fixtures"]:
        assert fixture["clockPolicy"] == "evaluated-fixed-instant-not-adopted"
        assert fixture["addGenerationPrompt"] is True
        assert fixture["enableThinking"] == "omitted"
        text = json.dumps(fixture)
        assert "tenant" not in text
        assert "SYN-" in text
    response = next(
        item for item in document["fixtures"] if item["fixtureId"] == "response-contract"
    )
    response_text = json.dumps(response)
    assert response["expectedReasoningModeLine"] == "/no_think"
    assert "SYN-ORG" in response_text
    assert "SYN-FIND" in response_text
    embedded, _standalone = load_templates()
    template = embedded.decode("utf-8")
    base = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    omitted = render_pinned(template, base, tools=None, clock=EVALUATED_CLOCK)
    empty = render_pinned(template, base, tools=[], clock=EVALUATED_CLOCK)
    assert omitted["outputSha256"] == empty["outputSha256"]
    quiet = render_pinned(template, base, clock=EVALUATED_CLOCK, enable_thinking=False)
    assert quiet["reasoningModeLine"] == "/no_think"
    assert quiet["clockInvoked"] is True
    assert quiet["reasoningModeLine"] != "/think"
