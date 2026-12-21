"""Principal Architect acceptance of the Track 12M CPU provider ABI correction.

The review reads sealed records. It does not load a runtime library, transfer a
payload, create a session, call Run, issue an attempt, or create a plan.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.cpu_provider_abi import (
    C_API_HEADER_SHA256,
    CONSUMED_ATTEMPT_ID,
    CONTRACT_USE_ARENA,
    FACTORY_HEADER_SHA256,
    ORT_API_SLOT_COUNT,
    ORT_API_VERSION,
    SOURCE_COMMIT,
    SYMBOL_NAME,
    VERSIONED_SYMBOL,
    CpuProviderAbiError,
    load_cpu_provider_abi_contract,
)
from patchpilot_intelligence_evals.cpu_provider_abi import (
    DISPOSITION as CONTRACT_DISPOSITION,
)
from patchpilot_intelligence_evals.cpu_provider_abi import (
    MECHANISM as CONTRACT_MECHANISM,
)
from patchpilot_intelligence_evals.implementation_review import review_digest
from patchpilot_intelligence_evals.runtime_source_authority import (
    ARCHIVE_SHA256,
    CLOSURE_DIGEST,
    LIBRARY_SHA256,
)
from patchpilot_intelligence_evals.runtime_tag_target_authority import (
    TagTargetError,
    load_authority,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.sealed_load import cached_sealed_document
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)
from patchpilot_intelligence_evals.track12l_implementation_review import (
    ReviewError as Track12LReviewError,
)
from patchpilot_intelligence_evals.track12l_implementation_review import (
    load_track12l_implementation_review,
)

SCHEMA_NAME = "track12m-implementation-review"
_RECORD = Path("candidates/authorization/track12m-implementation-review.json")
REVIEW_DATE = "2026-12-12"
REVIEW_AUTHORITY = "PatchPilot Principal Systems Architect"
REVIEW_STATUS = "accepted-by-principal-systems-architect"
SESSION_ID = "intelligence-track-12m"
VERDICT = "CPU PROVIDER ABI CONTRACT CORRECTED"
DISPOSITION = CONTRACT_DISPOSITION
MECHANISM = CONTRACT_MECHANISM
CONTRACT_DIGEST = "28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66"
HISTORICAL_REVIEW_DIGEST = "00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2"
FACTORY_HEADER_MEMBER = "include/cpu_provider_factory.h"
C_API_HEADER_MEMBER = "include/onnxruntime_c_api.h"
CXX_INLINE_HEADER_MEMBER = "include/onnxruntime_cxx_inline.h"
CXX_INLINE_HEADER_SHA256 = "908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be"
CXX_INLINE_HEADER_BYTES = 164_869
FACTORY_HEADER_BYTES = 397
C_API_HEADER_BYTES = 422_790
CALLING_CONVENTION = "System V AMD64 C ABI"
SIGNATURE = "OrtStatus* (OrtSessionOptions*, int)"
SOURCE_PATH = "onnxruntime/core/providers/cpu/cpu_provider_factory.cc"
_CONTRACT_REJECTIONS = (
    "ort-api-table-slot",
    "generic-append-api",
    "version-two-device-append",
    "cpu-default-without-registration",
    "cxx-wrapper-as-table-slot",
    "symbol-without-declaration",
)
_SCOPE = (
    "This acceptance records that the Track 12M CPU provider ABI contract is "
    "corrected. The mechanism is the global C export "
    "OrtSessionOptionsAppendExecutionProvider_CPU. The signature is "
    "OrtStatus* (OrtSessionOptions*, int) under the System V AMD64 C ABI. "
    "use_arena is 1. A null OrtStatus is success. A non-null OrtStatus is a "
    "caller-owned error. Its message stays owned by the status, and "
    "ReleaseStatus releases the status. The caller owns OrtSessionOptions. "
    "OrtApi version 31 has 417 slots and no CPU provider table member. The "
    "required symbol is OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1. "
    "Provider binding was not dynamically verified. Runtime source authority "
    "stays sealed. This acceptance does not authorize an acquisition plan, "
    "operator approval, an attempt, payload transfer, a library load, a graph "
    "load, a session, Run, inference, or candidate transfer. The consumed "
    "Track 12L attempt stays consumed. selectionOutcome stays no-selection "
    "and productionReady stays false."
)
_REJECTED: tuple[tuple[str, str], ...] = (
    (
        "nonexistent-ortapi-cpu-member",
        (
            "The nonexistent OrtApi member "
            "SessionOptionsAppendExecutionProvider_CPU is not the registration "
            "mechanism. The 417-slot table does not contain it."
        ),
    ),
    (
        "generic-provider-append-without-pinned-authority",
        ("Generic provider append without the exact pinned CPU declaration is rejected."),
    ),
    (
        "cuda-provider-registration",
        "CUDA provider registration is rejected. The binding calls only the CPU export.",
    ),
    (
        "session-options-append-execution-provider-v2",
        (
            "SessionOptionsAppendExecutionProvider_V2 is a device-selection "
            "mechanism and is not this CPU registration."
        ),
    ),
    (
        "silent-fallback-to-another-provider",
        (
            "Silent fallback to another provider is rejected. Any other "
            "ExecutionProvider export fails the contract."
        ),
    ),
)


class ReviewError(ValueError):
    """A Track 12M review check failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@lru_cache(maxsize=1)
