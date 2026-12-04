"""Batch-size-1 padding boundary. General pad authority stays unresolved.

No pad mapping is invented. No pad id is written for the one-sequence screen.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pinned_template_evidence import DIGEST
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.special_token_authority import assemble_special_token_authority
from patchpilot_intelligence_evals.track12c_authority import Track12CError as PaddingError
from patchpilot_intelligence_evals.track12c_authority import seal_track12c, track12c_fields

SCHEMA_NAME = "batch-one-padding-policy"
_RECORD = Path("candidates/discovery/batch-one-padding-policy.json")
_RESIDUALS = (
    "bos-prepend",
    "general-padding",
    "graph-interface-load-proof",
    "token-level-equivalence",
)


def batch_one_mask(token_count: int) -> dict[str, Any]:
    """Return the all-ones mask for one sequence. No pad position is emitted."""
    if token_count < 1:
        raise PaddingError("padding")
    return {
        "attentionMask": [1] * token_count,
        "batchSize": 1,
        "padIdWritten": False,
        "padPositions": [],
        "sequenceCount": 1,
    }


def reject_general_padding(document: dict[str, Any]) -> None:
    """Refuse a general EOS-as-pad rule or an invented mapping."""
    if document["generalPaddingAuthority"] != "unresolved":
        raise PaddingError("pad")
    if document["generalEosAsPadAdopted"] is not False or document["inventedMapping"] is not False:
        raise PaddingError("pad")
    if document["paddingSide"] != "unresolved":
        raise PaddingError("pad")


def assemble_batch_one_padding_policy() -> dict[str, Any]:
    """Return the unsigned batch-size-1 padding record."""
    tokens = assemble_special_token_authority()
    if tokens["eosTokenId"] != 128012 or tokens["eosClassification"] != "sources-agree":
        raise PaddingError("eos")
    if tokens["bosClassification"] != "unresolved" or tokens["templateEmitsBosToken"] is not False:
        raise PaddingError("bos")
    if tokens["padClassification"] != "unresolved" or tokens["inventedMapping"] is not False:
        raise PaddingError("pad")
    if tokens["batchSizeOneRequiresPadding"] is not False:
        raise PaddingError("padding")
    if (
        tokens["tokenLevelEquivalenceClaimed"] is not False
        or tokens["tokenizerJsonDownloaded"] is not False
    ):
        raise PaddingError("tokenizer")
    if tokens["addedToken128004"] != "<|finetune_right_pad_id|>":
        raise PaddingError("pad")
    if tokens["tokenizerPadToken"] != "<|im_end|>" or tokens["eosToken"] != "<|im_end|>":
        raise PaddingError("eos")
    mask = batch_one_mask(3)
    if mask["attentionMask"] != [1, 1, 1] or mask["padPositions"] != []:
        raise PaddingError("padding")
    document = {
        **track12c_fields(),
        "attentionMask": "all-ones",
        "batchSize": 1,
        "bosPrepend": "not-injected",
        "bosToken": "<|begin_of_text|>",
        "generalEosAsPadAdopted": False,
        "graphConfirmation": "later-no-run-inspection-and-load-proof",
        "graphInterfaceConfirmed": False,
        "inventedMapping": False,
        "padMetadataString": "<|finetune_right_pad_id|>",
        "padPositionEmitted": False,
        "planningBlockedByUnresolvedAuthority": False,
        "sequenceCount": 1,
        "sufficientForBatchSizeOnePlanning": True,
        "tokenLevelProof": False,
        "tokenizerPadString": "<|im_end|>",
        "unresolvedResiduals": list(_RESIDUALS),
        "unresolvedResidualsBlockPlanning": False,
    }
    reject_general_padding(document)
    return document


def build_batch_one_padding_policy() -> dict[str, Any]:
    """Seal the padding record."""
    document = assemble_batch_one_padding_policy()
    require_batch_one_padding_policy(document, sealed=False)
    return seal_track12c(document, SCHEMA_NAME)


def load_batch_one_padding_policy(root: Path | None = None) -> dict[str, Any]:
    """Load the committed padding policy and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_batch_one_padding_policy():
        raise MeasurementError("record-drift")
    return loaded


def require_batch_one_padding_policy(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a written pad id, an injected BOS, or a token-level proof claim."""
    reject_general_padding(document)
    if document["batchSize"] != 1 or document["sequenceCount"] != 1:
        raise PaddingError("padding")
    if document["attentionMask"] != "all-ones" or document["padPositionEmitted"] is not False:
        raise PaddingError("padding")
    if document["sufficientForBatchSizeOnePlanning"] is not True:
        raise PaddingError("padding")
    if document["graphInterfaceConfirmed"] is not False or document["tokenLevelProof"] is not False:
        raise PaddingError("tokenizer")
    if document["bosPrepend"] != "not-injected" or document["bosToken"] != "<|begin_of_text|>":
        raise PaddingError("bos")
    if document["planningBlockedByUnresolvedAuthority"] is not False:
        raise PaddingError("pad")
    if document["unresolvedResiduals"] != list(_RESIDUALS):
        raise PaddingError("pad")
    if document["unresolvedResidualsBlockPlanning"] is not False:
        raise PaddingError("pad")
    if document["padMetadataString"] != "<|finetune_right_pad_id|>":
        raise PaddingError("pad")
    if document["tokenizerPadString"] != "<|im_end|>":
        raise PaddingError("pad")
    if sealed:
        seal_track12c({key: value for key, value in document.items() if key != DIGEST}, SCHEMA_NAME)
