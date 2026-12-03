"""Official-source register for Track 12. Listings are upstream statements.

This module does not download weights, clone repositories, or call inference.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from patchpilot_intelligence_evals.candidate_discovery import (
    LFM_MODEL_ID,
    LFM_ONNX_REVISION,
    LFM_SOURCE_REVISION,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.finalist_onnx import ESTABLISHED_EXTERNAL
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate

SCHEMA_NAME = "official-source-evidence"
_RECORD = Path("candidates/discovery/source-register.json")
DIGEST = "identityDigest"
RETRIEVAL_DATE = "2026-12-02"
SESSION_ID = "intelligence-track-12"
GOVERNANCE_VERSION = "response-contract-governance-1.0.0"
SMOL_ONNX_REVISION = "583cadea149c60c0a737786f61ace5775e165d99"
SMOL_SOURCE_REVISION = "a07cc9a04f16550a088caea529712d1d335b0ac1"
SMOL_REPOSITORY = "HuggingFaceTB/SmolLM3-3B-ONNX"
SMOL_SOURCE_REPOSITORY = "HuggingFaceTB/SmolLM3-3B"
SMOL_PARAMETERS = 3_075_098_624
QWEN_REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
GRANITE_REVISION = "707f574c62054322f6b5b04b6d075f0a8f05e0f0"
PHI_REVISION = "cfbefacb99257ffa30c83adab238a50856ac3083"
LFM3_SOURCE_REVISION = "1da06bec6a819da10b54c67e5c90972b46d81871"
LFM3_ONNX_REVISION = "57c125dfa29f2d39157e280b1d1f7480b8736d8d"
_PRIVATE = re.compile(r"(?:/home/|/Users/|/var/|(?:\d{1,3}\.){3}\d{1,3}|ip-26-0-174-36)")
_SECRET = ("AKIA", "PRIVATE KEY", "ghp_", "hf_", "InferenceSession", "onnxruntime")
_TOKENIZER_FILES: tuple[tuple[str, int], ...] = (
    ("tokenizer.json", 11_574_059),
    ("tokenizer_config.json", 56_919),
    ("chat_template.jinja", 5_575),
    ("config.json", 2_056),
    ("special_tokens_map.json", 289),
    ("generation_config.json", 182),
)
HISTORICAL_ONNX_REPOSITORY = f"{LFM_MODEL_ID}-ONNX"
HISTORICAL_ARTIFACT_PATHS: tuple[str, ...] = ("onnx/model.onnx", *ESTABLISHED_EXTERNAL)


class SourceEvidenceError(ValueError):
    """A source record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def authority_fields() -> dict[str, Any]:
    """Frozen selection authority copied onto every Track 12 record."""
    return {
        "acquisitionAuthorized": False,
        "acquisitionStatus": "not-acquired",
        "applicability": "prospective-after-track-11a-merge",
        "authorizedUseCase": "finding-explanation-assistant",
        "calibrationStatus": "not-approved",
        "candidateDisposition": "candidate-rejection-withheld",
        "candidateRejected": False,
        "cleanupAuthorizationStatus": "not-authorized",
        "comparisonWinner": None,
        "containsAcquisitionInstructions": False,
        "containsExecutionInstructions": False,
        "conversionStatus": "not-performed",
        "currentExecutionAuthority": False,
        "effectiveRepositoryState": "not-merged",
        "executionAuthorized": False,
        "executionStatus": "not-executed",
        "furtherExecutionAuthorized": False,
        "governanceVersion": GOVERNANCE_VERSION,
        "installationAuthorized": False,
        "locallyObservedArtifactDigests": [],
        "operatorApproval": "not-issued",
        "planDigest": "not-issued",
        "productionReady": False,
        "qualifyingCandidate": False,
        "qualifyingCandidateCount": 0,
        "realModelExecuted": False,
        "resultRootState": "not-created",
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "weightedScore": None,
    }


def tokenizer_and_configuration_bytes() -> int:
    """Sum the published SmolLM3 ONNX tokenizer and configuration file sizes."""
    return sum(size for _name, size in _TOKENIZER_FILES)


