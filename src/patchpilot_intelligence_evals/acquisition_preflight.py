"""Read-only Track 12E operator-host preflight.

The live command uses HEAD, never reads a response body, and does not create
an attempt, quarantine, verified, cache, or result root. It does not load a
graph, create a model session, or call Run.
"""

from __future__ import annotations

import http.client
import os
import socket
import ssl
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit

from patchpilot_intelligence_evals.acquisition_attempt_state import derive_attempt_id
from patchpilot_intelligence_evals.acquisition_operator_checkpoint import (
    load_acquisition_operator_checkpoint,
)
from patchpilot_intelligence_evals.acquisition_plan import available_bytes
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import (
    MeasurementError,
    bind_verified_roots,
)
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import (
    LIBRARY_NAME,
    ClosureError,
    approved_public_closure,
    closure_digest,
    public_dependency,
    resolve_runtime_dependencies,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    DELIVERY_HOST,
    INITIAL_HOST,
    PlanError,
    authorize_redirect,
    closed_const_schema,
    frozen_authority,
    judge_free_space,
    load_smollm3_acquisition_plan,
    required_files,
    seal_document,
)
from patchpilot_intelligence_evals.track12a_authority import (
    EXECUTION_PROVIDER,
    REQUIRED_LOGICAL_BYTES,
    REVISION,
    RUNTIME_VERSION,
)
from patchpilot_intelligence_evals.track12d_implementation_review import (
    CHECKPOINT_DIGEST,
    PLAN_DIGEST,
    PROTOCOL_DIGEST,
    load_track12d_implementation_review,
)

TRACK12D_REVIEW_DIGEST = "c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199"

SCHEMA_NAME = "acquisition-preflight"
SCHEMA_VERSION = "1.0.0"
SESSION_ID = "intelligence-track-12e"
AUTHORITY_COMMIT = "8e2f72373f18d6f5a7ba8d6d05aff781f7c63431"
AUTHORITY_PARENT = "4aa2e74e5f93c833ee888dbbfdb6fb09ce7e65c1"
PARENT = Path("/var/tmp")
RUNTIME_CACHE = Path("/var/tmp/patchpilot-evals-track8a/runtime-cache")
MODEL_CACHE = Path("/var/tmp/patchpilot-evals-track8a/model-cache")
_LOCAL_RECORD = Path("candidates/local-records/track12e-pretransfer-checkpoint.json")
_CANONICAL_RECORD = Path("candidates/authorization/acquisition-preflight.json")
_PREFIX_NAME = "patchpilot-evals-track12e"
_REDIRECTS = frozenset({301, 302, 303, 307, 308})
_ALLOWED_HOSTS = frozenset({INITIAL_HOST, DELIVERY_HOST})
_METADATA_NAMES = frozenset({"promotion-journal.json", "verification-seal.json"})
_PAYLOAD_SUFFIXES = (
    ".onnx",
    ".onnx_data",
    ".safetensors",
    ".gguf",
    ".pt",
    ".pth",
    ".ckpt",
)
_SECRET_MARKERS = (
    "?",
    "/home/",
    "/Users/",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
    "X-Amz",
    "Signature=",
    "token=",
    "://",
)

Observer = Callable[[], dict[str, Any]]


class PreflightError(ValueError):
    """The preflight failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class HeaderExchange:
    """Header-only response. ``body_bytes_accepted`` counts bytes passed to the caller."""

    status: int
    headers: Mapping[str, str]
    body_bytes_accepted: int

    def lowered(self) -> dict[str, str]:
        return {key.lower(): value.strip() for key, value in self.headers.items()}


Transport = Callable[[str], HeaderExchange]


def inventory_digest() -> str:
    """Digest the eight canonical file rows. The digest covers no host path."""
    return sha256_text(canonical_dumps(required_files()))


def preflight_schema() -> dict[str, Any]:
    """Return the closed schema for the canonical authority record."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12E canonical acquisition preflight authority",
        assemble_canonical_preflight(),
    )


