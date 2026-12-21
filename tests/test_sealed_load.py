"""Sealed-load cache returns copies and still validates the committed record."""

from __future__ import annotations

from patchpilot_intelligence_evals.live_acquisition_readiness import load_record
from patchpilot_intelligence_evals.track12n_implementation_review import (
    load_track12n_implementation_review,
)


def test_cached_review_load_returns_an_isolated_copy() -> None:
    first = load_track12n_implementation_review()
    first["attemptConsumed"] = False
    second = load_track12n_implementation_review()
    assert second["attemptConsumed"] is True
    assert second is not first


def test_cached_readiness_load_returns_an_isolated_copy() -> None:
    first = load_record()
    first["liveExecutionAuthorized"] = True
    second = load_record()
    assert second["liveExecutionAuthorized"] is False
    assert second is not first
