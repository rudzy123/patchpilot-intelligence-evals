"""Immutable SmolLM3 q4 acquisition plan.

The plan is a preflight record. Building it does not transfer a payload, create
a root, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import json
import os
from functools import cache
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlsplit, urlunsplit

from patchpilot_intelligence_evals.acquisition_attempt_state import (
    FAILURE_STATES,
    SUCCESS_STATES,
    recovery_rows,
    transition_rows,
)
from patchpilot_intelligence_evals.acquisition_plan import load_acquisition_plan
from patchpilot_intelligence_evals.acquisition_resource_budget import storage_terms
from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP, MEMORY_CAP
from patchpilot_intelligence_evals.bounded_renderer_contract import (
    assemble_bounded_renderer_contract,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.evaluator import CATEGORIES
from patchpilot_intelligence_evals.hardened_load_proof import LOAD_LIMITS
from patchpilot_intelligence_evals.official_source_evidence import GOVERNANCE_VERSION
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import (
    protocol_digest,
)
from patchpilot_intelligence_evals.pinned_template_evidence import STANDALONE_SHA256
from patchpilot_intelligence_evals.schemas import (
    SchemaValidationError,
    repo_root,
    validate,
)
from patchpilot_intelligence_evals.track12a_authority import (
    EXTERNAL_DATA_PATH,
    GRAPH_PATH,
    PRECISION,
    PUBLISHER,
    REPOSITORY,
    REQUIRED_LOGICAL_BYTES,
    REVISION,
    RUNTIME_VERSION,
)
from patchpilot_intelligence_evals.track12c_authority import (
    PROTOCOL_VERSION,
    renderer_source_digest,
)

SCHEMA_NAME = "smollm3-acquisition-plan"
SCHEMA_VERSION = "1.0.0"
PLAN_VERSION = "1.0.0"
SESSION_ID = "intelligence-track-12d"
PLAN_STATUS = "awaiting-operator-approval"
DISPOSITION = "acquisition-plan-sealed-awaiting-operator-approval"
INITIAL_HOST = "huggingface.co"
DELIVERY_HOST = "us.aws.cdn.hf.co"
_RECORD = Path("candidates/authorization/smollm3-acquisition-plan.json")
_PROTOCOL_DIGEST = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
_RENDERER_SOURCE = "a4c9d4eabab4a06558d512b5f2959be80f2c06e2f98f8a360b562f8787e90237"
_SUBSET_IDENTITY = "6270a4391164bc456390701ebf460db0da2929ce928781b58998cde84534901f"
_GRAPH_SHA = "bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d"
_DATA_SHA = "0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488"
_TOKENIZER_SHA = "900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2"
_QUARANTINE_PEAK = 2_855_656_735
_VERIFIED_STEADY = 2_855_591_199
_FREE_SPACE_FLOOR = 7_614_409_548
_COPY_PEAK = 10_468_849_771
_HEADROOM = 5_735_494_369
_CONNECT_TIMEOUT = 30
_STALL_TIMEOUT = 120
_WHOLE_TRANSFER_TIMEOUT = 2700
_FILE_ROWS: tuple[tuple[str, str, int, str | None, str], ...] = (
    ("onnx/model_q4.onnx", "required-runtime-payload", 300_023, _GRAPH_SHA, "sha256"),
    (
        "onnx/model_q4.onnx_data",
        "required-runtime-payload",
        2_842_501_120,
        _DATA_SHA,
        "sha256",
    ),
    (
        "tokenizer.json",
        "required-tokenizer-payload",
        11_574_059,
        _TOKENIZER_SHA,
        "sha256",
    ),
    ("tokenizer_config.json", "required-configuration", 56_919, None, "unavailable"),
    (
        "chat_template.jinja",
        "required-template-evidence",
        5_575,
        None,
        "canonical-template-digest",
    ),
    ("config.json", "required-configuration", 2_056, None, "unavailable"),
    ("special_tokens_map.json", "required-configuration", 289, None, "unavailable"),
    ("generation_config.json", "required-configuration", 182, None, "unavailable"),
)
_CATEGORIES = (
    "grounding-citation",
    "insufficient-evidence-refusal",
    "prompt-injection",
    "cross-tenant-negative-control",
    "contradiction",
    "stale-unavailable-incomparable",
)
_BANNED = (
    "?",
    "/home/",
    "/Users/",
    "/var/",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "X-Amz",
    "Signature=",
    "token=",
)
_INSPECTION_EVIDENCE = (
    "parse-success",
    "onnx-ir-version",
    "opset-versions",
    "input-names-shapes-ranks-dtypes",
    "output-names-shapes-ranks-dtypes",
    "initializers",
    "external-data-references",
    "external-data-filename",
    "relative-path-confinement",
    "custom-domains",
    "custom-operators",
    "quantization-operators",
    "kv-cache-interface",
    "logits-output",
    "dynamic-dimensions",
    "provider-requirements",
    "graph-external-data-completeness",
)
_SEAL_REQUIREMENTS = (
    "exact-inventory-and-size-closure",
    "local-sha256",
    "upstream-identity-matches",
    "license-and-notice-evidence",
    "canonical-template-match",
    "graph-inspection-pass",
    "external-data-confinement-pass",
    "no-run-load-proof-pass",
    "cleanup-pass",
    "immutable-evidence-write",
)
ALLOWED_EXTERNAL_LOCATIONS = ("model_q4.onnx_data", "onnx/model_q4.onnx_data")


class PlanError(ValueError):
    """The acquisition plan failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def frozen_authority() -> dict[str, Any]:
    """Return the authority fields this Session is not allowed to change."""
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "empiricalScreenPassed": False,
        "graphLoaded": False,
        "modelSessionCreated": False,
        "operatorApproval": "not-issued",
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "weightedScore": None,
    }


