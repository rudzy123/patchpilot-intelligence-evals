"""Readiness tests. They do not create a plan, a digest, or an approval."""

from __future__ import annotations

from patchpilot_intelligence_evals.acquisition_planning_readiness import (
    build_acquisition_planning_readiness,
    current_gates,
    decide_readiness,
    load_acquisition_planning_readiness,
)
from patchpilot_intelligence_evals.track12a_review_cli import VALIDATION


def test_readiness_withholds_planning() -> None:
    document = load_acquisition_planning_readiness()
    assert document == build_acquisition_planning_readiness()
    assert document["disposition"] == "further-official-evidence-required"
    assert document["disposition"] == decide_readiness(current_gates())
    assert document["decidingGate"] == "template-conflict-and-unsupported-render"
    assert document["acquisitionPlanCreated"] is False
    assert document["quarantineRootCreated"] is False
    assert document["verifiedRootCreated"] is False
    assert document["cacheRootCreated"] is False
    assert document["resultRootCreated"] is False
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["acquisitionAuthorized"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["pinnedRuntimeVersionVerified"] is False
    assert document["payloadBytesSaved"] == 0
    assert document["graphLoaded"] is False
    assert document["runInvoked"] is False
    assert all("execute" not in name for name in VALIDATION)
    assert "acquisition-planning-readiness-validation" in VALIDATION


def test_decision_function_covers_each_disposition() -> None:
    gates = current_gates()
    assert decide_readiness(gates) == "further-official-evidence-required"
    opened = dict(gates)
    opened["templateBlocksPlanning"] = False
    opened["materialConflict"] = False
    assert decide_readiness(opened) == "controlled-acquisition-planning-authorized-in-principle"
    incompatible = dict(opened)
    incompatible["licenseOutcome"] = "incompatible"
    assert decide_readiness(incompatible) == "candidate-artifact-ineligible"
    runtime = dict(opened)
    runtime["runtimeClass"] = "new-runtime-required"
    assert decide_readiness(runtime) == "new-runtime-review-required"
    blocked = dict(gates)
    blocked["authorityConflict"] = True
    assert decide_readiness(blocked) == "blocked-by-unresolved-authority"
    custom = dict(opened)
    custom["customOperatorRequired"] = True
    assert decide_readiness(custom) == "candidate-artifact-ineligible"
    exceeds = dict(opened)
    exceeds["memoryClass8192"] = "likely-exceeds-ceiling"
    assert decide_readiness(exceeds) == "candidate-artifact-ineligible"
