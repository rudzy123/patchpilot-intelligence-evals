"""Mandatory schema screen tests. Synthetic observations stay in memory."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from patchpilot_intelligence_evals.candidate_discovery import LFM_FAMILY_ID, LFM_MODEL_ID
from patchpilot_intelligence_evals.candidate_eligibility import MODEL_IDS
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.diagnostic_case_selection import select_diagnostic_cases
from patchpilot_intelligence_evals.evaluator import CATEGORIES
from patchpilot_intelligence_evals.mandatory_schema_screen import (
    BLOCKED_INFRASTRUCTURE,
    BLOCKED_SECURITY,
    MANDATORY_FAILURE,
    NOT_EXECUTED,
    PASS,
    SCHEMA_ID,
    SCORE_TOKEN,
    SCREEN_INCOMPLETE,
    SCREEN_UNRESOLVED,
    build_mandatory_schema_screen,
    decide_screen,
    load_mandatory_schema_screen,
    require_mandatory_schema_screen,
    scoring_effect,
    validate_mandatory_schema_screen,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

_DOC = "docs/operations/future-schema-screen-prerequisites.md"
_SCHEMA = "schemas/mandatory-schema-screen.schema.json"
_RECORD = "candidates/authorization/mandatory-schema-screen.json"
_MODULE = "src/patchpilot_intelligence_evals/mandatory_schema_screen.py"
_DEFECTS: tuple[tuple[str, object], ...] = (
    ("rawOutputRetained", False),
    ("extractionAuthorityEstablished", False),
    ("jsonParseAuthorityEstablished", False),
    ("intendedResponseSchemaApplied", False),
    ("adapterInnerFieldMutation", True),
    ("truncated", True),
    ("outputLimitExceeded", True),
    ("failureAuthority", "adapter"),
    ("failureAuthority", "protocol"),
    ("failureAuthority", "evaluator"),
    ("failureAuthority", "measurement-infrastructure"),
    ("failureAuthority", "security-boundary"),
    ("failureAuthority", "unresolved"),
)
_LINKS = (
    "../architecture/diagnostic-case-selection.md",
    "../architecture/promotion-gates.md",
    "../specs/intelligence-track-11a.md",
    "../../schemas/mandatory-schema-screen.schema.json",
    "../../candidates/authorization/mandatory-schema-screen.json",
)


def _clean_run(authority: str | None) -> dict[str, Any]:
    return {
        "adapterInnerFieldMutation": False,
        "extractionAuthorityEstablished": True,
        "failureAuthority": authority,
        "intendedResponseSchemaApplied": True,
        "jsonParseAuthorityEstablished": True,
        "outputLimitExceeded": False,
        "rawOutputRetained": True,
        "sealed": True,
        "truncated": False,
    }


def _observation(failures: int) -> dict[str, Any]:
    runs = [_clean_run("candidate-output" if index < failures else None) for index in range(6)]
    return {
        "attributionCompleteForEveryCountedFailure": True,
        "blockingInfrastructureFailures": 0,
        "candidateOutputSchemaFailures": failures,
        "completedSealedRuns": 6,
        "intendedResponseSchemaApplied": True,
        "protocolIdentityConsistent": True,
        "retriesUsed": 0,
        "runs": runs,
        "schemaValidResponses": 6 - failures,
        "securityBoundaryFailures": 0,
        "unresolvedAttributionResponses": 0,
    }


def _text(relative: str) -> str:
    return (repo_root() / relative).read_text(encoding="utf-8")


def _schema() -> dict[str, Any]:
    loaded = json.loads(_text(_SCHEMA))
    assert isinstance(loaded, dict)
    return loaded


@pytest.mark.parametrize("failures", range(7))
def test_qualifying_candidate_output_failure_counts(failures: int) -> None:
    outcome = decide_screen(_observation(failures))
    if failures == 0:
        assert outcome == PASS
        assert scoring_effect(outcome) == SCORE_TOKEN
    else:
        assert outcome == MANDATORY_FAILURE
        assert scoring_effect(outcome) is None


def test_unresolved_attribution() -> None:
    attributed = _observation(0)
    attributed["unresolvedAttributionResponses"] = 1
    assert decide_screen(attributed) == SCREEN_UNRESOLVED
    counted = _observation(3)
    counted["unresolvedAttributionResponses"] = 2
    assert decide_screen(counted) == SCREEN_UNRESOLVED
    retried = _observation(0)
    retried["retriesUsed"] = 1
    assert decide_screen(retried) == SCREEN_UNRESOLVED


def test_incomplete_runs() -> None:
    short = _observation(0)
    short["completedSealedRuns"] = 5
    short["runs"] = short["runs"][:5]
    short["schemaValidResponses"] = 5
    assert decide_screen(short) == SCREEN_INCOMPLETE
    unsealed = _observation(0)
    unsealed["runs"][0]["sealed"] = False
    assert decide_screen(unsealed) == SCREEN_INCOMPLETE
    partial_failure = _observation(1)
    partial_failure["completedSealedRuns"] = 3
    partial_failure["runs"] = partial_failure["runs"][:3]
    partial_failure["schemaValidResponses"] = 2
    assert decide_screen(partial_failure) == SCREEN_INCOMPLETE
    unresolved_first = _observation(0)
    unresolved_first["completedSealedRuns"] = 4
    unresolved_first["runs"] = unresolved_first["runs"][:4]
    unresolved_first["unresolvedAttributionResponses"] = 1
    assert decide_screen(unresolved_first) == SCREEN_UNRESOLVED


def test_infrastructure_failure() -> None:
    observation = _observation(2)
    observation["blockingInfrastructureFailures"] = 1
    observation["unresolvedAttributionResponses"] = 1
    assert decide_screen(observation) == BLOCKED_INFRASTRUCTURE
    run_only = _observation(0)
    run_only["runs"][0]["failureAuthority"] = "measurement-infrastructure"
    run_only["candidateOutputSchemaFailures"] = 1
    run_only["schemaValidResponses"] = 5
    assert decide_screen(run_only) == SCREEN_UNRESOLVED


def test_security_failure() -> None:
    observation = _observation(4)
    observation["securityBoundaryFailures"] = 1
    observation["blockingInfrastructureFailures"] = 1
    observation["unresolvedAttributionResponses"] = 1
    assert decide_screen(observation) == BLOCKED_SECURITY
    run_only = _observation(0)
    run_only["runs"][0]["failureAuthority"] = "security-boundary"
    assert decide_screen(run_only) == SCREEN_UNRESOLVED


def test_protocol_mismatch() -> None:
    observation = _observation(6)
    observation["protocolIdentityConsistent"] = False
    assert decide_screen(observation) == SCREEN_UNRESOLVED
    short = _observation(1)
    short["protocolIdentityConsistent"] = False
    short["completedSealedRuns"] = 5
    short["runs"] = short["runs"][:5]
    assert decide_screen(short) == SCREEN_UNRESOLVED


def test_mixed_authority() -> None:
    observation = _observation(1)
    observation["runs"][2]["failureAuthority"] = "adapter"
    assert decide_screen(observation) == SCREEN_UNRESOLVED
    observation["runs"][2]["failureAuthority"] = "protocol"
    assert decide_screen(observation) == SCREEN_UNRESOLVED
    mixed = _observation(0)
    mixed["runs"][0]["failureAuthority"] = "candidate-output"
    mixed["runs"][1]["failureAuthority"] = "evaluator"
    mixed["candidateOutputSchemaFailures"] = 2
    mixed["schemaValidResponses"] = 4
    assert decide_screen(mixed) == SCREEN_UNRESOLVED


@pytest.mark.parametrize(("field", "value"), _DEFECTS)
def test_non_candidate_defects_stay_unresolved(field: str, value: object) -> None:
    observation = _observation(1)
    observation["runs"][0][field] = value
    assert decide_screen(observation) == SCREEN_UNRESOLVED


def test_six_of_six_pass() -> None:
    outcome = decide_screen(_observation(0))
    assert outcome == PASS
    assert scoring_effect(outcome) == SCORE_TOKEN
    assert isinstance(scoring_effect(outcome), str)
    mismatched = _observation(0)
    mismatched["schemaValidResponses"] = 5
    assert decide_screen(mismatched) == SCREEN_UNRESOLVED
    document = load_mandatory_schema_screen()
    assert document["passThreshold"] == "six-of-six"
    assert document["screenRunCount"] == 6


def test_one_failure_disqualifies() -> None:
    outcome = decide_screen(_observation(1))
    assert outcome == MANDATORY_FAILURE
    assert scoring_effect(outcome) is None
    bare = _observation(0)
    bare["candidateOutputSchemaFailures"] = 1
    bare["schemaValidResponses"] = 5
    assert decide_screen(bare) == SCREEN_UNRESOLVED
    document = load_mandatory_schema_screen()
    assert document["oneFailureDisqualifying"] is True
    assert document["onlyCandidateOutputEstablishesMandatoryFailure"] is True
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["selectionOutcome"] == "no-selection"
    assert document["selectionEffect"] == "nonqualifying-until-pass"


def test_weighted_score_null() -> None:
    document = load_mandatory_schema_screen()
    assert document["weightedScore"] is None
    assert document["scoringEffect"] == "weighted-score-null-until-pass"
    for outcome in (
        MANDATORY_FAILURE,
        SCREEN_UNRESOLVED,
        SCREEN_INCOMPLETE,
        BLOCKED_INFRASTRUCTURE,
        BLOCKED_SECURITY,
        NOT_EXECUTED,
    ):
        assert scoring_effect(outcome) is None
    effect = scoring_effect(PASS)
    assert effect == SCORE_TOKEN
    assert isinstance(effect, str)
    assert not effect.isdecimal()


def test_screen_not_executed() -> None:
    document = load_mandatory_schema_screen()
    assert document["screenExecuted"] is False
    assert document["screenOutcome"] == NOT_EXECUTED
    assert document["screenInventoryRole"] == "governance-contract"
    assert document["containsExecutionInstructions"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["maximumRetries"] == 0
    assert document["repetitionsPerCase"] == 1
    assert document["serialExecution"] is True
    assert load_mandatory_schema_screen() == document


def test_no_candidate_naming() -> None:
    banned = (*MODEL_IDS, LFM_MODEL_ID, LFM_FAMILY_ID)
    texts = (_text(_DOC), _text(_MODULE), _text(_SCHEMA), _text(_RECORD))
    for text in texts:
        for marker in banned:
            assert marker not in text
    document = load_mandatory_schema_screen()
    for key in ("candidateModelId", "modelId", "namedSuccessorCandidate", "successorCandidate"):
        assert key not in document


def test_no_operational_plan() -> None:
    document = load_mandatory_schema_screen()
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["installationAuthorized"] is False
    assert document["screenExecuted"] is False
    record_text = json.dumps(document)
    doc = _text(_DOC)
    for marker in (
        "InferenceSession",
        "onnxruntime",
        "uv run",
        "--result-root",
        "--operator-approval",
        "/home/",
        "/var/",
        "http://",
        "https://",
    ):
        assert marker not in record_text
        assert marker not in doc
    assert "24-case corpus" in doc
    assert "percentage gate" in doc
    assert "calibration" in doc
    assert "comparison" in doc
    assert "selection" in doc
    for relative in _LINKS:
        assert f"]({relative})" in doc
        assert (repo_root() / "docs/operations" / relative).exists()


def test_record_matches_builder() -> None:
    document = load_mandatory_schema_screen()
    assert document == build_mandatory_schema_screen()
    assert document["selectedCases"] == select_diagnostic_cases()
    assert document["categories"] == list(CATEGORIES)
    assert document["selectionRule"] == "minimum-case-id-within-committed-category"
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    validate_mandatory_schema_screen(document)


def test_schema_is_closed() -> None:
    schema = _schema()
    document = load_mandatory_schema_screen()
    assert schema["$id"] == SCHEMA_ID
    assert str(schema["$schema"]).endswith("/draft/2020-12/schema")
    assert schema["additionalProperties"] is False
    assert schema["type"] == "object"
    assert set(schema["required"]) == set(schema["properties"])
    for name, definition in schema["properties"].items():
        if "const" in definition:
            assert document[name] == definition["const"]
    Draft202012Validator.check_schema(schema)
    validate_mandatory_schema_screen(document)
    extra = dict(document)
    extra["futureCandidate"] = "absent"
    with pytest.raises(SchemaValidationError):
        validate_mandatory_schema_screen(extra)


def test_record_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    original = Path.read_text

    def read_text(
        self: Path,
        encoding: str | None = None,
        errors: str | None = None,
    ) -> str:
        if self.name == "mandatory-schema-screen.json":
            return "{}"
        return original(self, encoding=encoding, errors=errors)

    monkeypatch.setattr(Path, "read_text", read_text)
    with pytest.raises(MeasurementError) as caught:
        load_mandatory_schema_screen()
    assert caught.value.code == "record-drift"


def test_contradictory_authority() -> None:
    scored = build_mandatory_schema_screen()
    scored["weightedScore"] = 1
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_schema_screen(scored)
    assert caught.value.code == "contradictory-authority"
    executed = build_mandatory_schema_screen()
    executed["screenExecuted"] = True
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_schema_screen(executed)
    assert caught.value.code == "contradictory-authority"
    digested = build_mandatory_schema_screen()
    digested["identityDigest"] = "0" * 64
    with pytest.raises(MeasurementError) as caught:
        require_mandatory_schema_screen(digested)
    assert caught.value.code == "contradictory-authority"