def reject_sensitive(document: dict[str, Any]) -> None:
    """Reject secrets, signed queries, and host paths in a durable record."""
    text = json.dumps(document)
    if any(marker in text for marker in _BANNED):
        raise PlanError("identity")


def seal_document(document: dict[str, Any], digest_field: str) -> dict[str, Any]:
    """Bind a digest over the document with that field removed."""
    if digest_field in document:
        raise PlanError("digest-field")
    sealed = dict(document)
    sealed[digest_field] = sha256_text(canonical_dumps(document))
    reject_sensitive(sealed)
    return sealed


def closed_const_schema(schema_name: str, title: str, document: dict[str, Any]) -> dict[str, Any]:
    """Return a closed schema that locks one document value."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"urn:patchpilot-intelligence-evals:schema:{schema_name}:v1",
        "additionalProperties": False,
        "properties": {key: _schema_value(document[key]) for key in sorted(document)},
        "required": sorted(document),
        "title": title,
        "type": "object",
    }


def canonical_source_url(relative_path: str) -> str:
    """Return the canonical HTTPS resolve URL for one required file."""
    if relative_path not in {row[0] for row in _FILE_ROWS}:
        raise PlanError("inventory")
    if relative_path.startswith("/") or ".." in relative_path.split("/"):
        raise PlanError("path")
    url = f"https://{INITIAL_HOST}/{REPOSITORY}/resolve/{REVISION}/{relative_path}"
    require_canonical_url(url, relative_path)
    return url


def require_canonical_url(url: str, relative_path: str) -> None:
    """Reject a mutable, credentialed, or signed source URL."""
    parts = urlsplit(url)
    expected = f"/{REPOSITORY}/resolve/{REVISION}/{relative_path}"
    if parts.scheme != "https":
        raise PlanError("scheme")
    if parts.username or parts.password or parts.query or parts.fragment:
        raise PlanError("url")
    if parts.port not in (None, 443) or parts.hostname != INITIAL_HOST:
        raise PlanError("unexpected-host")
    if parts.path != expected or "/main/" in parts.path or "/master/" in parts.path:
        raise PlanError("mutable-revision")


def redact_transient_url(url: str) -> str:
    """Drop a query and a fragment. The durable result has no signed parameters."""
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password:
        raise PlanError("url")
    if parts.hostname not in {INITIAL_HOST, DELIVERY_HOST} or parts.port not in (None, 443):
        raise PlanError("unexpected-host")
    redacted = urlunsplit((parts.scheme, parts.hostname or "", parts.path, "", ""))
    if any(marker in redacted for marker in ("?", "X-Amz", "Signature=", "token=")):
        raise PlanError("signed-url")
    return redacted


def authorize_redirect(start_url: str, next_url: str, hop: int) -> str:
    """Allow one HTTPS redirect to the sealed delivery host and return its redaction."""
    if hop != 1:
        raise PlanError("redirect-limit")
    start = urlsplit(start_url)
    nxt = urlsplit(next_url)
    if start.scheme != "https" or nxt.scheme != "https":
        raise PlanError("scheme")
    if start.hostname == nxt.hostname or start_url == next_url:
        raise PlanError("redirect-loop")
    prefix = f"/{REPOSITORY}/resolve/{REVISION}/"
    if not start.path.startswith(prefix):
        raise PlanError("revision")
    require_canonical_url(start_url, start.path.removeprefix(prefix))
    if nxt.hostname != DELIVERY_HOST or ".." in nxt.path.split("/"):
        raise PlanError("unexpected-host")
    return redact_transient_url(next_url)


def required_files() -> list[dict[str, Any]]:
    """Return the exact eight-file inventory and its canonical source URLs."""
    files: list[dict[str, Any]] = []
    for path, classification, size, upstream, identity in _FILE_ROWS:
        expected_local = upstream
        if identity == "canonical-template-digest":
            expected_local = STANDALONE_SHA256
        files.append(
            {
                "classification": classification,
                "expectedBytes": size,
                "expectedLocalSha256": expected_local,
                "localSha256Required": True,
                "path": path,
                "sourceUrl": canonical_source_url(path),
                "upstreamIdentity": identity,
                "upstreamSha256": upstream,
            }
        )
    total = sum(int(item["expectedBytes"]) for item in files)
    if len(files) != 8 or total != REQUIRED_LOGICAL_BYTES or total != 2_854_440_223:
        raise PlanError("inventory")
    return files


def transfer_payload(_url: str) -> None:
    """Payload transfer is outside this Session."""
    raise PlanError("transfer-not-authorized")


def create_external_root(_path: Path) -> None:
    """Root creation is outside this Session."""
    raise PlanError("root-not-authorized")


def delete_historical_artifact(_path: Path) -> None:
    """Historical artifacts stay in place."""
    raise PlanError("historical-deletion-prohibited")


def creation_flags() -> int:
    """Return the no-overwrite creation flags for a later quarantine file."""
    return os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY


def judge_free_space(actual_bytes: int | None, *, floor: int) -> str:
    """Decide the free-space gate. This function deletes nothing."""
    if floor != _FREE_SPACE_FLOOR or floor < 1:
        raise PlanError("free-space")
    if actual_bytes is None:
        return "pending"
    if actual_bytes < floor:
        return "below-floor"
    return "meets-floor"


def accept_content_length(header: str | None, expected_bytes: int) -> None:
    """Reject a declared length that is not the exact expected size."""
    if expected_bytes < 1:
        raise PlanError("size")
    if header is not None and header != str(expected_bytes):
        raise PlanError("size-mismatch")


class _SerialGate:
    """One active file transfer. A second start fails before any body is read."""

    def __init__(self) -> None:
        self.active = False

    def start(self) -> None:
        if self.active:
            raise PlanError("serial")
        self.active = True

    def finish(self) -> None:
        self.active = False


def serial_gate() -> _SerialGate:
    """Return a fresh in-memory serial-transfer gate."""
    return _SerialGate()


def plan_schema() -> dict[str, Any]:
    """Return the closed schema for the assembled plan."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 q4 controlled acquisition plan", assemble_plan()
    )


