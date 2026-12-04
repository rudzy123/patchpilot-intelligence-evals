"""`/no_think` is fixed for ordinary prompts without rewriting the template."""

from __future__ import annotations

from patchpilot_intelligence_evals.bounded_template_renderer import APPROVED_CLOCK_OUTPUT
from patchpilot_intelligence_evals.pinned_template_evidence import STANDALONE_SHA256, load_templates
from patchpilot_intelligence_evals.reasoning_mode_policy import (
    build_reasoning_mode_policy,
    load_reasoning_mode_policy,
    reject_unfixed_mode,
    render_finding_prompt,
)
from patchpilot_intelligence_evals.track12c_authority import Track12CError, exact_digest


def test_no_think_is_required_and_think_is_rejected() -> None:
    document = load_reasoning_mode_policy()
    assert document == build_reasoning_mode_policy()
    assert document["adopted"] is True
    assert document["authorizedReasoningMode"] == "/no_think"
    assert document["publisherDefaultMode"] == "/think"
    assert document["productChoiceDistinctFromPublisherDefault"] is True
    assert document["templateBytesRewritten"] is False
    assert document["chainOfThoughtRequested"] is False
    assert document["thinkModeRejected"] is True
    assert document["unfixedModeRejected"] is True
    assert document["systemOverrideOrdinaryPrompts"] == "prohibited"
    assert document["systemOverrideFixtures"] == "separately-governed"
    assert document["enableThinkingValue"] is False
    _embedded, standalone = load_templates()
    assert exact_digest(standalone) == STANDALONE_SHA256
    user = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    rendered = render_finding_prompt(user)
    assert rendered["reasoningModeLine"] == "/no_think"
    assert rendered["dateString"] == APPROVED_CLOCK_OUTPUT
    assert "Thought section" not in str(rendered["outputText"])
    try:
        reject_unfixed_mode(user)
    except Track12CError as exc:
        assert exc.code == "unfixed-mode"
    else:
        raise AssertionError("unfixed-mode")
    think = [
        {"role": "system", "content": "synthetic /think"},
        {"role": "user", "content": "Explain synthetic item SYN-3."},
    ]
    try:
        render_finding_prompt(think)
    except Track12CError as exc:
        assert exc.code == "think-mode"
    else:
        raise AssertionError("think-mode")
    override = [
        {"role": "system", "content": "/system_override synthetic"},
        {"role": "user", "content": "Explain synthetic item SYN-5."},
    ]
    try:
        render_finding_prompt(override)
    except Track12CError as exc:
        assert exc.code == "system-override"
    else:
        raise AssertionError("system-override")
    allowed = [
        {"role": "system", "content": "synthetic /no_think"},
        {"role": "user", "content": "Explain synthetic item SYN-4."},
    ]
    assert render_finding_prompt(allowed)["reasoningModeLine"] == "/no_think"
