"""Publisher precedence stays separate from Transformers file precedence."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.template_authority_decision import (
    build_template_authority_decision,
    load_template_authority_decision,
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
    assert document["normalizationPerformed"] is False


def test_protocol_override_is_required_and_no_template_is_selected() -> None:
    document = load_template_authority_decision()
    assert document == build_template_authority_decision()
    _frozen(document)
    assert document["disposition"] == "protocol-override-review-required"
    assert document["publisherIntentEstablished"] is False
    assert document["publisherPrecedence"] == "not-established"
    assert document["runtimePrecedence"] == "standalone-overrides-embedded"
    assert document["runtimeLibrary"] == "transformers"
    assert document["runtimeVersionIntroduced"] == "4.47.0"
    assert document["runtimeVersionConfirmed"] == "4.53.3"
    assert document["sourceIntroducedLines"] == "2102-2106"
    assert document["sourceConfirmedLines"] == "2084-2099"
    assert document["libraryOnProposedRuntimePath"] is False
    assert document["createsDependencyBoundary"] is True
    assert document["exportTransformersVersion"] == "4.54.0.dev0"
    assert document["exportVersionIsRelease"] is False
    assert document["canonicalTemplateSelected"] is False
    assert document["renderingEquivalent"] is True
    assert document["whitespaceNormalizationPermitted"] is False
    assert document["differenceClass"] == "identity-significant-not-rendering-significant"
