"""Synthetic inventory canonicalization tests. No preserved payload is opened."""

from __future__ import annotations

import hashlib
import os
import random
import shutil
import socket
import stat
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.candidate_inventory_verification import (
    COMPLETE_FAILED,
    COMPLETE_PASSED,
    MEMBERSHIP_FAILED,
    MEMBERSHIP_PASSED,
    TRACK12N_ATTEMPT_ID,
    TRACK12N_CHECKPOINT_DIGEST,
    TRACK12N_PLAN_DIGEST,
    TRACK12N_REVIEW_DIGEST,
    InventoryVerification,
    InventoryVerificationError,
    compare_inventory_members,
    contract_digest,
    contract_document,
    executor_failure_code,
    normalize_inventory_path,
    reject_duplicate_paths,
    verify_candidate_inventory,
    verify_transferred_inventory,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.corrected_abi_acquisition import (
    INVENTORY_DIGEST,
    PROTOCOL_DIGEST,
    load_plan,
)
from patchpilot_intelligence_evals.schemas import repo_root
from patchpilot_intelligence_evals.smollm3_acquisition_plan import required_files
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)
from patchpilot_intelligence_evals.verification_seal import inventory_identity

_PLAN_PATHS = tuple(str(item["path"]) for item in required_files())
_IDENTITIES = {str(item["path"]): str(item["upstreamIdentity"]) for item in required_files()}


def _payload(path: str) -> bytes:
    return f"synthetic:{path}\n".encode()


