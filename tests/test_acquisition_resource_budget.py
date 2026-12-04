"""Storage and memory tests. Estimates stay labeled as estimates."""

from __future__ import annotations

from patchpilot_intelligence_evals.acquisition_resource_budget import (
    build_acquisition_resource_budget,
    load_acquisition_resource_budget,
    memory_contexts,
    storage_terms,
)
from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP, MEMORY_CAP
from patchpilot_intelligence_evals.candidate_resource_estimate import kv_cache_bytes


def test_storage_peaks_follow_the_formula() -> None:
    document = load_acquisition_resource_budget()
    assert document == build_acquisition_resource_budget()
    terms = storage_terms()
    logical = document["requiredLogicalBytes"]
    assert logical == 2_854_440_223
    assert logical <= ARTIFACT_CAP
    assert document["quarantinePeakBytes"] == logical + document["metadataAndSealBytes"]
    assert document["transferTemporaryBytes"] == 0
    assert document["renameTransitionPeakBytes"] == (
        document["quarantinePeakBytes"]
        + document["retainedCandidateBytes"]
        + document["retainedRuntimeBytes"]
        + document["safetyMarginBytes"]
    )
    assert document["copyPeakBytes"] == document["renameTransitionPeakBytes"] + logical
    assert document["copyFallbackProhibited"] is True
    assert document["freeSpaceFloorBytes"] == document["renameTransitionPeakBytes"]
    assert document["retainedCandidateBytes"] == 4_717_588_977
    assert document["currentFreeSpaceObserved"] is False
    assert document["storageFeasible"] is True
    assert document["renameTransitionPeakBytes"] == terms["renameTransitionPeakBytes"]
    assert document["verifiedSteadyStateBytes"] == (
        logical + document["verifiedMetadataBytes"] + document["sealBytes"]
    )


def test_memory_classes_stay_insufficient() -> None:
    document = load_acquisition_resource_budget()
    assert document["memoryCapBytes"] == MEMORY_CAP
    assert document["parameterCount"] is None
    assert document["headDim"] == 128
    for row, context in zip(document["contexts"], (4096, 8192), strict=True):
        assert row == memory_contexts()[0 if context == 4096 else 1]
        assert row["classification"] == "insufficient-evidence"
        assert row["valueKind"] == "estimated"
        assert row["kvDtype"] == "unresolved"
        assert row["residentLowerBytes"] is None
        assert row["weightResidencyBytes"] is None
        assert row["kvBytesAtFloat16"] == kv_cache_bytes(36, 4, 128, context, 2)
        assert row["kvBytesAtFloat32"] == kv_cache_bytes(36, 4, 128, context, 4)
        assert row["kvBytesAtFloat16"] != document["requiredLogicalBytes"]
