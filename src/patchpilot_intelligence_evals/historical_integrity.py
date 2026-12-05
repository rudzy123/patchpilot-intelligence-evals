"""Effective historical-integrity controls.

Payload and evidence identities are compared by digest. Host write bits are
recorded and never decide pass or fail. This module does not chmod, move, or
delete a historical artifact.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text

POLICY_SCHEMA = "historical-integrity-policy"


class IntegrityError(ValueError):
    """A historical-integrity check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def manifest_digest(rows: Sequence[Mapping[str, Any]]) -> str:
    """Digest a payload or evidence manifest. Paths are relative identities."""
    canon = [
        {"bytes": int(row["bytes"]), "path": str(row["path"]), "sha256": str(row["sha256"])}
        for row in rows
    ]
    canon.sort(key=lambda item: str(item["path"]))
    return sha256_text(canonical_dumps(canon))


def manifests_unchanged(
    before: Sequence[Mapping[str, Any]],
    after: Sequence[Mapping[str, Any]],
) -> bool:
    """Return whether two manifests name the same bytes."""
    return manifest_digest(before) == manifest_digest(after)


def evidence_matches(
    rows: Sequence[Mapping[str, str]],
    expected: Mapping[str, str],
) -> bool:
    """Require every named seal, journal, receipt, or rejection digest."""
    observed = {str(row["name"]): str(row["digest"]) for row in rows}
    return observed == dict(expected)


def evaluate_mounts(
    mounts: Sequence[Mapping[str, Any]],
    *,
    reuse_runtime: bool,
) -> str:
    """Allow a read-only runtime mount only when reuse is selected."""
    runtime_seen = False
    for mount in mounts:
        kind = str(mount["class"])
        read_only = mount["readOnly"] is True
        if kind == "historical-candidate":
            return "historical-candidate-mounted"
        if kind == "retained-runtime":
            runtime_seen = True
            if not reuse_runtime:
                return "runtime-mounted-without-reuse"
            if not read_only:
                return "runtime-not-read-only"
        elif not read_only and kind != "attempt-root":
            return "unexpected-writable-mount"
    if reuse_runtime and not runtime_seen:
        return "runtime-read-only-missing"
    return "ok"


def historical_write_denied(authorities: Sequence[Mapping[str, Any]]) -> bool:
    """Acquisition code holds no writable descriptor for a historical root."""
    for row in authorities:
        if str(row["scope"]) == "historical" and row["writable"] is True:
            return False
    return True


def directory_identity(path: Path) -> tuple[int, int]:
    """Return the device and inode of a directory. This does not change mode."""
    if not path.is_dir() or path.is_symlink():
        raise IntegrityError("cleanup-root")
    stat = path.stat()
    return (stat.st_dev, stat.st_ino)


def cleanup_confined(root: Path, candidate: Path) -> bool:
    """Bind cleanup to one opened directory and reject traversal outside it."""
    try:
        root_identity = directory_identity(root)
        resolved_root = root.resolve()
        resolved = candidate.resolve()
        resolved.relative_to(resolved_root)
    except (IntegrityError, OSError, ValueError):
        return False
    if directory_identity(resolved_root) != root_identity:
        return False
    if resolved == resolved_root:
        return True
    current = resolved if resolved.is_dir() else resolved.parent
    while current != resolved_root:
        if current.is_symlink():
            return False
        parent = current.parent
        if parent == current:
            return False
        current = parent
    return True


def observe_write_bits(modes: Sequence[int]) -> dict[str, Any]:
    """Count write bits. The count is not a pass or fail criterion."""
    writable = sum(1 for mode in modes if mode & 0o222)
    return {
        "passFailCriterion": False,
        "role": "observation-only",
        "writableEntries": writable,
    }


def policy_body() -> dict[str, Any]:
    """Return the sealed policy before its digest is added."""
    return {
        "chmodProhibited": True,
        "controls": {
            "cleanupScope": "opened-attempt-directory-identity",
            "evidenceIntegrity": "validate-sealed-identities",
            "historicalCandidateMounted": False,
            "historicalWriteAuthority": False,
            "hostPermissionRole": "observation-only",
            "payloadIntegrity": "recompute-and-compare-manifests",
            "retainedRuntimeMount": "read-only-only-if-reuse-selected",
        },
        "historicalMutation": False,
        "hostWriteBitsArePassFail": False,
        "recordKind": "historical-integrity-policy",
        "schemaVersion": "1.0.0",
    }


def seal_policy() -> dict[str, Any]:
    """Bind the policy digest over the body."""
    document = policy_body()
    document["policyDigest"] = sha256_text(canonical_dumps(document))
    return document


def require_policy(document: Mapping[str, Any]) -> None:
    """Require the committed policy to match the sealed body."""
    if document.get("hostWriteBitsArePassFail") is not False:
        raise IntegrityError("write-bits")
    mutated = document.get("historicalMutation") is not False
    chmod_allowed = document.get("chmodProhibited") is not True
    if mutated or chmod_allowed:
        raise IntegrityError("mutation")
    payload = {key: value for key, value in document.items() if key != "policyDigest"}
    digest = sha256_text(canonical_dumps(payload))
    if payload != policy_body() or document.get("policyDigest") != digest:
        raise IntegrityError("policy-drift")
