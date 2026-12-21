"""Synthetic end-to-end acquisition rehearsal. No live payload is transferred."""

from __future__ import annotations

import hashlib
import io
import json
import tarfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.acquisition_attempt_journal import (
    GENESIS,
    JournalError,
    append_event,
    load_journal,
    recover_journal,
)
from patchpilot_intelligence_evals.acquisition_code_identity import REQUIRED_CHECKS
from patchpilot_intelligence_evals.acquisition_durable_root import (
    DurableRootError,
    assess_durable_root,
)
from patchpilot_intelligence_evals.acquisition_executor import (
    ENTRYPOINT,
    SUCCESS,
    ProposedGraphInspector,
    execute_acquisition,
)
from patchpilot_intelligence_evals.acquisition_executor_cli import VALIDATION
from patchpilot_intelligence_evals.acquisition_executor_contract import (
    TRACK12N_ATTEMPT,
    contract_digest,
    load_contract,
)
from patchpilot_intelligence_evals.acquisition_graph_policy import (
    GraphPolicyError,
    inspect_with_proposed_policy,
    proposed_allowlist,
)
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_source_graph import GraphInspectionError, inspect_graph
from patchpilot_intelligence_evals.schemas import repo_root

_CANDIDATE = "synthetic-candidate"
_SHA = "a" * 40
_ATTEMPT = "b" * 64
_RUNTIME_ARCHIVE = "onnxruntime-linux-x64-1.31.1.tgz"
_LIBRARY = "libonnxruntime.so.1.31.1"


class _Body:
    def __init__(self, payload: bytes) -> None:
        self._payload = payload
        self._offset = 0

    def read(self, size: int) -> bytes:
        chunk = self._payload[self._offset : self._offset + size]
        self._offset += len(chunk)
        return chunk

    def close(self) -> None:
        return None


class _Transport:
    def __init__(self, payloads: Mapping[str, bytes]) -> None:
        self.payloads = dict(payloads)
        self.calls: list[str] = []

    def get(self, url: str) -> tuple[int, dict[str, str], _Body]:
        self.calls.append(url)
        payload = self.payloads[url]
        return 200, {"content-length": str(len(payload))}, _Body(payload)


class _Clock:
    def now(self) -> str:
        return "2026-01-01T00:00:00Z"


class _Identity:
    def __init__(self, **overrides: Any) -> None:
        self.overrides = overrides

    def probe(self) -> dict[str, Any]:
        document = {
            "checkCommitSha": _SHA,
            "commitSha": _SHA,
            "dirty": False,
            "requiredChecks": {name: "success" for name in REQUIRED_CHECKS},
            "rulesetObserved": False,
            "uncommittedExecutor": False,
        }
        document.update(self.overrides)
        return document


class _Launcher:
    def __init__(self, proof: Mapping[str, Any] | None = None, error: Exception | None = None):
        self.proof = dict(proof) if proof is not None else _proof()
        self.error = error
        self.calls = 0

    def prove(self, runtime_root: Path, candidate_root: Path) -> dict[str, Any]:
        self.calls += 1
        if self.error is not None:
            raise self.error
        return dict(self.proof)


class _Inspector:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.inner = ProposedGraphInspector()

    def inspect(
        self, graph_path: Path, candidate_root: Path, *, external_bytes: int
    ) -> dict[str, Any]:
        if self.error is not None:
            raise self.error
        return self.inner.inspect(graph_path, candidate_root, external_bytes=external_bytes)


def _proof() -> dict[str, Any]:
    return {
        "gpuProviderAvailable": False,
        "inferencePerformed": False,
        "passed": True,
        "provider": "CPUExecutionProvider",
        "runInvoked": False,
        "sessionCreated": True,
        "tokenizerInitialized": False,
    }


def _digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _model(*, domain: str = "com.microsoft", op_type: str = "MatMulNBits") -> bytes:
    entry = _text(1, "location") + _text(2, "model_q4.onnx_data")
    tensor = _text(8, "weights") + _message(13, entry) + _varint_field(14, 1)
    value = _text(1, "logits") + _message(2, _message(1, _varint_field(1, 1)))
    graph_input = _message(
        11, _text(1, "input_ids") + _message(2, _message(1, _varint_field(1, 1)))
    )
    node = _text(4, op_type) + _text(7, domain)
    graph = _message(1, node) + _message(5, tensor) + graph_input + _message(12, value)
    opset_default = _message(8, _varint_field(2, 21))
    opset_ms = _message(8, _text(1, "com.microsoft") + _varint_field(2, 1))
    return _varint_field(1, 10) + opset_default + opset_ms + _message(7, graph)


