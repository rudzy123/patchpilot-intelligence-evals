"""Pinned inventory tests. They do not download a payload."""

from __future__ import annotations

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.pinned_artifact_inventory import (
    SCHEMA_NAME,
    build_pinned_artifact_inventory,
    load_pinned_artifact_inventory,
    logical_bytes,
)
from patchpilot_intelligence_evals.track12a_review_cli import VALIDATION

_REQUIRED = {
    "chat_template.jinja",
    "config.json",
    "generation_config.json",
    "onnx/model_q4.onnx",
    "onnx/model_q4.onnx_data",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
}


def test_inventory_is_closed_and_sized() -> None:
    document = load_pinned_artifact_inventory()
    assert document == build_pinned_artifact_inventory()
    assert document["siblingCount"] == 24
    assert document["inventoryClosed"] is True
    assert document["requiredLogicalBytes"] == 2_854_440_223
    assert document["requiredLogicalBytes"] == logical_bytes(document["files"])
    assert document["requiredLogicalBytes"] <= ARTIFACT_CAP
    assert document["payloadBytesSaved"] == 0
    assert document["tokenizerPayloadDownloaded"] is False
    assert document["xetHashPresentInApi"] is False
    assert SCHEMA_NAME == "pinned-artifact-inventory"
    assert "pinned-artifact-inventory-validation" in VALIDATION


def test_required_files_keep_local_digest_requirements() -> None:
    document = load_pinned_artifact_inventory()
    included = {item["path"] for item in document["files"] if item["includedInLogicalBytes"]}
    assert included == _REQUIRED
    for item in document["files"]:
        if item["path"] in {"onnx/model_q4.onnx", "onnx/model_q4.onnx_data", "tokenizer.json"}:
            assert item["upstreamDigestType"] == "sha256"
            assert item["upstreamSha256"]
            assert item["localSha256Required"] is True
        if item["classification"].startswith("required") and item["upstreamSha256"] is None:
            assert item["observedMetadataSha256"]
            assert item["localSha256Required"] is True
        if "fp16" in item["path"] or item["path"] == "onnx/model.onnx":
            assert item["includedInLogicalBytes"] is False
    tokenizer = next(item for item in document["files"] if item["path"] == "tokenizer.json")
    assert tokenizer["publishedBytes"] > 1_048_576
    assert tokenizer["observedMetadataSha256"] is None
