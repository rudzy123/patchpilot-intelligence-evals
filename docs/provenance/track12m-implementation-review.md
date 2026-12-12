# Track 12M implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-12
- review authority: PatchPilot Principal Systems Architect
- session: `intelligence-track-12m`
- verdict: `CPU PROVIDER ABI CONTRACT CORRECTED`
- disposition: `cpu-provider-abi-contract-corrected`
- mechanism: `global-c-export`
- contract digest: `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`
- `providerBindingDynamicallyVerified`: false
- `runtimeSourceAuthoritySealed`: true
- `newAcquisitionPlanCreated`: false
- `operatorApproval`: `not-issued`
- `attemptId`: `not-issued`
- `payloadTransferAuthorized`: false
- `acquisitionAuthorized`: false
- `candidateExecuted`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12m-implementation-review.json](../../candidates/authorization/track12m-implementation-review.json). Its schema is [track12m-implementation-review.schema.json](../../schemas/track12m-implementation-review.schema.json). Its `reviewDigest` is `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The sealed contract is [cpu-provider-abi-contract.json](../../candidates/authorization/cpu-provider-abi-contract.json). The decision note is [cpu-provider-abi-contract.md](../architecture/cpu-provider-abi-contract.md). The execution record is [intelligence-track-12m.md](../execution-records/intelligence-track-12m.md). The session specification is [intelligence-track-12m.md](../specs/intelligence-track-12m.md).

The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. That field is inside the contract digest. This acceptance does not rewrite the contract.

## ABI contract

- function: `OrtSessionOptionsAppendExecutionProvider_CPU`
- location: global C export
- signature: `OrtStatus* (OrtSessionOptions*, int)`
- calling convention: System V AMD64 C ABI
- `use_arena`: 1
- null status: success
- non-null status: caller-owned error
- status message: owned by `OrtStatus`
- status release: `ReleaseStatus`
- options ownership: caller
- OrtApi version: 31
- OrtApi slot count: 417
- CPU provider table member: absent
- required global symbol: `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`

The pinned non-Windows header expands `ORT_API_CALL` to an empty macro and `OrtStatusPtr` to `OrtStatus*`. The preserved library is an ELF x86-64 object. Read-only `nm -D` showed the versioned CPU export and `OrtGetApiBase@@VERS_1.31.1`. No other dynamic `ExecutionProvider` symbol was present. The library was not loaded.

## Header identities

- `cpu_provider_factory.h`: `0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47`, 397 bytes, archive member `include/cpu_provider_factory.h`
- `onnxruntime_c_api.h`: `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa`, 422,790 bytes, archive member `include/onnxruntime_c_api.h`
- `onnxruntime_cxx_inline.h`: `908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be`, 164,869 bytes, archive member `include/onnxruntime_cxx_inline.h`

Those three members were hashed in memory from the preserved archive. They were not extracted into the attempt tree. `include/cpu_provider_factory.h` remains absent from the payload directory. The C++ wrapper calls `OrtSessionOptionsAppendExecutionProvider_CPU(this->p_, use_arena)`. Its CUDA method calls `GetApi().SessionOptionsAppendExecutionProvider_CUDA`. The wrapper is not an OrtApi slot.

## Source implementation

At commit `6af1a932e2286d5c58166085d24c68783033edee`, `onnxruntime/core/providers/cpu/cpu_provider_factory.cc` pushes `CPUProviderFactoryCreator::Create(use_arena)` onto `options->provider_factories` and returns `nullptr`. That source text was read. It was not compiled. It was not executed.

## Rejected alternatives

- nonexistent OrtApi CPU member
- generic provider append without exact pinned authority
- CUDA provider registration
- `SessionOptionsAppendExecutionProvider_V2` device-selection mechanism
- silent fallback to another provider

## Security boundaries

- `CPUExecutionProvider` only
- no provider plugins
- no custom-op libraries
- no GPU provider
- no runtime library loading in Track 12M
- no graph loading
- no session creation
- no Run
- no inference
- no candidate transfer
- no operator approval

The future child prototype still contains a session-creation path and does not call Run. This acceptance did not execute that child. `providerBindingDynamicallyVerified` stays false.

## Track 12L preservation

- consumed attempt: `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064`
- archive SHA-256: `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`, unchanged
- library SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`, unchanged
- dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`, unchanged
- candidate quarantine: empty
- historical review digest: `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`
- historical mutation: false

The Track 12L verdict stays `RUNTIME ACQUISITION FAILED`. Its provider binding stays `unresolved`. `executorProviderBindingModified` stays false on that historical review. The acceptance is [track12l-implementation-review.md](track12l-implementation-review.md).

## Frozen authority

```text
providerBindingDynamicallyVerified: false
runtimeSourceAuthoritySealed: true
newAcquisitionPlanCreated: false
operatorApproval: not-issued
attemptId: not-issued
payloadTransferAuthorized: false
acquisitionAuthorized: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

Operational authority stays unchanged and withheld. A later transfer still requires a fresh plan and a fresh operator checkpoint. Repository Contracts validates `track12m-implementation-review-validation` and does not call Run. The validator does not load the preserved library, transfer a payload, create an external root, create a session, or issue an attempt.
