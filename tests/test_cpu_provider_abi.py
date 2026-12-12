"""Synthetic CPU provider ABI checks. These tests do not load the runtime library."""

from __future__ import annotations

import io
import json
import tarfile
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import pytest

from patchpilot_intelligence_evals.cli import main
from patchpilot_intelligence_evals.cpu_provider_abi import (
    C_API_HEADER_SHA256,
    CONSUMED_ATTEMPT_ID,
    CONTRACT_USE_ARENA,
    CPU_TABLE_MEMBER,
    FACTORY_HEADER_SHA256,
    FACTORY_HEADER_TEXT,
    GET_API_BASE_SYMBOL,
    ORT_API_SLOT_COUNT,
    PROOF_ARGUMENT_NAMES,
    VERSIONED_SYMBOL,
    CpuProviderAbiError,
    attempt_may_resume,
    contract_schema,
    invoke_registered_cpu_provider,
    load_cpu_provider_abi_contract,
    proof_names_prohibit_run,
    release_failed_status,
    require_cpu_provider_abi,
    require_symbol_identity,
)
from patchpilot_intelligence_evals.restored_source_execution import (
    ExecutionError,
    _extract,
    _proof_arguments,
    child_source_prohibits_run,
)
from patchpilot_intelligence_evals.restored_source_load_main import _ALLOWED, _indexes
from patchpilot_intelligence_evals.runtime_staging import _REQUIRED_API
from patchpilot_intelligence_evals.schemas import load_schema, repo_root

_NM = (
    "00000000003f7a30 T OrtGetApiBase@@VERS_1.31.1\n"
    "0000000000000001 t OrtSessionOptionsAppendExecutionProvider_CUDA@@VERS_1.31.1\n"
    "0000000000648a00 T OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1\n"
)
_READELF = (
    "   508: 00000000003f7a30    12 FUNC    GLOBAL DEFAULT   12 "
    "OrtGetApiBase@@VERS_1.31.1\n"
    "   510: 0000000000648a00   474 FUNC    GLOBAL DEFAULT   12 "
    "OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1\n"
)


def test_factory_header_matches_the_archive_digest() -> None:
    assert FACTORY_HEADER_SHA256 == (
        "0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47"
    )
    assert len(FACTORY_HEADER_TEXT.encode("utf-8")) == 397
    assert "ORT_API_STATUS(OrtSessionOptionsAppendExecutionProvider_CPU, " in (FACTORY_HEADER_TEXT)
    assert "ORT_API2_STATUS" not in FACTORY_HEADER_TEXT


def test_exact_declaration_and_symbol_identity_are_accepted() -> None:
    header = _api_header(slots=ORT_API_SLOT_COUNT, include_cpu=False)
    require_cpu_provider_abi(
        c_api_header=header,
        factory_header=FACTORY_HEADER_TEXT,
        symbol_text=_NM,
        require_pinned_digest=False,
    )
    require_symbol_identity(_READELF)
    assert f"ORT_API2_STATUS({CPU_TABLE_MEMBER}," not in header


