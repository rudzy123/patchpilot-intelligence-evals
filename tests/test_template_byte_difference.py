"""Exact two-byte template difference. The bodies are not normalized."""

from __future__ import annotations

import unicodedata
from typing import Any

from patchpilot_intelligence_evals.bounded_template_renderer import (
    BoundedTemplateError,
    render_pinned,
)
from patchpilot_intelligence_evals.pinned_template_evidence import load_templates
from patchpilot_intelligence_evals.template_byte_difference import (
    build_template_byte_difference,
    load_template_byte_difference,
)


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["normalizationPerformed"] is False


def test_difference_is_two_spaces_at_offset_1229() -> None:
    document = load_template_byte_difference()
    assert document == build_template_byte_difference()
    _frozen(document)
    embedded, standalone = load_templates()
    assert document["embeddedOffset"] == 1_229
    assert document["line"] == 35
    assert document["column"] == 1
    assert document["byteValues"] == [32, 32]
    assert document["operation"] == "insert-into-standalone"
    assert document["differenceClass"] == "identity-significant-not-rendering-significant"
    assert document["identitySignificant"] is True
    assert document["renderingSignificant"] is False
    assert document["renderedBytesAffected"] is False
    assert document["jsonDecodingRemovesDifference"] is False
    assert document["nfcEqual"] is False
    assert document["alreadyNfc"] is True
    assert document["bomPresent"] is False
    assert document["carriageReturnCount"] == 0
    assert document["lineEnding"] == "lf"
    assert document["embeddedLineFeedCount"] == 91
    assert document["standaloneLineFeedCount"] == 91
    assert document["embeddedFinalNewline"] is False
    assert document["standaloneFinalNewline"] is False
    assert standalone[1_229:1_231] == b"  "
    assert embedded[1_229:] == standalone[1_231:]
    embedded_text = embedded.decode("utf-8")
    standalone_text = standalone.decode("utf-8")
    assert unicodedata.normalize("NFC", embedded_text) != unicodedata.normalize(
        "NFC", standalone_text
    )
    collapsed = standalone[:1_229] + standalone[1_230:]
    try:
        render_pinned(collapsed.decode("utf-8"), [{"role": "user", "content": "SYN-1"}])
    except BoundedTemplateError as exc:
        assert exc.code == "identity-mismatch"
    else:
        raise AssertionError("trimmed template was accepted")