def _loaded_contract() -> dict[str, Any]:
    try:
        loaded = load_cpu_provider_abi_contract()
    except CpuProviderAbiError as exc:
        raise ReviewError("contract") from exc
    if not isinstance(loaded, dict):
        raise ReviewError("contract")
    return loaded


@lru_cache(maxsize=1)
def _loaded_historical() -> dict[str, Any]:
    try:
        loaded = load_track12l_implementation_review()
    except Track12LReviewError as exc:
        raise ReviewError("historical") from exc
    if not isinstance(loaded, dict):
        raise ReviewError("historical")
    return loaded


@lru_cache(maxsize=1)
def _loaded_authority() -> dict[str, Any]:
    try:
        loaded = load_authority()
    except TagTargetError as exc:
        raise ReviewError("authority") from exc
    if not isinstance(loaded, dict):
        raise ReviewError("authority")
    return loaded


def assemble_track12m_implementation_review() -> dict[str, Any]:
    """Return the acceptance body. The caller adds reviewDigest."""
    contract = _loaded_contract()
    historical = _loaded_historical()
    authority = _loaded_authority()
    _require_contract(contract)
    _require_historical(historical)
    _require_authority(authority)
    document: dict[str, Any] = {
        "abiContract": _abi_contract(),
        "acquisitionAuthorized": False,
        "attemptId": "not-issued",
        "authorizedScope": _SCOPE,
        "calibrationStatus": "not-approved",
        "candidateExecuted": False,
        "comparisonWinner": None,
        "contractDigest": CONTRACT_DIGEST,
        "contractReviewStatus": "pending-principal-architect-review",
        "disposition": DISPOSITION,
        "empiricalScreenPassed": False,
        "headerIdentities": _header_identities(),
        "historicalPreservation": _historical_preservation(),
        "mechanism": MECHANISM,
        "newAcquisitionPlanCreated": False,
        "operatorApproval": "not-issued",
        "payloadTransferAuthorized": False,
        "productionReady": False,
        "providerBindingDynamicallyVerified": False,
        "rejectedAlternatives": _rejected_alternatives(),
        "reviewAuthority": REVIEW_AUTHORITY,
        "reviewDate": REVIEW_DATE,
        "reviewStatus": REVIEW_STATUS,
        "runtimeSourceAuthoritySealed": True,
        "schemaVersion": "1.0.0",
        "securityBoundaries": _security_boundaries(),
        "selectionOutcome": "no-selection",
        "sessionId": SESSION_ID,
        "sourceImplementation": _source_implementation(),
        "verdict": VERDICT,
        "weightedScore": None,
    }
    _require_frozen(document)
    reject_sensitive(document)
    return document


def build_track12m_implementation_review() -> dict[str, Any]:
    """Seal the accepted review. The digest is computed, not supplied."""
    document = seal_track12m_implementation_review()
    try:
        validate(SCHEMA_NAME, document)
    except SchemaValidationError as exc:
        raise ReviewError("schema") from exc
    require_track12m_review(document)
    return document


def seal_track12m_implementation_review() -> dict[str, Any]:
    """Add the computed review digest without reading it back from a file."""
    document = dict(assemble_track12m_implementation_review())
    require_track12m_review(document, sealed=False)
    document["reviewDigest"] = review_digest(document)
    reject_sensitive(document)
    return document


def load_track12m_implementation_review(root: Path | None = None) -> dict[str, Any]:
    """Load the committed sealed record and refuse drift."""
    return cached_sealed_document(_load_track12m_implementation_review_uncached, root)


def _load_track12m_implementation_review_uncached(root: Path | None = None) -> dict[str, Any]:
    """Load the committed review and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict) or loaded != build_track12m_implementation_review():
        raise ReviewError("record-drift")
    return loaded


def require_track12m_review(document: Mapping[str, Any], *, sealed: bool = True) -> None:
    """Require the accepted review body and, once sealed, its computed digest."""
    observed = {key: value for key, value in document.items() if key != "reviewDigest"}
    if observed != assemble_track12m_implementation_review():
        raise ReviewError("review-drift")
    if sealed and document.get("reviewDigest") != review_digest(dict(document)):
        raise ReviewError("review-digest")


def review_schema() -> dict[str, Any]:
    """Return the closed schema for the sealed review."""
    return closed_const_schema(
        SCHEMA_NAME,
        "Track 12M implementation review",
        seal_track12m_implementation_review(),
    )


def _expect(condition: bool, code: str) -> None:
    if not condition:
        raise ReviewError(code)


def _mapping(value: object, code: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReviewError(code)
    return value


def _require_contract(contract: Mapping[str, Any]) -> None:
    rejections = contract.get("rejectedAlternatives")
    if not isinstance(rejections, list):
        raise ReviewError("contract")
    observed = [item.get("id") for item in rejections if isinstance(item, Mapping)]
    _expect(tuple(observed) == _CONTRACT_REJECTIONS, "contract")
    _expect(contract.get("contractDigest") == CONTRACT_DIGEST, "contract")
    _expect(contract.get("disposition") == DISPOSITION, "contract")
    _expect(contract.get("mechanism") == MECHANISM, "contract")
    _expect(contract.get("sessionId") == SESSION_ID, "contract")
    _expect(contract.get("symbolName") == SYMBOL_NAME, "contract")
    _expect(contract.get("versionedSymbol") == VERSIONED_SYMBOL, "contract")
    _expect(contract.get("callingConvention") == "system-v-amd64", "contract")
    _expect(contract.get("returnType") == "OrtStatusPtr", "contract")
    _expect(contract.get("arguments") == ["OrtSessionOptions*", "int"], "contract")
    _expect(contract.get("contractUseArena") == CONTRACT_USE_ARENA, "contract")
    _expect(contract.get("statusSuccessValue") == "null", "contract")
    _expect(contract.get("statusOwner") == "caller-when-non-null", "contract")
    _expect(contract.get("errorMessageOwner") == "status", "contract")
    _expect(contract.get("errorMessageFreedByCaller") is False, "contract")
    _expect(contract.get("optionsOwner") == "caller", "contract")
    _expect(contract.get("ortApiVersion") == ORT_API_VERSION, "contract")
    _expect(contract.get("ortApiSlotCount") == ORT_API_SLOT_COUNT, "contract")
    _expect(contract.get("cpuTableMemberPresent") is False, "contract")
    _expect(contract.get("cpuOnly") is True, "contract")
    _expect(contract.get("factoryHeaderMember") == FACTORY_HEADER_MEMBER, "header")
    _expect(contract.get("factoryHeaderSha256") == FACTORY_HEADER_SHA256, "header")
    _expect(FACTORY_HEADER_SHA256 == _header_identities()["cpuProviderFactory"]["sha256"], "header")
    _expect(contract.get("cApiHeaderMember") == C_API_HEADER_MEMBER, "header")
    _expect(contract.get("cApiHeaderSha256") == C_API_HEADER_SHA256, "header")
    _expect(C_API_HEADER_SHA256 == _header_identities()["onnxruntimeCApi"]["sha256"], "header")
    _expect(contract.get("sourceCommit") == SOURCE_COMMIT, "source")
    _expect(contract.get("implementationPath") == SOURCE_PATH, "source")
    _expect(contract.get("implementationReturnsNull") is True, "source")
    _expect(contract.get("implementationExecuted") is False, "source")
    _expect(contract.get("libraryLoadedByThisContract") is False, "boundary")
    _expect(contract.get("dynamicVerificationPerformed") is False, "boundary")
    _expect(contract.get("runInvoked") is False, "boundary")
    _expect(contract.get("runProhibited") is True, "boundary")
    _expect(contract.get("sessionCreated") is False, "boundary")
    _expect(contract.get("reviewStatus") == "pending-principal-architect-review", "contract")
    _expect(contract.get("newAcquisitionPlanCreated") is False, "frozen")
    _expect(contract.get("operatorApproval") == "not-issued", "frozen")
    _expect(contract.get("attemptId") == "not-issued", "frozen")
    _expect(contract.get("payloadTransferAuthorized") is False, "frozen")
    _expect(contract.get("acquisitionAuthorized") is False, "frozen")
    _expect(contract.get("candidateExecuted") is False, "frozen")
    _expect(contract.get("candidateBytesTransferred") == 0, "frozen")
    _expect(contract.get("empiricalScreenPassed") is False, "frozen")
    _expect(contract.get("weightedScore") is None, "frozen")
    _expect(contract.get("selectionOutcome") == "no-selection", "frozen")
    _expect(contract.get("calibrationStatus") == "not-approved", "frozen")
    _expect(contract.get("comparisonWinner") is None, "frozen")
    _expect(contract.get("productionReady") is False, "frozen")
    _expect(contract.get("consumedAttemptId") == CONSUMED_ATTEMPT_ID, "historical")
    _expect(contract.get("consumedAttemptReusable") is False, "historical")
    _expect(contract.get("attemptMayResume") is False, "historical")


def _require_historical(historical: Mapping[str, Any]) -> None:
    archive = _mapping(historical.get("archiveEvidence"), "historical")
    library = _mapping(historical.get("libraryEvidence"), "historical")
    closure = _mapping(historical.get("dependencyClosure"), "historical")
    candidate = _mapping(historical.get("candidateAcquisition"), "historical")
    provider = _mapping(historical.get("providerBinding"), "historical")
    _expect(historical.get("reviewDigest") == HISTORICAL_REVIEW_DIGEST, "historical")
    _expect(historical.get("attemptId") == CONSUMED_ATTEMPT_ID, "historical")
    _expect(historical.get("attemptConsumed") is True, "historical")
    _expect(historical.get("attemptResumable") is False, "historical")
    _expect(historical.get("historicalRecordsModified") is False, "historical")
    _expect(historical.get("executorProviderBindingModified") is False, "historical")
    _expect(historical.get("failedCheckBypassed") is False, "historical")
    _expect(historical.get("runInvoked") is False, "historical")
    _expect(archive.get("sha256") == ARCHIVE_SHA256, "historical")
    _expect(library.get("sha256") == LIBRARY_SHA256, "historical")
    _expect(closure.get("closureDigest") == CLOSURE_DIGEST, "historical")
    _expect(closure.get("status") == "matched", "historical")
    _expect(candidate.get("quarantine") == "empty", "historical")
    _expect(candidate.get("bytesTransferred") == 0, "historical")
    _expect(provider.get("binding") == "unresolved", "historical")
    _expect(provider.get("expectedTableMemberPresent") is False, "historical")
    _expect(provider.get("versionedGlobalSymbol") == VERSIONED_SYMBOL, "historical")


def _require_authority(authority: Mapping[str, Any]) -> None:
    _expect(authority.get("runtimeSourceAuthoritySealed") is True, "authority")
    _expect(authority.get("transferAuthorized") is False, "authority")


def _require_frozen(document: Mapping[str, Any]) -> None:
    _expect(document.get("verdict") == VERDICT, "verdict")
    _expect(document.get("disposition") == DISPOSITION, "disposition")
    _expect(document.get("mechanism") == MECHANISM, "mechanism")
    _expect(document.get("reviewStatus") == REVIEW_STATUS, "review")
    _expect(document.get("reviewAuthority") == REVIEW_AUTHORITY, "review")
    _expect(document.get("sessionId") == SESSION_ID, "review")
    _expect(document.get("contractDigest") == CONTRACT_DIGEST, "contract")
    _expect(
        document.get("contractReviewStatus") == "pending-principal-architect-review", "contract"
    )
    _expect(document.get("providerBindingDynamicallyVerified") is False, "boundary")
    _expect(document.get("runtimeSourceAuthoritySealed") is True, "authority")
    _expect(document.get("newAcquisitionPlanCreated") is False, "frozen")
    _expect(document.get("operatorApproval") == "not-issued", "frozen")
    _expect(document.get("attemptId") == "not-issued", "frozen")
    _expect(document.get("payloadTransferAuthorized") is False, "frozen")
    _expect(document.get("acquisitionAuthorized") is False, "frozen")
    _expect(document.get("candidateExecuted") is False, "frozen")
    _expect(document.get("empiricalScreenPassed") is False, "frozen")
    _expect(document.get("weightedScore") is None, "frozen")
    _expect(document.get("selectionOutcome") == "no-selection", "frozen")
    _expect(document.get("calibrationStatus") == "not-approved", "frozen")
    _expect(document.get("comparisonWinner") is None, "frozen")
    _expect(document.get("productionReady") is False, "frozen")
    _expect(document.get("abiContract") == _abi_contract(), "abi")
    _expect(document.get("headerIdentities") == _header_identities(), "header")
    _expect(document.get("rejectedAlternatives") == _rejected_alternatives(), "rejected")
    _expect(document.get("securityBoundaries") == _security_boundaries(), "boundary")
    _expect(document.get("historicalPreservation") == _historical_preservation(), "historical")
    _expect(document.get("sourceImplementation") == _source_implementation(), "source")


def _abi_contract() -> dict[str, Any]:
    return {
        "callingConvention": CALLING_CONVENTION,
        "cpuProviderTableMember": "absent",
        "function": SYMBOL_NAME,
        "location": "global-c-export",
        "nonNullStatus": "caller-owned-error",
        "nullStatus": "success",
        "optionsOwner": "caller",
        "ortApiSlotCount": ORT_API_SLOT_COUNT,
        "ortApiVersion": ORT_API_VERSION,
        "requiredGlobalSymbol": VERSIONED_SYMBOL,
        "signature": SIGNATURE,
        "statusMessageOwner": "OrtStatus",
        "statusRelease": "ReleaseStatus",
        "useArena": CONTRACT_USE_ARENA,
    }


def _header_identities() -> dict[str, Any]:
    return {
        "cpuProviderFactory": {
            "bytes": FACTORY_HEADER_BYTES,
            "member": FACTORY_HEADER_MEMBER,
            "sha256": "0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47",
        },
        "onnxruntimeCApi": {
            "bytes": C_API_HEADER_BYTES,
            "member": C_API_HEADER_MEMBER,
            "sha256": "43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa",
        },
        "onnxruntimeCxxInline": {
            "bytes": CXX_INLINE_HEADER_BYTES,
            "member": CXX_INLINE_HEADER_MEMBER,
            "sha256": CXX_INLINE_HEADER_SHA256,
        },
    }


def _source_implementation() -> dict[str, Any]:
    return {
        "commit": SOURCE_COMMIT,
        "compiled": False,
        "creates": "CPUProviderFactoryCreator::Create(use_arena)",
        "executed": False,
        "path": SOURCE_PATH,
        "returnsNullptr": True,
    }


def _rejected_alternatives() -> list[dict[str, str]]:
    return [
        {"alternativeId": identifier, "statement": statement} for identifier, statement in _REJECTED
    ]


def _security_boundaries() -> dict[str, bool]:
    return {
        "candidateTransfer": False,
        "cpuExecutionProviderOnly": True,
        "customOpLibraries": False,
        "gpuProvider": False,
        "graphLoaded": False,
        "inference": False,
        "operatorApprovalIssued": False,
        "providerPlugins": False,
        "runInvoked": False,
        "runtimeLibraryLoaded": False,
        "sessionCreated": False,
    }


def _historical_preservation() -> dict[str, Any]:
    return {
        "archiveSha256": ARCHIVE_SHA256,
        "candidateQuarantine": "empty",
        "consumedAttemptId": CONSUMED_ATTEMPT_ID,
        "dependencyClosure": CLOSURE_DIGEST,
        "historicalMutation": False,
        "historicalReviewDigest": HISTORICAL_REVIEW_DIGEST,
        "librarySha256": LIBRARY_SHA256,
    }
