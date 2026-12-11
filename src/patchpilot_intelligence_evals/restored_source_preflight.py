"""Zero-body Track 12L preflight for the restored-source acquisition plan.

The host command revalidates official GitHub JSON metadata and re-observes
approved routes. It accepts no binary body, creates no root, and does not load
a graph, create a model session, tokenize a prompt, or call Run.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import socket
import ssl
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from patchpilot_intelligence_evals.acquisition_attempt_state import derive_attempt_id
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    CorrectedPreflightError,
    HeaderExchange,
    assess_historical,
    assess_storage,
    live_head,
    observe_candidate_routes,
    observe_runtime_routes,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    recompute_authority as recompute_legacy_authority,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    required_free_bytes as legacy_required_free_bytes,
)
from patchpilot_intelligence_evals.historical_integrity import (
    evaluate_mounts,
    historical_write_denied,
)
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    EXPECTED_FILE_COUNT,
    SESSION_ID,
    RestoredPlanError,
    frozen_authority,
    load_plan,
)
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    ACCEPT,
    API_VERSION,
    ASSET_API_URL,
    ASSET_CONTENT_TYPE,
    BINARY_ACCEPT,
    BROWSER_URL,
    COMMIT_URL,
    REF_REQUEST_URL,
    RELEASE_API_URL,
    TagTargetError,
    peel_chain,
    revalidation_comparison,
    revalidation_matches,
    route_policy_body,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema

SCHEMA_NAME = "restored-source-preflight"
SCHEMA_VERSION = "1.0.0"
VALIDATION = ("restored-source-preflight-validation",)
HOST_COMMAND = "restored-source-host-preflight"
EXECUTE = frozenset({HOST_COMMAND})
_CANONICAL_RECORD = Path("candidates/authorization/restored-source-preflight.json")
_LOCAL_RECORD = Path("candidates/local-records/track12l-operator-checkpoint.json")
_SUMMARY_RECORD = Path("candidates/local-records/track12l-checkpoint-summary.json")
_PREFIX = "patchpilot-evals-track12l"
_METADATA_LIMIT = 1_048_576
_REDIRECTS = frozenset({301, 302, 303, 307, 308})
_REQUESTED = ("git-ref", "git-commit", "release-by-tag", "exact-asset")
_ENDPOINT_URLS = {
    "git-ref": REF_REQUEST_URL,
    "git-commit": COMMIT_URL,
    "release-by-tag": RELEASE_API_URL,
    "exact-asset": ASSET_API_URL,
}
_QUERY_MARKERS = ("?", "Signature=", "X-Amz-", "X-Xet-", "Key-Pair-Id", "token=")
_PAYLOAD_SUFFIXES = (
    ".onnx",
    ".onnx_data",
    ".safetensors",
    ".gguf",
    ".pt",
    ".pth",
    ".ckpt",
)
_PROMOTION_PAIRS = (
    ("runtime-staging", "runtime-verified"),
    ("candidate-quarantine", "candidate-verified"),
)

JsonTransport = Callable[[str], "JsonExchange"]
HeadTransport = Callable[[str], HeaderExchange]
Observer = Callable[[], dict[str, Any]]


class RestoredPreflightError(ValueError):
    """The restored-source preflight failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class JsonExchange:
    """JSON metadata response. Binary body bytes accepted stay zero."""

    status: int
    headers: Mapping[str, str]
    body: bytes

    def content_type(self) -> str:
        for key, value in self.headers.items():
            if key.lower() == "content-type":
                return value.split(";", 1)[0].strip().lower()
        return ""

    @property
    def binary_body_bytes_accepted(self) -> int:
        return 0


def assemble_canonical_preflight() -> dict[str, Any]:
    """Build the committed authority record. It stores no host observation."""
    plan = load_plan()
    space = legacy_required_free_bytes()
    classes = {str(row["name"]): row for row in plan["routeClasses"]}
    if int(plan["storagePolicy"]["freeSpaceFloorBytes"]) != space["freeSpaceFloorBytes"]:
        raise RestoredPreflightError("free-space")
    if int(plan["storagePolicy"]["retainedRuntimeBytes"]) != space["freshRuntimeStagingBytes"]:
        raise RestoredPreflightError("free-space")
    if len(classes["lfs-payload"]["paths"]) != 3 or len(classes["git-metadata"]["paths"]) != 5:
        raise RestoredPreflightError("route")
    runtime = plan["runtimeSource"]
    identity = plan["candidateIdentity"]
    document: dict[str, Any] = {
        **frozen_authority(),
        "attemptConsumed": False,
        "attemptId": "not-issued",
        "authorityVersion": runtime["authorityVersion"],
        "binaryBodyBytesAccepted": 0,
        "bodyByteOneAuthorized": False,
        "cleanupScope": "attempt-root-only",
        "evidenceSetDigest": plan["evidenceSetDigest"],
        "externalRootCreated": False,
        "freshRuntimeRequired": True,
        "freshRuntimeStagingBytes": space["freshRuntimeStagingBytes"],
        "freeSpaceFloorBytes": space["freeSpaceFloorBytes"],
        "graphLoaded": False,
        "historicalCandidateMounted": False,
        "hostEvidenceCommitted": False,
        "inventoryDigest": plan["inventoryDigest"],
        "inventoryFileCount": EXPECTED_FILE_COUNT,
        "logicalBytes": int(plan["logicalBytes"]),
        "modelSessionCreated": False,
        "octetStreamAcceptSent": False,
        "payloadBodyBytesAccepted": 0,
        "planDigest": plan["planDigest"],
        "protocolDigest": plan["protocol"]["protocolDigest"],
        "recordKind": "restored-source-preflight-authority",
        "repository": identity["repository"],
        "requiredFreeBytes": space["requiredFreeBytes"],
        "reserveBytes": space["reserveBytes"],
        "revalidationContractDigest": plan["revalidationContractDigest"],
        "revision": identity["revision"],
        "rootsCreated": False,
        "routeClassCount": {"git-metadata": 5, "lfs-payload": 3},
        "routeEvidenceDigest": plan["routeEvidenceDigest"],
        "runInvoked": False,
        "runtimeArchiveBytes": int(runtime["archiveBytes"]),
        "runtimeArchiveSha256": runtime["archiveSha256"],
        "runtimeLibrary": runtime["libraryName"],
        "runtimeLibrarySha256": runtime["librarySha256"],
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
        "sourceAuthorityDigest": runtime["sourceAuthorityDigest"],
        "track12gCheckpointReusable": False,
    }
    _reject_canonical(document)
    document["identityDigest"] = sha256_text(canonical_dumps(document))
    return document


