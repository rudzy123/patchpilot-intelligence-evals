"""Candidate-neutral acquisition descriptor.

The descriptor names file roles, graph paths, and provider bindings. It does
not embed an attempt id, host path, or plan digest.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from patchpilot_intelligence_evals.verification_seal import check_relative_name

CPU_PROVIDER = "CPUExecutionProvider"
RUN_POLICY = "mechanically-prohibited"


class DescriptorError(ValueError):
    """A candidate descriptor failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def validate_descriptor(document: Mapping[str, Any]) -> dict[str, Any]:
    """Return a validated descriptor. GPU providers and Run are rejected."""
    required = (
        "candidateFiles",
        "candidateId",
        "externalDataPaths",
        "graphPath",
        "provider",
        "run",
        "runtimeArchiveName",
        "runtimeFiles",
        "runtimeLibraryName",
    )
    if any(key not in document for key in required):
        raise DescriptorError("descriptor")
    if document.get("provider") != CPU_PROVIDER:
        raise DescriptorError("provider-unresolved")
    if document.get("run") != RUN_POLICY:
        raise DescriptorError("load-proof")
    candidate_id = document.get("candidateId")
    if not isinstance(candidate_id, str) or not candidate_id:
        raise DescriptorError("descriptor")
    graph_path = _relative(document.get("graphPath"))
    external = document.get("externalDataPaths")
    if not isinstance(external, list) or not external:
        raise DescriptorError("descriptor")
    external_paths = [_relative(item) for item in external]
    candidate_files = _files(document.get("candidateFiles"), "candidate")
    runtime_files = _files(document.get("runtimeFiles"), "runtime")
    names = {str(row["path"]) for row in candidate_files}
    if graph_path not in names:
        raise DescriptorError("descriptor")
    if any(path not in names for path in external_paths):
        raise DescriptorError("descriptor")
    archive = document.get("runtimeArchiveName")
    library = document.get("runtimeLibraryName")
    if not isinstance(archive, str) or not isinstance(library, str):
        raise DescriptorError("descriptor")
    _relative(archive)
    _relative(library)
    return {
        "candidateFiles": candidate_files,
        "candidateId": candidate_id,
        "externalDataPaths": external_paths,
        "graphPath": graph_path,
        "provider": CPU_PROVIDER,
        "run": RUN_POLICY,
        "runtimeArchiveName": archive,
        "runtimeFiles": runtime_files,
        "runtimeLibraryName": library,
    }


def _files(value: object, role: str) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not value:
        raise DescriptorError("descriptor")
    rows: list[dict[str, Any]] = []
    seen: list[str] = []
    for item in value:
        if not isinstance(item, Mapping):
            raise DescriptorError("descriptor")
        path = _relative(item.get("path"))
        if path in seen:
            raise DescriptorError("inventory-mismatch")
        seen.append(path)
        expected = item.get("expectedBytes")
        digest = item.get("expectedSha256")
        source = item.get("sourceUrl")
        if isinstance(expected, bool) or not isinstance(expected, int) or expected < 1:
            raise DescriptorError("descriptor")
        if not isinstance(digest, str) or len(digest) != 64:
            raise DescriptorError("descriptor")
        if role == "candidate" and (
            not isinstance(source, str) or not source.startswith("https://")
        ):
            raise DescriptorError("descriptor")
        rows.append(
            {
                "expectedBytes": expected,
                "expectedLocalSha256": digest,
                "expectedSha256": digest,
                "localSha256Required": True,
                "path": path,
                "role": role,
                "sourceUrl": source if isinstance(source, str) else None,
                "upstreamIdentity": "sha256",
            }
        )
    return rows


def _relative(value: object) -> str:
    try:
        return check_relative_name(value)
    except Exception as exc:
        raise DescriptorError("inventory-mismatch") from exc


def descriptor_paths(rows: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:
    """Return descriptor paths in caller order."""
    return tuple(str(row["path"]) for row in rows)
