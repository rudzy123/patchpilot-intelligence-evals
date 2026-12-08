"""Track 12I path-decision tests. Validators do not transfer a payload or call Run."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO
from typing import Any

import pytest

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.runtime_path_decision import (
    DECISION,
    MAXIMUM_RELEASES,
    PRESERVED_RUNTIME,
    REPLACEMENT_RUNTIME,
    VALIDATION,
    VERDICT,
    DecisionError,
    choose_path,
    classify_compatibility,
    clear_checks,
    decision_document,
    decision_schema,
    landscape_document,
    landscape_schema,
    load_decision,
    load_landscape,
    mandatory_failure_codes,
    require_one_replacement,
    score_path,
)
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_BYTES,
    ARCHIVE_NAME,
    ARCHIVE_SHA256,
)
from patchpilot_intelligence_evals.schemas import load_schema

_PATH_A = "wait-for-exact-runtime-restoration"
_PATH_B = "qualify-new-runtime-for-smollm3"
_PATH_C = "reopen-candidate-discovery"


def _tied(decision: str, total: int, availability: int, compatibility: int) -> dict[str, Any]:
    return {
        "criterionScores": {
            "compatibility-confidence": compatibility,
            "official-artifact-availability": availability,
        },
        "decision": decision,
        "eligible": True,
        "pathScore": total,
    }


def test_restored_pin_matches_the_sealed_archive() -> None:
    document = load_landscape()
    pin = document["releases"][0]
    asset = pin["asset"]
    assert document["releasesAnalyzed"] == 3
    assert document["releasesAnalyzed"] <= MAXIMUM_RELEASES
    assert pin["tag"] == PRESERVED_RUNTIME
    assert pin["tagCommitSha"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert pin["tagObjectType"] == "commit"
    assert pin["releaseByTagHttpStatus"] == 200
    assert asset["name"] == ARCHIVE_NAME
    assert asset["size"] == ARCHIVE_BYTES
    assert asset["digest"] == f"sha256:{ARCHIVE_SHA256}"
    assert asset["officialDigestStatus"] == "matches-sealed-archive"
    assert asset["state"] == "uploaded"
    assert pin["draft"] is False
    assert pin["prerelease"] is False
    assert {item["name"] for item in pin["unselectedGpuAssets"]} == {
        "onnxruntime-linux-x64-gpu_cuda12-1.31.1.tgz",
        "onnxruntime-linux-x64-gpu_cuda13-1.31.1.tgz",
    }


def test_newer_runtime_is_not_treated_as_load_compatible() -> None:
    observed = classify_compatibility(
        newer_than_pin=True,
        predecessor=False,
        load_observed=False,
        graph_specific=False,
    )
    assert observed == "newer-policy-only-load-unobserved"
    landscape = load_landscape()
    replacement = landscape["releases"][1]
    assert replacement["tag"] == REPLACEMENT_RUNTIME
    assert replacement["compatibility"]["classification"] == observed
    assert replacement["compatibility"]["loadProof"] == "unobserved"
    assert replacement["compatibility"]["backwardPolicy"] == "stated-antecedent-unmet"
    assert replacement["asset"]["officialDigestStatus"] == "official-digest-present"
    assert all(
        item["compatibility"]["classification"] != "load-verified" for item in landscape["releases"]
    )
    with pytest.raises(DecisionError, match="load-without-graph"):
        classify_compatibility(
            newer_than_pin=True,
            predecessor=False,
            load_observed=True,
            graph_specific=False,
        )


def test_compatibility_layers_stay_distinct() -> None:
    evidence = load_landscape()["candidateEvidence"]
    assert evidence["opsetStatus"] == "unresolved"
    assert evidence["quantizationOperatorStatus"] == "unresolved"
    assert evidence["externalDataPathStatus"] == "unresolved"
    assert evidence["runtimeClass"] == "plausible-requires-load-proof"
    assert evidence["graphLoaded"] is False
    pin = load_landscape()["releases"][0]["compatibility"]
    assert pin["opsetIr"] == "table-omits-release-floor-opset-7"
    assert pin["graphSpecific"] == "unresolved-opset-and-operators"
    assert pin["cpuProvider"] == "default-cpu-named-composition-unobserved"
    assert pin["loadProof"] == "unobserved"
    predecessor = classify_compatibility(
        newer_than_pin=False,
        predecessor=True,
        load_observed=False,
        graph_specific=False,
    )
    assert predecessor == "predecessor-not-selected"


def test_mandatory_failure_overrides_scoring() -> None:
    checks = clear_checks()
    checks["skipsGraphInspectionOrNoRun"] = True
    scored = score_path(_PATH_A, _path_enums_for_test(), checks)
    assert scored["eligible"] is False
    assert scored["pathScore"] is None
    assert scored["mandatoryFailures"] == ["skipped-graph-inspection-or-no-run-qualification"]
    assert choose_path([scored]) == "blocked-by-insufficient-evidence"
    mirror = clear_checks()
    mirror["usesUnofficialMirror"] = True
    assert mandatory_failure_codes(mirror) == ["unofficial-mirror"]


def test_tie_breaks_are_deterministic() -> None:
    higher_availability = choose_path(
        [
            _tied(_PATH_A, 10, 4, 9),
            _tied(_PATH_B, 10, 6, 1),
        ]
    )
    assert higher_availability == _PATH_B
    higher_compatibility = choose_path(
        [
            _tied(_PATH_C, 10, 5, 2),
            _tied(_PATH_B, 10, 5, 4),
        ]
    )
    assert higher_compatibility == _PATH_B
    earlier_path = choose_path(
        [
            _tied(_PATH_C, 10, 5, 4),
            _tied(_PATH_A, 10, 5, 4),
        ]
    )
    assert earlier_path == _PATH_A
    first = score_path(_PATH_B, _replacement_enums(), clear_checks())
    second = score_path(_PATH_B, _replacement_enums(), clear_checks())
    assert first == second
    assert first["pathScore"] == 54


def test_one_replacement_runtime_is_the_maximum() -> None:
    assert require_one_replacement((REPLACEMENT_RUNTIME,)) == REPLACEMENT_RUNTIME
    with pytest.raises(DecisionError, match="runtime-count"):
        require_one_replacement((REPLACEMENT_RUNTIME, "v1.31.0"))
    with pytest.raises(DecisionError, match="runtime-count"):
        require_one_replacement(())
    decision = load_decision()
    assert decision["replacementRuntimes"] == [REPLACEMENT_RUNTIME]
    assert decision["selectedRuntime"] == "not-selected"
    assert decision["decision"] == DECISION
    assert decision["verdict"] == VERDICT


def test_sealed_records_keep_frozen_authority() -> None:
    decision = load_decision()
    landscape = load_landscape()
    assert decision == decision_document()
    assert landscape == landscape_document()
    assert load_schema("runtime-landscape") == landscape_schema()
    assert load_schema("runtime-path-decision") == decision_schema()
    for document in (decision, landscape):
        assert document["operatorApproval"] == "not-issued"
        assert document["attemptId"] == "not-issued"
        assert document["payloadTransferAuthorized"] is False
        assert document["acquisitionAuthorized"] is False
        assert document["candidateExecuted"] is False
        assert document["empiricalScreenPassed"] is False
        assert document["weightedScore"] is None
        assert document["selectionOutcome"] == "no-selection"
        assert document["comparisonWinner"] is None
        assert document["productionReady"] is False
        assert document["payloadBytesAccepted"] == 0
        assert document["boundedRangeRequestPerformed"] is False
        assert document["graphLoaded"] is False
        assert document["runInvoked"] is False
        assert document["historicalRecordsModified"] is False
    assert decision["runtimeQualificationAuthorized"] is False
    assert decision["restorationObserved"] is True
    assert decision["furtherWaitingRequired"] is False
    assert decision["comparison"]["totals"][_PATH_A] == 85
    assert decision["comparison"]["totals"][_PATH_B] == 54
    assert decision["comparison"]["totals"][_PATH_C] == 16
    assert decision["baseline"]["verdict"] == "RUNTIME ASSET OFFICIALLY UNAVAILABLE"
    assert decision["baseline"]["runtimeSourceAuthoritySealed"] is False
    assert decision["baseline"]["checkpointReusable"] is False


def test_validators_do_not_grant_authority() -> None:
    assert VALIDATION == (
        "runtime-landscape-validation",
        "runtime-path-decision-validation",
    )
    for command in VALIDATION:
        buffer = StringIO()
        with redirect_stdout(buffer):
            code = main([command])
        assert code == 0
        summary = json.loads(buffer.getvalue())
        assert summary["status"] == "ok"
        assert summary.get("productionReady", False) is False
        assert summary.get("acquisitionAuthorized", False) is False


def _path_enums_for_test() -> dict[str, str]:
    return {
        "compatibility-confidence": "same-pin-plausible-load-unobserved",
        "official-artifact-availability": "exact-digest-match-uploaded",
        "qualification-cost": "reseal-existing-contract",
        "reuse-of-smollm3-evidence": "candidate-and-runtime-contract",
        "security-boundary-stability": "same-archive-digest",
        "time-to-six-run-schema-evidence": "restored-exact-contract",
    }


def _replacement_enums() -> dict[str, str]:
    return {
        "compatibility-confidence": "newer-policy-only-load-unobserved",
        "official-artifact-availability": "official-digest-present-uploaded",
        "qualification-cost": "new-runtime-qualification",
        "reuse-of-smollm3-evidence": "candidate-without-runtime-contract",
        "security-boundary-stability": "new-runtime-boundary",
        "time-to-six-run-schema-evidence": "qualify-different-official-runtime",
    }
