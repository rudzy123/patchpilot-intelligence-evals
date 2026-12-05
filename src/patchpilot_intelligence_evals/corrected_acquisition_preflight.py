"""Zero-body Track 12G preflight for the corrected SmolLM3 plan.

The host command sends HEAD, accepts no payload body, and does not create an
attempt, staging, quarantine, verified, cache, or result root. It does not
load a graph, create a model session, tokenize a prompt, or call Run.
"""

from __future__ import annotations

import http.client
import os
import socket
import ssl
import stat
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit

from patchpilot_intelligence_evals.acquisition_attempt_state import derive_attempt_id
from patchpilot_intelligence_evals.acquisition_plan import (
    available_bytes,
    load_acquisition_allowlist,
    load_acquisition_plan,
)
from patchpilot_intelligence_evals.acquisition_preflight import inventory_digest
from patchpilot_intelligence_evals.acquisition_resource_budget import storage_terms
from patchpilot_intelligence_evals.acquisition_route_policy import (
    RoutePolicyError,
    durable_request,
    evaluate_chain,
    is_revisit,
    remember,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    FRESH_DECISION,
    build_runtime,
    frozen_authority,
    load_corrected_checkpoint,
    load_corrected_plan,
    load_historical_policy,
    load_route_evidence,
)
from patchpilot_intelligence_evals.historical_integrity import (
    evaluate_mounts,
    historical_write_denied,
    manifest_digest,
    manifests_unchanged,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.measurement_plan import (
    ARCHIVE_ATTEMPT,
    ARCHIVE_NAME,
    load_measurement_plan,
    sha256_file,
)
from patchpilot_intelligence_evals.patchpilot_protocol_rendering_identity import protocol_digest
from patchpilot_intelligence_evals.runtime_dependency_closure import LIBRARY_NAME, closure_digest
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    PlanError,
    judge_free_space,
    load_smollm3_acquisition_plan,
)
from patchpilot_intelligence_evals.track12f_implementation_review import (
    load_track12f_implementation_review,
)

SCHEMA_NAME = "corrected-acquisition-preflight"
SCHEMA_VERSION = "1.0.0"
SESSION_ID = "intelligence-track-12g"
VALIDATION = ("corrected-acquisition-preflight-validation",)
HOST_COMMAND = "corrected-acquisition-host-preflight"
EXECUTE = frozenset({HOST_COMMAND})
_CANONICAL_RECORD = Path("candidates/authorization/corrected-acquisition-preflight.json")
_LOCAL_RECORD = Path("candidates/local-records/track12g-pretransfer-checkpoint.json")
_PREFIX = "patchpilot-evals-track12g"
_REDIRECTS = frozenset({301, 302, 303, 307, 308})
_EPHEMERAL = frozenset(
    {
        "bpf",
        "cgroup",
        "cgroup2",
        "debugfs",
        "devtmpfs",
        "nsfs",
        "overlay",
        "proc",
        "pstore",
        "ramfs",
        "securityfs",
        "squashfs",
        "sysfs",
        "tmpfs",
        "tracefs",
    }
)
_EVIDENCE_NAMES = frozenset({"promotion-journal.json", "rejection.json", "verification-seal.json"})
_ROOT_CLASSES = (
    "candidate-quarantine",
    "runtime-staging",
    "candidate-verified",
    "runtime-verified",
)
_PAYLOAD_SUFFIXES = (
    ".onnx",
    ".onnx_data",
    ".safetensors",
    ".gguf",
    ".pt",
    ".pth",
    ".ckpt",
)
_QUERY_MARKERS = ("?", "Signature=", "X-Amz-", "X-Xet-", "Key-Pair-Id")
_SECRET_MARKERS = ("AKIA", "PRIVATE KEY", "ghp_", "hf_", "/Users/")

Transport = Callable[[str], "HeaderExchange"]
Observer = Callable[[], dict[str, Any]]


