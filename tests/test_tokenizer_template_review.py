"""Tokenizer and template tests. The template body is not stored."""

from __future__ import annotations

from patchpilot_intelligence_evals.tokenizer_template_review import (
    build_tokenizer_template_review,
    load_tokenizer_template_review,
)


def test_template_conflict_blocks_planning() -> None:
    document = load_tokenizer_template_review()
    assert document == build_tokenizer_template_review()
    assert document["coRevision"] is True
    assert document["templatesAgree"] is False
    assert document["templateDisagreement"] == "whitespace-two-bytes"
    assert document["embeddedTemplateBytes"] + 2 == document["standaloneTemplateBytes"]
    assert document["strftimeNowOnDefaultPath"] is True
    assert document["strftimeNowIsStockJinja"] is False
    assert document["stockJinjaSufficient"] is False
    assert document["templateBlocksPlanning"] is True
    assert document["deterministicRendering"] == "feasible-only-with-frozen-clock"


def test_special_tokens_remote_code_and_drift() -> None:
    document = load_tokenizer_template_review()
    assert document["eosTokenId"] == 128012
    assert document["eosToken"] == "<|im_end|>"
    assert document["eosSourcesAgree"] is True
    assert document["bosToken"] is None
    assert document["bosTokenId"] == 128000
    assert document["padSourcesAgree"] is False
    assert document["padTokenId"] == 128004
    assert document["thinkingMarkersPresent"] is True
    assert document["toolCallMarkersPresent"] is True
    assert document["responseTemplatePresent"] is True
    assert document["responseTemplateEstablishesSchema"] is False
    assert document["trustRemoteCodeRequired"] is False
    assert document["publisherPythonRequired"] is False
    assert document["pythonFileCount"] == 0
    assert document["mainShaEqualsPinned"] is True
    assert document["mutableDriftStatus"] == "none-at-retrieval"
    assert document["mutableMainAuthoritative"] is False
