"""Same-filesystem no-replace promotion contract.

The committed template does not promote anything. Synthetic tests may rename a
temporary directory. Copy fallback is refused.
"""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.filesystem_identity import (
    IdentityError,
    device_equal,
    fsync_directory,
    rename_noreplace,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    SCHEMA_VERSION,
    SESSION_ID,
    assemble_plan,
    closed_const_schema,
    frozen_authority,
    seal_document,
)

SCHEMA_NAME = "acquisition-promotion"
_RECORD = Path("candidates/templates/acquisition-promotion-template.json")


class PromotionError(ValueError):
    """A promotion check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def promotion_schema() -> dict[str, Any]:
    """Return the closed schema for the not-performed promotion template."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 acquisition promotion template", assemble_promotion()
    )


def assemble_promotion() -> dict[str, Any]:
    """Return the promotion contract. Promotion has not been performed."""
    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "externalRootCreated": False,
            "planDigest": plan["planDigest"],
            "promotionPerformed": False,
            "promotionPolicy": plan["promotionPolicy"],
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "status": "not-performed",
        },
        "identityDigest",
    )


def build_promotion() -> dict[str, Any]:
    """Validate the template."""
    document = assemble_promotion()
    if document["promotionPerformed"] is not False or document["status"] != "not-performed":
        raise PromotionError("promotion")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise PromotionError("schema") from exc
    return document


def load_promotion(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_promotion():
        raise PromotionError("record-drift")
    return cast(dict[str, Any], loaded)


def copy_fallback(*_args: object) -> None:
    """Copy fallback is prohibited."""
    raise PromotionError("copy-fallback-prohibited")


def promote_no_replace(source: Path, destination: Path, *, repository: Path) -> None:
    """Rename one directory on the same filesystem without replacing a destination."""
    if source.is_symlink() or destination.is_symlink():
        raise PromotionError("symlink")
    if _inside(source, repository) or _inside(destination, repository):
        raise PromotionError("repository-path")
    if not source.is_dir():
        raise PromotionError("source")
    if stat.S_IMODE(source.lstat().st_mode) != 0o700:
        raise PromotionError("mode")
    if destination.exists() or destination.is_symlink():
        raise PromotionError("destination-exists")
    parent = destination.parent
    if not parent.is_dir() or not device_equal(source, parent):
        raise PromotionError("copy-fallback-prohibited")
    try:
        rename_noreplace(source, destination)
    except IdentityError as exc:
        if exc.code in {"cross-device", "filesystem-capability-unsupported"}:
            raise PromotionError("copy-fallback-prohibited") from exc
        if exc.code == "destination-collision":
            raise PromotionError("destination-exists") from exc
        raise PromotionError(exc.code) from exc
    os.chmod(destination, 0o500)
    fsync_directory(parent)


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True