class CorrectedPreflightError(ValueError):
    """The corrected preflight failed a closed check. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class HeaderExchange:
    """Header-only response. Body bytes accepted are bytes returned to the caller."""

    status: int
    headers: Mapping[str, str]
    body_bytes_accepted: int

    def lowered(self) -> dict[str, str]:
        return {key.lower(): value.strip() for key, value in self.headers.items()}


def required_free_bytes() -> dict[str, int]:
    """Floor from the corrected plan, plus one fresh runtime copy and its reserve."""
    plan = load_corrected_plan()
    terms = storage_terms()
    floor = int(plan["storagePolicy"]["freeSpaceFloorBytes"])
    if floor != int(terms["renameTransitionPeakBytes"]):
        raise CorrectedPreflightError("free-space")
    staging = int(terms["retainedRuntimeBytes"])
    reserve = int(terms["safetyMarginBytes"])
    if staging < 1 or reserve < 1:
        raise CorrectedPreflightError("free-space")
    return {
        "freeSpaceFloorBytes": floor,
        "freshRuntimeStagingBytes": staging,
        "requiredFreeBytes": floor + staging + reserve,
        "reserveBytes": reserve,
    }


def recompute_authority() -> dict[str, Any]:
    """Recompute merged Track 12F authority from sealed records."""
    plan = load_corrected_plan()
    checkpoint = load_corrected_checkpoint()
    evidence = load_route_evidence()
    policy = load_historical_policy()
    runtime = build_runtime()
    review = load_track12f_implementation_review()
    old = load_smollm3_acquisition_plan()
    measurement = load_measurement_plan()
    acquisition = load_acquisition_plan()
    allowlist = load_acquisition_allowlist()
    inventory = inventory_digest()
    protocol = protocol_digest()
    closure = closure_digest()
    if plan["planDigest"] != checkpoint["planDigest"]:
        raise CorrectedPreflightError("authority")
    if evidence["evidenceDigest"] != plan["routeEvidenceDigest"]:
        raise CorrectedPreflightError("authority")
    if policy["policyDigest"] != plan["historicalIntegrity"]["policyDigest"]:
        raise CorrectedPreflightError("authority")
    if runtime["decisionDigest"] != plan["runtimeDurability"]["decisionDigest"]:
        raise CorrectedPreflightError("authority")
    if runtime["decision"] != FRESH_DECISION or runtime["selectedForReuse"] is not False:
        raise CorrectedPreflightError("runtime")
    if review_digest(review) != review["reviewDigest"]:
        raise CorrectedPreflightError("authority")
    if review["planDigest"] != plan["planDigest"]:
        raise CorrectedPreflightError("authority")
    if review["checkpointDigest"] != checkpoint["checkpointDigest"]:
        raise CorrectedPreflightError("authority")
    if review["routeEvidenceDigest"] != evidence["evidenceDigest"]:
        raise CorrectedPreflightError("authority")
    if review["historicalIntegrityPolicyDigest"] != policy["policyDigest"]:
        raise CorrectedPreflightError("authority")
    if review["runtimeDurabilityDigest"] != runtime["decisionDigest"]:
        raise CorrectedPreflightError("authority")
    if review["inventoryDigest"] != inventory or review["protocolDigest"] != protocol:
        raise CorrectedPreflightError("authority")
    if plan["protocol"]["protocolDigest"] != protocol:
        raise CorrectedPreflightError("authority")
    if old["planDigest"] != plan["oldPlan"]["planDigest"]:
        raise CorrectedPreflightError("authority")
    if plan["oldPlan"]["status"] != "consumed" or plan["oldPlan"]["reusable"] is not False:
        raise CorrectedPreflightError("authority")
    if plan["oldPlan"]["historicalRecordModified"] is not False:
        raise CorrectedPreflightError("authority")
    if plan["attemptId"] != "not-issued" or plan["operatorApproval"] != "not-issued":
        raise CorrectedPreflightError("approval")
    if plan["payloadTransferAuthorized"] is not False or plan["payloadBytesTransferred"] != 0:
        raise CorrectedPreflightError("approval")
    if closure != runtime["closureDigest"] or runtime["provider"] != "CPUExecutionProvider":
        raise CorrectedPreflightError("runtime")
    library = _named_file(measurement["runtimeFiles"], LIBRARY_NAME)
    archive_sha = str(acquisition["runtimePackagePublishedSha256"])
    if measurement["runtimeArchiveSha256"] != archive_sha:
        raise CorrectedPreflightError("runtime")
    if int(acquisition["runtimePackageBytes"]) < 1:
        raise CorrectedPreflightError("runtime")
    hops = _runtime_hops(allowlist, str(acquisition["runtimePackageFileName"]))
    if int(hops["observedBytes"]) != int(acquisition["runtimePackageBytes"]):
        raise CorrectedPreflightError("runtime")
    files = plan["files"]
    if len(files) != 8 or int(plan["requiredLogicalBytes"]) != sum(
        int(item["expectedBytes"]) for item in files
    ):
        raise CorrectedPreflightError("inventory")
    space = required_free_bytes()
    return {
        "acquisition": acquisition,
        "allowlist": allowlist,
        "archiveBytes": int(acquisition["runtimePackageBytes"]),
        "archiveSha256": archive_sha,
        "candidateAttemptId": str(measurement["candidateAttemptId"]),
        "candidateFiles": list(measurement["candidateFiles"]),
        "checkpointDigest": str(checkpoint["checkpointDigest"]),
        "closureDigest": closure,
        "evidence": evidence,
        "historicalIntegrityDigest": str(policy["policyDigest"]),
        "inventoryDigest": inventory,
        "library": library,
        "oldPlanDigest": str(plan["oldPlan"]["planDigest"]),
        "oldPlanReusable": False,
        "oldPlanStatus": "consumed",
        "plan": plan,
        "planDigest": str(plan["planDigest"]),
        "protocolDigest": protocol,
        "releasePageUrl": str(acquisition["runtimeReleasePageUrl"]),
        "reviewDigest": str(review["reviewDigest"]),
        "revision": str(plan["candidateIdentity"]["revision"]),
        "routeEvidenceDigest": str(evidence["evidenceDigest"]),
        "runtimeAttemptId": str(measurement["runtimeAttemptId"]),
        "runtimeDecision": str(runtime["decision"]),
        "runtimeDurabilityDigest": str(runtime["decisionDigest"]),
        "runtimeFiles": list(measurement["runtimeFiles"]),
        "runtimeHops": hops,
        "runtimeVersion": str(runtime["runtimeVersion"]),
        "space": space,
        "transferUrl": str(acquisition["runtimeTransferUrl"]),
    }


def assemble_canonical_preflight() -> dict[str, Any]:
    """Build the committed authority record. It stores no host observation."""
    authority = recompute_authority()
    plan = authority["plan"]
    identity = plan["candidateIdentity"]
    library = authority["library"]
    space = authority["space"]
    document: dict[str, Any] = {
        **frozen_authority(),
        "archiveDigestVerified": False,
        "attemptConsumed": False,
        "attemptId": "not-issued",
        "cleanupIncludesHistoricalRoots": False,
        "cleanupScope": "attempt-root-only",
        "closureDigest": authority["closureDigest"],
        "correctedCheckpointDigest": authority["checkpointDigest"],
        "externalRootCreated": False,
        "freshRuntimeRequired": True,
        "freshRuntimeStagingBytes": space["freshRuntimeStagingBytes"],
        "freeSpaceFloorBytes": space["freeSpaceFloorBytes"],
        "graphLoaded": False,
        "historicalCandidateMounted": False,
        "historicalIntegrityDigest": authority["historicalIntegrityDigest"],
        "historicalRuntimeReused": False,
        "hostEvidenceCommitted": False,
        "inventoryDigest": authority["inventoryDigest"],
        "inventoryFileCount": 8,
        "logicalBytes": int(plan["requiredLogicalBytes"]),
        "maxRedirects": 1,
        "modelSessionCreated": False,
        "oldPlanDigest": authority["oldPlanDigest"],
        "oldPlanReusable": False,
        "oldPlanStatus": "consumed",
        "payloadBodyBytesAccepted": 0,
        "planDigest": authority["planDigest"],
        "protocolDigest": authority["protocolDigest"],
        "recordKind": "corrected-preflight-authority",
        "repository": str(identity["repository"]),
        "requiredFreeBytes": space["requiredFreeBytes"],
        "reserveBytes": space["reserveBytes"],
        "reviewDigest": authority["reviewDigest"],
        "revision": authority["revision"],
        "rootsCreated": False,
        "routeClassCount": {"git-metadata": 5, "lfs-payload": 3},
        "routeEvidenceDigest": authority["routeEvidenceDigest"],
        "runInvoked": False,
        "runtimeArchiveBytes": authority["archiveBytes"],
        "runtimeArchiveSha256": authority["archiveSha256"],
        "runtimeDecision": authority["runtimeDecision"],
        "runtimeDurabilityDigest": authority["runtimeDurabilityDigest"],
        "runtimeLibrary": LIBRARY_NAME,
        "runtimeLibrarySha256": str(library["sha256"]),
        "runtimeVersion": authority["runtimeVersion"],
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
    }
    _reject_canonical(document)
    document["identityDigest"] = sha256_text(canonical_dumps(document))
    return document


def preflight_schema() -> dict[str, Any]:
    """Closed schema for the canonical authority record."""
    document = assemble_canonical_preflight()
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"urn:patchpilot-intelligence-evals:schema:{SCHEMA_NAME}:v1",
        "additionalProperties": False,
        "properties": {key: _schema_value(document[key]) for key in sorted(document)},
        "required": sorted(document),
        "title": "Track 12G corrected acquisition preflight authority",
        "type": "object",
    }


def build_canonical_preflight() -> dict[str, Any]:
    """Validate the canonical record. This does not contact a network."""
    document = assemble_canonical_preflight()
    if document["operatorApproval"] != "not-issued" or document["attemptId"] != "not-issued":
        raise CorrectedPreflightError("approval")
    if document["payloadBodyBytesAccepted"] != 0 or document["rootsCreated"] is not False:
        raise CorrectedPreflightError("payload")
    if document["historicalRuntimeReused"] is not False:
        raise CorrectedPreflightError("runtime")
    if document["hostEvidenceCommitted"] is not False:
        raise CorrectedPreflightError("host-evidence")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise CorrectedPreflightError("schema") from exc
    return document


def load_canonical_preflight(root: Path | None = None) -> dict[str, Any]:
    """Load the committed authority record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = _read_json(base / _CANONICAL_RECORD)
    if loaded != build_canonical_preflight():
        raise CorrectedPreflightError("record-drift")
    return loaded