def preflight_schema() -> dict[str, Any]:
    """Closed schema for the canonical preflight authority record."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12L restored-source preflight authority",
        assemble_canonical_preflight(),
    )


def load_canonical_preflight(root: Path | None = None) -> dict[str, Any]:
    """Load the committed authority record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _CANONICAL_RECORD).read_text(encoding="utf-8"))
    document = assemble_canonical_preflight()
    if loaded != document:
        raise RestoredPreflightError("record-drift")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise RestoredPreflightError("schema") from exc
    if document["attemptId"] != "not-issued" or document["rootsCreated"] is not False:
        raise RestoredPreflightError("approval")
    if document["binaryBodyBytesAccepted"] != 0 or document["hostEvidenceCommitted"] is not False:
        raise RestoredPreflightError("payload")
    return document


def live_json(url: str) -> JsonExchange:
    """GET one official JSON document. A binary content type is not read."""
    if ACCEPT == BINARY_ACCEPT or "octet-stream" in ACCEPT:
        raise RestoredPreflightError("octet-stream-sent")
    parts = urlsplit(url)
    api_host = urlsplit(REF_REQUEST_URL).hostname
    if parts.scheme != "https" or parts.username or parts.password or parts.hostname is None:
        raise RestoredPreflightError("scheme-downgrade")
    if parts.hostname.lower() != api_host or parts.port not in (None, 443) or parts.query:
        raise RestoredPreflightError("unexpected-host")
    connection = http.client.HTTPSConnection(
        parts.hostname.lower(),
        timeout=30,
        context=ssl.create_default_context(),
    )
    try:
        connection.connect()
        if connection.sock is not None:
            connection.sock.settimeout(120)
        connection.request(
            "GET",
            parts.path or "/",
            headers={
                "Accept": ACCEPT,
                "Connection": "close",
                "User-Agent": "patchpilot-track12l-preflight",
                "X-GitHub-Api-Version": API_VERSION,
            },
        )
        response = connection.getresponse()
        headers = {key.lower(): value for key, value in response.getheaders()}
        status = int(response.status)
        content_type = headers.get("content-type", "")
        if status in _REDIRECTS or "json" not in content_type.lower():
            _discard_socket(connection)
            response.close()
            return JsonExchange(status, headers, b"")
        body = response.read(_METADATA_LIMIT + 1)
        _discard_socket(connection)
        response.close()
        if len(body) > _METADATA_LIMIT:
            raise RestoredPreflightError("metadata-limit")
        return JsonExchange(status, headers, body)
    except RestoredPreflightError:
        raise
    except (TimeoutError, OSError, http.client.HTTPException) as exc:
        raise RestoredPreflightError("terminal-status") from exc
    finally:
        connection.close()


