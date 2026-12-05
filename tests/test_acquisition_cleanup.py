"""Cleanup containment tests. Historical files stay in place."""

from __future__ import annotations

from pathlib import Path

import pytest

from patchpilot_intelligence_evals.acquisition_cleanup import (
    CleanupError,
    build_cleanup,
    cleanup_attempt,
    load_cleanup,
)
from patchpilot_intelligence_evals.cli import main


def _attempt(parent: Path) -> Path:
    attempt = parent / "attempt"
    attempt.mkdir()
    attempt.chmod(0o700)
    return attempt


def test_template_has_not_cleaned() -> None:
    document = load_cleanup()
    assert document == build_cleanup()
    assert document["cleanupPerformed"] is False
    assert document["cleanupPolicy"]["historicalCandidateDeletion"] == "prohibited"
    assert document["cleanupPolicy"]["scope"] == "attempt-root-only"
    assert main(["acquisition-cleanup-validation"]) == 0


def test_cleanup_stays_inside_the_attempt(tmp_path: Path) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    historical = tmp_path / "historical"
    historical.mkdir()
    retained = historical / "kept.txt"
    retained.write_text("retain", encoding="utf-8")
    attempt = _attempt(tmp_path)
    partial = attempt / "partial.txt"
    partial.write_text("incomplete", encoding="utf-8")
    nested = attempt / "nested"
    nested.mkdir()
    (nested / "piece.txt").write_text("piece", encoding="utf-8")
    removed = cleanup_attempt(attempt, repository=repository, preserved=(historical,))
    assert removed == 2
    assert not partial.exists()
    assert not nested.exists()
    assert attempt.is_dir()
    assert retained.read_text(encoding="utf-8") == "retain"


def test_cleanup_refuses_escape_and_history(tmp_path: Path) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    historical = tmp_path / "historical"
    historical.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("safe", encoding="utf-8")
    attempt = _attempt(tmp_path)
    link = attempt / "escape"
    link.symlink_to(outside)
    with pytest.raises(CleanupError) as escaped:
        cleanup_attempt(attempt, repository=repository, preserved=(historical,))
    assert escaped.value.code == "symlink"
    assert outside.read_text(encoding="utf-8") == "safe"
    inside = repository / "attempt"
    inside.mkdir()
    inside.chmod(0o700)
    with pytest.raises(CleanupError) as repo:
        cleanup_attempt(inside, repository=repository, preserved=(historical,))
    assert repo.value.code == "repository-path"
    shared_parent = tmp_path / "shared"
    shared_parent.mkdir()
    shared = _attempt(shared_parent)
    with pytest.raises(CleanupError) as historical_error:
        cleanup_attempt(shared, repository=repository, preserved=(shared,))
    assert historical_error.value.code == "historical-artifact"
