"""Protocol identity stays unsealed. An override review is required."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.protocol_rendering_identity import (
    build_protocol_rendering_identity,
    load_protocol_rendering_identity,
)


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["planDigest"] == "not-issued"


def test_protocol_requires_an_override_and_fixes_no_mode() -> None:
    document = load_protocol_rendering_identity()
    assert document == build_protocol_rendering_identity()
    _frozen(document)
    assert document["protocolIdentitySealed"] is False
    assert document["overrideRequired"] is True
    assert document["canonicalTemplateSelected"] is False
    assert document["templateByteSelectionAdopted"] is False
    assert document["libraryWouldLoad"] == "standalone-chat-template.jinja"
    assert document["publisherPrecedence"] == "not-established"
    assert document["runtimePrecedence"] == "standalone-overrides-embedded"
    assert document["reasoningModeFixed"] is False
    assert document["authorizedReasoningMode"] == "not-fixed"
    assert document["publisherDefaultMode"] == "/think"
    assert document["noThinkPublisherSupported"] is True
    assert document["noThinkIsDefault"] is False
    assert document["thinkPublisherSupported"] is True
    assert document["readmeSampleMode"] == "/no_think"
    assert document["readmeSampleIsMandatory"] is False
    assert document["systemOverrideSelected"] is False
    assert document["systemOverridePublisherSupported"] is True
    assert document["clockAdopted"] is False
    assert document["frozenClockRequiredForDeterminism"] is True
    assert document["frozenClockPreservesPublisherSemantics"] is False
    assert document["customGlobalRequired"] is True
    assert document["responseTemplateAtPin"] is True
    assert document["responseTemplateEstablishesSchema"] is False
    assert document["responseParsingInProtocol"] is False
    assert document["mutableMainMatchesPinnedTemplates"] is True
    assert document["mutableMainAuthoritative"] is False
    assert document["parentRevision"] == "af50613703fb6f10ffcb21b27ad48edcb8334232"
    assert document["parentTemplatesMatchPin"] is True
    assert document["parentResponseTemplatePresent"] is False
    assert document["postPinDriftObserved"] is False
    assert document["tokenLevelEquivalenceClaimed"] is False
