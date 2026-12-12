"""CPU provider ABI contract for the pinned ONNX Runtime v1.31.1 library.

The contract reads declarations and symbol text supplied by the caller. It does
not load a shared library, create a session, or call Run.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from patchpilot_intelligence_evals.corpus import canonical_dumps, sha256_text
from patchpilot_intelligence_evals.runtime_staging import (
    RuntimeStagingError,
    ort_api_indices,
    ort_api_version,
)
from patchpilot_intelligence_evals.schemas import SchemaValidationError, repo_root, validate
from patchpilot_intelligence_evals.smollm3_acquisition_plan import (
    closed_const_schema,
    reject_sensitive,
)

SCHEMA_NAME = "cpu-provider-abi-contract"
_RECORD = Path("candidates/authorization/cpu-provider-abi-contract.json")
DISPOSITION = "cpu-provider-abi-contract-corrected"
MECHANISM = "global-c-export"
REVIEW_STATUS = "pending-principal-architect-review"
SESSION_ID = "intelligence-track-12m"
ORT_API_VERSION = 31
ORT_API_SLOT_COUNT = 417
CPU_TABLE_MEMBER = "SessionOptionsAppendExecutionProvider_CPU"
SYMBOL_NAME = "OrtSessionOptionsAppendExecutionProvider_CPU"
SYMBOL_VERSION = "VERS_1.31.1"
VERSIONED_SYMBOL = f"{SYMBOL_NAME}@@{SYMBOL_VERSION}"
GET_API_BASE_SYMBOL = f"OrtGetApiBase@@{SYMBOL_VERSION}"
CONTRACT_USE_ARENA = 1
CONSUMED_ATTEMPT_ID = "fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064"
C_API_HEADER_MEMBER = "include/onnxruntime_c_api.h"
C_API_HEADER_SHA256 = "43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa"
FACTORY_HEADER_MEMBER = "include/cpu_provider_factory.h"
SOURCE_COMMIT = "6af1a932e2286d5c58166085d24c68783033edee"
PROOF_ARGUMENT_NAMES = frozenset(
    {
        "api_version",
        "create_env",
        "create_session",
        "create_session_options",
        "disable_telemetry",
        "get_error_code",
        "get_error_message",
        "input_count",
        "logging_level",
        "output_count",
        "release_env",
        "release_session",
        "release_session_options",
        "release_status",
        "use_arena",
    }
)
_STATUS_MEMBERS = ("GetErrorCode", "GetErrorMessage", "ReleaseStatus")
_NM_DEFINED = re.compile(r"^[0-9a-fA-F]+\s+([TWI])\s+(\S+)$")
FACTORY_HEADER_TEXT = (
    "// Copyright (c) Microsoft Corporation. All rights reserved.\n"
    "// Licensed under the MIT License.\n"
    "\n"
    '#include "onnxruntime_c_api.h"\n'
    "\n"
    "#ifdef __cplusplus\n"
    'extern "C" {\n'
    "#endif\n"
    "\n"
    "/**\n"
    " * \\param use_arena zero: false. non-zero: true.\n"
    " */\n"
    "ORT_EXPORT\n"
    "ORT_API_STATUS(OrtSessionOptionsAppendExecutionProvider_CPU, "
    "_In_ OrtSessionOptions* options, int use_arena)\n"
    "ORT_ALL_ARGS_NONNULL;\n"
    "\n"
    "#ifdef __cplusplus\n"
    "}\n"
    "#endif\n"
)
FACTORY_HEADER_SHA256 = sha256_text(FACTORY_HEADER_TEXT)
_SCOPE = (
    "This contract corrects the reusable CPU provider binding for ONNX Runtime "
    "v1.31.1. The archive member include/cpu_provider_factory.h declares "
    "OrtSessionOptionsAppendExecutionProvider_CPU as an exported C function. "
    "That function is not an OrtApi table member. The pinned library exports "
    "OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1. This contract "
    "does not authorize payload transfer, an attempt, operator approval, a "
    "library load, session creation, Run, candidate selection, or production "
    "use. The consumed Track 12L attempt stays consumed."
)
_REJECTED: tuple[tuple[str, str], ...] = (
    (
        "ort-api-table-slot",
        (
            "The pinned C API header defines 417 OrtApi slots and has no member "
            "named SessionOptionsAppendExecutionProvider_CPU."
        ),
    ),
    (
        "generic-append-api",
        (
            "OrtApi::SessionOptionsAppendExecutionProvider lists other provider "
            "names and says a dedicated function is used when one exists. "
            "CPUExecutionProvider is not in that list."
        ),
    ),
    (
        "version-two-device-append",
        (
            "OrtApi::SessionOptionsAppendExecutionProvider_V2 binds "
            "caller-selected OrtEpDevice values and is not a CPU-only registration."
        ),
    ),
    (
        "cpu-default-without-registration",
        (
            "The CreateSessionOptions comment says the internal CPU provider is "
            "used when no provider function is called. That comment is not the "
            "invocation contract for the exported function."
        ),
    ),
    (
        "cxx-wrapper-as-table-slot",
        (
            "The pinned C++ wrapper calls OrtSessionOptionsAppendExecutionProvider_CPU "
            "directly. A C++ wrapper is not an OrtApi slot."
        ),
    ),
    (
        "symbol-without-declaration",
        (
            "The exported symbol alone does not prove argument types, calling "
            "convention, or ownership. The archive header supplies the declaration."
        ),
    ),
)
_PREREQUISITES: tuple[tuple[str, str], ...] = (
    (
        "fresh-plan-and-checkpoint",
        "A later transfer requires a fresh plan and a fresh operator checkpoint.",
    ),
    (
        "revalidate-identities",
        (
            "Revalidate runtime source authority and the archive, library, and "
            "dependency-closure digests."
        ),
    ),
    (
        "revalidate-headers-and-symbols",
        (
            "Revalidate both header digests, the versioned CPU symbol, and the "
            "absence of every other ExecutionProvider export."
        ),
    ),
    (
        "bind-recorded-prototype",
        (
            "Bind the global symbol with the recorded System V prototype and "
            "release a non-null OrtStatus without freeing its message pointer."
        ),
    ),
    (
        "cpu-only-no-run-proof",
        (
            "The future no-Run proof must show the session provider list is only "
            "CPUExecutionProvider, must not call Run, and must not load a provider "
            "plugin."
        ),
    ),
    (
        "consumed-attempt-stays-consumed",
        "Do not resume attempt fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064.",
    ),
)


class CpuProviderAbiError(ValueError):
    """The CPU provider ABI contract failed. The message is a code."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def attempt_may_resume(attempt_id: str) -> bool:
    """This contract authorizes no resume, including the consumed Track 12L attempt."""
    if attempt_id == CONSUMED_ATTEMPT_ID:
        return False
    return False


