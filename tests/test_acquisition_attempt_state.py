"""State-machine tests. No attempt root is created."""

from __future__ import annotations

import pytest

from patchpilot_intelligence_evals.acquisition_attempt_state import (
    FAILURE_STATES,
    SUCCESS_STATES,
    StateError,
    accept_complete_file,
    append_transition,
    build_attempt_state,
    derive_attempt_id,
    load_attempt_state,
    recover,
    register_attempt,
    transition,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.smollm3_acquisition_plan import assemble_plan


def test_template_issues_no_attempt() -> None:
    document = load_attempt_state()
    assert document == build_attempt_state()
    assert document["attemptIssued"] is False
    assert document["attemptId"] == "not-issued"
    assert document["currentState"] == "not-issued"
    assert document["evidenceLog"] == []
    assert document["externalRootCreated"] is False
    assert document["planDigest"] == assemble_plan()["planDigest"]
    assert main(["acquisition-attempt-state-validation"]) == 0


def test_transitions_are_monotonic_and_overwrite_protected() -> None:
    log: list[dict[str, object]] = []
    current = SUCCESS_STATES[0]
    for nxt in SUCCESS_STATES[1:]:
        log = append_transition(log, current, nxt)
        current = nxt
    assert current == "promoted"
    assert log[-1]["sequence"] == len(SUCCESS_STATES) - 1
    with pytest.raises(StateError) as skipped:
        transition("planned", "approved")
    assert skipped.value.code == "prohibited-transition"
    with pytest.raises(StateError) as backward:
        transition("approved", "planned")
    assert backward.value.code == "prohibited-transition"
    with pytest.raises(StateError) as repeated:
        append_transition(log[:1], "planned", "awaiting-operator-approval")
    assert repeated.value.code == "monotonic"
    withheld = transition("awaiting-operator-approval", "approval-withheld")
    assert withheld == "approval-withheld"
    with pytest.raises(StateError):
        transition("approval-withheld", "approved")
    assert "cleanup-required" in FAILURE_STATES


def test_attempt_reuse_partial_files_and_recovery() -> None:
    digest = assemble_plan()["planDigest"]
    first = derive_attempt_id(digest, "a" * 32)
    second = derive_attempt_id(digest, "b" * 32)
    assert first != second
    assert assemble_plan()["planDigest"] == digest
    consumed = register_attempt(set(), first)
    with pytest.raises(StateError) as reused:
        register_attempt(consumed, first)
    assert reused.value.code == "attempt-reuse"
    with pytest.raises(StateError) as partial:
        accept_complete_file(complete=False, actual_bytes=4, expected_bytes=4)
    assert partial.value.code == "partial-file"
    accept_complete_file(complete=True, actual_bytes=4, expected_bytes=4)
    interrupted = recover("verifying", evidence_complete=False, ambiguous=False)
    assert interrupted["promote"] is False
    assert interrupted["action"] == "reject-incomplete"
    ambiguous = recover("sealed", evidence_complete=True, ambiguous=True)
    assert ambiguous == {"action": "operator-review", "continue": False, "promote": False}
    for state in SUCCESS_STATES + FAILURE_STATES:
        decision = recover(state, evidence_complete=True, ambiguous=False)
        assert decision["promote"] is False