def test_missing_or_wrong_symbol_version_fails_closed() -> None:
    with pytest.raises(CpuProviderAbiError) as missing:
        require_symbol_identity("00000000003f7a30 T OrtGetApiBase@@VERS_1.31.1\n")
    assert missing.value.code == "missing-symbol"
    with pytest.raises(CpuProviderAbiError) as undefined:
        require_symbol_identity(
            "                 U OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1\n"
            "00000000003f7a30 T OrtGetApiBase@@VERS_1.31.1\n"
        )
    assert undefined.value.code == "missing-symbol"
    with pytest.raises(CpuProviderAbiError) as wrong:
        require_symbol_identity(
            "0000000000648a00 T OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.32.0\n"
            "00000000003f7a30 T OrtGetApiBase@@VERS_1.31.1\n"
        )
    assert wrong.value.code == "symbol-version"
    with pytest.raises(CpuProviderAbiError) as non_default:
        require_symbol_identity(
            "0000000000648a00 T OrtSessionOptionsAppendExecutionProvider_CPU@VERS_1.31.1\n"
            "00000000003f7a30 T OrtGetApiBase@@VERS_1.31.1\n"
        )
    assert non_default.value.code == "symbol-version"
    for letter in ("W", "I"):
        with pytest.raises(CpuProviderAbiError) as weak_cpu:
            require_symbol_identity(
                f"0000000000648a00 {letter} {VERSIONED_SYMBOL}\n"
                "00000000003f7a30 T OrtGetApiBase@@VERS_1.31.1\n"
            )
        assert weak_cpu.value.code == "symbol-version"
    with pytest.raises(CpuProviderAbiError) as weak_readelf:
        require_symbol_identity(
            "   508: 00000000003f7a30    12 FUNC    GLOBAL DEFAULT   12 "
            "OrtGetApiBase@@VERS_1.31.1\n"
            "   510: 0000000000648a00   474 FUNC    WEAK   DEFAULT   12 "
            f"{VERSIONED_SYMBOL}\n"
        )
    assert weak_readelf.value.code == "symbol-version"
    with pytest.raises(CpuProviderAbiError) as ifunc_readelf:
        require_symbol_identity(
            "   508: 00000000003f7a30    12 FUNC    GLOBAL DEFAULT   12 "
            "OrtGetApiBase@@VERS_1.31.1\n"
            "   510: 0000000000648a00   474 IFUNC   GLOBAL DEFAULT   12 "
            f"{VERSIONED_SYMBOL}\n"
        )
    assert ifunc_readelf.value.code == "symbol-version"


def test_unexpected_provider_export_is_rejected() -> None:
    with pytest.raises(CpuProviderAbiError) as caught:
        require_symbol_identity(
            _NM + "0000000000111111 T OrtSessionOptionsAppendExecutionProvider_CUDA@@VERS_1.31.1\n"
        )
    assert caught.value.code == "unexpected-provider"
    with pytest.raises(CpuProviderAbiError) as weak_nm:
        require_symbol_identity(
            _NM + "0000000000222222 W OrtSessionOptionsAppendExecutionProvider_CUDA@@VERS_1.31.1\n"
        )
    assert weak_nm.value.code == "unexpected-provider"
    with pytest.raises(CpuProviderAbiError) as ifunc_nm:
        require_symbol_identity(
            _NM + "0000000000333333 I OrtSessionOptionsAppendExecutionProvider_CUDA@@VERS_1.31.1\n"
        )
    assert ifunc_nm.value.code == "unexpected-provider"
    with pytest.raises(CpuProviderAbiError) as weak_readelf:
        require_symbol_identity(
            _READELF
            + "   511: 0000000000111111    10 FUNC    WEAK   DEFAULT   12 "
            + "OrtSessionOptionsAppendExecutionProvider_CUDA@@VERS_1.31.1\n"
        )
    assert weak_readelf.value.code == "unexpected-provider"
    with pytest.raises(CpuProviderAbiError) as ifunc_readelf:
        require_symbol_identity(
            _READELF
            + "   512: 0000000000222222    10 IFUNC   GLOBAL DEFAULT   12 "
            + "OrtSessionOptionsAppendExecutionProvider_CUDA@@VERS_1.31.1\n"
        )
    assert ifunc_readelf.value.code == "unexpected-provider"