def collect_metadata(transport: JsonTransport) -> dict[str, Any]:
    """Revalidate the five sealed metadata endpoints. Tag objects stay unrequested."""
    policy = route_policy_body()
    if policy["octetStreamAcceptSent"] is not False or policy["binaryRouteObserved"] is not False:
        raise RestoredPreflightError("route")
    endpoints = list(policy["endpoints"])
    if [str(row["kind"]) for row in endpoints] != [
        "git-ref",
        "git-tag",
        "git-commit",
        "release-by-tag",
        "exact-asset",
    ]:
        raise RestoredPreflightError("endpoint")
    rows: list[dict[str, Any]] = []
    responses: dict[str, JsonExchange] = {}
    failures: list[str] = []
    for endpoint in endpoints:
        kind = str(endpoint["kind"])
        requested = endpoint["requested"] is True
        if not requested:
            if kind != "git-tag":
                failures.append("endpoint")
            rows.append(_endpoint_row(kind, requested=False, status=None, body=b""))
            continue
        url = _endpoint_url(endpoint)
        try:
            exchange = transport(url)
        except RestoredPreflightError as exc:
            failures.append(exc.code)
            rows.append(_endpoint_row(kind, requested=True, status=None, body=b""))
            continue
        if exchange.binary_body_bytes_accepted != 0:
            failures.append("payload-body")
        if exchange.status in _REDIRECTS:
            failures.append("redirect")
        elif "json" not in exchange.content_type():
            failures.append("non-json")
        elif exchange.status != int(endpoint["terminalStatus"]):
            failures.append("terminal-status")
        else:
            responses[kind] = exchange
        rows.append(_endpoint_row(kind, requested=True, status=exchange.status, body=exchange.body))
    result: dict[str, Any] = {
        "binaryBodyBytesAccepted": 0,
        "endpoints": rows,
        "failures": _unique(failures),
        "matches": False,
        "octetStreamAcceptSent": False,
        "redirectsFollowed": 0,
        "signedQueryPersisted": False,
        "status": "failed",
        "tagObjectRequests": 0,
    }
    if failures or set(responses) != set(_REQUESTED):
        return result
    try:
        observation = _observation(responses)
        comparison = revalidation_comparison(observation)
        chain = peel_chain(observation)
        agreement = _asset_agreement(responses)
    except RestoredPreflightError as exc:
        result["failures"] = _unique([*failures, exc.code])
        return result
    except (TagTargetError, json.JSONDecodeError, KeyError, TypeError):
        result["failures"] = _unique([*failures, "metadata"])
        return result
    failures.extend(agreement["failures"])
    if chain["classification"] != "lightweight" or chain["terminalType"] != "commit":
        failures.append("tag-type")
    if chain["cycleDetected"] is not False or chain["objects"]:
        failures.append("tag-type")
    if set(comparison.values()) != {"match"} or revalidation_matches(observation) is not True:
        failures.append("revalidation")
    if agreement["immutable"] is not False:
        failures.append("immutable")
    held = not failures
    result.update(
        {
            "assetAgreement": agreement["agrees"],
            "comparison": comparison,
            "failures": _unique(failures),
            "idCount": agreement["idCount"],
            "immutable": agreement["immutable"],
            "immutableFieldPresent": agreement["immutableFieldPresent"],
            "matches": held,
            "nameCount": agreement["nameCount"],
            "observed": agreement["observed"],
            "status": "passed" if held else "failed",
            "tagType": chain["classification"],
            "terminalSha": chain["terminalSha"],
            "terminalType": chain["terminalType"],
        }
    )
    _reject_query(result)
    return result


def run_host_preflight(
    *,
    json_transport: JsonTransport,
    head_transport: HeadTransport,
    parent: Path,
    runtime_root: Path,
    model_root: Path,
    repository_state: Observer | None = None,
    repository: Path | None = None,
    entropy: Callable[[], str] | None = None,
    prefix: str = _PREFIX,
    free_bytes: int | None = None,
    filesystem_type: str | None = None,
    historical_result: dict[str, Any] | None = None,
    write: bool = False,
    destination: Path | None = None,
    summary_destination: Path | None = None,
) -> dict[str, Any]:
    """Run the pre-approval checks and seal one unconsumed checkpoint."""
    _require_prefix(prefix)
    base = repo_root() if repository is None else repository
    if write and _destination(destination).exists():
        raise RestoredPreflightError("checkpoint-exists")
    failures: list[str] = []
    try:
        plan = load_plan()
        legacy = recompute_legacy_authority()
        if plan["files"] != legacy["plan"]["files"]:
            raise RestoredPreflightError("inventory")
    except (RestoredPreflightError, RestoredPlanError, CorrectedPreflightError) as exc:
        document = _failed_checkpoint(exc.code)
        _require_host_checkpoint(document)
        return document
    state = _capture(repository_state or live_repository_state, failures)
    metadata = collect_metadata(json_transport)
    candidate = observe_candidate_routes(head_transport, legacy)
    runtime = observe_runtime_routes(head_transport, legacy)
    if historical_result is None:
        historical = assess_historical(runtime_root, model_root, legacy)
    else:
        historical = historical_result
    storage = assess_storage(
        parent,
        repository=base,
        attempt_id=None,
        prefix=prefix,
        historical_roots=(runtime_root, model_root),
        free_bytes=free_bytes,
        filesystem_type=filesystem_type,
    )
    if metadata["status"] != "passed":
        failures.extend(metadata["failures"])
    if candidate["status"] != "passed":
        failures.extend(candidate["failures"])
    if runtime["status"] != "passed":
        failures.extend(runtime["failures"])
    body = (
        int(metadata["binaryBodyBytesAccepted"])
        + int(candidate["bodyBytesAccepted"])
        + int(runtime["bodyBytesAccepted"])
    )
    if body != 0:
        failures.append("payload-body")
    if historical.get("status") != "passed":
        failures.append(str(historical.get("failureCode") or "manifest"))
    if storage["status"] != "passed":
        failures.append(str(storage["failureCode"] or "storage"))
    if state.get("dependenciesUnchanged") is False:
        failures.append("dependency")
    if state.get("payloadInGit") is True:
        failures.append("payload-in-git")
    if state.get("status") == "failed":
        failures.append(str(state.get("failureCode") or "ancestry"))
    mounts = evaluate_mounts([], reuse_runtime=False)
    write_denied = historical_write_denied([{"scope": "historical", "writable": False}])
    if mounts != "ok" or write_denied is not True:
        failures.append("mount")
    failed = _unique([code for code in failures if code and code != "None"])
    status = "passed" if not failed else "failed"
    attempt_id = "not-issued"
    promotion: dict[str, Any] = {"pairs": [], "sameDevice": False}
    cleanup = _empty_cleanup()
    if status == "passed":
        attempt_id = derive_attempt_id(str(plan["planDigest"]), _entropy(entropy))
        issued = assess_storage(
            parent,
            repository=base,
            attempt_id=attempt_id,
            prefix=prefix,
            historical_roots=(runtime_root, model_root),
            free_bytes=free_bytes,
            filesystem_type=filesystem_type,
        )
        try:
            promotion = _promotion_proof(parent, issued["proposedRoots"])
            cleanup = _cleanup_view(
                parent,
                prefix,
                attempt_id,
                issued["proposedRoots"],
                (runtime_root, model_root),
            )
        except (OSError, KeyError, RestoredPreflightError):
            promotion = {"pairs": [], "sameDevice": False}
            cleanup = _empty_cleanup()
        if (
            issued["status"] != "passed"
            or issued["rootsCreated"] is not False
            or promotion["sameDevice"] is not True
            or cleanup["confinedToAttemptPrefix"] is not True
            or cleanup["historicalRootsExcluded"] is not True
            or (parent / prefix).exists()
        ):
            status = "failed"
            failed.append(str(issued.get("failureCode") or "storage"))
            attempt_id = "not-issued"
            issued = dict(issued)
            issued["proposedRoots"] = []
            issued["proposedRootsIssued"] = False
            promotion = {"pairs": [], "sameDevice": False}
        storage = issued
    document = _checkpoint(
        status=status,
        failures=_unique(failed),
        plan=plan,
        repository_state=state,
        metadata=metadata,
        candidate=candidate,
        runtime=runtime,
        historical=historical,
        storage=storage,
        promotion=promotion,
        cleanup=cleanup,
        mounts=mounts,
        attempt_id=attempt_id,
    )
    _require_host_checkpoint(document)
    if write and document["preflightStatus"] == "passed":
        _write_exclusive(_destination(destination), document)
        _write_exclusive(_summary_destination(summary_destination), redacted_summary(document))
    elif write:
        _write_exclusive(_destination(destination), document)
    return document