def _digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _rows(order: Sequence[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in order:
        payload = _payload(path)
        digest = _digest(payload)
        identity = _IDENTITIES[path]
        rows.append(
            {
                "expectedBytes": len(payload),
                "expectedLocalSha256": None if identity == "unavailable" else digest,
                "localSha256": digest,
                "path": path,
                "upstreamIdentity": identity,
            }
        )
    return rows


def _write(root: Path, payloads: Mapping[str, bytes]) -> None:
    for relative, payload in payloads.items():
        destination = root.joinpath(*relative.split("/"))
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)


def _tree(root: Path, order: Sequence[str] | None = None) -> list[dict[str, object]]:
    selected = tuple(order) if order is not None else _PLAN_PATHS
    _write(root, {path: _payload(path) for path in selected})
    return _rows(selected)


def _canonical(root: Path, order: Sequence[str]) -> InventoryVerification:
    return verify_candidate_inventory(root, _rows(order))


def test_plan_order_differs_from_sorted_order_and_still_passes(tmp_path: Path) -> None:
    assert _PLAN_PATHS != tuple(sorted(_PLAN_PATHS))
    assert len(_PLAN_PATHS) == 8
    _write(tmp_path, {path: _payload(path) for path in _PLAN_PATHS})
    evidence = _canonical(tmp_path, _PLAN_PATHS)
    assert evidence.membership_status == MEMBERSHIP_PASSED
    assert evidence.complete_status == COMPLETE_PASSED
    assert tuple(item["relativeName"] for item in evidence.files) == tuple(sorted(_PLAN_PATHS))
    assert evidence.evidence_digest == inventory_identity(list(evidence.files))


def test_reverse_shuffled_and_walk_orders_share_canonical_evidence(tmp_path: Path) -> None:
    _write(tmp_path, {path: _payload(path) for path in reversed(sorted(_PLAN_PATHS))})
    shuffled = list(_PLAN_PATHS)
    random.Random(20261218).shuffle(shuffled)
    original = _canonical(tmp_path, _PLAN_PATHS)
    reverse = _canonical(tmp_path, tuple(reversed(_PLAN_PATHS)))
    permuted = _canonical(tmp_path, shuffled)
    assert original.canonical_evidence == reverse.canonical_evidence == permuted.canonical_evidence
    assert original.evidence_digest == reverse.evidence_digest == permuted.evidence_digest
    assert tuple(item["relativeName"] for item in original.files) == tuple(sorted(_PLAN_PATHS))


def test_transferred_record_order_is_not_inventory_identity(tmp_path: Path) -> None:
    rows = _tree(tmp_path)
    records = [
        {"bytes": row["expectedBytes"], "path": row["path"], "sha256": row["localSha256"]}
        for row in reversed(rows)
    ]
    logical = sum(len(_payload(path)) for path in _PLAN_PATHS)
    evidence = verify_transferred_inventory(tmp_path, rows, records, logical)
    direct = verify_candidate_inventory(tmp_path, rows)
    assert evidence.canonical_evidence == direct.canonical_evidence
    with pytest.raises(InventoryVerificationError) as mismatch:
        verify_transferred_inventory(tmp_path, rows, records, logical + 1)
    assert mismatch.value.code == "inventory-mismatch"
    assert mismatch.value.membership_status == MEMBERSHIP_PASSED
    assert mismatch.value.complete_status == COMPLETE_FAILED


def test_duplicate_expected_and_observed_paths_are_rejected_before_acceptance() -> None:
    with pytest.raises(InventoryVerificationError) as expected:
        reject_duplicate_paths(["config.json", "config.json"], code="duplicate-expected-path")
    assert expected.value.code == "duplicate-expected-path"
    with pytest.raises(InventoryVerificationError) as observed:
        reject_duplicate_paths(
            ["onnx/model_q4.onnx", "onnx/model_q4.onnx"],
            code="duplicate-observed-path",
        )
    assert observed.value.code == "duplicate-observed-path"
    rows = _rows(_PLAN_PATHS)
    rows.append(dict(rows[-1]))
    with pytest.raises(InventoryVerificationError) as inventory:
        verify_candidate_inventory(Path("missing-inventory-root"), rows)
    assert inventory.value.code == "duplicate-expected-path"
    assert inventory.value.membership_status == MEMBERSHIP_FAILED


def test_member_comparison_is_order_independent_and_reports_both_sides() -> None:
    compare_inventory_members(list(reversed(_PLAN_PATHS)), sorted(_PLAN_PATHS))
    observed = list(_PLAN_PATHS)
    observed[0] = "extra.json"
    with pytest.raises(InventoryVerificationError) as caught:
        compare_inventory_members(list(_PLAN_PATHS), observed)
    assert caught.value.code == "inventory-mismatch"
    assert caught.value.missing == (_PLAN_PATHS[0],)
    assert caught.value.unexpected == ("extra.json",)


def test_missing_unexpected_and_substitution_are_rejected(tmp_path: Path) -> None:
    rows = _rows(_PLAN_PATHS)
    payloads = {path: _payload(path) for path in _PLAN_PATHS if path != "generation_config.json"}
    _write(tmp_path, payloads)
    with pytest.raises(InventoryVerificationError) as missing:
        verify_candidate_inventory(tmp_path, rows)
    assert missing.value.code == "missing-path"
    assert missing.value.missing == ("generation_config.json",)
    assert missing.value.unexpected == ()
    _write(tmp_path, {"README.md": b"extra\n", **payloads})
    with pytest.raises(InventoryVerificationError) as substituted:
        verify_candidate_inventory(tmp_path, rows)
    assert substituted.value.code == "inventory-mismatch"
    assert substituted.value.missing == ("generation_config.json",)
    assert substituted.value.unexpected == ("README.md",)
    _write(tmp_path, {path: _payload(path) for path in _PLAN_PATHS})
    (tmp_path / "README.md").write_bytes(b"extra\n")
    with pytest.raises(InventoryVerificationError) as unexpected:
        verify_candidate_inventory(tmp_path, rows)
    assert unexpected.value.code == "unexpected-path"
    assert unexpected.value.unexpected == ("README.md",)
    assert unexpected.value.missing == ()


def test_wrong_size_and_wrong_sha256_are_rejected(tmp_path: Path) -> None:
    rows = _tree(tmp_path)
    graph = tmp_path / "onnx" / "model_q4.onnx"
    graph.write_bytes(_payload("onnx/model_q4.onnx") + b"x")
    with pytest.raises(InventoryVerificationError) as sized:
        verify_candidate_inventory(tmp_path, rows)
    assert sized.value.code == "size-mismatch"
    assert sized.value.membership_status == MEMBERSHIP_PASSED
    assert sized.value.paths == ("onnx/model_q4.onnx",)
    flipped = bytearray(_payload("onnx/model_q4.onnx"))
    flipped[0] ^= 0x01
    graph.write_bytes(bytes(flipped))
    with pytest.raises(InventoryVerificationError) as upstream:
        verify_candidate_inventory(tmp_path, rows)
    assert upstream.value.code == "upstream-identity-mismatch"
    assert upstream.value.membership_status == MEMBERSHIP_PASSED
    template = tmp_path / "chat_template.jinja"
    template_bytes = bytearray(_payload("chat_template.jinja"))
    template_bytes[0] ^= 0x01
    template.write_bytes(bytes(template_bytes))
    graph.write_bytes(_payload("onnx/model_q4.onnx"))
    with pytest.raises(InventoryVerificationError) as template_error:
        verify_candidate_inventory(tmp_path, rows)
    assert template_error.value.code == "template-mismatch"
    local = tmp_path / "config.json"
    local_bytes = bytearray(_payload("config.json"))
    local_bytes[0] ^= 0x01
    local.write_bytes(bytes(local_bytes))
    template.write_bytes(_payload("chat_template.jinja"))
    with pytest.raises(InventoryVerificationError) as local_error:
        verify_candidate_inventory(tmp_path, rows)
    assert local_error.value.code == "local-digest-mismatch"
    assert _IDENTITIES["config.json"] == "unavailable"


def test_unavailable_upstream_does_not_invent_an_expected_hash(tmp_path: Path) -> None:
    rows = _rows(("config.json",))
    assert rows[0]["expectedLocalSha256"] is None
    _write(tmp_path, {"config.json": _payload("config.json")})
    evidence = verify_candidate_inventory(tmp_path, rows)
    assert evidence.files[0]["sha256"] == _digest(_payload("config.json"))
    invented = dict(rows[0])
    invented["expectedLocalSha256"] = _digest(_payload("config.json"))
    with pytest.raises(InventoryVerificationError) as caught:
        verify_candidate_inventory(tmp_path, [invented])
    assert caught.value.code == "inventory-mismatch"


def _replace_config(tmp_path: Path) -> tuple[list[dict[str, Any]], Path]:
    rows = _tree(tmp_path)
    config = tmp_path / "config.json"
    config.unlink()
    return rows, config


def test_symlink_and_dangling_symlink_are_rejected(tmp_path: Path) -> None:
    rows, config = _replace_config(tmp_path)
    config.symlink_to(tmp_path / "tokenizer.json")
    with pytest.raises(InventoryVerificationError) as linked:
        verify_candidate_inventory(tmp_path, rows)
    assert linked.value.code == "symlink"
    config.unlink()
    config.symlink_to(tmp_path / "missing-target")
    with pytest.raises(InventoryVerificationError) as dangling:
        verify_candidate_inventory(tmp_path, rows)
    assert dangling.value.code == "dangling-symlink"


def test_symlink_directory_cannot_escape_the_root(tmp_path: Path) -> None:
    rows = _tree(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "model_q4.onnx").write_bytes(b"escaped")
    onnx = tmp_path / "onnx"
    shutil.rmtree(onnx)
    onnx.symlink_to(outside, target_is_directory=True)
    with pytest.raises(InventoryVerificationError) as escaped:
        verify_candidate_inventory(tmp_path, rows)
    assert escaped.value.code == "symlink"


def test_directory_fifo_socket_and_hardlink_are_rejected(tmp_path: Path) -> None:
    rows, config = _replace_config(tmp_path)
    config.mkdir()
    with pytest.raises(InventoryVerificationError) as directory:
        verify_candidate_inventory(tmp_path, rows)
    assert directory.value.code == "directory"
    config.rmdir()
    os.mkfifo(config)
    with pytest.raises(InventoryVerificationError) as fifo:
        verify_candidate_inventory(tmp_path, rows)
    assert fifo.value.code == "fifo"
    config.unlink()
    sock = socket.socket(socket.AF_UNIX)
    try:
        sock.bind(str(config))
        with pytest.raises(InventoryVerificationError) as socket_error:
            verify_candidate_inventory(tmp_path, rows)
        assert socket_error.value.code == "socket"
    finally:
        sock.close()
    config.unlink()
    outside_file = tmp_path / "outside-file"
    outside_file.write_bytes(b"not-the-inventory")
    os.link(outside_file, config)
    with pytest.raises(InventoryVerificationError) as hardlink:
        verify_candidate_inventory(tmp_path, rows)
    assert hardlink.value.code == "hard-link-uniqueness"


def test_unexpected_empty_directory_is_rejected(tmp_path: Path) -> None:
    rows = _tree(tmp_path)
    (tmp_path / "notes").mkdir()
    with pytest.raises(InventoryVerificationError) as caught:
        verify_candidate_inventory(tmp_path, rows)
    assert caught.value.code == "directory"


def test_device_node_is_rejected_when_the_platform_allows_it(tmp_path: Path) -> None:
    rows = _tree(tmp_path)
    config = tmp_path / "config.json"
    config.unlink()
    try:
        os.mknod(config, stat.S_IFCHR | 0o600, os.makedev(1, 3))
    except OSError as exc:
        pytest.skip(
            f"device node creation is unsupported on this platform: {exc.errno} {exc.strerror}"
        )
    with pytest.raises(InventoryVerificationError) as device:
        verify_candidate_inventory(tmp_path, rows)
    assert device.value.code == "device-file"


def test_path_normalization_collisions_and_traversal_are_rejected(tmp_path: Path) -> None:
    rows = _tree(tmp_path)
    traversed = [dict(row) for row in rows]
    traversed[0]["path"] = "onnx//model_q4.onnx"
    with pytest.raises(InventoryVerificationError) as separators:
        verify_candidate_inventory(tmp_path, traversed)
    assert separators.value.code == "path-traversal"
    dotted = [dict(row) for row in rows]
    dotted[0]["path"] = "onnx/./model_q4.onnx"
    with pytest.raises(InventoryVerificationError) as dot:
        verify_candidate_inventory(tmp_path, dotted)
    assert dot.value.code == "path-traversal"
    escaped = [dict(row) for row in rows]
    escaped[0]["path"] = "../secret.json"
    with pytest.raises(InventoryVerificationError) as parent:
        verify_candidate_inventory(tmp_path, escaped)
    assert parent.value.code == "path-traversal"
    absolute = [dict(row) for row in rows]
    absolute[0]["path"] = "/etc/config.json"
    with pytest.raises(InventoryVerificationError) as rooted:
        verify_candidate_inventory(tmp_path, absolute)
    assert rooted.value.code == "absolute-path"
    slashed = [dict(row) for row in rows]
    slashed[0]["path"] = "onnx\\model_q4.onnx"
    with pytest.raises(InventoryVerificationError) as platform:
        verify_candidate_inventory(tmp_path, slashed)
    assert platform.value.code == "path-traversal"
    nulled = [dict(row) for row in rows]
    nulled[0]["path"] = "onnx/\x00model_q4.onnx"
    with pytest.raises(InventoryVerificationError) as nul:
        verify_candidate_inventory(tmp_path, nulled)
    assert nul.value.code == "path-traversal"
    collided = [dict(row) for row in rows]
    collided.append(
        {
            "expectedBytes": 1,
            "expectedLocalSha256": "ab" * 32,
            "path": "Config.json",
            "upstreamIdentity": "sha256",
        }
    )
    with pytest.raises(InventoryVerificationError) as collision:
        verify_candidate_inventory(tmp_path, collided)
    assert collision.value.code == "case-collision"
    assert collision.value.paths == tuple(sorted(("config.json", "Config.json")))
    _write(tmp_path, {"Config.json": b"other\n"})
    with pytest.raises(InventoryVerificationError) as observed:
        verify_candidate_inventory(tmp_path, rows)
    assert observed.value.code == "case-collision"
    assert observed.value.paths == tuple(sorted(("config.json", "Config.json")))
    assert normalize_inventory_path("config.json") == "config.json"
    assert normalize_inventory_path("Config.json") == "Config.json"


def test_failure_does_not_continue_to_seal_or_promotion(tmp_path: Path) -> None:
    rows = _rows(_PLAN_PATHS)
    _write(tmp_path, {path: _payload(path) for path in _PLAN_PATHS if path != "config.json"})
    continued: list[str] = []
    with pytest.raises(InventoryVerificationError):
        verify_candidate_inventory(tmp_path, rows)
        continued.extend(("graph", "session", "seal", "promotion"))
    assert continued == []


def test_case_collision_diagnostic_uses_a_sorted_pair() -> None:
    pair = ("Config.json", "config.json")
    diagnostic = tuple(sorted(pair))
    for order in (pair, tuple(reversed(pair))):
        with pytest.raises(InventoryVerificationError) as caught:
            reject_duplicate_paths(order, code="duplicate-observed-path")
        assert caught.value.code == "case-collision"
        assert caught.value.paths == diagnostic


def test_both_executors_invoke_the_shared_inventory_verifier() -> None:
    verifier_path = "src/patchpilot_intelligence_evals/candidate_inventory_verification.py"
    verifier = (repo_root() / verifier_path).read_text(encoding="utf-8")
    assert verifier.count("def verify_candidate_inventory(") == 1
    assert verifier.count("def verify_transferred_inventory(") == 1
    executors = (
        "src/patchpilot_intelligence_evals/corrected_abi_execution.py",
        "src/patchpilot_intelligence_evals/restored_source_execution.py",
    )
    for relative in executors:
        source = (repo_root() / relative).read_text(encoding="utf-8")
        assert "candidate_inventory_verification import (" in source
        assert source.count("verify_transferred_inventory(") == 1
        assert "def verify_candidate_inventory(" not in source
        assert "def verify_transferred_inventory(" not in source
        assert "def compare_inventory_members(" not in source
        assert "_regular_files(quarantine) != names" not in source
        assert 'for path in sorted(root.rglob("*")):' not in source
        start = source.index("def execute_attempt(")
        end = source.index("\ndef register(", start)
        body = source[start:end]
        transfer = body.index("candidate_files = _transfer_candidate(")
        graph = body.index("graph = inspect_graph(")
        seal = body.index("seal = _write_seals(")
        promotion = body.index("_promote(")
        assert transfer < graph < seal < promotion
        transfer_start = source.index("def _transfer_candidate(")
        transfer_end = source.index("\ndef ", transfer_start + 1)
        assert "verify_transferred_inventory(" in source[transfer_start:transfer_end]


def test_executor_checks_inventory_before_graph_seal_and_promotion() -> None:
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/corrected_abi_execution.py"
    ).read_text(encoding="utf-8")
    start = source.index("def execute_attempt(")
    end = source.index("def register(", start)
    body = source[start:end]
    transfer = body.index("candidate_files = _transfer_candidate(")
    graph = body.index("graph = inspect_graph(")
    seal = body.index("seal = _write_seals(")
    promotion = body.index("_promote(")
    assert transfer < graph < seal < promotion
    assert "verify_transferred_inventory(" in source
    assert executor_failure_code("missing-path") == "inventory-mismatch"
    assert executor_failure_code("unexpected-path") == "unexpected-file"
    assert executor_failure_code("symlink") == "unexpected-file"
    assert executor_failure_code("size-mismatch") == "size-mismatch"
    assert executor_failure_code("upstream-identity-mismatch") == "upstream-identity-mismatch"
    assert executor_failure_code("template-mismatch") == "upstream-identity-mismatch"
    assert executor_failure_code("unknown-code") == "inventory-mismatch"


