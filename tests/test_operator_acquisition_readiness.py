"""Synthetic Track 12P-2 operator-readiness gates. No real key or live payload is used."""

from __future__ import annotations

import base64
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.acquisition_ci_attestation import required_contexts
from patchpilot_intelligence_evals.acquisition_operator_approval import (
    ALGORITHM,
    ALGORITHM_VERSION,
    ENVELOPE_VERSION,
    REPOSITORY,
    public_key_id,
    signed_payload,
)
from patchpilot_intelligence_evals.closed_graph_operator_policy import (
    ClosedGraphPolicyError,
    inspect_closed_graph,
    refuse_actual_graph,
)
from patchpilot_intelligence_evals.durable_storage_proposal import (
    PROPOSED_PATH,
)
from patchpilot_intelligence_evals.durable_storage_proposal import (
    policy_document as storage_policy,
)
from patchpilot_intelligence_evals.github_executor_authority import (
    FUTURE_LIVE_SHA,
    MERGED_TRACK12P1_SHA,
)
from patchpilot_intelligence_evals.github_executor_authority import (
    policy_document as github_policy,
)
from patchpilot_intelligence_evals.graph_policy_continuity import policy_document as graph_policy
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.operator_acquisition_readiness import (
    DISPOSITION,
    load_record,
    record_digest,
)
from patchpilot_intelligence_evals.operator_acquisition_readiness_cli import VALIDATION
from patchpilot_intelligence_evals.operator_signing_boundary import (
    SigningBoundaryError,
    verify_operator_envelope,
)
from patchpilot_intelligence_evals.operator_signing_boundary import (
    policy_document as signing_policy,
)
from patchpilot_intelligence_evals.track12p2_implementation_review import (
    load_track12p2_implementation_review,
)
from patchpilot_intelligence_evals.track12p2_review_cli import VALIDATION as REVIEW_VALIDATION

_SHA = "a" * 40
_ATTEMPT = "b" * 64
_NONCE = "c" * 64
_PLAN = "d" * 64
_CHECKPOINT = "e" * 64
_RUNTIME = "f" * 64
_SANDBOX = "1" * 64
_NOW = "2026-12-22T12:00:00Z"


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
        "expiresAt": "2026-12-22T13:00:00Z",
        "freeBytes": 20,
        "issuedAt": "2026-12-22T11:00:00Z",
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
    revoked = overrides.get("revoked_key_ids", frozenset())
    if (
        not isinstance(key, bytes)
        or not isinstance(expected, dict)
        or not isinstance(identity, dict)
    ):
        raise AssertionError("override")
    if nonce_store is not None and not isinstance(nonce_store, Path):
        raise AssertionError("override")
    if not isinstance(now, str) or not isinstance(consumed, frozenset):
        raise AssertionError("override")
    if revoked is not None and not isinstance(revoked, frozenset):
        raise AssertionError("override")
    return verify_operator_envelope(
        envelope,
        public_key=key,
        expected=expected,
        now=now,
        nonce_store=nonce_store,
        consumed_attempts=consumed,
        identity=identity,
        revoked_key_ids=revoked,
    )