def live_repository_state() -> dict[str, Any]:
    """Prove this checkout still sits on the merged Track 12K parent."""
    head = _rev("HEAD")
    parent = _rev("HEAD^")
    origin = _rev("origin/main")
    if parent != origin:
        raise RestoredPreflightError("ancestry")
    root = repo_root()
    for relative in ("pyproject.toml", "uv.lock"):
        if (root / relative).read_bytes() != _git_bytes(relative):
            raise RestoredPreflightError("dependency")
    if _tracked_payloads():
        raise RestoredPreflightError("payload-in-git")
    return {
        "authorityCommit": head,
        "authorityParent": parent,
        "dependenciesUnchanged": True,
        "failureCode": None,
        "originMain": origin,
        "payloadInGit": False,
        "status": "passed",
    }


def run_live_preflight(
    parent: Path,
    runtime_root: Path,
    model_root: Path,
    *,
    prefix: str = _PREFIX,
) -> dict[str, Any]:
    """Observe this operator host. The canonical plan record is not modified."""
    legacy = recompute_legacy_authority()
    allowed = _allowed_hosts(legacy)

    def head_transport(url: str) -> HeaderExchange:
        return live_head(url, allowed)

    return run_host_preflight(
        json_transport=live_json,
        head_transport=head_transport,
        parent=parent,
        runtime_root=runtime_root,
        model_root=model_root,
        prefix=prefix,
        write=True,
    )


def redacted_summary(document: Mapping[str, Any]) -> dict[str, Any]:
    """Return the checkpoint without device identity or tmpfiles rule text."""
    summary = json.loads(canonical_dumps(document))
    if not isinstance(summary, dict):
        raise RestoredPreflightError("summary")
    storage = summary.get("storage")
    if isinstance(storage, dict):
        storage.pop("deviceId", None)
        promotion = storage.get("promotion")
        if isinstance(promotion, dict):
            promotion.pop("deviceId", None)
        age = storage.get("ageCleanup")
        if isinstance(age, dict):
            rules = age.get("rules")
            age["ruleCount"] = len(rules) if isinstance(rules, list) else 0
            age["rules"] = []
    summary["signedQueryValuesRedacted"] = True
    summary["signedQueryPersisted"] = False
    _reject_query(summary)
    return summary


def register(commands: Any) -> None:
    """Add the validator and the manual host preflight."""
    for name in VALIDATION:
        commands.add_parser(name)
    host = commands.add_parser(HOST_COMMAND)
    host.add_argument("--parent", required=True)
    host.add_argument("--runtime-cache", required=True)
    host.add_argument("--model-cache", required=True)
    host.add_argument("--prefix", default=_PREFIX)


def handle(command: str, args: Any) -> dict[str, Any]:
    """Validate the canonical record or run the zero-body host preflight."""
    if command == VALIDATION[0]:
        document = load_canonical_preflight()
        return {
            "acquisitionAuthorized": False,
            "attemptId": "not-issued",
            "binaryBodyBytesAccepted": 0,
            "calibrationStatus": "not-approved",
            "comparisonWinner": None,
            "hostEvidenceCommitted": False,
            "identityDigest": document["identityDigest"],
            "operatorApproval": "not-issued",
            "payloadTransferAuthorized": False,
            "planDigest": document["planDigest"],
            "productionReady": False,
            "selectionOutcome": "no-selection",
            "sourceAuthorityDigest": document["sourceAuthorityDigest"],
            "status": "ok",
        }
    if command == HOST_COMMAND:
        document = run_live_preflight(
            Path(args.parent),
            Path(args.runtime_cache),
            Path(args.model_cache),
            prefix=str(args.prefix),
        )
        summary = redacted_summary(document)
        storage = summary.get("storage")
        storage_row = storage if isinstance(storage, dict) else {}
        candidate = document.get("candidateRoutes")
        runtime = document.get("runtimeRoutes")
        historical = document.get("historical")
        revalidation = document.get("runtimeRevalidation")
        promotion = storage_row.get("promotion")
        promotion_row = promotion if isinstance(promotion, dict) else {}
        return {
            "actualFreeBytes": storage_row.get("actualFreeBytes"),
            "attemptConsumed": False,
            "attemptId": document["attemptId"],
            "binaryBodyBytesAccepted": document["binaryBodyBytesAccepted"],
            "candidateRoutes": candidate.get("status")
            if isinstance(candidate, dict)
            else "not-run",
            "checkpointDigest": document["checkpointDigest"],
            "currentState": document["currentState"],
            "failureCodes": list(document["failureCodes"]),
            "freeSpaceStatus": storage_row.get("freeSpaceStatus"),
            "historicalStatus": historical.get("status")
            if isinstance(historical, dict)
            else "not-run",
            "operatorApproval": "not-issued",
            "payloadTransferAuthorized": False,
            "planDigest": document.get("planDigest", "not-issued"),
            "preflightStatus": document["preflightStatus"],
            "proposedRoots": list(storage_row.get("proposedRoots", [])),
            "revalidationStatus": (
                revalidation.get("status") if isinstance(revalidation, dict) else "not-run"
            ),
            "rootsCreated": False,
            "runtimeRoutes": runtime.get("status") if isinstance(runtime, dict) else "not-run",
            "sameDevice": promotion_row.get("sameDevice"),
            "status": "ok" if document["preflightStatus"] == "passed" else "failed",
        }
    raise KeyError(command)


