"""Pinned template evidence. The record does not transfer a payload."""

from __future__ import annotations

import json
from typing import Any

from patchpilot_intelligence_evals.pinned_template_evidence import (
    EMBEDDED_JSON_PATH,
    EMBEDDED_PATH,
    EMBEDDED_SHA256,
    STANDALONE_PATH,
    STANDALONE_SHA256,
    build_pinned_template_evidence,
    load_pinned_template_evidence,
    load_templates,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root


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
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadBytesSaved"] == 0
    assert document["tokenizerPayloadDownloaded"] is False
    assert document["graphLoaded"] is False
    assert document["graphDownloaded"] is False
    assert document["modelPayloadDownloaded"] is False
    assert document["runInvoked"] is False
    assert document["repositoryCloned"] is False
    assert document["gatedTermsAccepted"] is False
    assert document["normalizationPerformed"] is False
    assert document["sessionId"] == "intelligence-track-12b"


def test_pinned_templates_match_the_sealed_record() -> None:
    document = load_pinned_template_evidence()
    assert document == build_pinned_template_evidence()
    _frozen(document)
    embedded, standalone = load_templates()
    assert len(embedded) == 5_573
    assert len(standalone) == 5_575
    assert document["embeddedTemplateSha256"] == EMBEDDED_SHA256
    assert document["standaloneTemplateSha256"] == STANDALONE_SHA256
    assert document["embeddedTemplateBytes"] == 5_573
    assert document["standaloneTemplateBytes"] == 5_575
    assert document["sessionRetrievalBytes"] == 78_306
    assert document["withinMetadataCeilings"] is True
    committed = {item["path"] for item in document["retrievedFiles"] if item["committed"] is True}
    assert committed == {"chat_template.jinja"}
    assert all(item["path"] != "tokenizer.json" for item in document["retrievedFiles"])
    root = repo_root()
    wrapper = json.loads((root / EMBEDDED_JSON_PATH).read_text(encoding="utf-8"))
    assert set(wrapper) == {"chat_template"}
    assert wrapper["chat_template"].encode("utf-8") == (root / EMBEDDED_PATH).read_bytes()
    assert (root / STANDALONE_PATH).read_bytes() == standalone
    schema = load_schema("pinned-template-evidence")
    assert schema["additionalProperties"] is False
    assert schema["properties"]["schemaVersion"]["const"] == "1.0.0"
    assert schema["properties"]["acquisitionAuthorized"]["const"] is False
