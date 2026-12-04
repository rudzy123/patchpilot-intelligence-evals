"""Batch size 1 writes no pad id. General padding stays unresolved."""

from __future__ import annotations

from patchpilot_intelligence_evals.batch_one_padding_policy import (
    batch_one_mask,
    build_batch_one_padding_policy,
    load_batch_one_padding_policy,
    reject_general_padding,
)
from patchpilot_intelligence_evals.special_token_authority import load_special_token_authority
from patchpilot_intelligence_evals.track12c_authority import Track12CError


def test_batch_one_policy_does_not_invent_a_pad_mapping() -> None:
    document = load_batch_one_padding_policy()
    assert document == build_batch_one_padding_policy()
    assert document["batchSize"] == 1
    assert document["sequenceCount"] == 1
    assert document["attentionMask"] == "all-ones"
    assert document["padPositionEmitted"] is False
    assert document["padIdWrittenForBatchSizeOne"] is False
    assert document["generalPaddingAuthority"] == "unresolved"
    assert document["generalEosAsPadAdopted"] is False
    assert document["inventedMapping"] is False
    assert document["paddingSide"] == "unresolved"
    assert document["tokenLevelProof"] is False
    assert document["tokenizerPayloadDownloaded"] is False
    assert document["tokenLevelEquivalenceClaimed"] is False
    assert document["bosPrepend"] == "not-injected"
    assert document["bosClassification"] == "unresolved"
    assert document["bosTokenId"] == 128000
    assert document["eosTokenId"] == 128012
    assert document["eosToken"] == "<|im_end|>"
    assert document["padTokenId"] == 128004
    assert document["padMetadataString"] == "<|finetune_right_pad_id|>"
    assert document["tokenizerPadString"] == "<|im_end|>"
    assert document["graphInterfaceConfirmed"] is False
    assert document["sufficientForBatchSizeOnePlanning"] is True
    assert document["planningBlockedByUnresolvedAuthority"] is False
    assert document["unresolvedResidualsBlockPlanning"] is False
    historical = load_special_token_authority()
    assert historical["padClassification"] == "unresolved"
    assert historical["inventedMapping"] is False
    assert historical["tokenizerJsonDownloaded"] is False
    mask = batch_one_mask(4)
    assert mask["attentionMask"] == [1, 1, 1, 1]
    assert mask["padPositions"] == []
    assert mask["padIdWritten"] is False
    try:
        batch_one_mask(0)
    except Track12CError as exc:
        assert exc.code == "padding"
    else:
        raise AssertionError("padding")
    mutated = dict(document)
    mutated["generalEosAsPadAdopted"] = True
    try:
        reject_general_padding(mutated)
    except Track12CError as exc:
        assert exc.code == "pad"
    else:
        raise AssertionError("pad")
