"""Replacement plan bound to sealed Track 12K runtime source authority."""

from __future__ import annotations

from patchpilot_intelligence_evals.restored_source_controlled_acquisition import (
    DISPOSITION,
    PLAN_SCHEMA,
    load_plan,
)
from patchpilot_intelligence_evals.schemas import repo_root

_PLAN_DIGEST = "a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e"
_SOURCE = "4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8"
_EVIDENCE_SET = "0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d"
_INVENTORY = "b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f"
_PROTOCOL = "0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd"
_MODULES = (
    "src/patchpilot_intelligence_evals/restored_source_controlled_acquisition.py",
    "src/patchpilot_intelligence_evals/restored_source_preflight.py",
)
_HOST_MARKERS = (
    "/var/tmp",
    "/home/",
    "huggingface.co",
    "github.com",
    "us.aws.cdn.hf.co",
    "release-assets.githubusercontent.com",
)


def test_plan_binds_sealed_authority_and_excludes_host_evidence() -> None:
    plan = load_plan()
    runtime = plan["runtimeSource"]
    assert plan["planDigest"] == _PLAN_DIGEST
    assert plan["disposition"] == DISPOSITION
    assert plan["recordKind"] == PLAN_SCHEMA
    assert plan["planStatus"] == "awaiting-operator-approval"
    assert runtime["sourceAuthorityDigest"] == _SOURCE
    assert runtime["authorityVersion"] == "sealed-runtime-source-authority-1.0.0"
    assert runtime["commit"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert runtime["releaseId"] == 424667771
    assert runtime["assetId"] == 679207935
    assert runtime["archiveBytes"] == 11413655
    assert runtime["releaseImmutable"] is False
    assert runtime["tagType"] == "lightweight"
    assert runtime["provider"] == "CPUExecutionProvider"
    assert plan["evidenceSetDigest"] == _EVIDENCE_SET
    assert plan["inventoryDigest"] == _INVENTORY
    assert plan["protocol"]["protocolDigest"] == _PROTOCOL
    assert plan["inventoryFileCount"] == 8
    assert plan["logicalBytes"] == 2854440223
    assert plan["operatorApproval"] == "not-issued"
    assert plan["attemptId"] == "not-issued"
    assert plan["payloadTransferAuthorized"] is False
    assert plan["acquisitionAuthorized"] is False
    assert plan["rootsCreated"] is False
    assert plan["binaryBodyBytesAccepted"] == 0
    assert plan["bodyByteOneAuthorized"] is False
    assert plan["candidateExecuted"] is False
    assert plan["empiricalScreenPassed"] is False
    assert plan["weightedScore"] is None
    assert plan["selectionOutcome"] == "no-selection"
    assert plan["calibrationStatus"] == "not-approved"
    assert plan["comparisonWinner"] is None
    assert plan["productionReady"] is False
    assert plan["runInvoked"] is False
    assert plan["ciExecutesHostPreflight"] is False
    assert plan["storagePolicy"]["actualFreeSpaceStatus"] == "pending"
    assert plan["historicalPlans"]["track12d"]["reusable"] is False
    assert plan["historicalPlans"]["track12f"]["reusableForThisSession"] is False
    assert plan["historicalPlans"]["track12gCheckpoint"]["reusable"] is False
    assert plan["historicalPlans"]["track12k"]["planDigest"] == "not-issued"
    boundary = plan["executionBoundary"]
    assert boundary["runAuthorized"] is False
    assert boundary["inferenceAuthorized"] is False
    assert boundary["tokenizationAuthorized"] is False
    assert boundary["memoryQualificationAuthorized"] is False
    assert boundary["empiricalScreenAuthorized"] is False
    assert boundary["octetStreamAuthorized"] is False
    assert boundary["graphLoadAuthorized"] is False
    text = (repo_root() / "candidates/authorization" / f"{PLAN_SCHEMA}.json").read_text(
        encoding="utf-8"
    )
    assert "actualFreeBytes" not in text
    assert "Signature=" not in text
    assert "?" not in text


def test_plan_modules_have_no_host_constants() -> None:
    root = repo_root()
    for relative in _MODULES:
        text = (root / relative).read_text(encoding="utf-8")
        for marker in _HOST_MARKERS:
            assert marker not in text
