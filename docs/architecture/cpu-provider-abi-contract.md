# ONNX Runtime v1.31.1 CPU provider ABI

The reusable acquisition executor binds CPU registration to one exported C function. The contract disposition is `cpu-provider-abi-contract-corrected`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. On 2026-12-12 the Principal Systems Architect accepted the correction. The verdict is `CPU PROVIDER ABI CONTRACT CORRECTED`. The acceptance is [track12m-implementation-review.md](../provenance/track12m-implementation-review.md). Its review digest is `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`, produced by `review_digest`. This record does not authorize a library load, a session, Run, payload transfer, or an attempt.

## Declaration

The pinned Linux x64 archive contains `include/cpu_provider_factory.h`, 397 bytes, SHA-256 `0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47`. The same bytes are the source file `include/onnxruntime/core/providers/cpu/cpu_provider_factory.h` at commit `6af1a932e2286d5c58166085d24c68783033edee`. The declaration is:

```text
extern "C" {
ORT_EXPORT
ORT_API_STATUS(OrtSessionOptionsAppendExecutionProvider_CPU, _In_ OrtSessionOptions* options, int use_arena)
ORT_ALL_ARGS_NONNULL;
}
```

On the pinned non-Windows header, `ORT_API_CALL` is empty, `ORT_EXPORT` is default visibility, and `OrtStatusPtr` is `OrtStatus*`. The expanded Linux x64 signature is a C function:

```text
OrtStatus* OrtSessionOptionsAppendExecutionProvider_CPU(OrtSessionOptions* options, int use_arena)
```

The calling convention is the System V AMD64 ABI. `options` is non-null. `use_arena` zero means false and any non-zero value means true. The contract value is `1`. The caller owns `options` and releases it with `OrtApi::ReleaseSessionOptions`. A null status means success. A non-null status is owned by the caller: `GetErrorCode` and `GetErrorMessage` may read it, the message pointer is not freed, and `ReleaseStatus` releases the status.

`include/onnxruntime_c_api.h` is 422,790 bytes, SHA-256 `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa`. `ORT_API_VERSION` is 31. The `OrtApi` table has 417 slots. `SessionOptionsAppendExecutionProvider_CPU` is not one of them. The only occurrence of the global name in that header is a `CreateSessionOptions` documentation comment. That comment is not the invocation contract.

## Symbol evidence

Read-only symbol inspection of the preserved library, whose SHA-256 remains `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`, shows two relevant defined global functions:

- `OrtGetApiBase@@VERS_1.31.1`
- `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`

Both are `FUNC` and `GLOBAL`. The `@@` form is the default GNU symbol version. No other exported `ExecutionProvider` symbol is present. The dynamic dependency list does not include `libonnxruntime_providers_shared.so`. That shared object is an archive member and stays unextracted.

The versioned symbol is necessary identity. It is not sufficient by itself. The header declaration supplies the arguments, return type, and calling convention.

## Implementation observed, not executed

At the same source commit, `onnxruntime/core/providers/cpu/cpu_provider_factory.cc` defines the function. The body pushes `CPUProviderFactoryCreator::Create(use_arena)` onto `options->provider_factories` and returns `nullptr`. That source was read. It was not compiled or called here. Archive member `include/onnxruntime_cxx_inline.h` is 164,869 bytes, SHA-256 `908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be`. Its `AppendExecutionProvider_CPU` calls `OrtSessionOptionsAppendExecutionProvider_CPU(this->p_, use_arena)`. Its CUDA method calls `GetApi().SessionOptionsAppendExecutionProvider_CUDA`. The C++ method is a wrapper around the global C function. It is not an `OrtApi` slot.

## Rejected alternatives

- An `OrtApi` member named `SessionOptionsAppendExecutionProvider_CPU` is absent.
- `SessionOptionsAppendExecutionProvider` does not list `CPUExecutionProvider`, and its note says a dedicated function is used when one exists.
- `SessionOptionsAppendExecutionProvider_V2` selects caller-supplied `OrtEpDevice` values and is not a CPU-only registration.
- Leaving every provider function uncalled is described by the `CreateSessionOptions` comment. That comment does not bind this exported function.
- Treating the exported symbol as callable without the header declaration leaves the argument types and ownership unproven.

## Boundaries

The future proof may call only this CPU function for provider registration. CUDA, ROCm, TensorRT, plugin registration, and custom-op registration stay prohibited. `Run` stays prohibited. The proof arguments carry `use_arena=1` and the status-release slots. They do not carry an `OrtApi` index for CPU registration.

A later no-Run proof has to revalidate the archive, library, closure, both header digests, and the versioned symbol; bind this prototype; release a non-null status without freeing its message; and show that the session provider list is only `CPUExecutionProvider`. That proof needs a fresh plan and a fresh operator checkpoint. Attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` stays consumed.

Provider registration, session creation, and model compatibility were not tested. `acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `selectionOutcome` stays `no-selection`. `productionReady` stays false.

The sealed record is [cpu-provider-abi-contract.json](../../candidates/authorization/cpu-provider-abi-contract.json). The session specification is [intelligence-track-12m.md](../specs/intelligence-track-12m.md). The session record is [intelligence-track-12m.md](../execution-records/intelligence-track-12m.md). The Track 12L failure record stays unchanged: [track12l-implementation-review.md](../provenance/track12l-implementation-review.md).