def _endpoint_url(endpoint: Mapping[str, Any]) -> str:
    kind = str(endpoint["kind"])
    url = _ENDPOINT_URLS.get(kind)
    if url is None or urlsplit(url).path != str(endpoint["path"]):
        raise RestoredPreflightError("endpoint")
    return url


def _endpoint_row(kind: str, *, requested: bool, status: int | None, body: bytes) -> dict[str, Any]:
    return {
        "kind": kind,
        "requested": requested,
        "responseBytes": len(body),
        "responseSha256": hashlib.sha256(body).hexdigest() if body else "not-requested",
        "status": status,
    }


def _observation(responses: Mapping[str, JsonExchange]) -> dict[str, Any]:
    ref = _json_object(responses["git-ref"])
    commit = _json_object(responses["git-commit"])
    release = _json_object(responses["release-by-tag"])
    asset = _json_object(responses["exact-asset"])
    ref_object = _mapping(ref.get("object"), "ref")
    tree = _mapping(commit.get("tree"), "tree")
    verification = _mapping(commit.get("verification"), "verification")
    message = commit.get("message")
    if not isinstance(message, str):
        raise RestoredPreflightError("metadata")
    message_bytes = message.encode("utf-8")
    parents = commit.get("parents")
    if not isinstance(parents, list):
        raise RestoredPreflightError("parent")
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise RestoredPreflightError("inventory")
    return {
        "asset": _asset_view(responses["exact-asset"], asset),
        "binaryBodyBytesAccepted": 0,
        "boundedRangePerformed": False,
        "branchLookupUsedAsAuthority": False,
        "commit": {
            "author": _person(commit.get("author")),
            "bytes": len(responses["git-commit"].body),
            "committer": _person(commit.get("committer")),
            "finalUrl": COMMIT_URL,
            "htmlUrl": _clean_url(commit.get("html_url"), "commit"),
            "messageBytes": len(message_bytes),
            "messageSha256": hashlib.sha256(message_bytes).hexdigest(),
            "nodeId": _text(commit.get("node_id"), "commit"),
            "parents": [_parent(item) for item in parents],
            "responseContentType": "application/json",
            "responseSha256": hashlib.sha256(responses["git-commit"].body).hexdigest(),
            "sha": _text(commit.get("sha"), "commit"),
            "status": responses["git-commit"].status,
            "treeSha": _text(tree.get("sha"), "tree"),
            "treeUrl": _clean_url(tree.get("url"), "tree"),
            "url": _clean_url(commit.get("url"), "commit"),
            "verificationReason": _text(verification.get("reason"), "verification"),
            "verificationVerified": _flag(verification.get("verified"), "verification"),
        },
        "gitRef": {
            "bytes": len(responses["git-ref"].body),
            "finalUrl": REF_REQUEST_URL,
            "nodeId": _text(ref.get("node_id"), "ref"),
            "objectSha": _text(ref_object.get("sha"), "ref"),
            "objectType": _text(ref_object.get("type"), "ref"),
            "objectUrl": _clean_url(ref_object.get("url"), "ref"),
            "ref": _text(ref.get("ref"), "ref"),
            "responseContentType": "application/json",
            "responseSha256": hashlib.sha256(responses["git-ref"].body).hexdigest(),
            "status": responses["git-ref"].status,
            "url": _clean_url(ref.get("url"), "ref"),
        },
        "inventory": [
            {
                "id": _integer(item.get("id"), "inventory"),
                "name": _text(item.get("name"), "inventory"),
            }
            for item in assets
            if isinstance(item, Mapping)
        ],
        "octetStreamAcceptSent": False,
        "redirectObserved": False,
        "release": _release_view(responses["release-by-tag"], release),
        "releaseAsset": _release_asset_view(asset),
        "tagObjects": [],
    }


