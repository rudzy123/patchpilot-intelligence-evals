"""EOS, BOS, and pad evidence from bounded pinned metadata. No mapping is invented."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import (
    DIGEST,
    Track12BError,
    common_fields,
    seal_track12b,
)
from patchpilot_intelligence_evals.schemas import repo_root

SCHEMA_NAME = "special-token-authority"
_RECORD = Path("candidates/discovery/special-token-authority.json")


def assemble_special_token_authority() -> dict[str, Any]:
    """Return the unsigned special-token record."""
    return {
        **common_fields(),
        "addedToken128000": "<|begin_of_text|>",
        "addedToken128004": "<|finetune_right_pad_id|>",
        "addedToken128012": "<|im_end|>",
        "attentionMaskCanOmitPadForBatchSizeOne": True,
        "batchSizeOneRequiresPadding": False,
        "bosClassification": "unresolved",
        "bosTokenId": 128000,
        "codeExampleIsGraphEvidence": False,
        "configBosTokenId": 128000,
        "configEosTokenId": 128012,
        "configPadTokenId": 128004,
        "eosClassification": "sources-agree",
        "eosToken": "<|im_end|>",
        "eosTokenId": 128012,
        "generationBosTokenId": 128000,
        "generationEosTokenId": 128012,
        "generationPadTokenId": 128004,
        "inventedMapping": False,
        "padClassification": "unresolved",
        "padOverrideRequired": False,
        "padTokenId": 128004,
        "paddingSide": "unresolved",
        "templateEmitsBosToken": False,
        "templateEmitsEosString": True,
        "tokenLevelEquivalenceClaimed": False,
        "tokenizerBosToken": None,
        "tokenizerJsonDownloaded": False,
        "tokenizerPadToken": "<|im_end|>",
    }


def build_special_token_authority() -> dict[str, Any]:
    """Seal the special-token record."""
    document = assemble_special_token_authority()
    require_special_token_authority(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_special_token_authority(root: Path | None = None) -> dict[str, Any]:
    """Load the committed special-token record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_special_token_authority():
        raise MeasurementError("record-drift")
    return loaded


def require_special_token_authority(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse an invented pad mapping or a token-level equivalence claim."""
    if document["inventedMapping"] is not False or document["padClassification"] != "unresolved":
        raise Track12BError("pad")
    if document["bosClassification"] != "unresolved" or document["tokenizerBosToken"] is not None:
        raise Track12BError("bos")
    if document["eosClassification"] != "sources-agree" or document["eosTokenId"] != 128012:
        raise Track12BError("eos")
    if document["eosToken"] != "<|im_end|>" or document["addedToken128012"] != "<|im_end|>":
        raise Track12BError("eos")
    if (
        document["padTokenId"] != 128004
        or document["addedToken128004"] != "<|finetune_right_pad_id|>"
    ):
        raise Track12BError("pad")
    if (
        document["tokenizerPadToken"] != "<|im_end|>"
        or document["padOverrideRequired"] is not False
    ):
        raise Track12BError("pad")
    if (
        document["tokenLevelEquivalenceClaimed"] is not False
        or document["tokenizerJsonDownloaded"] is not False
    ):
        raise Track12BError("tokenizer")
    if (
        document["batchSizeOneRequiresPadding"] is not False
        or document["paddingSide"] != "unresolved"
    ):
        raise Track12BError("padding")
    if document["codeExampleIsGraphEvidence"] is not False:
        raise Track12BError("graph")
    if sealed:
        seal_track12b({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