def test_wrong_table_slot_and_layout_are_rejected() -> None:
    with pytest.raises(CpuProviderAbiError) as slot:
        require_cpu_provider_abi(
            c_api_header=_api_header(slots=ORT_API_SLOT_COUNT, include_cpu=True),
            factory_header=FACTORY_HEADER_TEXT,
            symbol_text=_NM,
            require_pinned_digest=False,
        )
    assert slot.value.code == "unexpected-table-slot"
    with pytest.raises(CpuProviderAbiError) as count:
        require_cpu_provider_abi(
            c_api_header=_api_header(slots=ORT_API_SLOT_COUNT + 1, include_cpu=False),
            factory_header=FACTORY_HEADER_TEXT,
            symbol_text=_NM,
            require_pinned_digest=False,
        )
    assert count.value.code == "api-layout"
    with pytest.raises(CpuProviderAbiError) as status:
        require_cpu_provider_abi(
            c_api_header=_api_header(
                slots=ORT_API_SLOT_COUNT, include_cpu=False, include_status=False
            ),
            factory_header=FACTORY_HEADER_TEXT,
            symbol_text=_NM,
            require_pinned_digest=False,
        )
    assert status.value.code == "status-contract"


def test_declaration_and_pinned_digest_fail_closed() -> None:
    header = _api_header(slots=ORT_API_SLOT_COUNT, include_cpu=False)
    with pytest.raises(CpuProviderAbiError) as declaration:
        require_cpu_provider_abi(
            c_api_header=header,
            factory_header=FACTORY_HEADER_TEXT.replace("int use_arena", "long use_arena"),
            symbol_text=_NM,
            require_pinned_digest=False,
        )
    assert declaration.value.code == "declaration-mismatch"
    with pytest.raises(CpuProviderAbiError) as digest:
        require_cpu_provider_abi(
            c_api_header=header,
            factory_header=FACTORY_HEADER_TEXT,
            symbol_text=_NM,
            require_pinned_digest=True,
        )
    assert digest.value.code == "header-digest"
    assert C_API_HEADER_SHA256 == (
        "43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa"
    )


def test_status_lifetime_releases_only_a_failed_status() -> None:
    calls: list[object] = []

    def unused(status: object) -> int:
        calls.append(status)
        return 0

    success = release_failed_status(
        None, get_code=unused, get_message=lambda _status: None, release=lambda _status: None
    )
    assert success == {"code": None, "messageFreed": False, "ok": True, "released": False}
    assert calls == []
    status = object()
    released: list[object] = []
    freed: list[bytes] = []
    failed = release_failed_status(
        status,
        get_code=lambda value: 2 if value is status else 0,
        get_message=lambda value: b"cpu-provider-failed" if value is status else None,
        release=released.append,
    )
    assert failed["ok"] is False
    assert failed["released"] is True
    assert failed["messageFreed"] is False
    assert failed["message"] == b"cpu-provider-failed"
    assert released == [status]
    assert freed == []


def test_synthetic_invocation_keeps_options_and_rejects_a_bad_call() -> None:
    options = object()
    seen: dict[str, object] = {}

    def succeed(received: object, use_arena: int) -> None:
        seen["options"] = received
        seen["use_arena"] = use_arena

    result = invoke_registered_cpu_provider(
        succeed,
        options,
        CONTRACT_USE_ARENA,
        get_code=lambda _status: 0,
        get_message=lambda _status: None,
        release=lambda _status: None,
    )
    assert result["ok"] is True
    assert result["released"] is False
    assert result["options"] is options
    assert seen["use_arena"] == 1
    with pytest.raises(CpuProviderAbiError) as arena:
        invoke_registered_cpu_provider(
            succeed,
            options,
            0,
            get_code=lambda _status: 0,
            get_message=lambda _status: None,
            release=lambda _status: None,
        )
    assert arena.value.code == "use-arena"

    def missing(_options: object, _use_arena: int) -> None:
        raise AttributeError

    with pytest.raises(CpuProviderAbiError) as absent:
        invoke_registered_cpu_provider(
            missing,
            options,
            1,
            get_code=lambda _status: 0,
            get_message=lambda _status: None,
            release=lambda _status: None,
        )
    assert absent.value.code == "missing-symbol"


