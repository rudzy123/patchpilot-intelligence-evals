"""Order-independent candidate inventory verification.

Inventory equality is equality of exact normalized relative paths and the
file attributes bound to those paths. Directory enumeration order, transfer
order, and plan-list order are not identity. Canonical bytes are sorted only
for the existing inventory-identity digest.

The verifier reads caller-supplied trees. It does not transfer a payload,
open a preserved attempt root, load a graph, create a session, or call Run.
"""

from __future__ import annotations

import hashlib
import os
import re
import stat
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.verification_seal import (
    SealError,
    check_relative_name,
    classify_mode,
    inventory_identity,
)

CONTRACT_VERSION = "candidate-inventory-canonicalization-1.0.0"
DISPOSITION = "inventory-canonicalization-contract-corrected"
REVIEW_STATUS = "pending-principal-architect-review"
MEMBERSHIP_PASSED = "inventory-membership-passed"
MEMBERSHIP_FAILED = "inventory-membership-failed"
COMPLETE_PASSED = "complete-inventory-verification-passed"
COMPLETE_FAILED = "complete-inventory-verification-failed"
TRACK12N_ATTEMPT_ID = "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"
TRACK12N_PLAN_DIGEST = "bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1"
TRACK12N_CHECKPOINT_DIGEST = "082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39"
TRACK12N_REVIEW_DIGEST = "92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35"
_DIGEST = re.compile(r"^[0-9a-f]{64}$")
_UPSTREAM = frozenset({"sha256", "canonical-template-digest", "unavailable"})
_CHUNK = 65536
_DOMAIN_MAX = 2**63 - 1
_PRIORITY = (
    "non-utf8-path",
    "absolute-path",
    "path-traversal",
    "duplicate-expected-path",
    "duplicate-observed-path",
    "case-collision",
    "unsupported-name",
    "symlink",
    "dangling-symlink",
    "fifo",
    "socket",
    "device-file",
    "special-file",
    "hard-link-uniqueness",
    "directory",
    "unexpected-path",
    "missing-path",
    "inventory-mismatch",
    "integer-overflow",
    "size-mismatch",
    "template-mismatch",
    "upstream-identity-mismatch",
    "local-digest-mismatch",
    "mutated-during-verification",
)
_EXECUTOR_CODES = {
    "absolute-path": "inventory-mismatch",
    "case-collision": "inventory-mismatch",
    "dangling-symlink": "unexpected-file",
    "device-file": "unexpected-file",
    "directory": "unexpected-file",
    "duplicate-expected-path": "inventory-mismatch",
    "duplicate-observed-path": "inventory-mismatch",
    "fifo": "unexpected-file",
    "hard-link-uniqueness": "unexpected-file",
    "integer-overflow": "inventory-mismatch",
    "inventory-mismatch": "inventory-mismatch",
    "local-digest-mismatch": "local-digest-mismatch",
    "missing-path": "inventory-mismatch",
    "mutated-during-verification": "inventory-mismatch",
    "non-utf8-path": "inventory-mismatch",
    "path-traversal": "inventory-mismatch",
    "size-mismatch": "size-mismatch",
    "socket": "unexpected-file",
    "special-file": "unexpected-file",
    "symlink": "unexpected-file",
    "template-mismatch": "upstream-identity-mismatch",
    "unexpected-path": "unexpected-file",
    "unsupported-name": "unexpected-file",
    "upstream-identity-mismatch": "upstream-identity-mismatch",
}


class InventoryVerificationError(ValueError):
    """An inventory gate failed closed. The message is a code."""

    def __init__(
        self,
        code: str,
        *,
        missing: tuple[str, ...] = (),
        unexpected: tuple[str, ...] = (),
        paths: tuple[str, ...] = (),
        membership_status: str = MEMBERSHIP_FAILED,
        complete_status: str = COMPLETE_FAILED,
    ) -> None:
        super().__init__(code)
        self.code = code
        self.missing = missing
        self.unexpected = unexpected
        self.paths = paths
        self.membership_status = membership_status
        self.complete_status = complete_status


@dataclass(frozen=True)
class InventoryVerification:
    """A closed inventory. Both gates passed, and evidence is canonically ordered."""

    membership_status: str
    complete_status: str
    logical_bytes: int
    files: tuple[dict[str, Any], ...]
    canonical_evidence: str
    evidence_digest: str


@dataclass(frozen=True)
class _ExpectedFile:
    path: str
    expected_bytes: int
    upstream_identity: str
    upstream_sha256: str | None
    local_sha256: str | None


@dataclass(frozen=True)
class _ObservedFile:
    path: str
    device: int
    inode: int
    size: int


