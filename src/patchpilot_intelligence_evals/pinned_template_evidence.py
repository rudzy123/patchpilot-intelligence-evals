"""Pinned SmolLM3 template bytes. This module does not transfer a payload."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import authority_fields
from patchpilot_intelligence_evals.schemas import (
    SchemaValidationError,
    error_paths,
    repo_root,
    validate,
)
from patchpilot_intelligence_evals.track12a_authority import Track12AError, reject_track12a

SCHEMA_NAME = "pinned-template-evidence"
_RECORD = Path("candidates/discovery/pinned-template-evidence.json")
EMBEDDED_PATH = Path("candidates/discovery/pinned-embedded-chat-template.jinja")
STANDALONE_PATH = Path("candidates/discovery/pinned-standalone-chat-template.jinja")
EMBEDDED_JSON_PATH = Path("candidates/discovery/pinned-embedded-chat-template.json")
EMBEDDED_SHA256 = "253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184"
STANDALONE_SHA256 = "6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec"
TOKENIZER_CONFIG_SHA256 = "0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6"
CONFIG_SHA256 = "785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745"
GENERATION_CONFIG_SHA256 = "3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01"
SPECIAL_TOKENS_MAP_SHA256 = "12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515"
README_SHA256 = "1dc73e723e91d80e72a6c6f40038df57ec38eeede26bfe697adda2e5f265f95b"
REVISION = "583cadea149c60c0a737786f61ace5775e165d99"
DIGEST = "identityDigest"
_SOURCE = f"https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/resolve/{REVISION}"


class Track12BError(ValueError):
    """A Track 12B record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def common_fields() -> dict[str, Any]:
    """Frozen authority plus the exact q4 identity for this session."""
    fields = authority_fields()
    fields.update(
        {
            "acquisitionPlanCreated": False,
            "artifactFormat": "onnx",
            "cacheRootCreated": False,
            "embeddedTemplateSha256": EMBEDDED_SHA256,
            "empiricalScreenPassed": False,
            "externalDataPath": "onnx/model_q4.onnx_data",
            "graphLoaded": False,
            "graphPath": "onnx/model_q4.onnx",
            "modelSessionCreated": False,
            "normalizationPerformed": False,
            "payloadBytesSaved": 0,
            "payloadTransferAuthorized": False,
            "pinnedRuntimeVersionVerified": False,
            "precision": "q4",
            "publisher": "HuggingFaceTB",
            "quarantineRootCreated": False,
            "repository": "HuggingFaceTB/SmolLM3-3B-ONNX",
            "repositoryCloned": False,
            "resultRootCreated": False,
            "retrievalDate": "2026-12-04",
            "revision": REVISION,
            "runInvoked": False,
            "schemaVersion": "1.0.0",
            "selected": False,
            "sessionId": "intelligence-track-12b",
            "standaloneTemplateSha256": STANDALONE_SHA256,
            "tokenizerPayloadDownloaded": False,
            "verifiedRootCreated": False,
        }
    )
    return fields


def seal_track12b(document: dict[str, Any], schema_name: str) -> dict[str, Any]:
    """Add identityDigest, reject sensitive text, and validate the closed schema."""
    body = {key: value for key, value in document.items() if key != DIGEST}
    digest = sha256_text(canonical_dumps(body))
    body[DIGEST] = digest
    sealed = {key: body[key] for key in sorted(body)}
    try:
        reject_track12a(sealed)
    except Track12AError as exc:
        raise Track12BError(exc.code) from exc
    if error_paths(schema_name, sealed):
        raise Track12BError("schema")
    try:
        validate(schema_name, sealed)
    except SchemaValidationError as exc:
        raise Track12BError("schema") from exc
    if sealed[DIGEST] != sha256_text(
        canonical_dumps({k: v for k, v in sealed.items() if k != DIGEST})
    ):
        raise Track12BError("digest")
    return sealed


def read_exact(path: Path) -> bytes:
    """Read bytes without newline translation."""
    return path.read_bytes()


