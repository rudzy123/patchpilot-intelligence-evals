"""One approved Track 12N acquisition attempt.

Approval, metadata, routes, storage, manifests, and the corrected CPU ABI are
rechecked before the first payload body byte. The attempt is single-use. This
module does not call Run, tokenize a prompt, score, or select a candidate.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import shutil
import ssl
import stat
import subprocess
import tarfile
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urljoin, urlsplit

from patchpilot_intelligence_evals.acquisition_attempt_state import (
    append_transition,
    transition_table,
)
from patchpilot_intelligence_evals.acquisition_plan import runtime_transfer_url
from patchpilot_intelligence_evals.acquisition_promotion import PromotionError, promote_no_replace
from patchpilot_intelligence_evals.acquisition_route_policy import (
    RoutePolicyError,
    durable_request,
    evaluate_chain,
    is_revisit,
    remember,
)
from patchpilot_intelligence_evals.cgroup_memory import ScopeSampler
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_abi_acquisition import CorrectedAbiError, load_plan
from patchpilot_intelligence_evals.corrected_abi_preflight import (
    _PREFIX,
    load_canonical_preflight,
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
from patchpilot_intelligence_evals.cpu_provider_abi import (
    CONSUMED_ATTEMPT_ID,
    CONTRACT_USE_ARENA,
    CPU_TABLE_MEMBER,
    PROOF_ARGUMENT_NAMES,
    CpuProviderAbiError,
    require_cpu_provider_abi,
)
from patchpilot_intelligence_evals.filesystem_identity import fsync_directory
from patchpilot_intelligence_evals.filesystem_policy import Mount
from patchpilot_intelligence_evals.hardened_execution import (
    ExecutionResult,
    HardenedExecutionError,
    execute_hardened,
    host_supports_boundary,
)
from patchpilot_intelligence_evals.resource_controls import ResourceLimits
from patchpilot_intelligence_evals.restored_source_graph import (
    GraphInspectionError,
    inspect_graph,
)
from patchpilot_intelligence_evals.restored_source_preflight import (
    RestoredPreflightError,
    _allowed_hosts,
    _reject_query,
    collect_metadata,
    host_checkpoint_digest,
    live_json,
)
from patchpilot_intelligence_evals.runtime_dependency_closure import (
    LIBRARY_NAME,
    ClosureError,
    approved_runtime_mounts,
    closure_digest,
    public_dependency,
    resolve_runtime_dependencies,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
    LIBRARY_SHA256,
)
from patchpilot_intelligence_evals.runtime_staging import (
    RuntimeStagingError,
    logging_level_error,
    member_disposition,
    ort_api_indices,
    ort_api_version,
    require_library,
    require_license,
    require_notice,
    runtime_identity_bytes,
)
from patchpilot_intelligence_evals.schemas import repo_root

COMMAND = "corrected-abi-acquire"
EXECUTE = frozenset({COMMAND})
PLAN_DIGEST = "bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1"
CHECKPOINT_DIGEST = "082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39"
IDENTITY_DIGEST = "e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500"
ATTEMPT_ID = "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"
ABI_CONTRACT_DIGEST = "28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66"
ROUTE_OBSERVATION_DIGEST = "095bf36fc25f0f6e4a34eb01b2a88c5c214bcc70a75a0d5db23e1375008a8deb"
SOURCE_AUTHORITY_DIGEST = "4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8"
EVIDENCE_SET_DIGEST = "0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d"
INVENTORY_DIGEST = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
PAYLOAD_MANIFEST_DIGEST = "82bfcbbd039195f8e92980c55233c7a34033eb300ea1703c44972f34b6c794cd"
EVIDENCE_MANIFEST_DIGEST = "772db7997acf3baf989304534259b290be34cc881af5787032d22c23ddc5a9b0"
APPROVER = "Rudolf Musika"
APPROVAL_TIME = "2026-12-18T11:37:00Z"
FILESYSTEM = "ext4"
DEVICE_ID = 64513
REQUIRED_FREE_BYTES = 7_655_573_384
OBSERVED_FREE_BYTES = 1_261_562_179_584
SUCCESS = "candidate-and-runtime-verified-and-promoted"
_REDIRECTS = frozenset({301, 302, 303, 307, 308})
_EDGES = set(transition_table())
_VERDICTS = {
    "acquisition-stopped-with-evidence": "ACQUISITION STOPPED WITH EVIDENCE",
    "blocked-by-unresolved-authority": "BLOCKED BY UNRESOLVED AUTHORITY",
    "candidate-acquisition-failed": "CANDIDATE ACQUISITION FAILED",
    "candidate-and-runtime-verified-and-promoted": "CANDIDATE AND RUNTIME VERIFIED AND PROMOTED",
    "graph-inspection-failed": "GRAPH INSPECTION FAILED",
    "load-proof-failed": "LOAD PROOF FAILED",
    "operator-approval-withheld": "OPERATOR APPROVAL WITHHELD",
    "promotion-withheld": "PROMOTION WITHHELD",
    "runtime-acquisition-failed": "RUNTIME ACQUISITION FAILED",
}
_CHILD = Path(__file__).with_name("corrected_abi_load_main.py")


class ExecutionError(ValueError):
    """The attempt stopped. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class ByteSource(Protocol):
    """A response body. Closing it does not count discarded bytes as accepted."""

    def read(self, size: int) -> bytes: ...

    def close(self) -> None: ...


class Opener(Protocol):
    """Open one URL and return the status, headers, and unread body."""

    def __call__(self, url: str) -> tuple[int, Mapping[str, str], ByteSource]: ...


class Attempt:
    """Append-only state for the one approved attempt."""

    def __init__(self) -> None:
        self.state = "awaiting-operator-approval"
        self.events: list[dict[str, Any]] = []
        self.code = "none"
        self.phase = "approval"
        self.accepted = 0

    def advance(self, nxt: str) -> None:
        self.events = append_transition(self.events, self.state, nxt)
        self.state = nxt

    def fail(self, code: str) -> None:
        self.code = code
        nxt = _legal_failure(self.state, code)
        if nxt is not None:
            self.advance(nxt)


def child_source_prohibits_run(text: str | None = None) -> bool:
    """True when the child source cannot name Run or read the tokenizer."""
    source = _CHILD.read_text(encoding="utf-8") if text is None else text
    banned = ("tokenizer.json", "import onnxruntime", "corpus/cases")
    return (
        re.search(r"\bRun\b", source) is None
        and all(token not in source for token in banned)
        and "runInvoked" in source
    )


def _stable_routes(candidate: Mapping[str, Any], runtime: Mapping[str, Any]) -> dict[str, Any]:
    """Compare route class identity. Release-page body length is not identity."""
    projected = route_projection(candidate, runtime)
    metadata = dict(projected["metadata"])
    metadata.pop("contentLength", None)
    projected["metadata"] = metadata
    return projected


def _require_device(*paths: Path) -> None:
    for path in paths:
        if path.stat().st_dev != DEVICE_ID:
            raise ExecutionError("storage")


