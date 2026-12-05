"""Load-proof guard tests. No session is created and Run is not called."""

from __future__ import annotations

import pytest

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.hardened_load_proof import LOAD_LIMITS
from patchpilot_intelligence_evals.no_run_load_proof import (
    LoadProofError,
    authorize_operation,
    build_load_proof,
    execute_load_proof,
    load_load_proof,
    load_proof_digest,
)


def _proof() -> dict[str, object]:
    return {
        "operation": "create-session",
        "passed": True,
        "provider": "CPUExecutionProvider",
        "runInvoked": False,
        "runtimeVersion": "v1.31.1",
    }


def test_template_is_not_performed() -> None:
    document = load_load_proof()
    assert document == build_load_proof()
    policy = document["loadProofPolicy"]
    assert document["status"] == "not-performed"
    assert document["executed"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert policy["run"] == "mechanically-prohibited"
    assert policy["provider"] == "CPUExecutionProvider"
    assert policy["runtimeVersion"] == "v1.31.1"
    assert policy["networkDenial"] == "bubblewrap-network-namespace"
    assert policy["dependencyClosure"] == "exact"
    assert policy["memoryMaxBytes"] == LOAD_LIMITS.memory_max_bytes
    assert policy["addressSpaceBytes"] == LOAD_LIMITS.address_space_bytes
    assert policy["tasksMax"] == LOAD_LIMITS.tasks_max
    assert policy["cpuSeconds"] == LOAD_LIMITS.cpu_seconds
    assert policy["wallClockSeconds"] == 900
    assert policy["stdoutBytes"] == LOAD_LIMITS.stdout_bytes
    assert policy["stderrBytes"] == LOAD_LIMITS.stderr_bytes
    assert policy["sessionCreationEstablishesInference"] is False
    assert policy["sessionCreationEstablishesSelection"] is False
    assert policy["seccompClaimed"] is False
    assert main(["no-run-load-proof-validation"]) == 0


def test_run_is_mechanically_prohibited() -> None:
    assert authorize_operation("create-session") == "session-creation-only"
    for name in ("Run", "run", "Session.Run", "InferenceSession.run"):
        with pytest.raises(LoadProofError) as caught:
            authorize_operation(name)
        assert caught.value.code == "run-prohibited"
    with pytest.raises(LoadProofError) as blocked:
        execute_load_proof()
    assert blocked.value.code == "not-authorized"
    digest = load_proof_digest(_proof())
    assert load_proof_digest(_proof()) == digest
    failed = _proof()
    failed["runInvoked"] = True
    with pytest.raises(LoadProofError):
        load_proof_digest(failed)