def test_no_run_arguments_and_consumed_attempt_stay_closed() -> None:
    assert proof_names_prohibit_run(PROOF_ARGUMENT_NAMES) is True
    assert "Run" not in PROOF_ARGUMENT_NAMES
    assert _ALLOWED == PROOF_ARGUMENT_NAMES
    assert child_source_prohibits_run() is True
    argv = [f"{name}=1" for name in sorted(_ALLOWED)]
    assert _indexes(argv) is not None
    assert _indexes(
        ["use_arena=0" if item.startswith("use_arena=") else item for item in argv]
    ) is (None)
    assert attempt_may_resume(CONSUMED_ATTEMPT_ID) is False
    assert attempt_may_resume("not-issued") is False
    child = (
        repo_root() / "src/patchpilot_intelligence_evals/restored_source_load_main.py"
    ).read_text(encoding="utf-8")
    executor = (
        repo_root() / "src/patchpilot_intelligence_evals/restored_source_execution.py"
    ).read_text(encoding="utf-8")
    assert "function.argtypes = [ctypes.c_void_p, ctypes.c_int]" in child
    assert "function.restype = ctypes.c_void_p" in child
    assert 'indexes["append_cpu"]' not in child
    for banned in (
        "AppendExecutionProvider_CUDA",
        "AppendExecutionProvider_ROCM",
        "AppendExecutionProvider_Tensor",
        "RegisterCustomOps",
        "RegisterExecutionProviderLibrary",
        "providers_shared",
    ):
        assert banned not in child
    assert "require_cpu_provider_abi" in executor
    assert "if _CPU_API not in indexes" not in executor
    assert CONSUMED_ATTEMPT_ID in executor
    assert "consumption_path.exists()" in executor
    arguments = _proof_arguments(_proof_header())
    assert "append_cpu=" not in " ".join(arguments)
    assert "use_arena=1" in arguments
    assert all(not item.startswith("Run=") for item in arguments)
    with pytest.raises(ExecutionError) as caught:
        _proof_arguments(_proof_header(include_cpu=True))
    assert caught.value.code == "provider-unresolved"


def test_extract_reads_the_factory_header_without_writing_it(tmp_path: Path) -> None:
    archive = tmp_path / "runtime.tgz"
    payload = tmp_path / "payload"
    payload.mkdir()
    _archive(
        archive,
        {
            "onnxruntime-linux-x64-1.31.1/lib/libonnxruntime.so.1.31.1": b"\x7fELF",
            "onnxruntime-linux-x64-1.31.1/LICENSE": b"MIT",
            "onnxruntime-linux-x64-1.31.1/ThirdPartyNotices.txt": b"notice",
            "onnxruntime-linux-x64-1.31.1/include/onnxruntime_c_api.h": b"header",
            "onnxruntime-linux-x64-1.31.1/include/cpu_provider_factory.h": (
                FACTORY_HEADER_TEXT.encode("utf-8")
            ),
            "onnxruntime-linux-x64-1.31.1/include/cuda_provider_factory.h": b"cuda",
            "onnxruntime-linux-x64-1.31.1/lib/libonnxruntime_providers_shared.so": b"\x7fELF",
        },
    )
    assert _extract(archive, payload) == FACTORY_HEADER_TEXT
    written = sorted(path.name for path in payload.rglob("*") if path.is_file())
    assert written == [
        "LICENSE",
        "ThirdPartyNotices.txt",
        "libonnxruntime.so.1.31.1",
        "onnxruntime_c_api.h",
    ]
    assert not (payload / "include" / "cpu_provider_factory.h").exists()


