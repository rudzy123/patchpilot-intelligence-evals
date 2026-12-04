"""Pinned q4 file inventory. Sizes and digests are upstream listings or metadata hashes.

The graph, external data, and tokenizer payload were not saved.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12a_authority import (
    INITIAL_HOST,
    REQUIRED_LOGICAL_BYTES,
    base_fields,
    seal,
)

SCHEMA_NAME = "pinned-artifact-inventory"
_RECORD = Path("candidates/discovery/pinned-artifact-inventory.json")
_REQUIRED = frozenset(
    {
        "required-configuration",
        "required-runtime-payload",
        "required-template",
        "required-tokenizer-payload",
    }
)
_SOURCE = (
    "https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/commit/"
    "583cadea149c60c0a737786f61ace5775e165d99"
)
# path, class, bytes, upstream sha, observed metadata sha, reconstruction, type,
# redirect class, uncertainty, content type observed
_ROWS: tuple[tuple[str, str, int, str | None, str | None, str | None, str, str, str, bool], ...] = (
    (
        ".gitattributes",
        "not-required",
        2066,
        None,
        "900caf2a7325988129457db08856f310ad6c1f87d1db59c89f9bf7c34946b834",
        None,
        "text/plain",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
    (
        "README.md",
        "optional-documentation",
        13285,
        None,
        "1dc73e723e91d80e72a6c6f40038df57ec38eeede26bfe697adda2e5f265f95b",
        None,
        "text/markdown",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
    (
        "chat_template.jinja",
        "required-template",
        5575,
        None,
        "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec",
        None,
        "text/plain",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
    (
        "config.json",
        "required-configuration",
        2056,
        None,
        "785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745",
        None,
        "application/json",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
    (
        "generation_config.json",
        "required-configuration",
        182,
        None,
        "3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01",
        None,
        "application/json",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
    (
        "onnx/model.onnx",
        "not-required",
        225624,
        "3a9e2ba047f604bf76249f4b19ace5093b2d056b2500cfa80bf7344914de54d4",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model.onnx_data",
        "not-required",
        12333948928,
        "40c2485abc460dc8f1ebad39b073b0ab053a4b1bc6e22e1bd68d9e5e4775f51a",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_bnb4.onnx",
        "not-required",
        297501,
        "c6f710856883a205f61b69990668f0e60672d2e317c4457d1fbe483fb48a952f",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_bnb4.onnx_data",
        "not-required",
        2666733568,
        "f1eccd1f837be4c7755cd5774bdb7f1b0494e22834b98d837118e111c1f6483d",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_fp16.onnx",
        "not-required",
        227375,
        "e1ee87f938f18cf2aede785c627edb4b8b50178cdf42fcd1bd6d41d81f0b6327",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_fp16.onnx_data",
        "not-required",
        6166974464,
        "8cce72f51f65171dec94efa81daae632334e66107eec2c85c37ce3045c8a594f",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_int8.onnx",
        "not-required",
        518039,
        "793c6a6c56c13d17fdbacbac128d83cb355ea7cc701966d9b0c3d34db459f307",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_int8.onnx_data",
        "not-required",
        3109101568,
        "814f4bb4212337c5d328e2040df3bd088e2519093b5762638fd7b23367237993",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_q4.onnx",
        "required-runtime-payload",
        300023,
        "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d",
        None,
        "b08d60cf225fa47f670925502960610f283518bf4afab0cf9903e52608c2b17a",
        "application/octet-stream",
        "huggingface-delivery",
        "head-and-api-agree",
        True,
    ),
    (
        "onnx/model_q4.onnx_data",
        "required-runtime-payload",
        2842501120,
        "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488",
        None,
        "71e1f22ae5c4a7c43ad81aa5297c669e6a7b5c22fee988f7f81b87b511c0b6d2",
        "application/octet-stream",
        "huggingface-delivery",
        "head-and-api-agree",
        True,
    ),
    (
        "onnx/model_q4f16.onnx",
        "not-required",
        301534,
        "611ecc276b84aa6e01e073fbb4d9fc9aec59cd4584f3d6cf19d19d7f46d1df4c",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_q4f16.onnx_data",
        "not-required",
        2124320768,
        "de9041ea9b8a3f5ee102142dc9fb4684a111616bac4d9d9bac5f945e01a816e2",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_quantized.onnx",
        "not-required",
        519845,
        "5f414ad3f7093ab356f9ea12de1514de1c1d07771797e4cb0b1d12e35d221384",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_quantized.onnx_data",
        "not-required",
        3109101568,
        "8dc21ddf4d9e711448396405bffe2a35f05c3b5adbd8c66d582abe112e762186",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_uint8.onnx",
        "not-required",
        518496,
        "6f1b0f06dc01ba564c65ba8fe5912e9124ef52eff6274bc25218242e0160bbce",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "onnx/model_uint8.onnx_data",
        "not-required",
        3109101568,
        "8dc21ddf4d9e711448396405bffe2a35f05c3b5adbd8c66d582abe112e762186",
        None,
        None,
        "application/octet-stream",
        "not-probed",
        "api-listing-not-probed",
        False,
    ),
    (
        "special_tokens_map.json",
        "required-configuration",
        289,
        None,
        "12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515",
        None,
        "application/json",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
    (
        "tokenizer.json",
        "required-tokenizer-payload",
        11574059,
        "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2",
        None,
        None,
        "application/json",
        "not-probed",
        "api-listing-body-not-fetched",
        False,
    ),
    (
        "tokenizer_config.json",
        "required-configuration",
        56919,
        None,
        "0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6",
        None,
        "application/json",
        "official-repository-host",
        "metadata-bytes-observed",
        True,
    ),
)


def file_rows() -> list[dict[str, Any]]:
    """Return every pinned sibling, classified, sorted by path."""
    rows = [_row(item) for item in _ROWS]
    if [item["path"] for item in rows] != sorted(item["path"] for item in rows):
        raise Track12AInventoryError("order")
    return rows


def logical_bytes(rows: list[dict[str, Any]] | None = None) -> int:
    """Sum published sizes of files included in the offline q4 inventory."""
    selected = file_rows() if rows is None else rows
    return sum(int(item["publishedBytes"]) for item in selected if item["includedInLogicalBytes"])


def assemble_pinned_artifact_inventory() -> dict[str, Any]:
    """Return the unsigned inventory body."""
    rows = file_rows()
    total = logical_bytes(rows)
    if total != REQUIRED_LOGICAL_BYTES or total > ARTIFACT_CAP:
        raise Track12AInventoryError("logical-bytes")
    if len(rows) != 24:
        raise Track12AInventoryError("closure")
    return {
        **base_fields(),
        "absentPaths": ["LICENSE", "NOTICE"],
        "artifactCapBytes": ARTIFACT_CAP,
        "bytesUnderCap": ARTIFACT_CAP - total,
        "files": rows,
        "inventoryClosed": True,
        "logicalBytesWithinCeiling": True,
        "requiredLogicalBytes": total,
        "siblingCount": len(rows),
        "sourceUrl": _SOURCE,
        "xetHashPresentInApi": False,
    }


def build_pinned_artifact_inventory() -> dict[str, Any]:
    """Seal the inventory."""
    document = assemble_pinned_artifact_inventory()
    require_pinned_artifact_inventory(document, sealed=False)
    return seal(document, SCHEMA_NAME)


def load_pinned_artifact_inventory(root: Path | None = None) -> dict[str, Any]:
    """Load the committed inventory and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_pinned_artifact_inventory():
        raise MeasurementError("record-drift")
    return loaded


