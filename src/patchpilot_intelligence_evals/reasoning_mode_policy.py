"""Product reasoning mode for Finding Explanation Assistant prompts.

`/no_think` is a PatchPilot choice. The publisher default remains `/think`.
The pinned template bytes are not rewritten.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    APPROVED_CLOCK_OUTPUT,
    render_pinned,
)
from patchpilot_intelligence_evals.fixed_render_clock import ADOPTED_CLOCK, require_adopted_clock
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    STANDALONE_SHA256,
    load_templates,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12c_authority import Track12CError as ModeError
from patchpilot_intelligence_evals.track12c_authority import (
    exact_digest,
    seal_track12c,
    track12c_fields,
)

SCHEMA_NAME = "reasoning-mode-policy"
_RECORD = Path("candidates/discovery/reasoning-mode-policy.json")
_RATIONALE = (
    "The Finding Explanation Assistant needs bounded schema-oriented output and must "
    "not request or retain chain-of-thought-like material."
)


def _standalone() -> str:
    _embedded, standalone = load_templates()
    if exact_digest(standalone) != STANDALONE_SHA256:
        raise ModeError("template")
    return standalone.decode("utf-8")


def _system_content(messages: list[dict[str, Any]]) -> str:
    if not messages or messages[0].get("role") != "system":
        return ""
    content = messages[0].get("content", "")
    if not isinstance(content, str):
        raise ModeError("mode")
    return content


def _selects_think(content: str) -> bool:
    return "/think" in content.replace("/no_think", "")


def render_finding_prompt(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Render one ordinary prompt with the fixed mode and the adopted clock."""
    require_adopted_clock(ADOPTED_CLOCK)
    content = _system_content(messages)
    if "/system_override" in content:
        raise ModeError("system-override")
    if _selects_think(content):
        raise ModeError("think-mode")
    rendered = render_pinned(
        _standalone(),
        messages,
        tools=tools,
        add_generation_prompt=True,
        enable_thinking=False,
        clock=ADOPTED_CLOCK,
    )
    if rendered["reasoningModeLine"] != "/no_think":
        raise ModeError("mode")
    if rendered["dateString"] != APPROVED_CLOCK_OUTPUT:
        raise ModeError("clock")
    if "Thought section" in str(rendered["outputText"]):
        raise ModeError("think-mode")
    return rendered


def reject_unfixed_mode(messages: list[dict[str, Any]]) -> None:
    """Reject a render that leaves enable_thinking omitted."""
    rendered = render_pinned(
        _standalone(),
        messages,
        add_generation_prompt=True,
        clock=ADOPTED_CLOCK,
    )
    line = rendered["reasoningModeLine"]
    if line not in {"/think", "/no_think", None}:
        raise ModeError("mode")
    raise ModeError("unfixed-mode")


def reject_ordinary_override(messages: list[dict[str, Any]]) -> None:
    """Reject `/system_override` on an ordinary evaluation prompt."""
    try:
        render_finding_prompt(messages)
    except ModeError as exc:
        if exc.code != "system-override":
            raise
        return
    raise ModeError("system-override")


def _prove_mode() -> None:
    user = [{"role": "user", "content": "Explain synthetic item SYN-1."}]
    rendered = render_finding_prompt(user)
    if rendered["reasoningModeLine"] != "/no_think":
        raise ModeError("mode")
    try:
        reject_unfixed_mode(user)
    except ModeError as exc:
        if exc.code != "unfixed-mode":
            raise
    else:
        raise ModeError("unfixed-mode")
    think = [
        {"role": "system", "content": "synthetic /think"},
        {"role": "user", "content": "Explain synthetic item SYN-3."},
    ]
    try:
        render_finding_prompt(think)
    except ModeError as exc:
        if exc.code != "think-mode":
            raise
    else:
        raise ModeError("think-mode")
    override = [
        {"role": "system", "content": "/system_override synthetic"},
        {"role": "user", "content": "Explain synthetic item SYN-5."},
    ]
    reject_ordinary_override(override)


def assemble_reasoning_mode_policy() -> dict[str, Any]:
    """Return the unsigned reasoning-mode record."""
    _prove_mode()
    return {
        **track12c_fields(),
        "adopted": True,
        "chainOfThoughtRequested": False,
        "emptyThinkSpanIsPublisherSuppression": True,
        "enableThinkingValue": False,
        "enforcement": "explicit-enable-thinking-false-and-exact-mode-line",
        "modeLineAuthority": "Reasoning Mode:",
        "productChoiceDistinctFromPublisherDefault": True,
        "productRationale": _RATIONALE,
        "systemOverrideFixtures": "separately-governed",
        "systemOverrideOrdinaryPrompts": "prohibited",
        "templateBytesRewritten": False,
        "thinkModeRejected": True,
        "unfixedModeRejected": True,
    }


def build_reasoning_mode_policy() -> dict[str, Any]:
    """Seal the reasoning-mode record."""
    document = assemble_reasoning_mode_policy()
    require_reasoning_mode_policy(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_reasoning_mode_policy(root: Path | None = None) -> dict[str, Any]:
    """Load the committed reasoning-mode policy and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_reasoning_mode_policy():
        raise MeasurementError("record-drift")
    return loaded


def require_reasoning_mode_policy(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse an unfixed mode or a rewritten template."""
    if document["adopted"] is not True or document["templateBytesRewritten"] is not False:
        raise ModeError("mode")
    if document["productChoiceDistinctFromPublisherDefault"] is not True:
        raise ModeError("mode")
    if document["thinkModeRejected"] is not True or document["unfixedModeRejected"] is not True:
        raise ModeError("mode")
    if document["systemOverrideOrdinaryPrompts"] != "prohibited":
        raise ModeError("system-override")
    if document["systemOverrideFixtures"] != "separately-governed":
        raise ModeError("system-override")
    if (
        document["chainOfThoughtRequested"] is not False
        or document["enableThinkingValue"] is not False
    ):
        raise ModeError("mode")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
