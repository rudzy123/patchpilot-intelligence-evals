"""Candidate-parameterized acquisition executor.

One orchestration entrypoint validates sealed inputs, consumes one attempt,
transfers through an injected transport, verifies inventory, inspects a graph
through an injected interface, proves a CPU-only no-Run load through an
injected launcher, seals, promotes without replacement, and re-verifies.

This module does not download a live payload, load ONNX Runtime, create a
real session, or call Run. Historical attempt-bound executors stay unchanged.
"""

from __future__ import annotations

import hashlib
import json
import os
import tarfile
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlsplit

from patchpilot_intelligence_evals.acquisition_attempt_journal import (
    GENESIS,
    JournalError,
    append_event,
    load_journal,
)
from patchpilot_intelligence_evals.acquisition_candidate_descriptor import (
    DescriptorError,
    validate_descriptor,
)
from patchpilot_intelligence_evals.acquisition_code_identity import (
    IdentityError,
    IdentityProbe,
    require_code_identity,
)
from patchpilot_intelligence_evals.acquisition_durable_root import (
    DurableRootError,
    assess_durable_root,
    require_same_device,
)
from patchpilot_intelligence_evals.acquisition_graph_policy import (
    GraphPolicyError,
    inspect_with_proposed_policy,
)
from patchpilot_intelligence_evals.acquisition_promotion import PromotionError, promote_no_replace
from patchpilot_intelligence_evals.candidate_inventory_verification import (
    InventoryVerificationError,
    executor_failure_code,
    verify_transferred_inventory,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.filesystem_identity import fsync_directory
from patchpilot_intelligence_evals.schemas import repo_root

ENTRYPOINT = "execute_acquisition"
SUCCESS = "candidate-and-runtime-verified-and-promoted"
_DIGEST = frozenset("0123456789abcdef")
_FAILURE_STATES = {
    "approval": "approval-withheld",
    "preflight": "preflight-failed",
    "transfer": "transfer-rejected",
    "inventory": "inventory-mismatch",
    "graph": "inspection-failed",
    "load": "load-proof-failed",
    "seal": "seal-failed",
    "promotion": "promotion-failed",
}


class ExecutionError(ValueError):
    """The attempt stopped. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class ByteSource(Protocol):
    """A response body."""

    def read(self, size: int) -> bytes: ...

    def close(self) -> None: ...


class Transport(Protocol):
    """Open one URL and return status, headers, and an unread body."""

    def get(self, url: str) -> tuple[int, Mapping[str, str], ByteSource]: ...


class Clock(Protocol):
    """Return a durable timestamp."""

    def now(self) -> str: ...


class GraphInspector(Protocol):
    """Inspect one verified-unsealed graph without creating a session."""

    def inspect(
        self, graph_path: Path, candidate_root: Path, *, external_bytes: int
    ) -> dict[str, Any]: ...


class LoadProofLauncher(Protocol):
    """Prove a CPU-only no-Run load. The launcher must not call Run."""

    def prove(self, runtime_root: Path, candidate_root: Path) -> dict[str, Any]: ...


class ProposedGraphInspector:
    """Default graph-inspection interface for the proposed allowlist."""

    def inspect(
        self, graph_path: Path, candidate_root: Path, *, external_bytes: int
    ) -> dict[str, Any]:
        try:
            return inspect_with_proposed_policy(
                graph_path, candidate_root, external_bytes=external_bytes
            )
        except GraphPolicyError as exc:
            raise ExecutionError(exc.code) from exc


def execute_acquisition(
    *,
    plan: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    approval: Mapping[str, Any],
    descriptor: Mapping[str, Any],
    identity: IdentityProbe,
    transport: Transport,
    clock: Clock,
    inspector: GraphInspector,
    launcher: LoadProofLauncher,
    journal_path: Path,
    consumption_path: Path,
    roots: Mapping[str, Path],
    consumed_attempts: frozenset[str],
    mode: str,
    repository: Path | None = None,
    fail_at: str | None = None,
    inject: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Run one parameterized acquisition. Synthetic tests use this entrypoint."""
    repo = repo_root() if repository is None else repository
    consumed = False
    previous = GENESIS
    sequence = 0
    state = "awaiting-operator-approval"
    phase = "approval"
    accepted = 0
    failure = "none"
    exception_type: str | None = None
    try:
        bound = validate_descriptor(descriptor)
        _require_mode(mode)
        _bind(plan, checkpoint, approval, bound, consumed_attempts)
        identity_doc = require_code_identity(identity)
        if approval.get("executorCommitSha") != identity_doc["commitSha"]:
            raise ExecutionError("unverified-commit")
        if checkpoint.get("executorCommitSha") != identity_doc["commitSha"]:
            raise ExecutionError("unverified-commit")
        _require_roots(roots, repo, mode, checkpoint)
        journal_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        consumption_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if consumption_path.exists() or consumption_path.is_symlink():
            raise ExecutionError("attempt-reuse")
        _consume(consumption_path, str(approval["attemptId"]))
        consumed = True
        sequence, previous, state = _record(
            journal_path,
            clock,
            sequence,
            previous,
            phase,
            state,
            "approved",
            "none",
            None,
        )
        _inject(inject, fail_at, "preflight")
        phase = "preflight"
        sequence, previous, state = _record(
            journal_path, clock, sequence, previous, phase, state, "transferring", "none", None
        )
        _inject(inject, fail_at, "transfer")
        phase = "transfer"
        staging = roots["runtime-staging"]
        quarantine = roots["candidate-quarantine"]
        _create_root(staging)
        _create_root(quarantine)
        runtime_files, accepted = _transfer_runtime(bound, plan, transport, staging, accepted)
        extracted = _extract_runtime(
            staging / str(bound["runtimeArchiveName"]), staging / "payload", bound
        )
        runtime_files = [*runtime_files, *extracted]
        candidate_files, accepted = _transfer_candidate(bound, transport, quarantine, accepted)
        sequence, previous, state = _record(
            journal_path, clock, sequence, previous, phase, state, "transferred", "none", None
        )
        _inject(inject, fail_at, "inventory")
        phase = "inventory"
        sequence, previous, state = _record(
            journal_path, clock, sequence, previous, phase, state, "verifying", "none", None
        )
        _verify_inventory(quarantine, bound, candidate_files)
        _rehash(runtime_files, staging)
        sequence, previous, state = _record(
            journal_path,
            clock,
            sequence,
            previous,
            phase,
            state,
            "verified-unsealed",
            "none",
            None,
        )
        _inject(inject, fail_at, "graph")
        phase = "graph"
        sequence, previous, state = _record(
            journal_path, clock, sequence, previous, phase, state, "inspecting", "none", None
        )
        graph_path = quarantine.joinpath(*str(bound["graphPath"]).split("/"))
        external = bound["externalDataPaths"][0]
        external_file = quarantine.joinpath(*str(external).split("/"))
        graph = inspector.inspect(
            graph_path, quarantine, external_bytes=external_file.stat().st_size
        )
        _inject(inject, fail_at, "load")
        phase = "load"
        sequence, previous, state = _record(
            journal_path,
            clock,
            sequence,
            previous,
            phase,
            state,
            "load-proof-pending",
            "none",
            None,
        )
        proof = launcher.prove(staging / "payload", quarantine)
        _require_proof(proof)
        sequence, previous, state = _record(
            journal_path,
            clock,
            sequence,
            previous,
            phase,
            state,
            "load-proof-passed",
            "none",
            None,
        )
        _inject(inject, fail_at, "seal")
        phase = "seal"
        seal = _write_seals(
            staging,
            quarantine,
            plan,
            checkpoint,
            approval,
            runtime_files,
            candidate_files,
            graph,
            proof,
        )
        sequence, previous, state = _record(
            journal_path, clock, sequence, previous, phase, state, "sealed", "none", None
        )
        _inject(inject, fail_at, "promotion")
        phase = "promotion"
        sequence, previous, state = _record(
            journal_path,
            clock,
            sequence,
            previous,
            phase,
            state,
            "promotion-ready",
            "none",
            None,
        )
        _promote(staging, roots["runtime-verified"], repo)
        _promote(quarantine, roots["candidate-verified"], repo)
        _reverify(roots["runtime-verified"], seal["runtimeFiles"])
        _reverify(roots["candidate-verified"], seal["candidateFiles"])
        sequence, previous, state = _record(
            journal_path, clock, sequence, previous, phase, state, "promoted", "none", None
        )
        return _result(
            disposition=SUCCESS,
            state=state,
            phase=phase,
            failure="none",
            accepted=accepted,
            consumed=True,
            journal_path=journal_path,
            exception_type=None,
        )
    except JournalError as exc:
        return _result(
            disposition="acquisition-stopped-with-evidence",
            state=state,
            phase=phase,
            failure="evidence-incomplete",
            accepted=accepted,
            consumed=consumed,
            journal_path=journal_path,
            exception_type=type(exc).__name__,
            evidence_complete=False,
        )
    except (
        ExecutionError,
        DescriptorError,
        IdentityError,
        DurableRootError,
        InventoryVerificationError,
        GraphPolicyError,
        PromotionError,
    ) as exc:
        code = _code(exc)
        failure = code
        if consumed:
            try:
                nxt = _FAILURE_STATES.get(phase, "transfer-rejected")
                sequence, previous, state = _record(
                    journal_path,
                    clock,
                    sequence,
                    previous,
                    phase,
                    state,
                    nxt,
                    code,
                    None,
                )
            except JournalError:
                return _result(
                    disposition="acquisition-stopped-with-evidence",
                    state=state,
                    phase=phase,
                    failure="evidence-incomplete",
                    accepted=accepted,
                    consumed=True,
                    journal_path=journal_path,
                    exception_type="JournalError",
                    evidence_complete=False,
                )
        return _result(
            disposition=_disposition(phase, code, consumed),
            state=state,
            phase=phase,
            failure=failure,
            accepted=accepted,
            consumed=consumed,
            journal_path=journal_path,
            exception_type=None,
        )
    except Exception as exc:
        if not consumed:
            return _result(
                disposition="operator-approval-withheld",
                state=state,
                phase=phase,
                failure="approval",
                accepted=accepted,
                consumed=False,
                journal_path=journal_path,
                exception_type=type(exc).__name__,
            )
        exception_type = type(exc).__name__
        try:
            sequence, previous, state = _record(
                journal_path,
                clock,
                sequence,
                previous,
                phase,
                state,
                "cleanup-required",
                "unclassified-error",
                exception_type,
            )
        except JournalError:
            return _result(
                disposition="acquisition-stopped-with-evidence",
                state=state,
                phase=phase,
                failure="evidence-incomplete",
                accepted=accepted,
                consumed=True,
                journal_path=journal_path,
                exception_type=exception_type,
                evidence_complete=False,
            )
        return _result(
            disposition="acquisition-stopped-with-evidence",
            state=state,
            phase=phase,
            failure="unclassified-error",
            accepted=accepted,
            consumed=True,
            journal_path=journal_path,
            exception_type=exception_type,
        )


def _require_mode(mode: str) -> None:
    if mode == "live":
        raise ExecutionError("live-execution-blocked")
    if mode != "synthetic":
        raise ExecutionError("mode")


def _bind(
    plan: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    approval: Mapping[str, Any],
    descriptor: Mapping[str, Any],
    consumed_attempts: frozenset[str],
) -> None:
    plan_digest = _digest(plan.get("planDigest"), "approval")
    checkpoint_digest = _digest(checkpoint.get("checkpointDigest"), "approval")
    if sha256_text(canonical_dumps(_without(plan, "planDigest"))) != plan_digest:
        raise ExecutionError("approval")
    if sha256_text(canonical_dumps(_without(checkpoint, "checkpointDigest"))) != checkpoint_digest:
        raise ExecutionError("approval")
    if approval.get("planDigest") != plan_digest:
        raise ExecutionError("approval")
    if approval.get("checkpointDigest") != checkpoint_digest:
        raise ExecutionError("approval")
    if checkpoint.get("planDigest") != plan_digest:
        raise ExecutionError("approval")
    attempt = approval.get("attemptId")
    if not isinstance(attempt, str) or len(attempt) != 64 or set(attempt) - _DIGEST:
        raise ExecutionError("approval")
    if checkpoint.get("attemptId") != attempt:
        raise ExecutionError("approval")
    if attempt in consumed_attempts:
        raise ExecutionError("attempt-reuse")
    if approval.get("singleUse") is not True:
        raise ExecutionError("approval")
    if approval.get("candidateId") != descriptor.get("candidateId"):
        raise ExecutionError("approval")
    if plan.get("candidateId") != descriptor.get("candidateId"):
        raise ExecutionError("approval")
    if approval.get("executorCommitSha") != checkpoint.get("executorCommitSha"):
        raise ExecutionError("approval")
    if (
        plan.get("provider") != "CPUExecutionProvider"
        or plan.get("run") != "mechanically-prohibited"
    ):
        raise ExecutionError("approval")
    if checkpoint.get("stale") is True:
        raise ExecutionError("stale-checkpoint")


def _require_roots(
    roots: Mapping[str, Path], repository: Path, mode: str, checkpoint: Mapping[str, Any]
) -> None:
    required = (
        "runtime-staging",
        "runtime-verified",
        "candidate-quarantine",
        "candidate-verified",
    )
    if set(roots) != set(required):
        raise ExecutionError("root")
    paths = tuple(roots[name] for name in required)
    if mode == "synthetic":
        for path in paths:
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    for path in paths:
        if path.exists() or path.is_symlink():
            raise ExecutionError("existing-path")
        if _inside(path, repository):
            raise ExecutionError("repository-path")
        if not path.parent.is_dir():
            raise ExecutionError("root")
    require_same_device(tuple(path.parent for path in paths))
    if mode == "live":
        parent = paths[0].parent
        assess_durable_root(
            parent,
            repository=repository,
            filesystem_type=str(checkpoint.get("filesystemType")),
            free_bytes=int(checkpoint.get("actualFreeBytes", 0)),
            required_bytes=int(checkpoint.get("requiredFreeBytes", 1)),
            cleanup_can_age_out=bool(checkpoint.get("cleanupCanAgeOut", True)),
        )


def _transfer_runtime(
    descriptor: Mapping[str, Any],
    plan: Mapping[str, Any],
    transport: Transport,
    staging: Path,
    accepted: int,
) -> tuple[list[dict[str, Any]], int]:
    url = plan.get("runtimeSourceUrl")
    if not isinstance(url, str):
        raise ExecutionError("route-class-mismatch")
    archive = staging / str(descriptor["runtimeArchiveName"])
    digest, accepted = _download(
        transport,
        url,
        archive,
        int(plan["runtimeArchiveBytes"]),
        str(plan["runtimeArchiveSha256"]),
        accepted,
    )
    return (
        [
            {
                "bytes": archive.stat().st_size,
                "path": archive.name,
                "sha256": digest,
            }
        ],
        accepted,
    )


def _transfer_candidate(
    descriptor: Mapping[str, Any],
    transport: Transport,
    quarantine: Path,
    accepted: int,
) -> tuple[list[dict[str, Any]], int]:
    records: list[dict[str, Any]] = []
    for item in descriptor["candidateFiles"]:
        destination = quarantine.joinpath(*str(item["path"]).split("/"))
        destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        digest, accepted = _download(
            transport,
            str(item["sourceUrl"]),
            destination,
            int(item["expectedBytes"]),
            str(item["expectedSha256"]),
            accepted,
        )
        records.append(
            {
                "bytes": destination.stat().st_size,
                "path": str(item["path"]),
                "sha256": digest,
            }
        )
    return records, accepted


def _download(
    transport: Transport,
    url: str,
    destination: Path,
    expected_bytes: int,
    expected_digest: str,
    accepted: int,
) -> tuple[str, int]:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname is None or parts.query:
        raise ExecutionError("scheme-downgrade")
    status, headers, body = transport.get(url)
    try:
        if int(status) != 200:
            raise ExecutionError("terminal-status")
        if headers.get("content-length") != str(expected_bytes):
            raise ExecutionError("content-length-mismatch")
        digest, accepted = _write_exact(body, destination, expected_bytes, accepted)
    finally:
        body.close()
    if digest != expected_digest:
        raise ExecutionError("upstream-identity-mismatch")
    return digest, accepted


def _write_exact(
    body: ByteSource, destination: Path, expected: int, accepted: int
) -> tuple[str, int]:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    try:
        descriptor = os.open(destination, flags, 0o644)
    except OSError as exc:
        raise ExecutionError("transfer-rejected") from exc
    digest = hashlib.sha256()
    total = 0
    try:
        while total < expected:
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
            accepted += len(chunk)
        if body.read(1):
            raise ExecutionError("size-mismatch")
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    os.chmod(destination, 0o444)
    fsync_directory(destination.parent)
    if total != expected:
        raise ExecutionError("size-mismatch")
    return digest.hexdigest(), accepted


def _extract_runtime(
    archive: Path, payload: Path, descriptor: Mapping[str, Any]
) -> list[dict[str, Any]]:
    payload.mkdir(mode=0o700, exist_ok=True)
    expected = {str(row["path"]) for row in descriptor["runtimeFiles"]}
    seen: set[str] = set()
    try:
        with tarfile.open(archive, "r:gz") as tar:
            for member in tar.getmembers():
                if member.issym() or member.islnk() or member.name.startswith("/"):
                    raise ExecutionError("unexpected-file")
                if ".." in Path(member.name).parts:
                    raise ExecutionError("unexpected-file")
                if not member.isfile():
                    continue
                relative = member.name.split("/", 1)[-1] if "/" in member.name else member.name
                if relative not in expected:
                    raise ExecutionError("unexpected-file")
                extracted = tar.extractfile(member)
                if extracted is None:
                    raise ExecutionError("unexpected-file")
                data = extracted.read()
                target = payload.joinpath(*relative.split("/"))
                target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                _write_new(target, data)
                seen.add(relative)
    except (tarfile.TarError, OSError) as exc:
        raise ExecutionError("unexpected-file") from exc
    if seen != expected:
        raise ExecutionError("inventory-mismatch")
    for row in descriptor["runtimeFiles"]:
        path = payload.joinpath(*str(row["path"]).split("/"))
        if _hash_file(path) != row["expectedSha256"] or path.stat().st_size != int(
            row["expectedBytes"]
        ):
            raise ExecutionError("local-digest-mismatch")
    return [
        {
            "bytes": payload.joinpath(*str(row["path"]).split("/")).stat().st_size,
            "path": f"payload/{row['path']}",
            "sha256": str(row["expectedSha256"]),
        }
        for row in descriptor["runtimeFiles"]
    ]


def _verify_inventory(
    root: Path, descriptor: Mapping[str, Any], records: Sequence[Mapping[str, Any]]
) -> None:
    plan_files = [
        {
            "expectedBytes": row["expectedBytes"],
            "expectedLocalSha256": row["expectedSha256"],
            "path": row["path"],
            "upstreamIdentity": "sha256",
        }
        for row in descriptor["candidateFiles"]
    ]
    logical = sum(int(row["expectedBytes"]) for row in descriptor["candidateFiles"])
    try:
        verify_transferred_inventory(root, plan_files, records, logical)
    except InventoryVerificationError as exc:
        raise ExecutionError(executor_failure_code(exc.code)) from exc


def _require_proof(proof: Mapping[str, Any]) -> None:
    if proof.get("provider") != "CPUExecutionProvider":
        raise ExecutionError("provider-unresolved")
    if proof.get("runInvoked") is not False or proof.get("sessionCreated") is not True:
        raise ExecutionError("load-proof")
    if proof.get("inferencePerformed") is not False:
        raise ExecutionError("load-proof")
    if proof.get("passed") is not True:
        raise ExecutionError("load-proof")
    if proof.get("gpuProviderAvailable") is not False:
        raise ExecutionError("provider-unresolved")


def _write_seals(
    staging: Path,
    quarantine: Path,
    plan: Mapping[str, Any],
    checkpoint: Mapping[str, Any],
    approval: Mapping[str, Any],
    runtime_files: Sequence[Mapping[str, Any]],
    candidate_files: Sequence[Mapping[str, Any]],
    graph: Mapping[str, Any],
    proof: Mapping[str, Any],
) -> dict[str, Any]:
    document: dict[str, Any] = {
        "attemptId": approval["attemptId"],
        "candidateExecuted": False,
        "candidateFiles": list(candidate_files),
        "checkpointDigest": checkpoint["checkpointDigest"],
        "graphDigest": sha256_text(canonical_dumps(dict(graph))),
        "loadProof": dict(proof),
        "planDigest": plan["planDigest"],
        "runInvoked": False,
        "runtimeFiles": list(runtime_files),
        "selectionOutcome": "no-selection",
    }
    document["sealDigest"] = sha256_text(canonical_dumps(document))
    payload = (canonical_dumps(document) + "\n").encode("utf-8")
    _write_new(staging / "verification-seal.json", payload)
    _write_new(quarantine / "verification-seal.json", payload)
    return document


def _promote(source: Path, destination: Path, repository: Path) -> None:
    os.chmod(source, 0o700)
    try:
        promote_no_replace(source, destination, repository=repository)
    except (PromotionError, OSError) as exc:
        raise ExecutionError("promotion") from exc


def _reverify(root: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    seal_path = root / "verification-seal.json"
    loaded = json.loads(seal_path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ExecutionError("seal")
    body = {key: value for key, value in loaded.items() if key != "sealDigest"}
    if sha256_text(canonical_dumps(body)) != loaded.get("sealDigest"):
        raise ExecutionError("seal")
    for row in rows:
        path = root.joinpath(*str(row["path"]).split("/"))
        if path.is_symlink() or not path.is_file():
            raise ExecutionError("seal")
        if path.stat().st_size != int(row["bytes"]) or _hash_file(path) != row["sha256"]:
            raise ExecutionError("seal")


def _record(
    path: Path,
    clock: Clock,
    sequence: int,
    previous: str,
    phase: str,
    from_state: str,
    to_state: str,
    failure_code: str,
    exception_type: str | None,
) -> tuple[int, str, str]:
    event = append_event(
        path,
        sequence=sequence + 1,
        timestamp=clock.now(),
        phase=phase,
        from_state=from_state,
        to_state=to_state,
        failure_code=failure_code,
        previous_digest=previous,
        exception_type=exception_type,
    )
    return sequence + 1, str(event["eventDigest"]), to_state


def _consume(path: Path, attempt_id: str) -> None:
    path.parent.mkdir(mode=0o700, exist_ok=True)
    payload = (canonical_dumps({"attemptId": attempt_id, "consumed": True}) + "\n").encode()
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
    fsync_directory(path.parent)


def _create_root(path: Path) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        raise ExecutionError("existing-path")
    path.mkdir(mode=0o700)
    os.chmod(path, 0o700)


def _write_new(path: Path, payload: bytes) -> None:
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


def _rehash(rows: Sequence[Mapping[str, Any]], root: Path) -> None:
    for row in rows:
        path = root.joinpath(*str(row["path"]).split("/"))
        if _hash_file(path) != row["sha256"] or path.stat().st_size != int(row["bytes"]):
            raise ExecutionError("local-digest-mismatch")


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _inject(inject: Callable[[str], None] | None, fail_at: str | None, phase: str) -> None:
    if inject is not None:
        inject(phase)
    if fail_at == phase:
        raise ExecutionError(f"{phase}-injected")


def _digest(value: object, code: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or set(value) - _DIGEST:
        raise ExecutionError(code)
    return value


def _without(document: Mapping[str, Any], field: str) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key != field}


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _code(exc: Exception) -> str:
    code = getattr(exc, "code", None)
    if isinstance(code, str) and code:
        return code
    return "unclassified-error"


def _disposition(phase: str, code: str, consumed: bool) -> str:
    if not consumed or code in {"approval", "stale-checkpoint"}:
        return "operator-approval-withheld"
    if phase == "transfer":
        return "runtime-acquisition-failed"
    if phase == "inventory":
        return "candidate-acquisition-failed"
    if phase == "graph":
        return "graph-inspection-failed"
    if phase == "load":
        return "load-proof-failed"
    if phase in {"seal", "promotion"}:
        return "promotion-withheld"
    return "acquisition-stopped-with-evidence"


def _result(
    *,
    disposition: str,
    state: str,
    phase: str,
    failure: str,
    accepted: int,
    consumed: bool,
    journal_path: Path,
    exception_type: str | None,
    evidence_complete: bool = True,
) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    if journal_path.exists() and evidence_complete:
        try:
            events = load_journal(journal_path)
        except JournalError:
            evidence_complete = False
            failure = "evidence-incomplete"
    return {
        "acceptedBodyBytes": accepted,
        "attemptConsumed": consumed,
        "candidateExecuted": False,
        "disposition": disposition,
        "evidenceComplete": evidence_complete,
        "events": events,
        "exceptionType": exception_type,
        "failureCode": failure,
        "phase": phase,
        "productionReady": False,
        "runInvoked": False,
        "selectionOutcome": "no-selection",
        "state": state,
        "status": "ok" if disposition == SUCCESS and failure == "none" else "failed",
        "weightedScore": None,
    }
