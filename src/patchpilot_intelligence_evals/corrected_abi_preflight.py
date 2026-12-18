"""Zero-body Track 12N preflight for the corrected-ABI acquisition plan.

The host command revalidates official GitHub JSON metadata and re-observes
approved routes. It accepts no binary body, creates no root, and does not load
a graph, create a model session, tokenize a prompt, or call Run.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_attempt_state import derive_attempt_id
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    CONSUMED_ATTEMPT_ID,
    CONTRACT_DIGEST,
    DISPOSITION,
    EVIDENCE_SET_DIGEST,
    INVENTORY_DIGEST,
    PROTOCOL_DIGEST,
    RESTORED_PLAN_DIGEST,
    SESSION_ID,
    SOURCE_AUTHORITY_DIGEST,
    VERSIONED_SYMBOL,
    frozen_authority,
    load_plan,
)
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    CorrectedAbiError as CorrectedAbiError,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import (
    CorrectedPreflightError,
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
from patchpilot_intelligence_evals.cpu_provider_abi import CONSUMED_ATTEMPT_ID as ABI_ATTEMPT
from patchpilot_intelligence_evals.historical_integrity import (
    evaluate_mounts,
    historical_write_denied,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    RestoredPreflightError,
    collect_metadata,
    live_json,
    live_repository_state,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    _allowed_hosts as restored_allowed_hosts,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema

SCHEMA_NAME = "corrected-abi-preflight"
SCHEMA_VERSION = "1.0.0"
VALIDATION = ("corrected-abi-preflight-validation",)
HOST_COMMAND = "corrected-abi-host-preflight"
EXECUTE = frozenset({HOST_COMMAND})
_CANONICAL_RECORD = Path("candidates/authorization/corrected-abi-preflight.json")
_LOCAL_RECORD = Path("candidates/local-records/track12n-operator-checkpoint.json")
_SUMMARY_RECORD = Path("candidates/local-records/track12n-checkpoint-summary.json")
_PREFIX = "patchpilot-evals-track12n"
_HISTORICAL_PREFIX = "patchpilot-evals-track12l"
_PROMOTION_PAIRS = (
    ("runtime-staging", "runtime-verified"),
    ("candidate-quarantine", "candidate-verified"),
)
_QUERY_MARKERS = ("?", "Signature=", "X-Amz-", "X-Xet-", "Key-Pair-Id", "token=")

JsonTransport = Callable[[str], Any]
HeadTransport = Callable[[str], Any]
Observer = Callable[[], dict[str, Any]]


def assemble_canonical_preflight() -> dict[str, Any]:
    """Build the committed authority record. It stores no host observation."""
    plan = load_plan()
    space = legacy_required_free_bytes()
    classes = {str(row["name"]): row for row in plan["routeClasses"]}
    if int(plan["storagePolicy"]["freeSpaceFloorBytes"]) != space["freeSpaceFloorBytes"]:
        raise CorrectedAbiError("free-space")
    if int(plan["storagePolicy"]["retainedRuntimeBytes"]) != space["freshRuntimeStagingBytes"]:
        raise CorrectedAbiError("free-space")
    if len(classes["lfs-payload"]["paths"]) != 3 or len(classes["git-metadata"]["paths"]) != 5:
        raise CorrectedAbiError("route")
    abi = plan["cpuProviderAbi"]
    if abi["contractDigest"] != CONTRACT_DIGEST or abi["dynamicVerificationPerformed"] is not False:
        raise CorrectedAbiError("abi")
    runtime = plan["runtimeSource"]
    identity = plan["candidateIdentity"]
    document: dict[str, Any] = {
        **frozen_authority(),
        "abiContractDigest": abi["contractDigest"],
        "attemptConsumed": False,
        "attemptId": "not-issued",
        "authorityVersion": runtime["authorityVersion"],
        "binaryBodyBytesAccepted": 0,
        "bodyByteOneAuthorized": False,
        "cleanupScope": "attempt-root-only",
        "consumedAttemptId": CONSUMED_ATTEMPT_ID,
        "consumedAttemptReusable": False,
        "cpuRegistration": "global-c-export",
        "disposition": DISPOSITION,
        "dynamicVerificationPerformed": False,
        "evidenceSetDigest": plan["evidenceSetDigest"],
        "externalRootCreated": False,
        "freshRuntimeRequired": True,
        "freshRuntimeStagingBytes": space["freshRuntimeStagingBytes"],
        "freeSpaceFloorBytes": space["freeSpaceFloorBytes"],
        "graphLoaded": False,
        "historicalCandidateMounted": False,
        "historicalPlanDigest": RESTORED_PLAN_DIGEST,
        "historicalPlanReusable": False,
        "hostEvidenceCommitted": False,
        "inventoryDigest": plan["inventoryDigest"],
        "inventoryFileCount": 8,
        "logicalBytes": int(plan["logicalBytes"]),
        "modelSessionCreated": False,
        "octetStreamAcceptSent": False,
        "payloadBodyBytesAccepted": 0,
        "planDigest": plan["planDigest"],
        "protocolDigest": plan["protocol"]["protocolDigest"],
        "providerBindingDynamicallyVerified": False,
        "recordKind": "corrected-abi-preflight-authority",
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
        "sandboxLaunched": False,
        "schemaVersion": SCHEMA_VERSION,
        "seccompClaimed": False,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
        "sourceAuthorityDigest": runtime["sourceAuthorityDigest"],
        "versionedSymbol": abi["versionedSymbol"],
    }
    _reject_canonical(document)
    if document["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise CorrectedAbiError("authority")
    if document["evidenceSetDigest"] != EVIDENCE_SET_DIGEST:
        raise CorrectedAbiError("authority")
    if document["inventoryDigest"] != INVENTORY_DIGEST:
        raise CorrectedAbiError("inventory")
    if document["protocolDigest"] != PROTOCOL_DIGEST:
        raise CorrectedAbiError("protocol")
    if document["versionedSymbol"] != VERSIONED_SYMBOL:
        raise CorrectedAbiError("abi")
    if CONSUMED_ATTEMPT_ID != ABI_ATTEMPT:
        raise CorrectedAbiError("attempt")
    document["identityDigest"] = sha256_text(canonical_dumps(document))
    return document


def preflight_schema() -> dict[str, Any]:
    """Closed schema for the canonical preflight authority record."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12N corrected-ABI preflight authority",
        assemble_canonical_preflight(),
    )