def _asset_agreement(responses: Mapping[str, JsonExchange]) -> dict[str, Any]:
    release = _json_object(responses["release-by-tag"])
    asset = _json_object(responses["exact-asset"])
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise RestoredPreflightError("inventory")
    rows = [item for item in assets if isinstance(item, Mapping)]
    asset_id = _integer(asset.get("id"), "asset")
    name = _text(asset.get("name"), "asset")
    matches = [item for item in rows if item.get("id") == asset_id]
    failures: list[str] = []
    agrees = False
    if len(matches) != 1:
        failures.append("asset-uniqueness")
    else:
        listed = matches[0]
        agrees = all(
            listed.get(key) == asset.get(key)
            for key in ("id", "name", "state", "size", "digest", "content_type")
        )
        if agrees is not True:
            failures.append("asset-conflict")
    name_count = sum(1 for item in rows if item.get("name") == name)
    id_count = sum(1 for item in rows if item.get("id") == asset_id)
    if name_count != 1 or id_count != 1:
        failures.append("asset-uniqueness")
    if asset.get("content_type") != ASSET_CONTENT_TYPE:
        failures.append("content-type")
    browser = asset.get("browser_download_url")
    if not isinstance(browser, str) or _marked(browser):
        failures.append("signed-query")
    elif browser != BROWSER_URL:
        failures.append("browser-url")
    immutable_present = "immutable" in release
    immutable = release.get("immutable")
    if immutable_present and immutable is not False:
        failures.append("immutable")
    observed = {
        "assetId": asset_id,
        "assetName": name,
        "commitSha": _text(_json_object(responses["git-commit"]).get("sha"), "commit"),
        "draft": _flag(release.get("draft"), "draft"),
        "objectSha": _text(
            _mapping(_json_object(responses["git-ref"]).get("object"), "ref").get("sha"), "ref"
        ),
        "objectType": _text(
            _mapping(_json_object(responses["git-ref"]).get("object"), "ref").get("type"),
            "ref",
        ),
        "officialDigest": asset.get("digest") if isinstance(asset.get("digest"), str) else None,
        "prerelease": _flag(release.get("prerelease"), "prerelease"),
        "ref": _text(_json_object(responses["git-ref"]).get("ref"), "ref"),
        "releaseId": _integer(release.get("id"), "release"),
        "size": _integer(asset.get("size"), "asset"),
        "state": _text(asset.get("state"), "asset"),
        "tagName": _text(release.get("tag_name"), "release"),
        "targetCommitish": _text(release.get("target_commitish"), "target"),
        "targetCommitishIsTagAuthority": False,
    }
    return {
        "agrees": agrees and not failures,
        "failures": _unique(failures),
        "idCount": id_count,
        "immutable": False if immutable is not True else True,
        "immutableFieldPresent": immutable_present and immutable is False,
        "nameCount": name_count,
        "observed": observed,
    }


def _asset_view(exchange: JsonExchange, asset: Mapping[str, Any]) -> dict[str, Any]:
    digest = asset.get("digest")
    return {
        "apiUrl": _clean_url(asset.get("url"), "asset"),
        "browserDownloadUrl": _clean_url(asset.get("browser_download_url"), "asset"),
        "bytes": len(exchange.body),
        "contentType": _text(asset.get("content_type"), "asset"),
        "createdAt": _text(asset.get("created_at"), "asset"),
        "digest": digest if isinstance(digest, str) else None,
        "id": _integer(asset.get("id"), "asset"),
        "name": _text(asset.get("name"), "asset"),
        "nodeId": _text(asset.get("node_id"), "asset"),
        "responseContentType": "application/json",
        "responseSha256": hashlib.sha256(exchange.body).hexdigest(),
        "size": _integer(asset.get("size"), "asset"),
        "state": _text(asset.get("state"), "asset"),
        "status": exchange.status,
        "updatedAt": _text(asset.get("updated_at"), "asset"),
    }


def _release_view(exchange: JsonExchange, release: Mapping[str, Any]) -> dict[str, Any]:
    immutable = release.get("immutable")
    return {
        "bytes": len(exchange.body),
        "createdAt": _text(release.get("created_at"), "release"),
        "draft": _flag(release.get("draft"), "draft"),
        "finalUrl": RELEASE_API_URL,
        "htmlUrl": _clean_url(release.get("html_url"), "release"),
        "id": _integer(release.get("id"), "release"),
        "immutable": False if immutable is not True else True,
        "name": _text(release.get("name"), "release"),
        "nodeId": _text(release.get("node_id"), "release"),
        "objectUrl": _clean_url(release.get("url"), "release"),
        "prerelease": _flag(release.get("prerelease"), "prerelease"),
        "publishedAt": _text(release.get("published_at"), "release"),
        "responseContentType": "application/json",
        "responseSha256": hashlib.sha256(exchange.body).hexdigest(),
        "status": exchange.status,
        "tagName": _text(release.get("tag_name"), "release"),
        "targetCommitish": _text(release.get("target_commitish"), "target"),
        "updatedAt": _text(release.get("updated_at"), "release"),
    }


def _release_asset_view(asset: Mapping[str, Any]) -> dict[str, Any]:
    digest = asset.get("digest")
    return {
        "contentType": _text(asset.get("content_type"), "asset"),
        "digest": digest if isinstance(digest, str) else None,
        "id": _integer(asset.get("id"), "asset"),
        "name": _text(asset.get("name"), "asset"),
        "nodeId": _text(asset.get("node_id"), "asset"),
        "size": _integer(asset.get("size"), "asset"),
        "state": _text(asset.get("state"), "asset"),
    }


def _parent(value: object) -> dict[str, str]:
    row = _mapping(value, "parent")
    return {
        "htmlUrl": _clean_url(row.get("html_url"), "parent"),
        "sha": _text(row.get("sha"), "parent"),
        "url": _clean_url(row.get("url"), "parent"),
    }


def _person(value: object) -> dict[str, str]:
    row = _mapping(value, "identity")
    return {
        "date": _text(row.get("date"), "identity"),
        "email": _text(row.get("email"), "identity"),
        "name": _text(row.get("name"), "identity"),
    }


