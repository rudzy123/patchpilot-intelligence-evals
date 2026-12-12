"""Track 12L implementation-review tests. The review does not resume the attempt."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.restored_source_controlled_acquisition import load_plan
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
    PROVIDER,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12l_implementation_review import (
    ATTEMPT_STATE,
    DISPOSITION,
    EXPECTED_TABLE_MEMBER,
    FAILURE_CODE,
    LIBRARY_BYTES,
    ORT_API_SLOT_COUNT,
    ORT_API_VERSION,
    PROVIDER_BINDING,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    SCHEMA_NAME,
    VERDICT,
    VERSIONED_GLOBAL_SYMBOL,
    build_track12l_implementation_review,
    load_track12l_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12l_review_cli import VALIDATION


def test_accepted_review_seals_the_failed_attempt() -> None:
    document = load_track12l_implementation_review()
    plan = load_plan()
    assert document == build_track12l_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert VALIDATION == ("track12l-implementation-review-validation",)
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-11"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12l"
    assert document["verdict"] == VERDICT == "RUNTIME ACQUISITION FAILED"
    assert document["acquisitionDisposition"] == DISPOSITION == "runtime-acquisition-failed"
    assert document["failureCode"] == FAILURE_CODE == "provider-unresolved"
    assert document["decidingGate"] == "provider-unresolved"
    assert document["attemptState"] == ATTEMPT_STATE == "transfer-rejected"
    assert document["attemptConsumed"] is True
    assert document["attemptResumable"] is False
    assert document["attemptId"] == (
        "fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064"
    )
    assert document["planDigest"] == plan["planDigest"]
    assert document["planDigest"] == (
        "a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e"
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
    assert approval["planDigest"] == document["planDigest"]
    assert approval["checkpointDigest"] == (
        "8eba1373d622d8a672b7227b757f01a404d822145ef87dd0963c416a4d40f349"
    )
    assert approval["sourceAuthorityDigest"] == plan["runtimeSource"]["sourceAuthorityDigest"]
    archive = document["archiveEvidence"]
    assert archive["sha256Status"] == "matched"
    assert archive["sha256"] == ARCHIVE_SHA256 == plan["runtimeSource"]["archiveSha256"]
    assert archive["bytesAccepted"] == 11_413_655
    assert archive["classification"] == "verified-digest-match"
    assert archive["corrupt"] is False
    assert archive["incompatible"] is False
    library = document["libraryEvidence"]
    assert library["sha256Status"] == "matched"
    assert library["sha256"] == LIBRARY_SHA256 == plan["runtimeSource"]["librarySha256"]
    assert library["bytes"] == LIBRARY_BYTES == 29_345_384
    assert library["extractedSharedLibraryCount"] == 1
    closure = document["dependencyClosure"]
    assert closure["status"] == "matched"
    assert closure["classification"] == "independently-matched"
    assert closure["reachedByExecutor"] is False
    assert closure["closureDigest"] == CLOSURE_DIGEST == plan["runtimeSource"]["closureDigest"]
    provider = document["providerBinding"]
    assert provider["binding"] == PROVIDER_BINDING == "unresolved"
    assert provider["provider"] == PROVIDER == "CPUExecutionProvider"
    assert provider["ortApiVersion"] == ORT_API_VERSION == 31
    assert provider["ortApiSlotCount"] == ORT_API_SLOT_COUNT == 417
    assert provider["expectedTableMember"] == EXPECTED_TABLE_MEMBER
    assert provider["expectedTableMember"] == "SessionOptionsAppendExecutionProvider_CPU"
    assert provider["expectedTableMemberPresent"] is False
    assert provider["expectedTableMemberOccursOnlyInsideGlobalName"] is True
    assert provider["functionPrototypePresent"] is False
    assert provider["globalNameHeaderOccurrenceCount"] == 1
    assert provider["globalNameOccurrenceKind"] == "create-session-options-documentation-comment"
    assert provider["documentationCommentAdoptedAsInvocationContract"] is False
    assert provider["versionedGlobalSymbolPresent"] is True
    assert provider["versionedGlobalSymbol"] == VERSIONED_GLOBAL_SYMBOL
    assert provider["versionedGlobalSymbol"] == (
        "OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1"
    )
    assert provider["versionedSymbolProvesSafeInvocation"] is False
    assert provider["cpuExecutionProviderAvailability"] == "not-determined"
    assert provider["ortGetApiBasePresent"] is True
    assert provider["gpuOrCustomProviderAvailabilityEvaluated"] is False
    assert provider["gpuOrCustomProviderInvoked"] is False
    candidate = document["candidateAcquisition"]
    assert candidate["bytesTransferred"] == 0
    assert candidate["quarantine"] == "empty"
    assert candidate["started"] is False
    assert document["graphInspection"] == "not-started"
    assert document["graphLoaded"] is False
    assert document["loadProof"]["externalDataConfinement"] == "not-evaluated"
    assert document["loadProof"]["result"] == "not-started"
    assert document["loadProof"]["sessionCreated"] is False
    assert document["loadProof"]["runInvoked"] is False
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
    assert document["executorProviderBindingModified"] is False
    assert document["failedCheckBypassed"] is False
    assert document["freshPlanRequired"] is True
    assert document["freshOperatorCheckpointRequired"] is True
    assert document["replacementPlanDigest"] == "not-issued"
    assert [item["distinctionId"] for item in document["distinctions"]] == [
        "verified-runtime-archive-and-library",
        "independently-matching-dependency-closure",
        "unresolved-provider-api-binding",
        "failed-acquisition-attempt",
    ]
    assert [item["correctionId"] for item in document["corrections"]] == [
        "inspect-c-api-header",
        "establish-registration-mechanism",
        "bind-signature-and-abi",
        "preserve-cpu-only-authority",
        "exclude-gpu-and-custom-providers",
        "synthetic-binding-test",
        "fresh-plan-and-checkpoint",
    ]
    assert all(item["performed"] is False for item in document["corrections"])
    assert all(item["appliedInTrack12l"] is False for item in document["corrections"])
    serialized = json.dumps(document)
    assert "/var/" not in serialized
    assert "/home/" not in serialized
    assert "?" not in serialized


def test_historical_review_records_the_absent_table_member() -> None:
    document = load_track12l_implementation_review()
    provider = document["providerBinding"]
    assert isinstance(provider, dict)
    assert provider["expectedTableMember"] == EXPECTED_TABLE_MEMBER
    assert provider["expectedTableMemberPresent"] is False
    assert document["executorProviderBindingModified"] is False
    source = (
        repo_root() / "src/patchpilot_intelligence_evals/restored_source_execution.py"
    ).read_text(encoding="utf-8")
    assert "require_cpu_provider_abi" in source
    assert "if _CPU_API not in indexes" not in source


def test_review_validator_does_not_resume_the_attempt() -> None:
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["track12l-implementation-review-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["verdict"] == "RUNTIME ACQUISITION FAILED"
    assert summary["failureCode"] == "provider-unresolved"
    assert summary["attemptState"] == "transfer-rejected"
    assert summary["attemptConsumed"] is True
    assert summary["approvalBinding"] == "valid"
    assert summary["providerBinding"] == "unresolved"
    assert summary["candidateBytesTransferred"] == 0
    assert summary["candidateQuarantine"] == "empty"
    assert summary["graphInspection"] == "not-started"
    assert summary["sessionCreated"] is False
    assert summary["runInvoked"] is False
    assert summary["runtimeVerificationSeal"] == "not-issued"
    assert summary["candidateVerificationSeal"] == "not-issued"
    assert summary["promotion"] == "not-attempted"
    assert summary["closeoutDigest"] == "not-issued"
    assert summary["selectionOutcome"] == "no-selection"
    assert summary["productionReady"] is False
    assert summary["reviewDigest"] == (
        "00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2"
    )