def require_cpu_provider_abi(
    *,
    c_api_header: str,
    factory_header: str,
    symbol_text: str,
    require_pinned_digest: bool = True,
) -> None:
    """Accept one header pair and one symbol listing, or fail closed."""
    if require_pinned_digest and sha256_text(c_api_header) != C_API_HEADER_SHA256:
        raise CpuProviderAbiError("header-digest")
    if factory_header != FACTORY_HEADER_TEXT:
        raise CpuProviderAbiError("declaration-mismatch")
    if sha256_text(factory_header) != FACTORY_HEADER_SHA256:
        raise CpuProviderAbiError("declaration-mismatch")
    try:
        version = ort_api_version(c_api_header)
        indexes = ort_api_indices(c_api_header)
    except RuntimeStagingError as exc:
        raise CpuProviderAbiError("api-layout") from exc
    if version != ORT_API_VERSION or len(indexes) != ORT_API_SLOT_COUNT:
        raise CpuProviderAbiError("api-layout")
    if CPU_TABLE_MEMBER in indexes:
        raise CpuProviderAbiError("unexpected-table-slot")
    if any(name not in indexes for name in _STATUS_MEMBERS):
        raise CpuProviderAbiError("status-contract")
    require_symbol_identity(symbol_text)


def require_symbol_identity(symbol_text: str) -> None:
    """Require the strong default-version CPU export and no other provider export.

    The pinned identity is one nm ``T`` symbol, or one readelf ``FUNC`` row
    with ``GLOBAL`` binding and ``DEFAULT`` visibility. A weak or IFUNC CPU
    symbol is not that identity. Every other provider export fails closed.
    """
    exports = [
        item
        for item in (_defined_function(line) for line in symbol_text.splitlines())
        if item is not None
    ]
    providers = [item for item in exports if "ExecutionProvider" in item[0]]
    cpu = [item for item in providers if SYMBOL_NAME in item[0]]
    other = [item for item in providers if SYMBOL_NAME not in item[0]]
    bases = [item for item in exports if "OrtGetApiBase" in item[0]]
    if not cpu:
        raise CpuProviderAbiError("missing-symbol")
    if [name for name, _strong in cpu] != [VERSIONED_SYMBOL] or not cpu[0][1]:
        raise CpuProviderAbiError("symbol-version")
    if other:
        raise CpuProviderAbiError("unexpected-provider")
    if [name for name, strong in bases] != [GET_API_BASE_SYMBOL] or not bases[0][1]:
        raise CpuProviderAbiError("missing-symbol")


