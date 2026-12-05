"""Digest manifests, mount policy, and attempt-root cleanup confinement."""

from __future__ import annotations

import json
from pathlib import Path

from patchpilot_intelligence_evals.historical_integrity import (
    cleanup_confined,
    evaluate_mounts,
    evidence_matches,
    historical_write_denied,
    manifests_unchanged,
    observe_write_bits,
    require_policy,
)
from patchpilot_intelligence_evals.schemas import repo_root


def test_payload_and_evidence_manifests_detect_change() -> None:
    before = [{"path": "model.onnx", "sha256": "aa", "bytes": 3}]
    after = [{"bytes": 3, "sha256": "aa", "path": "model.onnx"}]
    changed = [{"path": "model.onnx", "sha256": "bb", "bytes": 3}]
    assert manifests_unchanged(before, after) is True
    assert manifests_unchanged(before, changed) is False
    expected = {"seal": "11", "journal": "22"}
    rows = [{"name": "journal", "digest": "22"}, {"name": "seal", "digest": "11"}]
    assert evidence_matches(rows, expected) is True
    assert evidence_matches(rows, {"seal": "ff", "journal": "22"}) is False


def test_mounts_keep_history_unmounted_and_runtime_read_only() -> None:
    historical = [{"class": "historical-candidate", "readOnly": True}]
    assert evaluate_mounts(historical, reuse_runtime=False) == "historical-candidate-mounted"
    writable = [{"class": "retained-runtime", "readOnly": False}]
    assert evaluate_mounts(writable, reuse_runtime=True) == "runtime-not-read-only"
    unused = [{"class": "retained-runtime", "readOnly": True}]
    assert evaluate_mounts(unused, reuse_runtime=False) == "runtime-mounted-without-reuse"
    ready = [{"class": "retained-runtime", "readOnly": True}]
    assert evaluate_mounts(ready, reuse_runtime=True) == "ok"
    assert evaluate_mounts([], reuse_runtime=False) == "ok"
    assert historical_write_denied([{"scope": "historical", "writable": False}]) is True
    assert historical_write_denied([{"scope": "historical", "writable": True}]) is False


def test_cleanup_cannot_leave_the_opened_attempt_directory(tmp_path: Path) -> None:
    root = tmp_path / "attempt"
    nested = root / "nested"
    nested.mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    link = root / "escape"
    link.symlink_to(outside)
    assert cleanup_confined(root, nested) is True
    assert cleanup_confined(root, root / ".." / "outside") is False
    assert cleanup_confined(root, link) is False
    assert cleanup_confined(root, link / "file") is False


def test_write_bits_are_observation_only() -> None:
    observed = observe_write_bits([0o644, 0o755, 0o444])
    assert observed["writableEntries"] == 2
    assert observed["passFailCriterion"] is False
    path = repo_root() / "candidates/authorization/historical-integrity-policy.json"
    assert '"hostWriteBitsArePassFail":false' in path.read_text(encoding="utf-8").replace(" ", "")
    require_policy(json.loads(path.read_text(encoding="utf-8")))
