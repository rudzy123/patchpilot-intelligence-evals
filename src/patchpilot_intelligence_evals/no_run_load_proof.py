"""No-Run load-proof contract.

Session creation is described and mechanically guarded. This module does not
create a session or call Run.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    SCHEMA_VERSION,
    SESSION_ID,
    assemble_plan,
    closed_const_schema,
    frozen_authority,
    seal_document,
)

SCHEMA_NAME = "no-run-load-proof"
_RECORD = Path("candidates/templates/no-run-load-proof-template.json")


class LoadProofError(ValueError):
    """A load-proof check failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def load_proof_schema() -> dict[str, Any]:
    """Return the closed schema for the not-performed load-proof template."""
    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 no-Run load proof template", assemble_load_proof()
    )


def assemble_load_proof() -> dict[str, Any]:
    """Return the load-proof contract. Nothing has been executed."""
    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "executed": False,
            "externalRootCreated": False,
            "loadProofPolicy": plan["loadProofPolicy"],
            "planDigest": plan["planDigest"],
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "status": "not-performed",
        },
        "identityDigest",
    )


def build_load_proof() -> dict[str, Any]:
    """Validate the template."""
    document = assemble_load_proof()
    if document["status"] != "not-performed" or document["executed"] is not False:
        raise LoadProofError("load-proof")
    if document["runInvoked"] is not False or document["modelSessionCreated"] is not False:
        raise LoadProofError("run")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise LoadProofError("schema") from exc
    return document


def load_load_proof(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_load_proof():
        raise LoadProofError("record-drift")
    return cast(dict[str, Any], loaded)


def authorize_operation(name: str) -> str:
    """Allow only a later session-creation token. Run is rejected."""
    lowered = name.lower()
    if lowered == "run" or lowered.endswith(".run"):
        raise LoadProofError("run-prohibited")
    if name != "create-session":
        raise LoadProofError("operation")
    return "session-creation-only"


def execute_load_proof() -> None:
    """Load proof execution is outside this Session."""
    raise LoadProofError("not-authorized")


def load_proof_digest(proof: dict[str, Any]) -> str:
    """Digest a session-creation proof that did not call Run."""
    if proof.get("passed") is not True or proof.get("runInvoked") is not False:
        raise LoadProofError("load-proof")
    if authorize_operation(str(proof.get("operation"))) != "session-creation-only":
        raise LoadProofError("operation")
    if proof.get("provider") != "CPUExecutionProvider" or proof.get("runtimeVersion") != "v1.31.1":
        raise LoadProofError("runtime")
    return sha256_text(canonical_dumps(proof))