def test_verifier_is_candidate_neutral_and_streams_past_one_chunk(tmp_path: Path) -> None:
    payload = b"a" * 70_000
    digest = _digest(payload)
    (tmp_path / "note.json").write_bytes(payload)
    evidence = verify_candidate_inventory(
        tmp_path,
        [
            {
                "expectedBytes": len(payload),
                "expectedLocalSha256": digest,
                "localSha256": digest,
                "path": "note.json",
                "upstreamIdentity": "sha256",
            }
        ],
    )
    assert evidence.complete_status == COMPLETE_PASSED
    assert evidence.logical_bytes == 70_000
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/candidate_inventory_verification.py"
    ).read_text(encoding="utf-8")
    assert "== 8" not in source
    assert "!= 8" not in source
    assert TRACK12N_ATTEMPT_ID not in source[source.index("def verify_candidate_inventory(") :]
    assert "inspect_graph" not in source
    assert "local-records" not in source


def test_sealed_track12n_identities_remain_unchanged() -> None:
    plan = load_plan()
    review = load_track12n_implementation_review()
    assert plan["planDigest"] == TRACK12N_PLAN_DIGEST
    assert plan["inventoryDigest"] == INVENTORY_DIGEST
    assert plan["protocol"]["protocolDigest"] == PROTOCOL_DIGEST
    assert review["reviewDigest"] == TRACK12N_REVIEW_DIGEST
    assert review["checkpointDigest"] == TRACK12N_CHECKPOINT_DIGEST
    assert review["attemptId"] == TRACK12N_ATTEMPT_ID
    assert review["attemptConsumed"] is True
    assert review["attemptResumable"] is False
    assert review["inventoryDefect"]["inventoryVerificationGate"] == "failed"
    assert review["executorInventoryComparatorModified"] is False
    assert plan["operatorApproval"] == "not-issued"
    assert plan["attemptId"] == "not-issued"
    document = contract_document()
    assert document["consumedAttemptReuseAuthorized"] is False
    assert document["preservedBytesReadAuthorized"] is False
    assert document["freshPlanRequired"] is True
    assert document["freshOperatorCheckpointRequired"] is True
    assert contract_digest() == ("dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f")
    summary_code = main(["candidate-inventory-canonicalization-validation"])
    assert summary_code == 0


def test_root_symlink_is_rejected(tmp_path: Path) -> None:
    real = tmp_path / "real"
    real.mkdir()
    _write(real, {path: _payload(path) for path in _PLAN_PATHS})
    alias = tmp_path / "alias"
    alias.symlink_to(real, target_is_directory=True)
    with pytest.raises(InventoryVerificationError) as caught:
        verify_candidate_inventory(alias, _rows(_PLAN_PATHS))
    assert caught.value.code == "symlink"
