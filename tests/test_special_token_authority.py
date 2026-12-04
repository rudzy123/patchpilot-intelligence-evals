"""EOS agrees. BOS and pad stay unresolved. No mapping is invented."""

from __future__ import annotations

from typing import Any

from patchpilot_intelligence_evals.special_token_authority import (
    build_special_token_authority,
    load_special_token_authority,
)


def _frozen(document: dict[str, Any]) -> None:
    assert document["acquisitionAuthorized"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["tokenizerPayloadDownloaded"] is False
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["tokenLevelEquivalenceClaimed"] is False
    assert document["inventedMapping"] is False


def test_eos_agrees_and_pad_stays_unresolved() -> None:
    document = load_special_token_authority()
    assert document == build_special_token_authority()
    _frozen(document)
    assert document["eosClassification"] == "sources-agree"
    assert document["eosTokenId"] == 128_012
    assert document["eosToken"] == "<|im_end|>"
    assert document["addedToken128012"] == "<|im_end|>"
    assert document["configEosTokenId"] == 128_012
    assert document["generationEosTokenId"] == 128_012
    assert document["templateEmitsEosString"] is True
    assert document["bosClassification"] == "unresolved"
    assert document["bosTokenId"] == 128_000
    assert document["tokenizerBosToken"] is None
    assert document["addedToken128000"] == "<|begin_of_text|>"
    assert document["templateEmitsBosToken"] is False
    assert document["padClassification"] == "unresolved"
    assert document["padTokenId"] == 128_004
    assert document["addedToken128004"] == "<|finetune_right_pad_id|>"
    assert document["tokenizerPadToken"] == "<|im_end|>"
    assert document["configPadTokenId"] == 128_004
    assert document["generationPadTokenId"] == 128_004
    assert document["padOverrideRequired"] is False
    assert document["paddingSide"] == "unresolved"
    assert document["batchSizeOneRequiresPadding"] is False
    assert document["attentionMaskCanOmitPadForBatchSizeOne"] is True
    assert document["codeExampleIsGraphEvidence"] is False
    assert document["tokenizerJsonDownloaded"] is False
