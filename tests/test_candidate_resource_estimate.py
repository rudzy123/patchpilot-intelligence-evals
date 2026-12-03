"""Resource formulas. Published sizes stay distinct from nominal weights."""

from __future__ import annotations

from patchpilot_intelligence_evals.artifact_budget import ARTIFACT_CAP, MEMORY_CAP
from patchpilot_intelligence_evals.candidate_resource_estimate import (
    ALLOCATOR_MARGIN_BYTES,
    EXECUTION_BUFFER_BYTES,
    RUNTIME_BASELINE_BYTES,
    artifact_ceiling_status,
    build_candidate_resource_estimate,
    classify_ceiling,
    estimate_resident_bytes,
    int4_nominal_bytes,
    kv_cache_bytes,
    load_candidate_resource_estimate,
    nominal_weight_bytes,
)
from patchpilot_intelligence_evals.official_source_evidence import (
    SMOL_PARAMETERS,
    tokenizer_and_configuration_bytes,
)


def test_formulas_are_integer_products() -> None:
    assert nominal_weight_bytes(SMOL_PARAMETERS, 2) == SMOL_PARAMETERS * 2
    assert int4_nominal_bytes(SMOL_PARAMETERS) == SMOL_PARAMETERS // 2
    assert kv_cache_bytes(36, 4, 128, 8192, 4) == 2 * 36 * 4 * 128 * 8192 * 4
    assert kv_cache_bytes(36, 4, 128, 8192, 2) == 2 * 36 * 4 * 128 * 8192 * 2


def test_ceiling_classes() -> None:
    assert classify_ceiling(1, MEMORY_CAP, MEMORY_CAP) == "plausibly-within-ceiling"
    assert classify_ceiling(MEMORY_CAP + 1, MEMORY_CAP + 2, MEMORY_CAP) == "likely-exceeds-ceiling"
    assert classify_ceiling(1, MEMORY_CAP + 1, MEMORY_CAP) == "borderline"
    assert classify_ceiling(None, 1, MEMORY_CAP) == "insufficient-evidence"
    assert artifact_ceiling_status(ARTIFACT_CAP) == "within-ceiling"
    assert artifact_ceiling_status(ARTIFACT_CAP + 1) == "exceeds-ceiling"


def test_analyzed_estimates_fit_and_are_not_local_observations() -> None:
    document = load_candidate_resource_estimate()
    assert document == build_candidate_resource_estimate()
    assert document["artifactCapBytes"] == ARTIFACT_CAP
    assert document["memoryCapBytes"] == MEMORY_CAP
    by_id = {item["candidateId"]: item for item in document["estimates"]}
    q4 = by_id["smollm3-3b-onnx-q4"]
    fp16 = by_id["smollm3-3b-onnx-fp16"]
    tokenizer = tokenizer_and_configuration_bytes()
    assert q4["nominalWeightBytes"] == int4_nominal_bytes(SMOL_PARAMETERS)
    assert q4["nominalWeightIsArtifactSize"] is False
    assert q4["nominalWeightBytes"] != q4["publishedArtifactBytes"]
    assert q4["locallyObserved"] is False
    assert q4["valueKind"] == "upstream-listing"
    q4_kv = kv_cache_bytes(36, 4, 128, 8192, 4)
    assert q4["residentBytesAt8192"] == estimate_resident_bytes(
        external_data_bytes=q4["externalDataBytes"],
        graph_bytes=q4["graphBytes"],
        kv_bytes=q4_kv,
        tokenizer_bytes=tokenizer,
    )
    fp16_kv = kv_cache_bytes(36, 4, 128, 8192, 2)
    assert fp16["residentBytesAt8192"] == estimate_resident_bytes(
        external_data_bytes=fp16["externalDataBytes"],
        graph_bytes=fp16["graphBytes"],
        kv_bytes=fp16_kv,
        tokenizer_bytes=tokenizer,
    )
    overhead = RUNTIME_BASELINE_BYTES + EXECUTION_BUFFER_BYTES + ALLOCATOR_MARGIN_BYTES
    assert overhead == 512 * 1024 * 1024 + 256 * 1024 * 1024 + 512 * 1024 * 1024
    assert q4["publishedArtifactBytes"] <= ARTIFACT_CAP
    assert fp16["publishedArtifactBytes"] <= ARTIFACT_CAP
    assert q4["residentBytesAt8192"] <= MEMORY_CAP
    assert fp16["residentBytesAt8192"] <= MEMORY_CAP
    assert q4["memoryClass"] == "plausibly-within-ceiling"
    assert fp16["memoryClass"] == "plausibly-within-ceiling"
