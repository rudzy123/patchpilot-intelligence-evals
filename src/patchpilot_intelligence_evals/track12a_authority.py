"""Shared Track 12A identity, sealing, and redaction.

Validators read committed records. This module does not transfer a payload,
clone a repository, load a graph, or call Run.
"""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.official_source_evidence import authority_fields
from patchpilot_intelligence_evals.schemas import SchemaValidationError, validate

PUBLISHER = "HuggingFaceTB"
REPOSITORY = "HuggingFaceTB/SmolLM3-3B-ONNX"
REVISION = "583cadea149c60c0a737786f61ace5775e165d99"
PRECISION = "q4"
ARTIFACT_FORMAT = "onnx"
GRAPH_PATH = "onnx/model_q4.onnx"
EXTERNAL_DATA_PATH = "onnx/model_q4.onnx_data"
CANDIDATE_ID = "smollm3-3b-onnx-q4"
SESSION_ID = "intelligence-track-12a"
RETRIEVAL_DATE = "2026-12-03"
SCHEMA_VERSION = "1.0.0"
INITIAL_HOST = "huggingface.co"
DELIVERY_HOST = "us.aws.cdn.hf.co"
DELIVERY_HOST_CLASS = "huggingface-delivery"
UNCONTACTED_HOST = "cas-server.xethub.hf.co"
RUNTIME_VERSION = "v1.31.1"
EXECUTION_PROVIDER = "CPUExecutionProvider"
METADATA_BYTES_SAVED = 119_899
METADATA_BYTE_CEILING = 8_388_608
PER_FILE_METADATA_CEILING = 1_048_576
TOKENIZER_BYTES = 11_574_059
REQUIRED_LOGICAL_BYTES = 2_854_440_223
DISPOSITION = "further-official-evidence-required"
RUNTIME_CLASS = "plausible-requires-load-proof"
LICENSE_OUTCOME = "compatible"
MAINTENANCE = "publisher-maintained"
DIGEST = "identityDigest"
_BANNED = (
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "InferenceSession",
    "onnxruntime",
    "X-Amz",
    "Signature=",
    "token=",
)
_PRIVATE = ("/home/", "/Users/", "/var/")


class Track12AError(ValueError):
    """A Track 12A record failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def base_fields() -> dict[str, Any]:
    """Frozen authority plus the exact q4 identity. Track 12 session id is replaced."""
    fields = authority_fields()
    fields.update(
        {
            "artifactFormat": ARTIFACT_FORMAT,
            "empiricalScreenPassed": False,
            "externalDataPath": EXTERNAL_DATA_PATH,
            "graphLoaded": False,
            "graphPath": GRAPH_PATH,
            "metadataBytesSaved": METADATA_BYTES_SAVED,
            "modelSessionCreated": False,
            "payloadBytesSaved": 0,
            "pinnedRuntimeVersionVerified": False,
            "precision": PRECISION,
            "publisher": PUBLISHER,
            "repository": REPOSITORY,
            "repositoryCloned": False,
            "retrievalDate": RETRIEVAL_DATE,
            "revision": REVISION,
            "runInvoked": False,
            "schemaVersion": SCHEMA_VERSION,
            "selected": False,
            "sessionId": SESSION_ID,
            "tokenizerPayloadDownloaded": False,
        }
    )
    return fields


def redact_delivery_url(url: str) -> str:
    """Drop a query and a fragment. Signed parameters must not be stored."""
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password:
        raise Track12AError("url")
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def reject_track12a(document: dict[str, Any]) -> None:
    """Reject secrets, signed queries, local paths, and payload-runtime markers."""
    text = json.dumps(document)
    if "?" in text or any(marker in text for marker in _BANNED):
        raise Track12AError("identity")
    if any(marker in text for marker in _PRIVATE):
        raise Track12AError("identity")


def body_digest(document: dict[str, Any]) -> str:
    """SHA-256 of the canonical body with the digest field removed."""
    body = {key: value for key, value in document.items() if key != DIGEST}
    return sha256_text(canonical_dumps(body))


def seal(document: dict[str, Any], schema_name: str) -> dict[str, Any]:
    """Add identityDigest, reject sensitive text, and validate the closed schema."""
    body = {key: value for key, value in document.items() if key != DIGEST}
    body[DIGEST] = sha256_text(canonical_dumps(body))
    sealed = {key: body[key] for key in sorted(body)}
    reject_track12a(sealed)
    payload = {key: value for key, value in sealed.items() if key != DIGEST}
    if sealed[DIGEST] != sha256_text(canonical_dumps(payload)):
        raise Track12AError("digest")
    try:
        validate(schema_name, sealed)
    except SchemaValidationError as exc:
        raise Track12AError("schema") from exc
    return sealed