@dataclass(frozen=True)
class _Hazard:
    code: str
    path: str


def contract_document() -> dict[str, Any]:
    """Return the versioned correction contract. It does not authorize an attempt."""
    return {
        "acquisitionAuthorized": False,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "canonicalDigestContract": "inventory-identity",
        "canonicalSerialization": "sorted-by-exact-normalized-relative-path",
        "comparisonWinner": None,
        "completeStatus": COMPLETE_PASSED,
        "consumedAttemptReuseAuthorized": False,
        "contractVersion": CONTRACT_VERSION,
        "disposition": DISPOSITION,
        "duplicateDetection": "before-maps-and-sets",
        "empiricalScreenPassed": False,
        "enumerationOrderIsIdentity": False,
        "equality": "normalized-relative-path-and-bound-file-attributes",
        "freshOperatorCheckpointRequired": True,
        "freshPlanRequired": True,
        "historicalDigestMigration": "prohibited",
        "historicalInventoryGate": "failed",
        "membershipStatus": MEMBERSHIP_PASSED,
        "newAcquisitionPlanCreated": False,
        "newAttemptIssued": False,
        "operatorApproval": "not-issued",
        "pathContract": "verification-seal.check_relative_name",
        "payloadTransferAuthorized": False,
        "preservedBytesPromotionAuthorized": False,
        "preservedBytesReadAuthorized": False,
        "productionReady": False,
        "replacementPlanDigest": "not-issued",
        "reviewStatus": REVIEW_STATUS,
        "selectionOutcome": "no-selection",
        "track12nAttemptId": TRACK12N_ATTEMPT_ID,
        "track12nCheckpointDigest": TRACK12N_CHECKPOINT_DIGEST,
        "track12nPlanDigest": TRACK12N_PLAN_DIGEST,
        "track12nReviewDigest": TRACK12N_REVIEW_DIGEST,
        "weightedScore": None,
    }


def contract_digest() -> str:
    """SHA-256 of the canonical correction contract."""
    return sha256_text(canonical_dumps(contract_document()))


def executor_failure_code(code: str) -> str:
    """Map a verifier code onto the existing acquisition failure taxonomy."""
    return _EXECUTOR_CODES.get(code, "inventory-mismatch")


def normalize_inventory_path(path: object) -> str:
    """Accept one canonical relative artifact path. Non-canonical forms are rejected."""
    try:
        return check_relative_name(path)
    except SealError as exc:
        raise InventoryVerificationError(exc.code) from exc


def reject_duplicate_paths(paths: Sequence[object], *, code: str) -> tuple[str, ...]:
    """Normalize paths and reject duplicates before any comparison map or set exists."""
    hazards, normalized = _identity_hazards(paths, duplicate_code=code)
    if hazards:
        _raise_hazard(hazards)
    return tuple(normalized)