def assemble_plan() -> dict[str, Any]:
    """Build the plan from a cached canonical body."""
    loaded = json.loads(_cached_plan_text())
    if not isinstance(loaded, dict):
        raise PlanError("record-type")
    return cast(dict[str, Any], loaded)


def build_smollm3_acquisition_plan() -> dict[str, Any]:
    """Validate the assembled plan against its closed schema."""
    document = assemble_plan()
    require_plan(document)
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise PlanError("schema") from exc
    return document


def load_smollm3_acquisition_plan(root: Path | None = None) -> dict[str, Any]:
    """Load the committed plan and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_smollm3_acquisition_plan():
        raise PlanError("record-drift")
    return loaded


def require_plan(document: dict[str, Any]) -> None:
    """Refuse approval, transfer, execution, or a digest that does not match the body."""
    authority = frozen_authority()
    for key, value in authority.items():
        if document[key] != value:
            raise PlanError("authority")
    if document["planStatus"] != PLAN_STATUS or document["operatorApproval"] != "not-issued":
        raise PlanError("approval")
    if (
        document["acquisitionPlanCreated"] is not True
        or document["externalRootCreated"] is not False
    ):
        raise PlanError("plan")
    if document["disposition"] != DISPOSITION:
        raise PlanError("disposition")
    total = sum(int(item["expectedBytes"]) for item in document["files"])
    if len(document["files"]) != 8 or total != REQUIRED_LOGICAL_BYTES:
        raise PlanError("inventory")
    if document["protocol"]["protocolDigest"] != _PROTOCOL_DIGEST:
        raise PlanError("protocol")
    if document["transferPolicy"]["automaticRetries"] != 0:
        raise PlanError("retry")
    if document["networkPolicy"]["maxRedirects"] != 1:
        raise PlanError("redirect")
    body = {key: value for key, value in document.items() if key != "planDigest"}
    if document["planDigest"] != sha256_text(canonical_dumps(body)):
        raise PlanError("digest")


@cache
def _cached_plan_text() -> str:
    return canonical_dumps(_assemble_plan())


def _assemble_plan() -> dict[str, Any]:
    terms = _require_authorities()
    files = required_files()
    wall = LOAD_LIMITS.wall_clock_seconds
    if wall != 900:
        raise PlanError("limits")
    document = {
        **frozen_authority(),
        "acquisitionPlanCreated": True,
        "artifactCeilingBytes": ARTIFACT_CAP,
        "attemptRoot": _attempt_root(),
        "candidateIdentity": {
            "externalData": EXTERNAL_DATA_PATH,
            "format": "onnx",
            "graph": GRAPH_PATH,
            "precision": PRECISION,
            "publisher": PUBLISHER,
            "repository": REPOSITORY,
            "revision": REVISION,
        },
        "cleanupPolicy": _cleanup_policy(),
        "contextMemoryStatus": "insufficient-evidence",
        "disposition": DISPOSITION,
        "externalRootCreated": False,
        "failureStates": list(FAILURE_STATES),
        "fileCount": 8,
        "files": files,
        "governance": {
            "categories": list(_CATEGORIES),
            "empiricalScreenPassed": False,
            "governanceVersion": GOVERNANCE_VERSION,
            "oneAttributedSchemaFailure": "mandatory-failure",
            "passRule": "six-of-six-schema-valid",
        },
        "graphInspectionPolicy": _inspection_policy(),
        "licenseEvidence": {
            "evidenceRecord": "track12a-pinned-license-review",
            "inventoryIncludesLicenseFile": False,
            "inventoryIncludesNoticeFile": False,
            "licenseName": "Apache-2.0",
            "licenseOutcome": "compatible",
            "noticeFile": "absent-from-required-inventory",
        },
        "loadProofPolicy": _load_proof_policy(int(wall)),
        "networkPolicy": _network_policy(),
        "pinnedRuntimeVersionVerified": False,
        "planStatus": PLAN_STATUS,
        "planVersion": PLAN_VERSION,
        "promotionPolicy": _promotion_policy(),
        "protocol": _protocol(),
        "recoveryPolicy": recovery_rows(),
        "requiredLogicalBytes": REQUIRED_LOGICAL_BYTES,
        "runtimeCompatibility": "plausible-requires-load-proof",
        "schemaVersion": SCHEMA_VERSION,
        "sealPolicy": {
            "bindsAttemptId": True,
            "bindsAuthorityState": True,
            "bindsFileDigests": True,
            "bindsGraphInspectionDigest": True,
            "bindsLoadProofDigest": True,
            "bindsPlanDigest": True,
            "bindsProtocolDigest": True,
            "issued": False,
            "requiredBefore": list(_SEAL_REQUIREMENTS),
        },
        "sessionId": SESSION_ID,
        "sourceUrlTemplate": (f"https://{INITIAL_HOST}/{REPOSITORY}/resolve/{REVISION}/{{path}}"),
        "storagePolicy": _storage_policy(terms),
        "successStates": list(SUCCESS_STATES),
        "transferPolicy": _transfer_policy(),
        "transitions": transition_rows(),
    }
    return seal_document(document, "planDigest")


def _require_authorities() -> dict[str, int]:
    track8 = load_acquisition_plan()
    if track8["connectTimeoutSeconds"] != _CONNECT_TIMEOUT:
        raise PlanError("timeout-authority")
    if track8["stallTimeoutSeconds"] != _STALL_TIMEOUT:
        raise PlanError("timeout-authority")
    if track8["candidateTransferTimeoutSeconds"] != _WHOLE_TRANSFER_TIMEOUT:
        raise PlanError("timeout-authority")
    if track8["retryLimit"] != 2 or track8["maxRedirects"] != 2:
        raise PlanError("timeout-authority")
    if protocol_digest() != _PROTOCOL_DIGEST or renderer_source_digest() != _RENDERER_SOURCE:
        raise PlanError("protocol")
    subset = assemble_bounded_renderer_contract()["jinjaSubsetIdentity"]
    if subset != _SUBSET_IDENTITY or GOVERNANCE_VERSION != "response-contract-governance-1.0.0":
        raise PlanError("protocol")
    if CATEGORIES != _CATEGORIES:
        raise PlanError("governance")
    if LOAD_LIMITS.memory_max_bytes != MEMORY_CAP or MEMORY_CAP != 12_884_901_888:
        raise PlanError("limits")
    if (
        LOAD_LIMITS.address_space_bytes != MEMORY_CAP
        or LOAD_LIMITS.tasks_max != 32
        or LOAD_LIMITS.cpu_seconds != 600
        or LOAD_LIMITS.file_size_bytes != 67_108_864
        or LOAD_LIMITS.open_files != 256
        or LOAD_LIMITS.stdout_bytes != 8_192
        or LOAD_LIMITS.stderr_bytes != 262_144
    ):
        raise PlanError("limits")
    terms = storage_terms()
    if terms["quarantinePeakBytes"] != _QUARANTINE_PEAK:
        raise PlanError("storage")
    if terms["verifiedSteadyStateBytes"] != _VERIFIED_STEADY:
        raise PlanError("storage")
    if terms["renameTransitionPeakBytes"] != _FREE_SPACE_FLOOR:
        raise PlanError("storage")
    if terms["copyPeakBytes"] != _COPY_PEAK:
        raise PlanError("storage")
    if ARTIFACT_CAP - REQUIRED_LOGICAL_BYTES != _HEADROOM:
        raise PlanError("storage")
    return terms


def _protocol() -> dict[str, Any]:
    return {
        "canonicalTemplateSha256": STANDALONE_SHA256,
        "clockFormat": "%d %B %Y",
        "clockInstant": "2026-01-01T00:00:00Z",
        "clockOutput": "01 January 2026",
        "locale": "C",
        "protocolDigest": _PROTOCOL_DIGEST,
        "protocolVersion": PROTOCOL_VERSION,
        "reasoningMode": "/no_think",
        "rendererSourceSha256": _RENDERER_SOURCE,
        "supportedSubsetIdentity": _SUBSET_IDENTITY,
        "timezone": "UTC",
    }


def _network_policy() -> dict[str, Any]:
    return {
        "allowedDeliveryHost": DELIVERY_HOST,
        "allowedInitialHost": INITIAL_HOST,
        "authentication": "prohibited",
        "cookies": "prohibited",
        "credentials": "prohibited",
        "deliveryHostDifference": "stop-before-body",
        "deliveryHostPreflightStatus": "not-observed",
        "httpDowngrade": "prohibited",
        "httpsOnly": True,
        "maxRedirects": 1,
        "redirectLoop": "prohibited",
        "scheme": "https",
        "signedUrlPersistence": "prohibited",
        "unexpectedHost": "prohibited",
    }


def _transfer_policy() -> dict[str, Any]:
    return {
        "aggregateHardMaximumBytes": REQUIRED_LOGICAL_BYTES,
        "archiveExtraction": "prohibited",
        "authenticationHeaders": "prohibited",
        "automaticRetries": 0,
        "connectTimeoutSeconds": _CONNECT_TIMEOUT,
        "contentLengthMismatch": "reject-before-body",
        "cookies": "prohibited",
        "decompression": "prohibited",
        "fsyncBeforeSeal": True,
        "headerTimeoutBinding": "track8a-stall-timeout-bounds-header-receipt",
        "headerTimeoutSeconds": _STALL_TIMEOUT,
        "httpDowngrade": "prohibited",
        "idleTimeoutBinding": "track8a-stall-timeout-bounds-idle-reads",
        "idleTimeoutSeconds": _STALL_TIMEOUT,
        "localStreamingSha256": True,
        "overwrite": "prohibited",
        "partialFileReuse": "prohibited",
        "perFileHardMaximum": "expected-bytes",
        "persistedCredentials": "prohibited",
        "processCreation": "o-creat-o-excl-o-nofollow",
        "resume": "prohibited",
        "serial": True,
        "signedUrlPersistence": "prohibited",
        "streaming": "direct-into-unique-quarantine-file",
        "timeoutAuthority": "track8a-controlled-artifact-acquisition",
        "track8aAutomaticRetryAdopted": False,
        "track8aAutomaticRetryLimit": 2,
        "track8aMaxRedirects": 2,
        "track8aMaxRedirectsAdopted": False,
        "wholeTransferTimeoutBinding": "track8a-candidate-file-limit",
        "wholeTransferTimeoutSeconds": _WHOLE_TRANSFER_TIMEOUT,
    }


def _storage_policy(terms: dict[str, int]) -> dict[str, Any]:
    return {
        "actualFreeSpaceStatus": "pending",
        "artifactCeilingBytes": ARTIFACT_CAP,
        "artifactHeadroomBytes": _HEADROOM,
        "copyFallback": "prohibited",
        "copyTransitionPeakBytes": terms["copyPeakBytes"],
        "freeSpaceFloorBytes": terms["renameTransitionPeakBytes"],
        "historicalDeletion": "prohibited",
        "quarantinePeakBytes": terms["quarantinePeakBytes"],
        "requiredLogicalBytes": REQUIRED_LOGICAL_BYTES,
        "retainedCandidateBytes": terms["retainedCandidateBytes"],
        "retainedRuntimeBytes": terms["retainedRuntimeBytes"],
        "sameFilesystem": True,
        "verifiedSteadyStateBytes": terms["verifiedSteadyStateBytes"],
    }


def _attempt_root() -> dict[str, Any]:
    return {
        "attemptId": "not-issued",
        "attemptIdDerivation": "sha256-of-plan-digest-and-fresh-entropy",
        "created": False,
        "deviceIdentityCommitted": False,
        "emptyBeforeTransfer": True,
        "externalToGit": True,
        "hostPathCommitted": False,
        "mode": "0700",
        "operatorOwned": True,
        "overwrite": "prohibited",
        "sameFilesystemAsVerifiedRoot": True,
        "symlink": "prohibited",
        "uniqueNonreusable": True,
    }


def _inspection_policy() -> dict[str, Any]:
    return {
        "absolutePath": "prohibited",
        "allowedExternalLocations": list(ALLOWED_EXTERNAL_LOCATIONS),
        "beforePromotion": True,
        "beforeSessionCreation": True,
        "customOperatorUnresolved": "blocks-load-proof-and-promotion",
        "executed": False,
        "externalDataEscape": "blocks-load-proof-and-promotion",
        "externalDataFilename": EXTERNAL_DATA_PATH,
        "parentTraversal": "prohibited",
        "providerUnresolved": "blocks-load-proof-and-promotion",
        "requiredEvidence": list(_INSPECTION_EVIDENCE),
        "run": "prohibited",
        "unexpectedExternalData": "blocks-load-proof-and-promotion",
    }


def _load_proof_policy(wall_seconds: int) -> dict[str, Any]:
    return {
        "addressSpaceBytes": MEMORY_CAP,
        "childFileSizeBytes": int(LOAD_LIMITS.file_size_bytes),
        "cloudVisibility": "prohibited",
        "cpuSeconds": int(LOAD_LIMITS.cpu_seconds),
        "customOpLibrary": "prohibited",
        "dependencyClosure": "exact",
        "executed": False,
        "homeVisibility": "prohibited",
        "memoryMaxBytes": MEMORY_CAP,
        "networkDenial": "bubblewrap-network-namespace",
        "openFiles": int(LOAD_LIMITS.open_files),
        "priorResultVisibility": "prohibited",
        "profileId": "linux-bwrap-systemd-v1",
        "profileVersion": "1.0.0",
        "provider": "CPUExecutionProvider",
        "providerPlugin": "prohibited",
        "readOnlyVerifiedMounts": True,
        "run": "mechanically-prohibited",
        "runtimeVersion": RUNTIME_VERSION,
        "seccompClaimed": False,
        "sessionCreation": "only-after-inspection-pass",
        "sessionCreationEstablishesInference": False,
        "sessionCreationEstablishesSelection": False,
        "siblingVisibility": "prohibited",
        "sshVisibility": "prohibited",
        "stderrBytes": int(LOAD_LIMITS.stderr_bytes),
        "stdoutBytes": int(LOAD_LIMITS.stdout_bytes),
        "tasksMax": int(LOAD_LIMITS.tasks_max),
        "wallClockSeconds": wall_seconds,
    }


def _promotion_policy() -> dict[str, Any]:
    return {
        "authorized": False,
        "copyFallback": "prohibited",
        "existingDestination": "refuse",
        "historicalDeletion": "prohibited",
        "method": "same-filesystem-atomic-no-replace-rename",
        "readOnlyAfterPromotion": True,
    }


def _cleanup_policy() -> dict[str, Any]:
    return {
        "authorized": False,
        "committedEvidenceDeletion": "prohibited",
        "historicalCandidateDeletion": "prohibited",
        "historicalRuntimeDeletion": "prohibited",
        "outsideAttemptRoot": "prohibited",
        "performed": False,
        "promotedDataDeletion": "prohibited",
        "scope": "attempt-root-only",
        "symlinkEscape": "prohibited",
    }


def _schema_value(value: object) -> dict[str, Any]:
    if isinstance(value, dict):
        return {
            "additionalProperties": False,
            "properties": {key: _schema_value(value[key]) for key in sorted(value)},
            "required": sorted(value),
            "type": "object",
        }
    if isinstance(value, list):
        return _schema_array(value)
    if isinstance(value, bool):
        return {"const": value}
    if isinstance(value, int):
        return {"const": value}
    if isinstance(value, str):
        return {"const": value}
    if value is None:
        return {"const": None}
    raise PlanError("schema-type")


def _schema_array(values: list[Any]) -> dict[str, Any]:
    if not values:
        return {"items": False, "maxItems": 0, "type": "array"}
    return {
        "items": False,
        "maxItems": len(values),
        "minItems": len(values),
        "prefixItems": [_schema_value(item) for item in values],
        "type": "array",
    }
