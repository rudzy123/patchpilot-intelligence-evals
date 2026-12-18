"""Track 12O implementation-review tests. The review does not transfer a payload."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO

from patchpilot_intelligence_evals.candidate_inventory_verification import (
    CONTRACT_VERSION,
    TRACK12N_ATTEMPT_ID,
    TRACK12N_CHECKPOINT_DIGEST,
    TRACK12N_PLAN_DIGEST,
    TRACK12N_REVIEW_DIGEST,
    contract_digest,
)
from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12o_implementation_review import (
    DISPOSITION,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    SCHEMA_NAME,
    SESSION_ID,
    VERDICT,
    build_track12o_implementation_review,
    load_track12o_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12o_review_cli import VALIDATION

_REVIEW_DIGEST = "dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6"
_CONTRACT_DIGEST = "dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f"
_SCENARIOS = (
    "original-plan-order",
    "reverse-order",
    "shuffled-order",
    "reverse-directory-creation-order",
    "stable-canonical-digest",
    "duplicate-paths",
    "missing-and-unexpected-files",
    "same-count-substitution",
    "wrong-size",
    "wrong-sha256",
    "live-and-dangling-symlinks",
    "directory-symlink-escape",
    "unexpected-directory",
    "fifo",
    "socket",
    "hardlink",
    "traversal",
    "duplicate-separators",
    "dot-segments",
    "absolute-paths",
    "backslashes",
    "nul",
    "case-folded-collisions",
    "downstream-fail-closed",
    "device-node",
)


def test_accepted_review_seals_the_inventory_correction() -> None:
    document = load_track12o_implementation_review()
    assert document == build_track12o_implementation_review()
    assert document["reviewDigest"] == review_digest(document) == _REVIEW_DIGEST
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert VALIDATION == ("track12o-implementation-review-validation",)
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-18"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewAuthority"] == "PatchPilot Principal Systems Architect"
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == SESSION_ID == "intelligence-track-12o"
    assert document["verdict"] == VERDICT == "INVENTORY CANONICALIZATION CONTRACT CORRECTED"
    assert document["disposition"] == DISPOSITION == "inventory-canonicalization-contract-corrected"
    assert document["contractVersion"] == CONTRACT_VERSION
    assert document["contractVersion"] == "candidate-inventory-canonicalization-1.0.0"
    assert document["contractDigest"] == contract_digest() == _CONTRACT_DIGEST
    assert document["contractReviewStatus"] == "pending-principal-architect-review"
    assert document["caseCollisionFailureCode"] == "case-collision"
    assert document["caseCollisionDiagnostic"] == "deterministically-sorted-pair"
    assert document["pathNormalizationPolicy"] == "verification-seal.check_relative_name"
    assert document["sharedVerifier"] == "verify_transferred_inventory"
    assert document["track12nAttemptId"] == TRACK12N_ATTEMPT_ID
    assert document["track12nAttemptConsumed"] is True
    assert document["historicalInventoryGate"] == "failed"
    assert document["track12nReviewDigest"] == TRACK12N_REVIEW_DIGEST
    assert document["newAcquisitionPlanCreated"] is False
    assert document["newAttemptIssued"] is False
    assert document["operatorApproval"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["providerBindingDynamicallyVerified"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    assert [item["invariantId"] for item in document["inventoryInvariant"]] == [
        "path-set-equality",
        "duplicate-rejection",
        "missing-unexpected-substituted",
        "regular-file",
        "unsafe-objects",
        "fstat-size",
        "streamed-sha256",
        "template-digest",
        "local-sha256-evidence",
        "order-is-not-identity",
        "deterministic-serialization",
        "fail-closed-downstream",
    ]
    assert [row["scenarioId"] for row in document["regressionMatrix"]] == list(_SCENARIOS)
    shuffled = next(
        row for row in document["regressionMatrix"] if row["scenarioId"] == "shuffled-order"
    )
    assert shuffled["detail"] == "seed 20261218"
    assert shuffled["status"] == "passed"
    collision = next(
        row for row in document["regressionMatrix"] if row["scenarioId"] == "case-folded-collisions"
    )
    assert collision["observed"] == "case-collision"
    assert collision["detail"] == "deterministically-sorted-pair"
    assert collision["status"] == "passed"
    device = next(row for row in document["regressionMatrix"] if row["scenarioId"] == "device-node")
    assert device["status"] == "skipped"
    assert device["observed"] == "skipped"
    assert device["detail"] == "errno 1 Operation not permitted"
    assert device["status"] != "passed"
    history = document["historicalPreservation"]
    assert history["planDigest"] == TRACK12N_PLAN_DIGEST
    assert history["planDigestUnchanged"] is True
    assert history["checkpointDigest"] == TRACK12N_CHECKPOINT_DIGEST
    assert history["checkpointDigestUnchanged"] is True
    assert history["track12nAttemptConsumed"] is True
    assert history["historicalInventoryGate"] == "failed"
    assert history["historicalReviewDigest"] == TRACK12N_REVIEW_DIGEST
    assert history["historicalReviewChanged"] is False
    assert history["historicalPlanChanged"] is False
    assert history["historicalCheckpointChanged"] is False
    assert history["historicalProvenanceChanged"] is False
    assert history["localAttemptRecordChanged"] is False
    assert history["preservedPayloadsOpened"] is False
    assert history["preservedPayloadsHashed"] is False
    assert history["preservedPayloadsMoved"] is False
    assert history["preservedPayloadsCleaned"] is False
    assert history["preservedPayloadsChmodded"] is False
    assert history["preservedPayloadsModified"] is False
    assert history["runtimePayloadTransferred"] is False
    assert history["candidatePayloadTransferred"] is False
    assert [item["module"] for item in document["executorIntegration"]] == [
        "corrected_abi_execution.py",
        "restored_source_execution.py",
    ]
    assert all(item["definesVerifier"] is False for item in document["executorIntegration"])
    assert all(
        item["sharedVerifier"] == "verify_transferred_inventory"
        for item in document["executorIntegration"]
    )
    serialized = json.dumps(document)
    assert "/var/" not in serialized
    assert "/home/" not in serialized
    assert "?" not in serialized
    review = (
        repo_root() / "src/patchpilot_intelligence_evals/track12o_implementation_review.py"
    ).read_text(encoding="utf-8")
    assert "execute_attempt(" not in review
    assert "transfer_once(" not in review
    assert "local-records" not in review


def test_review_validator_does_not_authorize_acquisition() -> None:
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["track12o-implementation-review-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["verdict"] == "INVENTORY CANONICALIZATION CONTRACT CORRECTED"
    assert summary["disposition"] == "inventory-canonicalization-contract-corrected"
    assert summary["reviewDigest"] == _REVIEW_DIGEST
    assert summary["contractDigest"] == _CONTRACT_DIGEST
    assert summary["contractVersion"] == "candidate-inventory-canonicalization-1.0.0"
    assert summary["sessionId"] == "intelligence-track-12o"
    assert summary["caseCollisionFailureCode"] == "case-collision"
    assert summary["caseCollisionDiagnostic"] == "deterministically-sorted-pair"
    assert summary["deviceNodeStatus"] == "skipped"
    assert summary["executorCount"] == 2
    assert summary["historicalInventoryGate"] == "failed"
    assert summary["historicalReviewDigest"] == TRACK12N_REVIEW_DIGEST
    assert summary["track12nAttemptConsumed"] is True
    assert summary["track12nAttemptId"] == TRACK12N_ATTEMPT_ID
    assert summary["newAcquisitionPlanCreated"] is False
    assert summary["newAttemptIssued"] is False
    assert summary["operatorApproval"] == "not-issued"
    assert summary["payloadTransferAuthorized"] is False
    assert summary["acquisitionAuthorized"] is False
    assert summary["providerBindingDynamicallyVerified"] is False
    assert summary["candidateExecuted"] is False
    assert summary["empiricalScreenPassed"] is False
    assert summary["weightedScore"] is None
    assert summary["selectionOutcome"] == "no-selection"
    assert summary["calibrationStatus"] == "not-approved"
    assert summary["comparisonWinner"] is None
    assert summary["productionReady"] is False
    assert summary["runInvoked"] is False