def _checkpoint(
    *,
    status: str,
    failures: list[str],
    plan: Mapping[str, Any],
    repository_state: Mapping[str, Any],
    metadata: Mapping[str, Any],
    candidate: Mapping[str, Any],
    runtime: Mapping[str, Any],
    historical: Mapping[str, Any],
    storage: Mapping[str, Any],
    promotion: Mapping[str, Any],
    cleanup: Mapping[str, Any],
    mounts: str,
    attempt_id: str,
) -> dict[str, Any]:
    stored = dict(storage)
    stored["promotion"] = dict(promotion)
    document: dict[str, Any] = {
        **frozen_authority(),
        "attemptConsumed": False,
        "attemptId": attempt_id,
        "binaryBodyBytesAccepted": 0,
        "candidateRoutes": candidate,
        "cleanup": dict(cleanup),
        "currentState": (
            "awaiting-operator-approval"
            if status == "passed"
            else "preflight-failed-before-approval"
        ),
        "externalRootCreated": False,
        "failureCodes": failures,
        "graphLoaded": False,
        "historical": historical,
        "historicalCandidateMounted": historical.get("historicalCandidateMounted") is True,
        "modelSessionCreated": False,
        "mountDecision": mounts,
        "octetStreamAcceptSent": False,
        "payloadBodyBytesAccepted": int(candidate["bodyBytesAccepted"])
        + int(runtime["bodyBytesAccepted"]),
        "planDigest": plan["planDigest"],
        "preflightStatus": status,
        "recordKind": "restored-source-host-checkpoint",
        "repositoryState": {
            "authorityCommit": repository_state.get("authorityCommit"),
            "authorityParent": repository_state.get("authorityParent"),
            "dependenciesUnchanged": repository_state.get("dependenciesUnchanged") is True,
            "originMain": repository_state.get("originMain"),
            "payloadInGit": repository_state.get("payloadInGit") is True,
            "status": repository_state.get("status", "failed"),
        },
        "rootsCreated": False,
        "runInvoked": False,
        "runtimeRevalidation": metadata,
        "runtimeRoutes": runtime,
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
        "sourceAuthorityDigest": plan["runtimeSource"]["sourceAuthorityDigest"],
        "storage": stored,
    }
    _reject_query(document)
    canonical = assemble_canonical_preflight()
    document["identityDigest"] = canonical["identityDigest"]
    document["checkpointDigest"] = _document_digest(document)
    return document


def _failed_checkpoint(code: str) -> dict[str, Any]:
    document: dict[str, Any] = {
        **frozen_authority(),
        "attemptConsumed": False,
        "attemptId": "not-issued",
        "binaryBodyBytesAccepted": 0,
        "currentState": "blocked-by-unresolved-authority",
        "externalRootCreated": False,
        "failureCodes": [code],
        "graphLoaded": False,
        "historicalCandidateMounted": False,
        "modelSessionCreated": False,
        "octetStreamAcceptSent": False,
        "payloadBodyBytesAccepted": 0,
        "payloadBytesTransferred": 0,
        "preflightStatus": "failed",
        "recordKind": "restored-source-host-checkpoint",
        "rootsCreated": False,
        "runInvoked": False,
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
    }
    document["checkpointDigest"] = _document_digest(document)
    return document


def _require_host_checkpoint(document: Mapping[str, Any]) -> None:
    if document["operatorApproval"] != "not-issued" or document["payloadBytesTransferred"] != 0:
        raise RestoredPreflightError("approval")
    if document["payloadBodyBytesAccepted"] != 0 or document["binaryBodyBytesAccepted"] != 0:
        raise RestoredPreflightError("payload")
    if document["rootsCreated"] is not False or document["externalRootCreated"] is not False:
        raise RestoredPreflightError("root")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise RestoredPreflightError("execution")
    if document["runInvoked"] is not False or document["attemptConsumed"] is not False:
        raise RestoredPreflightError("execution")
    if document["octetStreamAcceptSent"] is not False:
        raise RestoredPreflightError("octet-stream-sent")
    if document["preflightStatus"] == "passed" and document["attemptId"] == "not-issued":
        raise RestoredPreflightError("attempt")
    if document["preflightStatus"] != "passed" and document["attemptId"] != "not-issued":
        raise RestoredPreflightError("attempt")
    _reject_query(document)
    if document["checkpointDigest"] != _document_digest(document):
        raise RestoredPreflightError("digest")