def normalize_identity(
    publisher: str,
    repository: str,
    revision: str,
    precision: str,
    artifact_format: str,
) -> str:
    """Return publisher / repository / revision / precision / artifact format."""
    parts = (publisher, repository, revision, precision, artifact_format)
    if any(part == "" or " / " in part for part in parts):
        raise SourceEvidenceError("identity")
    return " / ".join(parts)


def require_public_url(url: str) -> None:
    """Accept one canonical https URL without credentials, a query, or a fragment."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise SourceEvidenceError("url")
    if parsed.query or parsed.fragment:
        raise SourceEvidenceError("url")
    if any(marker in url for marker in _SECRET):
        raise SourceEvidenceError("secret")


def reject_forbidden_text(document: dict[str, Any], error: type[Exception]) -> None:
    """Reject local paths, addresses, and secret-shaped markers."""
    text = json.dumps(document)
    if _PRIVATE.search(text) or any(marker in text for marker in _SECRET):
        raise error("identity")


def require_digest(document: dict[str, Any], error: type[Exception]) -> None:
    """Require identityDigest to be the SHA-256 of the canonical body."""
    payload = {key: value for key, value in document.items() if key != DIGEST}
    if document.get(DIGEST) != sha256_text(canonical_dumps(payload)):
        raise error("digest")


def build_official_source_evidence() -> dict[str, Any]:
    """Seal the source register. Retrieval is metadata already captured in the rows."""
    sources = [_source(item) for item in _SOURCES]
    document = {
        **authority_fields(),
        "retrievalDate": RETRIEVAL_DATE,
        "schemaVersion": "1.0.0",
        "sources": sources,
    }
    return _seal(document)


def load_official_source_evidence(root: Path | None = None) -> dict[str, Any]:
    """Load the committed register and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_official_source_evidence():
        raise MeasurementError("record-drift")
    return loaded


def validate_official_source_evidence(instance: object) -> None:
    """Validate one document against the schema file in this repository."""
    validate(SCHEMA_NAME, instance)


def _source(item: dict[str, Any]) -> dict[str, Any]:
    kind = item["locatorKind"]
    url = item.get("url")
    path = item.get("repositoryPath")
    if kind == "https":
        if not isinstance(url, str) or path is not None:
            raise SourceEvidenceError("locator")
        require_public_url(url)
    elif kind == "repository-path":
        if url is not None or not isinstance(path, str) or path.startswith(("/", "..")):
            raise SourceEvidenceError("locator")
        if ".." in path.split("/"):
            raise SourceEvidenceError("locator")
    else:
        raise SourceEvidenceError("locator")
    return {
        "claim": item["claim"],
        "conflictStatus": item["conflictStatus"],
        "excerpt": item["excerpt"],
        "limitation": item["limitation"],
        "locatorKind": kind,
        "publisher": item["publisher"],
        "repositoryPath": path,
        "retrievalDate": RETRIEVAL_DATE,
        "revision": item["revision"],
        "sourceClass": item["sourceClass"],
        "sourceId": item["sourceId"],
        "title": item["title"],
        "url": url,
    }


def _seal(document: dict[str, Any]) -> dict[str, Any]:
    payload = {key: value for key, value in document.items() if key != DIGEST}
    payload[DIGEST] = sha256_text(canonical_dumps(payload))
    sealed = {key: payload[key] for key in sorted(payload)}
    reject_forbidden_text(sealed, SourceEvidenceError)
    require_digest(sealed, SourceEvidenceError)
    try:
        validate_official_source_evidence(sealed)
    except SchemaValidationError as exc:
        raise SourceEvidenceError("schema") from exc
    return sealed


def _https(
    source_id: str,
    url: str,
    publisher: str,
    title: str,
    source_class: str,
    revision: str | None,
    claim: str,
    excerpt: str,
    conflict: str,
    limitation: str,
) -> dict[str, Any]:
    return {
        "sourceId": source_id,
        "locatorKind": "https",
        "url": url,
        "repositoryPath": None,
        "publisher": publisher,
        "title": title,
        "sourceClass": source_class,
        "revision": revision,
        "claim": claim,
        "excerpt": excerpt,
        "conflictStatus": conflict,
        "limitation": limitation,
    }


