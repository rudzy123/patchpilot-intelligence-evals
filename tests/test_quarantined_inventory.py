"""Inventory closure tests. They use synthetic observations, not payload bytes."""

from __future__ import annotations

import os
import socket

import pytest

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.quarantined_inventory import (
    InventoryError,
    build_inventory,
    classify_entry,
    judge_inventory,
    load_inventory,
    sha256_file,
)
from patchpilot_intelligence_evals.smollm3_acquisition_plan import required_files


def _observed(path: str, size: int, digest: str, kind: str = "regular") -> dict[str, object]:
    return {"kind": kind, "path": path, "sha256": digest, "size": size}


def _closed() -> list[dict[str, object]]:
    rows = []
    for item in required_files():
        digest = item["expectedLocalSha256"] or ("ab" * 32)
        rows.append(_observed(item["path"], item["expectedBytes"], digest))
    return rows


def test_template_has_not_transferred() -> None:
    document = load_inventory()
    assert document == build_inventory()
    assert document["status"] == "not-transferred"
    assert document["observedFileCount"] == 0
    assert document["expectedFileCount"] == 8
    assert document["payloadBytesTransferred"] == 0
    assert main(["quarantined-inventory-validation"]) == 0


def test_inventory_closure_and_rejections() -> None:
    judge_inventory(_closed())
    extra = _closed()
    extra.append(_observed("README.md", 1, "cd" * 32))
    with pytest.raises(InventoryError) as unexpected:
        judge_inventory(extra)
    assert unexpected.value.code == "inventory-mismatch"
    escaped = _closed()
    escaped[0] = _observed("../onnx/model_q4.onnx", 300_023, "ab" * 32)
    with pytest.raises(InventoryError) as path:
        judge_inventory(escaped)
    assert path.value.code == "unexpected-file"
    linked = _closed()
    linked[0]["kind"] = "symlink"
    with pytest.raises(InventoryError) as symlink:
        judge_inventory(linked)
    assert symlink.value.code == "symlink"
    for kind in ("fifo", "socket", "device", "hardlink"):
        broken = _closed()
        broken[0]["kind"] = kind
        with pytest.raises(InventoryError) as unsafe:
            judge_inventory(broken)
        assert unsafe.value.code == kind
    sized = _closed()
    sized[0]["size"] = 1
    with pytest.raises(InventoryError) as size:
        judge_inventory(sized)
    assert size.value.code == "size-mismatch"
    template_rows = _closed()
    template = next(item for item in template_rows if item["path"] == "chat_template.jinja")
    template["sha256"] = "cd" * 32
    with pytest.raises(InventoryError) as mismatch:
        judge_inventory(template_rows)
    assert mismatch.value.code == "template-mismatch"
    graph_rows = _closed()
    graph = next(item for item in graph_rows if item["path"] == "onnx/model_q4.onnx")
    graph["sha256"] = "cd" * 32
    with pytest.raises(InventoryError) as upstream:
        judge_inventory(graph_rows)
    assert upstream.value.code == "upstream-identity-mismatch"
    missing = _closed()
    missing[3]["sha256"] = "zz"
    with pytest.raises(InventoryError) as local:
        judge_inventory(missing)
    assert local.value.code == "local-digest-mismatch"


def test_filesystem_classification_rejects_links(tmp_path: os.PathLike[str]) -> None:
    from pathlib import Path

    root = Path(tmp_path)
    regular = root / "regular.txt"
    regular.write_bytes(b"synthetic")
    assert classify_entry(regular) == "regular"
    assert len(sha256_file(regular)) == 64
    link = root / "link"
    link.symlink_to(regular)
    assert classify_entry(link) == "symlink"
    with pytest.raises(InventoryError) as caught:
        sha256_file(link)
    assert caught.value.code == "symlink"
    fifo = root / "fifo"
    os.mkfifo(fifo)
    assert classify_entry(fifo) == "fifo"
    sock = socket.socket(socket.AF_UNIX)
    socket_path = root / "socket"
    try:
        sock.bind(str(socket_path))
        assert classify_entry(socket_path) == "socket"
    finally:
        sock.close()
