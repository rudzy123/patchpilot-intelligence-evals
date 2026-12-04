"""Runtime classification tests. The runtime pin stays unverified."""

from __future__ import annotations

from patchpilot_intelligence_evals.runtime_compatibility_review import (
    build_runtime_compatibility_review,
    load_runtime_compatibility_review,
)


def test_runtime_requires_load_proof() -> None:
    document = load_runtime_compatibility_review()
    assert document == build_runtime_compatibility_review()
    assert document["runtimeClass"] == "plausible-requires-load-proof"
    assert document["runtimeVersionTag"] == "v1.31.1"
    assert document["executionProvider"] == "CPUExecutionProvider"
    assert document["pinnedRuntimeVersionVerified"] is False
    assert document["customOperatorRequired"] is False
    assert document["newRuntimeRequired"] is False
    assert document["loadProofRequired"] is True
    assert document["cpuProviderNamedByCard"] is False
    assert document["runtimeVersionNamedByCard"] is False
    assert "onnxruntime" not in document["runtimeName"]