def _promotion_proof(parent: Path, roots: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    parent_device = parent.stat().st_dev
    by_class = {str(row["rootClass"]): Path(str(row["path"])) for row in roots}
    pairs: list[dict[str, Any]] = []
    same = len(by_class) == 4
    for source_name, destination_name in _PROMOTION_PAIRS:
        source = by_class.get(source_name)
        destination = by_class.get(destination_name)
        if source is None or destination is None:
            same = False
            continue
        pair_same = _ancestor_device(source) == _ancestor_device(destination) == parent_device
        same = same and pair_same
        pairs.append(
            {
                "destinationClass": destination_name,
                "sameDevice": pair_same,
                "sourceClass": source_name,
            }
        )
    return {"deviceId": parent_device, "pairs": pairs, "sameDevice": same}


def _cleanup_view(
    parent: Path,
    prefix: str,
    attempt_id: str,
    roots: Sequence[Mapping[str, Any]],
    historical_roots: Sequence[Path],
) -> dict[str, Any]:
    base = parent / prefix / attempt_id
    confined = True
    excluded = True
    for row in roots:
        path = Path(str(row["path"]))
        if not _under(path, base):
            confined = False
        for historical in historical_roots:
            if _under(path, historical) or _under(historical, path):
                excluded = False
    return {
        "cleanupScope": "attempt-root-only",
        "confinedToAttemptPrefix": confined and bool(roots),
        "historicalRootsExcluded": excluded and bool(roots),
        "historicalWriteAuthority": False,
        "includesHistoricalRoots": False,
        "includesPromotedRoots": False,
    }


def _empty_cleanup() -> dict[str, Any]:
    return {
        "cleanupScope": "attempt-root-only",
        "confinedToAttemptPrefix": False,
        "historicalRootsExcluded": False,
        "historicalWriteAuthority": False,
        "includesHistoricalRoots": False,
        "includesPromotedRoots": False,
    }


def _ancestor_device(path: Path) -> int:
    cursor = path
    while not cursor.exists() and cursor != cursor.parent:
        cursor = cursor.parent
    return cursor.stat().st_dev


def _allowed_hosts(authority: Mapping[str, Any]) -> frozenset[str]:
    hosts = {str(urlsplit(str(authority["releasePageUrl"])).hostname or "")}
    for item in authority["evidence"]["routeClasses"]:
        hosts.add(str(item["originHost"]))
        hosts.add(str(item["terminalHost"]))
    for hop in authority["runtimeHops"]["hops"]:
        hosts.add(str(hop["host"]))
    prohibited = {str(host).lower() for host in authority["runtimeHops"]["prohibitedHosts"]}
    return frozenset(host.lower() for host in hosts if host and host.lower() not in prohibited)


def _json_object(exchange: JsonExchange) -> dict[str, Any]:
    loaded = json.loads(exchange.body.decode("utf-8"))
    if not isinstance(loaded, dict):
        raise RestoredPreflightError("metadata")
    return loaded


def _mapping(value: object, code: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise RestoredPreflightError(code)
    return dict(value)


def _text(value: object, code: str) -> str:
    if not isinstance(value, str) or not value:
        raise RestoredPreflightError(code)
    return value


def _integer(value: object, code: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise RestoredPreflightError(code)
    return value


def _flag(value: object, code: str) -> bool:
    if not isinstance(value, bool):
        raise RestoredPreflightError(code)
    return value


def _clean_url(value: object, code: str) -> str:
    text = _text(value, code)
    if _marked(text):
        raise RestoredPreflightError("signed-query")
    parts = urlsplit(text)
    if parts.scheme != "https" or parts.query or parts.fragment or parts.username:
        raise RestoredPreflightError("signed-query")
    return text


def _marked(value: str) -> bool:
    return any(marker in value for marker in _QUERY_MARKERS)


def _document_digest(document: Mapping[str, Any]) -> str:
    body = {key: value for key, value in document.items() if key != "checkpointDigest"}
    return sha256_text(canonical_dumps(body))


def host_checkpoint_digest(document: Mapping[str, Any]) -> str:
    """Digest one host checkpoint. The stored digest field stays outside the body."""
    return _document_digest(document)


def _capture(observer: Observer, failures: list[str]) -> dict[str, Any]:
    try:
        return observer()
    except RestoredPreflightError as exc:
        failures.append(exc.code)
        return {"failureCode": exc.code, "status": "failed"}


def _entropy(source: Callable[[], str] | None) -> str:
    if source is not None:
        return source()
    from secrets import token_hex

    return token_hex(32)


def _destination(destination: Path | None) -> Path:
    return destination if destination is not None else repo_root() / _LOCAL_RECORD


def _summary_destination(destination: Path | None) -> Path:
    return destination if destination is not None else repo_root() / _SUMMARY_RECORD


def _require_prefix(prefix: str) -> None:
    if prefix != _PREFIX or "/" in prefix or prefix in {"", ".", ".."}:
        raise RestoredPreflightError("storage")


def _discard_socket(connection: http.client.HTTPSConnection) -> None:
    sock = connection.sock
    if sock is None:
        return
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        return


def _under(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _unique(values: list[str]) -> list[str]:
    found: list[str] = []
    for value in values:
        if value and value not in found:
            found.append(value)
    return found


def _reject_query(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _QUERY_MARKERS):
        raise RestoredPreflightError("signed-query")


def _reject_canonical(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _QUERY_MARKERS):
        raise RestoredPreflightError("sensitive")
    home = "/" + "home/"
    temporary = "/var" + "/tmp"
    if home in text or temporary in text or "actualFreeBytes" in text or '"deviceId"' in text:
        raise RestoredPreflightError("machine-specific")


def _rev(name: str) -> str:
    completed = subprocess.run(
        ["git", "rev-parse", name],
        cwd=repo_root(),
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise RestoredPreflightError("ancestry")
    return completed.stdout.strip()


def _git_bytes(relative: str) -> bytes:
    completed = subprocess.run(
        ["git", "show", f"HEAD:{relative}"],
        cwd=repo_root(),
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        raise RestoredPreflightError("dependency")
    return completed.stdout


def _tracked_payloads() -> bool:
    completed = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=repo_root(),
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        raise RestoredPreflightError("payload-in-git")
    names = {str(item["path"]) for item in load_plan()["files"]}
    for raw in completed.stdout.split(b"\0"):
        if not raw:
            continue
        text = raw.decode("utf-8")
        if text in names or text.endswith(_PAYLOAD_SUFFIXES) or Path(text).name in names:
            return True
    return False


def _write_exclusive(target: Path, document: Mapping[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    descriptor = os.open(target, flags, 0o600)
    try:
        os.write(descriptor, (canonical_dumps(document) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
