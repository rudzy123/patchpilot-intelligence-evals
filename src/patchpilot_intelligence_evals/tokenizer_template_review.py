"""Tokenizer and chat-template co-revision. The template body is not stored."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import base_fields, seal

SCHEMA_NAME = "tokenizer-template-review"
_RECORD = Path("candidates/discovery/tokenizer-template-review.json")
_STANDALONE_SHA = "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
_EMBEDDED_SHA = "253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184"


class Track12ATemplateError(ValueError):
    """A template review failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def template_blocks_planning() -> bool:
    """Whitespace disagreement or an unbound date call blocks planning."""
    return True


def assemble_tokenizer_template_review() -> dict[str, Any]:
    """Return the unsigned tokenizer and template review."""
    if template_blocks_planning() is not True:
        raise Track12ATemplateError("block")
    return {
        **base_fields(),
        "bosToken": None,
        "bosTokenId": 128000,
        "coRevision": True,
        "defaultThinkingMode": "/think",
        "deterministicRendering": "feasible-only-with-frozen-clock",
        "embeddedTemplateBytes": 5573,
        "embeddedTemplateSha256": _EMBEDDED_SHA,
        "eosSourcesAgree": True,
        "eosToken": "<|im_end|>",
        "eosTokenId": 128012,
        "fastFlag": False,
        "mainShaEqualsPinned": True,
        "materialConflict": True,
        "maxPositionEmbeddings": 65536,
        "modelMaxLength": 131072,
        "mutableDriftStatus": "none-at-retrieval",
        "mutableMainAuthoritative": False,
        "padConfigToken": "<|finetune_right_pad_id|>",
        "padSourcesAgree": False,
        "padTokenId": 128004,
        "padTokenizerToken": "<|im_end|>",
        "publisherPythonRequired": False,
        "pythonFileCount": 0,
        "responseTemplateEstablishesSchema": False,
        "responseTemplatePresent": True,
        "specialTokenCount": 248,
        "standaloneTemplateBytes": 5575,
        "standaloneTemplateSha256": _STANDALONE_SHA,
        "stockJinjaSufficient": False,
        "strftimeNowIsStockJinja": False,
        "strftimeNowOnDefaultPath": True,
        "templateBlocksPlanning": True,
        "templateDisagreement": "whitespace-two-bytes",
        "templatesAgree": False,
        "thinkingMarkersPresent": True,
        "tokenizerClass": "PreTrainedTokenizerFast",
        "toolCallMarkersPresent": True,
        "trustRemoteCodeRequired": False,
    }


def build_tokenizer_template_review() -> dict[str, Any]:
    """Seal the tokenizer and template review."""
    document = assemble_tokenizer_template_review()
    require_tokenizer_template_review(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_tokenizer_template_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed template review and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_tokenizer_template_review():
        raise MeasurementError("record-drift")
    return loaded


def require_tokenizer_template_review(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a claim that the two templates match or that remote code is required."""
    if document["coRevision"] is not True or document["mutableMainAuthoritative"] is not False:
        raise Track12ATemplateError("revision")
    if document["templatesAgree"] is not False or document["templateBlocksPlanning"] is not True:
        raise Track12ATemplateError("template")
    if (
        document["strftimeNowOnDefaultPath"] is not True
        or document["stockJinjaSufficient"] is not False
    ):
        raise Track12ATemplateError("jinja")
    if document["trustRemoteCodeRequired"] is not False or document["pythonFileCount"] != 0:
        raise Track12ATemplateError("remote-code")
    if document["eosSourcesAgree"] is not True or document["padSourcesAgree"] is not False:
        raise Track12ATemplateError("special-token")
    if document["responseTemplateEstablishesSchema"] is not False:
        raise Track12ATemplateError("schema-screen")
    if document["embeddedTemplateBytes"] + 2 != document["standaloneTemplateBytes"]:
        raise Track12ATemplateError("template-bytes")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )
