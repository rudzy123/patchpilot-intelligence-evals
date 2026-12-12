"""Track 12M implementation-review tests. The review does not load the library."""

from __future__ import annotations

import json
from contextlib import redirect_stdout
from io import StringIO

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.cpu_provider_abi import (
    C_API_HEADER_SHA256,
    FACTORY_HEADER_SHA256,
    VERSIONED_SYMBOL,
    load_cpu_provider_abi_contract,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
)
from patchpilot_intelligence_evals.schemas import load_schema, repo_root
from patchpilot_intelligence_evals.track12l_implementation_review import (
    load_track12l_implementation_review,
)
from patchpilot_intelligence_evals.track12m_implementation_review import (
    CALLING_CONVENTION,
    CONTRACT_DIGEST,
    CXX_INLINE_HEADER_SHA256,
    DISPOSITION,
    HISTORICAL_REVIEW_DIGEST,
    MECHANISM,
    REVIEW_AUTHORITY,
    REVIEW_DATE,
    REVIEW_STATUS,
    SCHEMA_NAME,
    SIGNATURE,
    VERDICT,
    build_track12m_implementation_review,
    load_track12m_implementation_review,
    review_schema,
)
from patchpilot_intelligence_evals.track12m_review_cli import VALIDATION


def test_accepted_review_seals_the_corrected_contract() -> None:
    document = load_track12m_implementation_review()
    contract = load_cpu_provider_abi_contract()
    historical = load_track12l_implementation_review()
    assert document == build_track12m_implementation_review()
    assert document["reviewDigest"] == review_digest(document)
    assert load_schema(SCHEMA_NAME) == review_schema()
    assert VALIDATION == ("track12m-implementation-review-validation",)
    assert document["reviewDate"] == REVIEW_DATE == "2026-12-12"
    assert document["reviewAuthority"] == REVIEW_AUTHORITY
    assert document["reviewAuthority"] == "PatchPilot Principal Systems Architect"
    assert document["reviewStatus"] == REVIEW_STATUS == "accepted-by-principal-systems-architect"
    assert document["sessionId"] == "intelligence-track-12m"
    assert document["verdict"] == VERDICT == "CPU PROVIDER ABI CONTRACT CORRECTED"
    assert document["disposition"] == DISPOSITION == "cpu-provider-abi-contract-corrected"
    assert document["mechanism"] == MECHANISM == "global-c-export"
    assert document["contractDigest"] == CONTRACT_DIGEST == contract["contractDigest"]
    assert document["contractDigest"] == (
        "28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66"
    )
    assert document["contractReviewStatus"] == "pending-principal-architect-review"
    assert contract["reviewStatus"] == "pending-principal-architect-review"
    assert document["providerBindingDynamicallyVerified"] is False
    assert document["runtimeSourceAuthoritySealed"] is True
    assert document["newAcquisitionPlanCreated"] is False
    assert document["operatorApproval"] == "not-issued"
    assert document["attemptId"] == "not-issued"
    assert document["payloadTransferAuthorized"] is False
    assert document["acquisitionAuthorized"] is False
    assert document["candidateExecuted"] is False
    assert document["empiricalScreenPassed"] is False
    assert document["weightedScore"] is None
    assert document["selectionOutcome"] == "no-selection"
    assert document["calibrationStatus"] == "not-approved"
    assert document["comparisonWinner"] is None
    assert document["productionReady"] is False
    abi = document["abiContract"]
    assert abi["function"] == "OrtSessionOptionsAppendExecutionProvider_CPU"
    assert abi["location"] == "global-c-export"
    assert abi["signature"] == SIGNATURE == "OrtStatus* (OrtSessionOptions*, int)"
    assert abi["callingConvention"] == CALLING_CONVENTION == "System V AMD64 C ABI"
    assert abi["useArena"] == 1
    assert abi["nullStatus"] == "success"
    assert abi["nonNullStatus"] == "caller-owned-error"
    assert abi["statusMessageOwner"] == "OrtStatus"
    assert abi["statusRelease"] == "ReleaseStatus"
    assert abi["optionsOwner"] == "caller"
    assert abi["ortApiVersion"] == 31
    assert abi["ortApiSlotCount"] == 417
    assert abi["cpuProviderTableMember"] == "absent"
    assert abi["requiredGlobalSymbol"] == VERSIONED_SYMBOL
    assert abi["requiredGlobalSymbol"] == (
        "OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1"
    )
    headers = document["headerIdentities"]
    assert headers["cpuProviderFactory"]["sha256"] == FACTORY_HEADER_SHA256
    assert headers["cpuProviderFactory"]["sha256"] == (
        "0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47"
    )
    assert headers["onnxruntimeCApi"]["sha256"] == C_API_HEADER_SHA256
    assert headers["onnxruntimeCApi"]["sha256"] == (
        "43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa"
    )
    assert headers["onnxruntimeCxxInline"]["sha256"] == CXX_INLINE_HEADER_SHA256
    assert headers["onnxruntimeCxxInline"]["sha256"] == (
        "908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be"
    )
    source = document["sourceImplementation"]
    assert source["commit"] == "6af1a932e2286d5c58166085d24c68783033edee"
    assert source["creates"] == "CPUProviderFactoryCreator::Create(use_arena)"
    assert source["returnsNullptr"] is True
    assert source["compiled"] is False
    assert source["executed"] is False
    assert [item["alternativeId"] for item in document["rejectedAlternatives"]] == [
        "nonexistent-ortapi-cpu-member",
        "generic-provider-append-without-pinned-authority",
        "cuda-provider-registration",
        "session-options-append-execution-provider-v2",
        "silent-fallback-to-another-provider",
    ]
    boundaries = document["securityBoundaries"]
    assert boundaries["cpuExecutionProviderOnly"] is True
    assert boundaries["providerPlugins"] is False
    assert boundaries["customOpLibraries"] is False
    assert boundaries["gpuProvider"] is False
    assert boundaries["runtimeLibraryLoaded"] is False
    assert boundaries["graphLoaded"] is False
    assert boundaries["sessionCreated"] is False
    assert boundaries["runInvoked"] is False
    assert boundaries["inference"] is False
    assert boundaries["candidateTransfer"] is False
    assert boundaries["operatorApprovalIssued"] is False
    preserved = document["historicalPreservation"]
    assert preserved["consumedAttemptId"] == (
        "fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064"
    )
    assert preserved["archiveSha256"] == ARCHIVE_SHA256 == historical["archiveEvidence"]["sha256"]
    assert preserved["librarySha256"] == LIBRARY_SHA256 == historical["libraryEvidence"]["sha256"]
    assert preserved["dependencyClosure"] == CLOSURE_DIGEST
    assert preserved["dependencyClosure"] == historical["dependencyClosure"]["closureDigest"]
    assert preserved["candidateQuarantine"] == "empty"
    assert preserved["historicalReviewDigest"] == HISTORICAL_REVIEW_DIGEST
    assert preserved["historicalReviewDigest"] == historical["reviewDigest"]
    assert preserved["historicalReviewDigest"] == (
        "00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2"
    )
    assert preserved["historicalMutation"] is False
    assert historical["executorProviderBindingModified"] is False
    assert historical["verdict"] == "RUNTIME ACQUISITION FAILED"
    serialized = json.dumps(document)
    assert "/var/" not in serialized
    assert "/home/" not in serialized
    assert "?" not in serialized


def test_review_records_the_corrected_executor_without_rewriting_track12l() -> None:
    document = load_track12m_implementation_review()
    root = repo_root()
    execution = (root / "src/patchpilot_intelligence_evals/restored_source_execution.py").read_text(
        encoding="utf-8"
    )
    child = (root / "src/patchpilot_intelligence_evals/restored_source_load_main.py").read_text(
        encoding="utf-8"
    )
    assert "require_cpu_provider_abi" in execution
    assert "_CPU_API" not in execution
    assert '"use_arena": CONTRACT_USE_ARENA' in execution
    assert "OrtSessionOptionsAppendExecutionProvider_CPU" in child
    assert "function.argtypes = [ctypes.c_void_p, ctypes.c_int]" in child
    assert "function.restype = ctypes.c_void_p" in child
    assert "def _append_cpu(" not in child
    assert document["historicalPreservation"]["historicalMutation"] is False
    assert document["securityBoundaries"]["runInvoked"] is False
    assert document["sourceImplementation"]["compiled"] is False
    assert document["sourceImplementation"]["executed"] is False


def test_review_validator_does_not_authorize_execution() -> None:
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["track12m-implementation-review-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["verdict"] == "CPU PROVIDER ABI CONTRACT CORRECTED"
    assert summary["disposition"] == "cpu-provider-abi-contract-corrected"
    assert summary["mechanism"] == "global-c-export"
    assert summary["contractDigest"] == (
        "28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66"
    )
    assert summary["providerBindingDynamicallyVerified"] is False
    assert summary["runtimeSourceAuthoritySealed"] is True
    assert summary["newAcquisitionPlanCreated"] is False
    assert summary["operatorApproval"] == "not-issued"
    assert summary["attemptId"] == "not-issued"
    assert summary["payloadTransferAuthorized"] is False
    assert summary["acquisitionAuthorized"] is False
    assert summary["candidateExecuted"] is False
    assert summary["empiricalScreenPassed"] is False
    assert summary["weightedScore"] is None
    assert summary["selectionOutcome"] == "no-selection"
    assert summary["calibrationStatus"] == "not-approved"
    assert summary["comparisonWinner"] is None
    assert summary["productionReady"] is False
    assert summary["historicalMutation"] is False
    assert summary["historicalReviewDigest"] == (
        "00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2"
    )
    assert summary["runInvoked"] is False
    assert summary["sessionCreated"] is False
    assert summary["reviewDigest"] == load_track12m_implementation_review()["reviewDigest"]