def route_projection(candidate: Mapping[str, Any], runtime: Mapping[str, Any]) -> dict[str, Any]:
    """Return the durable route identity. Query values are omitted."""
    files = [_file_projection(row) for row in candidate.get("files", [])]
    archive = runtime.get("archive", {})
    metadata = runtime.get("metadata", {})
    return {
        "archive": _endpoint_projection(archive),
        "files": files,
        "metadata": _endpoint_projection(metadata),
    }


def transfer_once(
    url: str,
    destination: Path,
    *,
    expected_bytes: int,
    redirect_status: int,
    allowed_hosts: frozenset[str],
    classify: Callable[[Sequence[str], Sequence[int], Mapping[str, str]], None],
    opener: Opener,
    deadline: float,
    accepted: list[int],
) -> dict[str, Any]:
    """Follow one approved redirect and stream the terminal body once."""
    current = url
    urls: list[str] = []
    statuses: list[int] = []
    seen: list[str] = []
    for hop in range(2):
        host = _host(current)
        if host not in allowed_hosts:
            raise ExecutionError("unexpected-host")
        status, headers, body = opener(current)
        urls.append(current)
        statuses.append(int(status))
        try:
            remember(seen, current)
        except RoutePolicyError as exc:
            _discard(body)
            raise ExecutionError(exc.code) from exc
        if int(status) in _REDIRECTS:
            location = headers.get("location")
            _discard(body)
            if hop == 1 or not location or int(status) != redirect_status:
                raise ExecutionError("redirect-limit")
            nxt = urljoin(current, location)
            try:
                if is_revisit(seen, nxt) or _host(nxt) not in allowed_hosts:
                    raise ExecutionError(
                        "redirect-loop" if is_revisit(seen, nxt) else "unexpected-host"
                    )
            except RoutePolicyError as exc:
                raise ExecutionError(exc.code) from exc
            current = nxt
            continue
        try:
            classify(urls, statuses, headers)
        except ExecutionError:
            _discard(body)
            raise
        if int(status) != 200:
            _discard(body)
            raise ExecutionError("terminal-status")
        try:
            digest = _write_exact(body, destination, expected_bytes, deadline, accepted)
        finally:
            body.close()
        return {
            "digest": digest,
            "hops": [_durable(item) for item in urls],
            "statuses": statuses,
        }
    raise ExecutionError("redirect-limit")