def assemble_canonical_preflight() -> dict[str, Any]:
    """Build the committed authority record. It stores no host observation."""
    plan = load_smollm3_acquisition_plan()
    checkpoint = load_acquisition_operator_checkpoint()
    review = load_track12d_implementation_review()
    if plan["planDigest"] != PLAN_DIGEST or checkpoint["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise PreflightError("digest")
    if review["reviewDigest"] != TRACK12D_REVIEW_DIGEST:
        raise PreflightError("digest")
    if review_digest(review) != TRACK12D_REVIEW_DIGEST or protocol_digest() != PROTOCOL_DIGEST:
        raise PreflightError("digest")
    transfer = plan["transferPolicy"]
    network = plan["networkPolicy"]
    document = {
        **frozen_authority(),
        "acquisitionPlanCreated": True,
        "attemptConsumed": False,
        "attemptId": "not-issued",
        "authorityCommit": AUTHORITY_COMMIT,
        "authorityParent": AUTHORITY_PARENT,
        "cleanupAuthorized": False,
        "cleanupScope": "attempt-root-only",
        "connectTimeoutSeconds": int(transfer["connectTimeoutSeconds"]),
        "externalRootCreated": False,
        "freeSpaceFloorBytes": int(plan["storagePolicy"]["freeSpaceFloorBytes"]),
        "headerTimeoutSeconds": int(transfer["headerTimeoutSeconds"]),
        "hostEvidenceClass": "local-execution-evidence",
        "hostEvidenceCommitted": False,
        "idleTimeoutSeconds": int(transfer["idleTimeoutSeconds"]),
        "inventoryDigest": inventory_digest(),
        "inventoryFileCount": 8,
        "logicalBytes": REQUIRED_LOGICAL_BYTES,
        "maxRedirects": int(network["maxRedirects"]),
        "payloadBodyBytesAccepted": 0,
        "planDigest": PLAN_DIGEST,
        "protocolDigest": PROTOCOL_DIGEST,
        "recordKind": "canonical-preflight-authority",
        "reviewDigest": TRACK12D_REVIEW_DIGEST,
        "rootCreated": False,
        "schemaVersion": SCHEMA_VERSION,
        "sealedDeliveryHost": DELIVERY_HOST,
        "sessionId": SESSION_ID,
        "track12dCheckpointDigest": CHECKPOINT_DIGEST,
        "wholeTransferTimeoutSeconds": int(transfer["wholeTransferTimeoutSeconds"]),
        "zeroRetries": int(transfer["automaticRetries"]) == 0,
    }
    return seal_document(document, "identityDigest")


def build_canonical_preflight() -> dict[str, Any]:
    """Validate the canonical record. This does not contact a network."""
    document = assemble_canonical_preflight()
    _reject_secrets(document)
    if document["operatorApproval"] != "not-issued" or document["payloadBytesTransferred"] != 0:
        raise PreflightError("approval")
    if document["hostEvidenceCommitted"] is not False or document["attemptId"] != "not-issued":
        raise PreflightError("host-evidence")
    if document["payloadBodyBytesAccepted"] != 0 or document["externalRootCreated"] is not False:
        raise PreflightError("payload")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise PreflightError("schema") from exc
    return document


def load_canonical_preflight(root: Path | None = None) -> dict[str, Any]:
    """Load the committed authority record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = _read_json(base / _CANONICAL_RECORD)
    if loaded != build_canonical_preflight():
        raise PreflightError("record-drift")
    return loaded


def live_head(url: str) -> HeaderExchange:
    """Request headers with HEAD and accept no response body bytes."""
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password or parts.hostname is None:
        raise PreflightError("scheme")
    if parts.hostname not in _ALLOWED_HOSTS or parts.port not in (None, 443):
        raise PreflightError("unexpected-host")
    connection = http.client.HTTPSConnection(
        parts.hostname,
        timeout=30,
        context=ssl.create_default_context(),
    )
    try:
        connection.connect()
        if connection.sock is not None:
            connection.sock.settimeout(120)
        target = parts.path or "/"
        if parts.query:
            target = f"{target}?{parts.query}"
        connection.request(
            "HEAD",
            target,
            headers={
                "Accept": "*/*",
                "Connection": "close",
                "User-Agent": "patchpilot-track12e-preflight",
            },
        )
        response = connection.getresponse()
        headers = {key.lower(): value for key, value in response.getheaders()}
        status = int(response.status)
        _discard_socket(connection)
        response.close()
        return HeaderExchange(status, headers, 0)
    except (TimeoutError, OSError, http.client.HTTPException) as exc:
        raise PreflightError("route") from exc
    finally:
        connection.close()


def observe_route(transport: Transport) -> dict[str, Any]:
    """Observe one header exchange per inventory file. Queries are not returned."""
    rows: list[dict[str, Any]] = []
    failures: list[str] = []
    body = 0
    for item in required_files():
        try:
            row = _one_file(item, transport)
        except PreflightError as exc:
            failures.append(exc.code)
            row = _failed_row(str(item["path"]), exc.code)
        rows.append(row)
        body += int(row["bodyBytesAccepted"])
    matched = all(row["contentLengthMatches"] is True for row in rows)
    authorized = all(row["authorizer"] == "accepted" for row in rows)
    bounded = all(int(row["redirectCount"]) <= 1 for row in rows)
    delivered = all(row["deliveryStatus"] == 200 for row in rows)
    anonymous = all(row["credentialRequired"] is False for row in rows)
    held = (
        not failures
        and matched
        and authorized
        and bounded
        and delivered
        and anonymous
        and body == 0
    )
    if not matched:
        failures.append("size-mismatch")
    if not authorized:
        failures.append("delivery-host")
        for row in rows:
            code = str(row["authorizerCode"])
            if row["authorizer"] != "accepted" and code not in {"ok", "delivery-host"}:
                failures.append(code)
    if not delivered:
        failures.append("route")
    if not anonymous:
        failures.append("authentication")
    if body != 0:
        failures.append("payload-body")
    return {
        "approvedDeliveryHost": DELIVERY_HOST,
        "bodyBytesAccepted": body,
        "contentLengthsMatch": matched,
        "failures": _unique(failures),
        "files": rows,
        "https": all(row["https"] is True for row in rows),
        "initialHost": INITIAL_HOST,
        "maxRedirects": 1,
        "redirectsWithinLimit": bounded,
        "signedUrlPersisted": False,
        "status": "passed" if held else "failed",
    }


def assess_storage(
    parent: Path,
    *,
    repository: Path,
    attempt_id: str | None,
) -> dict[str, Any]:
    """Check the parent and any proposed roots. This function creates nothing."""
    try:
        _require_directory(parent)
        _symlink_free(parent)
        _outside_repository(parent, repository)
    except PreflightError as exc:
        return _failed_storage(exc.code)
    if not os.access(parent, os.W_OK | os.X_OK):
        return _failed_storage("parent-control")
    floor = int(load_smollm3_acquisition_plan()["storagePolicy"]["freeSpaceFloorBytes"])
    free = available_bytes(parent)
    space = judge_free_space(free, floor=floor)
    prefix = parent / _PREFIX_NAME
    if prefix.exists() or prefix.is_symlink():
        return _failed_storage("existing-path", free=free, floor=floor, space=space)
    roots: list[dict[str, Any]] = []
    if attempt_id is not None:
        for kind in ("quarantine", "verified"):
            path = prefix / attempt_id / kind
            if path.exists() or path.is_symlink():
                return _failed_storage("existing-path", free=free, floor=floor, space=space)
            try:
                _symlink_free(path)
                _outside_repository(path, repository)
            except PreflightError as exc:
                return _failed_storage(exc.code, free=free, floor=floor, space=space)
            roots.append(
                {
                    "absent": True,
                    "created": False,
                    "mode": "0700",
                    "path": path.as_posix(),
                    "rootClass": kind,
                }
            )
    status = "passed" if space == "meets-floor" else "failed"
    return {
        "actualFreeBytes": free,
        "deviceId": int(parent.stat().st_dev),
        "failureCode": None if status == "passed" else "free-space",
        "freeSpaceFloorBytes": floor,
        "freeSpaceStatus": space,
        "outsideGit": True,
        "outsideSiblings": True,
        "parentOperatorControlled": True,
        "proposedRoots": roots,
        "proposedRootsIssued": attempt_id is not None,
        "rootsCreated": False,
        "sameDevice": True,
        "status": status,
        "symlinkFree": True,
    }


def run_host_preflight(
    *,
    transport: Transport,
    parent: Path,
    authority: Observer,
    runtime_observer: Observer,
    historical_observer: Observer,
    repository: Path | None = None,
    entropy: Callable[[], str] | None = None,
    write: bool = False,
    destination: Path | None = None,
) -> dict[str, Any]:
    """Run the pre-approval checks and seal a checkpoint. Roots stay uncreated."""
    base = repo_root() if repository is None else repository
    failures: list[str] = []
    authority_row = _capture(authority, failures)
    route = _as_route(_capture(lambda: observe_route(transport), failures))
    storage = assess_storage(parent, repository=base, attempt_id=None)
    if storage["status"] != "passed":
        failures.append(str(storage["failureCode"]))
    runtime = _as_runtime(_capture(runtime_observer, failures))
    historical = _as_historical(_capture(historical_observer, failures))
    if authority_row.get("dependenciesUnchanged") is False:
        failures.append("dependency")
    if authority_row.get("payloadInGit") is True:
        failures.append("payload-in-git")
    failed = [code for code in _unique(failures) if code]
    status = "passed" if not failed else "failed"
    attempt_id = "not-issued"
    if status == "passed":
        attempt_id = derive_attempt_id(PLAN_DIGEST, _entropy(entropy))
        issued = assess_storage(parent, repository=base, attempt_id=attempt_id)
        if issued["status"] != "passed" or issued["rootsCreated"] is not False:
            status = "failed"
            failed.append(str(issued["failureCode"] or "storage"))
            attempt_id = "not-issued"
            storage = issued
            storage["proposedRootsIssued"] = False
            storage["proposedRoots"] = []
        else:
            storage = issued
        if _prefix_created(parent):
            status = "failed"
            failed.append("root-created")
            attempt_id = "not-issued"
    document = _checkpoint(
        status=status,
        failures=_unique(failed),
        authority=authority_row,
        route=route,
        storage=storage,
        runtime=runtime,
        historical=historical,
        attempt_id=attempt_id,
    )
    require_host_checkpoint(document)
    if write:
        target = destination if destination is not None else repo_root() / _LOCAL_RECORD
        _write_exclusive(target, document)
    return document


def require_host_checkpoint(document: dict[str, Any]) -> None:
    """Refuse approval, a created root, a body byte, or a secret in the checkpoint."""
    if document["operatorApproval"] != "not-issued" or document["payloadBytesTransferred"] != 0:
        raise PreflightError("approval")
    if document["payloadBodyBytesAccepted"] != 0 or document["externalRootCreated"] is not False:
        raise PreflightError("payload")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise PreflightError("execution")
    if document["runInvoked"] is not False or document["attemptConsumed"] is not False:
        raise PreflightError("execution")
    if document["rootsCreated"] is not False:
        raise PreflightError("root")
    if document["preflightStatus"] == "passed" and document["attemptId"] == "not-issued":
        raise PreflightError("attempt")
    if document["preflightStatus"] != "passed" and document["attemptId"] != "not-issued":
        raise PreflightError("attempt")
    if document["planDigest"] != PLAN_DIGEST:
        raise PreflightError("plan")
    _reject_host_text(document)
    body = {key: value for key, value in document.items() if key != "checkpointDigest"}
    if document["checkpointDigest"] != sha256_text(canonical_dumps(body)):
        raise PreflightError("digest")


def public_summary(document: dict[str, Any]) -> dict[str, Any]:
    """Return a path-free summary. Device ids and root paths stay in the local file."""
    route = document["route"]
    hosts = sorted({str(row["deliveryHost"]) for row in route["files"] if row["deliveryHost"]})
    return {
        "acquisitionAuthorized": False,
        "actualFreeBytes": document["storage"]["actualFreeBytes"],
        "attemptConsumed": False,
        "attemptId": document["attemptId"],
        "calibrationStatus": "not-approved",
        "checkpointDigest": document["checkpointDigest"],
        "comparisonWinner": None,
        "contentLengthsMatch": route["contentLengthsMatch"],
        "deliveryHosts": hosts,
        "externalRootCreated": False,
        "failureCodes": list(document["failureCodes"]),
        "freeSpaceStatus": document["storage"]["freeSpaceStatus"],
        "graphLoaded": False,
        "historicalReadOnly": document["historical"]["readOnly"],
        "modelSessionCreated": False,
        "operatorApproval": "not-issued",
        "payloadBodyBytesAccepted": document["payloadBodyBytesAccepted"],
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "planDigest": document["planDigest"],
        "preflightStatus": document["preflightStatus"],
        "productionReady": False,
        "redirectsWithinLimit": route["redirectsWithinLimit"],
        "runInvoked": False,
        "runtimeStatus": document["runtime"]["status"],
        "selectionOutcome": "no-selection",
        "signedUrlPersisted": False,
        "status": "ok" if document["preflightStatus"] == "passed" else "failed",
    }


def run_live_preflight() -> dict[str, Any]:
    """Observe this operator host. The canonical plan record is not modified."""
    return run_host_preflight(
        transport=live_head,
        parent=PARENT,
        authority=live_authority,
        runtime_observer=live_runtime,
        historical_observer=live_historical,
        write=True,
    )


def live_authority() -> dict[str, Any]:
    """Recompute merged Track 12D authority on this checkout."""
    head = _rev("HEAD")
    parent = _rev("HEAD^")
    origin = _rev("origin/main")
    if head != AUTHORITY_COMMIT or parent != AUTHORITY_PARENT or origin != AUTHORITY_PARENT:
        raise PreflightError("ancestry")
    plan = load_smollm3_acquisition_plan()
    checkpoint = load_acquisition_operator_checkpoint()
    review = load_track12d_implementation_review()
    if plan["planDigest"] != PLAN_DIGEST or checkpoint["checkpointDigest"] != CHECKPOINT_DIGEST:
        raise PreflightError("digest")
    if review_digest(review) != TRACK12D_REVIEW_DIGEST or protocol_digest() != PROTOCOL_DIGEST:
        raise PreflightError("digest")
    files = required_files()
    total = sum(int(item["expectedBytes"]) for item in files)
    if len(files) != 8 or total != REQUIRED_LOGICAL_BYTES:
        raise PreflightError("inventory")
    if plan["operatorApproval"] != "not-issued" or plan["payloadTransferAuthorized"] is not False:
        raise PreflightError("frozen")
    if plan["acquisitionAuthorized"] is not False or plan["payloadBytesTransferred"] != 0:
        raise PreflightError("frozen")
    if plan["runInvoked"] is not False or checkpoint["externalRootCreated"] is not False:
        raise PreflightError("frozen")
    for relative in ("pyproject.toml", "uv.lock"):
        if (repo_root() / relative).read_bytes() != _git_bytes(relative):
            raise PreflightError("dependency")
    if _tracked_payloads():
        raise PreflightError("payload-in-git")
    if (PARENT / _PREFIX_NAME).exists():
        raise PreflightError("existing-path")
    return {
        "authorityCommit": head,
        "authorityParent": parent,
        "dependenciesUnchanged": True,
        "inventoryDigest": inventory_digest(),
        "inventoryFileCount": 8,
        "logicalBytes": total,
        "originMain": origin,
        "payloadInGit": False,
        "planDigest": plan["planDigest"],
        "protocolDigest": protocol_digest(),
        "reviewDigest": review_digest(review),
        "status": "passed",
        "track12dCheckpointDigest": checkpoint["checkpointDigest"],
    }


def live_runtime() -> dict[str, Any]:
    """Recompute retained runtime and candidate digests. This does not create a session."""
    try:
        binding = bind_verified_roots(RUNTIME_CACHE, MODEL_CACHE)
        library = RUNTIME_CACHE / "verified" / binding["runtimeAttemptId"] / LIBRARY_NAME
        if library.is_symlink() or not library.is_file():
            raise PreflightError("runtime")
        resolved = resolve_runtime_dependencies(library)
    except (MeasurementError, ClosureError, PreflightError) as exc:
        code = (
            exc.code
            if isinstance(exc, (MeasurementError, ClosureError, PreflightError))
            else "runtime"
        )
        return _failed_runtime(code)
    observed = sorted(
        (item["basename"], item["classification"], item["identity"])
        for item in (public_dependency(row) for row in resolved)
    )
    expected = sorted(
        (item["basename"], item["classification"], item["identity"])
        for item in approved_public_closure()
    )
    matched = observed == expected and binding["digestMatch"] == "true"
    return {
        "candidateAttemptId": binding["candidateAttemptId"],
        "closureDigest": closure_digest(),
        "closureMatched": matched,
        "failureCode": None if matched else "closure",
        "provider": EXECUTION_PROVIDER,
        "providerPluginInClosure": False,
        "providerSessionObserved": False,
        "runInvoked": False,
        "runtimeAttemptId": binding["runtimeAttemptId"],
        "runtimeVersion": RUNTIME_VERSION,
        "sessionCreated": False,
        "status": "passed" if matched else "failed",
    }


def live_historical() -> dict[str, Any]:
    """Stat retained roots. This does not chmod, move, or delete them."""
    payload_write = 0
    metadata_write = 0
    directory_write = 0
    try:
        for root in (RUNTIME_CACHE, MODEL_CACHE):
            payload, metadata, directories = _write_counts(root)
            payload_write += payload
            metadata_write += metadata
            directory_write += directories
    except PreflightError as exc:
        return _failed_historical(exc.code)
    read_only = payload_write == 0 and metadata_write == 0 and directory_write == 0
    outside = _outside_attempt(RUNTIME_CACHE) and _outside_attempt(MODEL_CACHE)
    return {
        "cleanupAuthorized": False,
        "directoryWriteEntries": directory_write,
        "failureCode": None if read_only and outside else "historical-root-writable",
        "metadataWriteEntries": metadata_write,
        "mutationPerformed": False,
        "outsideCleanup": outside,
        "payloadWriteEntries": payload_write,
        "readOnly": read_only,
        "status": "passed" if read_only and outside else "failed",
    }


def _one_file(item: dict[str, Any], transport: Transport) -> dict[str, Any]:
    start = str(item["sourceUrl"])
    expected = int(item["expectedBytes"])
    _require_canonical(start)
    first = transport(start)
    if first.body_bytes_accepted != 0:
        raise PreflightError("payload-body")
    first_headers = first.lowered()
    redirect_count = 0
    delivery: HeaderExchange | None = first
    delivery_host = urlsplit(start).hostname
    authorizer = "rejected"
    authorizer_code = "unexpected-host"
    if first.status in _REDIRECTS:
        redirect_count = 1
        location = first_headers.get("location")
        if not location:
            raise PreflightError("redirect")
        nxt = urljoin(start, location)
        parts = urlsplit(nxt)
        if parts.scheme != "https" or parts.username or parts.password:
            raise PreflightError("scheme")
        delivery_host = parts.hostname
        try:
            authorize_redirect(start, nxt, 1)
            authorizer = "accepted"
            authorizer_code = "ok"
        except PlanError as exc:
            authorizer = "rejected"
            authorizer_code = exc.code
        if delivery_host not in _ALLOWED_HOSTS:
            delivery = None
        else:
            delivery = transport(nxt)
            if delivery.body_bytes_accepted != 0:
                raise PreflightError("payload-body")
            if delivery.status in _REDIRECTS:
                raise PreflightError("redirect-limit")
    if delivery is None:
        headers: dict[str, str] = {}
        status: int | None = None
        length_text = None
    else:
        headers = delivery.lowered()
        status = delivery.status
        length_text = headers.get("content-length")
    matches = length_text == str(expected)
    credential = (
        status == 401
        or first.status == 401
        or "www-authenticate" in headers
        or "www-authenticate" in first_headers
    )
    return {
        "acceptRanges": headers.get("accept-ranges"),
        "authenticationSent": False,
        "authorizer": authorizer,
        "authorizerCode": authorizer_code,
        "bodyBytesAccepted": 0,
        "contentLength": _optional_int(length_text),
        "contentLengthMatches": matches,
        "cookiesSent": False,
        "credentialRequired": credential,
        "deliveryHost": delivery_host,
        "deliveryStatus": status,
        "https": True,
        "initialHost": INITIAL_HOST,
        "initialStatus": first.status,
        "path": item["path"],
        "redirectCount": redirect_count,
        "redirectResponseBytes": _optional_int(first_headers.get("content-length")),
        "setCookieObserved": "set-cookie" in headers or "set-cookie" in first_headers,
        "signedUrlPersisted": False,
    }


def _checkpoint(
    *,
    status: str,
    failures: list[str],
    authority: dict[str, Any],
    route: dict[str, Any],
    storage: dict[str, Any],
    runtime: dict[str, Any],
    historical: dict[str, Any],
    attempt_id: str,
) -> dict[str, Any]:
    plan = load_smollm3_acquisition_plan()
    identity = plan["candidateIdentity"]
    transfer = plan["transferPolicy"]
    document: dict[str, Any] = {
        **frozen_authority(),
        "acquisitionPlanCreated": True,
        "attemptConsumed": False,
        "attemptId": attempt_id,
        "authority": {
            "authorityCommit": authority.get("authorityCommit", AUTHORITY_COMMIT),
            "authorityParent": authority.get("authorityParent", AUTHORITY_PARENT),
            "dependenciesUnchanged": authority.get("dependenciesUnchanged") is True,
            "inventoryDigest": authority.get("inventoryDigest", inventory_digest()),
            "inventoryFileCount": 8,
            "logicalBytes": REQUIRED_LOGICAL_BYTES,
            "payloadInGit": authority.get("payloadInGit") is True,
            "status": authority.get("status", "failed"),
        },
        "candidate": {
            "format": identity["format"],
            "precision": identity["precision"],
            "repository": identity["repository"],
            "revision": identity["revision"],
        },
        "cleanupAuthorized": False,
        "cleanupScope": "attempt-root-only",
        "externalRootCreated": False,
        "failureCodes": failures,
        "historical": historical,
        "inventory": _inventory_rows(),
        "limits": {
            "aggregateHardMaximumBytes": int(transfer["aggregateHardMaximumBytes"]),
            "automaticRetries": int(transfer["automaticRetries"]),
            "connectTimeoutSeconds": int(transfer["connectTimeoutSeconds"]),
            "headerTimeoutSeconds": int(transfer["headerTimeoutSeconds"]),
            "idleTimeoutSeconds": int(transfer["idleTimeoutSeconds"]),
            "maxRedirects": 1,
            "overwrite": transfer["overwrite"],
            "resume": transfer["resume"],
            "wholeTransferTimeoutSeconds": int(transfer["wholeTransferTimeoutSeconds"]),
        },
        "payloadBodyBytesAccepted": int(route.get("bodyBytesAccepted", 0)),
        "planDigest": PLAN_DIGEST,
        "preflightStatus": status,
        "protocol": {
            "canonicalTemplateSha256": plan["protocol"]["canonicalTemplateSha256"],
            "protocolVersion": plan["protocol"]["protocolVersion"],
            "reasoningMode": plan["protocol"]["reasoningMode"],
        },
        "protocolDigest": PROTOCOL_DIGEST,
        "recordKind": "host-checkpoint",
        "reviewDigest": TRACK12D_REVIEW_DIGEST,
        "revision": REVISION,
        "rootsCreated": False,
        "route": route,
        "stateMachine": {
            "cleanup": plan["cleanupPolicy"],
            "current": "awaiting-operator-approval" if status == "passed" else "preflight-failed",
            "failureStates": list(plan["failureStates"]),
            "successStates": list(plan["successStates"]),
            "transferStarted": False,
        },
        "runtime": runtime,
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "storage": storage,
        "track12dCheckpointDigest": CHECKPOINT_DIGEST,
    }
    document["checkpointDigest"] = sha256_text(canonical_dumps(document))
    return document


def _inventory_rows() -> list[dict[str, Any]]:
    """Return inventory identities without source URLs."""
    rows: list[dict[str, Any]] = []
    for item in required_files():
        rows.append(
            {
                "classification": item["classification"],
                "expectedBytes": item["expectedBytes"],
                "expectedLocalSha256": item["expectedLocalSha256"],
                "path": item["path"],
                "upstreamIdentity": item["upstreamIdentity"],
                "upstreamSha256": item["upstreamSha256"],
            }
        )
    return rows


def _failed_row(path: str, code: str) -> dict[str, Any]:
    return {
        "acceptRanges": None,
        "authenticationSent": False,
        "authorizer": "rejected",
        "authorizerCode": code,
        "bodyBytesAccepted": 0,
        "contentLength": None,
        "contentLengthMatches": False,
        "cookiesSent": False,
        "credentialRequired": False,
        "deliveryHost": None,
        "deliveryStatus": None,
        "https": False,
        "initialHost": INITIAL_HOST,
        "initialStatus": None,
        "path": path,
        "redirectCount": 0,
        "redirectResponseBytes": None,
        "setCookieObserved": False,
        "signedUrlPersisted": False,
    }


def _empty_route(code: str) -> dict[str, Any]:
    return {
        "approvedDeliveryHost": DELIVERY_HOST,
        "bodyBytesAccepted": 0,
        "contentLengthsMatch": False,
        "failures": [code],
        "files": [],
        "https": False,
        "initialHost": INITIAL_HOST,
        "maxRedirects": 1,
        "redirectsWithinLimit": False,
        "signedUrlPersisted": False,
        "status": "failed",
    }


def _failed_storage(
    code: str,
    *,
    free: int | None = None,
    floor: int | None = None,
    space: str | None = None,
) -> dict[str, Any]:
    return {
        "actualFreeBytes": free,
        "deviceId": None,
        "failureCode": code,
        "freeSpaceFloorBytes": floor,
        "freeSpaceStatus": space or "pending",
        "outsideGit": False,
        "outsideSiblings": False,
        "parentOperatorControlled": False,
        "proposedRoots": [],
        "proposedRootsIssued": False,
        "rootsCreated": False,
        "sameDevice": False,
        "status": "failed",
        "symlinkFree": False,
    }


def _failed_runtime(code: str) -> dict[str, Any]:
    return {
        "candidateAttemptId": None,
        "closureDigest": None,
        "closureMatched": False,
        "failureCode": code,
        "provider": EXECUTION_PROVIDER,
        "providerPluginInClosure": False,
        "providerSessionObserved": False,
        "runInvoked": False,
        "runtimeAttemptId": None,
        "runtimeVersion": RUNTIME_VERSION,
        "sessionCreated": False,
        "status": "failed",
    }


def _failed_historical(code: str) -> dict[str, Any]:
    return {
        "cleanupAuthorized": False,
        "directoryWriteEntries": None,
        "failureCode": code,
        "metadataWriteEntries": None,
        "mutationPerformed": False,
        "outsideCleanup": False,
        "payloadWriteEntries": None,
        "readOnly": False,
        "status": "failed",
    }


def _capture(observer: Observer, failures: list[str]) -> dict[str, Any]:
    try:
        row = observer()
    except PreflightError as exc:
        failures.append(exc.code)
        return {"status": "failed", "failureCode": exc.code}
    if row.get("status") == "failed":
        code = row.get("failureCode")
        if code:
            failures.append(str(code))
        for item in row.get("failures", []):
            failures.append(str(item))
    return row


def _entropy(source: Callable[[], str] | None) -> str:
    from secrets import token_hex

    value = token_hex(32) if source is None else source()
    if not value.isalnum() or not 32 <= len(value) <= 128:
        raise PreflightError("entropy")
    return value


def _require_canonical(url: str) -> None:
    parts = urlsplit(url)
    marker = f"/resolve/{REVISION}/"
    if (
        parts.scheme != "https"
        or parts.hostname != INITIAL_HOST
        or parts.query
        or marker not in parts.path
    ):
        raise PreflightError("url")


def _require_directory(path: Path) -> None:
    if path.is_symlink() or not path.is_dir():
        raise PreflightError("storage")


def _symlink_free(path: Path) -> None:
    cursor = path
    while not cursor.exists() and cursor != cursor.parent:
        cursor = cursor.parent
    current = Path(cursor.anchor)
    relative = cursor.parts[1:]
    for part in relative:
        current = current / part
        if current.is_symlink():
            raise PreflightError("symlink")


def _outside_repository(path: Path, repository: Path) -> None:
    lexical = Path(os.path.abspath(path))
    repo = Path(os.path.abspath(repository))
    if _under(lexical, repo):
        raise PreflightError("repository-root")
    for name in ("patchpilot", "neural-from-scratch"):
        sibling = Path(os.path.abspath(repo.parent / name))
        if _under(lexical, sibling):
            raise PreflightError("sibling-root")


def _under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


def _outside_attempt(path: Path) -> bool:
    lexical = path.as_posix()
    return _PREFIX_NAME not in lexical.split("/")


def _prefix_created(parent: Path) -> bool:
    return (parent / _PREFIX_NAME).exists()


def _write_counts(root: Path) -> tuple[int, int, int]:
    if not root.exists() or root.is_symlink() or not root.is_dir():
        raise PreflightError("historical-missing")
    payload = 0
    metadata = 0
    directories = 0
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        directory = Path(current)
        if directory.is_symlink():
            raise PreflightError("historical-symlink")
        if _writable(directory):
            directories += 1
        for name in dirnames:
            child = directory / name
            if child.is_symlink():
                raise PreflightError("historical-symlink")
        for name in filenames:
            child = directory / name
            if child.is_symlink():
                raise PreflightError("historical-symlink")
            if not _writable(child):
                continue
            if name in _METADATA_NAMES or name.endswith(".promotion-receipt.json"):
                metadata += 1
            else:
                payload += 1
    return payload, metadata, directories


def _writable(path: Path) -> bool:
    return bool(path.lstat().st_mode & 0o222)


def _discard_socket(connection: http.client.HTTPSConnection) -> None:
    sock = connection.sock
    if sock is None:
        return
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        return


def _optional_int(value: str | None) -> int | None:
    if value is None or not value.isdecimal():
        return None
    return int(value)


def _unique(values: list[str]) -> list[str]:
    found: list[str] = []
    for value in values:
        if value and value not in found:
            found.append(value)
    return found


def _reject_secrets(document: dict[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _SECRET_MARKERS):
        raise PreflightError("identity")


def _reject_host_text(document: dict[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _SECRET_MARKERS):
        raise PreflightError("identity")
    for value in _strings(document):
        if ".." in value.split("/"):
            raise PreflightError("path")


def _strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        found: list[str] = []
        for key, item in value.items():
            found.extend(_strings(key))
            found.extend(_strings(item))
        return found
    if isinstance(value, list):
        found = []
        for item in value:
            found.extend(_strings(item))
        return found
    return []


def _write_exclusive(target: Path, document: dict[str, Any]) -> None:
    if target.exists() or target.is_symlink():
        raise PreflightError("checkpoint-exists")
    target.parent.mkdir(mode=0o700, exist_ok=True)
    payload = (canonical_dumps(document) + "\n").encode("utf-8")
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.write(fd, payload)
        os.fsync(fd)
    except OSError as exc:
        os.close(fd)
        target.unlink(missing_ok=True)
        raise PreflightError("evidence") from exc
    os.close(fd)
    directory = os.open(target.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _read_json(path: Path) -> dict[str, Any]:
    import json

    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise PreflightError("record-drift")
    return loaded


def _rev(name: str) -> str:
    completed = subprocess.run(
        ["git", "rev-parse", name],
        cwd=repo_root(),
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise PreflightError("ancestry")
    return completed.stdout.strip()


def _git_bytes(relative: str) -> bytes:
    completed = subprocess.run(
        ["git", "show", f"HEAD:{relative}"],
        cwd=repo_root(),
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        raise PreflightError("dependency")
    return completed.stdout


def _tracked_payloads() -> bool:
    completed = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=repo_root(),
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        raise PreflightError("payload-in-git")
    names = {item for item in required_files_names()}
    for raw in completed.stdout.split(b"\0"):
        if not raw:
            continue
        text = raw.decode("utf-8")
        if text in names or text.endswith(_PAYLOAD_SUFFIXES) or Path(text).name in names:
            return True
    return False


def required_files_names() -> tuple[str, ...]:
    return tuple(str(item["path"]) for item in required_files())


def _as_route(row: dict[str, Any]) -> dict[str, Any]:
    if "files" in row and "contentLengthsMatch" in row:
        return row
    return _empty_route(str(row.get("failureCode", "route")))


def _as_runtime(row: dict[str, Any]) -> dict[str, Any]:
    if "closureMatched" in row and "status" in row:
        return row
    return _failed_runtime(str(row.get("failureCode", "runtime")))


def _as_historical(row: dict[str, Any]) -> dict[str, Any]:
    if "readOnly" in row and "status" in row:
        return row
    return _failed_historical(str(row.get("failureCode", "historical")))
