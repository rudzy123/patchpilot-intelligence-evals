"""Proportionality tests. The template block withholds a proportionate go-ahead."""

from __future__ import annotations

from patchpilot_intelligence_evals.acquisition_proportionality import (
    build_acquisition_proportionality,
    load_acquisition_proportionality,
)


def test_proportionality_stays_withheld() -> None:
    document = load_acquisition_proportionality()
    assert document == build_acquisition_proportionality()
    assert document["proportionalityOutcome"] == "withheld-pending-template-resolution"
    assert document["tokenizerTemplateDeterminism"] == "blocked"
    assert document["graphUncertainty"] == "unresolved"
    assert document["memoryRisk"] == "insufficient-evidence"
    assert document["storageRisk"] == "within-profile"
    assert document["runtimeRisk"] == "load-proof-required"
    assert document["legalClarity"] == "compatible"
    assert document["manifestCompleteness"] == "closed"
    assert document["empiricalScreenValue"] == "required-not-passed"
    assert document["networkDeliveryRisk"] == "bounded-with-regional-residual"
    assert document["retainedPressure"] == "headroom-remains"
    assert document["acquisitionAuthorized"] is False
    assert document["productionReady"] is False