def load_canonical_preflight(root: Path | None = None) -> dict[str, Any]:
    """Load the committed authority record and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _CANONICAL_RECORD).read_text(encoding="utf-8"))
    document = assemble_canonical_preflight()
    if loaded != document:
        raise CorrectedAbiError("record-drift")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise CorrectedAbiError("schema") from exc
    if document["attemptId"] != "not-issued" or document["rootsCreated"] is not False:
        raise CorrectedAbiError("approval")
    if document["binaryBodyBytesAccepted"] != 0 or document["hostEvidenceCommitted"] is not False:
        raise CorrectedAbiError("payload")
    if document["sandboxLaunched"] is not False or document["seccompClaimed"] is not False:
        raise CorrectedAbiError("isolation")
    return document


def observe_isolation(policy: Mapping[str, Any]) -> dict[str, Any]:
    """Record isolation prerequisites. This does not launch a sandbox."""
    bwrap = shutil.which("bwrap") is not None
    systemd_run = shutil.which("systemd-run") is not None
    systemctl = shutil.which("systemctl") is not None
    prlimit = shutil.which("prlimit") is not None
    linux = sys.platform.startswith("linux")
    profile_ok = (
        policy.get("profileId") == "linux-bwrap-systemd-v1"
        and policy.get("profileVersion") == "1.0.0"
        and policy.get("networkDenial") == "bubblewrap-network-namespace"
        and policy.get("run") == "mechanically-prohibited"
        and policy.get("seccompClaimed") is False
        and policy.get("provider") == "CPUExecutionProvider"
        and policy.get("providerPlugin") == "prohibited"
        and policy.get("customOpLibrary") == "prohibited"
        and policy.get("cpuRegistration") == "global-c-export"
        and policy.get("ortApiCpuMemberRequired") is False
    )
    ready = linux and bwrap and systemd_run and systemctl and prlimit and profile_ok
    return {
        "bwrapPresent": bwrap,
        "customOpLibrary": "prohibited",
        "gpuProviderAuthorized": False,
        "historicalCandidateMounted": False,
        "networkDenial": "bubblewrap-network-namespace",
        "prlimitPresent": prlimit,
        "profileId": "linux-bwrap-systemd-v1",
        "provider": "CPUExecutionProvider",
        "providerPluginsAuthorized": False,
        "runMechanicallyProhibited": policy.get("run") == "mechanically-prohibited",
        "sandboxLaunched": False,
        "seccompClaimed": False,
        "status": "passed" if ready else "failed",
        "systemdRunPresent": systemd_run,
        "systemctlPresent": systemctl,
    }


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
    isolation: Mapping[str, Any] | None = None,
    write: bool = False,
    destination: Path | None = None,
    summary_destination: Path | None = None,
) -> dict[str, Any]:
    """Run the pre-approval checks and seal one unconsumed checkpoint."""
    _require_prefix(prefix)
    base = repo_root() if repository is None else repository
    if write and _destination(destination).exists():
        raise CorrectedAbiError("checkpoint-exists")
    failures: list[str] = []
    try:
        plan = load_plan()
        legacy = recompute_legacy_authority()
        if plan["files"] != legacy["plan"]["files"]:
            raise CorrectedAbiError("inventory")
    except (CorrectedAbiError, CorrectedPreflightError) as exc:
        document = _failed_checkpoint(exc.code)
        _require_host_checkpoint(document)
        return document
    state = _capture(repository_state or live_repository_state, failures)
    try:
        metadata = collect_metadata(json_transport)
        candidate = observe_candidate_routes(head_transport, legacy)
        runtime = observe_runtime_routes(head_transport, legacy)
    except (RestoredPreflightError, CorrectedPreflightError) as exc:
        metadata = {"binaryBodyBytesAccepted": 0, "failures": [exc.code], "status": "failed"}
        candidate = {"bodyBytesAccepted": 0, "failures": [exc.code], "status": "failed"}
        runtime = {"bodyBytesAccepted": 0, "failures": [exc.code], "status": "failed"}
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
    observed_isolation = (
        dict(isolation) if isolation is not None else observe_isolation(plan["loadProofPolicy"])
    )
    prefix_absent = not (parent / prefix).exists() and not (parent / prefix).is_symlink()
    observed_isolation["activePrefixAbsent"] = prefix_absent
    observed_isolation["quietHost"] = (
        prefix_absent and observed_isolation.get("sandboxLaunched") is False
    )
    if metadata.get("status") != "passed":
        failures.extend(_codes(metadata.get("failures")))
    if candidate.get("status") != "passed":
        failures.extend(_codes(candidate.get("failures")))
    if runtime.get("status") != "passed":
        failures.extend(_codes(runtime.get("failures")))
    body = (
        int(metadata.get("binaryBodyBytesAccepted", 0))
        + int(candidate.get("bodyBytesAccepted", 0))
        + int(runtime.get("bodyBytesAccepted", 0))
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
    if (
        observed_isolation.get("status") != "passed"
        or observed_isolation.get("sandboxLaunched") is not False
        or observed_isolation.get("seccompClaimed") is not False
        or observed_isolation.get("quietHost") is not True
        or observed_isolation.get("gpuProviderAuthorized") is not False
        or observed_isolation.get("providerPluginsAuthorized") is not False
    ):
        failures.append("isolation")
    failed = _unique([code for code in failures if code and code != "None"])
    status = "passed" if not failed else "failed"
    attempt_id = "not-issued"
    promotion: dict[str, Any] = {"pairs": [], "sameDevice": False}
    cleanup = _empty_cleanup()
    if status == "passed":
        attempt_id = derive_attempt_id(str(plan["planDigest"]), _entropy(entropy))
        if attempt_id == CONSUMED_ATTEMPT_ID:
            status = "failed"
            failed.append("attempt")
            attempt_id = "not-issued"
        else:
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
            except (OSError, KeyError, CorrectedAbiError):
                promotion = {"pairs": [], "sameDevice": False}
                cleanup = _empty_cleanup()
            reused = _reuses_historical_prefix(issued["proposedRoots"])
            if (
                issued["status"] != "passed"
                or issued["rootsCreated"] is not False
                or promotion["sameDevice"] is not True
                or cleanup["confinedToAttemptPrefix"] is not True
                or cleanup["historicalRootsExcluded"] is not True
                or reused
                or (parent / prefix).exists()
            ):
                status = "failed"
                failed.append(str(issued.get("failureCode") or "storage"))
                if reused:
                    failed.append("historical-root")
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
        isolation=observed_isolation,
        attempt_id=attempt_id,
    )
    _require_host_checkpoint(document)
    if write:
        _write_exclusive(_destination(destination), document)
        if document["preflightStatus"] == "passed":
            _write_exclusive(
                _summary_destination(summary_destination),
                redacted_summary(document),
            )
    return document


def run_live_preflight(
    parent: Path,
    runtime_root: Path,
    model_root: Path,
    *,
    prefix: str = _PREFIX,
) -> dict[str, Any]:
    """Observe this operator host. The canonical plan record is not modified."""
    legacy = recompute_legacy_authority()
    allowed = restored_allowed_hosts(legacy)

    def head_transport(url: str) -> Any:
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
        raise CorrectedAbiError("summary")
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
            "abiContractDigest": document["abiContractDigest"],
            "acquisitionAuthorized": False,
            "attemptId": "not-issued",
            "binaryBodyBytesAccepted": 0,
            "calibrationStatus": "not-approved",
            "comparisonWinner": None,
            "dynamicVerificationPerformed": False,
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
            "abiContractDigest": CONTRACT_DIGEST,
            "actualFreeBytes": storage_row.get("actualFreeBytes"),
            "attemptConsumed": False,
            "attemptId": document["attemptId"],
            "binaryBodyBytesAccepted": document["binaryBodyBytesAccepted"],
            "candidateRoutes": (
                candidate.get("status") if isinstance(candidate, dict) else "not-run"
            ),
            "checkpointDigest": document["checkpointDigest"],
            "currentState": document["currentState"],
            "failureCodes": list(document["failureCodes"]),
            "freeSpaceStatus": storage_row.get("freeSpaceStatus"),
            "historicalStatus": (
                historical.get("status") if isinstance(historical, dict) else "not-run"
            ),
            "operatorApproval": "not-issued",
            "payloadTransferAuthorized": False,
            "planDigest": document.get("planDigest", "not-issued"),
            "preflightStatus": document["preflightStatus"],
            "proposedRoots": list(storage_row.get("proposedRoots", [])),
            "revalidationStatus": (
                revalidation.get("status") if isinstance(revalidation, dict) else "not-run"
            ),
            "rootsCreated": False,
            "routeObservationDigest": document.get("routeObservationDigest"),
            "runtimeRoutes": runtime.get("status") if isinstance(runtime, dict) else "not-run",
            "sameDevice": promotion_row.get("sameDevice"),
            "status": "ok" if document["preflightStatus"] == "passed" else "failed",
        }
    raise KeyError(command)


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
    isolation: Mapping[str, Any],
    attempt_id: str,
) -> dict[str, Any]:
    stored = dict(storage)
    stored["promotion"] = dict(promotion)
    abi = plan["cpuProviderAbi"]
    document: dict[str, Any] = {
        **frozen_authority(),
        "abiContractDigest": abi["contractDigest"],
        "attemptConsumed": False,
        "attemptId": attempt_id,
        "binaryBodyBytesAccepted": 0,
        "candidateRoutes": candidate,
        "cleanup": dict(cleanup),
        "consumedAttemptId": CONSUMED_ATTEMPT_ID,
        "consumedAttemptReusable": False,
        "cpuRegistration": "global-c-export",
        "currentState": (
            "awaiting-operator-approval"
            if status == "passed"
            else "preflight-failed-before-approval"
        ),
        "dynamicVerificationPerformed": False,
        "externalRootCreated": False,
        "failureCodes": failures,
        "graphLoaded": False,
        "historical": historical,
        "historicalCandidateMounted": historical.get("historicalCandidateMounted") is True,
        "historicalPlanDigest": RESTORED_PLAN_DIGEST,
        "isolation": dict(isolation),
        "modelSessionCreated": False,
        "mountDecision": mounts,
        "octetStreamAcceptSent": False,
        "payloadBodyBytesAccepted": int(candidate.get("bodyBytesAccepted", 0))
        + int(runtime.get("bodyBytesAccepted", 0)),
        "planDigest": plan["planDigest"],
        "preflightStatus": status,
        "providerBindingDynamicallyVerified": False,
        "recordKind": "corrected-abi-host-checkpoint",
        "repositoryState": {
            "authorityCommit": repository_state.get("authorityCommit"),
            "authorityParent": repository_state.get("authorityParent"),
            "dependenciesUnchanged": repository_state.get("dependenciesUnchanged") is True,
            "originMain": repository_state.get("originMain"),
            "payloadInGit": repository_state.get("payloadInGit") is True,
            "status": repository_state.get("status", "failed"),
        },
        "rootsCreated": False,
        "routeObservationDigest": _route_digest(candidate, runtime),
        "runInvoked": False,
        "runtimeRevalidation": metadata,
        "runtimeRoutes": runtime,
        "schemaVersion": SCHEMA_VERSION,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
        "sourceAuthorityDigest": plan["runtimeSource"]["sourceAuthorityDigest"],
        "storage": stored,
        "versionedSymbol": abi["versionedSymbol"],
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
        "recordKind": "corrected-abi-host-checkpoint",
        "rootsCreated": False,
        "runInvoked": False,
        "sandboxLaunched": False,
        "schemaVersion": SCHEMA_VERSION,
        "seccompClaimed": False,
        "sessionId": SESSION_ID,
        "signedQueryPersisted": False,
    }
    document["checkpointDigest"] = _document_digest(document)
    return document


def _require_host_checkpoint(document: Mapping[str, Any]) -> None:
    if document["operatorApproval"] != "not-issued" or document["payloadBytesTransferred"] != 0:
        raise CorrectedAbiError("approval")
    if document["payloadBodyBytesAccepted"] != 0 or document["binaryBodyBytesAccepted"] != 0:
        raise CorrectedAbiError("payload")
    if document["rootsCreated"] is not False or document["externalRootCreated"] is not False:
        raise CorrectedAbiError("root")
    if document["graphLoaded"] is not False or document["modelSessionCreated"] is not False:
        raise CorrectedAbiError("execution")
    if document["runInvoked"] is not False or document["attemptConsumed"] is not False:
        raise CorrectedAbiError("execution")
    if document["octetStreamAcceptSent"] is not False:
        raise CorrectedAbiError("octet-stream-sent")
    if document["preflightStatus"] == "passed" and document["attemptId"] == "not-issued":
        raise CorrectedAbiError("attempt")
    if document["preflightStatus"] != "passed" and document["attemptId"] != "not-issued":
        raise CorrectedAbiError("attempt")
    if document["attemptId"] == CONSUMED_ATTEMPT_ID:
        raise CorrectedAbiError("attempt")
    _reject_query(document)
    if document["checkpointDigest"] != _document_digest(document):
        raise CorrectedAbiError("digest")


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


def _route_digest(candidate: Mapping[str, Any], runtime: Mapping[str, Any]) -> str:
    payload = {"candidateRoutes": candidate, "runtimeRoutes": runtime}
    _reject_query(payload)
    return sha256_text(canonical_dumps(payload))


def _document_digest(document: Mapping[str, Any]) -> str:
    body = {key: value for key, value in document.items() if key != "checkpointDigest"}
    return sha256_text(canonical_dumps(body))


def _reuses_historical_prefix(roots: object) -> bool:
    if not isinstance(roots, list):
        return True
    for row in roots:
        if not isinstance(row, Mapping):
            return True
        path = str(row.get("path", ""))
        if _HISTORICAL_PREFIX in path or _PREFIX not in path:
            return True
    return False


def _codes(value: object) -> list[str]:
    if not isinstance(value, list):
        return ["route"]
    return [str(item) for item in value if item]


def _capture(observer: Observer, failures: list[str]) -> dict[str, Any]:
    try:
        return observer()
    except (RestoredPreflightError, CorrectedAbiError) as exc:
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
        raise CorrectedAbiError("storage")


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
        raise CorrectedAbiError("signed-query")


def _reject_canonical(document: Mapping[str, Any]) -> None:
    text = canonical_dumps(document)
    if any(marker in text for marker in _QUERY_MARKERS):
        raise CorrectedAbiError("sensitive")
    home = "/" + "home/"
    temporary = "/var" + "/tmp"
    if home in text or temporary in text or "actualFreeBytes" in text or '"deviceId"' in text:
        raise CorrectedAbiError("machine-specific")


def _write_exclusive(target: Path, document: Mapping[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    descriptor = os.open(target, flags, 0o600)
    try:
        os.write(descriptor, (canonical_dumps(document) + "\n").encode("utf-8"))
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
