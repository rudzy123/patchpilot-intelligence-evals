"""The standalone template is the PatchPilot canonical template."""

from __future__ import annotations

from patchpilot_intelligence_evals.pinned_template_evidence import (
    EMBEDDED_SHA256,
    STANDALONE_SHA256,
    load_templates,
)
from patchpilot_intelligence_evals.rendering_protocol_override import (
    build_rendering_protocol_override,
    load_rendering_protocol_override,
    reject_rewritten_template,
)
from patchpilot_intelligence_evals.track12c_authority import Track12CError, exact_digest


def test_standalone_bytes_are_adopted_without_publisher_intent() -> None:
    document = load_rendering_protocol_override()
    assert document == build_rendering_protocol_override()
    assert document["disposition"] == "patchpilot-rendering-protocol-adopted"
    assert document["selectedTemplate"] == "standalone"
    assert document["policyAuthority"] == "patchpilot-controlled"
    assert document["publisherIntentClaimed"] is False
    assert document["adoptedAsPublisherProtocol"] is False
    assert document["publisherPrecedence"] == "not-established"
    assert document["precedenceRule"] == "patchpilot-standalone-first"
    assert document["canonicalTemplateBytes"] == 5_575
    assert document["canonicalTemplateSha256"] == STANDALONE_SHA256
    assert document["embeddedTemplateSha256"] == EMBEDDED_SHA256
    assert document["embeddedTemplateBytes"] == 5_573
    assert document["differenceOffset"] == 1_229
    assert document["differenceLine"] == 35
    assert document["differenceColumn"] == 1
    assert document["insertedByteValues"] == [32, 32]
    assert document["renderingSignificant"] is False
    assert document["normalizationPerformed"] is False
    assert document["proposalIndivisible"] is True
    assert document["track12bRecordsChanged"] is False
    assert document["track11aRecordsChanged"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    embedded, standalone = load_templates()
    assert exact_digest(standalone) == STANDALONE_SHA256
    assert exact_digest(embedded) == EMBEDDED_SHA256
    reject_rewritten_template(standalone)
    collapsed = standalone[:1_229] + standalone[1_231:]
    try:
        reject_rewritten_template(collapsed)
    except Track12CError as exc:
        assert exc.code == "normalization"
    else:
        raise AssertionError("normalization")
    try:
        reject_rewritten_template(standalone.replace(b"\n", b"\r\n"))
    except Track12CError as exc:
        assert exc.code == "normalization"
    else:
        raise AssertionError("normalization")
