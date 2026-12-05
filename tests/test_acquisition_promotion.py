"""Promotion tests use a temporary directory and refuse copy fallback."""

from __future__ import annotations

from pathlib import Path

import pytest

from patchpilot_intelligence_evals.acquisition_promotion import (
    PromotionError,
    build_promotion,
    copy_fallback,
    load_promotion,
    promote_no_replace,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.filesystem_identity import IdentityError


def _source(parent: Path) -> Path:
    source = parent / "attempt"
    source.mkdir()
    source.chmod(0o700)
    (source / "note.txt").write_text("synthetic", encoding="utf-8")
    return source


def test_template_has_not_promoted() -> None:
    document = load_promotion()
    assert document == build_promotion()
    assert document["promotionPerformed"] is False
    assert document["promotionPolicy"]["copyFallback"] == "prohibited"
    assert document["promotionPolicy"]["existingDestination"] == "refuse"
    assert main(["acquisition-promotion-validation"]) == 0


def test_rename_refuses_replacement_copy_and_repository_paths(tmp_path: Path) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    source = _source(outside)
    destination = outside / "verified"
    promote_no_replace(source, destination, repository=repository)
    assert destination.is_dir()
    assert not source.exists()
    assert (destination / "note.txt").read_text(encoding="utf-8") == "synthetic"
    again = _source(outside)
    with pytest.raises(PromotionError) as collision:
        promote_no_replace(again, destination, repository=repository)
    assert collision.value.code == "destination-exists"
    inside = repository / "attempt"
    inside.mkdir()
    inside.chmod(0o700)
    with pytest.raises(PromotionError) as contained:
        promote_no_replace(inside, repository / "verified", repository=repository)
    assert contained.value.code == "repository-path"
    with pytest.raises(PromotionError) as copied:
        copy_fallback(source, destination)
    assert copied.value.code == "copy-fallback-prohibited"


def test_cross_device_does_not_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    source = _source(tmp_path)
    destination = tmp_path / "verified"

    def _cross(_source: Path, _destination: Path) -> None:
        raise IdentityError("cross-device")

    monkeypatch.setattr(
        "patchpilot_intelligence_evals.acquisition_promotion.rename_noreplace",
        _cross,
    )
    with pytest.raises(PromotionError) as caught:
        promote_no_replace(source, destination, repository=repository)
    assert caught.value.code == "copy-fallback-prohibited"
    assert source.is_dir()
    assert not destination.exists()