def _repo(
    source_id: str,
    path: str,
    title: str,
    claim: str,
) -> dict[str, Any]:
    return {
        "sourceId": source_id,
        "locatorKind": "repository-path",
        "url": None,
        "repositoryPath": path,
        "publisher": "patchpilot-intelligence-evals",
        "title": title,
        "sourceClass": "repository-authority",
        "revision": None,
        "claim": claim,
        "excerpt": claim,
        "conflictStatus": "none",
        "limitation": "Repository authority. It is not a new publisher listing.",
    }


_SMOL_ONNX = (
    f"https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/blob/{SMOL_ONNX_REVISION}/README.md"
)
_SMOL_CONFIG = (
    f"https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/blob/{SMOL_ONNX_REVISION}/config.json"
)
_SMOL_TREE = (
    "https://huggingface.co/api/models/HuggingFaceTB/SmolLM3-3B-ONNX/tree/"
    f"{SMOL_ONNX_REVISION}/onnx"
)
_SMOL_ROOT = (
    "https://huggingface.co/api/models/HuggingFaceTB/SmolLM3-3B-ONNX/tree/" + SMOL_ONNX_REVISION
)
_SMOL_SOURCE_API = "https://huggingface.co/api/models/HuggingFaceTB/SmolLM3-3B"
_QWEN_CARD = f"https://huggingface.co/Qwen/Qwen3-1.7B/blob/{QWEN_REVISION}/README.md"
_QWEN_CONFIG = f"https://huggingface.co/Qwen/Qwen3-1.7B/blob/{QWEN_REVISION}/config.json"
_QWEN_API = "https://huggingface.co/api/models/Qwen/Qwen3-1.7B"
_GRANITE_CARD = (
    f"https://huggingface.co/ibm-granite/granite-3.3-2b-instruct/blob/{GRANITE_REVISION}/README.md"
)
_GRANITE_API = "https://huggingface.co/api/models/ibm-granite/granite-3.3-2b-instruct"
_PHI_API = "https://huggingface.co/api/models/microsoft/Phi-4-mini-instruct"
_LFM3_LICENSE = f"https://huggingface.co/LiquidAI/LFM3-1.7B/blob/{LFM3_SOURCE_REVISION}/LICENSE"
_LFM3_API = "https://huggingface.co/api/models/LiquidAI/LFM3-1.7B"
_LFM3_ONNX_TREE = (
    "https://huggingface.co/api/models/LiquidAI/LFM3-1.7B-ONNX/tree/" + LFM3_ONNX_REVISION
)
_APACHE = "https://www.apache.org/licenses/LICENSE-2.0"