def require_pinned_artifact_inventory(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse an open manifest, a substituted precision, or a tokenizer download."""
    rows = document["files"]
    if not isinstance(rows, list) or len(rows) != 24 or document["inventoryClosed"] is not True:
        raise Track12AInventoryError("closure")
    if logical_bytes(rows) != document["requiredLogicalBytes"]:
        raise Track12AInventoryError("logical-bytes")
    if document["tokenizerPayloadDownloaded"] is not False or document["payloadBytesSaved"] != 0:
        raise Track12AInventoryError("payload")
    required = [item["path"] for item in rows if item["includedInLogicalBytes"]]
    expected = {
        "chat_template.jinja",
        "config.json",
        "generation_config.json",
        "onnx/model_q4.onnx",
        "onnx/model_q4.onnx_data",
        "special_tokens_map.json",
        "tokenizer.json",
        "tokenizer_config.json",
    }
    if set(required) != expected:
        raise Track12AInventoryError("required-set")
    for item in rows:
        if item["classification"] in _REQUIRED and item["localSha256Required"] is not True:
            raise Track12AInventoryError("local-digest")
        if item["path"] == "tokenizer.json" and item["publishedBytes"] <= 1_048_576:
            raise Track12AInventoryError("tokenizer-ceiling")
        if "fp16" in item["path"] or "fp32" in item["path"] or item["path"].endswith("model.onnx"):
            if item["includedInLogicalBytes"] is True:
                raise Track12AInventoryError("substitution")
    if sealed:
        seal(
            {key: value for key, value in document.items() if key != "identityDigest"}, SCHEMA_NAME
        )


class Track12AInventoryError(ValueError):
    """An inventory record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _row(
    item: tuple[str, str, int, str | None, str | None, str | None, str, str, str, bool],
) -> dict[str, Any]:
    (
        path,
        classification,
        size,
        upstream,
        observed,
        reconstruction,
        content,
        redirect,
        uncertainty,
        seen,
    ) = item
    included = classification in _REQUIRED
    return {
        "classification": classification,
        "contentType": content,
        "contentTypeObserved": seen,
        "deliveryMechanism": "git-lfs" if upstream else "plain-https",
        "deliveryReconstructionId": reconstruction,
        "deliveryReconstructionIsSha256": False,
        "includedInLogicalBytes": included,
        "initialHost": INITIAL_HOST,
        "localSha256Required": included,
        "observedMetadataSha256": observed,
        "overwritePolicy": "refuse-existing",
        "path": path,
        "publishedBytes": size,
        "redirectHostClass": redirect,
        "uncertainty": uncertainty,
        "upstreamDigestType": "sha256" if upstream else "absent",
        "upstreamSha256": upstream,
    }
