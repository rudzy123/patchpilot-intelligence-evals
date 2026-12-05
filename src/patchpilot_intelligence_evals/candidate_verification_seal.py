"""Verification seal contract.

A seal can be built in memory for a complete synthetic input. This module does
not seal a transferred artifact, and the committed template is not issued.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.no_run_graph_inspection import (
    InspectionError,
    inspection_digest,
)
from patchpilot_intelligence_evals.no_run_load_proof import LoadProofError, load_proof_digest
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

SCHEMA_NAME = "candidate-verification-seal"
_RECORD = Path("candidates/templates/candidate-verification-seal-template.json")
_HEX = set("0123456789abcdef")


class SealError(ValueError):
    """A verification seal failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def seal_schema() -> dict[str, Any]:
    """Return the closed schema for the not-issued seal template."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 candidate verification seal template", assemble_seal_template()
    )


def assemble_seal_template() -> dict[str, Any]:
    """Return the seal contract. No seal has been issued."""
    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "externalRootCreated": False,
            "planDigest": plan["planDigest"],
            "requiredBefore": plan["sealPolicy"]["requiredBefore"],
            "schemaVersion": SCHEMA_VERSION,
            "sealDigest": "not-issued",
            "sealStatus": "not-issued",
            "sessionId": SESSION_ID,
        },
        "identityDigest",
    )


def build_seal_template() -> dict[str, Any]:
    """Validate the not-issued template."""
    document = assemble_seal_template()
    if document["sealStatus"] != "not-issued" or document["sealDigest"] != "not-issued":
        raise SealError("seal")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise SealError("schema") from exc
    return document


def load_seal_template(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_seal_template():
        raise SealError("record-drift")
    return cast(dict[str, Any], loaded)


def build_synthetic_seal(
    *,
    attempt_id: str,
    file_digests: dict[str, str],
    inspection: dict[str, Any],
    load_proof: dict[str, Any],
    cleanup_passed: bool,
    evidence_written: bool,
) -> dict[str, Any]:
    """Seal a complete in-memory input. This does not write an artifact seal."""
    plan = assemble_plan()
    if not cleanup_passed or not evidence_written:
        raise SealError("incomplete")
    if len(attempt_id) != 64 or any(character not in _HEX for character in attempt_id):
        raise SealError("attempt")
    _require_file_digests(file_digests)
    try:
        graph_digest = inspection_digest(inspection)
        proof_digest = load_proof_digest(load_proof)
    except (InspectionError, LoadProofError) as exc:
        raise SealError(exc.code) from exc
    body = {
        "attemptId": attempt_id,
        "authority": frozen_authority(),
        "cleanupPassed": True,
        "evidenceWritten": True,
        "fileDigests": dict(sorted(file_digests.items())),
        "graphInspectionDigest": graph_digest,
        "loadProofDigest": proof_digest,
        "planDigest": plan["planDigest"],
        "protocolDigest": plan["protocol"]["protocolDigest"],
        "runInvoked": False,
    }
    body["sealDigest"] = sha256_text(canonical_dumps(body))
    return body


def _require_file_digests(file_digests: dict[str, str]) -> None:
    expected = required_files()
    if set(file_digests) != {str(item["path"]) for item in expected}:
        raise SealError("inventory")
    for item in expected:
        digest = file_digests[str(item["path"])]
        if len(digest) != 64 or any(character not in _HEX for character in digest):
            raise SealError("local-digest")
        if item["expectedLocalSha256"] is not None and digest != item["expectedLocalSha256"]:
            raise SealError("upstream-identity")