def test_valid_synthetic_signature(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    result = _verify(envelope, public_key, tmp_path)
    assert result["verified"] is True
    assert result["nonceConsumed"] is True
    assert result["revocationChecked"] is True


def test_tampered_expired_replay_wrong_signer_and_binding(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    other_dir = tmp_path / "other"
    other_dir.mkdir()
    other_key, _other_private = _synthetic_keys(other_dir)
    envelope = _envelope(public_key, private, tmp_path)
    envelope["planDigest"] = "9" * 64
    with pytest.raises(SigningBoundaryError, match="bad-signature"):
        _verify(envelope, public_key, tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    expected = _expected()
    expected["checkpointDigest"] = "8" * 64
    with pytest.raises(SigningBoundaryError, match="binding-drift"):
        _verify(envelope, public_key, tmp_path, expected=expected)
    envelope = _envelope(public_key, private, tmp_path)
    expected = _expected()
    expected["rootPaths"] = {"runtime-staging": "other"}
    with pytest.raises(SigningBoundaryError, match="binding-drift"):
        _verify(envelope, public_key, tmp_path, expected=expected)
    envelope = _envelope(public_key, private, tmp_path)
    expected = _expected()
    expected["executorCommitSha"] = "7" * 40
    with pytest.raises(SigningBoundaryError, match="binding-drift"):
        _verify(envelope, public_key, tmp_path, expected=expected)
    envelope = _envelope(public_key, private, tmp_path)
    with pytest.raises(SigningBoundaryError, match="wrong-key"):
        _verify(envelope, other_key, tmp_path)
    expired = _envelope(
        public_key,
        private,
        tmp_path,
        expiresAt="2026-12-22T11:30:00Z",
        nonce="6" * 64,
    )
    with pytest.raises(SigningBoundaryError, match="expired"):
        _verify(expired, public_key, tmp_path)
    envelope = _envelope(public_key, private, tmp_path, nonce="5" * 64)
    _verify(envelope, public_key, tmp_path)
    with pytest.raises(SigningBoundaryError, match="replay"):
        _verify(envelope, public_key, tmp_path)
    unsigned = dict(envelope)
    unsigned["signature"] = ""
    with pytest.raises(SigningBoundaryError, match="missing-signature"):
        _verify(unsigned, public_key, tmp_path)


def test_missing_revocation_or_nonce_state_and_revoked_key(tmp_path: Path) -> None:
    public_key, private = _synthetic_keys(tmp_path)
    envelope = _envelope(public_key, private, tmp_path)
    with pytest.raises(SigningBoundaryError, match="missing-revocation-state"):
        _verify(envelope, public_key, tmp_path, revoked_key_ids=None)
    with pytest.raises(SigningBoundaryError, match="missing-nonce-state"):
        _verify(envelope, public_key, tmp_path, nonce_store=None)
    with pytest.raises(SigningBoundaryError, match="revoked-key"):
        _verify(
            envelope,
            public_key,
            tmp_path,
            revoked_key_ids=frozenset({public_key_id(public_key)}),
        )


def test_signing_boundary_stays_blocked() -> None:
    policy = signing_policy()
    assert policy["status"] == "blocked"
    assert policy["independenceDemonstrated"] is False
    assert policy["envelopeSemanticsUnchanged"] is True
    assert policy["threatModel"]["cursorSharesOperatorUid"] is True
    assert policy["threatModel"]["sudoGroupMember"] is True
    assert policy["threatModel"]["passwordlessSudo"] == "unresolved"
    assert policy["privateKeyGeneratedInSession"] is False


def test_github_authority_distinguishes_pr_and_push_checks() -> None:
    policy = github_policy()
    assert policy["mergedTrack12p1ExecutorSha"] == MERGED_TRACK12P1_SHA
    assert policy["futureLiveSha"] == FUTURE_LIVE_SHA
    assert policy["status"] == "pending-future-executor-sha"
    assert "Dependency Review" in policy["pullRequestRequiredContexts"]
    assert "Dependency Review" not in policy["pushRequiredContexts"]
    assert "CodeQL" in policy["pushRequiredContexts"]
    assert policy["mergeCommitMissingRequiredContexts"] == ["CodeQL", "Dependency Review"]
    assert policy["githubSettingsModified"] is False
    assert required_contexts("pull_request") != required_contexts("push")


def test_storage_proposal_is_uncreated() -> None:
    policy = storage_policy()
    assert policy["proposedPath"] == PROPOSED_PATH
    assert policy["proposedPathCreated"] is False
    assert policy["proposedPathApproved"] is False
    assert policy["status"] == "awaiting-operator-action"
    assert policy["observedFreeBytes"] > policy["requiredFreeBytes"]
    assert policy["rootCreatedOrModified"] is False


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


def _graph_bytes(*, op_type: str = "MatMulNBits", activation: int = 1) -> bytes:
    node = (
        _text(1, "A")
        + _text(1, "B")
        + _text(1, "scales")
        + _text(2, "Y")
        + _text(4, op_type)
        + _text(7, "com.microsoft")
    )
    graph = (
        _message(1, node)
        + _message(5, _initializer("B", 2, external=True))
        + _message(5, _initializer("scales", activation))
        + _message(11, _typed_value("A", activation))
        + _message(11, _typed_value("input_ids", 1))
        + _message(12, _typed_value("Y", activation))
        + _message(12, _typed_value("logits", 1))
    )
    opset_default = _message(8, _varint_field(2, 21))
    opset_ms = _message(8, _text(1, "com.microsoft") + _varint_field(2, 1))
    return _varint_field(1, 10) + opset_default + opset_ms + _message(7, graph)


def _write_graph(root: Path, payload: bytes) -> tuple[Path, Path]:
    graph = root / "onnx" / "model_q4.onnx"
    data = root / "onnx" / "model_q4.onnx_data"
    graph.parent.mkdir(parents=True)
    graph.write_bytes(payload)
    data.write_bytes(b"synthetic-bytes")
    return graph, data


def test_graph_policy_continuity_rejects_blanket_and_bfloat16(tmp_path: Path) -> None:
    policy = graph_policy()
    assert policy["status"] == "passed"
    assert policy["blanketComMicrosoftAuthorization"] is False
    assert policy["actualSmolLM3GraphObserved"] is False
    assert policy["preservedTrack12nGraphOpened"] is False
    graph, data = _write_graph(tmp_path, _graph_bytes())
    report = inspect_closed_graph(
        graph, tmp_path, external_bytes=data.stat().st_size, provider="CPUExecutionProvider"
    )
    assert report["sessionCreated"] is False
    blocked, blocked_data = _write_graph(
        tmp_path / "blanket", _graph_bytes(op_type="MatMulNBitsMlp")
    )
    with pytest.raises(ClosedGraphPolicyError):
        inspect_closed_graph(
            blocked,
            tmp_path / "blanket",
            external_bytes=blocked_data.stat().st_size,
            provider="CPUExecutionProvider",
        )
    bad, bad_data = _write_graph(tmp_path / "bf16", _graph_bytes(activation=16))
    with pytest.raises(ClosedGraphPolicyError):
        inspect_closed_graph(
            bad,
            tmp_path / "bf16",
            external_bytes=bad_data.stat().st_size,
            provider="CPUExecutionProvider",
        )
    with pytest.raises(ClosedGraphPolicyError, match="actual-graph-unobserved"):
        refuse_actual_graph()


def test_consolidated_readiness_record() -> None:
    record = load_record()
    assert record["readinessDigest"] == record_digest()
    assert record["disposition"] == DISPOSITION
    assert record["liveExecutionAuthorized"] is False
    assert record["operatorApproval"] == "not-issued"
    assert record["gates"]["operatorSigning"]["status"] == "blocked"
    assert record["gates"]["executorSha"]["status"] == "pending-future-executor-sha"
    assert record["gates"]["durableStorage"]["status"] == "awaiting-operator-action"
    assert record["gates"]["graphPolicy"]["status"] == "passed"
    assert VALIDATION == (
        "independent-operator-signing-validation",
        "github-executor-authority-validation",
        "durable-storage-proposal-validation",
        "graph-policy-continuity-validation",
        "operator-acquisition-readiness-validation",
    )
    review = load_track12p2_implementation_review()
    assert review["reviewDigest"] == review_digest(review)
    assert review["reviewStatus"] == "accepted-by-principal-systems-architect"
    assert review["verdict"] == "OPERATOR READINESS BLOCKED"
    assert review["readinessDigest"] == record["readinessDigest"]
    assert review["gateA"]["separateUnixSigningAccountAloneInsufficient"] is True
    assert REVIEW_VALIDATION == ("track12p2-implementation-review-validation",)
