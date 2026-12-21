"""Future durable-root policy for live acquisition.

This module recomputes the sealed capacity floor and defines fail-closed
predicates. It does not create, chmod, move, or inspect historical attempt
roots.
"""

from __future__ import annotations

import os
import stat
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.acquisition_durable_root import (
    APPROVED_FILESYSTEMS,
    REQUIRED_MODE,
    DurableRootError,
    require_same_device,
)
from patchpilot_intelligence_evals.corrected_acquisition_preflight import required_free_bytes

_AGE_MANAGED = (Path("/") / "var" / "tmp", Path("/") / "tmp")
_CHILD_NAMES = (
    "runtime-staging",
    "runtime-verified",
    "candidate-quarantine",
    "candidate-verified",
)


class StorageReadinessError(ValueError):
    """A durable-storage predicate failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def recomputed_capacity() -> dict[str, int]:
    """Recompute the sealed floor plus runtime staging and reserve."""
    space = required_free_bytes()
    required = (
        int(space["freeSpaceFloorBytes"])
        + int(space["freshRuntimeStagingBytes"])
        + int(space["reserveBytes"])
    )
    if required != int(space["requiredFreeBytes"]):
        raise StorageReadinessError("free-space")
    return {
        "freeSpaceFloorBytes": int(space["freeSpaceFloorBytes"]),
        "freshRuntimeStagingBytes": int(space["freshRuntimeStagingBytes"]),
        "requiredFreeBytes": required,
        "reserveBytes": int(space["reserveBytes"]),
    }


def assess_future_root(
    parent: Path,
    *,
    repository: Path,
    filesystem_type: str,
    free_bytes: int,
    cleanup_can_age_out: bool,
    children: Mapping[str, Path],
    owner_uid: int | None = None,
) -> dict[str, Any]:
    """Assess a proposed parent. The assessment does not create the root."""
    capacity = recomputed_capacity()
    if cleanup_can_age_out:
        raise StorageReadinessError("age-managed-root")
    resolved = parent if parent.is_absolute() else parent.resolve()
    if _age_managed(resolved):
        raise StorageReadinessError("age-managed-root")
    if _inside(resolved, repository) or _sibling_repository(resolved, repository):
        raise StorageReadinessError("repository-path")
    if resolved.is_symlink() or _symlink_in_chain(resolved):
        raise StorageReadinessError("symlink")
    if ".." in resolved.parts:
        raise StorageReadinessError("path-escape")
    if filesystem_type not in APPROVED_FILESYSTEMS:
        raise StorageReadinessError("filesystem")
    if free_bytes < capacity["requiredFreeBytes"]:
        raise StorageReadinessError("free-space")
    if not resolved.exists() or not resolved.is_dir():
        raise StorageReadinessError("parent-absent")
    info = resolved.lstat()
    if stat.S_IMODE(info.st_mode) != REQUIRED_MODE:
        raise StorageReadinessError("mode")
    expected_owner = os.geteuid() if owner_uid is None else owner_uid
    if info.st_uid != expected_owner:
        raise StorageReadinessError("owner")
    _require_absent_children(resolved, children)
    pairs = (
        (children["runtime-staging"], children["runtime-verified"]),
        (children["candidate-quarantine"], children["candidate-verified"]),
    )
    try:
        for left, right in pairs:
            require_same_device((left.parent, right.parent))
    except DurableRootError as exc:
        raise StorageReadinessError("device-mismatch") from exc
    if len({path.parent.stat().st_dev for path in children.values()}) != 1:
        raise StorageReadinessError("device-mismatch")
    return {
        "ageManagedRejected": True,
        "created": False,
        "requiredFreeBytes": capacity["requiredFreeBytes"],
        "sameDevicePromotion": True,
    }


def cleanup_crosses_attempt(cleanup_root: Path, attempt_root: Path) -> bool:
    """Return true when cleanup would leave the attempt boundary."""
    try:
        cleanup_root.resolve().relative_to(attempt_root.resolve())
    except ValueError:
        return True
    return cleanup_root.resolve() != attempt_root.resolve() and not _inside(
        cleanup_root, attempt_root
    )


def require_cleanup_scope(cleanup_root: Path, attempt_root: Path) -> None:
    """Reject cleanup that escapes the attempt root."""
    if cleanup_root.is_symlink() or attempt_root.is_symlink():
        raise StorageReadinessError("symlink")
    if not _inside(cleanup_root, attempt_root) and cleanup_root.resolve() != attempt_root.resolve():
        raise StorageReadinessError("cleanup-escape")


def policy_document() -> dict[str, Any]:
    """Return the durable-root contract. No host path is stored."""
    capacity = recomputed_capacity()
    return {
        "ageManagedTemporaryRootRejected": True,
        "approvedFilesystems": sorted(APPROVED_FILESYSTEMS),
        "cleanupCannotCrossAttemptBoundary": True,
        "createdInThisSession": False,
        "exactAbsentChildPathsRequired": True,
        "freeSpaceFloorBytes": capacity["freeSpaceFloorBytes"],
        "freshRuntimeStagingBytes": capacity["freshRuntimeStagingBytes"],
        "historicalRootsUntouched": True,
        "mode": "0700",
        "operatorOwned": True,
        "requiredFreeBytes": capacity["requiredFreeBytes"],
        "reserveBytes": capacity["reserveBytes"],
        "rootCreated": False,
        "sameDevicePromotionPairs": True,
        "status": "awaiting-operator-evidence",
        "symlinkFree": True,
    }


def _require_absent_children(parent: Path, children: Mapping[str, Path]) -> None:
    if set(children) != set(_CHILD_NAMES):
        raise StorageReadinessError("children")
    for name, path in children.items():
        if path.parent != parent:
            raise StorageReadinessError("children")
        if path.name != name:
            raise StorageReadinessError("children")
        if path.exists() or path.is_symlink():
            raise StorageReadinessError("existing-destination")
        if ".." in path.parts:
            raise StorageReadinessError("path-escape")


def _age_managed(path: Path) -> bool:
    resolved = path.resolve()
    for root in _AGE_MANAGED:
        if resolved == root:
            return True
        try:
            resolved.relative_to(root)
        except ValueError:
            continue
        return True
    return False


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _sibling_repository(path: Path, repository: Path) -> bool:
    parent = repository.resolve().parent
    for name in ("patchpilot", "neural-from-scratch"):
        sibling = parent / name
        if _inside(path, sibling) or path.resolve() == sibling:
            return True
    return False


def _symlink_in_chain(path: Path) -> bool:
    current = path
    while True:
        if current.is_symlink():
            return True
        if current.parent == current:
            return False
        current = current.parent


def child_names() -> Sequence[str]:
    """Return the required absent child names."""
    return _CHILD_NAMES
