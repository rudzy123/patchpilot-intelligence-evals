"""Approval binding, one-shot transfer, and no-Run graph inspection."""

from __future__ import annotations

from pathlib import Path

import pytest

from patchpilot_intelligence_evals.restored_source_execution import (
    ExecutionError,
    child_source_prohibits_run,
    execute_attempt,
    transfer_once,
)
from patchpilot_intelligence_evals.restored_source_graph import (
    GraphInspectionError,
    inspect_graph,
)
from patchpilot_intelligence_evals.restored_source_load_main import _indexes


class _Body:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload
        self.offset = 0
        self.closed = False

    def read(self, size: int) -> bytes:
        chunk = self.payload[self.offset : self.offset + size]
        self.offset += len(chunk)
        return chunk

    def close(self) -> None:
        self.closed = True


class _Opener:
    def __init__(self, status: int, headers: dict[str, str], payload: bytes) -> None:
        self.status = status
        self.headers = headers
        self.payload = payload
        self.calls = 0

    def __call__(self, url: str) -> tuple[int, dict[str, str], _Body]:
        self.calls += 1
        return self.status, self.headers, _Body(self.payload)


def test_missing_approval_does_not_open_a_url(tmp_path: Path) -> None:
    opener = _Opener(200, {"content-length": "1"}, b"x")
    result = execute_attempt(
        approval_path=tmp_path / "approval.json",
        checkpoint_path=tmp_path / "checkpoint.json",
        parent=tmp_path,
        runtime_cache=tmp_path / "runtime",
        model_cache=tmp_path / "model",
        consumption_path=tmp_path / "consumed.json",
        state_path=tmp_path / "state.json",
        opener=opener,
    )
    assert opener.calls == 0
    assert result["disposition"] == "operator-approval-withheld"
    assert result["runInvoked"] is False
    assert result["candidateExecuted"] is False


def test_short_body_is_not_retried(tmp_path: Path) -> None:
    opener = _Opener(200, {"content-length": "4"}, b"ab")
    with pytest.raises(ExecutionError) as caught:
        transfer_once(
            "https://example.test/file",
            tmp_path / "file.bin",
            expected_bytes=4,
            redirect_status=302,
            allowed_hosts=frozenset({"example.test"}),
            classify=lambda _urls, _statuses, _headers: None,
            opener=opener,
            deadline=10**12,
            accepted=[0],
        )
    assert caught.value.code == "size-mismatch"
    assert opener.calls == 1
    assert not (tmp_path / "file.bin").is_symlink()


def test_route_rejection_discards_the_body_without_a_file(tmp_path: Path) -> None:
    opener = _Opener(200, {"content-length": "4"}, b"abcd")

    def classify(_urls: object, _statuses: object, _headers: object) -> None:
        raise ExecutionError("route-class-mismatch")

    with pytest.raises(ExecutionError) as caught:
        transfer_once(
            "https://example.test/file",
            tmp_path / "file.bin",
            expected_bytes=4,
            redirect_status=302,
            allowed_hosts=frozenset({"example.test"}),
            classify=classify,
            opener=opener,
            deadline=10**12,
            accepted=[0],
        )
    assert caught.value.code == "route-class-mismatch"
    assert opener.calls == 1
    assert not (tmp_path / "file.bin").exists()


def test_child_source_has_no_run_slot() -> None:
    assert child_source_prohibits_run() is True
    assert _indexes(["run=1"]) is None
    assert _indexes(["create_session=1"]) is None


def test_graph_accepts_one_confined_external_file(tmp_path: Path) -> None:
    root = tmp_path / "candidate"
    graph = root / "onnx" / "model_q4.onnx"
    data = root / "onnx" / "model_q4.onnx_data"
    graph.parent.mkdir(parents=True)
    data.write_bytes(b"weights")
    graph.write_bytes(_model())
    report = inspect_graph(graph, root, external_bytes=7)
    assert report["externalDataLocation"] == "model_q4.onnx_data"
    assert report["logitsOutput"] is True
    assert report["providers"] == ["CPUExecutionProvider"]
    assert "MatMulNBits" in report["quantizationOperators"]


def test_graph_rejects_parent_traversal(tmp_path: Path) -> None:
    root = tmp_path / "candidate"
    graph = root / "onnx" / "model_q4.onnx"
    graph.parent.mkdir(parents=True)
    (root / "onnx" / "model_q4.onnx_data").write_bytes(b"weights")
    graph.write_bytes(_model(location="../model_q4.onnx_data"))
    with pytest.raises(GraphInspectionError) as caught:
        inspect_graph(graph, root, external_bytes=7)
    assert caught.value.code == "external-data-escape"


def _model(location: str = "model_q4.onnx_data") -> bytes:
    entry = _text(1, "location") + _text(2, location)
    tensor = _text(8, "weights") + _message(13, entry) + _varint_field(14, 1)
    value = _text(1, "logits") + _message(2, _message(1, _varint_field(1, 1)))
    graph_input = _message(
        11, _text(1, "input_ids") + _message(2, _message(1, _varint_field(1, 1)))
    )
    graph = (
        _message(1, _text(4, "MatMulNBits"))
        + _message(5, tensor)
        + graph_input
        + _message(12, value)
    )
    return _varint_field(1, 10) + _message(8, _varint_field(2, 21)) + _message(7, graph)


def _message(field: int, payload: bytes) -> bytes:
    return _bytes_field(field, payload)


def _text(field: int, value: str) -> bytes:
    return _bytes_field(field, value.encode("utf-8"))


def _bytes_field(field: int, payload: bytes) -> bytes:
    return _varint((field << 3) | 2) + _varint(len(payload)) + payload


def _varint_field(field: int, value: int) -> bytes:
    return _varint((field << 3) | 0) + _varint(value)


def _varint(value: int) -> bytes:
    out = bytearray()
    while True:
        bits = value & 0x7F
        value >>= 7
        if value:
            out.append(bits | 0x80)
        else:
            out.append(bits)
            return bytes(out)