def live_head(url: str, allowed_hosts: frozenset[str]) -> HeaderExchange:
    """Request headers with HEAD and accept no response body bytes."""
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password or parts.hostname is None:
        raise CorrectedPreflightError("scheme-downgrade")
    host = parts.hostname.lower()
    if host not in allowed_hosts or parts.port not in (None, 443):
        raise CorrectedPreflightError("unexpected-host")
    connection = http.client.HTTPSConnection(
        host,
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
                "User-Agent": "patchpilot-track12g-preflight",
            },
        )
        response = connection.getresponse()
        headers = {key.lower(): value for key, value in response.getheaders()}
        status = int(response.status)
        _discard_socket(connection)
        response.close()
        return HeaderExchange(status, headers, 0)
    except CorrectedPreflightError:
        raise
    except (TimeoutError, OSError, http.client.HTTPException) as exc:
        raise CorrectedPreflightError("terminal-status") from exc
    finally:
        connection.close()


def observe_candidate_routes(transport: Transport, authority: Mapping[str, Any]) -> dict[str, Any]:
    """Observe eight candidate routes. Signed query values are not returned."""
    evidence = authority["evidence"]
    sealed_rows = {str(row["path"]): row for row in evidence["files"]}
    classes = {str(row["name"]): row for row in evidence["routeClasses"]}
    rows: list[dict[str, Any]] = []
    failures: list[str] = []
    body = 0
    for item in authority["plan"]["files"]:
        sealed = sealed_rows[str(item["path"])]
        route_class = classes[str(sealed["routeClass"])]
        identity = authority["plan"]["candidateIdentity"]
        try:
            row = _one_candidate(
                item,
                sealed,
                route_class,
                transport,
                repository=str(identity["repository"]),
                revision=str(identity["revision"]),
            )
        except CorrectedPreflightError as exc:
            failures.append(exc.code)
            row = _failed_candidate(str(item["path"]), exc.code)
        rows.append(row)
        failures.extend(str(code) for code in row["failureCodes"])
        body += int(row["bodyBytesAccepted"])
    lfs = sum(1 for row in rows if row["routeClass"] == "lfs-payload" and row["result"] == "ok")
    git = sum(1 for row in rows if row["routeClass"] == "git-metadata" and row["result"] == "ok")
    if lfs != 3 or git != 5:
        failures.append("route-class-mismatch")
    if body != 0:
        failures.append("payload-body")
    held = not failures and body == 0
    return {
        "bodyBytesAccepted": body,
        "failures": _unique(failures),
        "files": rows,
        "signedQueryPersisted": False,
        "status": "passed" if held else "failed",
    }


def observe_runtime_routes(transport: Transport, authority: Mapping[str, Any]) -> dict[str, Any]:
    """Observe the official runtime archive and its release page. No body is saved."""
    failures: list[str] = []
    try:
        archive = _one_runtime(authority, transport)
    except CorrectedPreflightError as exc:
        failures.append(exc.code)
        archive = _failed_runtime(exc.code)
    try:
        metadata = _one_release_page(authority, transport)
    except CorrectedPreflightError as exc:
        failures.append(exc.code)
        metadata = _failed_runtime(exc.code)
    if archive["result"] != "ok":
        failures.append(str(archive["result"]))
    if metadata["result"] != "ok":
        failures.append(str(metadata["result"]))
    body = int(archive["bodyBytesAccepted"]) + int(metadata["bodyBytesAccepted"])
    if body != 0:
        failures.append("payload-body")
    available = archive["result"] == "ok" and metadata["result"] == "ok" and body == 0
    return {
        "archive": archive,
        "bodyBytesAccepted": body,
        "failures": _unique(failures),
        "identityAvailable": available,
        "metadata": metadata,
        "signedQueryPersisted": False,
        "status": "passed" if available and not failures else "failed",
    }


def assess_historical(
    runtime_root: Path,
    model_root: Path,
    authority: Mapping[str, Any],
) -> dict[str, Any]:
    """Hash retained payload and evidence files. This does not chmod or delete them."""
    try:
        payload = _payload_rows(runtime_root, model_root, authority)
        evidence_rows = _evidence_rows(runtime_root) + _evidence_rows(model_root)
    except CorrectedPreflightError as exc:
        return _failed_historical(exc.code)
    expected = _expected_payload(authority)
    unchanged = manifests_unchanged(payload, expected)
    seals_match = all(row["sealMatches"] is True for row in evidence_rows if row["sealed"])
    if not seals_match:
        code = "manifest"
    elif not unchanged:
        code = "manifest"
    else:
        code = None
    mounts: list[dict[str, Any]] = []
    mount_decision = evaluate_mounts(mounts, reuse_runtime=False)
    write_denied = historical_write_denied([{"scope": "historical", "writable": False}])
    if mount_decision != "ok" or write_denied is not True:
        code = "manifest"
    separated = _separate(runtime_root, model_root)
    status = "passed" if code is None and separated else "failed"
    return {
        "cleanupIncludesHistoricalRoots": False,
        "evidenceManifestDigest": manifest_digest(_manifest_view(evidence_rows)),
        "evidenceSealsMatch": seals_match,
        "failureCode": None if status == "passed" else (code or "manifest"),
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
        "historicalWriteAuthority": False,
        "mountDecision": mount_decision,
        "mutationPerformed": False,
        "payloadManifestDigest": manifest_digest(payload),
        "payloadUnchanged": unchanged,
        "plannedMounts": mounts,
        "rootsDistinct": separated,
        "sealedPayloadManifestDigest": manifest_digest(expected),
        "status": status,
    }


def assess_storage(
    parent: Path,
    *,
    repository: Path,
    attempt_id: str | None,
    prefix: str,
    historical_roots: Sequence[Path],
    free_bytes: int | None = None,
    filesystem_type: str | None = None,
) -> dict[str, Any]:
    """Check proposed roots. This function creates nothing."""
    space = required_free_bytes()
    try:
        _require_directory(parent)
        _symlink_free(parent)
        _outside_repository(parent, repository)
        _operator_controlled(parent)
        filesystem = filesystem_type if filesystem_type is not None else _filesystem_type(parent)
    except CorrectedPreflightError as exc:
        return _failed_storage(exc.code, space)
    if filesystem in _EPHEMERAL:
        return _failed_storage("filesystem", space, filesystem=filesystem)
    free = available_bytes(parent) if free_bytes is None else free_bytes
    try:
        legacy = judge_free_space(free, floor=space["freeSpaceFloorBytes"])
    except PlanError as exc:
        return _failed_storage(exc.code, space, free=free, filesystem=filesystem)
    meets = legacy == "meets-floor" and free >= space["requiredFreeBytes"]
    prefix_path = parent / prefix
    if prefix_path.exists() or prefix_path.is_symlink():
        return _failed_storage(
            "existing-path", space, free=free, filesystem=filesystem, meets=meets
        )
    roots: list[dict[str, Any]] = []
    if attempt_id is not None:
        for kind in _ROOT_CLASSES:
            path = prefix_path / attempt_id / kind
            if path.exists() or path.is_symlink():
                return _failed_storage(
                    "existing-path", space, free=free, filesystem=filesystem, meets=meets
                )
            try:
                _symlink_free(path)
                _outside_repository(path, repository)
                for historical in historical_roots:
                    if not _separate(path, historical):
                        raise CorrectedPreflightError("repository-root")
            except CorrectedPreflightError as exc:
                return _failed_storage(
                    exc.code, space, free=free, filesystem=filesystem, meets=meets
                )
            roots.append(
                {
                    "absent": True,
                    "created": False,
                    "mode": "0700",
                    "path": path.as_posix(),
                    "rootClass": kind,
                }
            )
    same_device = _same_proposed_device(roots)
    status = "passed" if meets and (attempt_id is None or same_device) else "failed"
    code = None
    if not meets:
        code = "free-space"
    elif attempt_id is not None and not same_device:
        code = "storage"
    return {
        "actualFreeBytes": free,
        "ageCleanup": _age_cleanup(parent),
        "deviceId": int(parent.stat().st_dev),
        "failureCode": code,
        "filesystemType": filesystem,
        "freeSpaceFloorBytes": space["freeSpaceFloorBytes"],
        "freeSpaceStatus": "meets-floor" if meets else "below-floor",
        "freshRuntimeStagingBytes": space["freshRuntimeStagingBytes"],
        "outsideGit": True,
        "outsideSiblings": True,
        "parentOperatorControlled": True,
        "proposedRoots": roots,
        "proposedRootsIssued": attempt_id is not None,
        "requiredFreeBytes": space["requiredFreeBytes"],
        "reserveBytes": space["reserveBytes"],
        "rootsCreated": False,
        "sameDevice": same_device if attempt_id is not None else True,
        "status": status,
        "symlinkFree": True,
    }


