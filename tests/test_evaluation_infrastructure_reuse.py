"""Evaluation-infrastructure reuse inventory."""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.evaluation_infrastructure_reuse import (
    CLASSIFICATIONS,
    EXPECTED_COMPONENT_IDS,
    SCHEMA_NAME,
    _validate_document,
    build_evaluation_infrastructure_reuse,
    load_evaluation_infrastructure_reuse,
    require_evaluation_infrastructure_reuse,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import (
    SchemaValidationError,
    repo_root,
    schema_path,
    validate,
)

_EIGHTEEN = (
    "artifact-budget-model",
    "atomic-no-replace-promotion",
    "candidate-discovery-records-and-schemas",
    "cgroup-telemetry",
    "dependency-closure",
    "deterministic-case-selection",
    "digest-verification",
    "external-cache-state-machine",
    "extraction-and-parsing-diagnostics",
    "failure-attribution",
    "hardened-execution",
    "immutable-result-storage",
    "monotonic-post-exit-sampling",
    "protected-ci",
    "raw-output-retention",
    "repository-contracts",
    "runtime-staging",
    "verification-seals",
)
_ENUM = (
    "candidate-specific-evidence-only",
    "obsolete",
    "reusable-after-defect-correction",
    "reusable-unchanged",
    "reusable-with-candidate-specific-reset",
)
_REUSABLE = (
    "reusable-after-defect-correction",
    "reusable-unchanged",
    "reusable-with-candidate-specific-reset",
)
_PROHIBITED_KINDS = ("attempt-id", "consumed-plan-digest", "track10a-run-id")
_EXPECTED = {
    "artifact-budget-model": "reusable-with-candidate-specific-reset",
    "atomic-no-replace-promotion": "reusable-unchanged",
    "calibration-outcome": "candidate-specific-evidence-only",
    "candidate-approvals": "candidate-specific-evidence-only",
    "candidate-discovery-records-and-schemas": "reusable-with-candidate-specific-reset",
    "candidate-plans": "candidate-specific-evidence-only",
    "cgroup-telemetry": "reusable-unchanged",
    "comparison-outcome": "candidate-specific-evidence-only",
    "context-memory-conclusion": "reusable-after-defect-correction",
    "dependency-closure": "reusable-after-defect-correction",
    "deterministic-case-selection": "reusable-unchanged",
    "digest-verification": "reusable-unchanged",
    "external-cache-state-machine": "reusable-with-candidate-specific-reset",
    "extraction-and-parsing-diagnostics": "reusable-unchanged",
    "failure-attribution": "reusable-unchanged",
    "hardened-execution": "reusable-unchanged",
    "immutable-result-storage": "reusable-with-candidate-specific-reset",
    "measured-peaks": "candidate-specific-evidence-only",
    "monotonic-post-exit-sampling": "reusable-after-defect-correction",
    "onnx-adapter-contract": "reusable-with-candidate-specific-reset",
    "pre-correction-dependency-mount": "obsolete",
    "pre-correction-memory-conclusion": "obsolete",
    "pre-correction-post-exit-downgrade": "obsolete",
    "protected-ci": "reusable-unchanged",
    "raw-output-retention": "reusable-with-candidate-specific-reset",
    "repository-contracts": "reusable-unchanged",
    "runtime-staging": "reusable-unchanged",
    "template-compatibility": "reusable-with-candidate-specific-reset",
    "track5-copy-promotion": "obsolete",
    "verification-seals": "reusable-with-candidate-specific-reset",
}


def _document() -> dict[str, Any]:
    return load_evaluation_infrastructure_reuse()


def _by_id(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["componentId"]): row for row in document["components"]}


def test_eighteen_component_ids_are_present_once() -> None:
    assert _EIGHTEEN == EXPECTED_COMPONENT_IDS
    document = _document()
    assert document == build_evaluation_infrastructure_reuse()
    ids = [str(row["componentId"]) for row in document["components"]]
    assert len(ids) == len(set(ids)) == len(_EXPECTED)
    for component_id in _EIGHTEEN:
        assert ids.count(component_id) == 1
    assert _by_id(document).keys() == _EXPECTED.keys()
    for component_id, classification in _EXPECTED.items():
        assert _by_id(document)[component_id]["classification"] == classification


def test_every_classification_is_in_the_closed_enum() -> None:
    assert CLASSIFICATIONS == _ENUM
    document = _document()
    for row in document["components"]:
        assert row["classification"] in _ENUM
    mutated = copy.deepcopy(document)
    mutated["components"][0]["classification"] = "reusable-later"
    with pytest.raises(SchemaValidationError) as caught:
        _validate_document(mutated)
    assert caught.value.schema_name == SCHEMA_NAME


def test_prohibited_constants_fail_when_marked_reusable() -> None:
    document = _document()
    seen: set[str] = set()
    for row in document["prohibitedCarryover"]:
        if row["kind"] not in _PROHIBITED_KINDS:
            continue
        seen.add(str(row["kind"]))
        for classification in _REUSABLE:
            mutated = copy.deepcopy(document)
            for item in mutated["prohibitedCarryover"]:
                if item["kind"] == row["kind"] and item["value"] == row["value"]:
                    item["classification"] = classification
            with pytest.raises(MeasurementError) as caught:
                require_evaluation_infrastructure_reuse(mutated)
            assert caught.value.code == "prohibited-carryover"
            with pytest.raises(SchemaValidationError):
                _validate_document(mutated)
    assert seen == set(_PROHIBITED_KINDS)