def test_extract_rejects_a_misplaced_factory_header(tmp_path: Path) -> None:
    archive = tmp_path / "runtime.tgz"
    _archive(
        archive,
        {
            "onnxruntime-linux-x64-1.31.1/lib/libonnxruntime.so.1.31.1": b"\x7fELF",
            "onnxruntime-linux-x64-1.31.1/LICENSE": b"MIT",
            "onnxruntime-linux-x64-1.31.1/ThirdPartyNotices.txt": b"notice",
            "onnxruntime-linux-x64-1.31.1/include/onnxruntime_c_api.h": b"header",
            "onnxruntime-linux-x64-1.31.1/cpu_provider_factory.h": FACTORY_HEADER_TEXT.encode(
                "utf-8"
            ),
        },
    )
    with pytest.raises(ExecutionError) as caught:
        _extract(archive, tmp_path / "payload")
    assert caught.value.code == "unexpected-file"


def test_contract_record_and_validator_do_not_authorize_execution() -> None:
    document = load_cpu_provider_abi_contract()
    assert document["disposition"] == "cpu-provider-abi-contract-corrected"
    assert document["mechanism"] == "global-c-export"
    assert document["versionedSymbol"] == VERSIONED_SYMBOL
    assert document["getApiBaseSymbol"] == GET_API_BASE_SYMBOL
    assert document["cpuTableMemberPresent"] is False
    assert document["reviewStatus"] == "pending-principal-architect-review"
    assert document["acquisitionAuthorized"] is False
    assert document["payloadTransferAuthorized"] is False
    assert document["operatorApproval"] == "not-issued"
    assert document["attemptId"] == "not-issued"
    assert document["consumedAttemptReusable"] is False
    assert document["libraryLoadedByThisContract"] is False
    assert document["sessionCreated"] is False
    assert document["runInvoked"] is False
    assert document["dynamicVerificationPerformed"] is False
    assert document["productionReady"] is False
    assert document["selectionOutcome"] == "no-selection"
    assert document["weightedScore"] is None
    assert load_schema("cpu-provider-abi-contract") == contract_schema()
    buffer = StringIO()
    with redirect_stdout(buffer):
        code = main(["cpu-provider-abi-validation"])
    assert code == 0
    summary = json.loads(buffer.getvalue())
    assert summary["status"] == "ok"
    assert summary["contractDigest"] == document["contractDigest"]
    assert summary["runInvoked"] is False


def _api_header(*, slots: int, include_cpu: bool, include_status: bool = True) -> str:
    names = list(_REQUIRED_API)
    if include_status:
        names.extend(["GetErrorCode", "ReleaseStatus"])
    if include_cpu:
        names.append(CPU_TABLE_MEMBER)
    while len(names) < slots:
        names.append(f"Synthetic{len(names)}")
    names = names[:slots]
    body = "\n".join(f"ORT_API2_STATUS({name}, int unused);" for name in names)
    return (
        "#define ORT_API_VERSION 31\n"
        "ORT_LOGGING_LEVEL_ERROR = 3\n"
        "struct OrtApi {\n"
        "/* OrtSessionOptionsAppendExecutionProvider_CPU is documentation only */\n"
        f"{body}\n"
        "};\n"
        "ORT_API_STATUS(OrtSessionOptionsAppendExecutionProvider_CPU, "
        "_In_ OrtSessionOptions* options, int use_arena);\n"
    )


def _proof_header(*, include_cpu: bool = False) -> str:
    names = [
        "CreateEnv",
        "CreateSession",
        "CreateSessionOptions",
        "DisableTelemetryEvents",
        "GetErrorCode",
        "GetErrorMessage",
        "ReleaseEnv",
        "ReleaseSession",
        "ReleaseSessionOptions",
        "ReleaseStatus",
        "SessionGetInputCount",
        "SessionGetOutputCount",
    ]
    if include_cpu:
        names.append(CPU_TABLE_MEMBER)
    body = "\n".join(f"ORT_API2_STATUS({name}, int unused);" for name in names)
    return (
        f"#define ORT_API_VERSION 31\nORT_LOGGING_LEVEL_ERROR = 3\nstruct OrtApi {{\n{body}\n}};\n"
    )


def _archive(path: Path, members: dict[str, bytes]) -> None:
    with tarfile.open(path, "w:gz") as archive:
        for name, payload in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