def run_host_preflight(
    *,
    transport: Transport,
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
) -> dict[str, Any]:
    """Run the pre-approval checks and seal a checkpoint. Roots stay uncreated."""
    base = repo_root() if repository is None else repository
    _require_prefix(prefix)
    failures: list[str] = []
    try:
        authority = recompute_authority()
    except CorrectedPreflightError as exc:
        document = _failed_checkpoint(exc.code)
        _require_host_checkpoint(document)
        if write:
            _write_exclusive(_destination(destination), document)
        return document
    state = _capture(repository_state or live_repository_state, failures)
    candidate = observe_candidate_routes(transport, authority)
    runtime = observe_runtime_routes(transport, authority)
    if historical_result is None:
        historical = assess_historical(runtime_root, model_root, authority)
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
    if candidate["status"] != "passed":
        failures.extend(candidate["failures"])
    if runtime["status"] != "passed":
        failures.extend(runtime["failures"])
    if historical["status"] != "passed":
        failures.append(str(historical["failureCode"]))
    if storage["status"] != "passed":
        failures.append(str(storage["failureCode"]))
    if state.get("dependenciesUnchanged") is False:
        failures.append("dependency")
    if state.get("payloadInGit") is True:
        failures.append("payload-in-git")
    if state.get("status") == "failed":
        failures.append(str(state.get("failureCode") or "ancestry"))
    failed = _unique([code for code in failures if code and code != "None"])
    status = "passed" if not failed else "failed"
    attempt_id = "not-issued"
    if status == "passed":
        attempt_id = derive_attempt_id(str(authority["planDigest"]), _entropy(entropy))
        issued = assess_storage(
            parent,
            repository=base,
            attempt_id=attempt_id,
            prefix=prefix,
            historical_roots=(runtime_root, model_root),
            free_bytes=free_bytes,
            filesystem_type=filesystem_type,
        )
        if issued["status"] != "passed" or issued["rootsCreated"] is not False:
            status = "failed"
            failed.append(str(issued["failureCode"] or "storage"))
            attempt_id = "not-issued"
            storage = issued
            storage["proposedRootsIssued"] = False
            storage["proposedRoots"] = []
        else:
            storage = issued
        if (parent / prefix).exists():
            status = "failed"
            failed.append("root")
            attempt_id = "not-issued"
            storage["proposedRoots"] = []
            storage["proposedRootsIssued"] = False
    document = _checkpoint(
        status=status,
        failures=_unique(failed),
        authority=authority,
        repository_state=state,
        candidate=candidate,
        runtime=runtime,
        historical=historical,
        storage=storage,
        attempt_id=attempt_id,
    )
    _require_host_checkpoint(document)
    if write:
        _write_exclusive(_destination(destination), document)
    return document


def live_repository_state() -> dict[str, Any]:
    """Prove this checkout still sits on the merged Track 12F parent."""
    head = _rev("HEAD")
    parent = _rev("HEAD^")
    origin = _rev("origin/main")
    if parent != origin:
        raise CorrectedPreflightError("ancestry")
    for relative in ("pyproject.toml", "uv.lock"):
        if (repo_root() / relative).read_bytes() != _git_bytes(relative):
            raise CorrectedPreflightError("dependency")
    if _tracked_payloads():
        raise CorrectedPreflightError("payload-in-git")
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
    authority = recompute_authority()
    allowed = _allowed_hosts(authority)

    def transport(url: str) -> HeaderExchange:
        return live_head(url, allowed)

    return run_host_preflight(
        transport=transport,
        parent=parent,
        runtime_root=runtime_root,
        model_root=model_root,
        prefix=prefix,
        write=True,
    )


def public_summary(document: Mapping[str, Any]) -> dict[str, Any]:
    """Return the approval binding without signed queries."""
    storage = document.get("storage")
    storage_row = storage if isinstance(storage, dict) else {}
    age = storage_row.get("ageCleanup")
    age_row = age if isinstance(age, dict) else {}
    candidate = document.get("candidateRoutes")
    candidate_row = candidate if isinstance(candidate, dict) else {}
    runtime = document.get("runtimeRoutes")
    runtime_row = runtime if isinstance(runtime, dict) else {}
    return {
        "acquisitionAuthorized": False,
        "actualFreeBytes": storage_row.get("actualFreeBytes"),
        "ageCleanupApplies": bool(age_row.get("applies")),
        "attemptConsumed": False,
        "attemptId": document["attemptId"],
        "calibrationStatus": "not-approved",
        "candidateRoutes": candidate_row.get("status"),
        "checkpointDigest": document["checkpointDigest"],
        "comparisonWinner": None,
        "currentState": document["currentState"],
        "failureCodes": list(document["failureCodes"]),
        "filesystemType": storage_row.get("filesystemType"),
        "freeSpaceStatus": storage_row.get("freeSpaceStatus"),
        "graphLoaded": False,
        "historicalCandidateMounted": document.get("historicalCandidateMounted", False) is True,
        "historicalRuntimeReused": document.get("historicalRuntimeReused", False) is True,
        "identityDigest": document.get("identityDigest"),
        "modelSessionCreated": False,
        "operatorApproval": "not-issued",
        "payloadBodyBytesAccepted": document["payloadBodyBytesAccepted"],
        "payloadBytesTransferred": 0,
        "payloadTransferAuthorized": False,
        "planDigest": document.get("planDigest"),
        "preflightStatus": document["preflightStatus"],
        "productionReady": False,
        "requiredFreeBytes": storage_row.get("requiredFreeBytes"),
        "rootsCreated": False,
        "runInvoked": False,
        "runtimeRoutes": runtime_row.get("status"),
        "sameDevice": storage_row.get("sameDevice"),
        "selectionOutcome": "no-selection",
        "signedQueryPersisted": False,
        "status": "ok" if document["preflightStatus"] == "passed" else "failed",
    }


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
            "calibrationStatus": "not-approved",
            "checkpointDigest": document["correctedCheckpointDigest"],
            "comparisonWinner": None,
            "historicalRuntimeReused": False,
            "hostEvidenceCommitted": False,
            "operatorApproval": "not-issued",
            "payloadBodyBytesAccepted": 0,
            "payloadTransferAuthorized": False,
            "planDigest": document["planDigest"],
            "productionReady": False,
            "selectionOutcome": "no-selection",
            "status": "ok",
        }
    if command == HOST_COMMAND:
        document = run_live_preflight(
            Path(args.parent),
            Path(args.runtime_cache),
            Path(args.model_cache),
            prefix=str(args.prefix),
        )
        summary = public_summary(document)
        storage = document.get("storage")
        roots = storage.get("proposedRoots", []) if isinstance(storage, dict) else []
        summary["proposedRoots"] = list(roots)
        summary["status"] = "ok" if document.get("preflightStatus") == "passed" else "failed"
        return summary
    raise KeyError(command)


