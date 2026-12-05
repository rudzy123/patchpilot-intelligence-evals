"""Seal completeness tests. The committed template is not issued."""

from __future__ import annotations

from typing import Any

import pytest

from patchpilot_intelligence_evals.candidate_verification_seal import (
    SealError,
    build_seal_template,
    build_synthetic_seal,
    load_seal_template,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.smollm3_acquisition_plan import required_files


def _report() -> dict[str, object]:
    return {
        "customDomains": [],
        "customOperators": [],
        "customOperatorsResolved": True,
        "dynamicDimensions": ["batch"],
        "externalDataComplete": True,
        "externalDataCount": 1,
        "externalDataLocation": "model_q4.onnx_data",
        "graphComplete": True,
        "initializers": [],
        "inputs": [],
        "irVersion": 8,
        "kvCacheInterface": "present",
        "logitsOutput": True,
        "opsets": [],
        "outputs": [],
        "parseSuccess": True,
        "providerResolved": True,
        "providers": ["CPUExecutionProvider"],
        "quantizationOperators": [],
    }


def _proof() -> dict[str, object]:
    return {
        "operation": "create-session",
        "passed": True,
        "provider": "CPUExecutionProvider",
        "runInvoked": False,
        "runtimeVersion": "v1.31.1",
    }


def _digests() -> dict[str, str]:
    rows: dict[str, str] = {}
    for item in required_files():
        expected = item["expectedLocalSha256"]
        rows[str(item["path"])] = str(expected) if expected is not None else "ab" * 32
    return rows


def _seal() -> dict[str, Any]:
    return build_synthetic_seal(
        attempt_id="c" * 64,
        file_digests=_digests(),
        inspection=_report(),
        load_proof=_proof(),
        cleanup_passed=True,
        evidence_written=True,
    )


def test_template_is_not_issued() -> None:
    document = load_seal_template()
    assert document == build_seal_template()
    assert document["sealStatus"] == "not-issued"
    assert document["sealDigest"] == "not-issued"
    assert document["runInvoked"] is False
    assert main(["candidate-verification-seal-validation"]) == 0


def test_synthetic_seal_is_complete_and_sensitive() -> None:
    first = _seal()
    second = _seal()
    assert first["sealDigest"] == second["sealDigest"]
    assert first["runInvoked"] is False
    assert len(first["fileDigests"]) == 8
    with pytest.raises(SealError):
        build_synthetic_seal(
            attempt_id="c" * 64,
            file_digests=_digests(),
            inspection=_report(),
            load_proof=_proof(),
            cleanup_passed=False,
            evidence_written=True,
        )
    changed = _digests()
    changed["config.json"] = "cd" * 32
    mutated = build_synthetic_seal(
        attempt_id="c" * 64,
        file_digests=changed,
        inspection=_report(),
        load_proof=_proof(),
        cleanup_passed=True,
        evidence_written=True,
    )
    assert mutated["sealDigest"] != first["sealDigest"]
    escaped = _report()
    escaped["externalDataLocation"] = "/tmp/model_q4.onnx_data"
    with pytest.raises(SealError):
        build_synthetic_seal(
            attempt_id="c" * 64,
            file_digests=_digests(),
            inspection=escaped,
            load_proof=_proof(),
            cleanup_passed=True,
            evidence_written=True,
        )
