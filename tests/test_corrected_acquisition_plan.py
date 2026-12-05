"""Replacement plan, checkpoint, runtime decision, and pre-approval states."""

from __future__ import annotations

import json

import pytest

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.corrected_acquisition_plan import (
    CHECKPOINT_SCHEMA,
    DISPOSITION,
    EVIDENCE_SCHEMA,
    FRESH_DECISION,
    PLAN_SCHEMA,
    POLICY_SCHEMA,
    REUSE_DECISION,
    VALIDATION,
    CorrectedPlanError,
    build_plan,
    checkpoint_schema,
    choose_runtime,
    corrected_transition,
    evidence_schema,
    load_corrected_checkpoint,
    load_corrected_plan,
    plan_schema,
    policy_schema,
    required_runtime_inputs,
    transition_table,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root

_OLD_PLAN = "908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0"
_MODULES = (
    "src/patchpilot_intelligence_evals/acquisition_route_policy.py",
    "src/patchpilot_intelligence_evals/historical_integrity.py",
    "src/patchpilot_intelligence_evals/corrected_acquisition_plan.py",
)
_HOST_MARKERS = (
    "/var/tmp",
    "/home/",
    "us.aws.cdn.hf.co",
    "huggingface.co",
    "rp-c2fe1c88f694fc1e",
    "8e2f72373f18d6f5a7ba8d6d05aff781f7c63431",
)


def test_preapproval_failure_is_legal_and_historical_name_is_unchanged() -> None:
    assert (
        corrected_transition("awaiting-operator-approval", "preflight-failed-before-approval")
        == "preflight-failed-before-approval"
    )
    assert (
        corrected_transition("awaiting-operator-approval", "retention-precondition-failed")
        == "retention-precondition-failed"
    )
    assert ("approved", "transferring") in transition_table()
    with pytest.raises(CorrectedPlanError, match="historical-state"):
        corrected_transition("awaiting-operator-approval", "preflight-failed")
    with pytest.raises(CorrectedPlanError, match="prohibited-transition"):
        corrected_transition("planned", "transferring")
    with pytest.raises(CorrectedPlanError, match="prohibited-transition"):
        corrected_transition("approved", "preflight-failed-before-approval")


def test_runtime_decision_requires_proven_durability() -> None:
    assert choose_runtime(required_runtime_inputs()) == FRESH_DECISION
    reusable = dict(required_runtime_inputs())
    reusable["ageCleanupControlled"] = True
    reusable["readOnlyVisibilityProven"] = True
    reusable["proofRequiresMutationOrUnsupportedHostChange"] = False
    assert choose_runtime(reusable) == REUSE_DECISION


def test_reusable_modules_have_no_host_constants() -> None:
    root = repo_root()
    for relative in _MODULES:
        text = (root / relative).read_text(encoding="utf-8")
        for marker in _HOST_MARKERS:
            assert marker not in text


def test_old_plan_is_consumed_without_editing_its_record() -> None:
    root = repo_root()
    disposition_path = root / "candidates/authorization/track12d-plan-disposition.json"
    old_path = root / "candidates/authorization/smollm3-acquisition-plan.json"
    disposition = json.loads(disposition_path.read_text(encoding="utf-8"))
    old = json.loads(old_path.read_text(encoding="utf-8"))
    assert disposition["planDigest"] == _OLD_PLAN
    assert disposition["status"] == "consumed"
    assert disposition["reusable"] is False
    assert disposition["historicalRecordModified"] is False
    assert old["planDigest"] == _OLD_PLAN
    assert old["planStatus"] == "awaiting-operator-approval"


def test_replacement_digest_is_reproducible_and_sensitive() -> None:
    plan = build_plan()
    assert plan["planDigest"] == build_plan()["planDigest"]
    assert plan["disposition"] == DISPOSITION
    assert plan["runtimeDurability"]["decision"] == FRESH_DECISION
    assert plan["oldPlan"]["status"] == "consumed"
    assert plan["stateMachine"]["historicalPreflightFailedReused"] is False
    text = canonical_dumps(plan)
    assert "/var/tmp" not in text
    assert "actualFreeBytes" not in text
    assert "Signature=" not in text
    payload = {key: value for key, value in plan.items() if key != "planDigest"}
    changed = dict(payload)
    changed["planVersion"] = "changed"
    assert sha256_text(canonical_dumps(changed)) != plan["planDigest"]
    assert sha256_text(canonical_dumps(payload)) == plan["planDigest"]


def test_checkpoint_awaits_approval_without_an_attempt() -> None:
    plan = load_corrected_plan()
    checkpoint = load_corrected_checkpoint()
    assert checkpoint["planDigest"] == plan["planDigest"]
    assert checkpoint["checkpointStatus"] == "awaiting-operator-approval"
    assert checkpoint["operatorApproval"] == "not-issued"
    assert checkpoint["attemptId"] == "not-issued"
    assert checkpoint["payloadTransferAuthorized"] is False
    assert checkpoint["actualFreeSpace"] == "pending"
    assert checkpoint["proposedRoots"] == "pending"
    assert checkpoint["runtimeDecision"] == FRESH_DECISION
    assert load_schema(PLAN_SCHEMA) == plan_schema()
    assert load_schema(CHECKPOINT_SCHEMA) == checkpoint_schema()
    assert load_schema(EVIDENCE_SCHEMA) == evidence_schema()
    assert load_schema(POLICY_SCHEMA) == policy_schema()
    assert VALIDATION == ("corrected-acquisition-plan-validation",)