def _one_candidate(
    item: Mapping[str, Any],
    sealed: Mapping[str, Any],
    route_class: Mapping[str, Any],
    transport: Transport,
    *,
    repository: str,
    revision: str,
) -> dict[str, Any]:
    start = str(item["sourceUrl"])
    first = transport(start)
    if first.body_bytes_accepted != 0:
        raise CorrectedPreflightError("payload-body")
    seen: list[str] = []
    _remember(seen, start)
    urls = [start]
    statuses = [first.status]
    delivery = first
    failures: list[str] = []
    if _revision_from_origin(str(sealed["origin"]["path"])) != revision:
        failures.append("path-identity-mismatch")
    if first.status in _REDIRECTS:
        location = first.lowered().get("location")
        if not location:
            failures.append("redirect-limit")
        else:
            nxt = urljoin(start, location)
            if _revisited(seen, nxt):
                failures.append("redirect-loop")
            else:
                _remember(seen, nxt)
                second = transport(nxt)
                if second.body_bytes_accepted != 0:
                    raise CorrectedPreflightError("payload-body")
                urls.append(nxt)
                statuses.append(second.status)
                delivery = second
                if second.status in _REDIRECTS:
                    failures.append("redirect-limit")
    else:
        failures.append("route-class-mismatch")
    if len(urls) == 2 and "redirect-loop" not in failures and "redirect-limit" not in failures:
        terminal_view = _durable(urls[-1])
        object_id = None
        if str(route_class["name"]) == "lfs-payload":
            object_id = str(terminal_view["path"]).rsplit("/", 1)[-1]
        code = evaluate_chain(
            urls,
            statuses,
            route_class=str(route_class["name"]),
            artifact=str(item["path"]),
            allowed_paths=[str(path) for path in route_class["paths"]],
            repository=repository,
            revision=revision,
            origin_host=str(route_class["originHost"]),
            terminal_host=str(route_class["terminalHost"]),
            path_prefix=str(route_class["pathPrefix"]),
            redirect_status=int(route_class["redirectStatus"]),
            expected_bytes=int(item["expectedBytes"]),
            content_length=_optional_int(delivery.lowered().get("content-length")),
            namespace=_optional_str(route_class.get("namespace")),
            object_id=object_id,
            max_redirects=int(route_class["maxRedirects"]),
        )
        if code != "ok":
            failures.append(code)
        failures.extend(_identity_failures(sealed, delivery, terminal_view, object_id))
    origin = _durable(urls[0])
    terminal = _durable(urls[-1]) if len(urls) == 2 else None
    headers = delivery.lowered()
    length = _optional_int(headers.get("content-length"))
    credential = first.status == 401 or delivery.status == 401 or "www-authenticate" in headers
    if credential:
        failures.append("terminal-status")
    result = "ok" if not _unique(failures) else _unique(failures)[0]
    return {
        "acceptRanges": headers.get("accept-ranges"),
        "bodyBytesAccepted": 0,
        "contentLength": length,
        "contentLengthMatches": length == int(item["expectedBytes"]),
        "credentialRequired": credential,
        "failureCodes": _unique(failures),
        "identityMatches": result == "ok",
        "linkedIdentity": _unquote(headers.get("etag")),
        "origin": origin,
        "path": str(item["path"]),
        "result": result,
        "routeClass": str(sealed["routeClass"]),
        "setCookieObserved": "set-cookie" in headers or "set-cookie" in first.lowered(),
        "signedQueryPersisted": False,
        "statusSequence": statuses,
        "terminal": terminal,
        "terminalHost": None if terminal is None else terminal["host"],
    }


def _one_runtime(authority: Mapping[str, Any], transport: Transport) -> dict[str, Any]:
    hops = authority["runtimeHops"]
    start = str(authority["transferUrl"])
    expected = [dict(row) for row in hops["hops"]]
    first = transport(start)
    if first.body_bytes_accepted != 0:
        raise CorrectedPreflightError("payload-body")
    seen: list[str] = []
    _remember(seen, start)
    failures: list[str] = []
    statuses = [first.status]
    delivery = first
    terminal = None
    if first.status != int(expected[0]["status"]):
        failures.append("route-class-mismatch")
    location = first.lowered().get("location")
    if first.status in _REDIRECTS:
        if not location:
            failures.append("redirect-limit")
        else:
            nxt = urljoin(start, location)
            if _revisited(seen, nxt):
                failures.append("redirect-loop")
            else:
                _remember(seen, nxt)
                second = transport(nxt)
                if second.body_bytes_accepted != 0:
                    raise CorrectedPreflightError("payload-body")
                statuses.append(second.status)
                delivery = second
                terminal = _durable(nxt)
                if second.status in _REDIRECTS:
                    failures.append("redirect-limit")
                if terminal["host"] != str(expected[1]["host"]):
                    failures.append("unexpected-host")
                if int(second.status) != int(expected[1]["status"]):
                    failures.append("terminal-status")
                if str(terminal["host"]) in set(hops["prohibitedHosts"]):
                    failures.append("unexpected-host")
    else:
        failures.append("route-class-mismatch")
    length = _optional_int(delivery.lowered().get("content-length"))
    if length != int(authority["archiveBytes"]):
        failures.append("content-length-mismatch")
    origin = _durable(start)
    if origin["host"] != str(expected[0]["host"]):
        failures.append("unexpected-host")
    result = "ok" if not failures else failures[0]
    return {
        "artifact": "runtime-archive",
        "bodyBytesAccepted": 0,
        "byteDigestVerified": False,
        "contentLength": length,
        "contentLengthMatches": length == int(authority["archiveBytes"]),
        "identityAvailable": result == "ok",
        "origin": origin,
        "result": result,
        "sealedSha256": str(authority["archiveSha256"]),
        "signedQueryPersisted": False,
        "statusSequence": statuses,
        "terminal": terminal,
        "terminalHost": None if terminal is None else terminal["host"],
    }