_SOURCES: tuple[dict[str, Any], ...] = (
    _https(
        "smollm3-onnx-card",
        _SMOL_ONNX,
        "HuggingFaceTB",
        "SmolLM3 ONNX model card",
        "publisher-model-card",
        SMOL_ONNX_REVISION,
        (
            "Apache-2.0 instruct model. The ONNX Runtime example names "
            "onnx/model_q4.onnx and a float32 cache. Tool-calling results "
            "are reported. Limitations say output can be inaccurate."
        ),
        "license: apache-2.0. The ONNX Runtime example downloads onnx/model_q4.onnx.",
        "none",
        (
            "The card example downloads files. That is not a load-time "
            "network requirement of a local graph."
        ),
    ),
    _https(
        "smollm3-onnx-config",
        _SMOL_CONFIG,
        "HuggingFaceTB",
        "SmolLM3 ONNX config",
        "publisher-repository",
        SMOL_ONNX_REVISION,
        (
            "36 layers, 16 query heads, 4 key-value heads, hidden size 2048, "
            "and 65536 maximum positions. The fp16 cache dtype is float16."
        ),
        "max_position_embeddings is 65536. num_hidden_layers is 36. num_key_value_heads is 4.",
        "none",
        "Default context is the config value. The card also describes 128k YaRN extrapolation.",
    ),
    _https(
        "smollm3-onnx-tree",
        _SMOL_TREE,
        "HuggingFaceTB",
        "SmolLM3 ONNX file listing",
        "officially-maintained-artifact-repository",
        SMOL_ONNX_REVISION,
        (
            "Published graph and external-data sizes. The fp32 pair exceeds "
            "the logical artifact ceiling. The q4 and fp16 pairs do not."
        ),
        (
            "model.onnx_data is 12333948928 bytes. model_q4.onnx_data is "
            "2842501120 bytes. model_fp16.onnx_data is 6166974464 bytes."
        ),
        "none",
        "Sizes are upstream listings for the pinned revision, not locally measured files.",
    ),
    _https(
        "smollm3-onnx-root",
        _SMOL_ROOT,
        "HuggingFaceTB",
        "SmolLM3 ONNX root listing",
        "officially-maintained-artifact-repository",
        SMOL_ONNX_REVISION,
        (
            "The pinned revision publishes a tokenizer, chat template, and "
            "config, and does not publish Python model modules."
        ),
        (
            "tokenizer.json is 11574059 bytes. chat_template.jinja is present. "
            "No Python model file is listed."
        ),
        "none",
        "The root listing is metadata. The tokenizer payload was not downloaded.",
    ),
    _https(
        "smollm3-source-api",
        _SMOL_SOURCE_API,
        "HuggingFaceTB",
        "SmolLM3 source model API",
        "publisher-repository",
        SMOL_SOURCE_REVISION,
        (
            "The source safetensors parameter total is 3075098624 at the "
            "returned revision. The license tag is apache-2.0."
        ),
        "safetensors total is 3075098624. sha is a07cc9a04f16550a088caea529712d1d335b0ac1.",
        "none",
        "The API URL is mutable. The claim is bound to the returned sha.",
    ),
    _https(
        "apache-2.0",
        _APACHE,
        "Apache Software Foundation",
        "Apache License 2.0",
        "publisher-license",
        None,
        (
            "Apache-2.0 permits commercial use, redistribution, and derivative "
            "works, with notice and attribution conditions."
        ),
        "Grant of Copyright License includes preparing Derivative Works.",
        "none",
        "The license text is not copied into this record.",
    ),
    _https(
        "qwen3-card",
        _QWEN_CARD,
        "Qwen",
        "Qwen3-1.7B model card",
        "publisher-model-card",
        QWEN_REVISION,
        (
            "Apache-2.0 post-trained model. The card states 32768 context "
            "tokens and shows prompted JSON plus a tool-calling chat template."
        ),
        "Context Length: 32768. The card asks for an answer JSON field.",
        "recorded",
        (
            "The card context differs from config max_position_embeddings "
            "40960. Both are at least 8192."
        ),
    ),
    _https(
        "qwen3-config",
        _QWEN_CONFIG,
        "Qwen",
        "Qwen3-1.7B config",
        "publisher-repository",
        QWEN_REVISION,
        (
            "Config max_position_embeddings is 40960, with 28 layers, 16 query "
            "heads, 8 key-value heads, and head dimension 128."
        ),
        "max_position_embeddings is 40960. num_hidden_layers is 28.",
        "recorded",
        "This config governs the source checkpoint. It does not publish an ONNX graph.",
    ),
    _https(
        "qwen3-api",
        _QWEN_API,
        "Qwen",
        "Qwen3-1.7B model API",
        "publisher-repository",
        QWEN_REVISION,
        (
            "The returned file list has safetensors and a tokenizer. It has "
            "no ONNX graph. The safetensors total is 2031739904."
        ),
        "siblings include model safetensors and tokenizer.json. No onnx file is listed.",
        "none",
        "A community ONNX repository is a lead only and does not establish an official artifact.",
    ),
    _https(
        "granite-card",
        _GRANITE_CARD,
        "IBM",
        "Granite-3.3-2B-Instruct model card",
        "publisher-model-card",
        GRANITE_REVISION,
        (
            "Apache-2.0 instruct model with a tool-call template. The card "
            "does not publish an ONNX graph."
        ),
        "License: Apache 2.0.",
        "none",
        "No publisher ONNX path was found for this revision.",
    ),
    _https(
        "granite-api",
        _GRANITE_API,
        "IBM",
        "Granite-3.3-2B-Instruct model API",
        "publisher-repository",
        GRANITE_REVISION,
        (
            "The returned file list has safetensors and no ONNX graph. The "
            "safetensors total is 2533539840. No custom Python model file is listed."
        ),
        "sha is 707f574c62054322f6b5b04b6d075f0a8f05e0f0. siblings do not include an onnx file.",
        "none",
        "The API URL is mutable. The claim is bound to the returned sha.",
    ),
    _https(
        "phi4-api",
        _PHI_API,
        "Microsoft",
        "Phi-4-mini-instruct model API",
        "publisher-repository",
        PHI_REVISION,
        (
            "MIT license. The repository publishes configuration and modeling "
            "Python modules and is tagged custom_code. The safetensors total "
            "is 3836021760."
        ),
        (
            "siblings include configuration_phi3.py and modeling_phi3.py. "
            "The custom_code tag is present."
        ),
        "none",
        "Parameter count is outside the approximate 1B to 3B priority band.",
    ),
    _https(
        "lfm3-license",
        _LFM3_LICENSE,
        "Liquid AI",
        "LFM Open License v1.0",
        "publisher-license",
        LFM3_SOURCE_REVISION,
        (
            "Commercial use is conditioned on annual revenue below 10 million "
            "USD. This is not the historical LFM2.5 repository."
        ),
        "Section 5 conditions Commercial Use on the Threshold of 10 million USD.",
        "none",
        "The license text is not copied. The revenue condition blocks a compatible outcome.",
    ),
    _https(
        "lfm3-api",
        _LFM3_API,
        "Liquid AI",
        "LFM3-1.7B model API",
        "publisher-repository",
        LFM3_SOURCE_REVISION,
        (
            "The source repository is tagged custom_code and publishes "
            "configuration and modeling Python modules. The safetensors "
            "total is 1728801536."
        ),
        "tags include custom_code. siblings include configuration_lfm3.py and modeling_lfm3.py.",
        "none",
        "This repository is not LiquidAI/LFM2.5-1.2B-Instruct.",
    ),
    _https(
        "lfm3-onnx-tree",
        _LFM3_ONNX_TREE,
        "Liquid AI",
        "LFM3-1.7B ONNX root listing",
        "officially-maintained-artifact-repository",
        LFM3_ONNX_REVISION,
        (
            "The ONNX repository publishes configuration_lfm3.py and is "
            "tagged custom_code. The license tag is other."
        ),
        "configuration_lfm3.py is present at the pinned revision.",
        "none",
        (
            "Publisher Python in the ONNX repository leaves the remote-code "
            "requirement unresolved for a pure runtime load."
        ),
    ),
    _repo(
        "historical-candidate",
        "candidates/authorization/historical-governance-applicability.json",
        "Historical governance applicability",
        (
            f"The closed candidate is {LFM_MODEL_ID} at source "
            f"{LFM_SOURCE_REVISION} and ONNX {LFM_ONNX_REVISION}."
        ),
    ),
    _repo(
        "prior-family-screen",
        "docs/architecture/candidate-pre-screen.md",
        "Candidate pre-screen",
        (
            "gemma-3, olmo-2, qwen2.5, and smollm2 stay prior checkpoints, "
            "including another size, quantization, mirror, or revision."
        ),
    ),
    _repo(
        "verified-runtime",
        "docs/provenance/runtime-evidence.md",
        "Runtime evidence",
        "The verified runtime remains ONNX Runtime v1.31.1. Track 12 does not reinstall it.",
    ),
)


