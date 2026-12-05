"""Attempt-state machine for a later SmolLM3 acquisition.

This module does not create an attempt root, transfer a payload, or call Run.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, cast

from patchpilot_intelligence_evals.corpus import sha256_text
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate

SCHEMA_NAME = "acquisition-attempt-state"
_RECORD = Path("candidates/templates/acquisition-attempt-state-template.json")
_ATTEMPT_ID = re.compile(r"^[0-9a-f]{64}$")
_ENTROPY = re.compile(r"^[A-Za-z0-9]{32,128}$")

SUCCESS_STATES: tuple[str, ...] = (
    "planned",
    "awaiting-operator-approval",
    "approved",
    "transferring",
    "transferred",
    "verifying",
    "verified-unsealed",
    "inspecting",
    "load-proof-pending",
    "load-proof-passed",
    "sealed",
    "promotion-ready",
    "promoted",
)
FAILURE_STATES: tuple[str, ...] = (
    "approval-withheld",
    "preflight-failed",
    "transfer-rejected",
    "size-mismatch",
    "upstream-identity-mismatch",
    "local-digest-mismatch",
    "inventory-mismatch",
    "external-data-escape",
    "inspection-failed",
    "custom-operator-unresolved",
    "provider-unresolved",
    "load-proof-failed",
    "seal-failed",
    "promotion-failed",
    "cleanup-required",
)
FAILURE_SOURCES: dict[str, tuple[str, ...]] = {
    "approval-withheld": ("awaiting-operator-approval",),
    "preflight-failed": ("approved",),
    "transfer-rejected": ("transferring",),
    "size-mismatch": ("transferring", "verifying"),
    "upstream-identity-mismatch": ("verifying",),
    "local-digest-mismatch": ("verifying",),
    "inventory-mismatch": ("verifying",),
    "external-data-escape": ("inspecting",),
    "inspection-failed": ("inspecting",),
    "custom-operator-unresolved": ("inspecting",),
    "provider-unresolved": ("inspecting",),
    "load-proof-failed": ("load-proof-pending",),
    "seal-failed": ("load-proof-passed",),
    "promotion-failed": ("promotion-ready",),
    "cleanup-required": (
        "transferring",
        "transferred",
        "verifying",
        "verified-unsealed",
        "inspecting",
        "load-proof-pending",
        "load-proof-passed",
        "sealed",
        "promotion-ready",
    ),
}
_RECOVERY_ACTION = {
    "planned": "remain-planned",
    "awaiting-operator-approval": "remain-awaiting-approval",
    "approved": "recheck-preflight-before-transfer",
    "transferring": "reject-partial-file-and-require-new-attempt",
    "transferred": "reverify-digests-before-continuing",
    "verifying": "reject-incomplete-verification",
    "verified-unsealed": "require-inspection-before-session",
    "inspecting": "require-complete-inspection",
    "load-proof-pending": "do-not-infer-pass-from-presence",
    "load-proof-passed": "require-complete-reseal-before-promotion",
    "sealed": "promote-only-after-valid-seal",
    "promotion-ready": "rename-only-when-destination-absent",
    "promoted": "terminal-success-retain-artifacts",
}
_FAILURE_ACTION = "preserve-evidence-and-require-operator-review"


class StateError(ValueError):
    """An attempt transition failed closed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def transition_table() -> tuple[tuple[str, str], ...]:
    """Return the only legal edges. Failure states are terminal."""
    forward = tuple(
        (SUCCESS_STATES[index], SUCCESS_STATES[index + 1])
        for index in range(len(SUCCESS_STATES) - 1)
    )
    failures = tuple(
        (source, failure) for failure, sources in FAILURE_SOURCES.items() for source in sources
    )
    return forward + failures


def transition_rows() -> list[dict[str, str]]:
    """Return the transition table in canonical plan order."""
    return [{"from": source, "to": destination} for source, destination in transition_table()]


def recovery_rows() -> list[dict[str, Any]]:
    """Return one recovery rule for every success and failure state."""
    rows: list[dict[str, Any]] = []
    for state in SUCCESS_STATES + FAILURE_STATES:
        rows.append(
            {
                "action": _RECOVERY_ACTION.get(state, _FAILURE_ACTION),
                "inferSuccessFromPresence": False,
                "operatorReviewWhenAmbiguous": True,
                "promoteFromRecovery": False,
                "reuseConsumedAttempt": False,
                "state": state,
            }
        )
    return rows