def _message(field: int, payload: bytes) -> bytes:
    return _bytes_field(field, payload)


def _text(field: int, value: str) -> bytes:
    return _bytes_field(field, value.encode("utf-8"))


def _bytes_field(field: int, payload: bytes) -> bytes:
    return _varint((field << 3) | 2) + _varint(len(payload)) + payload


def _varint_field(field: int, value: int) -> bytes:
    return _varint((field << 3) | 0) + _varint(value)


def _varint(value: int) -> bytes:
    out = bytearray()
    while True:
        bits = value & 0x7F
        value >>= 7
        if value:
            out.append(bits | 0x80)
        else:
            out.append(bits)
            return bytes(out)


def _runtime_archive(files: Mapping[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for name, payload in files.items():
            info = tarfile.TarInfo(name=f"runtime/{name}")
            info.size = len(payload)
            tar.addfile(info, io.BytesIO(payload))
    return buffer.getvalue()


def _fixture(tmp_path: Path) -> dict[str, Any]:
    runtime_files = {
        "LICENSE": b"license\n",
        "ThirdPartyNotices.txt": b"notice\n",
        _LIBRARY: b"synthetic-library\n",
    }
    archive = _runtime_archive(runtime_files)
    graph = _model()
    weights = b"weights"
    config = b'{"synthetic":true}\n'
    candidate = {
        "onnx/model_q4.onnx": graph,
        "onnx/model_q4.onnx_data": weights,
        "config.json": config,
    }
    runtime_url = "https://runtime.example.invalid/archive"
    candidate_urls = {path: f"https://candidate.example.invalid/{path}" for path in candidate}
    payloads = {
        runtime_url: archive,
        **{candidate_urls[path]: data for path, data in candidate.items()},
    }
    descriptor = {
        "candidateFiles": [
            {
                "expectedBytes": len(data),
                "expectedSha256": _digest(data),
                "path": path,
                "sourceUrl": candidate_urls[path],
            }
            for path, data in candidate.items()
        ],
        "candidateId": _CANDIDATE,
        "externalDataPaths": ["onnx/model_q4.onnx_data"],
        "graphPath": "onnx/model_q4.onnx",
        "provider": "CPUExecutionProvider",
        "run": "mechanically-prohibited",
        "runtimeArchiveName": _RUNTIME_ARCHIVE,
        "runtimeFiles": [
            {
                "expectedBytes": len(payload),
                "expectedSha256": _digest(payload),
                "path": name,
            }
            for name, payload in runtime_files.items()
        ],
        "runtimeLibraryName": _LIBRARY,
    }
    plan_body = {
        "candidateId": _CANDIDATE,
        "provider": "CPUExecutionProvider",
        "run": "mechanically-prohibited",
        "runtimeArchiveBytes": len(archive),
        "runtimeArchiveSha256": _digest(archive),
        "runtimeSourceUrl": runtime_url,
    }
    plan = {**plan_body, "planDigest": sha256_text(canonical_dumps(plan_body))}
    checkpoint_body = {
        "actualFreeBytes": 10_000,
        "attemptId": _ATTEMPT,
        "cleanupCanAgeOut": False,
        "executorCommitSha": _SHA,
        "filesystemType": "ext4",
        "planDigest": plan["planDigest"],
        "requiredFreeBytes": 100,
        "stale": False,
    }
    checkpoint = {
        **checkpoint_body,
        "checkpointDigest": sha256_text(canonical_dumps(checkpoint_body)),
    }
    approval = {
        "attemptId": _ATTEMPT,
        "candidateId": _CANDIDATE,
        "checkpointDigest": checkpoint["checkpointDigest"],
        "executorCommitSha": _SHA,
        "planDigest": plan["planDigest"],
        "singleUse": True,
    }
    roots = {
        "candidate-quarantine": tmp_path / "attempt" / "candidate-quarantine",
        "candidate-verified": tmp_path / "attempt" / "candidate-verified",
        "runtime-staging": tmp_path / "attempt" / "runtime-staging",
        "runtime-verified": tmp_path / "attempt" / "runtime-verified",
    }
    return {
        "approval": approval,
        "checkpoint": checkpoint,
        "descriptor": descriptor,
        "journal": tmp_path / "journal.jsonl",
        "payloads": payloads,
        "plan": plan,
        "roots": roots,
        "consumed": tmp_path / "consumed.json",
    }


def _run(tmp_path: Path, **overrides: Any) -> dict[str, Any]:
    fixture = _fixture(tmp_path)
    arguments: dict[str, Any] = {
        "plan": fixture["plan"],
        "checkpoint": fixture["checkpoint"],
        "approval": fixture["approval"],
        "descriptor": fixture["descriptor"],
        "identity": _Identity(),
        "transport": _Transport(fixture["payloads"]),
        "clock": _Clock(),
        "inspector": ProposedGraphInspector(),
        "launcher": _Launcher(),
        "journal_path": fixture["journal"],
        "consumption_path": fixture["consumed"],
        "roots": fixture["roots"],
        "consumed_attempts": frozenset({TRACK12N_ATTEMPT}),
        "mode": "synthetic",
        "repository": tmp_path / "repo",
    }
    (tmp_path / "repo").mkdir()
    arguments.update(overrides)
    return execute_acquisition(**arguments)


def test_contract_and_validator() -> None:
    document = load_contract()
    assert document["contractDigest"] == contract_digest()
    assert document["entrypoint"] == ENTRYPOINT
    assert document["liveExecutionAuthorized"] is False
    review = json.loads(
        (repo_root() / "candidates/authorization/track12p0-implementation-review.json").read_text(
            encoding="utf-8"
        )
    )
    assert review["reviewDigest"] == review_digest(review)
    assert review["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert review["verdict"] == "ACQUISITION EXECUTOR REHEARSED AND HARDENED"
    assert VALIDATION == ("acquisition-executor-rehearsal-validation",)


def test_synthetic_success_reaches_reverified_promotion(tmp_path: Path) -> None:
    launcher = _Launcher()
    result = _run(tmp_path, launcher=launcher)
    assert result["status"] == "ok"
    assert result["disposition"] == SUCCESS
    assert result["state"] == "promoted"
    assert result["runInvoked"] is False
    assert result["candidateExecuted"] is False
    assert launcher.calls == 1
    events = load_journal(tmp_path / "journal.jsonl")
    assert events[0]["toState"] == "approved"
    assert events[-1]["toState"] == "promoted"
    assert (tmp_path / "attempt" / "candidate-verified" / "verification-seal.json").is_file()
    assert (tmp_path / "attempt" / "runtime-verified" / "verification-seal.json").is_file()
    assert not (tmp_path / "attempt" / "candidate-quarantine").exists()


@pytest.mark.parametrize(
    "phase",
    ["preflight", "transfer", "inventory", "graph", "load", "seal", "promotion"],
)
def test_injected_failure_stops_and_journals(tmp_path: Path, phase: str) -> None:
    result = _run(tmp_path, fail_at=phase)
    assert result["status"] == "failed"
    assert result["attemptConsumed"] is True
    assert result["failureCode"] == f"{phase}-injected"
    events = load_journal(tmp_path / "journal.jsonl")
    assert events[-1]["failureCode"] == f"{phase}-injected"
    assert events[-1]["toState"] != "promoted"
    assert not (tmp_path / "attempt" / "candidate-verified").exists()


def test_unknown_exception_after_consumption_is_unclassified(tmp_path: Path) -> None:
    result = _run(tmp_path, launcher=_Launcher(error=RuntimeError("boom")))
    assert result["failureCode"] == "unclassified-error"
    assert result["exceptionType"] == "RuntimeError"
    events = load_journal(tmp_path / "journal.jsonl")
    assert events[-1]["failureCode"] == "unclassified-error"
    assert events[-1]["exceptionType"] == "RuntimeError"
    assert "boom" not in json.dumps(events)


def test_approval_tampering_does_not_consume(tmp_path: Path) -> None:
    fixture = _fixture(tmp_path)
    fixture["approval"]["planDigest"] = "d" * 64
    fixture["plan"]["planDigest"] = "d" * 64
    (tmp_path / "repo").mkdir()
    result = execute_acquisition(
        plan=fixture["plan"],
        checkpoint=fixture["checkpoint"],
        approval=fixture["approval"],
        descriptor=fixture["descriptor"],
        identity=_Identity(),
        transport=_Transport(fixture["payloads"]),
        clock=_Clock(),
        inspector=ProposedGraphInspector(),
        launcher=_Launcher(),
        journal_path=fixture["journal"],
        consumption_path=fixture["consumed"],
        roots=fixture["roots"],
        consumed_attempts=frozenset(),
        mode="synthetic",
        repository=tmp_path / "repo",
    )
    assert result["attemptConsumed"] is False
    assert result["failureCode"] == "approval"
    assert not fixture["consumed"].exists()


def test_stale_checkpoint_is_rejected(tmp_path: Path) -> None:
    fixture = _fixture(tmp_path)
    fixture["checkpoint"]["stale"] = True
    body = {key: value for key, value in fixture["checkpoint"].items() if key != "checkpointDigest"}
    fixture["checkpoint"]["checkpointDigest"] = sha256_text(canonical_dumps(body))
    fixture["approval"]["checkpointDigest"] = fixture["checkpoint"]["checkpointDigest"]
    (tmp_path / "repo").mkdir()
    result = execute_acquisition(
        plan=fixture["plan"],
        checkpoint=fixture["checkpoint"],
        approval=fixture["approval"],
        descriptor=fixture["descriptor"],
        identity=_Identity(),
        transport=_Transport(fixture["payloads"]),
        clock=_Clock(),
        inspector=ProposedGraphInspector(),
        launcher=_Launcher(),
        journal_path=fixture["journal"],
        consumption_path=fixture["consumed"],
        roots=fixture["roots"],
        consumed_attempts=frozenset(),
        mode="synthetic",
        repository=tmp_path / "repo",
    )
    assert result["failureCode"] == "stale-checkpoint"
    assert result["attemptConsumed"] is False


def test_approval_sha_must_match_identity(tmp_path: Path) -> None:
    result = _run(tmp_path, identity=_Identity(commitSha="c" * 40, checkCommitSha="c" * 40))
    assert result["failureCode"] == "unverified-commit"
    assert result["attemptConsumed"] is False


def test_dirty_or_unverified_sha_is_rejected(tmp_path: Path) -> None:
    dirty = _run(tmp_path, identity=_Identity(dirty=True))
    assert dirty["failureCode"] == "dirty-executor"
    assert dirty["attemptConsumed"] is False
    other = tmp_path / "ci"
    other.mkdir()
    unverified = _run(other, identity=_Identity(requiredChecks={}))
    assert unverified["failureCode"] == "unverified-ci"


def test_gpu_or_run_request_is_rejected(tmp_path: Path) -> None:
    gpu = _run(
        tmp_path,
        launcher=_Launcher(
            proof={
                **_proof(),
                "provider": "CUDAExecutionProvider",
                "gpuProviderAvailable": True,
            }
        ),
    )
    assert gpu["failureCode"] == "provider-unresolved"
    other = tmp_path / "run"
    other.mkdir()
    ran = _run(other, launcher=_Launcher(proof={**_proof(), "runInvoked": True}))
    assert ran["failureCode"] == "load-proof"


def test_consumed_historical_attempt_is_rejected(tmp_path: Path) -> None:
    fixture = _fixture(tmp_path)
    fixture["approval"]["attemptId"] = TRACK12N_ATTEMPT
    fixture["checkpoint"]["attemptId"] = TRACK12N_ATTEMPT
    body = {key: value for key, value in fixture["checkpoint"].items() if key != "checkpointDigest"}
    fixture["checkpoint"]["checkpointDigest"] = sha256_text(canonical_dumps(body))
    fixture["approval"]["checkpointDigest"] = fixture["checkpoint"]["checkpointDigest"]
    (tmp_path / "repo").mkdir()
    result = execute_acquisition(
        plan=fixture["plan"],
        checkpoint=fixture["checkpoint"],
        approval=fixture["approval"],
        descriptor=fixture["descriptor"],
        identity=_Identity(),
        transport=_Transport(fixture["payloads"]),
        clock=_Clock(),
        inspector=ProposedGraphInspector(),
        launcher=_Launcher(),
        journal_path=fixture["journal"],
        consumption_path=fixture["consumed"],
        roots=fixture["roots"],
        consumed_attempts=frozenset({TRACK12N_ATTEMPT}),
        mode="synthetic",
        repository=tmp_path / "repo",
    )
    assert result["failureCode"] == "attempt-reuse"
    assert result["attemptConsumed"] is False


def test_live_mode_is_blocked(tmp_path: Path) -> None:
    result = _run(tmp_path, mode="live")
    assert result["failureCode"] == "live-execution-blocked"
    assert result["attemptConsumed"] is False


def test_partial_journal_fails_closed(tmp_path: Path) -> None:
    path = tmp_path / "journal.jsonl"
    append_event(
        path,
        sequence=1,
        timestamp="2026-01-01T00:00:00Z",
        phase="approval",
        from_state="awaiting-operator-approval",
        to_state="approved",
        failure_code="none",
        previous_digest=GENESIS,
        exception_type=None,
    )
    path.write_bytes(path.read_bytes() + b'{"partial":')
    with pytest.raises(JournalError) as caught:
        load_journal(path)
    assert caught.value.code == "partial-journal"
    recovered = recover_journal(path)
    assert recovered["continue"] is False
    assert recovered["promote"] is False
    assert recovered["status"] == "evidence-incomplete"


def test_journal_write_failure_is_evidence_incomplete(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_args: object, **_kwargs: object) -> dict[str, Any]:
        raise JournalError("evidence-incomplete")

    monkeypatch.setattr(
        "patchpilot_intelligence_evals.acquisition_executor.append_event",
        fail,
    )
    result = _run(tmp_path)
    assert result["failureCode"] == "evidence-incomplete"
    assert result["evidenceComplete"] is False
    assert result["attemptConsumed"] is True


def test_domain_qualified_matmulnbits_requires_proposed_policy(tmp_path: Path) -> None:
    root = tmp_path / "candidate"
    graph = root / "onnx" / "model_q4.onnx"
    data = root / "onnx" / "model_q4.onnx_data"
    graph.parent.mkdir(parents=True)
    data.write_bytes(b"weights")
    graph.write_bytes(_model())
    with pytest.raises(GraphInspectionError) as caught:
        inspect_graph(graph, root, external_bytes=7)
    assert caught.value.code == "custom-operator-unresolved"
    report = inspect_with_proposed_policy(graph, root, external_bytes=7)
    assert report["customOperators"] == []
    other = tmp_path / "other"
    other_graph = other / "onnx" / "model_q4.onnx"
    other_data = other / "onnx" / "model_q4.onnx_data"
    other_graph.parent.mkdir(parents=True)
    other_data.write_bytes(b"weights")
    other_graph.write_bytes(_model(op_type="GroupQueryAttention"))
    with pytest.raises(GraphPolicyError) as denied:
        inspect_with_proposed_policy(other_graph, other, external_bytes=7)
    assert denied.value.code == "custom-operator-unresolved"
    assert ("com.microsoft", "MatMulNBits", 1) in proposed_allowlist()
    assert ("com.microsoft", "GroupQueryAttention", 1) not in proposed_allowlist()


def test_age_managed_root_is_rejected(tmp_path: Path) -> None:
    managed = Path("/") / "var" / "tmp" / "patchpilot-rehearsal"
    with pytest.raises(DurableRootError) as caught:
        assess_durable_root(
            managed,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=100,
            required_bytes=10,
            cleanup_can_age_out=False,
        )
    assert caught.value.code == "age-managed-root"
    with pytest.raises(DurableRootError) as aged:
        assess_durable_root(
            tmp_path,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=100,
            required_bytes=10,
            cleanup_can_age_out=True,
        )
    assert aged.value.code == "age-managed-root"


def test_new_executor_has_no_attempt_or_host_constants() -> None:
    source = (repo_root() / "src/patchpilot_intelligence_evals/acquisition_executor.py").read_text(
        encoding="utf-8"
    )
    for marker in (
        TRACK12N_ATTEMPT,
        "Rudolf Musika",
        "/home/",
        "/var/tmp",
        "huggingface.co",
        "github.com",
    ):
        assert marker not in source
    historical = (
        repo_root() / "src/patchpilot_intelligence_evals/corrected_abi_execution.py"
    ).read_text(encoding="utf-8")
    assert TRACK12N_ATTEMPT in historical
    assert "def execute_attempt(" in historical
