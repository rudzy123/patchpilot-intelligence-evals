"""Durable external-root policy for a later live acquisition.

This module does not create a root. A future preflight must reject an
age-managed temporary directory, a symlink, a shared mode, or a cleanup
policy that can remove promoted artifacts.
"""

from __future__ import annotations

import os
import stat
from collections.abc import Mapping
from pathlib import Path
from typing import Any

APPROVED_FILESYSTEMS = frozenset({"ext4", "xfs"})
REQUIRED_MODE = 0o700
_AGE_MANAGED = Path("/") / "var" / "tmp"


class DurableRootError(ValueError):
    """A durable-root check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def assess_durable_root(
    root: Path,
    *,
    repository: Path,
    filesystem_type: str,
    free_bytes: int,
    required_bytes: int,
    cleanup_can_age_out: bool,
    owner_uid: int | None = None,
) -> dict[str, Any]:
    """Assess one proposed root. The assessment does not create the root."""
    if cleanup_can_age_out:
        raise DurableRootError("age-managed-root")
    resolved = root if root.is_absolute() else root.resolve()
    if _under_age_managed(resolved):
        raise DurableRootError("age-managed-root")
    if _inside(resolved, repository):
        raise DurableRootError("repository-path")
    if resolved.is_symlink():
        raise DurableRootError("symlink")
    if filesystem_type not in APPROVED_FILESYSTEMS:
        raise DurableRootError("filesystem")
    if free_bytes < required_bytes or required_bytes < 1:
        raise DurableRootError("free-space")
    if resolved.exists():
        info = resolved.lstat()
        if not stat.S_ISDIR(info.st_mode):
            raise DurableRootError("root")
        if stat.S_IMODE(info.st_mode) != REQUIRED_MODE:
            raise DurableRootError("mode")
        expected_owner = os.geteuid() if owner_uid is None else owner_uid
        if info.st_uid != expected_owner:
            raise DurableRootError("owner")
        if _symlink_in_chain(resolved):
            raise DurableRootError("symlink")
    return {
        "ageManagedRejected": True,
        "approvedFilesystems": sorted(APPROVED_FILESYSTEMS),
        "cleanupCanAgeOut": False,
        "created": False,
        "mode": "0700",
        "ownerRequired": True,
        "sameDevicePromotion": True,
        "symlinkFree": True,
    }


def require_same_device(paths: tuple[Path, ...]) -> None:
    """Require every promotion pair to share one device."""
    if len(paths) < 2:
        raise DurableRootError("storage")
    devices = {path.stat().st_dev for path in paths}
    if len(devices) != 1:
        raise DurableRootError("storage")


def policy_document() -> dict[str, Any]:
    """Return the durable-root contract. No host path is stored."""
    return {
        "ageManagedTemporaryRootRejected": True,
        "approvedFilesystems": sorted(APPROVED_FILESYSTEMS),
        "cleanupAgeOutFailsPreflight": True,
        "createdInThisSession": False,
        "mode": "0700",
        "operatorOwned": True,
        "sameDevicePromotionPairs": True,
        "symlinkFree": True,
    }


def _under_age_managed(path: Path) -> bool:
    try:
        path.resolve().relative_to(_AGE_MANAGED)
    except ValueError:
        return path == _AGE_MANAGED
    return True


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _symlink_in_chain(path: Path) -> bool:
    current = path
    while True:
        if current.is_symlink():
            return True
        if current.parent == current:
            return False
        current = current.parent


def approval_binding_requirements() -> Mapping[str, Any]:
    """Return the future operator-approval binding requirements."""
    return {
        "agentWritableFileIsIndependentApproval": False,
        "bindsAttempt": True,
        "bindsCheckpoint": True,
        "bindsEnvironment": True,
        "bindsExactMergedGreenCiExecutorSha": True,
        "bindsPlan": True,
        "bindsRoots": True,
        "bindsRoutes": True,
        "independentApprovalMechanism": "not-yet-feasible",
        "liveExecutionBlockedUntilIndependentApproval": True,
        "operatorOnlyConfirmationRequired": True,
        "rulesetApplicationClaimed": False,
    }
