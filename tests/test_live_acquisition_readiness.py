"""Synthetic Track 12P-1 readiness gates. No live payload or real key is used."""

from __future__ import annotations

import base64
import os
import subprocess
import tempfile
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.acquisition_ci_attestation import (
    CODEQL_APP,
    GITHUB_ACTIONS_APP,
    RULESET_ID,
    AttestationError,
    attest_executor_sha,
    required_contexts,
)
from patchpilot_intelligence_evals.acquisition_operator_approval import (
    ALGORITHM,
    ALGORITHM_VERSION,
    ENVELOPE_VERSION,
    REPOSITORY,
    ApprovalError,
    consume_nonce,
    public_key_id,
    reject_unsigned_record,
    signed_payload,
    verify_approval,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    ClosedGraphPolicyError,
    inspect_closed_graph,
    policy_digest,
    refuse_actual_graph,
)
from patchpilot_intelligence_evals.durable_storage_readiness import (
    StorageReadinessError,
    assess_future_root,
    recomputed_capacity,
    require_cleanup_scope,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.live_acquisition_readiness import (
    DISPOSITION,
    load_record,
    record_digest,
)
from patchpilot_intelligence_evals.live_acquisition_readiness_cli import VALIDATION
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.track12p1_implementation_review import (
    load_track12p1_implementation_review,
)
from patchpilot_intelligence_evals.track12p1_review_cli import (
    VALIDATION as REVIEW_VALIDATION,
)

_SHA = "a" * 40
_ATTEMPT = "b" * 64
_NONCE = "c" * 64
_PLAN = "d" * 64
_CHECKPOINT = "e" * 64
_RUNTIME = "f" * 64
_SANDBOX = "1" * 64
_NOW = "2026-12-19T12:00:00Z"


def _run(arguments: list[str], *, cwd: Path) -> None:
    completed = subprocess.run(
        arguments, cwd=cwd, check=False, shell=False, capture_output=True, text=True
    )
    if completed.returncode != 0:
        raise AssertionError(completed.stderr)


def _synthetic_keys(directory: Path) -> tuple[bytes, Path]:
    private = directory / "synthetic.pem"
    public = directory / "synthetic.pub.pem"
    _run(["openssl", "genpkey", "-algorithm", "ED25519", "-out", str(private)], cwd=directory)
    _run(
        ["openssl", "pkey", "-in", str(private), "-pubout", "-out", str(public)],
        cwd=directory,
    )
    der = directory / "synthetic.pub.der"
    _run(
        ["openssl", "pkey", "-pubin", "-in", str(public), "-outform", "DER", "-out", str(der)],
        cwd=directory,
    )
    raw = der.read_bytes()[-32:]
    return raw, private


def _sign(private: Path, message: bytes, directory: Path) -> str:
    payload = directory / "message.bin"
    signature = directory / "signature.bin"
    payload.write_bytes(message)
    _run(
        [
            "openssl",
            "pkeyutl",
            "-sign",
            "-inkey",
            str(private),
            "-rawin",
            "-in",
            str(payload),
            "-out",
            str(signature),
        ],
        cwd=directory,
    )
    return base64.b64encode(signature.read_bytes()).decode("ascii")


def _expected() -> dict[str, Any]:
    return {
        "approvedRoutes": ["synthetic-route"],
        "attemptId": _ATTEMPT,
        "candidatePrecision": "q4",
        "candidateRepository": "synthetic/candidate",
        "candidateRevision": "2" * 40,
        "checkpointDigest": _CHECKPOINT,
        "cleanupScope": "attempt-root-only",
        "deviceId": "1",
        "executorCommitSha": _SHA,
        "filesystemType": "ext4",
        "historicalManifestDigests": {"evidence": "3" * 64, "payload": "4" * 64},
        "planDigest": _PLAN,
        "requiredFreeBytes": 10,
        "rootPaths": {"runtime-staging": "runtime-staging"},
        "runtimeArchiveSha256": _RUNTIME,
        "runtimeCommit": "5" * 40,
        "runtimeVersion": "1.31.1",
        "sandboxPolicyDigest": _SANDBOX,
    }


def _envelope(
    public_key: bytes, private: Path, directory: Path, **overrides: Any
) -> dict[str, Any]:
    body = {
        **_expected(),
        "algorithm": ALGORITHM,
        "algorithmVersion": ALGORITHM_VERSION,
        "envelopeVersion": ENVELOPE_VERSION,
        "expiresAt": "2026-12-19T13:00:00Z",
        "freeBytes": 20,
        "issuedAt": "2026-12-19T11:00:00Z",
        "nonce": _NONCE,
        "operatorIdentity": "synthetic-operator",
        "publicKeyId": public_key_id(public_key),
        "repository": REPOSITORY,
    }
    body.update(overrides)
    body["signature"] = _sign(private, signed_payload(body), directory)
    return body


def _identity(**overrides: Any) -> dict[str, Any]:
    document = {
        "checkCommitSha": _SHA,
        "commitSha": _SHA,
        "dirty": False,
        "requiredChecks": {"Quality": "success"},
        "uncommittedExecutor": False,
    }
    document.update(overrides)
    return document


def _verify(
    envelope: Mapping[str, Any],
    public_key: bytes,
    tmp_path: Path,
    **overrides: Any,
) -> dict[str, Any]:
    consumed = overrides.get("consumed_attempts", frozenset())
    expected = overrides.get("expected", _expected())
    identity = overrides.get("identity", _identity())
    nonce_store = overrides.get("nonce_store", tmp_path / "nonces")
    now = overrides.get("now", _NOW)
    key = overrides.get("public_key", public_key)
    if (
        not isinstance(key, bytes)
        or not isinstance(expected, dict)
        or not isinstance(identity, dict)
    ):
        raise AssertionError("override")
    if not isinstance(nonce_store, Path) or not isinstance(now, str):
        raise AssertionError("override")
    if not isinstance(consumed, frozenset):
        raise AssertionError("override")
    return verify_approval(
        envelope,
        public_key=key,
        expected=expected,
        now=now,
        nonce_store=nonce_store,
        consumed_attempts=consumed,
        identity=identity,
    )


def test_valid_synthetic_signature(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    result = _verify(envelope, public_key, tmp_path)
    assert result["verified"] is True
    assert result["nonceConsumed"] is True


def test_modified_plan_root_or_sha_is_rejected(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    envelope["planDigest"] = "9" * 64
    with pytest.raises(ApprovalError, match="bad-signature"):
        _verify(envelope, public_key, tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    expected = _expected()
    expected["rootPaths"] = {"runtime-staging": "other"}
    with pytest.raises(ApprovalError, match="binding-drift"):
        _verify(envelope, public_key, tmp_path, expected=expected)
    envelope = _envelope(public_key, private, tmp_path)
    expected = _expected()
    expected["executorCommitSha"] = "8" * 40
    with pytest.raises(ApprovalError, match="binding-drift"):
        _verify(envelope, public_key, tmp_path, expected=expected)


def test_wrong_key_expired_replay_and_missing_signature(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    other_dir = tmp_path / "other"
    other_dir.mkdir()
    other_key, _other_private = _synthetic_keys(other_dir)
    envelope = _envelope(public_key, private, tmp_path)
    with pytest.raises(ApprovalError, match="wrong-key"):
        _verify(envelope, other_key, tmp_path)
    expired = _envelope(
        public_key,
        private,
        tmp_path,
        expiresAt="2026-12-19T11:30:00Z",
        nonce="6" * 64,
    )
    with pytest.raises(ApprovalError, match="expired"):
        _verify(expired, public_key, tmp_path)
    envelope = _envelope(public_key, private, tmp_path, nonce="7" * 64)
    _verify(envelope, public_key, tmp_path)
    with pytest.raises(ApprovalError, match="replay"):
        _verify(envelope, public_key, tmp_path)
    unsigned = dict(envelope)
    unsigned["signature"] = ""
    with pytest.raises(ApprovalError, match="missing-signature"):
        _verify(unsigned, public_key, tmp_path)


def test_consumed_attempt_dirty_executor_and_unverified_ci(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    with pytest.raises(ApprovalError, match="consumed-attempt"):
        _verify(envelope, public_key, tmp_path, consumed_attempts=frozenset({_ATTEMPT}))
    with pytest.raises(ApprovalError, match="dirty-executor"):
        _verify(envelope, public_key, tmp_path, identity=_identity(dirty=True))
    with pytest.raises(ApprovalError, match="unverified-ci"):
        _verify(
            envelope,
            public_key,
            tmp_path,
            identity=_identity(requiredChecks={"Quality": "failure"}),
        )


def test_forged_agent_writable_record_is_rejected() -> None:
    with pytest.raises(ApprovalError, match="forged-unsigned-record"):
        reject_unsigned_record({"operatorApproval": "approved", "planDigest": _PLAN})


def _ruleset() -> dict[str, Any]:
    return {
        "bypassActors": [],
        "enforcement": "active",
        "id": RULESET_ID,
        "requiredContexts": [
            "Quality",
            "Tests",
            "Repository Contracts",
            "Analyze",
            "Dependency Review",
            "CodeQL",
        ],
        "sourceApps": {
            "Analyze": GITHUB_ACTIONS_APP,
            "CodeQL": CODEQL_APP,
            "Dependency Review": GITHUB_ACTIONS_APP,
            "Quality": GITHUB_ACTIONS_APP,
            "Repository Contracts": GITHUB_ACTIONS_APP,
            "Tests": GITHUB_ACTIONS_APP,
        },
    }


def _runs(event: str, sha: str = _SHA, **overrides: str) -> list[dict[str, str]]:
    rows = []
    for context in required_contexts(event):
        app = CODEQL_APP if context == "CodeQL" else GITHUB_ACTIONS_APP
        conclusion = overrides.get(context, "success")
        status = "completed" if conclusion != "pending" else "in_progress"
        if conclusion == "pending":
            conclusion_value = ""
        else:
            conclusion_value = conclusion
        rows.append(
            {
                "app": app,
                "conclusion": conclusion_value,
                "headSha": sha,
                "name": context,
                "status": status,
            }
        )
    return rows


def _observation(event: str = "pull_request", **overrides: Any) -> dict[str, Any]:
    document = {
        "branch": "main",
        "checkRuns": _runs(event),
        "commitSha": _SHA,
        "observedAt": "2026-12-19T11:00:00Z",
        "repository": REPOSITORY,
        "ruleset": _ruleset(),
    }
    document.update(overrides)
    return document


def test_successful_synthetic_green_attestation() -> None:
    result = attest_executor_sha(_observation(), expected_sha=_SHA, event="pull_request", now=_NOW)
    assert result["attested"] is True


def test_attestation_rejects_sha_checks_stale_and_ruleset() -> None:
    with pytest.raises(AttestationError, match="sha-mismatch"):
        attest_executor_sha(
            _observation(commitSha="b" * 40),
            expected_sha=_SHA,
            event="pull_request",
            now=_NOW,
        )
    missing = _observation()
    missing["checkRuns"] = missing["checkRuns"][1:]
    with pytest.raises(AttestationError, match="missing-check"):
        attest_executor_sha(missing, expected_sha=_SHA, event="pull_request", now=_NOW)
    pending = _observation()
    pending["checkRuns"] = _runs("pull_request", Quality="pending")
    with pytest.raises(AttestationError, match="pending-check"):
        attest_executor_sha(pending, expected_sha=_SHA, event="pull_request", now=_NOW)
    failing = _observation()
    failing["checkRuns"] = _runs("pull_request", Tests="failure")
    with pytest.raises(AttestationError, match="failing-check"):
        attest_executor_sha(failing, expected_sha=_SHA, event="pull_request", now=_NOW)
    skipped = _observation()
    skipped["checkRuns"] = _runs("pull_request", Analyze="skipped")
    with pytest.raises(AttestationError, match="skipped-check"):
        attest_executor_sha(skipped, expected_sha=_SHA, event="pull_request", now=_NOW)
    with pytest.raises(AttestationError, match="stale-read-back"):
        attest_executor_sha(
            _observation(observedAt="2026-12-17T11:00:00Z"),
            expected_sha=_SHA,
            event="pull_request",
            now=_NOW,
        )
    mismatched = _observation()
    mismatched["checkRuns"][0]["name"] = "Validation / Quality"
    with pytest.raises(AttestationError, match="missing-check"):
        attest_executor_sha(mismatched, expected_sha=_SHA, event="pull_request", now=_NOW)
    apps = _observation()
    apps["checkRuns"][0]["app"] = "other-app"
    with pytest.raises(AttestationError, match="source-app"):
        attest_executor_sha(apps, expected_sha=_SHA, event="pull_request", now=_NOW)
    ruleset = _observation()
    ruleset["ruleset"] = {**_ruleset(), "id": 1}
    with pytest.raises(AttestationError, match="ruleset-mismatch"):
        attest_executor_sha(ruleset, expected_sha=_SHA, event="pull_request", now=_NOW)


@pytest.fixture
def durable_tmp() -> Iterator[Path]:
    with tempfile.TemporaryDirectory(
        prefix="patchpilot-12p1-", dir=repo_root().parent
    ) as directory:
        yield Path(directory)


def _parent(root: Path) -> Path:
    parent = root / "durable"
    parent.mkdir(mode=0o700)
    os.chmod(parent, 0o700)
    return parent


def _children(parent: Path) -> dict[str, Path]:
    return {
        "candidate-quarantine": parent / "candidate-quarantine",
        "candidate-verified": parent / "candidate-verified",
        "runtime-staging": parent / "runtime-staging",
        "runtime-verified": parent / "runtime-verified",
    }


def test_durable_root_accepts_synthetic_parent(durable_tmp: Path) -> None:
    parent = _parent(durable_tmp)
    capacity = recomputed_capacity()
    result = assess_future_root(
        parent,
        repository=repo_root(),
        filesystem_type="ext4",
        free_bytes=capacity["requiredFreeBytes"],
        cleanup_can_age_out=False,
        children=_children(parent),
    )
    assert result["created"] is False


def test_storage_rejects_age_symlink_mode_capacity_device_and_cleanup(durable_tmp: Path) -> None:
    capacity = recomputed_capacity()
    for age in (
        Path("/") / "tmp" / "patchpilot-readiness-absent",
        Path("/") / "var" / "tmp" / "patchpilot-readiness-absent",
    ):
        with pytest.raises(StorageReadinessError, match="age-managed-root"):
            assess_future_root(
                age,
                repository=repo_root(),
                filesystem_type="ext4",
                free_bytes=capacity["requiredFreeBytes"],
                cleanup_can_age_out=False,
                children=_children(age),
            )
    parent = _parent(durable_tmp)
    target = durable_tmp / "target"
    target.mkdir(mode=0o700)
    link = durable_tmp / "link"
    link.symlink_to(target)
    with pytest.raises(StorageReadinessError, match="symlink"):
        assess_future_root(
            link,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=capacity["requiredFreeBytes"],
            cleanup_can_age_out=False,
            children=_children(link),
        )
    unsafe = durable_tmp / "unsafe"
    unsafe.mkdir(mode=0o755)
    os.chmod(unsafe, 0o755)
    with pytest.raises(StorageReadinessError, match="mode"):
        assess_future_root(
            unsafe,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=capacity["requiredFreeBytes"],
            cleanup_can_age_out=False,
            children=_children(unsafe),
        )
    with pytest.raises(StorageReadinessError, match="free-space"):
        assess_future_root(
            parent,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=capacity["requiredFreeBytes"] - 1,
            cleanup_can_age_out=False,
            children=_children(parent),
        )
    existing = _children(parent)
    existing["runtime-staging"].mkdir()
    with pytest.raises(StorageReadinessError, match="existing-destination"):
        assess_future_root(
            parent,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=capacity["requiredFreeBytes"],
            cleanup_can_age_out=False,
            children=existing,
        )
    other = durable_tmp / "escape"
    other.mkdir()
    with pytest.raises(StorageReadinessError, match="cleanup-escape"):
        require_cleanup_scope(other, parent)
    traversed = durable_tmp / "durable" / ".." / "durable"
    with pytest.raises(StorageReadinessError, match="path-escape"):
        assess_future_root(
            traversed,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=capacity["requiredFreeBytes"],
            cleanup_can_age_out=False,
            children=_children(parent),
        )


def test_device_mismatch_is_rejected(durable_tmp: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    parent = _parent(durable_tmp)
    capacity = recomputed_capacity()
    durable = __import__(
        "patchpilot_intelligence_evals.acquisition_durable_root",
        fromlist=["DurableRootError"],
    )

    def _raise(_paths: tuple[Path, ...]) -> None:
        raise durable.DurableRootError("storage")

    monkeypatch.setattr(
        "patchpilot_intelligence_evals.durable_storage_readiness.require_same_device",
        _raise,
    )
    with pytest.raises(StorageReadinessError, match="device-mismatch"):
        assess_future_root(
            parent,
            repository=repo_root(),
            filesystem_type="ext4",
            free_bytes=capacity["requiredFreeBytes"],
            cleanup_can_age_out=False,
            children=_children(parent),
        )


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


def _bytes_field(field: int, payload: bytes) -> bytes:
    return _varint((field << 3) | 2) + _varint(len(payload)) + payload


def _text(field: int, value: str) -> bytes:
    return _bytes_field(field, value.encode("utf-8"))


def _varint_field(field: int, value: int) -> bytes:
    return _varint((field << 3) | 0) + _varint(value)


def _message(field: int, payload: bytes) -> bytes:
    return _bytes_field(field, payload)


def _typed_value(name: str, dtype: int) -> bytes:
    tensor = _varint_field(1, dtype)
    return _text(1, name) + _message(2, _message(1, tensor))


def _initializer(name: str, dtype: int, *, external: bool = False) -> bytes:
    payload = _varint_field(2, dtype) + _text(8, name)
    if not external:
        return payload
    entry = _text(1, "location") + _text(2, "model_q4.onnx_data")
    return payload + _message(13, entry) + _varint_field(14, 1)


def _graph_bytes(
    *,
    domain: str = "com.microsoft",
    op_type: str = "MatMulNBits",
    version: int = 1,
    activation: int = 1,
    weights: int = 2,
) -> bytes:
    node = (
        _text(1, "A")
        + _text(1, "B")
        + _text(1, "scales")
        + _text(2, "Y")
        + _text(4, op_type)
        + _text(7, domain)
    )
    graph = (
        _message(1, node)
        + _message(5, _initializer("B", weights, external=True))
        + _message(5, _initializer("scales", activation))
        + _message(11, _typed_value("A", activation))
        + _message(11, _typed_value("input_ids", 1))
        + _message(12, _typed_value("Y", activation))
        + _message(12, _typed_value("logits", 1))
    )
    opset_default = _message(8, _varint_field(2, 21))
    opset_ms = _message(8, _text(1, "com.microsoft") + _varint_field(2, version))
    return _varint_field(1, 10) + opset_default + opset_ms + _message(7, graph)


def _write_graph(root: Path, payload: bytes) -> tuple[Path, Path]:
    graph = root / "onnx" / "model_q4.onnx"
    data = root / "onnx" / "model_q4.onnx_data"
    graph.parent.mkdir(parents=True)
    graph.write_bytes(payload)
    data.write_bytes(b"synthetic-bytes")
    return graph, data


def test_closed_tuple_accepts_supported_cpu_graph(tmp_path: Path) -> None:
    graph, data = _write_graph(tmp_path, _graph_bytes())
    report = inspect_closed_graph(
        graph, tmp_path, external_bytes=data.stat().st_size, provider="CPUExecutionProvider"
    )
    assert report["sessionCreated"] is False
    assert report["closedPolicyDigest"] == policy_digest()


def test_closed_policy_rejects_domain_operator_version_dtype_and_provider(tmp_path: Path) -> None:
    payloads = (
        _graph_bytes(domain="com.microsoft", op_type="GroupQueryAttention"),
        _graph_bytes(domain="org.example", op_type="MatMulNBits"),
        _graph_bytes(version=2),
        _graph_bytes(activation=16),
        _graph_bytes(weights=1),
    )
    for index, payload in enumerate(payloads):
        root = tmp_path / f"case-{index}"
        graph, data = _write_graph(root, payload)
        with pytest.raises(ClosedGraphPolicyError):
            inspect_closed_graph(
                graph,
                root,
                external_bytes=data.stat().st_size,
                provider="CPUExecutionProvider",
            )
    graph, data = _write_graph(tmp_path / "gpu", _graph_bytes())
    with pytest.raises(ClosedGraphPolicyError, match="provider-unresolved"):
        inspect_closed_graph(
            graph,
            tmp_path / "gpu",
            external_bytes=data.stat().st_size,
            provider="CUDAExecutionProvider",
        )


def test_blanket_domain_and_actual_graph_stay_blocked(tmp_path: Path) -> None:
    graph, data = _write_graph(
        tmp_path, _graph_bytes(domain="com.microsoft", op_type="MatMulNBitsMlp")
    )
    with pytest.raises(ClosedGraphPolicyError):
        inspect_closed_graph(
            graph, tmp_path, external_bytes=data.stat().st_size, provider="CPUExecutionProvider"
        )
    with pytest.raises(ClosedGraphPolicyError, match="actual-graph-unobserved"):
        refuse_actual_graph()


def test_readiness_record_and_validators() -> None:
    record = load_record()
    assert record["readinessDigest"] == record_digest()
    assert record["disposition"] == DISPOSITION
    assert record["liveExecutionAuthorized"] is False
    assert record["operatorApproval"] == "not-issued"
    assert VALIDATION == (
        "independent-operator-approval-validation",
        "executor-sha-attestation-validation",
        "durable-storage-policy-validation",
        "closed-graph-operator-policy-validation",
        "live-acquisition-readiness-validation",
    )
    review = load_track12p1_implementation_review()
    assert review["reviewDigest"] == review_digest(review)
    assert review["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert review["verdict"] == "LIVE ACQUISITION READINESS BLOCKED"
    assert REVIEW_VALIDATION == ("track12p1-implementation-review-validation",)


def test_nonce_store_rejects_replay(tmp_path: Path) -> None:
    store = tmp_path / "nonces"
    consume_nonce(store, _NONCE)
    with pytest.raises(ApprovalError, match="replay"):
        consume_nonce(store, _NONCE)