def release_failed_status(
    status: object | None,
    *,
    get_code: Callable[[object], int],
    get_message: Callable[[object], bytes | None],
    release: Callable[[object], None],
) -> dict[str, Any]:
    """Release a non-null OrtStatus. A null status is success and is not released.

    The message pointer remains owned by the status. This function does not free it.
    """
    if status is None:
        return {"code": None, "messageFreed": False, "ok": True, "released": False}
    code = get_code(status)
    message = get_message(status)
    release(status)
    return {
        "code": code,
        "message": message,
        "messageFreed": False,
        "ok": False,
        "released": True,
    }


def invoke_registered_cpu_provider(
    function: Callable[[object, int], object | None],
    options: object,
    use_arena: int,
    *,
    get_code: Callable[[object], int],
    get_message: Callable[[object], bytes | None],
    release: Callable[[object], None],
) -> dict[str, Any]:
    """Call one synthetic CPU registration and apply the status-ownership rule."""
    if use_arena != CONTRACT_USE_ARENA:
        raise CpuProviderAbiError("use-arena")
    try:
        status = function(options, use_arena)
    except AttributeError as exc:
        raise CpuProviderAbiError("missing-symbol") from exc
    observed = release_failed_status(
        status, get_code=get_code, get_message=get_message, release=release
    )
    observed["options"] = options
    return observed


def proof_names_prohibit_run(names: frozenset[str]) -> bool:
    """True when a future proof argument set cannot name Run."""
    return "Run" not in names and "run" not in names and names == PROOF_ARGUMENT_NAMES


def assemble_cpu_provider_abi_contract() -> dict[str, Any]:
    """Return the contract body. The caller adds contractDigest."""
    document: dict[str, Any] = {
        "acquisitionAuthorized": False,
        "arguments": ["OrtSessionOptions*", "int"],
        "attemptId": "not-issued",
        "attemptMayResume": False,
        "authorizedScope": _SCOPE,
        "cApiHeaderMember": C_API_HEADER_MEMBER,
        "cApiHeaderSha256": C_API_HEADER_SHA256,
        "calibrationStatus": "not-approved",
        "callingConvention": "system-v-amd64",
        "callingConventionMacro": "ORT_API_CALL",
        "callingConventionMacroExpansion": "empty",
        "candidateBytesTransferred": 0,
        "candidateExecuted": False,
        "comparisonWinner": None,
        "consumedAttemptId": CONSUMED_ATTEMPT_ID,
        "consumedAttemptReusable": False,
        "contractUseArena": CONTRACT_USE_ARENA,
        "cpuOnly": True,
        "cpuTableMemberPresent": False,
        "disposition": DISPOSITION,
        "dynamicVerificationPerformed": False,
        "empiricalScreenPassed": False,
        "errorMessageFreedByCaller": False,
        "errorMessageOwner": "status",
        "factoryHeaderMember": FACTORY_HEADER_MEMBER,
        "factoryHeaderSha256": FACTORY_HEADER_SHA256,
        "futureProofPrerequisites": [
            {"id": item_id, "statement": statement} for item_id, statement in _PREREQUISITES
        ],
        "getApiBaseSymbol": GET_API_BASE_SYMBOL,
        "headerCommentIsInvocationContract": False,
        "implementationExecuted": False,
        "implementationPath": "onnxruntime/core/providers/cpu/cpu_provider_factory.cc",
        "implementationReturnsNull": True,
        "implementationSummary": (
            "At source commit 6af1a932e2286d5c58166085d24c68783033edee the function "
            "pushes CPUProviderFactoryCreator::Create(use_arena) onto "
            "options->provider_factories and returns nullptr. That source was read. "
            "It was not executed."
        ),
        "libraryLoadedByThisContract": False,
        "linkage": "extern-c",
        "mechanism": MECHANISM,
        "neededLibraries": [
            "ld-linux-x86-64.so.2",
            "libc.so.6",
            "libdl.so.2",
            "libgcc_s.so.1",
            "libm.so.6",
            "libpthread.so.0",
            "librt.so.1",
            "libstdc++.so.6",
        ],
        "newAcquisitionPlanCreated": False,
        "operatorApproval": "not-issued",
        "optionsOwner": "caller",
        "ortApiSlotCount": ORT_API_SLOT_COUNT,
        "ortApiVersion": ORT_API_VERSION,
        "payloadTransferAuthorized": False,
        "pointerArgumentsNonnull": True,
        "productionReady": False,
        "providersSharedExtracted": False,
        "providersSharedNeeded": False,
        "rejectedAlternatives": [
            {"id": item_id, "reason": reason} for item_id, reason in _REJECTED
        ],
        "returnType": "OrtStatusPtr",
        "reviewStatus": REVIEW_STATUS,
        "runInvoked": False,
        "runProhibited": True,
        "schemaVersion": "1.0.0",
        "selectionOutcome": "no-selection",
        "sessionCreated": False,
        "sessionId": SESSION_ID,
        "sourceCommit": SOURCE_COMMIT,
        "statusOwner": "caller-when-non-null",
        "statusSuccessValue": "null",
        "symbolBinding": "GLOBAL",
        "symbolName": SYMBOL_NAME,
        "symbolType": "FUNC",
        "symbolVersion": SYMBOL_VERSION,
        "useArenaNonzeroMeansArena": True,
        "useArenaZeroMeansArena": False,
        "versionedSymbol": VERSIONED_SYMBOL,
        "visibility": "default",
        "weightedScore": None,
    }
    reject_sensitive(document)
    return document


def seal_cpu_provider_abi_contract() -> dict[str, Any]:
    """Add the computed contract digest."""
    document = assemble_cpu_provider_abi_contract()
    document["contractDigest"] = _contract_digest(document)
    reject_sensitive(document)
    return document


def contract_schema() -> dict[str, Any]:
    """Return the closed schema that locks the sealed contract."""
    return closed_const_schema(
        SCHEMA_NAME,
        "ONNX Runtime v1.31.1 CPU provider ABI contract",
        seal_cpu_provider_abi_contract(),
    )


def load_cpu_provider_abi_contract(root: Path | None = None) -> dict[str, Any]:
    """Load the committed contract and refuse drift from the builder."""
    base = repo_root() if root is None else root
    loaded = json.loads((base / _RECORD).read_text(encoding="utf-8"))
    sealed = seal_cpu_provider_abi_contract()
    if not isinstance(loaded, dict) or loaded != sealed:
        raise CpuProviderAbiError("record-drift")
    try:
        validate(SCHEMA_NAME, loaded)
    except SchemaValidationError as exc:
        raise CpuProviderAbiError("schema") from exc
    if loaded.get("contractDigest") != _contract_digest(loaded):
        raise CpuProviderAbiError("contract-digest")
    return loaded


def _contract_digest(document: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in document.items() if key != "contractDigest"}
    return sha256_text(canonical_dumps(payload))


def _defined_function(line: str) -> tuple[str, bool] | None:
    """Return one defined exported function and whether it is the strong identity.

    nm types T, W, and I are global text, weak, and IFUNC exports. readelf
    FUNC and IFUNC rows with GLOBAL or WEAK binding are the same set. The
    strong identity is nm type T, or readelf FUNC with GLOBAL binding and
    DEFAULT visibility. Local symbols stay ignored. Undefined rows are not
    exports.
    """
    stripped = line.strip()
    nm_match = _NM_DEFINED.fullmatch(stripped)
    if nm_match is not None:
        return nm_match.group(2), nm_match.group(1) == "T"
    padded = f" {stripped} "
    if " FUNC " not in padded and " IFUNC " not in padded:
        return None
    if " GLOBAL " not in padded and " WEAK " not in padded:
        return None
    if " UND " in padded:
        return None
    parts = stripped.split()
    if not parts:
        return None
    strong = " FUNC " in padded and " GLOBAL " in padded and " DEFAULT " in padded
    return parts[-1], strong
