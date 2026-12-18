"""Track 12N implementation-review tests. The review does not resume the attempt."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.corrected_abi_acquisition import load_plan
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12n_implementation_review import (
    ACCEPTED_BODY_BYTES,
    ATTEMPT_STATE,
    DISPOSITION,
    FAILURE_CODE,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    SCHEMA_NAME,
    VERDICT,
    build_track12n_implementation_review,
    load_track12n_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12n_review_cli import VALIDATION

_REVIEW_DIGEST = "92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35"


def test_accepted_review_seals_the_inventory_failure() -> None:
    document = load_track12n_implementation_review()
    plan = load_plan()
    assert document == build_track12n_implementation_review()
    assert document["reviewDigest"] == review_digest(document) == _REVIEW_DIGEST
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert VALIDATION == ("track12n-implementation-review-validation",)
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-18"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12n"
    assert document["verdict"] == VERDICT == "CANDIDATE ACQUISITION FAILED"
    assert document["acquisitionDisposition"] == DISPOSITION == "candidate-acquisition-failed"
    assert document["failureCode"] == FAILURE_CODE == "inventory-mismatch"
    assert document["decidingGate"] == "inventory-mismatch"
    assert document["attemptState"] == ATTEMPT_STATE == "transfer-rejected"
    assert document["attemptPhase"] == "candidate"
    assert document["attemptConsumed"] is True
    assert document["attemptResumable"] is False
    assert document["attemptReuseAuthorized"] is False
    assert document["consumedAttemptReusable"] is False
    assert document["attemptId"] == (
        "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"
    )
    assert (
        document["planDigest"]
        == plan["planDigest"]
        == ("bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1")
    )
    assert document["checkpointDigest"] == (
        "082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39"
    )
    assert (
        document["abiContractDigest"]
        == plan["cpuProviderAbi"]["contractDigest"]
        == ("28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66")
    )
    assert document["runtimeSourceDigest"] == (
        "4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8"
    )
    assert document["committedPlanDisposition"] == plan["disposition"]
    assert document["committedPlanOperatorApproval"] == "not-issued"
    assert plan["operatorApproval"] == "not-issued"
    assert plan["attemptId"] == "not-issued"
    assert plan["attemptConsumed"] is False
    assert document["planRecordRewritten"] is False
    assert document["historicalRecordsModified"] is False
    approval = document["approvalBinding"]
    assert approval["binding"] == "valid"
    assert approval["singleUse"] is True
    assert approval["checkpointRewritten"] is False
    assert approval["principalArchitectCheckpointReview"] == "approved"
    assert approval["approvalTime"] == "2026-12-18T11:37:00Z"
    assert document["checkpointReview"]["status"] == "approved"
    assert document["checkpointReview"]["verdict"] == (
        "APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION"
    )
    archive = document["archiveEvidence"]
    assert archive["sha256Status"] == "matched"
    assert archive["sha256"] == ARCHIVE_SHA256 == plan["runtimeSource"]["archiveSha256"]
    assert archive["bytesAccepted"] == 11_413_655
    assert archive["corrupt"] is False
    assert archive["incompatible"] is False
    library = document["libraryEvidence"]
    assert library["sha256Status"] == "matched"
    assert library["sha256"] == LIBRARY_SHA256 == plan["runtimeSource"]["librarySha256"]
    assert library["bytes"] == 29_345_384
    assert library["extractedSharedLibraryCount"] == 1
    assert library["symbolCount"] == 1
    closure = document["dependencyClosure"]
    assert closure["status"] == "matched"
    assert closure["reachedByExecutor"] is True
    assert closure["closureDigest"] == CLOSURE_DIGEST == plan["runtimeSource"]["closureDigest"]
    abi = document["cpuAbiStaticCheck"]
    assert abi["result"] == "passed"
    assert abi["dynamicProviderBindingVerified"] is False
    assert abi["sandboxLaunched"] is False
    assert abi["cxxInlineHeaderExecutorGate"] is False
    assert document["acceptedBodyBytes"] == ACCEPTED_BODY_BYTES == 2_865_853_878
    assert (
        document["acceptedBodyBytes"]
        == archive["bytesAccepted"] + document["candidateLogicalBytes"]
    )
    assert document["candidateLogicalBytes"] == 2_854_440_223
    assert document["artifactCorruption"] is False
    assert document["executorInventoryComparatorModified"] is False
    assert document["failedCheckBypassed"] is False
    defect = document["inventoryDefect"]
    assert defect["inventoryVerificationGate"] == "failed"
    assert defect["inventoryOrderingComparison"] == "failed"
    assert defect["inventoryMembership"] == "consistent-with-expected-paths"
    assert defect["classification"] == "inventory-ordering-implementation-defect"
    assert defect["expectedFileCount"] == 8
    assert defect["observedRegularFileCount"] == 8
    assert defect["sizesMatched"] is True
    assert defect["sha256IdentitiesMatched"] is True
    assert defect["directoryWalkSorted"] is True
    assert defect["planOrderRetained"] is True
    assert defect["sortedPathsEqual"] is True
    assert defect["unexpectedFileReported"] is False
    assert defect["symlinkReported"] is False
    assert defect["missingPathCount"] == 0
    assert defect["unexpectedPathCount"] == 0
    assert defect["expectedPlanOrder"] != defect["observedSortedOrder"]
    assert defect["observedSortedOrder"] == sorted(defect["expectedPlanOrder"])
    assert [row["path"] for row in plan["files"]] == defect["expectedPlanOrder"]
    assert [row["path"] for row in document["candidateFiles"]] == defect["expectedPlanOrder"]
    assert all(row["sha256Status"] == "matched" for row in document["candidateFiles"])
    assert all(row["sizeStatus"] == "matched" for row in document["candidateFiles"])
    assert document["graphInspection"] == "not-started"
    assert document["graphLoaded"] is False
    assert document["loadProof"]["externalDataConfinement"] == "not-evaluated"
    assert document["loadProof"]["qualificationResult"] == "withheld"
    assert document["loadProof"]["result"] == "not-started"
    assert document["loadProof"]["sandboxLaunched"] is False
    assert document["loadProof"]["sessionCreated"] is False
    assert document["loadProof"]["runInvoked"] is False
    assert document["sandboxLaunched"] is False
    assert document["dynamicProviderBindingVerified"] is False
    assert document["modelSessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["runtimeVerificationSeal"] == "not-issued"
    assert document["candidateVerificationSeal"] == "not-issued"
    assert document["promotion"] == "not-attempted"
    assert document["closeoutDigest"] == "not-issued"
    assert document["selectionOutcome"] == "no-selection"
    assert document["productionReady"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["acquisitionAuthorized"] is False
    assert document["freshPlanRequired"] is True
    assert document["freshOperatorCheckpointRequired"] is True
    assert document["replacementPlanDigest"] == "not-issued"
    assert [item["distinctionId"] for item in document["distinctions"]] == [
        "verified-runtime-bytes",
        "verified-candidate-byte-identities",
        "inventory-ordering-implementation-defect",
        "failed-acquisition-attempt",
    ]
    assert [item["correctionId"] for item in document["corrections"]] == [
        "compare-membership-independent-of-order",
        "reject-duplicate-relative-paths",
        "reject-unexpected-paths",
        "reject-missing-paths",
        "validate-exact-file-types",
        "validate-exact-sizes",
        "validate-exact-sha256",
        "reject-symlink-and-path-traversal",
        "canonical-ordering-for-serialization-only",
        "preserve-sealed-plan-identity",
        "synthetic-shuffled-order-regression-tests",
        "fresh-plan-and-checkpoint",
    ]
    assert all(item["performed"] is False for item in document["corrections"])
    assert all(item["appliedInTrack12n"] is False for item in document["corrections"])
    assert all(item["authorizesAttemptReuse"] is False for item in document["corrections"])
    serialized = json.dumps(document)
    assert "/var/" not in serialized
    assert "/home/" not in serialized
    assert "?" not in serialized


def test_historical_review_keeps_the_failed_inventory_gate() -> None:
    document = load_track12n_implementation_review()
    assert document["executorInventoryComparatorModified"] is False
    assert document["failedCheckBypassed"] is False
    assert document["inventoryDefect"]["inventoryVerificationGate"] == "failed"
    assert document["inventoryDefect"]["inventoryOrderingComparison"] == "failed"
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/corrected_abi_execution.py"
    ).read_text(encoding="utf-8")
    assert "verify_transferred_inventory(" in source
    assert "if _regular_files(quarantine) != names:" not in source
    assert 'for path in sorted(root.rglob("*")):' not in source
    review = (
        repo_root() / "src/patchpilot_intelligence_evals/track12n_implementation_review.py"
    ).read_text(encoding="utf-8")
    assert "execute_attempt" not in review
    assert "transfer_once" not in review
    assert "inspect_graph" not in review


def test_review_validator_does_not_resume_the_attempt() -> None:
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["track12n-implementation-review-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["verdict"] == "CANDIDATE ACQUISITION FAILED"
    assert summary["failureCode"] == "inventory-mismatch"
    assert summary["attemptState"] == "transfer-rejected"
    assert summary["attemptConsumed"] is True
    assert summary["attemptId"] == (
        "147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942"
    )
    assert summary["approvalBinding"] == "valid"
    assert summary["principalArchitectCheckpointReview"] == "approved"
    assert summary["runtimeArchiveSha256"] == "matched"
    assert summary["runtimeLibrarySha256"] == "matched"
    assert summary["dependencyClosure"] == "matched"
    assert summary["cpuAbiStaticCheck"] == "passed"
    assert summary["candidateFileCount"] == 8
    assert summary["candidateSizes"] == "matched"
    assert summary["candidateSha256"] == "matched"
    assert summary["acceptedBodyBytes"] == 2_865_853_878
    assert summary["inventoryMembership"] == "consistent-with-expected-paths"
    assert summary["inventoryOrderingComparison"] == "failed"
    assert summary["inventoryVerificationGate"] == "failed"
    assert summary["graphInspection"] == "not-started"
    assert summary["externalDataConfinement"] == "not-evaluated"
    assert summary["sandboxLaunched"] is False
    assert summary["dynamicProviderBindingVerified"] is False
    assert summary["sessionCreated"] is False
    assert summary["runInvoked"] is False
    assert summary["candidateExecuted"] is False
    assert summary["runtimeVerificationSeal"] == "not-issued"
    assert summary["candidateVerificationSeal"] == "not-issued"
    assert summary["promotion"] == "not-attempted"
    assert summary["closeoutDigest"] == "not-issued"
    assert summary["empiricalScreenPassed"] is False
    assert summary["weightedScore"] is None
    assert summary["selectionOutcome"] == "no-selection"
    assert summary["calibrationStatus"] == "not-approved"
    assert summary["comparisonWinner"] is None
    assert summary["productionReady"] is False
    assert summary["failedCheckBypassed"] is False
    assert summary["acquisitionAuthorized"] is False
    assert summary["reviewDigest"] == _REVIEW_DIGEST
