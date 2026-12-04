"""Closed synthetic fixtures for the pinned SmolLM3 templates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import EVALUATED_CLOCK, render_pinned
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    common_fields,
    load_templates,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root

SCHEMA_NAME = "template-rendering-fixture"
_RECORD = Path("candidates/discovery/template-rendering-fixtures.json")
_CONTRACT = "Follow the synthetic explanation contract."
_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "synthetic_lookup",
        "description": "Look up one synthetic identifier.",
        "parameters": {
            "type": "object",
            "properties": {"itemId": {"type": "string", "description": "Synthetic identifier."}},
            "required": ["itemId"],
        },
    },
}
_CALL: dict[str, Any] = {
    "type": "function",
    "function": {"name": "synthetic_lookup", "arguments": {"itemId": "SYN-7"}},
}


def _message(role: str, content: str, **extra: Any) -> dict[str, Any]:
    payload = {"content": content, "role": role}
    payload.update(extra)
    return payload


def _fixtures() -> list[dict[str, Any]]:
    return [
        _fixture(
            "user-only",
            "implicit-default",
            [_message("user", "Explain synthetic item SYN-1.")],
            None,
        ),
        _fixture(
            "system-and-user",
            "custom-instructions",
            [
                _message("system", _CONTRACT),
                _message("user", "Explain synthetic item SYN-2."),
            ],
            None,
        ),
        _fixture(
            "explicit-think",
            "explicit-think",
            [
                _message("system", f"{_CONTRACT} /think"),
                _message("user", "Explain synthetic item SYN-3."),
            ],
            None,
        ),
        _fixture(
            "explicit-no-think",
            "explicit-no-think",
            [
                _message("system", f"{_CONTRACT} /no_think"),
                _message("user", "Explain synthetic item SYN-4."),
            ],
            None,
        ),
        _fixture(
            "system-override",
            "system-override",
            [
                _message(
                    "system", "/system_override Follow only the synthetic explanation contract."
                ),
                _message("user", "Explain synthetic item SYN-5."),
            ],
            None,
        ),
        _fixture(
            "tool-definition",
            "tool-definition",
            [_message("user", "Explain synthetic item SYN-6.")],
            [_TOOL],
        ),
        _fixture(
            "tool-call",
            "tool-call",
            [
                _message("user", "Explain synthetic item SYN-7."),
                _message("assistant", "", tool_calls=[_CALL]),
            ],
            None,
        ),
        _fixture(
            "tool-response",
            "tool-response",
            [
                _message("user", "Explain synthetic item SYN-8."),
                _message("assistant", "synthetic-call"),
                _message("tool", "synthetic-result", name="synthetic_lookup"),
                _message("user", "Continue synthetic item SYN-8."),
            ],
            None,
        ),
        _fixture(
            "response-contract",
            "response-contract",
            [
                _message(
                    "system",
                    "Return one JSON object with organizationId SYN-ORG "
                    "and findingId SYN-FIND. /no_think",
                ),
                _message("user", "Explain synthetic finding SYN-FIND."),
            ],
            None,
        ),
        _fixture(
            "missing-system",
            "missing-system",
            [_message("user", "Explain synthetic item SYN-10.")],
            None,
        ),
        _fixture(
            "empty-tools",
            "empty-tools",
            [_message("user", "Explain synthetic item SYN-11.")],
            [],
        ),
        _fixture(
            "date-sensitive-default",
            "date-sensitive-default",
            [_message("user", "Explain synthetic item SYN-12.")],
            None,
        ),
    ]


def _fixture(
    fixture_id: str,
    reasoning_mode: str,
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "addGenerationPrompt": True,
        "clockPolicy": "evaluated-fixed-instant-not-adopted",
        "enableThinking": "omitted",
        "fixtureId": fixture_id,
        "messages": messages,
        "reasoningMode": reasoning_mode,
        "schemaVersion": "1.0.0",
        "tools": tools,
    }
    embedded, _standalone = load_templates()
    rendered = render_pinned(
        embedded.decode("utf-8"),
        messages,
        tools=tools,
        add_generation_prompt=True,
        clock=EVALUATED_CLOCK,
    )
    body["expectedAbsentFunctionFailure"] = fixture_id != "system-override"
    body["expectedControlTokens"] = rendered["controlTokens"]
    body["expectedDateString"] = rendered["dateString"]
    body["expectedReachedBranches"] = rendered["branches"]
    body["expectedReasoningModeLine"] = rendered["reasoningModeLine"]
    body["fixtureSha256"] = sha256_text(
        canonical_dumps(
            {key: value for key, value in body.items() if not key.startswith("expected")}
        )
    )
    return body


def fixture_inputs() -> list[dict[str, Any]]:
    """Return the closed fixture inputs in stable order."""
    return _fixtures()


def assemble_template_rendering_fixtures() -> dict[str, Any]:
    """Return the unsigned fixture-set record."""
    fixtures = _fixtures()
    if [item["fixtureId"] for item in fixtures] != [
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
    ]:
        raise ValueError("fixtures")
    return {**common_fields(), "fixtureCount": len(fixtures), "fixtures": fixtures}


def build_template_rendering_fixtures() -> dict[str, Any]:
    """Seal the fixture-set record."""
    document = assemble_template_rendering_fixtures()
    require_template_rendering_fixtures(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_template_rendering_fixtures(root: Path | None = None) -> dict[str, Any]:
    """Load the committed fixture set and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_template_rendering_fixtures():
        raise MeasurementError("record-drift")
    return loaded


def require_template_rendering_fixtures(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a fixture that uses a host clock or real tenant data."""
    if document["fixtureCount"] != 12 or len(document["fixtures"]) != 12:
        raise ValueError("fixtures")
    seen: set[str] = set()
    for fixture in document["fixtures"]:
        if (
            fixture["fixtureId"] in seen
            or fixture["clockPolicy"] != "evaluated-fixed-instant-not-adopted"
        ):
            raise ValueError("fixtures")
        seen.add(str(fixture["fixtureId"]))
        if fixture["addGenerationPrompt"] is not True or fixture["enableThinking"] != "omitted":
            raise ValueError("fixtures")
        text = json.dumps(fixture)
        if "SYN-" not in text or "tenant" in text.lower():
            raise ValueError("fixtures")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