def compare_inventory_members(
    expected: Sequence[object],
    observed: Sequence[object],
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Require equal path sets after duplicate rejection. Order is not compared."""
    expected_paths = reject_duplicate_paths(expected, code="duplicate-expected-path")
    observed_paths = reject_duplicate_paths(observed, code="duplicate-observed-path")
    missing = _sorted_difference(expected_paths, observed_paths)
    unexpected = _sorted_difference(observed_paths, expected_paths)
    if missing or unexpected:
        _raise_membership(missing, unexpected)
    return expected_paths, observed_paths


def verify_candidate_inventory(
    root: Path,
    expected_rows: Sequence[Mapping[str, Any]],
) -> InventoryVerification:
    """Verify one directory. Enumeration order cannot accept or reject a closed set."""
    expected = _parse_expected(expected_rows)
    observed, directories, hazards = _read_tree(root, tuple(item.path for item in expected))
    _raise_tree_hazards(observed, directories, expected, hazards)
    compare_inventory_members(
        [item.path for item in expected],
        [item.path for item in observed],
    )
    files = _bind_attributes(root, expected, observed)
    ordered = tuple(sorted(files, key=lambda item: str(item["relativeName"])))
    canonical = canonical_dumps(list(ordered))
    logical = sum(int(item["logicalBytes"]) for item in ordered)
    if logical > _DOMAIN_MAX:
        raise InventoryVerificationError("integer-overflow")
    return InventoryVerification(
        membership_status=MEMBERSHIP_PASSED,
        complete_status=COMPLETE_PASSED,
        logical_bytes=logical,
        files=ordered,
        canonical_evidence=canonical,
        evidence_digest=inventory_identity(list(ordered)),
    )


def verify_transferred_inventory(
    root: Path,
    plan_files: Sequence[Mapping[str, Any]],
    records: Sequence[Mapping[str, Any]],
    logical_bytes: int,
) -> InventoryVerification:
    """Close a transferred inventory. Record order is not path identity."""
    if isinstance(logical_bytes, bool) or not isinstance(logical_bytes, int):
        raise InventoryVerificationError("integer-overflow")
    if logical_bytes < 0 or logical_bytes > _DOMAIN_MAX:
        raise InventoryVerificationError("integer-overflow")
    record_paths = reject_duplicate_paths(
        [record.get("path") for record in records],
        code="duplicate-observed-path",
    )
    compare_inventory_members([item.get("path") for item in plan_files], record_paths)
    local: dict[str, str] = {}
    seen: list[str] = []
    for record in records:
        path = normalize_inventory_path(record.get("path"))
        if path in seen:
            raise InventoryVerificationError("duplicate-observed-path", paths=(path,))
        seen.append(path)
        digest = record.get("sha256")
        if not isinstance(digest, str) or _DIGEST.fullmatch(digest) is None:
            raise InventoryVerificationError("local-digest-mismatch", paths=(path,))
        local[path] = digest
    rows: list[dict[str, Any]] = []
    for item in plan_files:
        path = normalize_inventory_path(item.get("path"))
        rows.append({**dict(item), "path": path, "localSha256": local[path]})
    evidence = verify_candidate_inventory(root, rows)
    if evidence.logical_bytes != logical_bytes:
        raise InventoryVerificationError(
            "inventory-mismatch",
            membership_status=MEMBERSHIP_PASSED,
            complete_status=COMPLETE_FAILED,
        )
    return evidence


def contract_document_binds_history() -> None:
    """Refuse a contract that drops the consumed Track 12N identities."""
    document = contract_document()
    if document["track12nAttemptId"] != TRACK12N_ATTEMPT_ID:
        raise InventoryVerificationError("inventory-mismatch")
    if document["consumedAttemptReuseAuthorized"] is not False:
        raise InventoryVerificationError("inventory-mismatch")
    if document["historicalDigestMigration"] != "prohibited":
        raise InventoryVerificationError("inventory-mismatch")
    if contract_digest() != sha256_text(canonical_dumps(document)):
        raise InventoryVerificationError("inventory-mismatch")


def _parse_expected(rows: Sequence[Mapping[str, Any]]) -> tuple[_ExpectedFile, ...]:
    if not rows:
        raise InventoryVerificationError("inventory-mismatch")
    normalized = reject_duplicate_paths(
        [row.get("path", row.get("relativeName")) for row in rows],
        code="duplicate-expected-path",
    )
    parsed: list[_ExpectedFile] = []
    for row, path in zip(rows, normalized, strict=True):
        parsed.append(_expected_file(row, path))
    return tuple(parsed)


def _expected_file(row: Mapping[str, Any], path: str) -> _ExpectedFile:
    size = row.get("expectedBytes", row.get("logicalBytes"))
    if isinstance(size, bool) or not isinstance(size, int) or size < 0 or size > _DOMAIN_MAX:
        raise InventoryVerificationError("integer-overflow", paths=(path,))
    identity = row.get("upstreamIdentity")
    if identity not in _UPSTREAM:
        raise InventoryVerificationError("inventory-mismatch", paths=(path,))
    upstream = row.get("expectedLocalSha256")
    if identity == "unavailable":
        if upstream is not None:
            raise InventoryVerificationError("inventory-mismatch", paths=(path,))
        upstream_hash = None
    else:
        if not isinstance(upstream, str) or _DIGEST.fullmatch(upstream) is None:
            raise InventoryVerificationError("inventory-mismatch", paths=(path,))
        upstream_hash = upstream
    local = row.get("localSha256")
    if local is not None and (not isinstance(local, str) or _DIGEST.fullmatch(local) is None):
        raise InventoryVerificationError("local-digest-mismatch", paths=(path,))
    return _ExpectedFile(
        path=path,
        expected_bytes=size,
        upstream_identity=str(identity),
        upstream_sha256=upstream_hash,
        local_sha256=local if isinstance(local, str) else None,
    )


def _read_tree(
    root: Path,
    expected_paths: tuple[str, ...],
) -> tuple[tuple[_ObservedFile, ...], tuple[str, ...], tuple[_Hazard, ...]]:
    try:
        info = os.lstat(root)
    except FileNotFoundError as exc:
        raise InventoryVerificationError(
            "missing-path",
            missing=tuple(sorted(expected_paths)),
        ) from exc
    if stat.S_ISLNK(info.st_mode):
        raise InventoryVerificationError("symlink")
    if not stat.S_ISDIR(info.st_mode):
        raise InventoryVerificationError("special-file")
    try:
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as exc:
        raise InventoryVerificationError("symlink") from exc
    files: list[_ObservedFile] = []
    directories: list[str] = []
    hazards: list[_Hazard] = []
    try:
        _walk(root_fd, "", files, directories, hazards)
    finally:
        os.close(root_fd)
    return tuple(files), tuple(directories), tuple(hazards)


def _walk(
    dir_fd: int,
    prefix: str,
    files: list[_ObservedFile],
    directories: list[str],
    hazards: list[_Hazard],
) -> None:
    try:
        names = [name for name in os.listdir(dir_fd) if name not in {".", ".."}]
    except OSError as exc:
        raise InventoryVerificationError("special-file") from exc
    for name in names:
        relative = name if prefix == "" else f"{prefix}/{name}"
        try:
            relative.encode("utf-8")
        except UnicodeEncodeError:
            hazards.append(_Hazard("non-utf8-path", relative))
            continue
        if "\x00" in name or "/" in name or "\\" in name:
            hazards.append(_Hazard("path-traversal", relative))
            continue
        try:
            info = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
        except OSError:
            hazards.append(_Hazard("special-file", relative))
            continue
        kind = classify_mode(info.st_mode, info.st_nlink)
        if kind == "symlink":
            code = "dangling-symlink" if _dangling(dir_fd, name) else "symlink"
            hazards.append(_Hazard(code, relative))
            continue
        if kind is not None:
            hazards.append(_Hazard(kind, relative))
            continue
        if stat.S_ISDIR(info.st_mode):
            directories.append(relative)
            try:
                child = os.open(
                    name,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                    dir_fd=dir_fd,
                )
            except OSError:
                hazards.append(_Hazard("symlink", relative))
                continue
            try:
                _walk(child, relative, files, directories, hazards)
            finally:
                os.close(child)
            continue
        files.append(
            _ObservedFile(
                path=relative,
                device=info.st_dev,
                inode=info.st_ino,
                size=info.st_size,
            )
        )


def _dangling(dir_fd: int, name: str) -> bool:
    try:
        os.stat(name, dir_fd=dir_fd, follow_symlinks=True)
    except OSError:
        return True
    return False


def _raise_tree_hazards(
    observed: Sequence[_ObservedFile],
    directories: Sequence[str],
    expected: Sequence[_ExpectedFile],
    walk_hazards: Sequence[_Hazard],
) -> None:
    hazards: list[_Hazard] = list(walk_hazards)
    seen_inodes: list[tuple[int, int]] = []
    for item in observed:
        identity = (item.device, item.inode)
        if identity in seen_inodes:
            hazards.append(_Hazard("hard-link-uniqueness", item.path))
        else:
            seen_inodes.append(identity)
    allowed = _directory_prefixes(tuple(item.path for item in expected))
    for directory in directories:
        if directory not in allowed:
            hazards.append(_Hazard("directory", directory))
    path_hazards, _normalized = _identity_hazards(
        [item.path for item in observed],
        duplicate_code="duplicate-observed-path",
    )
    hazards.extend(path_hazards)
    if hazards:
        _raise_hazard(hazards)


def _directory_prefixes(paths: Sequence[str]) -> list[str]:
    allowed: list[str] = []
    for path in paths:
        parts = str(path).split("/")
        for index in range(1, len(parts)):
            prefix = "/".join(parts[:index])
            if prefix not in allowed:
                allowed.append(prefix)
    return allowed


def _bind_attributes(
    root: Path,
    expected: Sequence[_ExpectedFile],
    observed: Sequence[_ObservedFile],
) -> list[dict[str, Any]]:
    by_path = {item.path: item for item in observed}
    files: list[dict[str, Any]] = []
    try:
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as exc:
        raise InventoryVerificationError("symlink") from exc
    try:
        for item in expected:
            current = by_path[item.path]
            files.append(_hash_expected(root_fd, item, current))
    finally:
        os.close(root_fd)
    return files


def _hash_expected(root_fd: int, item: _ExpectedFile, observed: _ObservedFile) -> dict[str, Any]:
    fd = _open_regular(root_fd, item.path)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or stat.S_ISLNK(before.st_mode):
            raise InventoryVerificationError("special-file", paths=(item.path,))
        if before.st_nlink != 1:
            raise InventoryVerificationError(
                "hard-link-uniqueness",
                paths=(item.path,),
                membership_status=MEMBERSHIP_PASSED,
            )
        if (before.st_dev, before.st_ino, before.st_size) != (
            observed.device,
            observed.inode,
            observed.size,
        ):
            raise InventoryVerificationError(
                "mutated-during-verification",
                paths=(item.path,),
                membership_status=MEMBERSHIP_PASSED,
            )
        if before.st_size != item.expected_bytes:
            raise InventoryVerificationError(
                "size-mismatch",
                paths=(item.path,),
                membership_status=MEMBERSHIP_PASSED,
            )
        digest = _stream_sha256(fd)
        after = os.fstat(fd)
        if (before.st_size, before.st_ino, before.st_dev, before.st_nlink) != (
            after.st_size,
            after.st_ino,
            after.st_dev,
            after.st_nlink,
        ):
            raise InventoryVerificationError(
                "mutated-during-verification",
                paths=(item.path,),
                membership_status=MEMBERSHIP_PASSED,
            )
    finally:
        os.close(fd)
    _require_digest(item, digest)
    return {
        "logicalBytes": item.expected_bytes,
        "relativeName": item.path,
        "sha256": digest,
    }


def _require_digest(item: _ExpectedFile, digest: str) -> None:
    if item.upstream_identity == "canonical-template-digest" and digest != item.upstream_sha256:
        raise InventoryVerificationError(
            "template-mismatch",
            paths=(item.path,),
            membership_status=MEMBERSHIP_PASSED,
        )
    if item.upstream_identity == "sha256" and digest != item.upstream_sha256:
        raise InventoryVerificationError(
            "upstream-identity-mismatch",
            paths=(item.path,),
            membership_status=MEMBERSHIP_PASSED,
        )
    if item.local_sha256 is not None and digest != item.local_sha256:
        raise InventoryVerificationError(
            "local-digest-mismatch",
            paths=(item.path,),
            membership_status=MEMBERSHIP_PASSED,
        )


def _open_regular(root_fd: int, relative: str) -> int:
    parts = relative.split("/")
    current = root_fd
    opened: list[int] = []
    try:
        for part in parts[:-1]:
            try:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current)
            except OSError as exc:
                raise InventoryVerificationError("symlink", paths=(relative,)) from exc
            opened.append(child)
            current = child
        try:
            return os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW, dir_fd=current)
        except OSError as exc:
            raise InventoryVerificationError("symlink", paths=(relative,)) from exc
    finally:
        for descriptor in reversed(opened):
            os.close(descriptor)


def _stream_sha256(fd: int) -> str:
    digest = hashlib.sha256()
    while True:
        block = os.read(fd, _CHUNK)
        if not block:
            break
        digest.update(block)
    return digest.hexdigest()


def _identity_hazards(
    paths: Sequence[object],
    *,
    duplicate_code: str,
) -> tuple[list[_Hazard], list[str]]:
    hazards: list[_Hazard] = []
    seen: list[str] = []
    folded: list[str] = []
    normalized: list[str] = []
    for path in paths:
        try:
            name = normalize_inventory_path(path)
        except InventoryVerificationError as exc:
            hazards.append(_Hazard(exc.code, str(path)))
            continue
        if name in seen:
            hazards.append(_Hazard(duplicate_code, name))
            continue
        fold = name.casefold()
        if fold in folded:
            # Report the sorted pair. Directory order must not choose the name.
            prior = seen[folded.index(fold)]
            for member in sorted((prior, name)):
                hazards.append(_Hazard("case-collision", member))
            continue
        seen.append(name)
        folded.append(fold)
        normalized.append(name)
    return hazards, normalized


def _sorted_difference(left: Sequence[str], right: Sequence[str]) -> tuple[str, ...]:
    right_members = set(right)
    return tuple(sorted(path for path in left if path not in right_members))


def _raise_membership(missing: tuple[str, ...], unexpected: tuple[str, ...]) -> None:
    if missing and unexpected:
        code = "inventory-mismatch"
    elif missing:
        code = "missing-path"
    else:
        code = "unexpected-path"
    raise InventoryVerificationError(code, missing=missing, unexpected=unexpected)


def _raise_hazard(hazards: Sequence[_Hazard]) -> None:
    def rank(item: _Hazard) -> tuple[int, str]:
        try:
            index = _PRIORITY.index(item.code)
        except ValueError:
            index = len(_PRIORITY)
        return index, item.path

    chosen = min(hazards, key=rank)
    paths: list[str] = []
    for item in hazards:
        if item.code == chosen.code and item.path not in paths:
            paths.append(item.path)
    raise InventoryVerificationError(chosen.code, paths=tuple(sorted(paths)))
