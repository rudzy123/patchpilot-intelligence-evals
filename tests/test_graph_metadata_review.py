"""Graph metadata tests. They do not load a graph."""

from __future__ import annotations

from patchpilot_intelligence_evals.graph_metadata_review import (
    build_graph_metadata_review,
    load_graph_metadata_review,
    unresolved_graph_properties,
)


def test_graph_properties_stay_unresolved() -> None:
    document = load_graph_metadata_review()
    assert document == build_graph_metadata_review()
    assert document["graphLoaded"] is False
    assert document["codeExampleIsGraphEvidence"] is False
    assert document["q4KvCacheDtypeInConfig"] is False
    assert document["externalDataSiblingPresent"] is True
    assert document["useExternalDataFormat"] is True
    names = [item["property"] for item in document["properties"]]
    assert names == list(unresolved_graph_properties())
    assert all(item["status"] == "unresolved" for item in document["properties"])
    assert "relative-path-confinement" in names
    assert "custom-operators" in names
    assert "onnx-opset" in names
    assert document["customOperatorIdentified"] is False