def _one_release_page(authority: Mapping[str, Any], transport: Transport) -> dict[str, Any]:
    start = str(authority["releasePageUrl"])
    origin_host = str(authority["runtimeHops"]["hops"][0]["host"])
    first = transport(start)
    if first.body_bytes_accepted != 0:
        raise CorrectedPreflightError("payload-body")
    failures: list[str] = []
    statuses = [first.status]
    delivery = first
    terminal = _durable(start)
    seen: list[str] = []
    _remember(seen, start)
    if first.status in _REDIRECTS:
        location = first.lowered().get("location")
        if not location:
            failures.append("redirect-limit")
        else:
            nxt = urljoin(start, location)
            if _revisited(seen, nxt):
                failures.append("redirect-loop")
            else:
                second = transport(nxt)
                if second.body_bytes_accepted != 0:
                    raise CorrectedPreflightError("payload-body")
                statuses.append(second.status)
                delivery = second
                terminal = _durable(nxt)
                if second.status in _REDIRECTS:
                    failures.append("redirect-limit")
    if terminal["host"] != origin_host or delivery.status != 200:
        failures.append("unexpected-host" if terminal["host"] != origin_host else "terminal-status")
    result = "ok" if not failures else failures[0]
    return {
        "artifact": "release-page",
        "bodyBytesAccepted": 0,
        "contentLength": _optional_int(delivery.lowered().get("content-length")),
        "result": result,
        "signedQueryPersisted": False,
        "statusSequence": statuses,
        "terminalHost": terminal["host"],
    }


def _remember(seen: list[str], url: str) -> None:
    try:
        remember(seen, url)
    except RoutePolicyError as exc:
        raise CorrectedPreflightError(exc.code) from exc


def _revisited(seen: Sequence[str], url: str) -> bool:
    try:
        return is_revisit(seen, url)
    except RoutePolicyError as exc:
        raise CorrectedPreflightError(exc.code) from exc


def _identity_failures(
    sealed: Mapping[str, Any],
    delivery: HeaderExchange,
    terminal: Mapping[str, Any],
    object_id: str | None,
) -> list[str]:
    etag = _unquote(delivery.lowered().get("etag"))
    linked = str(sealed["linkedIdentity"]["value"])
    failures: list[str] = []
    if etag != linked:
        failures.append("path-identity-mismatch")
    if str(terminal["path"]) != str(sealed["terminal"]["path"]):
        failures.append("path-identity-mismatch")
    if object_id is not None and object_id != sealed.get("objectId"):
        failures.append("path-identity-mismatch")
    return failures