def load_templates(root: Path | None = None) -> tuple[bytes, bytes]:
    """Return decoded embedded bytes and raw standalone bytes."""
    base = repo_root() if root is None else root
    embedded = read_exact(base / EMBEDDED_PATH)
    standalone = read_exact(base / STANDALONE_PATH)
    decoded = json.loads((base / EMBEDDED_JSON_PATH).read_text(encoding="utf-8"))
    if not isinstance(decoded, dict) or set(decoded) != {"chat_template"}:
        raise Track12BError("json-decoding")
    text = decoded["chat_template"]
    if not isinstance(text, str) or text.encode("utf-8") != embedded:
        raise Track12BError("json-decoding")
    if sha256_text(embedded.decode("utf-8")) != EMBEDDED_SHA256:
        raise Track12BError("embedded-digest")
    if sha256_text(standalone.decode("utf-8")) != STANDALONE_SHA256:
        raise Track12BError("standalone-digest")
    if len(embedded) != 5_573 or len(standalone) != 5_575:
        raise Track12BError("template-bytes")
    return embedded, standalone


def _source(name: str) -> str:
    return f"{_SOURCE}/{name}"


def assemble_pinned_template_evidence() -> dict[str, Any]:
    """Return the unsigned pinned-template evidence record."""
    base = repo_root()
    embedded, standalone = load_templates(base)
    embedded_json = read_exact(base / EMBEDDED_JSON_PATH)
    files: tuple[tuple[str, int, str, bool], ...] = (
        ("README.md", 13_285, README_SHA256, False),
        ("chat_template.jinja", len(standalone), STANDALONE_SHA256, True),
        ("config.json", 2_056, CONFIG_SHA256, False),
        ("generation_config.json", 182, GENERATION_CONFIG_SHA256, False),
        ("special_tokens_map.json", 289, SPECIAL_TOKENS_MAP_SHA256, False),
        ("tokenizer_config.json", 56_919, TOKENIZER_CONFIG_SHA256, False),
    )
    retrieved = [
        {
            "bytes": size,
            "committed": committed,
            "path": name,
            "sha256": digest,
            "source": _source(name),
        }
        for name, size, digest, committed in files
    ]
    total = sum(size for _name, size, _digest, _committed in files)
    return {
        **common_fields(),
        "embeddedJsonSha256": sha256_text(embedded_json.decode("utf-8")),
        "embeddedTemplateBytes": len(embedded),
        "gatedTermsAccepted": False,
        "graphDownloaded": False,
        "modelPayloadDownloaded": False,
        "perFileCeilingBytes": 1_048_576,
        "repositoryCloned": False,
        "retrievedFiles": retrieved,
        "sessionRetrievalBytes": total,
        "standaloneTemplateBytes": len(standalone),
        "totalCeilingBytes": 8_388_608,
        "withinMetadataCeilings": total <= 8_388_608
        and all(size <= 1_048_576 for _name, size, _digest, _committed in files),
    }


def build_pinned_template_evidence() -> dict[str, Any]:
    """Seal the pinned-template evidence record."""
    document = assemble_pinned_template_evidence()
    require_pinned_template_evidence(document, sealed=False)
    return seal_track12b(document, SCHEMA_NAME)


def load_pinned_template_evidence(root: Path | None = None) -> dict[str, Any]:
    """Load the committed evidence record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_pinned_template_evidence():
        raise MeasurementError("record-drift")
    return loaded


def require_pinned_template_evidence(document: dict[str, Any], *, sealed: bool = True) -> None:
    """Refuse a normalized template, a payload, or a ceiling breach."""
    if (
        document["normalizationPerformed"] is not False
        or document["withinMetadataCeilings"] is not True
    ):
        raise Track12BError("template")
    if document["payloadBytesSaved"] != 0 or document["tokenizerPayloadDownloaded"] is not False:
        raise Track12BError("payload")
    if document["graphDownloaded"] is not False or document["modelPayloadDownloaded"] is not False:
        raise Track12BError("payload")
    if document["embeddedTemplateBytes"] + 2 != document["standaloneTemplateBytes"]:
        raise Track12BError("template-bytes")
    if (
        document["sessionId"] != "intelligence-track-12b"
        or document["acquisitionAuthorized"] is not False
    ):
        raise Track12BError("authority")
    if sealed:
        seal_track12b(
            {key: value for key, value in document.items() if key != DIGEST},
            SCHEMA_NAME,
        )