def _analysis(
    candidate_id: str,
    publisher: str,
    repository: str,
    revision: str,
    precision: str,
    artifact_format: str,
    family_id: str,
    *,
    fully_analyzed: bool,
    parameter_count: int,
    context_tokens: int,
    generation_tokens: int,
    license_outcome: str,
    artifact_support: str,
    remote_code: str,
    network_at_load: str,
    hosted_only: bool,
    evidence_classes: tuple[str, ...],
    explicitly_unsupported: bool,
    conflict_status: str,
    runtime_evidence: str,
    layers: int,
    kv_heads: int,
    head_dim: int,
    kv_bytes: int,
    graph_bytes: int | None,
    external_data_bytes: int | None,
    source_ids: tuple[str, ...],
) -> dict[str, Any]:
    return {
        "artifactFormat": artifact_format,
        "artifactSupport": artifact_support,
        "baseRepository": SMOL_SOURCE_REPOSITORY if publisher == "HuggingFaceTB" else repository,
        "baseRevision": SMOL_SOURCE_REVISION if publisher == "HuggingFaceTB" else revision,
        "candidateId": candidate_id,
        "conflictStatus": conflict_status,
        "contextTokens": context_tokens,
        "evidenceClasses": evidence_classes,
        "explicitlyUnsupported": explicitly_unsupported,
        "externalDataBytes": external_data_bytes,
        "familyId": family_id,
        "fullyAnalyzed": fully_analyzed,
        "generationTokens": generation_tokens,
        "graphBytes": graph_bytes,
        "headDim": head_dim,
        "hostedOnly": hosted_only,
        "instructionTuned": True,
        "kvBytesPerElement": kv_bytes,
        "kvHeads": kv_heads,
        "layers": layers,
        "licenseOutcome": license_outcome,
        "limitationsDocumented": True,
        "networkAtLoad": network_at_load,
        "parameterCount": parameter_count,
        "precision": precision,
        "publisher": publisher,
        "remoteCode": remote_code,
        "repository": repository,
        "revision": revision,
        "runtimeEvidence": runtime_evidence,
        "sourceIds": source_ids,
        "templatePresent": True,
        "tokenizerPresent": True,
    }


