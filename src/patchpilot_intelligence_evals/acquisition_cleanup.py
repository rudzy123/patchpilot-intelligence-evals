"""Attempt-scoped cleanup contract.

Track 12D does not perform cleanup. The function below is for synthetic tests
and refuses repository paths, historical artifacts, and symlink escapes.
"""

from __future__ import annotations

import json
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
    seal_document,
)

SCHEMA_NAME = "acquisition-cleanup"
_RECORD = Path("candidates/templates/acquisition-cleanup-template.json")


class CleanupError(ValueError):
    """A cleanup check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def cleanup_schema() -> dict[str, Any]:
    """Return the closed schema for the not-performed cleanup template."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 acquisition cleanup template", assemble_cleanup()
    )


def assemble_cleanup() -> dict[str, Any]:
    """Return the cleanup contract. Cleanup has not been performed."""
    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "cleanupPerformed": False,
            "cleanupPolicy": plan["cleanupPolicy"],
            "externalRootCreated": False,
            "planDigest": plan["planDigest"],
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "status": "not-performed",
        },
        "identityDigest",
    )


def build_cleanup() -> dict[str, Any]:
    """Validate the template."""
    document = assemble_cleanup()
    if document["cleanupPerformed"] is not False or document["status"] != "not-performed":
        raise CleanupError("cleanup")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise CleanupError("schema") from exc
    return document


def load_cleanup(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_cleanup():
        raise CleanupError("record-drift")
    return cast(dict[str, Any], loaded)


def cleanup_attempt(attempt_root: Path, *, repository: Path, preserved: tuple[Path, ...]) -> int:
    """Delete regular files inside one attempt root after containment checks."""
    if attempt_root.is_symlink() or not attempt_root.is_dir():
        raise CleanupError("symlink" if attempt_root.is_symlink() else "attempt-root")
    if stat.S_IMODE(attempt_root.lstat().st_mode) != 0o700:
        raise CleanupError("mode")
    resolved = attempt_root.resolve()
    if _inside(resolved, repository.resolve()):
        raise CleanupError("repository-path")
    preserved_resolved = tuple(path.resolve() for path in preserved)
    for item in preserved_resolved:
        if resolved == item or _inside(resolved, item) or _inside(item, resolved):
            raise CleanupError("historical-artifact")
    entries = list(resolved.rglob("*"))
    for child in entries:
        if child.is_symlink():
            raise CleanupError("symlink")
        child_resolved = child.resolve()
        if not _inside(child_resolved, resolved):
            raise CleanupError("path-escape")
        if any(
            _inside(child_resolved, item) or child_resolved == item for item in preserved_resolved
        ):
            raise CleanupError("historical-artifact")
    removed = 0
    for child in sorted(entries, key=lambda path: len(path.parts), reverse=True):
        if child.is_file():
            child.unlink()
            removed += 1
        elif child.is_dir():
            child.rmdir()
    return removed


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True
