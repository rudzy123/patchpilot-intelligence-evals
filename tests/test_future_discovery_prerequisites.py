"""Future-discovery prerequisite tests. Synthetic flag cases stay in memory."""

import json
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.future_discovery_prerequisites import (
    READINESS_NOT_READY,
    READINESS_READY,
    REQUIRED_READINESS_FLAGS,
    REQUIRED_SCHEMA_IDS,
    SCHEMA_ID,
    assess_readiness,
    build_future_discovery_prerequisites,
    discovery_authorized,
    load_future_discovery_prerequisites,
    require_future_discovery_prerequisites,
    validate_future_discovery_prerequisites,
)
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.schemas import repo_root

_CANDIDATE_MARKERS = ("Liquid", "LFM")


def _replace(document: dict[str, Any], field: str, value: object) -> dict[str, Any]:
    payload = {key: item for key, item in document.items() if key != "identityDigest"}
    payload[field] = value
    payload["identityDigest"] = sha256_text(canonical_dumps(payload))
    return payload


def _strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [item for child in value.values() for item in _strings(child)]
    if isinstance(value, list):
        return [item for child in value for item in _strings(child)]
    return []


def test_ready_when_all_flags_true() -> None:
    flags = {name: True for name in REQUIRED_READINESS_FLAGS}
    assert assess_readiness(flags) == READINESS_READY
    flags["unlistedFlag"] = True
    assert assess_readiness(flags) == READINESS_READY
    assert discovery_authorized() is False


@pytest.mark.parametrize("flag", REQUIRED_READINESS_FLAGS)
def test_not_ready_when_any_flag_false(flag: str) -> None:
    flags = {name: True for name in REQUIRED_READINESS_FLAGS}
    flags[flag] = False
    assert assess_readiness(flags) == READINESS_NOT_READY
    absent = {name: True for name in REQUIRED_READINESS_FLAGS if name != flag}
    assert assess_readiness(absent) == READINESS_NOT_READY


def test_discovery_not_authorized() -> None:
    assert discovery_authorized() is False
    document = load_future_discovery_prerequisites()
    assert document["thisSessionAuthorizesDiscovery"] is False
    assert document["discoveryBegun"] is False
    assert document["namedSuccessorCandidate"] is False
    assert document["futureDiscoveryReadiness"] == READINESS_READY
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    opened = _replace(document, "discoveryBegun", True)
    with pytest.raises(MeasurementError) as caught:
        require_future_discovery_prerequisites(opened)
    assert caught.value.code == "contradictory-authority"


def test_no_candidate_naming() -> None:
    root = repo_root()
    module = (
        root / "src/patchpilot_intelligence_evals/future_discovery_prerequisites.py"
    ).read_text(encoding="utf-8")
    prose = (root / "docs/governance/future-candidate-eligibility.md").read_text(encoding="utf-8")
    document = load_future_discovery_prerequisites()
    rendered = json.dumps(document)
    for text in (module, prose, rendered):
        for marker in _CANDIDATE_MARKERS:
            assert marker not in text
    assert document["namedSuccessorCandidate"] is False
    for text in _strings(document):
        assert "/" not in text
        for marker in _CANDIDATE_MARKERS:
            assert marker not in text


def test_no_operational_plan() -> None:
    document = load_future_discovery_prerequisites()
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    assert document["discoveryBegun"] is False
    text = json.dumps(document)
    for marker in ("http://", "https://", "InferenceSession", "onnxruntime", "/home/", "/Users/"):
        assert marker not in text
    for field, value in (
        ("planDigest", "a" * 64),
        ("operatorApproval", "approved"),
        ("resultRootState", "created"),
        ("containsExecutionInstructions", True),
    ):
        mutated = _replace(document, field, value)
        with pytest.raises(MeasurementError) as caught:
            require_future_discovery_prerequisites(mutated)
        assert caught.value.code == "contradictory-authority"


def test_record_matches_builder(tmp_path: Path) -> None:
    loaded = load_future_discovery_prerequisites()
    built = build_future_discovery_prerequisites()
    assert loaded == built
    payload = {key: value for key, value in built.items() if key != "identityDigest"}
    assert built["identityDigest"] == sha256_text(canonical_dumps(payload))
    validate_future_discovery_prerequisites(built)
    schema = json.loads(
        (repo_root() / "schemas" / "future-discovery-prerequisites.schema.json").read_text(
            encoding="utf-8"
        )
    )
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == SCHEMA_ID
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"]) == set(built)
    for name, definition in schema["properties"].items():
        if "const" in definition:
            assert built[name] == definition["const"]
    assert built["requiredSchemaIds"] == list(REQUIRED_SCHEMA_IDS)
    assert built["requiredReadinessFlags"] == list(REQUIRED_READINESS_FLAGS)
    drifted_dir = tmp_path / "candidates" / "authorization"
    drifted_dir.mkdir(parents=True)
    drifted = dict(built)
    drifted["schemaVersion"] = "9.9.9"
    (drifted_dir / "future-discovery-prerequisites.json").write_text(
        json.dumps(drifted),
        encoding="utf-8",
    )
    with pytest.raises(MeasurementError) as caught:
        load_future_discovery_prerequisites(tmp_path)
    assert caught.value.code == "record-drift"


def test_weighted_score_null() -> None:
    document = load_future_discovery_prerequisites()
    assert "weightedScore" in document
    assert document["weightedScore"] is None
    assert document["comparisonWinner"] is None
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["selectionOutcome"] == "no-selection"
    scored = _replace(document, "weightedScore", 1)
    with pytest.raises(MeasurementError) as caught:
        require_future_discovery_prerequisites(scored)
    assert caught.value.code == "contradictory-authority"
