"""Quarantine inventory contract. No payload is transferred or saved."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    SCHEMA_VERSION,
    SESSION_ID,
    assemble_plan,
    closed_const_schema,
    frozen_authority,
    required_files,
    seal_document,
)
from patchpilot_intelligence_evals.track12a_authority import REQUIRED_LOGICAL_BYTES

SCHEMA_NAME = "quarantined-inventory"
_RECORD = Path("candidates/templates/quarantined-inventory-template.json")
_UNSAFE = {"symlink", "fifo", "socket", "device", "hardlink", "directory", "other"}


class InventoryError(ValueError):
    """An inventory check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def inventory_schema() -> dict[str, Any]:
    """Return the closed schema for the not-transferred inventory template."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 quarantined inventory template", assemble_inventory()
    )


def assemble_inventory() -> dict[str, Any]:
    """Return the expected inventory. Observed counts stay at zero."""
    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "decompression": "prohibited",
            "expectedFileCount": 8,
            "expectedLogicalBytes": REQUIRED_LOGICAL_BYTES,
            "externalRootCreated": False,
            "files": required_files(),
            "linkPolicy": "reject",
            "observedFileCount": 0,
            "overwrite": "prohibited",
            "planDigest": plan["planDigest"],
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "status": "not-transferred",
            "unexpectedFile": "reject",
        },
        "identityDigest",
    )


def build_inventory() -> dict[str, Any]:
    """Validate the template."""
    document = assemble_inventory()
    if document["status"] != "not-transferred" or document["observedFileCount"] != 0:
        raise InventoryError("inventory")
    if document["payloadBytesTransferred"] != 0:
        raise InventoryError("payload")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise InventoryError("schema") from exc
    return document


def load_inventory(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_inventory():
        raise InventoryError("record-drift")
    return cast(dict[str, Any], loaded)


def classify_entry(path: Path) -> str:
    """Classify one filesystem entry without following a symlink."""
    info = os.lstat(path)
    if stat.S_ISLNK(info.st_mode):
        return "symlink"
    if stat.S_ISFIFO(info.st_mode):
        return "fifo"
    if stat.S_ISSOCK(info.st_mode):
        return "socket"
    if stat.S_ISCHR(info.st_mode) or stat.S_ISBLK(info.st_mode):
        return "device"
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        if info.st_nlink != 1:
            return "hardlink"
        return "regular"
    return "other"


def judge_inventory(entries: list[dict[str, Any]]) -> None:
    """Accept only the eight expected regular files at their exact sizes and digests."""
    expected = {str(item["path"]): item for item in required_files()}
    if len(entries) != len(expected):
        raise InventoryError("inventory-mismatch")
    seen: list[str] = []
    for entry in entries:
        path = str(entry["path"])
        if path not in expected or path.startswith("/") or ".." in path.split("/"):
            raise InventoryError("unexpected-file" if path not in expected else "path-escape")
        kind = str(entry["kind"])
        if kind in _UNSAFE:
            raise InventoryError(
                kind
                if kind in {"symlink", "fifo", "socket", "device", "hardlink"}
                else "inventory-mismatch"
            )
        if kind != "regular":
            raise InventoryError("inventory-mismatch")
        row = expected[path]
        if int(entry["size"]) != int(row["expectedBytes"]):
            raise InventoryError("size-mismatch")
        digest = entry.get("sha256")
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(c not in "0123456789abcdef" for c in digest)
        ):
            raise InventoryError("local-digest-mismatch")
        if row["expectedLocalSha256"] is not None and digest != row["expectedLocalSha256"]:
            if row["upstreamIdentity"] == "canonical-template-digest":
                raise InventoryError("template-mismatch")
            raise InventoryError("upstream-identity-mismatch")
        seen.append(path)
    if sorted(seen) != sorted(expected):
        raise InventoryError("inventory-mismatch")


def sha256_file(path: Path) -> str:
    """Hash a regular file. A symlink is rejected before any byte is read."""
    if classify_entry(path) != "regular":
        raise InventoryError(classify_entry(path))
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()