def execute_attempt(
    *,
    approval_path: Path,
    checkpoint_path: Path,
    parent: Path,
    runtime_cache: Path,
    model_cache: Path,
    consumption_path: Path,
    state_path: Path,
    json_transport: Callable[[str], Any] | None = None,
    head_transport: Callable[[str], Any] | None = None,
    opener: Opener | None = None,
    launcher: Callable[[Path, Path, str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate the approval, then acquire and prove this one attempt."""
    attempt = Attempt()
    if consumption_path.exists() or consumption_path.is_symlink():
        attempt.code = "attempt-reuse"
        return _finish(attempt, state_path, "acquisition-stopped-with-evidence")
    try:
        approval, checkpoint, plan = _load_binding(approval_path, checkpoint_path)
        _bind(approval, checkpoint, plan)
    except ExecutionError as exc:
        attempt.fail(exc.code)
        return _finish(attempt, state_path, _disposition(attempt))
    try:
        _consume(consumption_path)
        attempt.advance("approved")
        legacy = recompute_legacy_authority()
        allowed = _allowed_hosts(legacy)
        _revalidate(
            approval,
            checkpoint,
            parent,
            runtime_cache,
            model_cache,
            legacy,
            json_transport or live_json,
            head_transport or (lambda url: live_head(url, allowed)),
        )
        _require_tools()
        roots = _roots(approval)
        _absent(roots)
        staging = Path(roots["runtime-staging"])
        quarantine = Path(roots["candidate-quarantine"])
        _create_sources(staging, quarantine)
        _require_device(staging, quarantine, staging.parent)
        attempt.phase = "runtime"
        attempt.advance("transferring")
        payload = staging / "payload"
        _mkdir(payload)
        archive = staging / ARCHIVE_NAME
        runtime_digest = _transfer_runtime(
            archive,
            legacy,
            allowed,
            checkpoint,
            opener or live_get,
            attempt,
        )
        runtime_files = _verify_runtime(archive, payload, runtime_digest, plan)
        attempt.phase = "candidate"
        candidate_files = _transfer_candidate(
            quarantine,
            plan,
            allowed,
            checkpoint,
            opener or live_get,
            attempt,
        )
        attempt.advance("transferred")
        attempt.advance("verifying")
        _rehash(candidate_files, quarantine)
        _rehash(runtime_files, staging)
        attempt.advance("verified-unsealed")
        attempt.phase = "graph"
        attempt.advance("inspecting")
        graph = inspect_graph(
            quarantine / "onnx" / "model_q4.onnx",
            quarantine,
            external_bytes=int(_named(plan["files"], "onnx/model_q4.onnx_data")["expectedBytes"]),
        )
        attempt.phase = "load"
        attempt.advance("load-proof-pending")
        header = (payload / "include" / "onnxruntime_c_api.h").read_text(encoding="utf-8")
        proof = _load_proof(
            payload,
            quarantine,
            header,
            plan,
            (runtime_cache, model_cache),
            launcher,
        )
        attempt.advance("load-proof-passed")
        seal = _write_seals(
            staging,
            quarantine,
            plan,
            checkpoint,
            runtime_files,
            candidate_files,
            graph,
            proof,
            attempt,
        )
        attempt.advance("sealed")
        attempt.phase = "promotion"
        attempt.advance("promotion-ready")
        _promote(staging, Path(roots["runtime-verified"]))
        _promote(quarantine, Path(roots["candidate-verified"]))
        _reverify(Path(roots["runtime-verified"]), seal["runtimeFiles"])
        _reverify(Path(roots["candidate-verified"]), seal["candidateFiles"])
        attempt.advance("promoted")
        attempt.code = "none"
    except (
        ExecutionError,
        GraphInspectionError,
        RestoredPreflightError,
        CorrectedPreflightError,
    ) as exc:
        attempt.fail(exc.code)
    return _finish(attempt, state_path, _disposition(attempt), approval_bound=True)


def register(commands: Any) -> None:
    """Register the host acquisition command. Repository Contracts does not run it."""
    command = commands.add_parser(COMMAND)
    command.add_argument("--approval", required=True)
    command.add_argument("--parent", required=True)
    command.add_argument("--runtime-cache", required=True)
    command.add_argument("--model-cache", required=True)


def handle(command: str, args: Any) -> dict[str, Any]:
    """Run the approved attempt outside CI."""
    if command != COMMAND:
        raise KeyError(command)
    root = repo_root()
    local = root / "candidates" / "local-records"
    return execute_attempt(
        approval_path=Path(args.approval),
        checkpoint_path=local / "track12n-operator-checkpoint.json",
        parent=Path(args.parent),
        runtime_cache=Path(args.runtime_cache),
        model_cache=Path(args.model_cache),
        consumption_path=local / "track12n-attempt-consumed.json",
        state_path=local / "track12n-attempt-state.json",
    )


def _load_binding(
    approval_path: Path, checkpoint_path: Path
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    approval = _read_object(approval_path)
    checkpoint = _read_object(checkpoint_path)
    try:
        plan = load_plan()
    except CorrectedAbiError as exc:
        raise ExecutionError("approval") from exc
    return approval, checkpoint, plan


def _bind(
    approval: Mapping[str, Any], checkpoint: Mapping[str, Any], plan: Mapping[str, Any]
) -> None:
    if host_checkpoint_digest(checkpoint) != checkpoint.get("checkpointDigest"):
        raise ExecutionError("approval")
    identity = load_canonical_preflight()
    expected = {
        "abiContractDigest": ABI_CONTRACT_DIGEST,
        "approvalTime": APPROVAL_TIME,
        "approver": APPROVER,
        "attemptId": ATTEMPT_ID,
        "checkpointDigest": CHECKPOINT_DIGEST,
        "deviceId": DEVICE_ID,
        "evidenceManifestDigest": EVIDENCE_MANIFEST_DIGEST,
        "evidenceSetDigest": EVIDENCE_SET_DIGEST,
        "filesystemType": FILESYSTEM,
        "identityDigest": IDENTITY_DIGEST,
        "inventoryDigest": INVENTORY_DIGEST,
        "observedFreeBytes": OBSERVED_FREE_BYTES,
        "payloadManifestDigest": PAYLOAD_MANIFEST_DIGEST,
        "planDigest": PLAN_DIGEST,
        "requiredFreeBytes": REQUIRED_FREE_BYTES,
        "routeObservationDigest": ROUTE_OBSERVATION_DIGEST,
        "singleUse": True,
        "sourceAuthorityDigest": SOURCE_AUTHORITY_DIGEST,
    }
    for key, value in expected.items():
        if approval.get(key) != value:
            raise ExecutionError("approval")
    if checkpoint.get("checkpointDigest") != CHECKPOINT_DIGEST:
        raise ExecutionError("approval")
    if checkpoint.get("planDigest") != PLAN_DIGEST or plan.get("planDigest") != PLAN_DIGEST:
        raise ExecutionError("approval")
    if checkpoint.get("attemptId") != ATTEMPT_ID or checkpoint.get("attemptConsumed") is not False:
        raise ExecutionError("approval")
    if (
        ATTEMPT_ID == CONSUMED_ATTEMPT_ID
        or checkpoint.get("consumedAttemptId") != CONSUMED_ATTEMPT_ID
    ):
        raise ExecutionError("attempt-reuse")
    if checkpoint.get("consumedAttemptReusable") is not False:
        raise ExecutionError("attempt-reuse")
    if checkpoint.get("abiContractDigest") != ABI_CONTRACT_DIGEST:
        raise ExecutionError("approval")
    if checkpoint.get("routeObservationDigest") != ROUTE_OBSERVATION_DIGEST:
        raise ExecutionError("approval")
    abi = plan.get("cpuProviderAbi")
    proof = plan.get("loadProofPolicy")
    if not isinstance(abi, Mapping) or abi.get("contractDigest") != ABI_CONTRACT_DIGEST:
        raise ExecutionError("approval")
    if not isinstance(proof, Mapping) or proof.get("cpuRegistration") != "global-c-export":
        raise ExecutionError("approval")
    if proof.get("ortApiCpuMemberRequired") is not False:
        raise ExecutionError("approval")
    if proof.get("run") != "mechanically-prohibited":
        raise ExecutionError("approval")
    if (
        checkpoint.get("preflightStatus") != "passed"
        or checkpoint.get("operatorApproval") != "not-issued"
    ):
        raise ExecutionError("approval")
    if checkpoint.get("identityDigest") != IDENTITY_DIGEST:
        raise ExecutionError("approval")
    if identity.get("identityDigest") != IDENTITY_DIGEST:
        raise ExecutionError("approval")
    if plan["runtimeSource"]["sourceAuthorityDigest"] != SOURCE_AUTHORITY_DIGEST:
        raise ExecutionError("approval")
    if plan.get("evidenceSetDigest") != EVIDENCE_SET_DIGEST:
        raise ExecutionError("approval")
    if plan.get("inventoryDigest") != INVENTORY_DIGEST:
        raise ExecutionError("approval")
    storage = _mapping(checkpoint.get("storage"), "approval")
    historical = _mapping(checkpoint.get("historical"), "approval")
    if storage.get("deviceId") != DEVICE_ID or storage.get("filesystemType") != FILESYSTEM:
        raise ExecutionError("approval")
    if storage.get("actualFreeBytes") != OBSERVED_FREE_BYTES:
        raise ExecutionError("approval")
    if storage.get("requiredFreeBytes") != REQUIRED_FREE_BYTES:
        raise ExecutionError("approval")
    if storage.get("rootsCreated") is not False or checkpoint.get("rootsCreated") is not False:
        raise ExecutionError("approval")
    if historical.get("payloadManifestDigest") != PAYLOAD_MANIFEST_DIGEST:
        raise ExecutionError("approval")
    if historical.get("evidenceManifestDigest") != EVIDENCE_MANIFEST_DIGEST:
        raise ExecutionError("approval")
    if _root_rows(approval) != _root_rows(storage):
        raise ExecutionError("approval")
    _quiet_query(approval, "approval")
    _quiet_query(checkpoint, "approval")


def _revalidate(
    approval: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    parent: Path,
    runtime_cache: Path,
    model_cache: Path,
    legacy: Mapping[str, Any],
    json_transport: Callable[[str], Any],
    head_transport: Callable[[str], Any],
) -> None:
    storage = assess_storage(
        parent,
        repository=repo_root(),
        attempt_id=ATTEMPT_ID,
        prefix=_PREFIX,
        historical_roots=(runtime_cache, model_cache),
    )
    if storage.get("status") != "passed" or storage.get("rootsCreated") is not False:
        raise ExecutionError(str(storage.get("failureCode") or "storage"))
    if storage.get("deviceId") != DEVICE_ID or storage.get("filesystemType") != FILESYSTEM:
        raise ExecutionError("storage")
    if int(storage.get("actualFreeBytes", 0)) < REQUIRED_FREE_BYTES:
        raise ExecutionError("free-space")
    if storage.get("sameDevice") is not True or storage.get("symlinkFree") is not True:
        raise ExecutionError("storage")
    if _root_rows(storage) != _root_rows(approval):
        raise ExecutionError("storage")
    historical = assess_historical(runtime_cache, model_cache, legacy)
    if historical.get("status") != "passed":
        raise ExecutionError("manifest")
    if historical.get("payloadManifestDigest") != PAYLOAD_MANIFEST_DIGEST:
        raise ExecutionError("manifest")
    if historical.get("evidenceManifestDigest") != EVIDENCE_MANIFEST_DIGEST:
        raise ExecutionError("manifest")
    metadata = collect_metadata(json_transport)
    if metadata.get("status") != "passed" or metadata.get("matches") is not True:
        raise ExecutionError("metadata")
    if metadata.get("terminalSha") != _mapping(
        checkpoint.get("runtimeRevalidation"), "metadata"
    ).get("terminalSha"):
        raise ExecutionError("metadata")
    if metadata.get("tagType") != "lightweight" or metadata.get("immutable") is not False:
        raise ExecutionError("metadata")
    if set(metadata.get("comparison", {}).values()) != {"match"}:
        raise ExecutionError("metadata")
    if metadata.get("nameCount") != 1 or metadata.get("idCount") != 1:
        raise ExecutionError("metadata")
    if int(metadata.get("binaryBodyBytesAccepted", 1)) != 0:
        raise ExecutionError("metadata")
    fresh_candidate = observe_candidate_routes(head_transport, legacy)
    fresh_runtime = observe_runtime_routes(head_transport, legacy)
    if fresh_candidate.get("status") != "passed" or fresh_runtime.get("status") != "passed":
        raise ExecutionError("route-class-mismatch")
    current = _stable_routes(fresh_candidate, fresh_runtime)
    sealed = _stable_routes(
        _mapping(checkpoint.get("candidateRoutes"), "route"),
        _mapping(checkpoint.get("runtimeRoutes"), "route"),
    )
    if current != sealed:
        raise ExecutionError("route-class-mismatch")
    if int(fresh_candidate.get("bodyBytesAccepted", 1)) != 0:
        raise ExecutionError("route-class-mismatch")
    if int(fresh_runtime.get("bodyBytesAccepted", 1)) != 0:
        raise ExecutionError("route-class-mismatch")


def _require_tools() -> None:
    if not host_supports_boundary() or shutil.which("ldd") is None:
        raise ExecutionError("unsupported-capability")
    if shutil.which("nm") is None and shutil.which("readelf") is None:
        raise ExecutionError("unsupported-capability")


def _transfer_runtime(
    archive: Path,
    legacy: Mapping[str, Any],
    allowed: frozenset[str],
    checkpoint: Mapping[str, Any],
    opener: Opener,
    attempt: Attempt,
) -> str:
    url = str(legacy["transferUrl"])
    if url != runtime_transfer_url():
        raise ExecutionError("route-class-mismatch")
    hops = legacy["runtimeHops"]["hops"]
    redirect = int(hops[0]["status"])
    projection = route_projection(
        {"files": []},
        _mapping(checkpoint.get("runtimeRoutes"), "route"),
    )["archive"]

    def classify(urls: Sequence[str], statuses: Sequence[int], headers: Mapping[str, str]) -> None:
        _terminal_guards(headers, ARCHIVE_BYTES)
        if list(statuses) != list(projection["statusSequence"]):
            raise ExecutionError("route-class-mismatch")
        durable = _durable(urls[-1])
        if (
            durable["host"] != projection["terminalHost"]
            or durable["path"] != projection["terminalPath"]
        ):
            raise ExecutionError("route-class-mismatch")
        if int(hops[1]["status"]) != 200 or str(hops[1]["host"]) != projection["terminalHost"]:
            raise ExecutionError("route-class-mismatch")

    accepted = [attempt.accepted]
    try:
        result = transfer_once(
            url,
            archive,
            expected_bytes=ARCHIVE_BYTES,
            redirect_status=redirect,
            allowed_hosts=allowed,
            classify=classify,
            opener=opener,
            deadline=time.monotonic()
            + int(load_plan()["transferPolicy"]["wholeTransferTimeoutSeconds"]),
            accepted=accepted,
        )
    finally:
        attempt.accepted = accepted[0]
    if result["digest"] != ARCHIVE_SHA256 or _hash_file(archive) != ARCHIVE_SHA256:
        raise ExecutionError("local-digest-mismatch")
    if archive.stat().st_size != ARCHIVE_BYTES:
        raise ExecutionError("size-mismatch")
    return str(result["digest"])


def _verify_runtime(
    archive: Path, payload: Path, digest: str, plan: Mapping[str, Any]
) -> list[dict[str, Any]]:
    if digest != ARCHIVE_SHA256:
        raise ExecutionError("local-digest-mismatch")
    factory_header = _extract(archive, payload)
    library = payload / LIBRARY_NAME
    if library.is_symlink() or not library.is_file():
        raise ExecutionError("unexpected-file")
    if _hash_file(library) != LIBRARY_SHA256:
        raise ExecutionError("local-digest-mismatch")
    try:
        require_library(library.read_bytes())
        require_license((payload / "LICENSE").read_bytes())
        require_notice((payload / "ThirdPartyNotices.txt").read_bytes())
    except RuntimeStagingError as exc:
        raise ExecutionError("unexpected-file") from exc
    libraries = [item.name for item in payload.rglob("*.so*") if item.is_file()]
    if libraries != [LIBRARY_NAME]:
        raise ExecutionError("unexpected-file")
    header_path = payload / "include" / "onnxruntime_c_api.h"
    header = header_path.read_text(encoding="utf-8")
    try:
        require_cpu_provider_abi(
            c_api_header=header,
            factory_header=factory_header,
            symbol_text=_dynamic_symbols(library),
        )
        version = ort_api_version(header)
    except (CpuProviderAbiError, RuntimeStagingError) as exc:
        raise ExecutionError("provider-unresolved") from exc
    try:
        resolved = resolve_runtime_dependencies(library)
    except ClosureError as exc:
        raise ExecutionError("provider-unresolved") from exc
    if closure_digest() != plan["runtimeSource"]["closureDigest"]:
        raise ExecutionError("provider-unresolved")
    identity = payload / "runtime-identity.json"
    _write_bytes(identity, runtime_identity_bytes(version))
    files = [
        _file_record(archive, archive.parent, ARCHIVE_SHA256),
        _file_record(library, archive.parent, LIBRARY_SHA256),
        _file_record(payload / "LICENSE", archive.parent, _hash_file(payload / "LICENSE")),
        _file_record(
            payload / "ThirdPartyNotices.txt",
            archive.parent,
            _hash_file(payload / "ThirdPartyNotices.txt"),
        ),
        _file_record(header_path, archive.parent, _hash_file(header_path)),
        _file_record(identity, archive.parent, _hash_file(identity)),
    ]
    _ = [public_dependency(item) for item in resolved]
    return files


def _transfer_candidate(
    quarantine: Path,
    plan: Mapping[str, Any],
    allowed: frozenset[str],
    checkpoint: Mapping[str, Any],
    opener: Opener,
    attempt: Attempt,
) -> list[dict[str, Any]]:
    projection = {
        row["path"]: row
        for row in route_projection(
            _mapping(checkpoint.get("candidateRoutes"), "route"),
            {"archive": {}, "metadata": {}},
        )["files"]
    }
    classes = {str(row["name"]): row for row in plan["routeClasses"]}
    records: list[dict[str, Any]] = []
    timeout = int(plan["transferPolicy"]["wholeTransferTimeoutSeconds"])
    for item in plan["files"]:
        relative = str(item["path"])
        route = _route_class(plan, relative)
        sealed = projection[relative]
        destination = quarantine.joinpath(*relative.split("/"))
        _mkdir(destination.parent)
        identity = plan["candidateIdentity"]

        def classify(
            urls: Sequence[str],
            statuses: Sequence[int],
            headers: Mapping[str, str],
            *,
            item: Mapping[str, Any] = item,
            route: Mapping[str, Any] = route,
            sealed: Mapping[str, Any] = sealed,
            relative: str = relative,
            identity: Mapping[str, Any] = identity,
        ) -> None:
            _candidate_classify(urls, statuses, headers, item, route, sealed, relative, identity)

        accepted = [attempt.accepted]
        try:
            result = transfer_once(
                str(item["sourceUrl"]),
                destination,
                expected_bytes=int(item["expectedBytes"]),
                redirect_status=int(route["redirectStatus"]),
                allowed_hosts=allowed,
                classify=classify,
                opener=opener,
                deadline=time.monotonic() + timeout,
                accepted=accepted,
            )
        finally:
            attempt.accepted = accepted[0]
        digest = str(result["digest"])
        _require_identity(item, digest, destination)
        if destination.suffix == ".json":
            _parse_json(destination)
        records.append(_file_record(destination, quarantine, digest))
    names = [str(item["path"]) for item in plan["files"]]
    if [row["path"] for row in records] != names:
        raise ExecutionError("inventory-mismatch")
    if sum(int(row["bytes"]) for row in records) != int(plan["logicalBytes"]):
        raise ExecutionError("inventory-mismatch")
    if _regular_files(quarantine) != names:
        raise ExecutionError("inventory-mismatch")
    _ = classes
    return records


def _candidate_classify(
    urls: Sequence[str],
    statuses: Sequence[int],
    headers: Mapping[str, str],
    item: Mapping[str, Any],
    route: Mapping[str, Any],
    sealed: Mapping[str, Any],
    relative: str,
    identity: Mapping[str, Any],
) -> None:
    expected = int(item["expectedBytes"])
    _terminal_guards(headers, expected)
    terminal = _durable(urls[-1])
    object_id = None
    if str(route["name"]) == "lfs-payload":
        object_id = str(terminal["path"]).rsplit("/", 1)[-1]
    code = evaluate_chain(
        urls,
        statuses,
        route_class=str(route["name"]),
        artifact=relative,
        allowed_paths=[str(path) for path in route["paths"]],
        repository=str(identity["repository"]),
        revision=str(identity["revision"]),
        origin_host=str(route["originHost"]),
        terminal_host=str(route["terminalHost"]),
        path_prefix=str(route["pathPrefix"]),
        redirect_status=int(route["redirectStatus"]),
        expected_bytes=expected,
        content_length=expected,
        namespace=_optional_text(route.get("namespace")),
        object_id=object_id,
        max_redirects=int(route["maxRedirects"]),
    )
    if code != "ok":
        raise ExecutionError(code)
    if terminal["host"] != sealed["terminalHost"] or terminal["path"] != sealed["terminalPath"]:
        raise ExecutionError("route-class-mismatch")
    if list(statuses) != list(sealed["statusSequence"]):
        raise ExecutionError("route-class-mismatch")
    etag = headers.get("etag", "").strip().strip('"')
    if sealed.get("linkedIdentity") not in {None, etag}:
        raise ExecutionError("path-identity-mismatch")


def _load_proof(
    payload: Path,
    quarantine: Path,
    header: str,
    plan: Mapping[str, Any],
    historical: tuple[Path, Path],
    launcher: Callable[[Path, Path, str], dict[str, Any]] | None,
) -> dict[str, Any]:
    if not child_source_prohibits_run():
        raise ExecutionError("load-proof")
    if launcher is not None:
        proof = launcher(payload, quarantine, header)
    else:
        proof = _launch_hardened(payload, quarantine, header, plan, historical)
    if proof.get("runInvoked") is not False or proof.get("sessionCreated") is not True:
        raise ExecutionError("load-proof")
    if (
        proof.get("inferencePerformed") is not False
        or proof.get("tokenizerInitialized") is not False
    ):
        raise ExecutionError("load-proof")
    if proof.get("passed") is not True:
        raise ExecutionError("load-proof")
    return proof


def _launch_hardened(
    payload: Path,
    quarantine: Path,
    header: str,
    plan: Mapping[str, Any],
    historical: tuple[Path, Path],
) -> dict[str, Any]:
    arguments = _proof_arguments(header)
    policy = plan["loadProofPolicy"]
    limits = ResourceLimits(
        memory_max_bytes=int(policy["memoryMaxBytes"]),
        tasks_max=int(policy["tasksMax"]),
        cpu_seconds=int(policy["cpuSeconds"]),
        address_space_bytes=int(policy["addressSpaceBytes"]),
        file_size_bytes=int(policy["childFileSizeBytes"]),
        open_files=int(policy["openFiles"]),
        wall_clock_seconds=float(policy["wallClockSeconds"]),
        stdout_bytes=int(policy["stdoutBytes"]),
        stderr_bytes=int(policy["stderrBytes"]),
    )
    library = payload / LIBRARY_NAME
    mounts = (
        Mount(str(payload), "/verified-runtime", True),
        Mount(str(quarantine), "/verified-model", True),
        *approved_runtime_mounts(library),
    )
    for mount in mounts:
        source = Path(mount.source).resolve()
        for root in historical:
            try:
                source.relative_to(root.resolve())
            except ValueError:
                continue
            raise ExecutionError("mount")
    sampler = ScopeSampler()
    started = time.monotonic()
    try:
        result = execute_hardened(
            _CHILD,
            arguments,
            limits=limits,
            environment=(("ORT_DISABLE_TELEMETRY", "1"),),
            extra_mounts=mounts,
            observer=sampler,
        )
    except HardenedExecutionError as exc:
        raise ExecutionError("load-proof") from exc
    report = _report(result)
    if "--unshare-net" not in result.argv or result.cleanup != "reaped":
        raise ExecutionError("load-proof")
    if result.exit_classification != "success":
        raise ExecutionError("load-proof")
    network = report.get("network")
    if (
        not isinstance(network, dict)
        or network.get("ipv4") == "reached"
        or network.get("dns") == "reached"
    ):
        raise ExecutionError("load-proof")
    peak = None
    if isinstance(sampler.last_complete, dict):
        peak = sampler.last_complete.get("cgroupPeakBytes")
    return {
        "cgroupPeakBytes": peak if isinstance(peak, int) else None,
        "inferencePerformed": False,
        "inputCount": report.get("inputCount"),
        "networkDenied": True,
        "outputCount": report.get("outputCount"),
        "passed": report.get("loadStatus") == "loaded" and report.get("sessionCreated") is True,
        "provider": "CPUExecutionProvider",
        "runInvoked": False,
        "sessionCreated": report.get("sessionCreated") is True,
        "tokenizerInitialized": False,
        "wallSeconds": round(time.monotonic() - started, 3),
    }


def _proof_arguments(header: str) -> tuple[str, ...]:
    try:
        indexes = ort_api_indices(header)
        if CPU_TABLE_MEMBER in indexes:
            raise ExecutionError("provider-unresolved")
        mapping = {
            "api_version": ort_api_version(header),
            "create_env": indexes["CreateEnv"],
            "create_session": indexes["CreateSession"],
            "create_session_options": indexes["CreateSessionOptions"],
            "disable_telemetry": indexes["DisableTelemetryEvents"],
            "get_error_code": indexes["GetErrorCode"],
            "get_error_message": indexes["GetErrorMessage"],
            "input_count": indexes["SessionGetInputCount"],
            "logging_level": logging_level_error(header),
            "output_count": indexes["SessionGetOutputCount"],
            "release_env": indexes["ReleaseEnv"],
            "release_session": indexes["ReleaseSession"],
            "release_session_options": indexes["ReleaseSessionOptions"],
            "release_status": indexes["ReleaseStatus"],
            "use_arena": CONTRACT_USE_ARENA,
        }
    except (KeyError, RuntimeStagingError) as exc:
        raise ExecutionError("provider-unresolved") from exc
    if set(mapping) != PROOF_ARGUMENT_NAMES or "Run" in mapping:
        raise ExecutionError("load-proof")
    return tuple(f"{name}={value}" for name, value in sorted(mapping.items()))


def _write_seals(
    staging: Path,
    quarantine: Path,
    plan: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    runtime_files: list[dict[str, Any]],
    candidate_files: list[dict[str, Any]],
    graph: Mapping[str, Any],
    proof: Mapping[str, Any],
    attempt: Attempt,
) -> dict[str, Any]:
    document: dict[str, Any] = {
        "attemptId": ATTEMPT_ID,
        "candidateExecuted": False,
        "candidateFiles": candidate_files,
        "checkpointDigest": str(checkpoint["checkpointDigest"]),
        "graphDigest": sha256_text(canonical_dumps(dict(graph))),
        "graphPassed": True,
        "loadProof": dict(proof),
        "planDigest": PLAN_DIGEST,
        "protocolDigest": plan["protocol"]["protocolDigest"],
        "runInvoked": False,
        "runtimeFiles": runtime_files,
        "selectionOutcome": "no-selection",
        "state": attempt.state,
    }
    sealed = _digest_seal(document)
    _write_json(staging / "verification-seal.json", sealed)
    _write_json(quarantine / "verification-seal.json", sealed)
    return sealed


def _promote(source: Path, destination: Path) -> None:
    os.chmod(source, 0o700)
    try:
        promote_no_replace(source, destination, repository=repo_root())
    except (PromotionError, OSError) as exc:
        raise ExecutionError("promotion") from exc
    if stat.S_IMODE(destination.lstat().st_mode) != 0o500:
        raise ExecutionError("promotion")


def _reverify(root: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    seal_path = root / "verification-seal.json"
    loaded = _read_object(seal_path)
    body = {key: value for key, value in loaded.items() if key != "sealDigest"}
    if sha256_text(canonical_dumps(body)) != loaded.get("sealDigest"):
        raise ExecutionError("seal")
    for row in rows:
        path = root.joinpath(*str(row["path"]).split("/"))
        if path.is_symlink() or not path.is_file():
            raise ExecutionError("seal")
        if path.stat().st_size != int(row["bytes"]) or _hash_file(path) != row["sha256"]:
            raise ExecutionError("seal")


def _extract(archive: Path, payload: Path) -> str:
    seen = {"factory": 0, "header": 0, "library": 0, "license": 0, "notice": 0}
    factory: list[str] = []
    try:
        with tarfile.open(archive, "r:gz") as tar:
            for member in tar.getmembers():
                _extract_member(tar, member, payload, seen, factory)
    except (tarfile.TarError, OSError) as exc:
        raise ExecutionError("unexpected-file") from exc
    if seen != {"factory": 1, "header": 1, "library": 1, "license": 1, "notice": 1}:
        raise ExecutionError("unexpected-file")
    return factory[0]


def _extract_member(
    tar: tarfile.TarFile,
    member: tarfile.TarInfo,
    payload: Path,
    seen: dict[str, int],
    factory: list[str],
) -> None:
    kind = (
        "symlink"
        if member.issym() or member.islnk()
        else "regular"
        if member.isfile()
        else "directory"
        if member.isdir()
        else "other"
    )
    if kind == "symlink" and _link_escapes(member):
        raise ExecutionError("unexpected-file")
    disposition = member_disposition(member.name, "regular" if kind == "regular" else kind)
    if disposition == "rejected" or kind == "other":
        raise ExecutionError("unexpected-file")
    if kind != "regular":
        return
    base = member.name.rsplit("/", 1)[-1]
    if base == "cpu_provider_factory.h":
        if not member.name.endswith("/include/cpu_provider_factory.h"):
            raise ExecutionError("unexpected-file")
        try:
            factory.append(_member_bytes(tar, member).decode("utf-8"))
        except UnicodeError as exc:
            raise ExecutionError("provider-unresolved") from exc
        seen["factory"] += 1
        return
    if "provider" in base or "custom" in base:
        return
    data = _member_bytes(tar, member)
    if base == LIBRARY_NAME:
        _write_bytes(payload / LIBRARY_NAME, data)
        seen["library"] += 1
    elif base == "LICENSE":
        _write_bytes(payload / "LICENSE", data)
        seen["license"] += 1
    elif base == "ThirdPartyNotices.txt":
        _write_bytes(payload / "ThirdPartyNotices.txt", data)
        seen["notice"] += 1
    elif base == "onnxruntime_c_api.h":
        _mkdir(payload / "include")
        _write_bytes(payload / "include" / base, data)
        seen["header"] += 1


def _member_bytes(tar: tarfile.TarFile, member: tarfile.TarInfo) -> bytes:
    if member.size < 0 or member.size > 134_217_728:
        raise ExecutionError("size-mismatch")
    extracted = tar.extractfile(member)
    if extracted is None:
        raise ExecutionError("unexpected-file")
    data = extracted.read()
    if len(data) != member.size:
        raise ExecutionError("size-mismatch")
    return data


def _write_exact(
    body: ByteSource,
    destination: Path,
    expected: int,
    deadline: float,
    accepted: list[int],
) -> str:
    _mkdir(destination.parent)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    try:
        descriptor = os.open(destination, flags, 0o644)
    except OSError as exc:
        raise ExecutionError("transfer-rejected") from exc
    digest = hashlib.sha256()
    total = 0
    try:
        while total < expected:
            if time.monotonic() > deadline:
                raise ExecutionError("timeout")
            chunk = body.read(min(65536, expected - total))
            if not chunk:
                raise ExecutionError("size-mismatch")
            view = chunk
            while view:
                written = os.write(descriptor, view)
                if written <= 0:
                    raise ExecutionError("transfer-rejected")
                view = view[written:]
            digest.update(chunk)
            total += len(chunk)
            accepted[0] += len(chunk)
        if body.read(1):
            raise ExecutionError("size-mismatch")
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.chmod(destination, 0o444)
    fsync_directory(destination.parent)
    if total != expected:
        raise ExecutionError("size-mismatch")
    return digest.hexdigest()


def _finish(
    attempt: Attempt,
    state_path: Path,
    disposition: str,
    *,
    approval_bound: bool = False,
) -> dict[str, Any]:
    document = {
        "acceptedBodyBytes": attempt.accepted,
        "approvalBound": approval_bound,
        "attemptId": ATTEMPT_ID if approval_bound else "not-issued",
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "disposition": disposition,
        "empiricalScreenPassed": False,
        "events": attempt.events,
        "failureCode": attempt.code,
        "phase": attempt.phase,
        "productionReady": False,
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "state": attempt.state,
        "status": "ok" if disposition == SUCCESS else "failed",
        "verdict": _VERDICTS[disposition],
        "weightedScore": None,
    }
    try:
        _quiet_query(document, "signed-query")
        state_path.parent.mkdir(mode=0o700, exist_ok=True)
        _write_private(state_path, document)
    except (OSError, ExecutionError, RestoredPreflightError):
        return document
    return document


def _disposition(attempt: Attempt) -> str:
    if attempt.state == "promoted" and attempt.code == "none":
        return SUCCESS
    if attempt.state == "approval-withheld" or attempt.code == "approval":
        return "operator-approval-withheld"
    if attempt.phase == "runtime":
        return "runtime-acquisition-failed"
    if attempt.phase == "candidate":
        return "candidate-acquisition-failed"
    if attempt.phase == "graph" or attempt.code in {
        "inspection-failed",
        "external-data-escape",
        "custom-operator-unresolved",
    }:
        return "graph-inspection-failed"
    if attempt.phase == "load" or attempt.code == "load-proof":
        return "load-proof-failed"
    if attempt.phase == "promotion" or attempt.code in {"promotion", "seal"}:
        return "promotion-withheld"
    if attempt.code == "metadata":
        return "blocked-by-unresolved-authority"
    return "acquisition-stopped-with-evidence"


def _legal_failure(state: str, code: str) -> str | None:
    if state == "awaiting-operator-approval":
        preferred = ["approval-withheld"]
    elif state == "approved":
        preferred = ["preflight-failed"]
    else:
        mapped = {
            "content-length-mismatch": "size-mismatch",
            "custom-operator-unresolved": "custom-operator-unresolved",
            "external-data-escape": "external-data-escape",
            "inspection-failed": "inspection-failed",
            "inventory-mismatch": "inventory-mismatch",
            "load-proof": "load-proof-failed",
            "local-digest-mismatch": "local-digest-mismatch",
            "promotion": "promotion-failed",
            "provider-unresolved": "provider-unresolved",
            "seal": "seal-failed",
            "size-mismatch": "size-mismatch",
            "timeout": "transfer-rejected",
            "unexpected-file": "inventory-mismatch",
            "upstream-identity-mismatch": "upstream-identity-mismatch",
        }.get(code, "transfer-rejected")
        preferred = [mapped, "transfer-rejected", "cleanup-required"]
    for item in preferred:
        if (state, item) in _EDGES:
            return item
    return None


def _root_rows(document: Mapping[str, Any]) -> list[tuple[str, str]]:
    rows = document.get("roots", document.get("proposedRoots"))
    if not isinstance(rows, list) or len(rows) != 4:
        raise ExecutionError("approval")
    pairs = []
    for row in rows:
        if not isinstance(row, Mapping):
            raise ExecutionError("approval")
        root_class = str(row.get("rootClass"))
        path = str(row.get("path"))
        parts = Path(path).parts
        if root_class not in {
            "runtime-staging",
            "runtime-verified",
            "candidate-quarantine",
            "candidate-verified",
        }:
            raise ExecutionError("approval")
        if _PREFIX not in parts or parts[-1] != root_class or parts[-2] != ATTEMPT_ID:
            raise ExecutionError("root")
        pairs.append((root_class, path))
    return sorted(pairs)


def _roots(approval: Mapping[str, Any]) -> dict[str, str]:
    return {root_class: path for root_class, path in _root_rows(approval)}


def _absent(roots: Mapping[str, str]) -> None:
    for path in roots.values():
        candidate = Path(path)
        if candidate.exists() or candidate.is_symlink():
            raise ExecutionError("existing-path")


def _create_sources(staging: Path, quarantine: Path) -> None:
    if staging.parent != quarantine.parent:
        raise ExecutionError("root")
    _mkdir(staging.parent.parent)
    _mkdir(staging.parent)
    _mkdir(staging)
    _mkdir(quarantine)


def _route_class(plan: Mapping[str, Any], relative: str) -> dict[str, Any]:
    found = [row for row in plan["routeClasses"] if relative in row["paths"]]
    if len(found) != 1:
        raise ExecutionError("route-class-mismatch")
    return dict(found[0])


def _require_identity(item: Mapping[str, Any], digest: str, path: Path) -> None:
    if path.stat().st_size != int(item["expectedBytes"]):
        raise ExecutionError("size-mismatch")
    kind = str(item["upstreamIdentity"])
    expected = item.get("expectedLocalSha256")
    if kind in {"sha256", "canonical-template-digest"}:
        if digest != expected:
            raise ExecutionError("upstream-identity-mismatch")
    elif kind == "unavailable":
        if expected is not None or item.get("localSha256Required") is not True:
            raise ExecutionError("inventory-mismatch")
    else:
        raise ExecutionError("inventory-mismatch")
    if _hash_file(path) != digest:
        raise ExecutionError("local-digest-mismatch")


def _parse_json(path: Path) -> None:
    payload = path.read_bytes()
    try:
        json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ExecutionError("inventory-mismatch") from exc
    if path.read_bytes() != payload:
        raise ExecutionError("inventory-mismatch")


def _rehash(rows: Sequence[Mapping[str, Any]], root: Path) -> None:
    for row in rows:
        path = root.joinpath(*str(row["path"]).split("/"))
        if _hash_file(path) != row["sha256"] or path.stat().st_size != int(row["bytes"]):
            raise ExecutionError("local-digest-mismatch")


def _regular_files(root: Path) -> list[str]:
    found: list[str] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or path.is_dir():
            if path.is_symlink():
                raise ExecutionError("unexpected-file")
            continue
        if (
            not path.is_file()
            or stat.S_ISCHR(path.stat().st_mode)
            or stat.S_ISBLK(path.stat().st_mode)
        ):
            raise ExecutionError("unexpected-file")
        if stat.S_ISFIFO(path.stat().st_mode) or stat.S_ISSOCK(path.stat().st_mode):
            raise ExecutionError("unexpected-file")
        found.append(path.relative_to(root).as_posix())
    return found


def _file_projection(row: Mapping[str, Any]) -> dict[str, Any]:
    terminal = row.get("terminal") if isinstance(row.get("terminal"), Mapping) else {}
    return {
        "contentLength": row.get("contentLength"),
        "linkedIdentity": row.get("linkedIdentity"),
        "path": row.get("path"),
        "result": row.get("result"),
        "routeClass": row.get("routeClass"),
        "statusSequence": list(row.get("statusSequence") or []),
        "terminalHost": row.get("terminalHost"),
        "terminalPath": terminal.get("path") if isinstance(terminal, Mapping) else None,
    }


def _endpoint_projection(row: Mapping[str, Any]) -> dict[str, Any]:
    terminal = row.get("terminal") if isinstance(row.get("terminal"), Mapping) else {}
    return {
        "contentLength": row.get("contentLength"),
        "result": row.get("result"),
        "statusSequence": list(row.get("statusSequence") or []),
        "terminalHost": row.get("terminalHost"),
        "terminalPath": terminal.get("path") if isinstance(terminal, Mapping) else None,
    }


def _terminal_guards(headers: Mapping[str, str], expected: int) -> None:
    if headers.get("content-length") != str(expected):
        raise ExecutionError("content-length-mismatch")
    encoding = headers.get("content-encoding")
    if encoding not in {None, "", "identity"}:
        raise ExecutionError("transfer-rejected")
    if "set-cookie" in headers:
        raise ExecutionError("unexpected-host")


def _dynamic_symbols(path: Path) -> str:
    if shutil.which("nm") is not None:
        command = ["nm", "-D", str(path)]
    else:
        command = ["readelf", "-Ws", str(path)]
    completed = subprocess.run(command, check=False, shell=False, capture_output=True, text=True)
    if completed.returncode != 0:
        raise ExecutionError("provider-unresolved")
    return completed.stdout


def _file_record(path: Path, root: Path, digest: str) -> dict[str, Any]:
    return {
        "bytes": path.stat().st_size,
        "path": path.relative_to(root).as_posix(),
        "sha256": digest,
    }


def _named(rows: Sequence[Mapping[str, Any]], name: str) -> Mapping[str, Any]:
    found = [row for row in rows if str(row["path"]) == name]
    if len(found) != 1:
        raise ExecutionError("inventory-mismatch")
    return found[0]


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _digest_seal(document: Mapping[str, Any]) -> dict[str, Any]:
    body = dict(document)
    body["sealDigest"] = sha256_text(canonical_dumps(body))
    _quiet_query(body, "seal")
    return body


def _write_json(path: Path, document: Mapping[str, Any]) -> None:
    _quiet_query(document, "seal")
    _write_bytes(path, (canonical_dumps(dict(document)) + "\n").encode("utf-8"))


def _write_private(path: Path, document: Mapping[str, Any]) -> None:
    payload = (canonical_dumps(document) + "\n").encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW
    descriptor = os.open(path, flags, 0o600)
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.chmod(path, 0o600)


def _write_bytes(path: Path, payload: bytes) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    descriptor = os.open(path, flags, 0o644)
    try:
        view = payload
        while view:
            written = os.write(descriptor, view)
            if written <= 0:
                raise ExecutionError("transfer-rejected")
            view = view[written:]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.chmod(path, 0o444)


def _consume(path: Path) -> None:
    path.parent.mkdir(mode=0o700, exist_ok=True)
    payload = (canonical_dumps({"attemptId": ATTEMPT_ID, "consumed": True}) + "\n").encode()
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileExistsError as exc:
        raise ExecutionError("attempt-reuse") from exc
    try:
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _mkdir(path: Path) -> None:
    if path.is_symlink():
        raise ExecutionError("symlink")
    if path.is_dir():
        os.chmod(path, 0o700)
        return
    try:
        path.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise ExecutionError("existing-path") from exc
    os.chmod(path, 0o700)


def _read_object(path: Path) -> dict[str, Any]:
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ExecutionError("approval") from exc
    if not isinstance(loaded, dict):
        raise ExecutionError("approval")
    return loaded


def _mapping(value: object, code: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ExecutionError(code)
    return dict(value)


def _quiet_query(document: Mapping[str, Any], code: str) -> None:
    try:
        _reject_query(document)
    except RestoredPreflightError as exc:
        raise ExecutionError(code) from exc


def _optional_text(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ExecutionError("route-class-mismatch")
    return value


def _host(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname is None or parts.username or parts.password:
        raise ExecutionError("scheme-downgrade")
    if parts.port not in (None, 443):
        raise ExecutionError("unexpected-host")
    return parts.hostname.lower()


def _durable(url: str) -> dict[str, Any]:
    try:
        return durable_request(url)
    except RoutePolicyError as exc:
        raise ExecutionError(exc.code) from exc


def _link_escapes(member: tarfile.TarInfo) -> bool:
    link = member.linkname
    if link.startswith("/") or ".." in link.split("/"):
        return True
    return False


def _discard(body: ByteSource) -> None:
    try:
        while body.read(65536):
            pass
    finally:
        body.close()


def _report(result: ExecutionResult) -> dict[str, Any]:
    try:
        loaded = json.loads(result.report.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ExecutionError("load-proof") from exc
    if not isinstance(loaded, dict):
        raise ExecutionError("load-proof")
    return loaded


class _ResponseBody:
    def __init__(
        self, connection: http.client.HTTPSConnection, response: http.client.HTTPResponse
    ) -> None:
        self._connection = connection
        self._response = response

    def read(self, size: int) -> bytes:
        return self._response.read(size)

    def close(self) -> None:
        self._response.close()
        self._connection.close()


def live_get(url: str) -> tuple[int, Mapping[str, str], ByteSource]:
    """GET one HTTPS URL without following redirects."""
    host = _host(url)
    parts = urlsplit(url)
    connection = http.client.HTTPSConnection(host, timeout=30, context=ssl.create_default_context())
    try:
        connection.connect()
        if connection.sock is not None:
            connection.sock.settimeout(120)
        target = parts.path or "/"
        if parts.query:
            target = f"{target}?{parts.query}"
        connection.request(
            "GET",
            target,
            headers={
                "Accept": "*/*",
                "Connection": "close",
                "User-Agent": "patchpilot-intelligence-evals/track12n",
            },
        )
        response = connection.getresponse()
        headers = {key.lower(): value for key, value in response.getheaders()}
        return int(response.status), headers, _ResponseBody(connection, response)
    except ExecutionError:
        connection.close()
        raise
    except (TimeoutError, OSError, http.client.HTTPException) as exc:
        connection.close()
        raise ExecutionError("transfer-rejected") from exc