def transition(current: str, nxt: str) -> str:
    """Accept one monotonic edge and reject every other pair."""
    if (current, nxt) not in transition_table():
        raise StateError("prohibited-transition")
    return nxt


def append_transition(log: list[dict[str, Any]], current: str, nxt: str) -> list[dict[str, Any]]:
    """Append one edge. Sequence numbers and visited states cannot be reused."""
    destination = transition(current, nxt)
    if log and (log[-1]["to"] != current or log[-1]["sequence"] != len(log)):
        raise StateError("monotonic")
    used = {item["from"] for item in log} | {item["to"] for item in log}
    if destination in used:
        raise StateError("overwrite")
    event = {"from": current, "sequence": len(log) + 1, "to": destination}
    if any(item["sequence"] == event["sequence"] for item in log):
        raise StateError("overwrite")
    return [*log, event]


def derive_attempt_id(plan_digest: str, entropy: str) -> str:
    """Derive an attempt id. The plan digest does not include the entropy."""
    if not _ATTEMPT_ID.fullmatch(plan_digest) or not _ENTROPY.fullmatch(entropy):
        raise StateError("entropy")
    return sha256_text(f"{plan_digest}:{entropy}")


def register_attempt(consumed: set[str], attempt_id: str) -> set[str]:
    """Record one attempt id. A consumed id cannot be registered again."""
    if not _ATTEMPT_ID.fullmatch(attempt_id) or attempt_id in consumed:
        raise StateError("attempt-reuse")
    return set(consumed) | {attempt_id}


def accept_complete_file(*, complete: bool, actual_bytes: int, expected_bytes: int) -> None:
    """Reject a partial file. Resume is not authorized."""
    if not complete or actual_bytes != expected_bytes or actual_bytes < 1:
        raise StateError("partial-file")


def recover(state: str, *, evidence_complete: bool, ambiguous: bool) -> dict[str, bool | str]:
    """Choose a recovery action. Recovery never promotes and never infers success."""
    if state not in SUCCESS_STATES and state not in FAILURE_STATES:
        raise StateError("state")
    if ambiguous or state in FAILURE_STATES:
        return {"action": "operator-review", "continue": False, "promote": False}
    if not evidence_complete and state not in {"planned", "awaiting-operator-approval"}:
        return {"action": "reject-incomplete", "continue": False, "promote": False}
    return {
        "action": _RECOVERY_ACTION[state],
        "continue": False,
        "promote": False,
    }


def attempt_state_schema() -> dict[str, Any]:
    """Return the closed schema for the not-issued attempt template."""
    from patchpilot_intelligence_evals.smollm3_acquisition_plan import closed_const_schema

    return closed_const_schema(
        SCHEMA_NAME, "SmolLM3 acquisition attempt state template", assemble_attempt_state()
    )


def assemble_attempt_state() -> dict[str, Any]:
    """Return the template. No attempt id is issued and no root is created."""
    from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
        SCHEMA_VERSION,
        SESSION_ID,
        assemble_plan,
        frozen_authority,
        seal_document,
    )

    plan = assemble_plan()
    return seal_document(
        {
            **frozen_authority(),
            "acquisitionPlanCreated": True,
            "ambiguousRecovery": "operator-review",
            "attemptId": "not-issued",
            "attemptIssued": False,
            "consumedAttemptReuse": "prohibited",
            "currentState": "not-issued",
            "evidenceLog": [],
            "externalRootCreated": False,
            "failureStates": list(FAILURE_STATES),
            "monotonic": True,
            "overwrite": "prohibited",
            "partialFile": "prohibited",
            "planDigest": plan["planDigest"],
            "recoveryPolicy": recovery_rows(),
            "schemaVersion": SCHEMA_VERSION,
            "sessionId": SESSION_ID,
            "successStates": list(SUCCESS_STATES),
            "transitions": transition_rows(),
        },
        "identityDigest",
    )


def build_attempt_state() -> dict[str, Any]:
    """Validate the committed template shape."""
    document = assemble_attempt_state()
    if document["attemptIssued"] is not False or document["attemptId"] != "not-issued":
        raise StateError("attempt")
    if document["evidenceLog"] or document["externalRootCreated"] is not False:
        raise StateError("attempt")
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise StateError("schema") from exc
    return document


def load_attempt_state(root: Path | None = None) -> dict[str, Any]:
    """Load the template and refuse drift."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_attempt_state():
        raise StateError("record-drift")
    return cast(dict[str, Any], loaded)
