"""Protocol-change classification tests. Synthetic cases stay in memory."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from patchpilot_intelligence_evals.candidate_discovery import (
    DENIED_FAMILIES,
    LFM_FAMILY_ID,
    LFM_MODEL_ID,
    PRIOR_PREFIXES,
)
from patchpilot_intelligence_evals.candidate_eligibility import MODEL_IDS
from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import HARNESS_CANDIDATE_ID, MeasurementError
from patchpilot_intelligence_evals.protocol_change_classification import (
    BLOCKED_OUTCOMES,
    EDITORIAL_KIND,
    FAILURE_AUTHORITIES,
    GOVERNANCE_VERSION,
    MATERIAL_KINDS,
    RECONSIDERATION_EXAMPLES,
    SCHEMA_ID,
    UNRESOLVED_OUTCOMES,
    build_protocol_change_classification,
    classify_protocol_change,
    combine_governance_versions,
    combine_results,
    failed_candidate_reevaluation_permitted,
    load_protocol_change_classification,
    prompt_only_retry_permitted,
    require_protocol_change_classification,
    validate_protocol_change_classification,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root

_OWNED = (
    "docs/architecture/protocol-change-identity.md",
    "schemas/protocol-change-classification.schema.json",
    "candidates/authorization/protocol-change-classification.json",
    "src/patchpilot_intelligence_evals/protocol_change_classification.py",
)
_MARKERS = (
    "/home/",
    "/Users/",
    "/var/",
    "http://",
    "https://",
    "InferenceSession",
    "onnxruntime",
    "AKIA",
    "PRIVATE KEY",
    "ghp_",
    "hf_",
)
_AUTHORITY_DRIFT = (
    ("productionReady", True),
    ("furtherExecutionAuthorized", True),
    ("currentExecutionAuthority", True),
    ("installationAuthorized", True),
    ("containsExecutionInstructions", True),
    ("retroactiveRejectionPermitted", True),
    ("retroactiveApplicationProhibited", False),
    ("candidateRejected", True),
    ("candidateDisposition", "candidate-rejected"),
    ("selectionOutcome", "selected"),
    ("weightedScore", 0),
    ("comparisonWinner", "none"),
    ("planDigest", "a" * 64),
    ("operatorApproval", "approved"),
    ("mixedProtocolIdentitiesCombinable", True),
    ("mixedGovernanceVersionsProhibited", False),
    ("promptOnlyRetryPermitted", True),
    ("resultsCombinedAcrossIdentities", True),
    ("track11RecordChanged", True),
    ("qualifyingCandidate", True),
    ("qualifyingCandidateCount", 1),
    ("materialChangeCreatesNewProtocolIdentity", False),
    ("editorialPreservesProtocolIdentity", False),
    ("reconsiderationRequiresNewSession", False),
    ("protocolIdentityRequired", False),
)


def _schema() -> dict[str, Any]:
    path = repo_root() / "schemas" / "protocol-change-classification.schema.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _owned_text() -> str:
    root = repo_root()
    return "\n".join((root / relative).read_text(encoding="utf-8") for relative in _OWNED)


def test_editorial_clarification_preserves_protocol_identity() -> None:
    classified = classify_protocol_change(EDITORIAL_KIND)
    assert classified == {
        "identityEffect": "preserved",
        "combinable": True,
        "reconsiderationRequiresNewSession": False,
    }
    document = load_protocol_change_classification()
    assert document["editorialKind"] == EDITORIAL_KIND
    assert document["editorialPreservesProtocolIdentity"] is True
    assert failed_candidate_reevaluation_permitted(EDITORIAL_KIND, new_session=True) is False


@pytest.mark.parametrize("kind", MATERIAL_KINDS)
def test_material_change_creates_a_new_protocol_identity(kind: str) -> None:
    classified = classify_protocol_change(kind)
    assert classified == {
        "identityEffect": "new-protocol",
        "combinable": False,
        "reconsiderationRequiresNewSession": True,
    }
    assert kind in (
        "material-prompt",
        "response-schema",
        "publisher-template",
        "adapter-behavior",
        "decoding",
        "runtime",
        "artifact",
        "intended-use",
        "execution-boundary",
    )


def test_material_kind_catalog_is_closed() -> None:
    document = load_protocol_change_classification()
    assert MATERIAL_KINDS == (
        "material-prompt",
        "response-schema",
        "publisher-template",
        "adapter-behavior",
        "decoding",
        "runtime",
        "artifact",
        "intended-use",
        "execution-boundary",
    )
    assert document["materialKinds"] == list(MATERIAL_KINDS)
    assert document["materialChangeCreatesNewProtocolIdentity"] is True


@pytest.mark.parametrize("kind", ["", "prompt", "schema", "template", "adapter", "editorial"])
def test_unknown_kind_is_contradictory(kind: str) -> None:
    with pytest.raises(MeasurementError) as caught:
        classify_protocol_change(kind)
    assert caught.value.code == "contradictory-authority"


def test_non_string_kind_is_contradictory() -> None:
    with pytest.raises(MeasurementError) as caught:
        classify_protocol_change(1)  # type: ignore[arg-type]
    assert caught.value.code == "contradictory-authority"


def test_mixed_protocol_identities_are_not_combined() -> None:
    assert combine_results(["protocol-a"]) is True
    assert combine_results(["protocol-a", "protocol-a"]) is True
    assert combine_results(["protocol-a", "protocol-b"]) is False
    assert combine_results(["protocol-a", "protocol-b", "protocol-a"]) is False
    assert combine_results([]) is False
    assert combine_results([""]) is False
    assert combine_results(["protocol-a", ""]) is False
    assert combine_results(["", ""]) is False
    document = load_protocol_change_classification()
    assert document["mixedProtocolIdentitiesCombinable"] is False
    assert document["resultsCombinedAcrossIdentities"] is False


def test_mixed_governance_versions_are_prohibited() -> None:
    assert combine_governance_versions([GOVERNANCE_VERSION, GOVERNANCE_VERSION]) is True
    assert (
        combine_governance_versions([GOVERNANCE_VERSION, "response-contract-governance-0.9.0"])
        is False
    )
    assert combine_governance_versions([]) is False
    assert combine_governance_versions([""]) is False
    document = load_protocol_change_classification()
    assert document["mixedGovernanceVersionsProhibited"] is True
    assert document["governanceVersion"] == GOVERNANCE_VERSION


def test_reconsideration_boundary() -> None:
    document = load_protocol_change_classification()
    assert document["reconsiderationRequiresNewSession"] is True
    assert document["reconsiderationMaterialExamples"] == list(RECONSIDERATION_EXAMPLES)
    assert prompt_only_retry_permitted() is False
    for kind in MATERIAL_KINDS:
        assert (
            failed_candidate_reevaluation_permitted(
                kind, new_session=False, prompt_only_retry=False
            )
            is False
        )
        assert (
            failed_candidate_reevaluation_permitted(kind, new_session=True, prompt_only_retry=True)
            is False
        )
        assert (
            failed_candidate_reevaluation_permitted(kind, new_session=True, prompt_only_retry=False)
            is True
        )
    assert failed_candidate_reevaluation_permitted(EDITORIAL_KIND, new_session=True) is False
    assert document["furtherExecutionAuthorized"] is False


def test_prompt_only_retry_is_prohibited() -> None:
    assert prompt_only_retry_permitted() is False
    document = load_protocol_change_classification()
    assert document["promptOnlyRetryPermitted"] is False
    assert (
        failed_candidate_reevaluation_permitted(
            "material-prompt",
            new_session=True,
            prompt_only_retry=True,
        )
        is False
    )


def test_no_candidate_naming() -> None:
    text = _owned_text()
    assert LFM_MODEL_ID not in text
    assert LFM_FAMILY_ID not in text
    assert HARNESS_CANDIDATE_ID not in text
    for model_id in MODEL_IDS:
        assert model_id not in text
    for prefix in PRIOR_PREFIXES:
        assert prefix not in text
    for family in DENIED_FAMILIES:
        assert family not in text
    document = load_protocol_change_classification()
    assert "candidateModelId" not in document
    assert "namedSuccessorCandidate" not in document
    assert document["qualifyingCandidate"] is False
    assert document["qualifyingCandidateCount"] == 0
    assert document["selectionOutcome"] == "no-selection"


def test_no_operational_plan() -> None:
    document = load_protocol_change_classification()
    assert document["planDigest"] == "not-issued"
    assert document["operatorApproval"] == "not-issued"
    assert document["resultRootState"] == "not-created"
    assert document["containsExecutionInstructions"] is False
    assert document["currentExecutionAuthority"] is False
    assert document["furtherExecutionAuthorized"] is False
    assert document["installationAuthorized"] is False
    assert document["cleanupAuthorizationStatus"] == "not-authorized"
    root = repo_root()
    record = (
        root / "candidates" / "authorization" / "protocol-change-classification.json"
    ).read_text(encoding="utf-8")
    prose = (root / "docs" / "architecture" / "protocol-change-identity.md").read_text(
        encoding="utf-8"
    )
    for marker in _MARKERS:
        assert marker not in record
        assert marker not in prose
    source = (
        root / "src" / "patchpilot_intelligence_evals" / "protocol_change_classification.py"
    ).read_text(encoding="utf-8")
    assert "digest_document" not in source
    schema = (root / "schemas" / "protocol-change-classification.schema.json").read_text(
        encoding="utf-8"
    )
    assert schema.count("https://") == 1
    assert schema.count("http://") == 0
    assert "/draft/2020-12/schema" in schema


def test_record_matches_builder() -> None:
    document = load_protocol_change_classification()
    assert document == build_protocol_change_classification()
    payload = {key: value for key, value in document.items() if key != "identityDigest"}
    assert document["identityDigest"] == sha256_text(canonical_dumps(payload))
    validate_protocol_change_classification(document)
    require_protocol_change_classification(document)
    raw = (
        repo_root() / "candidates" / "authorization" / "protocol-change-classification.json"
    ).read_text(encoding="utf-8")
    assert raw == canonical_dumps(document) + "\n"
    assert document["sessionId"] == "intelligence-track-11a"
    assert (
        document["governanceDisposition"] == "response-contract-compatibility-adopted-as-mandatory"
    )
    assert document["applicability"] == "prospective-after-track-11a-merge"
    assert document["effectiveBoundary"] == "prospective-after-track-11a-merge"
    assert document["effectiveRepositoryState"] == "not-merged"
    assert document["authorizedUseCase"] == "finding-explanation-assistant"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert document["weightedScore"] is None
    assert document["candidateDisposition"] == "candidate-rejection-withheld"
    assert document["candidateRejected"] is False
    assert document["track11RecordChanged"] is False
    assert document["screenRunCount"] == 6
    assert document["passThreshold"] == "six-of-six"
    assert document["blockedOutcomes"] == list(BLOCKED_OUTCOMES)
    assert document["unresolvedOutcomes"] == list(UNRESOLVED_OUTCOMES)
    assert document["failureAuthorities"] == list(FAILURE_AUTHORITIES)
    assert document["oneFailureDisqualifying"] is True
    assert document["onlyCandidateOutputEstablishesMandatoryFailure"] is True
    assert document["officialEvidenceDistinctFromEmpiricalEvidence"] is True
    assert document["officialEvidenceEstablishesObservedSchemaCompatibility"] is False
    assert document["candidateFailureDistinctFromInfrastructureFailure"] is True
    assert document["retroactiveApplicationProhibited"] is True
    assert document["retroactiveRejectionPermitted"] is False
    assert document["promptOnlyRetryPermitted"] is prompt_only_retry_permitted()
    source = (
        repo_root() / "src" / "patchpilot_intelligence_evals" / "protocol_change_classification.py"
    ).read_text(encoding="utf-8")
    assert "Draft202012Validator" in source
    assert "repo_root(" in source


def test_schema_consts_match_the_record() -> None:
    schema = _schema()
    document = load_protocol_change_classification()
    assert schema["$id"] == SCHEMA_ID
    assert schema["$schema"].endswith("/draft/2020-12/schema")
    assert schema["additionalProperties"] is False
    assert schema["type"] == "object"
    assert set(schema["required"]) == set(schema["properties"]) == set(document)
    for name, definition in schema["properties"].items():
        if name == "identityDigest":
            assert definition == {"type": "string", "pattern": "^[0-9a-f]{64}$"}
            continue
        assert set(definition) == {"const"}
        assert definition["const"] == document[name]


def test_schema_rejects_unknown_properties() -> None:
    document = build_protocol_change_classification()
    document["extra"] = True
    with pytest.raises(SchemaValidationError):
        validate_protocol_change_classification(document)
    with pytest.raises(MeasurementError) as caught:
        require_protocol_change_classification(document)
    assert caught.value.code == "contradictory-authority"


@pytest.mark.parametrize(("field", "value"), _AUTHORITY_DRIFT)
def test_authority_drift_is_contradictory(field: str, value: object) -> None:
    document = build_protocol_change_classification()
    document[field] = value
    with pytest.raises(MeasurementError) as caught:
        require_protocol_change_classification(document)
    assert caught.value.code == "contradictory-authority"
    with pytest.raises(SchemaValidationError):
        validate_protocol_change_classification(document)


def test_paths_and_secrets_are_contradictory() -> None:
    document = build_protocol_change_classification()
    document["identityDigest"] = "/home/example"
    with pytest.raises(MeasurementError) as caught:
        require_protocol_change_classification(document)
    assert caught.value.code == "contradictory-authority"


def test_load_rejects_record_drift(tmp_path: Path) -> None:
    destination = tmp_path / "candidates" / "authorization"
    destination.mkdir(parents=True)
    document = build_protocol_change_classification()
    document["sessionId"] = "intelligence-track-11a-drift"
    (destination / "protocol-change-classification.json").write_text(
        json.dumps(document),
        encoding="utf-8",
    )
    with pytest.raises(MeasurementError) as caught:
        load_protocol_change_classification(tmp_path)
    assert caught.value.code == "record-drift"
    (destination / "protocol-change-classification.json").write_text("[]", encoding="utf-8")
    with pytest.raises(MeasurementError) as caught:
        load_protocol_change_classification(tmp_path)
    assert caught.value.code == "record-drift"
