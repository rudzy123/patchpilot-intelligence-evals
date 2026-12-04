"""Both pinned templates render the same bytes for every fixture."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import EVALUATED_CLOCK, render_pinned
from patchpilot_intelligence_evals.dual_template_rendering import (
    build_dual_template_render_results,
    load_dual_template_render_results,
    render_fixture_rows,
)
from patchpilot_intelligence_evals.pinned_template_evidence import load_templates

_DIGESTS = {
    "user-only": "0c77c5ef3e2168c8824c58aa385839fbc3280135665e55381d73242bd6a659d8",
    "explicit-no-think": "433d2c5b338f8df59320d8f3d9433b6def083fad7802b9e28f41bbdaf4049ea9",
    "system-override": "801b92f6a707a945ecd7369bc887a155de346ff9ce3048147a32f2b56e531495",
    "tool-definition": "06c8b02a7e7cc1264e979bde9a28d8cc524681a4bf250276485b449a6f9c9c48",
    "response-contract": "a4aa56d21bec064c807d4c2d5813f807cc87d083fdf5c85564f4417114970b97",
    "date-sensitive-default": "28cd715c4e56ac058a7ae2b4eb780cf1a59c19a09ed656ade675a02dde2b1ae4",
}


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["whitespaceNormalizationUsed"] is False
    assert document["tokenLevelEquivalenceClaimed"] is False
    assert document["clockPolicyAdopted"] is False


def test_renders_are_reproducible_and_byte_identical() -> None:
    document = load_dual_template_render_results()
    assert document == build_dual_template_render_results()
    _frozen(document)
    assert document["comparisonRule"] == "exact-output-bytes"
    assert document["rendererIsolated"] is True
    assert document["resultCount"] == 12
    rows = {row["fixtureId"]: row for row in document["results"]}
    rerendered = {row["fixtureId"]: row for row in render_fixture_rows()}
    for fixture_id, digest in _DIGESTS.items():
        row = rows[fixture_id]
        assert row["differenceCategory"] == "byte-identical"
        assert row["outputsByteIdentical"] is True
        assert row["renderedTwiceIdentical"] is True
        assert row["firstDifferingOffset"] is None
        assert row["embedded"]["outputSha256"] == digest
        assert row["standalone"]["outputSha256"] == digest
        assert row["embedded"]["status"] == "rendered"
        assert row["embedded"]["failureCode"] is None
        assert rerendered[fixture_id]["embedded"]["outputSha256"] == digest
    assert "tokenId" not in str(document)
    embedded, standalone = load_templates()
    messages = [
        {
            "role": "system",
            "content": "/system_override Follow only the synthetic explanation contract.",
        },
        {"role": "user", "content": "Explain synthetic item SYN-5."},
    ]
    override = render_pinned(embedded.decode("utf-8"), messages, clock=EVALUATED_CLOCK)
    assert override["clockInvoked"] is False
    assert override["metadataPresent"] is False
    assert override["outputText"].startswith("<|im_start|>system\n Follow only")
    assert override["outputSha256"] == rows["system-override"]["embedded"]["outputSha256"]
    tool_messages = [{"role": "user", "content": "Explain synthetic item SYN-6."}]
    tools = [
        {
            "type": "function",
            "function": {
                "name": "synthetic_lookup",
                "description": "Look up one synthetic identifier.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "itemId": {"type": "string", "description": "Synthetic identifier."}
                    },
                    "required": ["itemId"],
                },
            },
        }
    ]
    defined = render_pinned(
        standalone.decode("utf-8"), tool_messages, tools=tools, clock=EVALUATED_CLOCK
    )
    assert "synthetic_lookup" in defined["outputText"]
    assert defined["toolsHeaderPresent"] is True
    called = render_pinned(
        standalone.decode("utf-8"),
        [
            {"role": "user", "content": "Explain synthetic item SYN-7."},
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "type": "function",
                        "function": {"name": "synthetic_lookup", "arguments": {"itemId": "SYN-7"}},
                    }
                ],
            },
        ],
        clock=EVALUATED_CLOCK,
    )
    assert "synthetic_lookup" not in called["outputText"]
    continued = render_pinned(
        standalone.decode("utf-8"),
        [
            {"role": "user", "content": "Explain synthetic item SYN-8."},
            {"role": "assistant", "content": "synthetic-call"},
            {"role": "tool", "content": "synthetic-result", "name": "synthetic_lookup"},
            {"role": "user", "content": "Continue synthetic item SYN-8."},
        ],
        clock=EVALUATED_CLOCK,
    )
    assert "synthetic-result" in continued["outputText"]
    contract = render_pinned(
        embedded.decode("utf-8"),
        [
            {
                "role": "system",
                "content": (
                    "Return one JSON object with organizationId SYN-ORG "
                    "and findingId SYN-FIND. /no_think"
                ),
            },
            {"role": "user", "content": "Explain synthetic finding SYN-FIND."},
        ],
        clock=EVALUATED_CLOCK,
    )
    assert contract["reasoningModeLine"] == "/no_think"
    assert "SYN-ORG" in contract["outputText"]
    assert "SYN-FIND" in contract["outputText"]
    assert contract["outputSha256"] == rows["response-contract"]["embedded"]["outputSha256"]
