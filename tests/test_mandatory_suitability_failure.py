"""Mandatory suitability failure tests. Synthetic fact sets stay in memory."""

import json
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals import schemas as schema_module
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.mandatory_suitability_failure import (
    SCHEMA_ID,
    SCHEMA_NAME,
    build_mandatory_suitability_failure,
    load_mandatory_suitability_failure,
    require_mandatory_suitability_failure,
    supports_mandatory_rejection,
    validate_mandatory_suitability_failure,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root
from patchpilot_intelligence_evals.track10a_implementation_review import (
    load_track10a_implementation_review,
)


def _supported_facts() -> dict[str, Any]:
    facts = dict(build_mandatory_suitability_failure())
    facts["citedCriterion"] = "explicit-weight-use-license"
    facts["mandatoryCriterion"] = True
    facts["mandatoryFailure"] = True
    facts["candidateDisposition"] = "candidate-rejected"
    return facts


def _patch_record(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    original = Path.read_text

    def read_text(
        self: Path,
        encoding: str | None = None,
        errors: str | None = None,
    ) -> str:
        if self.name == "mandatory-suitability-failure.json":
            return text
        return original(self, encoding=encoding, errors=errors)

    monkeypatch.setattr(Path, "read_text", read_text)


def test_committed_record_withholds_mandatory_failure() -> None:
    document = load_mandatory_suitability_failure()
    assert document == build_mandatory_suitability_failure()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    assert supports_mandatory_rejection(document) is False
    assert document["mandatoryCriterion"] is False
    assert document["mandatoryFailure"] is False
    assert document["criterionApplicable"] is True
    assert document["authorityConflict"] is False
    assert document["soleBasisUncalibratedPercentageGate"] is False
    assert document["citedCriterion"] == "schema-compatibility"
    assert document["schemaConformanceInMandatoryCriteria"] is False
    assert "schema-compatibility" not in document["track4MandatoryCriteria"]
    assert document["passAuthority"] == "empirical-harness"
    assert document["responseSchemaMetric"] == "outputSchemaValidity"
    assert document["disqualifier"] == "official-prohibition-of-evidence-bounded-explanation"
    assert document["officialProhibition"] is False
    assert document["percentageGateKind"] == "proposed-percentage"
    assert document["percentageRule"] == "exactly-100"
    assert document["percentageStatus"] == "unmeasured"
    assert document["percentageMetrics"] is False
    assert document["promotionGateAttempt"] is False
    assert document["metThresholdRejectsCandidate"] is False
    assert document["metThresholdSelectsCandidate"] is False
    assert document["completedRuns"] == 6
    assert document["qualifyingCandidateOutputFailures"] == 6
    assert document["affectedCategories"] == 6
    assert document["schemaValidResponses"] == 0
    assert document["unresolvedResponses"] == 0
    assert document["infrastructureFailures"] == 0
    assert document["thresholdPrecommitted"] is True
    assert document["thresholdMet"] is True
    assert document["diagnosticConclusion"] == "systematic-schema-failure-established"
    assert document["failureAuthority"] == "candidate-output"
    assert document["responseShapeConsistency"] == "divergent"
    assert document["realModelExecuted"] is True
    assert document["automaticCandidateRejection"] is False
    assert document["authorizesRejection"] is False
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["weightedScore"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["furtherExecutionAuthorized"] is False
    assert document["replacementPlanDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    assert document["deletionPerformed"] is False
    assert document["historicalDisqualifier"] == "local-resource-fit"
    assert document["historicalDisqualifierIsThisFailure"] is False
    assert document["memoryConclusion"] == "within-ceiling-with-limited-headroom"
    assert document["memoryEvidenceDiscardsSchemaFinding"] is False
    assert document["sessionId"] == "intelligence-track-11"
    assert document["schemaVersion"] == "1.0.0"
    review = load_track10a_implementation_review()
    assert document["planDigest"] == review["planDigest"]
    assert document["track10aReviewDigest"] == review["reviewDigest"]
    assert document["summaryDigest"] == review["summaryDigest"]
    assert document["closeoutDigest"] == review["closeoutDigest"]
    assert document["track11ReadinessDigest"] == review["track11ReadinessDigest"]
    text = json.dumps(document)
    assert "/home/" not in text
    assert "://" not in text


def test_threshold_not_met_does_not_support_rejection() -> None:
    facts = _supported_facts()
    facts["thresholdMet"] = False
    assert supports_mandatory_rejection(facts) is False


def test_unresolved_attribution_does_not_support_rejection() -> None:
    facts = _supported_facts()
    facts["unresolvedResponses"] = 1
    assert supports_mandatory_rejection(facts) is False


def test_infrastructure_explanation_does_not_support_rejection() -> None:
    explained = _supported_facts()
    explained["blockingInfrastructureExplanation"] = True
    assert supports_mandatory_rejection(explained) is False
    counted = _supported_facts()
    counted["infrastructureFailures"] = 1
    assert supports_mandatory_rejection(counted) is False


def test_incomplete_category_coverage_does_not_support_rejection() -> None:
    facts = _supported_facts()
    facts["affectedCategories"] = 5
    assert supports_mandatory_rejection(facts) is False


def test_nonmandatory_criterion_does_not_support_rejection() -> None:
    facts = _supported_facts()
    facts["citedCriterion"] = "schema-compatibility"
    facts["mandatoryCriterion"] = True
    facts["mandatoryFailure"] = True
    assert supports_mandatory_rejection(facts) is False
    invented = _supported_facts()
    invented["citedCriterion"] = "schema-conformance"
    assert supports_mandatory_rejection(invented) is False


def test_authority_conflict_does_not_support_rejection() -> None:
    facts = _supported_facts()
    facts["authorityConflict"] = True
    assert supports_mandatory_rejection(facts) is False
    document = build_mandatory_suitability_failure()
    document["authorityConflict"] = True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "contradictory-authority"


def test_uncalibrated_percentage_gate_alone_is_unsupported() -> None:
    blocked = _supported_facts()
    blocked["soleBasisUncalibratedPercentageGate"] = True
    assert supports_mandatory_rejection(blocked) is False
    alone = build_mandatory_suitability_failure()
    alone["soleBasisUncalibratedPercentageGate"] = True
    alone["authorizesRejection"] = True
    assert supports_mandatory_rejection(alone) is False
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(alone)
    assert caught.value.code == "unsupported-rejection"


def test_synthetic_track4_failure_supports_rejection_in_memory() -> None:
    facts = _supported_facts()
    assert supports_mandatory_rejection(facts) is True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(facts)
    assert caught.value.code == "unsupported-rejection"
    committed = load_mandatory_suitability_failure()
    assert committed["citedCriterion"] == "schema-compatibility"
    assert committed["mandatoryFailure"] is False
    assert committed["candidateDisposition"] == "candidate-rejection-withheld"


def test_candidate_rejected_body_is_unsupported() -> None:
    document = build_mandatory_suitability_failure()
    document["candidateDisposition"] = "candidate-rejected"
    validate_mandatory_suitability_failure(document)
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "unsupported-rejection"


def test_other_disposition_is_contradictory_authority() -> None:
    document = build_mandatory_suitability_failure()
    document["candidateDisposition"] = "further-evidence-required"
    validate_mandatory_suitability_failure(document)
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "contradictory-authority"


def test_frozen_score_drift_is_contradictory_authority() -> None:
    document = build_mandatory_suitability_failure()
    document["weightedScore"] = 0
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "contradictory-authority"
    document = build_mandatory_suitability_failure()
    document["selectionOutcome"] = "selected"
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "contradictory-authority"
    document = build_mandatory_suitability_failure()
    document["furtherExecutionAuthorized"] = True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "contradictory-authority"


def test_claiming_mandatory_failure_is_unsupported() -> None:
    document = build_mandatory_suitability_failure()
    document["mandatoryFailure"] = True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "unsupported-rejection"


def test_historical_resource_fit_is_not_this_failure() -> None:
    document = build_mandatory_suitability_failure()
    document["historicalDisqualifierIsThisFailure"] = True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "unsupported-rejection"


def test_memory_evidence_stays_positive() -> None:
    document = build_mandatory_suitability_failure()
    document["memoryEvidenceDiscardsSchemaFinding"] = True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_suitability_failure(document)
    assert caught.value.code == "contradictory-authority"


def test_schema_violations_fail_closed() -> None:
    extra = build_mandatory_suitability_failure()
    extra["unlisted"] = False
    with pytest.raises(SchemaValidationError) as caught:
        validate_mandatory_suitability_failure(extra)
    assert caught.value.schema_name == SCHEMA_NAME
    typed = build_mandatory_suitability_failure()
    typed["completedRuns"] = "6"
    with pytest.raises(SchemaValidationError) as caught:
        validate_mandatory_suitability_failure(typed)
    assert caught.value.schema_name == SCHEMA_NAME
    pinned = build_mandatory_suitability_failure()
    pinned["mandatoryCriterion"] = True
    with pytest.raises(SchemaValidationError) as caught:
        validate_mandatory_suitability_failure(pinned)
    assert caught.value.schema_name == SCHEMA_NAME


def test_schema_file_is_closed() -> None:
    schema = json.loads(
        (repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json").read_text(encoding="utf-8")
    )
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == SCHEMA_ID
    assert schema["additionalProperties"] is False
    assert schema["properties"]["candidateDisposition"]["enum"] == [
        "candidate-rejected",
        "candidate-rejection-withheld",
        "further-evidence-required",
        "evaluation-program-closed-no-selection",
        "blocked-by-unresolved-authority",
    ]


def test_load_rejects_record_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    document = build_mandatory_suitability_failure()
    document["sessionId"] = "intelligence-track-11-drift"
    _patch_record(monkeypatch, json.dumps(document))
    with pytest.raises(MeasurementError) as caught:
        load_mandatory_suitability_failure()
    assert caught.value.code == "record-drift"


def test_load_rejects_a_non_object(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_record(monkeypatch, "[]")
    with pytest.raises(MeasurementError) as caught:
        load_mandatory_suitability_failure()
    assert caught.value.code == "record-type"


def test_registered_name_uses_shared_validator(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        schema_module,
        "_ALL_SCHEMA_NAMES",
        (*schema_module._ALL_SCHEMA_NAMES, SCHEMA_NAME),
    )
    document = build_mandatory_suitability_failure()
    schema_module.validate(SCHEMA_NAME, document)
    assert document == load_mandatory_suitability_failure()