ANALYSIS_ROWS: tuple[dict[str, Any], ...] = (
    _analysis(
        "smollm3-3b-onnx-q4",
        "HuggingFaceTB",
        SMOL_REPOSITORY,
        SMOL_ONNX_REVISION,
        "q4",
        "onnx",
        "smollm3",
        fully_analyzed=True,
        parameter_count=SMOL_PARAMETERS,
        context_tokens=65536,
        generation_tokens=1024,
        license_outcome="compatible",
        artifact_support="official-ready",
        remote_code="not-required",
        network_at_load="not-required",
        hosted_only=False,
        evidence_classes=("official-function-or-tool-calling-evidence",),
        explicitly_unsupported=False,
        conflict_status="none",
        runtime_evidence="documented-ort-example",
        layers=36,
        kv_heads=4,
        head_dim=128,
        kv_bytes=4,
        graph_bytes=300_023,
        external_data_bytes=2_842_501_120,
        source_ids=(
            "smollm3-onnx-card",
            "smollm3-onnx-config",
            "smollm3-onnx-tree",
            "smollm3-onnx-root",
            "smollm3-source-api",
            "apache-2.0",
            "verified-runtime",
        ),
    ),
    _analysis(
        "smollm3-3b-onnx-fp16",
        "HuggingFaceTB",
        SMOL_REPOSITORY,
        SMOL_ONNX_REVISION,
        "fp16",
        "onnx",
        "smollm3",
        fully_analyzed=True,
        parameter_count=SMOL_PARAMETERS,
        context_tokens=65536,
        generation_tokens=1024,
        license_outcome="compatible",
        artifact_support="official-ready",
        remote_code="not-required",
        network_at_load="not-required",
        hosted_only=False,
        evidence_classes=("official-function-or-tool-calling-evidence",),
        explicitly_unsupported=False,
        conflict_status="none",
        runtime_evidence="official-file",
        layers=36,
        kv_heads=4,
        head_dim=128,
        kv_bytes=2,
        graph_bytes=227_375,
        external_data_bytes=6_166_974_464,
        source_ids=(
            "smollm3-onnx-card",
            "smollm3-onnx-config",
            "smollm3-onnx-tree",
            "smollm3-onnx-root",
            "smollm3-source-api",
            "apache-2.0",
            "verified-runtime",
        ),
    ),
)
