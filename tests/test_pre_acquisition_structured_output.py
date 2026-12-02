"""Pre-acquisition evidence tests. Synthetic cases stay in memory."""

import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.pre_acquisition_structured_output import (
    _FORBIDDEN,
    DIGEST_FIELD,
    SCHEMA_ID,
    SCHEMA_NAME,
    acquisition_eligible,
    build_pre_acquisition_structured_output,
    classify_pre_acquisition,
    load_pre_acquisition_structured_output,
    require_pre_acquisition_structured_output,
    validate_pre_acquisition_structured_output,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

_RECORD = "candidates/authorization/pre-acquisition-structured-output-evidence.json"


def _schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / f"{SCHEMA_NAME}.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def test_supported() -> None:
    outcome = classify_pre_acquisition(True, False, False, False)
    assert outcome == "supported-in-principle"
    assert acquisition_eligible(outcome, True, False) is True
    assert acquisition_eligible(outcome, False, False) is False
    assert acquisition_eligible(outcome, False, True) is False
    assert acquisition_eligible(outcome, True, True) is True


def test_empirical_screen_required() -> None:
    outcome = classify_pre_acquisition(False, True, False, False)
    document = build_pre_acquisition_structured_output()
    assert outcome == "requires-empirical-screening"
    assert document["absenceStatus"] == outcome
    assert document["absenceIsPass"] is False
    assert acquisition_eligible(outcome, True, False) is True
    assert acquisition_eligible(outcome, False, False) is False
    assert acquisition_eligible(outcome, False, True) is False


def test_unsupported() -> None:
    assert classify_pre_acquisition(False, False, True, False) == "unsupported"
    assert classify_pre_acquisition(True, True, True, False) == "unsupported"
    assert acquisition_eligible("unsupported", True, False) is False
    assert acquisition_eligible("unsupported", False, True) is False


def test_conflicting() -> None:
    assert classify_pre_acquisition(True, True, True, True) == "blocked-by-conflicting-authority"
    assert classify_pre_acquisition(False, False, False, True) == "blocked-by-conflicting-authority"
    assert acquisition_eligible("blocked-by-conflicting-authority", True, True) is False
    assert acquisition_eligible("blocked-by-conflicting-authority", False, False) is False
    assert acquisition_eligible("not-an-outcome", True, True) is False
    document = build_pre_acquisition_structured_output()
    assert document["conflictingAuthorityBlocksAcquisition"] is True


def test_missing() -> None:
    outcome = classify_pre_acquisition(False, False, False, False)
    document = build_pre_acquisition_structured_output()
    assert outcome == "requires-empirical-screening"
    assert document["absenceIsPass"] is False
    assert outcome != "pass"
    assert acquisition_eligible(outcome, False, False) is False
    assert acquisition_eligible(outcome, True, False) is True


def test_exception_not_committed() -> None:
    document = build_pre_acquisition_structured_output()
    assert document["exceptionCommitted"] is False
    assert document["exceptionAuthority"] == "principal-architect-review-before-acquisition"
    assert document["unsupportedAcquisitionEligible"] is False
    assert acquisition_eligible("unsupported", True, False) is False
    assert acquisition_eligible("unsupported", False, False) is False
    changed = dict(document)
    changed["exceptionCommitted"] = True
    with pytest.raises(MeasurementError) as caught:
        require_pre_acquisition_structured_output(changed)
    assert caught.value.code == "contradictory-authority"


def test_exception_committed_allows_unsupported_only_with_other_criteria() -> None:
    assert acquisition_eligible("unsupported", True, True) is True
    assert acquisition_eligible("unsupported", False, True) is False
    assert acquisition_eligible("unsupported", True, False) is False
    assert acquisition_eligible("supported-in-principle", False, True) is False
    assert acquisition_eligible("requires-empirical-screening", False, True) is False
    assert acquisition_eligible("blocked-by-conflicting-authority", True, True) is False


def test_official_evidence_is_not_empirical_pass() -> None:
    document = build_pre_acquisition_structured_output()
    supported = classify_pre_acquisition(True, False, False, False)
    absent = classify_pre_acquisition(False, True, False, False)
    assert document["officialEvidenceEstablishesObservedSchemaCompatibility"] is False
    assert document["officialEvidenceDistinctFromEmpiricalEvidence"] is True
    assert document["absenceIsPass"] is False
    assert supported == "supported-in-principle"
    assert absent == "requires-empirical-screening"
    assert supported != "pass"
    assert absent != "pass"
    assert acquisition_eligible(supported, True, False) is True
    assert document["passThreshold"] == "six-of-six"
    assert document["screenRunCount"] == 6
    assert document["oneFailureDisqualifying"] is True


def test_no_candidate_naming() -> None:
    document = build_pre_acquisition_structured_output()
    text = json.dumps(document)
    schema = _schema()
    assert document["classifiedCandidate"] is False
    assert "candidateModelId" not in document
    assert "candidateModelId" not in schema["properties"]
    assert all("model" not in key.lower() for key in document)
    assert "/" not in text
    record = (repo_root() / _RECORD).read_text(encoding="utf-8")
    assert "/" not in record
    assert "candidateModelId" not in record


def test_no_operational_plan() -> None:
    document = load_pre_acquisition_structured_output()
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["installationAuthorized"] is False
    text = (repo_root() / _RECORD).read_text(encoding="utf-8")
    for marker in _FORBIDDEN:
        assert marker not in text
    marked = dict(document)
    marked[DIGEST_FIELD] = "https://" + ("a" * 56)
    with pytest.raises(MeasurementError) as caught:
        require_pre_acquisition_structured_output(marked)
    assert caught.value.code == "contradictory-authority"


def test_record_matches_builder(tmp_path: Path) -> None:
    document = load_pre_acquisition_structured_output()
    assert document == build_pre_acquisition_structured_output()
    schema = _schema()
    assert schema["$id"] == SCHEMA_ID
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"]) == set(document)
    Draft202012Validator.check_schema(schema)
    assert not any(Draft202012Validator(schema).iter_errors(document))
    validate_pre_acquisition_structured_output(document)
    for name, definition in schema["properties"].items():
        if "const" in definition:
            assert document[name] == definition["const"]
    payload = {key: value for key, value in document.items() if key != DIGEST_FIELD}
    assert document[DIGEST_FIELD] == sha256_text(canonical_dumps(payload))
    text = (repo_root() / _RECORD).read_text(encoding="utf-8")
    assert text == json.dumps(document, indent=2) + "\n"
    assert text.endswith("\n")
    assert not text.endswith("\n\n")
    extra = dict(document)
    extra["extra"] = False
    with pytest.raises(SchemaValidationError):
        validate_pre_acquisition_structured_output(extra)
    destination = tmp_path / "candidates" / "authorization"
    destination.mkdir(parents=True)
    drifted = dict(document)
    drifted["sessionId"] = "intelligence-track-11"
    (destination / "pre-acquisition-structured-output-evidence.json").write_text(
        json.dumps(drifted, indent=2) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(MeasurementError) as caught:
        load_pre_acquisition_structured_output(tmp_path)
    assert caught.value.code == "record-drift"
    (destination / "pre-acquisition-structured-output-evidence.json").write_text(
        "[]",
        encoding="utf-8",
    )
    with pytest.raises(MeasurementError) as caught:
        load_pre_acquisition_structured_output(tmp_path)
    assert caught.value.code == "record-drift"
