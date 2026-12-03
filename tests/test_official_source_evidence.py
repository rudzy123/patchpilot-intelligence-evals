"""Official source register checks. These tests do not fetch a network resource."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.measurement_plan import MeasurementError
from patchpilot_intelligence_evals.official_source_evidence import (
    DIGEST,
    RETRIEVAL_DATE,
    SESSION_ID,
    SourceEvidenceError,
    build_official_source_evidence,
    load_official_source_evidence,
    normalize_identity,
    reject_forbidden_text,
    require_public_url,
)
from patchpilot_intelligence_evals.schemas import repo_root


def test_register_seals_public_sources() -> None:
    document = load_official_source_evidence()
    assert document == build_official_source_evidence()
    assert document["sessionId"] == SESSION_ID
    assert document["retrievalDate"] == RETRIEVAL_DATE
    assert document["selectionOutcome"] == "no-selection"
    assert document["weightedScore"] is None
    assert document["acquisitionAuthorized"] is False
    payload = {key: value for key, value in document.items() if key != DIGEST}
    assert document[DIGEST] == sha256_text(canonical_dumps(payload))
    https = [item for item in document["sources"] if item["locatorKind"] == "https"]
    assert https
    assert all(item["url"].startswith("https://") for item in https)
    assert all(item["retrievalDate"] == RETRIEVAL_DATE for item in document["sources"])


def test_identity_joins_five_parts() -> None:
    assert (
        normalize_identity("HuggingFaceTB", "HuggingFaceTB/SmolLM3-3B-ONNX", "a" * 40, "q4", "onnx")
        == f"HuggingFaceTB / HuggingFaceTB/SmolLM3-3B-ONNX / {'a' * 40} / q4 / onnx"
    )


def test_identity_rejects_the_separator() -> None:
    with pytest.raises(SourceEvidenceError) as caught:
        normalize_identity("A / B", "repo", "rev", "q4", "onnx")
    assert caught.value.code == "identity"


def test_url_rejects_a_query() -> None:
    with pytest.raises(SourceEvidenceError) as caught:
        require_public_url("https://example.com/card?token=1")
    assert caught.value.code == "url"


def test_forbidden_text_rejects_a_local_path() -> None:
    with pytest.raises(SourceEvidenceError) as caught:
        reject_forbidden_text({"path": "/home/example"}, SourceEvidenceError)
    assert caught.value.code == "identity"


def test_record_drift_is_refused(tmp_path: Path) -> None:
    root = tmp_path
    target = root / "candidates" / "discovery"
    target.mkdir(parents=True)
    original = repo_root() / "candidates" / "discovery" / "source-register.json"
    payload = json.loads(original.read_text(encoding="utf-8"))
    payload["retrievalDate"] = "2020-01-01"
    (target / "source-register.json").write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(MeasurementError) as caught:
        load_official_source_evidence(root)
    assert str(caught.value) == "record-drift"