def test_second_candidate_id_fails_the_candidate_const() -> None:
    mutated = copy.deepcopy(_document())
    mutated["candidateModelId"] = "Example/Second-Candidate"
    with pytest.raises(SchemaValidationError) as caught:
        require_evaluation_infrastructure_reuse(mutated)
    assert caught.value.schema_name == SCHEMA_NAME


def test_copy_promotion_and_pre_correction_are_not_reusable_unchanged() -> None:
    rows = _by_id(_document())
    assert rows["track5-copy-promotion"]["classification"] == "obsolete"
    pre = [row for row in rows.values() if str(row["componentId"]).startswith("pre-correction-")]
    assert {str(row["componentId"]) for row in pre} == {
        "pre-correction-dependency-mount",
        "pre-correction-memory-conclusion",
        "pre-correction-post-exit-downgrade",
    }
    for row in pre:
        assert row["classification"] == "obsolete"
        assert row["classification"] != "reusable-unchanged"
    for row in rows.values():
        if row["preCorrectionDisposition"] is not None:
            assert row["classification"] != "reusable-unchanged"
    closure = rows["dependency-closure"]
    assert closure["classification"] == "reusable-after-defect-correction"
    assert closure["correctedFormCommitted"] is True
    assert closure["newCodeFixRequired"] is False
    for component_id in (
        "track5-copy-promotion",
        "pre-correction-dependency-mount",
        "pre-correction-memory-conclusion",
        "pre-correction-post-exit-downgrade",
    ):
        mutated = copy.deepcopy(_document())
        for row in mutated["components"]:
            if row["componentId"] == component_id:
                row["classification"] = "reusable-unchanged"
        with pytest.raises(MeasurementError) as caught:
            require_evaluation_infrastructure_reuse(mutated)
        assert caught.value.code == "component-inventory"


def test_inventory_issues_no_plan_approval_or_result_root() -> None:
    document = _document()
    assert document["containsExecutionInstructions"] is False
    assert document["futurePlanDigest"] == "not-issued"
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["inventoryCreatesPlanDigest"] is False
    assert document["inventoryCreatesOperatorApproval"] is False
    assert document["inventoryCreatesResultRoot"] is False
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["weightedScore"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["furtherExecutionAuthorized"] is False
    assert document["installationAuthorized"] is False
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["sessionId"] == "intelligence-track-11"
    for row in document["resetRequirements"]:
        assert row["scope"] == "in-principle"
    mutated = copy.deepcopy(document)
    mutated["futurePlanDigest"] = "issued"
    with pytest.raises(MeasurementError) as caught:
        require_evaluation_infrastructure_reuse(mutated)
    assert caught.value.code == "plan-issued"
    mutated = copy.deepcopy(document)
    mutated["operatorApproval"] = "approved"
    with pytest.raises(MeasurementError) as caught:
        require_evaluation_infrastructure_reuse(mutated)
    assert caught.value.code == "approval-issued"
    mutated = copy.deepcopy(document)
    mutated["resultRootState"] = "created"
    with pytest.raises(MeasurementError) as caught:
        require_evaluation_infrastructure_reuse(mutated)
    assert caught.value.code == "result-root-created"
    mutated = copy.deepcopy(document)
    mutated["containsExecutionInstructions"] = True
    with pytest.raises(MeasurementError) as caught:
        require_evaluation_infrastructure_reuse(mutated)
    assert caught.value.code == "execution-instructions"


def test_sealed_document_has_no_absolute_path() -> None:
    document = _document()
    text = json.dumps(document)
    assert "/var" not in text
    assert "/home" not in text
    assert "/Users" not in text
    assert '"/' not in text
    schema_text = (repo_root() / "schemas/evaluation-infrastructure-reuse.schema.json").read_text(
        encoding="utf-8"
    )
    assert "/var" not in schema_text
    assert "/home" not in schema_text
    assert "/Users" not in schema_text
    schema = json.loads(schema_text)
    assert schema["additionalProperties"] is False
    assert (
        schema["$id"]
        == "urn:patchpilot-intelligence-evals:schema:evaluation-infrastructure-reuse:v1"
    )
    assert schema["properties"]["schemaVersion"]["const"] == "1.0.0"
    assert schema["properties"]["weightedScore"]["const"] is None
    assert schema["properties"]["qualifyingCandidate"]["const"] is False
    assert schema["properties"]["qualifyingCandidateCount"]["const"] == 0


def test_identity_digest_matches_digest_document() -> None:
    document = _document()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))


def test_registered_schema_validates_the_sealed_inventory() -> None:
    assert schema_path(SCHEMA_NAME).name == f"{SCHEMA_NAME}.schema.json"
    document = _document()
    _validate_document(document)
    validate(SCHEMA_NAME, document)


def test_load_raises_record_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    def drifted() -> dict[str, Any]:
        return {"drift": True}

    monkeypatch.setattr(
        "patchpilot_intelligence_evals.evaluation_infrastructure_reuse."
        "build_evaluation_infrastructure_reuse",
        drifted,
    )
    with pytest.raises(MeasurementError) as caught:
        load_evaluation_infrastructure_reuse()
    assert caught.value.code == "record-drift"