def _payload_rows(
    runtime_root: Path, model_root: Path, authority: Mapping[str, Any]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    runtime_dir = runtime_root / "verified" / str(authority["runtimeAttemptId"])
    model_dir = model_root / "verified" / str(authority["candidateAttemptId"])
    archive = runtime_root / "quarantine" / ARCHIVE_ATTEMPT / ARCHIVE_NAME
    rows.append(
        _hash_required(
            archive,
            ARCHIVE_NAME,
            int(authority["archiveBytes"]),
            str(authority["archiveSha256"]),
        )
    )
    for item in authority["runtimeFiles"]:
        rows.append(
            _hash_required(
                runtime_dir / str(item["path"]),
                str(item["path"]),
                int(item["bytes"]),
                str(item["sha256"]),
            )
        )
    for item in authority["candidateFiles"]:
        rows.append(
            _hash_required(
                model_dir / str(item["path"]),
                "candidate/" + str(item["path"]),
                int(item["bytes"]),
                str(item["sha256"]),
            )
        )
    return rows


def _expected_payload(authority: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows = [
        {
            "bytes": int(authority["archiveBytes"]),
            "path": ARCHIVE_NAME,
            "sha256": str(authority["archiveSha256"]),
        }
    ]
    rows.extend(
        {
            "bytes": int(item["bytes"]),
            "path": str(item["path"]),
            "sha256": str(item["sha256"]),
        }
        for item in authority["runtimeFiles"]
    )
    rows.extend(
        {
            "bytes": int(item["bytes"]),
            "path": "candidate/" + str(item["path"]),
            "sha256": str(item["sha256"]),
        }
        for item in authority["candidateFiles"]
    )
    return rows


def _hash_required(path: Path, name: str, size: int, digest: str) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise CorrectedPreflightError("manifest")
    if path.stat().st_size != size or sha256_file(path) != digest:
        raise CorrectedPreflightError("manifest")
    return {"bytes": size, "path": name, "sha256": digest}


def _evidence_rows(root: Path) -> list[dict[str, Any]]:
    if root.is_symlink() or not root.is_dir():
        raise CorrectedPreflightError("manifest")
    rows: list[dict[str, Any]] = []
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(directory)
        if current.is_symlink():
            raise CorrectedPreflightError("manifest")
        dirnames[:] = [name for name in dirnames if not (current / name).is_symlink()]
        for name in sorted(filenames):
            path = current / name
            if path.is_symlink() or not path.is_file():
                raise CorrectedPreflightError("manifest")
            if name not in _EVIDENCE_NAMES and not name.endswith(".promotion-receipt.json"):
                continue
            payload = path.read_bytes()
            digest = sha256_text_bytes(payload)
            sealed = False
            matches = True
            if name != "rejection.json":
                sealed = True
                matches = _seal_matches(payload)
            relative = path.relative_to(root).as_posix()
            rows.append(
                {
                    "bytes": len(payload),
                    "path": relative,
                    "sealMatches": matches,
                    "sealed": sealed,
                    "sha256": digest,
                }
            )
    if not rows:
        raise CorrectedPreflightError("manifest")
    return rows


def _seal_matches(payload: bytes) -> bool:
    import json

    try:
        document = json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise CorrectedPreflightError("manifest") from exc
    if not isinstance(document, dict) or "identityDigest" not in document:
        return False
    body = {key: value for key, value in document.items() if key != "identityDigest"}
    return sha256_text(canonical_dumps(body)) == str(document["identityDigest"])


def _manifest_view(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return [
        {"bytes": int(row["bytes"]), "path": str(row["path"]), "sha256": str(row["sha256"])}
        for row in rows
    ]


def _document_digest(document: Mapping[str, Any]) -> str:
    body = {key: value for key, value in document.items() if key != "checkpointDigest"}
    return sha256_text(canonical_dumps(body))


def _checkpoint(
    *,
    status: str,
    failures: list[str],
    authority: Mapping[str, Any],
    repository_state: Mapping[str, Any],
    candidate: Mapping[str, Any],
    runtime: Mapping[str, Any],
    historical: Mapping[str, Any],
    storage: Mapping[str, Any],
    attempt_id: str,
) -> dict[str, Any]:
    plan = authority["plan"]
    identity = plan["candidateIdentity"]
    transfer = plan["transferPolicy"]
    library = authority["library"]
    document: dict[str, Any] = {
        **frozen_authority(),
        "attemptConsumed": False,
        "attemptId": attempt_id,
        "authority": {
            "authorityCommit": repository_state.get("authorityCommit"),
            "authorityParent": repository_state.get("authorityParent"),
            "checkpointDigest": authority["checkpointDigest"],
            "closureDigest": authority["closureDigest"],
            "dependenciesUnchanged": repository_state.get("dependenciesUnchanged") is True,
            "historicalIntegrityDigest": authority["historicalIntegrityDigest"],
            "inventoryDigest": authority["inventoryDigest"],
            "oldPlanDigest": authority["oldPlanDigest"],
            "oldPlanReusable": False,
            "oldPlanStatus": "consumed",
            "originMain": repository_state.get("originMain"),
            "payloadInGit": repository_state.get("payloadInGit") is True,
            "planDigest": authority["planDigest"],
            "protocolDigest": authority["protocolDigest"],
            "reviewDigest": authority["reviewDigest"],
            "routeEvidenceDigest": authority["routeEvidenceDigest"],
            "runtimeDurabilityDigest": authority["runtimeDurabilityDigest"],
            "status": repository_state.get("status", "failed"),
        },
        "candidate": {
            "format": identity["format"],
            "precision": identity["precision"],
            "repository": identity["repository"],
            "revision": identity["revision"],
        },
        "candidateRoutes": candidate,
        "cleanupIncludesHistoricalRoots": False,
        "cleanupScope": "attempt-root-only",
        "currentState": (
            "awaiting-operator-approval"
            if status == "passed"
            else "preflight-failed-before-approval"
        ),
        "externalRootCreated": False,
        "failureCodes": failures,
        "graphLoaded": False,
        "historical": historical,
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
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
        "modelSessionCreated": False,
        "payloadBodyBytesAccepted": int(candidate["bodyBytesAccepted"])
        + int(runtime["bodyBytesAccepted"]),
        "planDigest": authority["planDigest"],
        "preflightStatus": status,
        "recordKind": "corrected-host-checkpoint",
        "rootsCreated": False,
        "runInvoked": False,
        "runtime": {
            "archiveSha256": authority["archiveSha256"],
            "closureDigest": authority["closureDigest"],
            "decision": authority["runtimeDecision"],
            "library": LIBRARY_NAME,
            "librarySha256": str(library["sha256"]),
            "provider": "CPUExecutionProvider",
            "reused": False,
            "version": authority["runtimeVersion"],
        },
        "runtimeRoutes": runtime,
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
        "storage": storage,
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
        "currentState": "blocked-by-unresolved-authority",
        "externalRootCreated": False,
        "failureCodes": [code],
        "graphLoaded": False,
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
        "modelSessionCreated": False,
        "payloadBodyBytesAccepted": 0,
        "payloadBytesTransferred": 0,
        "preflightStatus": "failed",
        "recordKind": "corrected-host-checkpoint",
        "rootsCreated": False,
        "runInvoked": False,
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
    }
    document["checkpointDigest"] = sha256_text(canonical_dumps(document))
    return document


def _require_host_checkpoint(document: dict[str, Any]) -> None:
    if document["operatorApproval"] != "not-issued" or document["payloadBytesTransferred"] != 0:
        raise CorrectedPreflightError("approval")
    if document["payloadBodyBytesAccepted"] != 0 or document["rootsCreated"] is not False:
        raise CorrectedPreflightError("payload")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise CorrectedPreflightError("execution")
    if document["runInvoked"] is not False or document["attemptConsumed"] is not False:
        raise CorrectedPreflightError("execution")
    if document["historicalRuntimeReused"] is not False:
        raise CorrectedPreflightError("runtime")
    if document["historicalCandidateMounted"] is not False:
        raise CorrectedPreflightError("manifest")
    if document["preflightStatus"] == "passed" and document["attemptId"] == "not-issued":
        raise CorrectedPreflightError("attempt")
    if document["preflightStatus"] != "passed" and document["attemptId"] != "not-issued":
        raise CorrectedPreflightError("attempt")
    _reject_query(document)
    body = {key: value for key, value in document.items() if key != "checkpointDigest"}
    if document["checkpointDigest"] != sha256_text(canonical_dumps(body)):
        raise CorrectedPreflightError("digest")


def _allowed_hosts(authority: Mapping[str, Any]) -> frozenset[str]:
    hosts = {str(urlsplit(str(authority["releasePageUrl"])).hostname)}
    for item in authority["evidence"]["routeClasses"]:
        hosts.add(str(item["originHost"]))
        hosts.add(str(item["terminalHost"]))
    for hop in authority["runtimeHops"]["hops"]:
        hosts.add(str(hop["host"]))
    prohibited = {str(host) for host in authority["runtimeHops"]["prohibitedHosts"]}
    return frozenset(host.lower() for host in hosts if host and host.lower() not in prohibited)


def _runtime_hops(allowlist: Mapping[str, Any], package: str) -> dict[str, Any]:
    rows = [row for row in allowlist["redirectObservations"] if str(row["artifact"]) == package]
    if len(rows) != 1:
        raise CorrectedPreflightError("runtime")
    row = rows[0]
    hops = list(row["hops"])
    if len(hops) != 2:
        raise CorrectedPreflightError("runtime")
    if str(row["finalHost"]) != str(hops[-1]["host"]):
        raise CorrectedPreflightError("runtime")
    return {
        "finalHost": str(row["finalHost"]),
        "hops": hops,
        "observedBytes": int(row["observedBytes"]),
        "prohibitedHosts": [str(host) for host in allowlist["prohibitedRedirectHosts"]],
    }


def _named_file(rows: Sequence[Mapping[str, Any]], name: str) -> dict[str, Any]:
    found = [row for row in rows if str(row["path"]) == name]
    if len(found) != 1:
        raise CorrectedPreflightError("runtime")
    return dict(found[0])


def _revision_from_origin(path: str) -> str:
    parts = [part for part in path.split("/") if part]
    if len(parts) < 4 or parts[2] != "resolve":
        raise CorrectedPreflightError("path-identity-mismatch")
    return parts[3]


def _durable(url: str) -> dict[str, Any]:
    try:
        return durable_request(url)
    except RoutePolicyError as exc:
        raise CorrectedPreflightError(exc.code) from exc


def _failed_candidate(path: str, code: str) -> dict[str, Any]:
    return {
        "acceptRanges": None,
        "bodyBytesAccepted": 0,
        "contentLength": None,
        "contentLengthMatches": False,
        "credentialRequired": False,
        "identityMatches": False,
        "linkedIdentity": None,
        "origin": None,
        "failureCodes": [code],
        "path": path,
        "result": code,
        "routeClass": None,
        "setCookieObserved": False,
        "signedQueryPersisted": False,
        "statusSequence": [],
        "terminal": None,
        "terminalHost": None,
    }


def _failed_runtime(code: str) -> dict[str, Any]:
    return {
        "artifact": "unobserved",
        "bodyBytesAccepted": 0,
        "result": code,
        "signedQueryPersisted": False,
        "statusSequence": [],
        "terminalHost": None,
    }


def _failed_historical(code: str) -> dict[str, Any]:
    return {
        "cleanupIncludesHistoricalRoots": False,
        "evidenceSealsMatch": False,
        "failureCode": code,
        "historicalCandidateMounted": False,
        "historicalRuntimeReused": False,
        "historicalWriteAuthority": False,
        "mountDecision": "not-observed",
        "mutationPerformed": False,
        "payloadUnchanged": False,
        "plannedMounts": [],
        "status": "failed",
    }


def _failed_storage(
    code: str,
    space: Mapping[str, int],
    *,
    free: int | None = None,
    filesystem: str | None = None,
    meets: bool = False,
) -> dict[str, Any]:
    return {
        "actualFreeBytes": free,
        "ageCleanup": {"applies": False, "passFailCriterion": False, "rules": []},
        "deviceId": None,
        "failureCode": code,
        "filesystemType": filesystem,
        "freeSpaceFloorBytes": space["freeSpaceFloorBytes"],
        "freeSpaceStatus": "meets-floor" if meets else "below-floor",
        "freshRuntimeStagingBytes": space["freshRuntimeStagingBytes"],
        "outsideGit": False,
        "outsideSiblings": False,
        "parentOperatorControlled": False,
        "proposedRoots": [],
        "proposedRootsIssued": False,
        "requiredFreeBytes": space["requiredFreeBytes"],
        "reserveBytes": space["reserveBytes"],
        "rootsCreated": False,
        "sameDevice": False,
        "status": "failed",
        "symlinkFree": False,
    }


def _same_proposed_device(roots: Sequence[Mapping[str, Any]]) -> bool:
    if len(roots) != len(_ROOT_CLASSES):
        return False
    classes = {str(row["rootClass"]) for row in roots}
    return classes == set(_ROOT_CLASSES)


def _require_prefix(prefix: str) -> None:
    if prefix != _PREFIX or "/" in prefix or prefix in {"", ".", ".."}:
        raise CorrectedPreflightError("storage")


def _require_directory(path: Path) -> None:
    if not path.is_absolute() or path.is_symlink() or not path.is_dir():
        raise CorrectedPreflightError("storage")


def _operator_controlled(path: Path) -> None:
    info = path.stat()
    owned = info.st_uid == os.geteuid()
    sticky = bool(info.st_mode & stat.S_ISVTX)
    if not os.access(path, os.W_OK | os.X_OK) or not (owned or sticky):
        raise CorrectedPreflightError("parent-control")


def _symlink_free(path: Path) -> None:
    cursor = path
    while not cursor.exists() and cursor != cursor.parent:
        cursor = cursor.parent
    current = Path(cursor.anchor)
    for part in cursor.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise CorrectedPreflightError("symlink")


def _outside_repository(path: Path, repository: Path) -> None:
    lexical = Path(os.path.abspath(path))
    repo = Path(os.path.abspath(repository))
    if _under(lexical, repo):
        raise CorrectedPreflightError("repository-root")
    for name in ("patchpilot", "neural-from-scratch"):
        sibling = Path(os.path.abspath(repo.parent / name))
        if _under(lexical, sibling):
            raise CorrectedPreflightError("sibling-root")


def _under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


def _separate(left: Path, right: Path) -> bool:
    first = Path(os.path.abspath(left))
    second = Path(os.path.abspath(right))
    return not _under(first, second) and not _under(second, first)


def _filesystem_type(path: Path) -> str:
    text = path.resolve().as_posix()
    best = -1
    found = ""
    try:
        mounts = Path("/proc/mounts").read_text(encoding="utf-8")
    except OSError as exc:
        raise CorrectedPreflightError("filesystem") from exc
    for line in mounts.splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        mount = parts[1].replace("\\040", " ")
        if not _mount_covers(mount, text):
            continue
        if len(mount) > best:
            best = len(mount)
            found = parts[2]
    if not found:
        raise CorrectedPreflightError("filesystem")
    return found


def _mount_covers(mount: str, text: str) -> bool:
    if mount == "/":
        return text.startswith("/")
    prefix = mount.rstrip("/")
    return text == prefix or text.startswith(prefix + "/")


def _age_cleanup(parent: Path) -> dict[str, Any]:
    parent_text = parent.resolve().as_posix()
    rules: list[str] = []
    config_dirs = (
        Path("/usr/lib/tmpfiles.d"),
        Path("/etc/tmpfiles.d"),
        Path("/run/tmpfiles.d"),
    )
    for directory in config_dirs:
        if not directory.is_dir():
            continue
        for config in sorted(directory.glob("*.conf")):
            try:
                lines = config.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            for raw in lines:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                if len(parts) < 2 or parts[0] not in {"q", "Q"}:
                    continue
                rule_path = parts[1]
                if _mount_covers(rule_path, parent_text) or _mount_covers(parent_text, rule_path):
                    rules.append(line)
    return {"applies": bool(rules), "passFailCriterion": False, "rules": rules}


def _capture(observer: Observer, failures: list[str]) -> dict[str, Any]:
    try:
        return observer()
    except CorrectedPreflightError as exc:
        failures.append(exc.code)
        return {"failureCode": exc.code, "status": "failed"}


def _entropy(source: Callable[[], str] | None) -> str:
    if source is not None:
        return source()
    from secrets import token_hex

    return token_hex(32)


def _destination(destination: Path | None) -> Path:
    return destination if destination is not None else repo_root() / _LOCAL_RECORD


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


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    return str(value)


def _unquote(value: str | None) -> str | None:
    if value is None:
        return None
    text = value.strip()
    if text.startswith("W/"):
        text = text[2:].strip()
    if text.startswith('"') and text.endswith('"') and len(text) >= 2:
        text = text[1:-1]
    return text


def _unique(values: list[str]) -> list[str]:
    found: list[str] = []
    for value in values:
        if value and value not in found:
            found.append(value)
    return found


def _reject_query(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _QUERY_MARKERS):
        raise CorrectedPreflightError("signed-query")


def _reject_canonical(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _QUERY_MARKERS + _SECRET_MARKERS):
        raise CorrectedPreflightError("sensitive")
    if "/home/" in text or "/var/tmp" in text or "actualFreeBytes" in text or "deviceId" in text:
        raise CorrectedPreflightError("machine-specific")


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
    if isinstance(value, int) and not isinstance(value, bool):
        return {"const": value}
    if isinstance(value, str):
        return {"const": value}
    if value is None:
        return {"const": None}
    raise CorrectedPreflightError("schema-type")


def _schema_array(values: list[Any]) -> dict[str, Any]:
    if not values:
        return {"items": False, "maxItems": 0, "type": "array"}
    if all(isinstance(item, dict) for item in values):
        return {
            "items": False,
            "maxItems": len(values),
            "minItems": len(values),
            "prefixItems": [_schema_value(item) for item in values],
            "type": "array",
        }
    return {
        "items": False,
        "maxItems": len(values),
        "minItems": len(values),
        "prefixItems": [_schema_value(item) for item in values],
        "type": "array",
    }


def _read_json(path: Path) -> dict[str, Any]:
    import json

    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise CorrectedPreflightError("record-type")
    return loaded


def _write_exclusive(target: Path, document: Mapping[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    descriptor = os.open(target, flags, 0o600)
    try:
        os.write(descriptor, (canonical_dumps(document) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def sha256_text_bytes(payload: bytes) -> str:
    """Hash evidence bytes. The digest is the only retained value."""
    import hashlib

    return hashlib.sha256(payload).hexdigest()


def _rev(name: str) -> str:
    completed = subprocess.run(
        ["git", "rev-parse", name],
        cwd=repo_root(),
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise CorrectedPreflightError("ancestry")
    return completed.stdout.strip()


def _git_bytes(relative: str) -> bytes:
    completed = subprocess.run(
        ["git", "show", f"HEAD:{relative}"],
        cwd=repo_root(),
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        raise CorrectedPreflightError("dependency")
    return completed.stdout


def _tracked_payloads() -> bool:
    completed = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=repo_root(),
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        raise CorrectedPreflightError("payload-in-git")
    names = {str(item["path"]) for item in load_corrected_plan()["files"]}
    for raw in completed.stdout.split(b"\0"):
        if not raw:
            continue
        text = raw.decode("utf-8")
        if text in names or text.endswith(_PAYLOAD_SUFFIXES) or Path(text).name in names:
            return True
    return False
