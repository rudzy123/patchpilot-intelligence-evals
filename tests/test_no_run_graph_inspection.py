"""Graph-inspection decision tests. No ONNX graph is loaded."""

from __future__ import annotations

import pytest

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.no_run_graph_inspection import (
    InspectionError,
    build_inspection,
    external_data_confined,
    inspection_digest,
    judge_inspection,
    load_inspection,
)


def _report() -> dict[str, object]:
    return {
        "customDomains": [],
        "customOperators": [],
        "customOperatorsResolved": True,
        "dynamicDimensions": ["batch", "sequence"],
        "externalDataComplete": True,
        "externalDataCount": 1,
        "externalDataLocation": "onnx/model_q4.onnx_data",
        "graphComplete": True,
        "initializers": [],
        "inputs": [{"dtype": "int64", "name": "input_ids", "rank": 2}],
        "irVersion": 8,
        "kvCacheInterface": "present",
        "logitsOutput": True,
        "opsets": [{"domain": "", "version": 17}],
        "outputs": [{"dtype": "float32", "name": "logits", "rank": 3}],
        "parseSuccess": True,
        "providerResolved": True,
        "providers": ["CPUExecutionProvider"],
        "quantizationOperators": ["MatMulNBits"],
    }


def test_template_has_not_inspected() -> None:
    document = load_inspection()
    assert document == build_inspection()
    assert document["status"] == "not-performed"
    assert document["graphLoaded"] is False
    assert document["runInvoked"] is False
    assert main(["no-run-graph-inspection-validation"]) == 0


def test_inspection_fails_closed() -> None:
    assert judge_inspection(_report()) == "pass"
    assert external_data_confined("model_q4.onnx_data") is True
    assert external_data_confined("onnx/model_q4.onnx_data") is True
    escaped = _report()
    escaped["externalDataLocation"] = "/tmp/model_q4.onnx_data"
    assert judge_inspection(escaped) == "external-data-escape"
    parent = _report()
    parent["externalDataLocation"] = "../model_q4.onnx_data"
    assert judge_inspection(parent) == "external-data-escape"
    other = _report()
    other["externalDataLocation"] = "onnx/model_q4f16.onnx_data"
    assert judge_inspection(other) == "external-data-escape"
    custom = _report()
    custom["customOperators"] = ["LocalCustom"]
    assert judge_inspection(custom) == "custom-operator-unresolved"
    provider = _report()
    provider["providers"] = ["CUDAExecutionProvider"]
    assert judge_inspection(provider) == "provider-unresolved"
    unresolved = _report()
    unresolved["providerResolved"] = False
    assert judge_inspection(unresolved) == "provider-unresolved"
    incomplete = _report()
    incomplete["logitsOutput"] = False
    assert judge_inspection(incomplete) == "inspection-failed"
    digest = inspection_digest(_report())
    assert inspection_digest(_report()) == digest
    with pytest.raises(InspectionError):
        inspection_digest(escaped)
